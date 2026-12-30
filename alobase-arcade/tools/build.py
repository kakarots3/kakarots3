"""Builds the three small games and the menu page: python3 tools/build.py
src/games/*.html + src/i18n.js + src/en/*.js + the Baloo 2 font -> one self-contained page per folder.
Each page gets a Content-Security-Policy that allows only its own script (by SHA-256) and no network at all."""
import base64, hashlib, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); rd = lambda *p: open(os.path.join(R, *p), encoding='utf8').read()
RANGE = {'vietnamese': 'U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB', 'latin': 'U+0000-00FF,U+0131,U+2000-206F,U+2122,U+2212'}
font = ''.join("@font-face{font-family:'Baloo 2';font-weight:400 800;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}\n" % (base64.b64encode(open(os.path.join(R, 'src', f'baloo-2-{k}-wght-normal.woff2'), 'rb').read()).decode(), v) for k, v in RANGE.items())
for g in ('tue-dua-xe-toan', 'tue-bay-vao-vu-tru', 'tit-mit-tieng-anh', 'index'):
    h = rd('src', 'games', g + '.html').replace('/*FONT*/', font).replace('/*I18N*/', '\n' + rd('src', 'en', g + '.js') + rd('src', 'i18n.js'))
    js = re.findall(r'<script>(.*?)</script>', h, re.S); assert len(js) == 1
    sha = base64.b64encode(hashlib.sha256(js[0].encode()).digest()).decode()
    h = h.replace('<!--CSP-->', f'''<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{sha}'; style-src 'unsafe-inline'; font-src data:; media-src blob:;{' img-src '+chr(39)+'self'+chr(39)+';' if g=='index' else ''} base-uri 'none'; form-action 'none'">''')
    d = R if g == 'index' else os.path.join(R, g); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(h); print(g, len(h) // 1024, 'KB')
