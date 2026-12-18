#!/usr/bin/env python3
"""Redirect per i QR code.

Genera, da src/redirects.json:
  q/index.html          pagina indice con tutte le voci (per un QR "generico")
  q/<codice>/index.html redirect immediato alla pagina della voce
  404.html              un codice sconosciuto sotto q/ porta all'indice

Ogni QR stampato punta a  <base_url>q/<codice>/  : per cambiare dove porta
un QR già stampato basta modificare la destinazione in src/redirects.json
e rilanciare lo script.

Uso:
  python3 build_qr.py                 # genera i redirect
  python3 build_qr.py --qr tostate    # genera anche qr/<codice>.png/.svg (richiede segno)
  python3 build_qr.py --qr all        # QR per tutte le voci
"""
import html, json, os, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(ROOT, 'src/redirects.json'), encoding='utf-8'))
BASE = CFG['base_url'].rstrip('/') + '/'
CODES = CFG['codes']
LOGO = 'https://gentilanga.it/wp-content/uploads/2024/06/logo-GentiLanga-web.png'
if os.path.exists(os.path.join(ROOT, 'img/logo-GentiLanga-web.png')):
    LOGO = None  # usa il file locale (percorso relativo calcolato sotto)

REDIRECT = '''<!DOCTYPE html>
<html lang="it-IT">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{label} | GentiLanga</title>
<link rel="canonical" href="{abs}">
<meta http-equiv="refresh" content="0; url={rel}">
<script>location.replace({rel_js} + location.hash);</script>
<style>body{{font-family:'EB Garamond',Georgia,serif;color:#666;text-align:center;padding:40px 20px}}a{{color:#e09900}}</style>
</head>
<body>
<p>Stai per essere reindirizzato a <a href="{rel}">{label}</a>…</p>
</body>
</html>
'''

HUB = '''<!DOCTYPE html>
<html lang="it-IT">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>GentiLanga – Scopri i nostri prodotti</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400..800;1,400..800&amp;display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box}}
body{{margin:0;font-family:'EB Garamond',Georgia,serif;font-weight:500;color:#666;background:#fff;
  -webkit-font-smoothing:antialiased}}
.wrap{{max-width:520px;margin:0 auto;padding:28px 22px 48px;text-align:center}}
.logo img{{width:170px;height:auto}}
h1{{color:#5d3b20;font-weight:500;font-size:34px;line-height:1.2;margin:22px 0 4px}}
.sub{{font-size:19px;margin:0 0 26px}}
ul{{list-style:none;margin:0;padding:0;display:grid;gap:12px}}
a.item{{display:block;padding:14px 18px;border:1px solid rgba(0,0,0,.12);border-radius:40px;
  color:#333;font-size:21px;text-decoration:none;transition:all .3s ease;
  opacity:0;transform:translateY(12px);animation:in .6s ease-out forwards}}
a.item:hover,a.item:focus{{background:#5d3b20;color:#e09900;border-color:#5d3b20}}
@keyframes in{{to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{a.item{{animation:none;opacity:1;transform:none}}}}
.foot{{margin-top:34px;font-size:16px;font-style:italic;line-height:1.5}}
</style>
</head>
<body>
<div class="wrap">
 <a class="logo" href="../index.html"><img src="{logo}" alt="GentiLanga"></a>
 <h1>“Nocciola Piemonte IGP” delle Langhe</h1>
 <p class="sub">Scegli cosa vuoi scoprire</p>
 <ul>
{items}
 </ul>
 <p class="foot">Gentilanga di Domenico Boffa<br>Via Fiori 33a – Trezzo Tinella CN</p>
</div>
</body>
</html>
'''

NOT_FOUND = '''<!DOCTYPE html>
<html lang="it-IT">
<head>
<meta charset="UTF-8">
<meta name="robots" content="noindex">
<title>Pagina non trovata | GentiLanga</title>
<script>
// Un codice QR sconosciuto (…/q/xyz/) porta all'indice dei QR, il resto alla home.
(function () {{
  var base = {base_path_js};
  var p = location.pathname;
  var i = p.indexOf(base);
  var root = i >= 0 ? p.slice(0, i + base.length) : '/';
  var rest = i >= 0 ? p.slice(i + base.length) : p.replace(/^\\//, '');
  location.replace(root + (rest.indexOf('q/') === 0 ? 'q/' : 'index.html'));
}})();
</script>
</head>
<body><p>Pagina non trovata. <a href="{base_path}index.html">Vai alla home</a></p></body>
</html>
'''


def build():
    qdir = os.path.join(ROOT, 'q')
    if os.path.isdir(qdir):
        shutil.rmtree(qdir)
    os.makedirs(qdir)
    items = []
    for n, (code, v) in enumerate(CODES.items()):
        d = os.path.join(qdir, code)
        os.makedirs(d)
        rel = '../../' + v['target']
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(REDIRECT.format(
            label=html.escape(v['label']), rel=html.escape(rel), rel_js=json.dumps(rel),
            abs=html.escape(BASE + v['target'])))
        if code != 'home':
            items.append('  <li><a class="item" style="animation-delay:%dms" href="../%s">%s</a></li>'
                         % (60 * len(items), html.escape(v['target']), html.escape(v['label'])))
    logo = LOGO or '../img/logo-GentiLanga-web.png'
    open(os.path.join(qdir, 'index.html'), 'w', encoding='utf-8').write(
        HUB.format(logo=logo, items='\n'.join(items)))
    base_path = '/' + BASE.split('://', 1)[1].split('/', 1)[1]  # es. /sito-prova-irene/
    open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(
        NOT_FOUND.format(base_path=html.escape(base_path), base_path_js=json.dumps(base_path)))
    print('Redirect creati: q/ (indice) +', ', '.join('q/%s/' % c for c in CODES))


def make_qr(codes):
    import segno
    out = os.path.join(ROOT, 'qr')
    os.makedirs(out, exist_ok=True)
    for code in codes:
        url = BASE + 'q/' if code == 'indice' else BASE + 'q/%s/' % code
        qr = segno.make(url, error='h')  # correzione alta: resiste a stampa rovinata
        name = 'qr-%s' % code
        qr.save(os.path.join(out, name + '.png'), scale=20, border=4, dark='#5d3b20', light='#ffffff')
        qr.save(os.path.join(out, name + '.svg'), scale=10, border=4, dark='#5d3b20', light='#ffffff')
        print('QR %-10s -> %s  (qr/%s.png, .svg)' % (code, url, name))


if __name__ == '__main__':
    build()
    if '--qr' in sys.argv:
        arg = sys.argv[sys.argv.index('--qr') + 1] if len(sys.argv) > sys.argv.index('--qr') + 1 else 'indice'
        make_qr(list(CODES) + ['indice'] if arg == 'all' else arg.split(','))
