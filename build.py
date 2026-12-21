#!/usr/bin/env python3
"""Builds the Florens Kool site from data/projects.json.

Run `python3 build.py` after editing data/projects.json (a GitHub Action
also runs it on every push). Generates:
  index.html, work/, information/, contact/ and project/<slug>/.
"""
import json, os, html, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(ROOT, 'data', 'projects.json'), encoding='utf-8'))
import hashlib
V = lambda f: hashlib.md5(open(os.path.join(ROOT, 'assets', f), 'rb').read()).hexdigest()[:8]
e = lambda s: html.escape(str(s or ''), quote=True)

EXHIBITIONS = [
    ('2025', 'Reality Check — Museum MORE, Gorssel'), ('2025', 'Art Rotterdam — Frank Taal Gallery'),
    ('2024', 'Luxe Benen — Marian Cramer Projects, Amsterdam'), ('2024', 'Stoffig (solo) — Frank Taal Gallery'),
    ('2024', 'Spring Showcase (group show)'), ('2024', 'ECHTER — Moving Gallery, Utrecht'),
    ('2024', 'Art Rotterdam — Frank Taal Gallery'), ('2024', 'Alles in de wind — Kromhoutstraat, Utrecht'),
    ('2023', 'Blauwdruk — Kunsthal KAdE'), ('2023', 'BigArt — Bijlmerbajes'), ('2023', 'Prospects — Art Rotterdam'),
    ('2022', 'Baksteen — Kunsthal KAdE'), ('2021', 'This Art Fair — Kromhouthal, Amsterdam'),
    ('2020', 'Summerheat — Logman, Utrecht'), ('2020', 'Boven de Bank — Logman, Utrecht'),
    ('2020', 'Halewinkel Pop-up Store'), ('2019', 'Florens Kool — De Volmolen, Amersfoort'),
    ('2019', 'The Next Generation — Frame de Galerie, Amersfoort'), ('2018', 'Salon ’18 — Rietveldpaviljoen, Amersfoort'),
    ('2018', 'De Postkamer — Lou Oudenoord, Utrecht'), ('2018', 'Kunstbeurs Nul — Amersfoort'),
    ('2018', 'Another City — Amersfoort'), ('2017', 'Florens Kool — Stadsgalerij, Gemeentehuis Amersfoort'),
    ('2017', 'Host — Amersfoort'), ('2016', 'Blauwdruk in de Zevende Hemel — NH Hotel Amersfoort'),
]
COLLECTIONS = ['Ministry of Foreign Affairs', 'Ministry of Education, Culture & Science', 'Collectie De Groen', 'Museum Flehite, Amersfoort']


def title(p):
    return p['title'] + (f" ({p['subtitle']})" if p.get('subtitle') else '')


def lbl(t, medium, size, year, extra=''):
    """Fixed order for artwork info: title / material / size / year."""
    rows = [f'<b class="l-t">{e(t)}</b>'] + [f'<span class="l-{k}">{e(v)}</span>' for k, v in
                                               (('m', medium), ('s', size), ('y', year), ('x', extra)) if v]
    return f'<span class="lbl4">{"".join(rows)}</span>'


def summary(p):
    """Title / material / size / year for a whole project."""
    ws = p['works']
    if len(ws) == 1:
        w = ws[0]
        return title(p), w['medium'], w['size'], w['year']
    media = {w['medium'] for w in ws}
    return title(p), p.get('medium') or (ws[0]['medium'] if len(media) == 1 else ''), p.get('size') or f'{len(ws)} works', p['year']


