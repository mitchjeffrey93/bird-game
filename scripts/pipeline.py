# Multi-region pipeline.
#   python3 regions/pipeline.py lists            -> regions/lists.json (top 150 per region)
#   python3 regions/pipeline.py media REGION...  -> fetch photos/calls/descriptions for species new to those regions
#   python3 regions/pipeline.py merge REGION...  -> add those regions to site/birds.json (needs hab/id/name entries)
# Keys come from env EBIRD_KEY / XC_KEY. Run from the bird/ folder.
import json, os, sys, re, html, time, subprocess, urllib.request, urllib.parse, collections
from PIL import Image, ImageOps
sys.path.insert(0, os.path.dirname(__file__)); from regions import R, areas
UA = {'User-Agent': 'BirdMemoryGamePrototype/0.1 (personal hobby project)'}
LIC = 'cc-by,cc-by-nc,cc0,cc-by-sa,cc-by-nc-sa'
MN = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
au = {t['speciesCode']: t for t in json.load(open('tax_au.json'))}

def get(url, cache, hdr=UA, wait=1.0):
    f = f'cache/{cache}.json'
    if os.path.exists(f): return json.load(open(f))
    for i in range(6):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=60))
            json.dump(d, open(f, 'w')); time.sleep(wait); return d
        except Exception as e:
            print('retry', cache, e, flush=True); time.sleep(8 * (i + 1))
    return {}

def freqs():
    F = json.load(open('regions/freq.json'))
    if os.path.exists('regions/lists.json'):
        pass
    s = json.load(open('seq_raw.json'))
    F['seq'] = {'samples': s['samples'], 'nareas': 10, 'freq': s['freq']}
    return F

def lists():
    F = freqs(); out = {}
    for k in R:
        if k not in F: continue
        f = F[k]['freq']
        from extra import EXCLUDE
        out[k] = sorted((c for c in f if c in au and au[c]['category'] == 'species' and c not in EXCLUDE), key=lambda c: (-f[c], c))[:150]
    json.dump(out, open('regions/lists.json', 'w'))
    return out

# ---------- media ----------
Q = {'male': (9, 11), 'female': (9, 10), 'juv': (1, 8), 'adult': (1, 2)}
def obs(tid, code, k):
    t, v = Q[k]
    u = 'https://api.inaturalist.org/v1/observations?' + urllib.parse.urlencode(dict(taxon_id=tid, term_id=t, term_value_id=v, quality_grade='research', photo_license=LIC, order_by='votes', per_page=8, place_id=6744))
    out = []
    for o in get(u, f'ann_{k}_{code}').get('results', []):
        ann = {(a['controlled_attribute_id'], a['controlled_value_id']) for a in o.get('annotations', [])}
        for p in o['photos'][:1]:
            if 'inaturalist-open-data' in p['url'] and p.get('license_code'):
                out.append({'obs': o['id'], 'url': p['url'].replace('/square.', '/large.'), 'by': p['attribution'], 'adult': (1, 2) in ann, 'male': (9, 11) in ann, 'female': (9, 10) in ann, 'juv': (1, 8) in ann})
    return out

def lab(p):
    return 'Juvenile' if p['juv'] else ('Adult male' if p['male'] and p['adult'] else 'Male' if p['male'] else 'Adult female' if p['female'] and p['adult'] else 'Female' if p['female'] else 'Adult' if p['adult'] else '')

DROP = json.load(open('regions/drop.json')) if os.path.exists('regions/drop.json') else {}  # code -> photo ids rejected on review (nests, eggs, distant birds)
def photo_picks(tid, c, taxon_photos):
    """Lead with iNaturalist's curated taxon photo (usually a clear adult, male where they differ),
    then the most-voted female and juvenile observations, then more curated photos."""
    M = obs(tid, c, 'male'); F = obs(tid, c, 'female'); J = obs(tid, c, 'juv')
    T = []
    for tp in taxon_photos:
        p = tp.get('photo') or {}
        u = p.get('original_url') or p.get('medium_url') or p.get('url') or ''
        if 'inaturalist-open-data' in u and p.get('license_code'):
            T.append({'url': re.sub(r'/(original|medium|square|small)\.', '/large.', u), 'by': p['attribution'], 'label': '', 'pid': p['id']})
    pid = lambda x: re.search(r'photos/(\d+)/', x['url']).group(1) if re.search(r'photos/(\d+)/', x['url']) else x['url']
    picks = []; used = set()
    def take(lst, label=None, test=lambda p: True):
        for p in lst:
            if pid(p) in used or pid(p) in DROP.get(c, []) or not test(p): continue
            used.add(pid(p)); picks.append({**p, 'pid': pid(p), 'label': label if label is not None else lab(p)}); return True
        return False
    from extra import DIMORPHIC
    dim = c in DIMORPHIC
    take(T[:4], 'Adult male' if dim else 'Adult') or take([p for p in M if p['adult']] + M, None, lambda p: not p['juv'])
    if dim and sum(pid(p) in DROP.get(c, []) for p in F) < 2: take(F, None, lambda p: not p['juv'])
    if not any(pid(p) in DROP.get(c, []) for p in J): take(J)  # a rejected juvenile means skip juveniles, use curated photos
    while len(picks) < 3 and take(T[1:], ''): pass
    return picks[:3]

