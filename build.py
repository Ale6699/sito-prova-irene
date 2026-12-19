#!/usr/bin/env python3
"""Genera le pagine statiche del sito GentiLanga da src/data.json.

Uso:  python3 build.py
Le immagini vengono prese da img/<nome file> se presenti, altrimenti
vengono caricate dall'indirizzo originale (wp-content/uploads).
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(ROOT, 'src/data.json'), encoding='utf-8'))
IMAGES = json.load(open(os.path.join(ROOT, 'src/images.json'), encoding='utf-8'))
REMOTE = 'https://gentilanga.it/wp-content/uploads/'

PRODUCTS = ['nocciole-tostate', 'nocciole-salate', 'nocciole-crude',
            'nocciole-cioccolato-al-latte', 'nocciole-cioccolato-fondente',
            'nocciole-cioccolato-bianco', 'granella-di-nocciole',
            'pasta-di-nocciole', 'farina-di-nocciole']
PRODUCT_NAMES = ['Nocciole tostate', 'Nocciole salate', 'Nocciole crude',
                 'Nocciole cioccolato al latte', 'Nocciole cioccolato fondente',
                 'Nocciole cioccolato bianco', 'Granella di nocciole',
                 'Pasta di nocciole', 'Farina di nocciole']
# link dei blurb della griglia prodotti, nell'ordine in cui compaiono
GRID_LINKS = PRODUCTS
# larghezza dell'immagine nei blurb (come nell'originale)
# (desktop, tablet, telefono)
BLURB_IMG_W = {'Nocciole.jpg': ('70%', '170px', '140px'), 'nocciole-salate.jpg': ('90%', '230px', '180px'),
               'nocciole-crude.jpg': ('80%', '170px', '140px'), 'nocciole-cioccolato-latte.jpg': ('75%', '180px', '150px'),
               'nocciole-cioccolato-fondente.jpg': ('80%', '200px', '170px'),
               'Nocciole-cioccolato-bianco.jpg': ('90%', '200px', '180px'), 'granella-nocciole.jpg': ('90%', '230px', '180px'),
               'pasta-di-nocciole.jpg': ('100%', '230px', '180px'), 'farina-nocciole.jpg': ('90%', '230px', '180px')}


def img(name):
    if os.path.exists(os.path.join(ROOT, 'img', name)):
        return 'img/' + name
    return REMOTE + IMAGES[name]


def href(u):
    if u.startswith('http') or u.startswith('mailto:') or u.startswith('tel:'):
        return u
    slug = u.strip('/')
    return 'index.html' if not slug else slug + '.html'


def fix_links(s):
    return re.sub(r'href="([^"]*)"', lambda m: 'href="%s"' % href(m.group(1)), s)


def mod_text(m, cls=''):
    h = m['html']
    if '<h1' in h:
        cls = (cls + ' lead').strip()
    return '<div class="mod txt %s">%s</div>' % (cls, fix_links(h))


def mod_button(m, center=False):
    return ('<div class="mod btn-wrap%s"><a class="btn" href="%s">%s</a></div>'
            % (' center' if center else '', href(m['href']), html.escape(m['txt'])))


def mod_image(m, cls='', anim=None):
    a = ' anim %s' % anim if anim else ''
    alt = ''
    return ('<div class="mod %s%s"><img src="%s" alt="%s" width="%s" height="%s" loading="%s"></div>'
            % (cls, a, img(m['src']), alt, m.get('w') or '', m.get('h') or '',
               'eager' if anim == 'transformAnim' else 'lazy'))


def mod_blurb(m, link=None):
    inner = ''
    if m.get('src'):
        w = BLURB_IMG_W.get(m['src'], ('90%', '230px', '180px'))
        inner += ('<div class="b-img" style="--w:%s;--wt:%s;--wm:%s"><img src="%s" alt="%s" loading="lazy"></div>'
                  % (w + (img(m['src']), html.escape(m['h']))))
    inner += '<h4>%s</h4>%s' % (html.escape(m['h']), fix_links(m['d']))
    if link:
        return '<a class="mod blurb" href="%s">%s</a>' % (link, inner)
    return '<div class="mod blurb">%s</div>' % inner


def row(cols_html, gut='g3', extra=''):
    return '<div class="row %s %s">%s</div>' % (gut, extra, ''.join(cols_html))


def col(w, inner, extra=''):
    return '<div class="col c%s%s %s">%s</div>' % (w, ' empty' if not inner else '', extra, inner)


def product_grid(rows, title_html):
    """Sezione 'Scopri tutti i nostri prodotti' (oppure righe card della home)."""
    out = []
    i = 0
    for r in rows:
        cs = []
        for c in r['cols']:
            inner = ''
            for m in c['mods']:
                inner += mod_blurb(m, href('/' + GRID_LINKS[i] + '/'))
                i += 1
            cs.append(col(c['w'], inner))
        out.append(row(cs, 'g2', 'cards'))
    return out


# ------------------------------------------------------------------ pagine

def render_home(p):
    s0, s1, s2 = p['secs']
    r = s0['rows'][0]
    c0, c1 = r['cols']
    hero = row([
        col('1_2', mod_image(c0['mods'][0], 'img-main', 'transformAnim')),
        col('1_2', mod_text(c1['mods'][0]) + mod_text(c1['mods'][1], 'body')),
    ], 'g2')
    body = []
    i = 0
    for rr in s1['rows']:
        kinds = [m['t'] for c in rr['cols'] for m in c['mods']]
        if 'blurb' in kinds:
            cs = []
            for c in rr['cols']:
                inner = ''.join(mod_blurb(m, href('/' + GRID_LINKS[i + k] + '/')) for k, m in enumerate(c['mods']))
                i += len(c['mods'])
                cs.append(col(c['w'], inner))
            body.append(row(cs, 'g2', 'cards'))
        elif kinds == ['button']:
            body.append(row([col('4_4', mod_button(rr['cols'][0]['mods'][0], True))]))
        else:
            cs = [col(c['w'], ''.join(mod_text(m, 'center') for m in c['mods'])) for c in rr['cols']]
            body.append(row(cs))
    a0, a1 = s2['rows']
    t = a1['cols'][0]['mods']
    az = [row([col('4_4', mod_image(a0['cols'][0]['mods'][0], 'img-center', 'zoom'))]),
          row([col('4_4', mod_text(t[0], 'title center') + mod_text(t[1], 'body') + mod_button(t[2], True))])]
    return ('<div class="section hero">%s</div>' % hero +
            '<div class="section s-products">%s</div>' % ''.join(body) +
            '<div class="section s-azienda">%s</div>' % ''.join(az))


def render_product(p):
    s0, s1, s2 = p['secs']
    c0, c1 = s0['rows'][0]['cols']
    im = c0['mods'][0]
    narrow = 'img-main narrow' if im['src'].startswith('vasetto') else 'img-main'
    m = c1['mods']
    hero = row([
        col('3_5', mod_image(im, narrow, 'transformAnim')),
        col('2_5', mod_text(m[0]) + mod_text(m[1], 'body') + mod_button(m[2])),
    ], 'g2')
    head = row([col('4_4', mod_text(s1['rows'][0]['cols'][0]['mods'][0], 'center'))])
    cs = []
    for c in s1['rows'][1]['cols']:
        inner = ''
        for mm in c['mods']:
            inner += mod_blurb(mm) if mm['t'] == 'blurb' else mod_image(mm, 'img-side')
        cs.append(col(c['w'], inner))
    uses = row(cs, 'g3')
    grid_head = row([col('4_4', mod_text(s2['rows'][0]['cols'][0]['mods'][0], 'center'))])
    grid = product_grid(s2['rows'][1:], None)
    return ('<div class="section hero">%s</div>' % hero +
            '<div class="section s-uses" style="padding-top:6px">%s%s</div>' % (head, uses) +
            '<div class="section s-grid">%s%s</div>' % (grid_head, ''.join(grid)))


def render_azienda(p):
    out = ''
    for s in p['secs']:
        r0, r1 = s['rows']
        t = r1['cols'][0]['mods']
        inner = row([col('4_4', mod_image(r0['cols'][0]['mods'][0], 'img-center', 'zoom'))], 'g3', 'top')
        mods = mod_text(t[0], 'title') + mod_text(t[1], 'body')
        if len(t) > 2:
            mods += mod_button(t[2], True)
        inner += row([col('4_4', mods)])
        out += '<div class="section">%s</div>' % inner
    return out


FORM = '''<div class="mod form">
<form id="contact-form" novalidate>
 <div class="field" data-req><fieldset><legend>Nome <span class="req">*</span></legend>
  <div class="half"><div><input type="text" name="nome" placeholder="Nome" aria-label="Nome"></div>
  <div><input type="text" name="cognome" placeholder="Cognome" aria-label="Cognome"></div></div>
  <div class="err">Questo campo è obbligatorio.</div></fieldset></div>
 <div class="field email" data-req><label for="f-email">Email <span class="req">*</span></label>
  <input type="email" id="f-email" name="email"><div class="err">Inserisci un indirizzo email valido.</div></div>
 <div class="field" data-req><label for="f-msg">Messaggio <span class="req">*</span></label>
  <textarea id="f-msg" name="messaggio"></textarea><div class="err">Questo campo è obbligatorio.</div></div>
 <div class="field" data-req><fieldset><legend>Consenso al trattamento dei dati personali <span class="req">*</span></legend>
  <ul><li class="check"><input type="checkbox" id="f-ok" name="consenso"><label for="f-ok">Accetto la Privacy Policy ed i Termini e Condizioni di questo sito internet e presto il consenso al trattamento dei miei dati secondo le finalità espresse nella Privacy Policy</label></li></ul>
  <div class="err">Questo campo è obbligatorio.</div></fieldset></div>
 <button type="submit">Invia</button>
</form>
<div class="form-ok" id="form-ok">Grazie per averci contattato! Ti risponderemo il prima possibile.</div>
</div>'''

MAP = ('<div class="mod"><iframe class="map" loading="lazy" referrerpolicy="no-referrer-when-downgrade" '
       'title="Mappa Gentilanga" src="https://maps.google.com/maps?q=Via%20Fiori%2033a%2C%2012050%20Trezzo%20Tinella%20CN'
       '&amp;z=15&amp;output=embed"></iframe></div>')


def render_contact(p):
    s0, s1 = p['secs']
    a, b = s0['rows'][0]['cols']
    hero = row([
        col('1_2', mod_text(a['mods'][0]) + mod_text(a['mods'][1], 'body') + mod_text(a['mods'][2], 'people')),
        col('1_2', mod_text(b['mods'][0], 'intro') + FORM),
    ], 'g2')
    c, d = s1['rows'][0]['cols']
    visit = row([
        col('2_5', ''.join(mod_text(m) for m in c['mods'])),
        col('3_5', MAP),
    ], 'g2')
    return '<div class="section hero">%s</div><div class="section">%s</div>' % (hero, visit)


# ------------------------------------------------------------------ layout

HEAD = '''<!DOCTYPE html>
<html lang="it-IT">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400..800;1,400..800&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
</head>
<body class="{body}">
<header class="site-header"><div class="row"><a class="logo" href="index.html"><img src="{logo}" alt="logo GentiLanga web" width="400" height="281"></a></div></header>
<main>
'''

FOOT = '''</main>
<footer class="site-footer">
 <div class="row rope"><img src="{rope}" alt="" loading="lazy"></div>
 <div class="row">
  <div class="f-title">Scopri i nostri prodotti</div>
  <ul class="f-menu">{menu1}</ul>
  <div class="f-title small">Approfondisci</div>
  <ul class="f-menu small">{menu2}</ul>
 </div>
 <div class="row notes">
  <p class="f-note disclaimer">Le immagini di questo sito sono puramente illustrative della tipologia di prodotto e possono essere molto differenti dal prodotto commercializzato.</p>
  <p class="f-note">Gentilanga di Domenico Boffa<br>Via Fiori 33a – Trezzo Tinella CN<br>PI IT02512810041</p>
 </div>
</footer>

<div class="chat" id="chat">
 <div class="chat-pop" role="dialog" aria-label="Chat GentiLanga">
  <div class="chat-head">
   <div class="chat-ava"></div>
   <div><div class="chat-name">Lorenzo Boffa</div><div class="chat-sub">GentiLanga</div></div>
   <button class="chat-x" aria-label="Chiudi">&times;</button>
  </div>
  <div class="chat-body">
   <div class="chat-time">20:13</div>
   <div class="chat-msg"><div class="mini">GL</div><div class="chat-bubble">Ciao 👋 Come possiamo aiutarti? Inviaci subito un messaggio ti risponderemo prima possibile.</div></div>
   <div class="chat-start">Inizia a chattare con:</div>
   <div class="chat-icons">
    <a href="https://wa.me/393314695268" target="_blank" rel="noopener" style="background:#4dc247" title="WhatsApp"><svg viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 12 12 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg></a>
    <a href="tel:+393314695268" style="background:#e74339" title="Chiama"><svg viewBox="0 0 24 24" fill="#fff"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2z"/></svg></a>
    <a href="mailto:lorenzo@gentilanga.it" style="background:#575757" title="Email"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M16 8v5a3 3 0 0 0 6 0v-1a10 10 0 1 0-4 8"/></svg></a>
    <a href="sms:+393314695268" style="background:#1ec1a4" title="SMS"><svg viewBox="0 0 24 24"><path fill="#fff" d="M4 3h16a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H8l-4 4V5a2 2 0 0 1 0-2z"/><text x="12" y="13.2" font-size="6.2" text-anchor="middle" fill="#1ec1a4" font-family="Arial" font-weight="700">SMS</text></svg></a>
    <a href="https://www.google.com/maps/search/?api=1&amp;query=Via+Fiori+33a+Trezzo+Tinella+CN" target="_blank" rel="noopener" style="background:#eee" title="Dove siamo"><svg viewBox="0 0 24 24"><path fill="#e74339" d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg></a>
   </div>
  </div>
 </div>
 <div class="chat-pill">Inviaci un messaggio<br>👋</div>
 <button class="chat-btn" aria-label="Apri chat"><svg viewBox="0 0 32 32" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"><path d="M5 8.5C5 6 7 4.5 10 4.5h7c3 0 5 1.5 5 4v3.5c0 2.5-2 4-5 4h-4l-4.5 3.5v-3.6C6.6 15.6 5 14.3 5 12z"/><path d="M22 10.5h1c2.6 0 4 1.4 4 3.6v3.1c0 1.9-1.2 3.1-3 3.4v3.2L20 20.6h-3.2c-2 0-3.4-.8-3.9-2.2"/></svg></button>
</div>
<script src="assets/main.js"></script>
</body>
</html>
'''

# ------------------------------------------------------------------ intro home
# Animazione d'apertura: una nocciola che si crepa e si apre a metà svelando
# la pagina. Parte una volta per sessione (aggiungere ?intro all'indirizzo per
# rivederla) e mai con "riduci movimento" attivo.

INTRO_HEAD = '''<script>(function(){var d=document.documentElement,f=/[?&]intro\\b/.test(location.search);
try{if(!f&&(matchMedia('(prefers-reduced-motion: reduce)').matches||sessionStorage.getItem('gl_intro')))return;
sessionStorage.setItem('gl_intro','1')}catch(e){}d.classList.add('intro-on')})()</script>
'''

NUT_SHELL = '''<path fill="url(#nShell)" d="M100 12C122 30 181 70 182 140C183 198 146 228 100 228C54 228 17 198 18 140C19 70 78 30 100 12Z"/>
<g fill="none" stroke="#3a1e0b" stroke-opacity=".22" stroke-width="1.6" stroke-linecap="round">
<path d="M100 16C84 60 70 120 76 196"/><path d="M100 16C116 60 130 120 124 196"/>
<path d="M100 16C64 54 44 110 50 182"/><path d="M100 16C136 54 156 110 150 182"/><path d="M100 16C98 80 98 140 100 200"/></g>
<path fill="url(#nCap)" d="M34 186C58 166 142 166 166 186C154 214 130 228 100 228C70 228 46 214 34 186Z"/>
<path fill="url(#nDots)" d="M34 186C58 166 142 166 166 186C154 214 130 228 100 228C70 228 46 214 34 186Z"/>
<ellipse cx="68" cy="88" rx="20" ry="38" fill="#fff" opacity=".16" transform="rotate(24 68 88)"/>
<path fill="#2f1808" d="M100 6C103 12 104 18 100 24C96 18 97 12 100 6Z"/>'''

INTRO_HTML = '''<div id="intro" aria-hidden="true">
 <svg width="0" height="0" style="position:absolute"><defs>
  <radialGradient id="nShell" cx="35%" cy="32%" r="80%"><stop offset="0" stop-color="#c98a4b"/><stop offset=".45" stop-color="#8a5126"/><stop offset="1" stop-color="#4a250d"/></radialGradient>
  <linearGradient id="nCap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8b98a"/><stop offset="1" stop-color="#a7804f"/></linearGradient>
  <pattern id="nDots" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#6b4422" opacity=".35"/><circle cx="5.5" cy="5" r=".7" fill="#fff" opacity=".25"/></pattern>
  <radialGradient id="nKernel" cx="38%" cy="35%" r="75%"><stop offset="0" stop-color="#f3dcb0"/><stop offset=".6" stop-color="#d2a66c"/><stop offset="1" stop-color="#a06c3a"/></radialGradient>
  <clipPath id="nClipL"><path d="M-10-10H100L96 40L104 64L95 92L105 120L96 150L104 178L97 204L100 240H-10Z"/></clipPath>
  <clipPath id="nClipR"><path d="M210-10H100L96 40L104 64L95 92L105 120L96 150L104 178L97 204L100 240H210Z"/></clipPath>
 </defs></svg>
 <div class="intro-curtain l"></div><div class="intro-curtain r"></div>
 <div class="intro-stage">
  <div class="intro-glow"></div>
  <svg class="intro-kernel" viewBox="0 0 200 240"><path fill="url(#nKernel)" d="M100 52C120 64 152 94 152 142C152 184 128 204 100 204C72 204 48 184 48 142C48 94 80 64 100 52Z"/>
   <g fill="none" stroke="#8a5528" stroke-opacity=".35" stroke-width="1.4" stroke-linecap="round"><path d="M100 60C90 100 86 150 92 196"/><path d="M100 60C112 100 118 150 110 196"/><path d="M70 100C64 130 66 160 76 186"/><path d="M130 100C136 130 134 160 124 186"/></g>
   <ellipse cx="80" cy="100" rx="10" ry="22" fill="#fff" opacity=".3" transform="rotate(20 80 100)"/></svg>
  <div class="intro-shake">
   <svg class="intro-half l" viewBox="0 0 200 240"><g clip-path="url(#nClipL)">%(shell)s</g></svg>
   <svg class="intro-half r" viewBox="0 0 200 240"><g clip-path="url(#nClipR)">%(shell)s</g></svg>
   <svg class="intro-crack" viewBox="0 0 200 240"><path d="M100 12L96 40L104 64L95 92L105 120L96 150L104 178L97 204L100 228" pathLength="1"/></svg>
  </div>
  <div class="intro-label">Nocciola Piemonte IGP</div>
 </div>
</div>
'''.replace('%(shell)s', NUT_SHELL)


MENU2 = [('Azienda agricola e laboratorio artigianale', 'azienda-agricola-e-laboratorio-artigianale.html'),
         ('Contatti e dove siamo', 'contatti-e-dove-siamo.html'),
         ('Privacy Policy', 'https://gentilanga.it/privacy-policy/'),
         ('Cookie Policy', 'https://gentilanga.it/cookie-policy/'),
         ('Termini e Condizioni', 'https://gentilanga.it/termini-e-condizioni/'),
         ('allisio design', 'https://www.allisio.it')]


def page(slug, body_cls, content):
    p = DATA[slug]
    menu1 = ''.join('<li><a href="%s.html">%s</a></li>' % (s, n) for s, n in zip(PRODUCTS, PRODUCT_NAMES))
    menu2 = ''.join('<li><a href="%s">%s</a></li>' % (u, n) for n, u in MENU2)
    out = (HEAD.format(title=html.escape(p['title']), desc=html.escape(p['desc']), body=body_cls,
                       logo=img('logo-GentiLanga-web.png')) +
           content + '\n' +
           FOOT.format(rope=img('bakery-53.png'), menu1=menu1, menu2=menu2))
    if slug == 'home':
        out = out.replace('</head>', INTRO_HEAD + '</head>', 1).replace('<main>', INTRO_HTML + '<main>', 1)
    name = 'index.html' if slug == 'home' else slug + '.html'
    open(os.path.join(ROOT, name), 'w', encoding='utf-8').write(out)
    return name


if __name__ == '__main__':
    made = [page('home', 'home', render_home(DATA['home']))]
    for s in PRODUCTS:
        made.append(page(s, 'product', render_product(DATA[s])))
    made.append(page('azienda-agricola-e-laboratorio-artigianale', 'azienda',
                     render_azienda(DATA['azienda-agricola-e-laboratorio-artigianale'])))
    made.append(page('contatti-e-dove-siamo', 'contact', render_contact(DATA['contatti-e-dove-siamo'])))
    print('\n'.join(made))
