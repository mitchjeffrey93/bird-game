import json, os, glob, re, subprocess, urllib.request, collections, io, time
from PIL import Image
UA={'User-Agent':'BirdMemoryGamePrototype/0.1 (personal hobby project)'}
au={t['speciesCode']:t for t in json.load(open('tax_au.json'))}
birds=json.load(open('seq_birds.json')); snd=json.load(open('seq_sounds.json'))
# months / councils present
months=collections.defaultdict(set); areas=collections.defaultdict(set)
for f in glob.glob('cache/data_obs_AU-QLD-*'):
    m=re.search(r'AU-QLD-(\w+)_historic_2025_(\d+)_',f); 
    for o in json.load(open(f)): months[o['speciesCode']].add(int(m.group(2))); areas[o['speciesCode']].add(m.group(1))
os.makedirs('site/img',exist_ok=True); os.makedirs('site/snd',exist_ok=True)
MN='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def dl(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
        except Exception as e: print('retry',u,e); time.sleep(5*(i+1))
def short(d):
    if not d: return d
    ss=re.split(r'(?<=[a-z\)])\. (?=[A-Z])',d.strip()); o=''
    for x in ss:
        if o and len(o)+len(x)>380: break
        o+=(x if x.endswith('.') else x+'. ')
    return o.strip()
out=[]
for rank,b in enumerate(birds,1):
    c=b['code']; t=au[c]
    rec={'code':c,'rank':rank,'name':b['name'],'sci':b['sci'],'family':b['family'],'order':t.get('order'),'desc':short(b.get('desc'))}
    if b.get('photo'):
        p=f'site/img/{c}.jpg'
        if not os.path.exists(p):
            d=open(f'raw/{c}.img','rb').read() if os.path.exists(f'raw/{c}.img') else None
            if d:
                im=Image.open(io.BytesIO(d)).convert('RGB'); im.thumbnail((900,900)); im.save(p,quality=78,optimize=True)
        if os.path.exists(p): rec.update(photo=f'img/{c}.jpg',photoBy=b.get('photoBy'),photoLic=b.get('photoLicense'))
    pk=(snd.get(c) or {}).get('pick') or []
    if pk:
        s=pk[0]; p=f'site/snd/{c}.mp3'
        if not os.path.exists(p):
            d=open(f'raw/{c}.aud','rb').read() if os.path.exists(f'raw/{c}.aud') else None
            if d:
                open('tmp_audio','wb').write(d)
                subprocess.run(['ffmpeg','-y','-loglevel','error','-i','tmp_audio','-t','20','-ac','1','-b:a','64k','-af','afade=t=out:st=18:d=2',p])
        if os.path.exists(p): rec.update(sound=f'snd/{c}.mp3',soundBy=s['rec'],soundType=s['type'],soundLic=s['lic'].split('/')[-3].upper(),soundId=s['id'])
    mo=sorted(months[c]); n=len(areas[c])
    seas='Seen year-round' if len(mo)>=11 else ('Mostly seen '+', '.join(MN[m-1] for m in mo) if mo else 'Seasonal visitor')
    rec['where']=f"{seas}. Recorded in {n} of 10 SE Queensland council areas, on {round(b['freq']*100)}% of sampled days."
    out.append(rec)
json.dump(out,open('site/birds.json','w'),ensure_ascii=False)
print(len(out), sum('photo' in r for r in out), sum('sound' in r for r in out), sum(bool(r['desc']) for r in out))
