import json, urllib.request, urllib.error, collections, time, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(__file__)); from regions import R, areas, days
K=os.environ['EBIRD_KEY']
def fn(u): return 'cache/'+u.replace('/','_').replace('?','_')+'.json'
def get(u):
    f=fn(u)
    if os.path.exists(f): return json.load(open(f))
    i=0
    while i<6:
        i+=1
        try:
            req=urllib.request.Request('https://api.ebird.org/v2/'+u,headers={'X-eBirdApiToken':K})
            d=json.load(urllib.request.urlopen(req,timeout=40)); json.dump(d,open(f,'w')); time.sleep(1); return d
        except urllib.error.HTTPError as e:
            if e.code==429: print('429',time.strftime('%H:%M'),flush=True); time.sleep(120); i-=1; continue
            if e.code in (400,404): json.dump([],open(f,'w')); return []
            print('http',e.code,u,flush=True); time.sleep(3)
        except Exception as e: print('err',u,e,flush=True); time.sleep(3)
    return []
U={k:[f'data/obs/{a}/historic/2025/{m}/{d}?cat=species&rank=mrec' for a in areas(k) for m in range(1,13) for d in days(k)] for k in R if k!='seq'}
todo=[u for v in U.values() for u in v if not os.path.exists(fn(u))]
print('todo',len(todo),flush=True)
if os.environ.get('AGG_ONLY'): todo=[]
done=0
with ThreadPoolExecutor(1) as ex:
    for _ in ex.map(get,todo):
        done+=1
        if done%50==0: print(done,flush=True)
out={}
for k,us in U.items():
    if any(not os.path.exists(fn(u)) for u in us): print('incomplete',k); continue
    cnt=collections.Counter(); months=collections.defaultdict(set); ar=collections.defaultdict(set); n=0
    for u in us:
        a=u.split('/')[2]; m=int(u.split('/')[5]); n+=1
        for o in get(u): cnt[o['speciesCode']]+=1; months[o['speciesCode']].add(m); ar[o['speciesCode']].add(a)
    out[k]={'samples':n,'nareas':len(areas(k)),'freq':cnt,'months':{c:sorted(v) for c,v in months.items()},'areas':{c:len(v) for c,v in ar.items()}}
    print(k,n,len(cnt),flush=True)
json.dump(out,open('regions/freq.json','w'))