def page(r, active, body, ttl, desc, cls='', now=('', '')):
    nav = ',&nbsp;'.join(
        f'<a href="{r}{href}"{" class=on" if name == active else ""}>{name}</a>'
        for name, href in [('Home', ''), ('Work', 'work/'), ('Information', 'information/'), ('Contact', 'contact/')])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(ttl)}</title>
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/style.css?v={V('style.css')}">
<script>try{{if(localStorage.getItem('fk-theme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script>
</head>
<body class="{cls}">
{body['before'] if isinstance(body, dict) else ''}
<div class="bar">
  <div class="k1"><a href="{r}" id="w1">Florens</a></div>
  <div class="k2"><a href="{r}" id="w2">Kool</a></div>
  <nav>{nav}</nav>
  <div class="now"><b id="nowT">{e(now[0])}</b><span id="nowD">{e(now[1])}</span></div>
  <button class="mode" id="mode" type="button" aria-label="Switch to night mode"><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></svg><svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.6A8.3 8.3 0 0 1 9.4 4a8.3 8.3 0 1 0 10.6 10.6z"/></svg></button>
  <div class="prog"><i id="prog"></i><u></u></div>
</div>
{body['main'] if isinstance(body, dict) else body}
<footer>
  <span>© Florens Kool</span>
  <a href="mailto:florenskool@gmail.com">florenskool@gmail.com</a>
  <a href="https://instagram.com/florenskool" target="_blank" rel="noopener">Instagram</a>
  <a href="#top" onclick="scrollTo(0,0);return false">Back to top ↑</a>
</footer>
<script src="{r}assets/site.js?v={V('site.js')}"></script>
</body>
</html>
'''


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(content)


def img(r, f, alt, lazy=True):
    return f'<img{" loading=lazy" if lazy else ""} src="{r}img/{e(f)}" alt="{e(alt)}">'


# ---------- Home: one continuous gallery wall ----------
# Each row hangs on one line. Works are shown at true relative size:
# (project slug, cut-out image in img/cut/, height in cm, label title, label details)
WALL = [
    [('een-jong-stel', 'een-jong-stel-1-high.webp', 180, None, None),
     ('een-jong-stel', 'jong-stel-2-high.webp', 180, 'Een jong stel (A young couple), 2023', 'Oil-paint on wooden panel, 2 × 90 × 180 cm')],
    [('speedmaster', 'speedmaster-high.webp', 30, 'Speedmaster, 2025', 'Oil-paint on panel, 23,5 × 30 cm'),
     ('drie-witte-puntjes', 'driewittepuntjes-high.webp', 30, 'Drie witte puntjes, 2025', 'Oil-paint on panel, 23,5 × 30 cm'),
     ('drie-witte-puntjes', '2025-12-15_10-22-52-high.webp', 30, 'Drie witte puntjes #2, 2025', 'Oil-paint on panel, 23,5 × 30 cm'),
     ('frikandelbroodje', 'frikandelbroodje-high.webp', 24, 'Frikandelbroodje, 2025', 'Oil-paint on panel, 18 × 24 cm')],
    [('baksteen', 'drieluik-2-high-5gik3m.webp', 60, 'In de buurt van (Nearby), 2022', 'Oil-paint, heavy body acrylics and wood on panel, 3 × 45 × 60 cm')],
    [('folded-canvases', 'theedoek-7-2024-standard-je24iz.webp', 30, 'Theedoek #7 (Kitchen Towel #7), 2024', 'Oil-paint on canvas on panel, 18 × 30 cm'),
     ('folded-canvases', 'washand-1-standard-f4scn3.webp', 20, 'Washand, 2024', 'Oil-paint on panel, 14,5 × 20 cm'),
     ('folded-canvases', 'overhemd-front-view-standard-c1g8r0.webp', 32, 'Overhemd (Shirt), 2024', 'Oil-paint on cotton on panel, 32 × 32 cm')],
    [('een-minister', 'portret-mw-paul-high.webp', 60, 'Een Minister (Mw. Paul), 2024', 'Oil-paint on panel, 45 × 60 cm'),
     ('een-tweeling', 'eentweeling-1-high.webp', 33, None, None),
     ('een-tweeling', 'eentweelin-2-high.webp', 33, 'Een tweeling (A twin), 2022', 'Oil-paint on panel, 2 × 23,5 × 30 cm')],
    [('container', 'container-high-wiq4eh.webp', 30, 'Container, 2021', 'Oil-paint on panel, 30 × 72 cm'),
     ('baksteen', 'achterom-standard-1vrqd8.webp', 40, 'Achterom, 2022', 'Oil-paint on panel, 30 × 40 cm'),
     ('baksteen', 'achtersteeg-standard-udg67o.webp', 40, 'Achtersteeg, 2022', 'Oil-paint on panel, 30 × 40 cm'),
     ('baksteen', 'om-de-hoek-standard-mszmfa.webp', 40, 'Om de hoek, 2022', 'Oil-paint on panel, 30 × 40 cm'),
     ('baksteen', 'tussenruimte-standard-joce3z.webp', 40, 'Tussenruimte, 2022', 'Oil-paint on panel, 30 × 40 cm')],
]


HOME_WALL = False  # switch on once proper cut-outs are in img/cut/


def build_home_wall():
    r = ''
    sizes = json.load(open(os.path.join(ROOT, 'img', 'cut', 'sizes.json')))
    byslug = {p['slug']: p for p in P}
    rows = []
    for row in WALL:
        arts = []
        for slug, f, hcm, lt, ld in row:
            p = byslug[slug]
            w, h = sizes[f]
            label = f'<span class="lbl"><b>{e(lt)}</b>{e(ld)}</span>' if lt else ''
            arts.append(
                f'<a class="art" href="project/{e(slug)}/" style="--h:{hcm}" data-t="{e(p["title"])}" data-d="{e(p["summary"])} ({e(p["year"])})">'
                f'<img loading="lazy" src="img/cut/{e(f)}" width="{w}" height="{h}" alt="{e(lt or title(p))}">{label}</a>')
        rows.append(f'<div class="hang">{"".join(arts)}</div>')
    before = '''<header class="hero" id="top">
  <h1 class="big"><span class="n">Florens Kool</span><span class="g">A painter in Deventer who gives the overlooked the attention of fine painting.</span></h1>
</header>'''
    main = f'<main class="wall">{"".join(rows)}<a class="more" href="work/">All work →</a></main>'
    write('index.html', page(r, 'Home', {'before': before, 'main': main}, 'Florens Kool — Painting',
                             'Florens Kool is a Dutch painter from Deventer who renders everyday, overlooked subjects with the precision of fine painting.',
                             'pg-home home wall-on', ('NEW', f"{P[0]['title']}, {P[0]['summary'].lower()} ({P[0]['year']})")))


def build_home():
    """Home: one project per row, alternating full-bleed and standing images.
    Order and images come from data/home.json. Layouts: full, standing, inset
    (a full-bleed background with the work itself centred on top)."""
    if HOME_WALL:
        return build_home_wall()
    r = ''
    rows = json.load(open(os.path.join(ROOT, 'data', 'home.json'), encoding='utf-8'))
    byslug = {p['slug']: p for p in P}
    items = []
    for row in rows:
        p = byslug[row['project']]
        lay = row['layout']
        if lay == 'inset':
            ins = ''.join(f'<img loading="lazy" src="img/{e(f)}" alt="{e(title(p))}">' for f in row['inset'])
            pic = f'<div class="bgimg"><img loading="lazy" src="img/{e(row["image"])}" alt=""></div><div class="ins">{ins}</div>'
        else:
            pic = f'<img loading="lazy" src="img/{e(row["image"])}" alt="{e(title(p))}">'
        items.append(
            f'<a class="item {lay}" href="project/{e(p["slug"])}/" data-t="{e(p["title"])}" data-d="{e(p["summary"])} ({e(p["year"])})">'
            f'<figure><div class="pic">{pic}</div><figcaption>{lbl(*summary(p))}</figcaption></figure></a>')
    first = byslug[rows[0]['project']]
    before = '''<header class="hero" id="top">
  <h1 class="big"><span class="n">Florens Kool</span><span class="g">A painter in Deventer who gives the overlooked the attention of fine painting.</span></h1>
</header>'''
    main = f'<main class="stream rows">{"".join(items)}<a class="more" href="work/">All work →</a></main>'
    write('index.html', page(r, 'Home', {'before': before, 'main': main}, 'Florens Kool — Painting',
                             'Florens Kool is a Dutch painter from Deventer who renders everyday, overlooked subjects with the precision of fine painting.',
                             'pg-home home', (first['title'], f"{first['summary']} ({first['year']})")))


# ---------- Work ----------
def tile(r, p):
    """Overview tile: cropped into the painting, zooms out to the whole photo on hover."""
    from struct import unpack
    crops = json.load(open(os.path.join(ROOT, 'data', 'crops.json')))
    f = p['cover']
    W, H = img_size(os.path.join(ROOT, 'img', f))
    A = W / H
    x, y, w, h = crops.get(f, [0, 0, 1, 1])
    crop = (100 / w, -x / w * 100, -y / (w * A * 1.25) * 100)
    full = (100, 0, (1 - .8 / A) / 2 * 100) if A >= .8 else (125 * A, (100 - 125 * A) / 2, 0)
    if f not in crops:
        crop = full
    v = ';'.join(f'--{k}:{n:.2f}%' for k, n in zip(('w', 'l', 't', 'w2', 'l2', 't2'), crop + full))
    return f'<div class="tile" style="{v}">{img(r, f, title(p))}</div>'


def img_size(path):
    """Width and height of a JPEG without extra libraries."""
    with open(path, 'rb') as fh:
        d = fh.read()
    i = 2
    while i < len(d):
        if d[i] != 0xFF:
            i += 1
            continue
        mk = d[i + 1]
        ln = int.from_bytes(d[i + 2:i + 4], 'big')
        if mk in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(d[i + 7:i + 9], 'big'), int.from_bytes(d[i + 5:i + 7], 'big')
        i += 2 + ln
    raise ValueError(path)


def build_work():
    r = '../'
    cats = ['All'] + sorted({c for p in P for c in p['categories']})
    cards, rows = [], []
    for i, p in enumerate(P):
        n = f'{i + 1:02d}'
        dc = e('|'.join(p['categories']))
        sm = summary(p)
        cards.append(
            f'<a class="card" href="{r}project/{e(p["slug"])}/" data-cats="{dc}"><figure>{tile(r, p)}'
            f'<figcaption><span class="n">{n}</span>{lbl(*summary(p))}</figcaption></figure></a>')
        rows.append(
            f'<a href="{r}project/{e(p["slug"])}/" data-cats="{dc}"><span class="num m">{n}</span>{img(r, p["cover"], "")}'
            f'<b>{e(sm[0])}</b><span class="cat m">{e(sm[1])}</span><span class="sz m">{e(sm[2])}</span><span class="m">{e(sm[3])}</span></a>')
    filt = ''.join(f'<button type="button" data-f="{e(c)}"{" class=on" if c == "All" else ""}>{e(c)}</button>' for c in cats)
    main = f'''<header class="top"><h1 class="big" id="filterTitle">All</h1></header>
<div id="work">
<div class="controls">
  <div><p>Filter:</p>{filt}</div>
  <div><p>View:</p><button type="button" data-v="Grid" class="on">Grid</button><button type="button" data-v="List">List</button></div>
</div>
<div class="grid">{"".join(cards)}</div>
<div class="list">{"".join(rows)}</div>
</div>'''
    write('work/index.html', page(r, 'Work', main, 'Work — Florens Kool', 'All paintings by Florens Kool, 2021–2025.', 'pg-work',
                                  ('Work', f'{len(P)} projects, 2021–2025')))


# ---------- Project ----------
def build_project(i, p):
    r = '../../'
    blocks = []
    for b in p['blocks']:
        t = b['type']
        imgs = ''.join(img(r, f, title(p), lazy=bi > 0 or t != 'single') for bi, f in enumerate(b['images']))
        inner = {'pair': f'<div class="pair">{imgs}</div>', 'quad': f'<div class="quad">{imgs}</div>'}.get(t, imgs)
        cap = f'<figcaption><span>{e(b["caption"])}</span></figcaption>' if b.get('caption') else ''
        cls = {'single': 'c', 'full': 'full', 'pair': 'w', 'quad': 'w', 'wide': 'w'}.get(t, '')
        blocks.append(f'<figure class="zoom {cls}"><div class="fr">{inner}</div>{cap}</figure>')
    w0 = p['works'][0]
    coll = next((w['collection'] for w in p['works'] if w['collection']), '—')
    _, med, size, year = summary(p)
    meta = [('Material', med or '—'), ('Size', size), ('Year', year), ('Collection', coll)]
    specs = ''.join(f'<li>{lbl(w["title"], w["medium"], w["size"], w["year"], w["collection"])}</li>' for w in p['works'])
    lead = f'<p class="lead">{e(p["intro"])}</p>' if p.get('intro') else ''
    text = ''.join(f'<p>{e(t)}</p>' for t in p.get('text', []))
    nxt = P[(i + 1) % len(P)]
    main = f'''<header class="top">
  <h1 class="big">{e(p["title"])}{f'<span class="sub">{e(p["subtitle"])}</span>' if p.get('subtitle') else ''}</h1>
</header>
<div class="meta">{"".join(f'<div><p>{k}:</p>{e(v)}</div>' for k, v in meta)}</div>
<section class="blocks">{"".join(blocks)}</section>
<section class="story"><div>{lead}{text}</div><ul class="specs">{specs}</ul></section>
<a class="next" href="{r}project/{e(nxt["slug"])}/"><p>Next project</p><span class="h2">{e(nxt["title"])} →</span></a>
<div class="lb" id="lb" role="dialog" aria-label="Enlarged image"><img alt=""></div>'''
    write(f'project/{p["slug"]}/index.html', page(r, 'Work', main, f'{title(p)} — Florens Kool',
                                                  f'{title(p)}, {p["year"]}. {p["summary"]}. Painting by Florens Kool.',
                                                  'pg-project', (p['title'], f"{p['summary']} ({p['year']})")))


# ---------- Information ----------
def build_info():
    r = '../'
    ex = ''.join(f'<li><b>{y}</b><span>{e(t)}</span></li>' for y, t in EXHIBITIONS)
    co = ''.join(f'<li><b>—</b><span>{e(t)}</span></li>' for t in COLLECTIONS)
    main = f'''<header class="top"><h1 class="big">Nothing out of <span class="g">the ordinary</span></h1></header>
<section class="info">
  <div class="shots">
    <figure><div class="fr">{img(r, "stoffig-overview-standard-d5lrbp.jpg", "Exhibition view of the solo show Stoffig at Frank Taal Gallery", False)}</div><figcaption><span>Solo exhibition Stoffig, Frank Taal Gallery, 2024</span></figcaption></figure>
    <figure><div class="fr">{img(r, "theedoek-4-detail-standard.jpg", "Detail of Theedoek #4")}</div><figcaption><span>Theedoek #4, detail</span></figcaption></figure>
    <figure><div class="fr">{img(r, "img_8999-standard.jpg", "Florens Kool")}</div></figure>
  </div>
  <div>
    <p class="lead">I explore how painterly means can be used to depict everyday subjects: banal, trivial and often barely noticed motifs from my immediate surroundings.</p>
    <p>By rendering these subjects with the attentiveness and precision of fine painting, a tension arises between the careful execution of the work and the apparent carelessness of what is depicted. This tension forms an important driving force within my practice and is continually explored.</p>
    <p>Illusionism plays a central role in this process, not as mere optical deception, but as a way to play with expectations. Fine painting is often associated with virtuosity for its own sake—an exhibition of skill without necessity. I consciously engage with this connotation, using craft and technique to direct attention toward the inconspicuous and seemingly insignificant aspects of everyday life, and to uncover value in what usually escapes our notice.</p>
    <p>The subjects I choose have a self-evident presence in our lived environment: objects and materials that have become invisible through their triviality, yet simultaneously carry cultural and sensory value. A plain cheese sandwich, the texture of brick—elements that shape the tactility of the world around us. I am drawn to subjects in which a strong sense of place emerges, where the everyday also reveals something culturally specific. My aim is to paint these motifs in a way that preserves their banal appearance while simultaneously making their underlying layers visible.</p>
    <h3>Collections</h3><ul class="ex">{co}</ul>
    <h3>Exhibitions</h3><ul class="ex">{ex}</ul>
  </div>
</section>'''
    write('information/index.html', page(r, 'Information', main, 'Information — Florens Kool',
                                         'About Florens Kool: statement, exhibitions and collections.', 'pg-info',
                                         ('About', 'Statement, exhibitions and collections')))


# ---------- Contact ----------
def build_contact():
    r = '../'
    main = '''<header class="top"><h1 class="big">Contact</h1></header>
<section class="contact">
  <p>Interested in the work, have a question, or would you like to discuss a collaboration or commission? Please get in touch.</p>
  <a class="mail" href="mailto:florenskool@gmail.com">florenskool@gmail.com</a>
  <div class="cgrid">
    <div><b>Phone</b><a href="tel:+31651038994">+31 6 51 03 89 94</a></div>
    <div><b>Social</b><a href="https://instagram.com/florenskool" target="_blank" rel="noopener">Instagram</a><br><a href="https://wa.me/31651038994" target="_blank" rel="noopener">WhatsApp</a></div>
    <div><b>Studio</b>Rielerweg 62<br>7614 ZH Deventer</div>
    <div><b>Gallery</b>Frank Taal Gallery</div>
  </div>
</section>'''
    write('contact/index.html', page(r, 'Contact', main, 'Contact — Florens Kool', 'Contact Florens Kool for enquiries and commissions.',
                                     'pg-contact', ('Contact', 'Commissions and enquiries welcome')))


if __name__ == '__main__':
    shutil.rmtree(os.path.join(ROOT, 'project'), ignore_errors=True)
    build_home(); build_work(); build_info(); build_contact()
    for i, p in enumerate(P):
        build_project(i, p)
    print(f'Built home, work, information, contact and {len(P)} project pages.')
