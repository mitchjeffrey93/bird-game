# Assembles site/index.html from scripts/head.css, extra.css and game.js. Run from the repo root.
pre = open('site/index.html').read().split('<body>')[0] + '<body>\n'
s = pre + open('scripts/head.css').read() + open('scripts/extra.css').read().rstrip('\n') + '\n</style>\n\n<div class="wrap" id="app">\n  <p class="eyebrow">Loading birds…</p>\n</div>\n\n<script>\n' + open('scripts/game.js').read().rstrip('\n') + '\n</script>\n\n</body>\n</html>\n'
open('site/index.html', 'w').write(s)
