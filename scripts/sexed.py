import json, urllib.request, urllib.parse, time, os
UA={'User-Agent':'BirdMemoryGamePrototype/0.1 (personal hobby project)'}
LIC='cc-by,cc-by-nc,cc0,cc-by-sa,cc-by-nc-sa'
def get(url,cache):
    f='cache/'+cache+'.json'
    if os.path.exists(f): return json.load(open(f))
    for i in range(6):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60)); json.dump(d,open(f,'w')); time.sleep(1); return d
        except Exception as e: print('retry',cache,e,flush=True); time.sleep(10*(i+1))
    return {'results':[]}
Q={'male':(9,11),'female':(9,10),'juv':(1,8),'adult':(1,2)}
def obs(tid,code,k):
    t,v=Q[k]
    u='https://api.inaturalist.org/v1/observations?'+urllib.parse.urlencode(dict(taxon_id=tid,term_id=t,term_value_id=v,quality_grade='research',photo_license=LIC,order_by='votes',per_page=8,place_id=6744))
    out=[]
    for o in get(u,f'ann_{k}_{code}')['results']:
        ann={(a['controlled_attribute_id'],a['controlled_value_id']) for a in o.get('annotations',[])}
        for p in o['photos'][:1]:
            if 'inaturalist-open-data' in p['url'] and p.get('license_code'):
                out.append({'obs':o['id'],'url':p['url'].replace('/square.','/large.'),'by':p['attribution'],'adult':(1,2) in ann,'male':(9,11) in ann,'female':(9,10) in ann,'juv':(1,8) in ann})
    return out
b=json.load(open('seq_birds.json'))
res={}
for r in b:
    c=r['code']; tid=r['inatId']
    M=obs(tid,c,'male'); F=obs(tid,c,'female'); J=obs(tid,c,'juv')
    A=obs(tid,c,'adult') if not M else []
    lab=lambda p: 'Juvenile' if p['juv'] else ('Adult male' if p['male'] and p['adult'] else 'Male' if p['male'] else 'Adult female' if p['female'] and p['adult'] else 'Female' if p['female'] else 'Adult' if p['adult'] else '')
    picks=[]; used=set()
    def take(lst,n=1):
        k=0
        for p in lst:
            if k>=n: break
            if p['obs'] in used: continue
            if lst is M and p['juv']: continue
            used.add(p['obs']); picks.append({**p,'label':lab(p)}); k+=1
    first=[p for p in M if p['adult']]+M if M else A
    take(first)
    take(F); take(J)
    if len(picks)<3: take(F)
    if len(picks)<3: take(M or A,3-len(picks))
    res[c]=picks[:3]
json.dump(res,open('sexed.json','w'),indent=1)
import collections
print(collections.Counter(len(v) for v in res.values()), collections.Counter(tuple(p['label'] for p in v) for v in res.values()).most_common(8))
