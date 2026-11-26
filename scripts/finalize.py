# Applies BirdLife Australia names and labelled (sex/age) photos to site/birds.json, rebuilds photo strips
import json, os, subprocess
from PIL import Image, ImageOps
BLA={"Black-faced Cuckooshrike":"Black-faced Cuckoo-shrike","Grey Shrikethrush":"Grey Shrike-thrush","Little Shrikethrush":"Rufous Shrike-thrush",
"Red-backed Fairywren":"Red-backed Fairy-wren","Superb Fairywren":"Superb Fairy-wren","Variegated Fairywren":"Variegated Fairy-wren",
"Australian Brushturkey":"Australian Brush-turkey","Eastern Cattle-Egret":"Eastern Cattle Egret","Australian Rufous Fantail":"Rufous Fantail",
"Pied Cormorant":"Australian Pied Cormorant","Pacific Koel":"Eastern Koel","Australian Spectacled Monarch":"Spectacled Monarch",
"Australian Pied Oystercatcher":"Pied Oystercatcher","Oriental Dollarbird":"Dollarbird","Crested Tern":"Greater Crested Tern",
"Sahul Brush Cuckoo":"Brush Cuckoo","Sahul Cicadabird":"Common Cicadabird","Little Heron":"Striated Heron","Australian Tern":"Australian Gull-billed Tern",
"Australian Reed Warbler":"Australian Reed-Warbler"}
b=json.load(open('site/birds.json')); sx=json.load(open('sexed.json'))
for r in b:
    if r['name'] in BLA and 'ebirdName' not in r:
        old=r['name']; r['name']=BLA[old]; r['ebirdName']=old
        r['alt']=[a for a in r.get('alt',[]) if a!=r['name']]+[old]
    picks=sx.get(r['code']) or []
    W,H=800,600; ims=[]; photos=[]
    for i,p in enumerate(picks):
        rp=f"raw/{r['code']}_s{i}.img"
        if not os.path.exists(rp) or os.path.getsize(rp)==0:
            subprocess.run(['curl','-sSL','--retry','3','--max-time','90','-o',rp,p['url']])
        try: ims.append(ImageOps.fit(Image.open(rp).convert('RGB'),(W,H),centering=(0.5,0.4))); photos.append({'by':p['by'],'label':p['label']})
        except Exception as e: print('bad',r['code'],e)
    if len(ims)<3:  # top up with earlier unlabelled taxon photos
        for i,p in enumerate(r['photos']):
            if len(ims)>=3: break
            rp=f"raw/{r['code']}.img" if i==0 else f"raw/{r['code']}_{i+1}.img"
            ims.append(ImageOps.fit(Image.open(rp).convert('RGB'),(W,H),centering=(0.5,0.4))); photos.append({'by':p['by'],'label':''})
    s=Image.new('RGB',(W*len(ims),H))
    for i,im in enumerate(ims): s.paste(im,(W*i,0))
    s.save(f"site/img/{r['code']}.jpg",quality=76,optimize=True)
    r['photos']=photos; r['nPhotos']=len(ims); r['strip']=f"img/{r['code']}.jpg"
json.dump(b,open('site/birds.json','w'),ensure_ascii=False)
import collections
print(collections.Counter(p['photos'][0]['label'] for p in b))