def secs(l):
    s = 0
    for x in l.split(':'): s = s * 60 + int(x)
    return s

XC_ALT = {'muslor1': 'Glossopsitta concinna', 'grygos1': 'Accipiter novaehollandiae'}  # xeno-canto uses older names
def sound(c, scis):
    if c in XC_ALT: scis = scis + [XC_ALT[c]]
    for j, (sci, cnt) in enumerate([(x, y) for y in (' cnt:australia', '') for x in scis]):
        q = f'sp:"{sci}"{cnt} q:">C"'
        u = 'https://xeno-canto.org/api/3/recordings?' + urllib.parse.urlencode({'query': q, 'key': os.environ['XC_KEY'], 'per_page': 100})
        d = get(u, f'xc_{c}' if j == 0 else f'xc{j}_{c}')
        good = [r for r in d.get('recordings', []) if r.get('file') and 3 <= secs(r['length']) <= 180 and 'nd' not in r['lic'].split('/')[-3]]
        good.sort(key=lambda r: (r['q'], abs(secs(r['length']) - 25)))
        if good: return good[0]
    return None

def inat_sound(c, tid):
    u = f'https://api.inaturalist.org/v1/observations?taxon_id={tid}&sounds=true&quality_grade=research&per_page=30&order_by=votes&place_id=6744'
    d = get(u, f'inatsnd_{c}')
    if not d.get('results'):
        d = get(u.replace('&place_id=6744', ''), f'inatsnd2_{c}')
    for o in d.get('results', []):
        for s in o.get('sounds', []):
            lic = s.get('license_code') or ''
            if lic and 'nd' not in lic and s.get('file_url'):
                return {'file': s['file_url'], 'rec': (s.get('attribution') or '').replace('(c) ', '').split(', some rights')[0],
                        'type': 'iNaturalist', 'lic': f'https://creativecommons.org/licenses/{lic[3:]}/4.0/', 'id': f"inat{s['id']}"}
    return None

def short(d):
    if not d: return d
    ss = re.split(r'(?<=[a-z\)])\. (?=[A-Z])', d.strip()); o = ''
    for x in ss:
        if o and len(o) + len(x) > 380: break
        o += (x if x.endswith('.') else x + '. ')
    return o.strip()

