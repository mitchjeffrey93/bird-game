# usage: python3 regions/drop.py code:slot[,slot] ...  -> records rejected photos and clears media so they rebuild
import json, os, sys
D = json.load(open('regions/drop.json')) if os.path.exists('regions/drop.json') else {}
for a in sys.argv[1:]:
    c, sl = a.split(':'); m = json.load(open(f'regions/media/{c}.json'))
    for i in map(int, sl.split(',')): D.setdefault(c, []).append(m['photos'][i]['pid'])
    os.remove(f'regions/media/{c}.json')
json.dump(D, open('regions/drop.json', 'w'), indent=0)
