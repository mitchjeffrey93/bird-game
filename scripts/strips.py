# Run after build.py: combines up to 3 photos per bird into one 4:3 strip image (keeps the file count under artifact limits)
import json
from PIL import Image, ImageOps
b=json.load(open('site/birds.json')); W,H=800,600
for r in b:
    srcs=[ImageOps.fit(Image.open(f"raw/{r['code']}.img" if i==0 else f"raw/{r['code']}_{i+1}.img").convert('RGB'),(W,H),centering=(0.5,0.4)) for i in range(len(r['photos']))]
    s=Image.new('RGB',(W*len(srcs),H))
    for i,im in enumerate(srcs): s.paste(im,(W*i,0))
    s.save(f"site/img/{r['code']}.jpg",quality=76,optimize=True); r['strip']=f"img/{r['code']}.jpg"; r['nPhotos']=len(srcs)
json.dump(b,open('site/birds.json','w'),ensure_ascii=False)
