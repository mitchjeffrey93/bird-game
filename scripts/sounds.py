import json, urllib.request, urllib.parse, time, os
XK='YOUR_XENOCANTO_KEY'
au={t['speciesCode']:t for t in json.load(open('tax_au.json'))}
raw=json.load(open('seq_raw.json'));f=raw['freq']
top=sorted(f,key=lambda c:-f[c])[:150]
def secs(l):
    p=[int(x) for x in l.split(':')]; s=0
    for x in p: s=s*60+x
    return s
out={}
for c in top:
    fn=f'cache/xc_{c}.json'
    if not os.path.exists(fn):
        q=f'sp:"{au[c]["sciName"]}" cnt:australia q:">C"'
        u='https://xeno-canto.org/api/3/recordings?'+urllib.parse.urlencode({'query':q,'key':XK,'per_page':100})
        for i in range(4):
            try: d=json.load(urllib.request.urlopen(u,timeout=60)); break
            except Exception as e: print(c,e); time.sleep(5*(i+1)); d={'recordings':[]}
        json.dump(d,open(fn,'w')); time.sleep(1)
    d=json.load(open(fn)); recs=d.get('recordings',[])
    good=[r for r in recs if 3<=secs(r['length'])<=60 and 'nd' not in r['lic'].split('/')[-3]]
    good.sort(key=lambda r:(r['q'],secs(r['length'])))
    out[c]={'n':len(recs),'pick':[{'id':r['id'],'file':r['file'],'type':r['type'],'q':r['q'],'len':r['length'],'lic':r['lic'],'rec':r['rec']} for r in good[:2]]}
json.dump(out,open('seq_sounds.json','w'),indent=1)
print(len(out), sum(1 for v in out.values() if v['pick']))
