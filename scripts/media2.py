import json, urllib.request, urllib.parse, time, os, re, html
UA={'User-Agent':'BirdMemoryGamePrototype/0.1 (personal hobby project)'}
def get(url,cache=None):
    f='cache/'+cache+'.json' if cache else None
    if f and os.path.exists(f): return json.load(open(f))
    for i in range(5):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60))
            if f: json.dump(d,open(f,'w'))
            time.sleep(1); return d
        except urllib.error.HTTPError as e:
            print(e.code,url); time.sleep(10*(i+1))
au={t['speciesCode']:t for t in json.load(open('tax_au.json'))}
raw=json.load(open('seq_raw.json'));f=raw['freq'];n=raw['samples']
top=sorted(f,key=lambda c:-f[c])[:150]
out=[];ids={}
for c in top:
    t=au[c]; sci=t['sciName']
    r=get('https://api.inaturalist.org/v1/taxa?'+urllib.parse.urlencode({'q':sci,'rank':'species','per_page':3}),'inat_'+c)
    tx=next((x for x in r['results'] if x['name']==sci),None) if r else None
    if not tx and r and r['results']: tx=r['results'][0]; print('fallback',sci,tx['name'])
    rec={'code':c,'name':t['comName'],'sci':sci,'family':t.get('familyComName'),'freq':round(f[c]/n,3)}
    if tx:
        p=tx.get('default_photo') or {}
        rec.update(inatId=tx['id'],photo=(p.get('medium_url') or '').replace('/medium.','/large.'),photoLicense=p.get('license_code'),photoBy=p.get('attribution'))
        ids[tx['id']]=rec
    out.append(rec)
L=list(ids)
for i in range(0,len(L),30):
    chunk=L[i:i+30]
    d=get('https://api.inaturalist.org/v1/taxa/'+','.join(map(str,chunk)),f'inatdetail_{i}')
    for x in d['results']:
        s=x.get('wikipedia_summary') or ''
        s=html.unescape(re.sub('<[^>]+>','',s))
        if x['id'] in ids: ids[x['id']]['desc']=s
json.dump(out,open('seq_birds.json','w'),indent=1)
print(len(out),sum(bool(r.get('photo')) for r in out),sum(bool(r.get('desc')) for r in out))