def curl(url, path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        subprocess.run(['curl', '-sSL', '--retry', '3', '--max-time', '90', '-o', path, url])

def media(codes):
    for c in codes:
        try: media1([c])
        except Exception as e: print('FAILED', c, e, flush=True)

def media1(codes):
    os.makedirs('regions/media', exist_ok=True)
    for c in codes:
        mf = f'regions/media/{c}.json'
        if os.path.exists(mf) and (json.load(open(mf)).get('sound') or os.environ.get('SKIP_SOUND')): continue
        t = au[c]; sci = t['sciName']
        r = get('https://api.inaturalist.org/v1/taxa?' + urllib.parse.urlencode({'q': sci, 'rank': 'species', 'per_page': 3}), 'inat_' + c)
        res = r.get('results', [])
        tx = next((x for x in res if x['name'] == sci), None) or next((x for x in res if sci in (x.get('matched_term') or '')), None) or (res[0] if res else None)
        if not tx: print('NO TAXON', c, sci, flush=True); continue
        det = (get(f'https://api.inaturalist.org/v1/taxa/{tx["id"]}', f'inattaxon_{c}').get('results') or [{}])[0]
        desc = html.unescape(re.sub('<[^>]+>', '', det.get('wikipedia_summary') or ''))
        picks = photo_picks(tx['id'], c, det.get('taxon_photos', []))
        W, H = 800, 600; ims = []; photos = []
        for i, p in enumerate(picks):
            rp = 'raw/p_' + re.sub(r'\W', '_', p['url'].split('photos/')[-1]) + '.img'; curl(p['url'], rp)
            try: ims.append(ImageOps.fit(Image.open(rp).convert('RGB'), (W, H), centering=(0.5, 0.4))); photos.append({'by': p['by'], 'label': p['label'], 'pid': p['pid']})
            except Exception as e: print('bad photo', c, e)
        rec = {'code': c, 'name': t['comName'], 'sci': sci, 'family': t.get('familyComName'), 'order': t.get('order'), 'desc': short(desc), 'inat': tx['id'], 'inatName': tx['name']}
        if ims:
            s = Image.new('RGB', (W * len(ims), H))
            for i, im in enumerate(ims): s.paste(im, (W * i, 0))
            s.save(f'site/img/{c}.jpg', quality=76, optimize=True)
            rec.update(photos=photos, nPhotos=len(ims), strip=f'img/{c}.jpg')
        sr = sound(c, list(dict.fromkeys([sci, tx['name']]))) or inat_sound(c, tx['id'])
        if sr:
            ra = f'raw/{c}.aud'; curl(sr['file'], ra); p = f'site/snd/{c}.mp3'
            if not os.path.exists(p):
                subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', ra, '-t', '20', '-ac', '1', '-b:a', '64k', '-af', 'afade=t=out:st=18:d=2', p])
            if os.path.exists(p):
                rec.update(sound=f'snd/{c}.mp3', soundBy=sr['rec'], soundType=sr['type'], soundLic=sr['lic'].split('/')[-3].upper(), soundId=sr['id'])
        json.dump(rec, open(mf, 'w'), ensure_ascii=False)
        print(c, len(photos), [p['label'] for p in photos], 'snd' if sr else 'NO SOUND', 'desc' if desc else 'NO DESC', flush=True)

# ---------- merge ----------
def where(k, c, F):
    f = F[k]; mo = f['months'].get(c, []); n = f['areas'].get(c, 0); N = f['nareas']; name = R[k][0]
    seas = 'Seen year-round' if len(mo) >= 11 else 'Seen most of the year' if len(mo) >= 8 else ('Mostly seen ' + ', '.join(MN[m - 1] for m in mo) if mo else 'Seasonal visitor')
    pct = round(100 * f['freq'][c] / f['samples'])
    place = f'in {name}' if N == 1 else f'in {n} of {N} areas of {name}'
    return f"{seas}. Recorded {place}, on {max(pct,1)}% of sampled days."

def merge(regs):
    from extra import NAMES, HAB, IDF, DESC  # hand-written: BirdLife names, habitat tags, key features
    F = freqs(); L = json.load(open('regions/lists.json'))
    B = json.load(open('site/birds.json')); by = {b['code']: b for b in B}
    for b in B:  # SEQ data from the original single-region build
        if 'reg' not in b: b['reg'] = {'seq': {'r': b['rank'], 'w': b['where']}}
        for k in ('rank', 'where'): b.pop(k, None)
    miss = []
    for k in regs:
        for c in [x for x in by if k in by[x]['reg']]: del by[c]['reg'][k]
        for rank, c in enumerate(L[k], 1):
            if c not in by:
                mf = f'regions/media/{c}.json'
                if not os.path.exists(mf): miss.append(c); continue
                m = json.load(open(mf))
                if not m.get('strip'): print('no photo, skipped', c); continue
                if c not in HAB or c not in IDF: miss.append(c); continue
                for x in ('inat', 'inatName'): m.pop(x, None)
                for ph in m['photos']: ph.pop('pid', None)
                if c in NAMES:
                    m['ebirdName'] = m['name']; m['name'] = NAMES[c]; m['alt'] = [m['ebirdName']]
                m['desc'] = m.get('desc') or DESC.get(c, '')
                m['hab'] = list(HAB[c]); m['id'] = IDF[c]; m['reg'] = {}
                by[c] = m; B.append(m)
            by[c]['reg'][k] = {'r': rank, 'w': where(k, c, F)}
    if miss: print('MISSING hand data / media:', ' '.join(miss)); return
    B = [b for b in B if b['reg']]
    json.dump(B, open('site/birds.json', 'w'), ensure_ascii=False)
    print(len(B), 'species;', {k: sum(k in b['reg'] for b in B) for k in R})

if __name__ == '__main__':
    cmd, regs = sys.argv[1], sys.argv[2:]
    if cmd == 'lists': L = lists(); print({k: len(v) for k, v in L.items()})
    elif cmd == 'media':
        L = json.load(open('regions/lists.json')); have = {b['code'] for b in json.load(open('site/birds.json'))}
        media([c for k in regs for c in L[k] if c not in have])
    elif cmd == 'merge': merge(regs)
