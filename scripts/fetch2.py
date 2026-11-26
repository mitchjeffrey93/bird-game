import json, urllib.request, urllib.error, collections, time, os
K='YOUR_EBIRD_KEY'
R=['BRI','GOL','IPS','LOV','LOG','MRB','RED','SCE','SOM','SUN']
def get(u):
    f='cache/'+u.replace('/','_').replace('?','_')+'.json'
    if os.path.exists(f): return json.load(open(f))
    for i in range(6):
        try:
            req=urllib.request.Request('https://api.ebird.org/v2/'+u,headers={'X-eBirdApiToken':K})
            d=json.load(urllib.request.urlopen(req,timeout=60)); json.dump(d,open(f,'w')); time.sleep(0.5); return d
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(5*(i+1)); continue
            raise
    raise Exception('gave up '+u)
dates=[(2025,m,d) for m in range(1,13) for d in (1,15)]
cnt=collections.Counter(); n=0
for r in R:
    for y,m,d in dates:
        try: res=get(f'data/obs/AU-QLD-{r}/historic/{y}/{m}/{d}?cat=species&rank=mrec'); n+=1
        except Exception as e: print(e); continue
        cnt.update({o['speciesCode'] for o in res})
raw=json.load(open('seq_raw.json'))
raw['freq']=cnt; raw['samples']=n
json.dump(raw,open('seq_raw.json','w'))
print(n,len(cnt))
