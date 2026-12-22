"""Finds photos and calls whose licence allows commercial use (CC BY and CC0 only).

  python3 scripts/open_media.py find WORKDIR    -> WORKDIR/cand.json: photo and call candidates per species, from iNaturalist
  python3 scripts/open_media.py build WORKDIR   -> rebuild site/img, site/snd, site/birds.json and rights-register.csv
                                                   from the reviewed choices in scripts/media_choices.json

Birds with no open replacement keep their old non-commercial file, marked "nc": true. Those must be left out of a paid app.

Photos are of adults only: no juveniles, chicks or fledglings, and both sexes where they look different.
Check by eye, as most young birds are not marked as juvenile on iNaturalist.

Every candidate keeps its creator, licence and source page so the rights register can be built from it.
Requests are cached in WORKDIR/c and started at most once a second in total, as iNaturalist asks.
"""
import csv, json, os, re, subprocess, sys, threading, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extra import DIMORPHIC

API = 'https://api.inaturalist.org/v1/'
UA = {'User-Agent': 'bird-game-media/1.0'}
OPEN = ('cc-by', 'cc0')
AUSTRALIA = 6744
W = None
lock = threading.Lock()
next_start = 0.0

def pace():
    global next_start
    with lock:
        t = max(time.time(), next_start); next_start = t + 1.05
    time.sleep(max(0, t - time.time()))

def get(path, cache, **q):
    f = f'{W}/c/{cache}.json'
    if os.path.exists(f): return json.load(open(f))
    u = API + path + ('?' + urllib.parse.urlencode(q) if q else '')
    for i in range(6):
        try:
            pace()
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
            json.dump(d, open(f + '.tmp', 'w')); os.replace(f + '.tmp', f); return d
        except Exception as e:
            print('retry', cache, e, flush=True); time.sleep(6 * (i + 1))
    raise SystemExit('gave up on ' + u)

def taxa(birds):
    """scientific name -> iNaturalist taxon id"""
    out = {}; page = 1
    while True:
        r = get('observations/species_counts', f'counts_{page}', taxon_id=3, quality_grade='research', per_page=500, page=page, photo_license=','.join(OPEN))
        for t in r['results']: out[t['taxon']['name']] = t['taxon']['id']
        if page * 500 >= r['total_results']: break
        page += 1
    return {b['code']: out[b['sci']] for b in birds}

def from_obs(o):
    ann = {(a['controlled_attribute_id'], a['controlled_value_id']) for a in o.get('annotations', [])}
    sex = 'female' if (9, 10) in ann else 'male' if (9, 11) in ann else ''
    age = 'juvenile' if (1, 8) in ann else 'adult' if (1, 2) in ann else ''
    if (22, 24) not in ann and any(a == 22 for a, _ in ann): return  # evidence is a feather, nest, egg, track...
    for p in o.get('photos', [])[:2]:
        if p.get('license_code') in OPEN and 'inaturalist-open-data' in p['url']:
            yield dict(pid=p['id'], url=p['url'].replace('/square.', '/large.'), by=p['attribution'], lic=p['license_code'],
                       src=f"https://www.inaturalist.org/observations/{o['id']}", sex=sex, age=age, user=o['user']['login'])
            break

def find(birds):
    ids = taxa(birds); curated = {}
    todo = [str(ids[b['code']]) for b in birds]
    for i in range(0, len(todo), 30):
        for t in get('taxa/' + ','.join(todo[i:i + 30]), f'taxa_{i}')['results']:
            curated[t['id']] = [p['photo'] for p in t.get('taxon_photos', [])]
    def one(b):
        c, tid = b['code'], ids[b['code']]
        base = dict(taxon_id=tid, quality_grade='research', order_by='votes', photo_license=','.join(OPEN))
        rows = get('observations', f'ph_{c}', per_page=40, place_id=AUSTRALIA, **base)['results']
        if len(rows) < 6: rows = rows + get('observations', f'phw_{c}', per_page=20, **base)['results']
        if c in DIMORPHIC or any('emale' in p['label'] for p in b['photos']):
            rows = rows + get('observations', f'fem_{c}', per_page=6, place_id=AUSTRALIA, term_id=9, term_value_id=10, **base)['results']
        rows = [p for o in rows for p in from_obs(o)]
        top = [dict(pid=p['id'], url=re.sub(r'/(original|medium|square|small)\.', '/large.', p.get('medium_url') or p['url']), by=p['attribution'],
                    lic=p['license_code'], src=f"https://www.inaturalist.org/photos/{p['id']}", sex='', age='', user='')
               for p in curated.get(tid, []) if p.get('license_code') in OPEN and 'inaturalist-open-data' in (p.get('medium_url') or p['url'])]
        photos = []; seen = set()
        def take(lst, k):
            for p in lst:
                if k <= 0: break
                if p['pid'] not in seen: seen.add(p['pid']); photos.append(p); k -= 1
        take(top, 3)
        take([p for p in rows if p['sex'] == 'female' and p['age'] != 'juvenile'], 2)
        take([p for p in rows if p['sex'] == 'male' and p['age'] != 'juvenile'], 1)
        take([p for p in rows if p['age'] != 'juvenile'], 9 - len(photos))
        sq = dict(taxon_id=tid, quality_grade='research', order_by='votes', sounds='true', sound_license=','.join(OPEN), per_page=30)
        rs = get('observations', f'sn_{c}', place_id=AUSTRALIA, **sq)['results']
        if len(rs) < 5: rs = rs + get('observations', f'snw_{c}', **sq)['results']
        calls = {s['id']: dict(sid=s['id'], url=s['file_url'], by=s['attribution'], lic=s['license_code'], src=f"https://www.inaturalist.org/observations/{o['id']}")
                 for o in rs for s in o.get('sounds', []) if s.get('license_code') in OPEN and s.get('file_url')}
        return c, dict(photos=photos, calls=list(calls.values())[:5])
    out = {}
    with ThreadPoolExecutor(5) as ex:
      for n, (c, r) in enumerate(ex.map(one, birds)):
        out[c] = r
        if n % 25 == 0: json.dump(out, open(f'{W}/cand.json', 'w'), ensure_ascii=False, indent=0); print(n, c, flush=True)
    json.dump(out, open(f'{W}/cand.json', 'w'), ensure_ascii=False, indent=0)
    print('species', len(out), 'with <3 photos', [c for c, v in out.items() if len(v['photos']) < 3], 'with a call', sum(bool(v['calls']) for v in out.values()))

