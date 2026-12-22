# Builds app/www, the copy of the game that goes inside the phone app, from ../site.
# Run from the repo root: python3 app/build_www.py [output folder]
# Leaves out every photo and call that isn't cleared for a paid app, and stops if one slips through.
import json, os, re, shutil, sys

SITE, APP = 'site', 'app'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'app/www'
FONTS = [('Bricolage Grotesque', '@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-opsz-normal.woff2', '500 800'),
         ('Atkinson Hyperlegible', '@fontsource/atkinson-hyperlegible/files/atkinson-hyperlegible-latin-400-normal.woff2', '400'),
         ('Atkinson Hyperlegible', '@fontsource/atkinson-hyperlegible/files/atkinson-hyperlegible-latin-700-normal.woff2', '700')]
cleared = lambda lic: bool(re.fullmatch(r'CC BY(-SA)? \d\.\d|CC0', lic or ''))

birds, no_photo, no_call = [], [], 0
for b in json.load(open(f'{SITE}/birds.json')):
    if any(p.get('nc') for p in b['photos']):
        no_photo.append(b['name'])
        continue
    if b.pop('soundNc', None):
        no_call += 1
        b['sound'] = None
        for k in ('soundBy', 'soundLic', 'soundSrc'):
            b.pop(k, None)
    bad = [p['lic'] for p in b['photos'] if not cleared(p['lic'])] + ([b['soundLic']] if b.get('sound') and not cleared(b['soundLic']) else [])
    if bad:
        sys.exit(f"{b['name']} has media that isn't cleared for a paid app: {bad}")
    birds.append(b)

shutil.rmtree(OUT, ignore_errors=True)
for d in ('img', 'snd', 'fonts'):
    os.makedirs(f'{OUT}/{d}')
for b in birds:
    for f in filter(None, (b['strip'], b.get('sound'))):
        shutil.copy(f'{SITE}/{f}', f'{OUT}/{f}')
json.dump(birds, open(f'{OUT}/birds.json', 'w'), ensure_ascii=False, separators=(',', ':'))
shutil.copy(f'{SITE}/daily.json', OUT)
shutil.copy(f'{APP}/web/app.js', OUT)

faces = ''
for family, src, weight in FONTS:
    name = os.path.basename(src)
    shutil.copy(f'{APP}/node_modules/{src}', f'{OUT}/fonts/{name}')
    faces += f"@font-face{{font-family:'{family}';src:url(fonts/{name}) format('woff2');font-weight:{weight}}}\n"

page = open(f'{SITE}/index.html').read()
page, links = re.subn(r'<link [^>]*fonts\.googleapis\.com[^>]*>\n', '', page)
scripts = page.count('\n<script>\n')
if (links, scripts) != (2, 1):
    sys.exit(f'site/index.html has changed shape: {links} font links and {scripts} scripts, expected 2 and 1')
page = page.replace('\n<script>\n', '\n<script src="app.js"></script>\n<script>\n')
page = page.replace('<style>\n', '<style>\n' + faces + 'body{-webkit-text-size-adjust:100%;-webkit-tap-highlight-color:transparent}\nbutton,.photo,.eyebrow{-webkit-user-select:none;user-select:none}\n', 1)
open(f'{OUT}/index.html', 'w').write(page)

print(f'{len(birds)} birds, {sum(1 for b in birds if b.get("sound"))} with a call. '
      f'Left out {no_call} calls and {len(no_photo)} birds without a cleared photo: {", ".join(no_photo) or "none"}.')
