"""Writes site/daily.json: the 10 birds for each day of the daily game. Run from the repo root.

The list is fixed in a file, not worked out in the page, so everyone gets the same birds even if
birds.json changes. Days already in the file are never changed; running this again only adds days
to reach DAYS. Each day is 4 common, 4 medium and 2 tricky birds, in that order:
  common = a regular (top 60) in 3 or more regions, medium = in 1 or 2, tricky = in none.
The medium and tricky birds each come from a different state, and no family appears twice in a day.
"""
import json, os, random
from collections import Counter

START, DAYS, OUT = '2026-12-22', 730, 'site/daily.json'
STATE = dict(seq='QLD', wettropics='QLD', outbackqld='QLD', sydney='NSW', northcoast='NSW', inlandnsw='NSW',
             canberra='NSW', melbourne='VIC', regionalvic='VIC', tas='TAS', adelaide='SA', outbacksa='SA',
             perth='WA', kimberley='WA', topend='NT', redcentre='NT')  # ACT counts with NSW
STATES = sorted(set(STATE.values()))

birds = [b for b in json.load(open('site/birds.json')) if b.get('sound') and b.get('strip')]
fam = {b['code']: b['family'] for b in birds}
regular = {b['code']: {STATE[k] for k, v in b['reg'].items() if v['r'] <= 60} for b in birds}
n_regular = {b['code']: sum(v['r'] <= 60 for v in b['reg'].values()) for b in birds}
# A tricky bird belongs to the state where it ranks highest.
home = {b['code']: {STATE[min(b['reg'], key=lambda k: b['reg'][k]['r'])]} for b in birds}
codes = sorted(fam)
common = [c for c in codes if n_regular[c] >= 3]
medium = [c for c in codes if 1 <= n_regular[c] <= 2]
tricky = [c for c in codes if n_regular[c] == 0]

days = json.load(open(OUT))['days'] if os.path.exists(OUT) else []
last = {c: i for i, day in enumerate(days) for c in day}

for i in range(len(days), DAYS):
    rng = random.Random(f'name-that-bird-{i}')
    day, used = [], set()
    def add(pool, states=None):
        """Add the longest-unused bird whose family, and state if given, isn't in the day yet."""
        free = [c for c in pool if fam[c] not in {fam.get(d) for d in day} and (not states or states[c] - used)]
        c = min(free, key=lambda c: (last.get(c, -999), rng.random()))
        if states: used.add(rng.choice(sorted(states[c] - used)))
        day.append(c)
        last[c] = i
    for _ in range(4): add(common)
    for _ in range(4): add(medium, regular)
    for _ in range(2): add(tricky, home)
    days.append(day)

with open(OUT, 'w') as f:
    f.write('{"start":"%s","days":[\n' % START + ',\n'.join(json.dumps(d, separators=(',', ':')) for d in days) + '\n]}\n')

# Check the result
gaps, seen = [], {}
for i, day in enumerate(days):
    assert len(set(day)) == 10
    for c in day:
        if c in seen: gaps.append((i - seen[c], c))
        seen[c] = i
use = Counter(c for d in days for c in d)
print(len(common), 'common', len(medium), 'medium', len(tricky), 'tricky;', len(days), 'days,', len(use), 'birds used')
print('soonest repeats:', sorted(gaps)[:5], '; most used:', use.most_common(3))