LICENCE = {'cc-by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'), 'cc0': ('CC0', 'https://creativecommons.org/publicdomain/zero/1.0/')}
XC_VERSION = '4.0'

def fetch(url, path):
    if not os.path.exists(path):
        subprocess.run(['curl', '-sSfL', '--retry', '3', '--max-time', '90', '-o', path + '.t', url], check=True)
        os.replace(path + '.t', path)

def strip(job):
    from PIL import Image, ImageOps
    code, photos = job; ims = []
    for p in photos:
        f = f"{W}/lg/{re.search(r'photos/([0-9]+)/', p['url']).group(1)}"; fetch(p['url'], f)
        ims.append(ImageOps.fit(ImageOps.exif_transpose(Image.open(f)).convert('RGB'), (800, 600), centering=(0.5, 0.4)))
    s = Image.new('RGB', (800 * len(ims), 600))
    for i, im in enumerate(ims): s.paste(im, (800 * i, 0))
    s.save(f'site/img/{code}.jpg', quality=76, optimize=True, progressive=True)

def clip(job):
    code, c = job; f = f"{W}/au/{c['id']}"; fetch(c['url'], f)
    subprocess.run(['ffmpeg', '-y', '-nostdin', '-loglevel', 'error', '-ss', str(c['start']), '-t', '18', '-i', f, '-map', '0:a:0', '-map_metadata', '-1', '-ac', '1', '-ar', '44100',
                    '-af', f"highpass=f={c.get('highpass', 150)}," + 'loudnorm=I=-18:TP=-2,afade=t=in:d=0.1,areverse,afade=t=in:d=0.6,areverse', '-b:a', '64k', f'site/snd/{code}.mp3'], check=True)

def build(birds):
    os.makedirs(f'{W}/lg', exist_ok=True); os.makedirs(f'{W}/au', exist_ok=True)
    pick = json.load(open('scripts/media_choices.json'))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(strip, [(c, v['photos']) for c, v in pick.items() if v['photos']]))
        list(ex.map(clip, [(c, v['call']) for c, v in pick.items() if v.get('call')]))
    rows = []
    for b in birds:
        c = b['code']; v = pick[c]
        if v['photos']:
            b['photos'] = [dict(by=p['by'], lic=LICENCE[p['lic']][0], src=p['src'], label=p['label']) for p in v['photos']]
            b['nPhotos'] = len(b['photos'])
        else:
            for p in b['photos']: p.update(nc=True, by=re.sub(r'^\(c\) ([^,]+),.*$', r'\1', p['by'], flags=re.S), lic=p.get('lic') or 'CC BY-NC 4.0')
        if v.get('call'):
            k = v['call']
            for f in ('soundType', 'soundId'): b.pop(f, None)
            b.update(sound=f'snd/{c}.mp3', soundBy=k['by'], soundLic=LICENCE[k['lic']][0], soundSrc=k['src'])
        elif b.get('sound') and 'soundId' in b:  # kept from the first version of the game
            i = b.pop('soundId'); b.pop('soundType', None); l = b['soundLic']
            b['soundSrc'] = f"https://www.inaturalist.org/sounds/{i[4:]}" if i.startswith('inat') else f'https://xeno-canto.org/{i}'
            b['soundLic'] = f'CC {l} {XC_VERSION}' if l else 'CC0'
        if b.get('sound'):
            if 'NC' in b['soundLic']: b['soundNc'] = True
            else: b.pop('soundNc', None)
        for i, p in enumerate(b['photos'], 1):
            rows.append([c, b['name'], f'photo {i}', p['by'], p.get('lic', ''), p.get('src', ''), 'cropped', 'no' if p.get('nc') else 'yes'])
        if b.get('sound'): rows.append([c, b['name'], 'call', b['soundBy'], b['soundLic'], b['soundSrc'], 'trimmed, volume evened', 'no' if b.get('soundNc') else 'yes'])
    json.dump(birds, open('site/birds.json', 'w'), ensure_ascii=False)
    with open('rights-register.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(['code', 'bird', 'item', 'creator', 'licence', 'source', 'changes made', 'cleared for a paid app']); w.writerows(rows)
    print(len(rows), 'items;', sum(r[-1] == 'no' for r in rows), 'not cleared')

if __name__ == '__main__':
    cmd, W = sys.argv[1], sys.argv[2]
    os.makedirs(f'{W}/c', exist_ok=True)
    {'find': find, 'build': build}[cmd](json.load(open('site/birds.json')))
