# Gera a home (catálogo) e as páginas de produto a partir de ferramentas/produtos.json.
# Uso (na raiz do site):  python ferramentas/gerar_loja.py
# Cabeçalho, rodapé e bloco de contato são copiados de sobre/index.html.
import json, os, re, html
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://personalizaarte.com.br'
WA = 'https://wa.me/5519981862800'
V = '40'  # versão de loja.css / loja.js (aumente ao alterar esses arquivos)

data = json.load(open(os.path.join(ROOT, 'ferramentas', 'produtos.json'), encoding='utf-8'))
base = open(os.path.join(ROOT, 'sobre', 'index.html'), encoding='utf-8').read()

head = base[:base.index('</head>')]
shell_top = base[base.index('<body>') + len('<body>'):base.index('</header>') + len('</header>')]
contact = base[base.index('<!-- ============ CONTATO'):base.index('</main>')]
footer = open(os.path.join(ROOT, 'ferramentas', 'rodape.html'), encoding='utf-8').read().strip()
wafloat = ''  # botão flutuante do WhatsApp removido

esc = lambda s: html.escape(s, quote=True)
LOJA_HEAD = f'<link rel="stylesheet" href="/assets/loja.css?v={V}">'
SITE_CSS = '<link rel="stylesheet" href="/assets/site.css?v=4">'
LOJA_JS = f'<script src="/assets/loja.js?v={V}" defer></script>'

def page_head(path, title, desc, image=None, preload=''):
    h = head
    url = SITE + '/' + path
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(title)}</title>', h)
    h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(desc)}">', h)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(desc)}">', h)
    if image:
        h = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE}{image}">', h)
    h = re.sub(r'<link rel="preload" as="image"[^>]*>\n?', '', h)
    if LOJA_HEAD not in h:
        h = h.replace(SITE_CSS, SITE_CSS + '\n' + LOJA_HEAD)
    if preload:
        h = h.replace(SITE_CSS, preload + '\n' + SITE_CSS)
    return h

def write(path, title, desc, main, image=None, preload=''):
    out = (page_head(path, title, desc, image, preload) + '</head>\n<body>' + shell_top + '\n\n<main>\n' + main.strip('\n') + '\n\n'
           + contact + '</main>\n\n' + footer + '\n\n' + wafloat + '\n\n'
           + f'<script src="/assets/site.js?v=1" defer></script>\n{LOJA_JS}\n</body>\n</html>\n')
    f = os.path.join(ROOT, path, 'index.html')
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8', newline='').write(out)
    print('ok /' + path)

# ---------- dados ----------
PROD = []
for cat in data['categorias']:
    for sub in cat['subcategorias']:
        for p in sub['produtos']:
            if p['cores'] == 'padrao': p['cores'] = data['cores_padrao']
            p['sub'] = sub; p['cat'] = cat; p['min'] = sub.get('minimo', 1); PROD.append(p)

def is3d(p):
    return p['cat'].get('secao') == '3d'

def img(p, w, cls='', lazy=True, sizes=None):
    a = f' loading="lazy"' if lazy else ' fetchpriority="high"'
    srcset = f'/img/produtos/{p["foto"]}-400.webp 400w, /img/produtos/{p["foto"]}-800.webp 800w'
    return (f'<img src="/img/produtos/{p["foto"]}-{w}.webp" srcset="{srcset}" sizes="{sizes or "(max-width:600px) 50vw, 300px"}" '
            f'width="800" height="800" alt="{esc(p["nome"])} {'impresso em 3D' if is3d(p) else 'personalizado com gravação a laser'}"{a}{(" class=" + chr(34) + cls + chr(34)) if cls else ""}>')

def swatches(p, max_n=9):
    s = ''.join(f'<i style="--c:{hx}" title="{esc(n)}"></i>' for n, hx in p['cores'][:max_n])
    return f'<div class="sw" aria-label="{len(p["cores"])} cores disponíveis">{s}</div>'

def min_html(p):
    return 'A partir de <b>1 unidade</b>' if p['min'] == 1 else f'Pedido mínimo: <b>{p["min"]} unidades</b>'

def min_txt(p):
    return 'a partir de 1 unidade' if p['min'] == 1 else f'pedido mínimo de {p["min"]} unidades'

def data_attrs(p):
    cores = '|'.join(n for n, _ in p['cores'])
    return (f'data-codigo="{p["codigo"]}" data-nome="{esc(p["nome"])}" data-url="/produtos/{p["slug"]}/" '
            f'data-foto="/img/produtos/{p["foto"]}-400.webp" data-cores="{esc(cores)}" data-min="{p['min']}"')

import unicodedata
def norm(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')

def selo_html(p):
    if not p.get('selo'): return ''
    return (f'<span class="selo-mv"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M13.5 2s.9 3.1-1.3 5.6C10.4 9.7 8 10.9 8 14.3A4 4 0 0 0 12 18.5a4 4 0 0 0 4-4.2c0-1.5-.6-2.6-1.2-3.4 2.4.8 4.2 3.2 4.2 6A7 7 0 0 1 12 22a7 7 0 0 1-7-7c0-5.8 5.6-7.4 6.8-11.2.3-.8.5-1.3 1.7-1.8z"/></svg>{esc(p["selo"])}</span>')

def card_media(p):
    gal = p.get('galeria') or []
    if not gal: return ''
    fotos = [(p['foto'], f'{p["nome"]} {"impresso em 3D" if is3d(p) else "personalizado com gravação a laser"}')] + [(x[0], x[1]) for x in gal]
    imgs = ''.join(
        (img(p, 400) if i == 0 else f'<img src="/img/produtos/{f}-400.webp" width="400" height="400" alt="{esc(alt)}" loading="lazy">')
        for i, (f, alt) in enumerate(fotos))
    dots = ''.join(f'<i{" class=" + chr(34) + "on" + chr(34) if i == 0 else ""}></i>' for i in range(len(fotos)))
    return (f'<div class="pc-media"><a class="pc-imglink" href="/produtos/{p["slug"]}/" tabindex="-1" aria-label="{esc(p["nome"])}">'
            f'<div class="pc-img pc-gal">{imgs}</div></a>'
            f'<button type="button" class="pc-nav pc-prev" aria-label="Foto anterior" hidden>‹</button>'
            f'<button type="button" class="pc-nav pc-next" aria-label="Próxima foto">›</button>'
            f'<span class="pc-dots" aria-hidden="true">{dots}</span></div>\n          ')

def card(p):
    busca = esc(norm(' '.join([p['nome'], p['codigo'], p['resumo'], p['sub']['nome'], p.get('busca_extra', '')] + [n for n, _ in p['cores']])))
    return f'''<article class="pcard" data-busca="{busca}">{selo_html(p)}
          {card_media(p)}<a class="pc-link" href="/produtos/{p['slug']}/">
            {'' if p.get('galeria') else '<div class="pc-img">' + img(p, 400) + '</div>'}
            {swatches(p)}
            <h4>{esc(p['nome'])}</h4>
            <p>{esc(p['resumo'])}</p>
          </a>
          <div class="pc-meta"><span>Cód: <b>{p['codigo']}</b></span><span>{min_html(p)}</span></div>
          <button type="button" class="btn primary pc-add" {data_attrs(p)}><span class="l">Adicionar ao carrinho</span><span class="s">Adicionar</span></button>
        </article>'''

ICON = {
 'laser': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 2v6M12 16v6M2 12h6M16 12h6"/><circle cx="12" cy="12" r="3"/></svg>',
 'um': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M3 7l9-4 9 4-9 4z"/><path d="M3 7v10l9 4 9-4V7M12 11v10"/></svg>',
 'previa': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
 'envio': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M2 6h12v10H2zM14 9h4l4 4v3h-8z"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/></svg>',
 'estrela': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2l3 6.5 7 .8-5.2 4.8 1.4 7L12 17.6 5.8 21l1.4-7L2 9.3l7-.8z"/></svg>',
}
BF_ITEMS = ''.join(f'<div class="bf">{ICON[k]}<div><b>{t}</b><span>{s}</span></div></div>' for k, t, s in [
    ('laser', 'Gravação a laser', 'não descasca nem desbota'),
    ('um', 'A partir de 1 unidade', 'presente ou lote'),
    ('previa', 'Prévia antes de gravar', 'você aprova a arte'),
    ('envio', 'Retirada ou envio', 'Hortolândia e região'),
    ('estrela', '5,0 no Google', '39 avaliações'),
])
# faixa em movimento: o grupo aparece duas vezes para o loop ficar contínuo (a cópia é ignorada por leitores de tela)
BENEFITS = f'''  <section class="benefits" aria-label="Vantagens">
    <div class="marquee"><div class="mq-track"><div class="mq-group">{BF_ITEMS}</div><div class="mq-group" aria-hidden="true">{BF_ITEMS}</div></div></div>
  </section>'''

BANNER = '''  <section class="hero-banner" aria-label="PersonalizaArte">
    <img src="/img/banner-home-1000.webp" srcset="/img/banner-home-640.webp 640w, /img/banner-home-1000.webp 1000w, /img/banner-home-1584.webp 1584w" sizes="100vw" width="1584" height="672" fetchpriority="high" alt="Oficina da PersonalizaArte com máquina de gravação a laser, impressora 3D e copos, canecas, garrafas e chaveiros personalizados">
  </section>
'''
BANNER_PRELOAD = '<link rel="preload" as="image" type="image/webp" fetchpriority="high" imagesrcset="/img/banner-home-640.webp 640w, /img/banner-home-1000.webp 1000w, /img/banner-home-1584.webp 1584w" imagesizes="100vw">'

STEPS = '''  <section class="band">
    <div class="in">
      <div class="head"><div class="eyebrow">Como funciona</div><h2>Etapas do seu pedido</h2></div>
      <div class="steps">
        <div class="step"><span class="n">1</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.4 11.2a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L21 7H6"/></svg></span><h3>Monte o carrinho</h3><p>Escolha os modelos, as cores e a quantidade.</p></div>
        <div class="step"><span class="n">2</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8.5 8.5 0 0 1-12.6 7.4L3 21l1.6-5.2A8.5 8.5 0 1 1 21 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/></svg></span><h3>Envie pelo WhatsApp</h3><p>O pedido vai pronto. Mande também o nome, a logo ou a arte.</p></div>
        <div class="step"><span class="n">3</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg></span><h3>Aprove a prévia</h3><p>Você vê como a gravação vai ficar e só aprova quando gostar.</p></div>
        <div class="step"><span class="n">4</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v6"/><path d="M8.5 8h7l-1.5 4h-4z"/><path d="M12 12v4"/><path d="M5 20h14"/><path d="M8 17l-1.5 1.5M16 17l1.5 1.5M12 17v1.5"/></svg></span><h3>Gravação e entrega</h3><p>Gravamos a laser e combinamos retirada em Hortolândia ou envio.</p></div>
      </div>
    </div>
  </section>'''

# ---------- home ----------
ARROW = '<svg class="sub-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
def carrossel(secao):
    ps = [p for p in PROD if (p['cat'].get('secao', 'laser') == secao)]
    item = lambda p, hide: (f'<span class="cr-item"><img src="/img/produtos/{p["foto"]}-400.webp" width="400" height="400" '
                            f'alt="{"" if hide else esc(p["nome"])}" loading="lazy"><small>{esc(p["nome"])}</small></span>')
    g1 = ''.join(item(p, False) for p in ps)
    g2 = ''.join(item(p, True) for p in ps)
    return (f'<span class="cr" style="--n:{len(ps)}"><span class="cr-track"><span class="cr-group">{g1}</span>'
            f'<span class="cr-group" aria-hidden="true">{g2}</span></span></span>')
PARC = [('paulinia', 'Festa do Peão de Paulínia'), ('monteiro', "Barbearia Monteir'O"), ('martinrea', 'Martinrea Honsel'),
        ('dantas', 'Dantas Materiais para Construção'), ('panobianco', 'Panobianco Academia'), ('anhanguera', 'Anhanguera'),
        ('jn-pisos', 'JN Pisos')]
PARCEIROS = ("  <section class=\"parceiros\">\n    <div class=\"in\">\n"
             "      <p class=\"parc-tit\">Marcas que já confiaram na PersonalizaArte</p>\n"
             "      <ul class=\"parc-lista\">"
             + ''.join(f'<li><img src="/img/parceiros/{f}.webp" alt="{esc(n)}" loading="lazy"></li>' for f, n in PARC)
             + "</ul>\n    </div>\n  </section>")
# Na home, as categorias ficam em dois blocos recolhidos: Gravação a Laser e Impressão 3D
WA3D = WA + '?text=' + quote('Olá, PersonalizaArte! Quero um suporte em impressão 3D.')
def sub_html(sub, aberto=True):
    prods = [p for p in PROD if p['sub'] is sub]
    if not prods:
        return f'''      <details class="subcat sub-breve" id="{sub['id']}">
        <summary><h3>{esc(sub['nome'])}</h3><span class="breve">Em breve</span>{ARROW}</summary>
        <p class="breve-txt">{esc(sub.get('exemplos', ''))} <a href="{WA3D}" target="_blank" rel="noopener">Peça pelo WhatsApp</a></p>
      </details>'''
    return f'''      <details class="subcat" id="{sub['id']}"{' open' if aberto else ''}>
        <summary><h3>{esc(sub['nome'])}</h3>{ARROW}</summary>{f'{chr(10)}        <p class="sub-mat">Material: <b>{esc(sub["material"])}</b></p>' if sub.get('material') else ''}
        <div class="pgrid">
          {(chr(10) + '          ').join(card(p) for p in prods)}
        </div>
      </details>'''
subs_laser = [sub_html(sub) for cat in data['categorias'] if cat.get('secao', 'laser') == 'laser' for sub in cat['subcategorias']]
subs_3d = [sub_html(sub) for cat in data['categorias'] if cat.get('secao') == '3d' for sub in cat['subcategorias']]
SECAO_ARROW = ARROW.replace('class="sub-arrow"', 'class="sub-arrow secao-arrow"')
ICO_LASER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2v5M12 17v5M2 12h5M17 12h5M4.9 4.9l3.5 3.5M15.6 15.6l3.5 3.5M4.9 19.1l3.5-3.5M15.6 8.4l3.5-3.5"/><circle cx="12" cy="12" r="2.2"/></svg>'
ICO_3D = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l8.5 4.9v9.8L12 21.6l-8.5-4.9V6.9z"/><path d="M12 12l8.5-5M12 12v9.6M12 12L3.5 7"/></svg>'
cat_sections = [f'''  <section class="band shop" id="catalogo">
    <div class="in">
      <div class="head"><div class="eyebrow">Catálogo</div><h2>Escolha a categoria</h2></div>
    <details class="secao" id="gravacao-laser">
      <summary><span class="secao-top"><h2>Gravação a Laser</h2><span class="ver-prod"><span class="vp-a">Ver produtos</span><span class="vp-f">Ocultar produtos</span>{SECAO_ARROW}</span></span>{carrossel("laser")}</summary>
      <div class="secao-body">
      <div class="busca" role="search">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <input type="search" id="busca" placeholder="Pesquisar produto…" aria-label="Pesquisar produto" autocomplete="off" enterkeyhint="search">
        <button type="button" class="busca-x" id="busca-x" aria-label="Limpar pesquisa" hidden>×</button>
      </div>
      <div class="meu-prod">
        <button type="button" class="btn-meu" id="meu-produto"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20l4-1 11-11-3-3L5 16z"/><path d="M14 6l3 3"/></svg>Gravar/cortar meu produto</button>
        <small>Já possui a peça? Realizamos a gravação ou o corte a laser no seu produto.</small>
      </div>
      <p class="busca-vazio" id="busca-vazio" hidden>Nenhum produto encontrado. <a href="https://wa.me/5519981862800" target="_blank" rel="noopener">Pergunte pelo WhatsApp</a> se fazemos o que você procura.</p>
{chr(10).join(subs_laser)}
      </div>
    </details>
    <details class="secao" id="impressao-3d">
      <summary><span class="secao-top"><h2>Impressão 3D</h2><span class="ver-prod"><span class="vp-a">Ver produtos</span><span class="vp-f">Ocultar produtos</span>{SECAO_ARROW}</span></span>{carrossel("3d")}</summary>
      <div class="secao-body">
{chr(10).join(subs_3d)}
      </div>
    </details>
    </div>
  </section>''']
home = BANNER + f'''  <section class="shop-intro">
    <div class="in">
      <div>
        <h1>Brindes e presentes personalizados a laser em Hortolândia</h1>
        <p>Copos térmicos, garrafas, taças, canetas e kits churrasco com nome, logo ou frase. Retirada em Hortolândia ou envio para Indaiatuba, Campinas e região.</p>
      </div>
    </div>
  </section>


{(chr(10) + chr(10)).join(cat_sections)}

{STEPS}

{BENEFITS}
  <div class="home-strip"><div class="in strip-nota">
    <a class="g-nota" href="https://www.google.com/maps/search/?api=1&amp;query=Personaliza+Arte+Hortol%C3%A2ndia" target="_blank" rel="noopener" aria-label="Nota 5,0 no Google com 39 avaliações. Ver avaliações no Google">
      <span class="g-logo" aria-hidden="true"><b style="color:#4285f4">G</b><b style="color:#ea4335">o</b><b style="color:#fbbc05">o</b><b style="color:#4285f4">g</b><b style="color:#34a853">l</b><b style="color:#ea4335">e</b></span>
      <span class="g-num">5,0</span>
      <span class="g-stars" aria-hidden="true">★★★★★</span>
      <span class="g-txt">39 avaliações no Google</span>
      <span class="g-ver">Ver avaliações ›</span>
    </a>
  </div></div>

{PARCEIROS}
'''
write('', 'Copos Personalizados e Gravação a Laser em Hortolândia | PersonalizaArte',
      'Brindes e presentes personalizados a laser em Hortolândia-SP: copos térmicos, garrafas, taças, canetas e kits churrasco com nome ou logo. Peça pelo WhatsApp.', home,
      image='/img/banner-home.jpg', preload=BANNER_PRELOAD)

CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7"/></svg>'
GRAVAR = ['Nome', 'Logo da empresa', 'Frase', 'Data', 'Monograma', 'Escudo de time']
def _selo(path, t, sub):
    return (f'<li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'
            f'<span><b>{t}</b><small>{sub}</small></span></li>')
SELOS = ''.join([
    _selo('<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>', 'Prévia da arte', 'Você aprova antes de gravar'),
    _selo('<path d="M12 3l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.4 6.8 19.1l1-5.8L3.5 9.2l5.9-.8z"/>', 'Gravação a laser', 'Permanente, não desbota'),
    _selo('<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>', 'Hortolândia-SP', 'Retirada ou envio'),
    _selo('<path d="M21 12a9 9 0 0 1-13.5 7.8L3 21l1.2-4.4A9 9 0 1 1 21 12z"/>', 'Atendimento rápido', 'Direto pelo WhatsApp'),
])

ZOOM_ICO = '<span class="zoom-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21M11 8v6M8 11h6"/></svg></span>'
def galeria_html(p):
    principal = f'<button type="button" class="pdp-img" data-zoom="/img/produtos/{p["foto"]}-800.webp" aria-label="Ampliar a foto">{img(p, 800, lazy=False, sizes="(max-width:860px) 100vw, 560px")}{ZOOM_ICO}</button>'
    gal = p.get('galeria') or []
    if not gal:
        return '        ' + principal
    fotos = [(p['foto'], f'{p["nome"]} {"impresso em 3D" if is3d(p) else "personalizado com gravação a laser"}', '')] + [(x[0], x[1], x[2] if len(x) > 2 else 'Foto real de pedido') for x in gal]
    slides, thumbs = [], []
    for i, (f, alt, real) in enumerate(fotos):
        lz = ' fetchpriority="high"' if i == 0 else ' loading="lazy"'
        tag = f'<span class="real">{real}</span>' if real else ''
        slides.append(f'<button type="button" class="pdp-img gal-slide" data-zoom="/img/produtos/{f}-800.webp" aria-label="Ampliar a foto {i + 1}">'
                      f'<img src="/img/produtos/{f}-800.webp" srcset="/img/produtos/{f}-400.webp 400w, /img/produtos/{f}-800.webp 800w" '
                      f'sizes="(max-width:860px) 100vw, 560px" width="800" height="800" alt="{esc(alt)}"{lz}>{tag}{ZOOM_ICO}</button>')
        thumbs.append(f'<button type="button" class="gal-th{" on" if i == 0 else ""}" data-i="{i}" aria-label="Ver foto {i + 1}"><img src="/img/produtos/{f}-400.webp" alt="" width="64" height="64" loading="lazy"></button>')
    return (f'        <div class="gal" data-n="{len(fotos)}"><div class="gal-track">{"".join(slides)}</div>'
            f'<span class="gal-count"><b>1</b>/{len(fotos)}</span></div>\n'
            f'        <div class="gal-thumbs">{"".join(thumbs)}</div>')

SELOS_3D = ''.join([
    _selo('<path d="M12 2l8.5 4.9v9.8L12 21.6l-8.5-4.9V6.9z"/><path d="M12 12l8.5-5M12 12v9.6M12 12L3.5 7"/>', 'Impressão 3D', 'Feito sob encomenda'),
    _selo('<circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 0 0 18"/>', 'Escolha a cor', 'Opções de filamento'),
    _selo('<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>', 'Hortolândia-SP', 'Retirada ou envio'),
    _selo('<path d="M21 12a9 9 0 0 1-13.5 7.8L3 21l1.2-4.4A9 9 0 1 1 21 12z"/>', 'Atendimento rápido', 'Direto pelo WhatsApp'),
])
STEPS_3D = """  <section class="band">
    <div class="in">
      <div class="head"><div class="eyebrow">Como funciona</div><h2>Etapas do seu pedido</h2></div>
      <div class="steps">
        <div class="step"><span class="n">1</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.4 11.2a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L21 7H6"/></svg></span><h3>Monte o carrinho</h3><p>Escolha os suportes, as cores e a quantidade.</p></div>
        <div class="step"><span class="n">2</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8.5 8.5 0 0 1-12.6 7.4L3 21l1.6-5.2A8.5 8.5 0 1 1 21 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/></svg></span><h3>Envie pelo WhatsApp</h3><p>O pedido vai pronto. Confirmamos a cor e o prazo.</p></div>
        <div class="step"><span class="n">3</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l8.5 4.9v9.8L12 21.6l-8.5-4.9V6.9z"/><path d="M12 12l8.5-5M12 12v9.6M12 12L3.5 7"/></svg></span><h3>Impressão 3D</h3><p>Imprimimos a peça sob encomenda na cor escolhida.</p></div>
        <div class="step"><span class="n">4</span><span class="st-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h11v10H3z"/><path d="M14 9h4l3 3.5V16h-7"/><circle cx="7" cy="18" r="1.8"/><circle cx="17.5" cy="18" r="1.8"/></svg></span><h3>Retirada ou envio</h3><p>Retire em Hortolândia ou receba em casa.</p></div>
      </div>
    </div>
  </section>"""

# ---------- páginas de produto ----------
for p in PROD:
    rel = [q for q in PROD if q['sub'] is p['sub'] and q is not p] or [q for q in PROD if q is not p and is3d(q) == is3d(p)][:3]
    if len(rel) < 3: rel += [q for q in PROD if q is not p and q not in rel][:3 - len(rel)]
    cores = ''.join(
        f'<label class="cor"><input type="radio" name="cor" value="{esc(n)}"{" checked" if i == 0 else ""}><i style="--c:{hx}"></i><span>{esc(n)}</span></label>'
        for i, (n, hx) in enumerate(p['cores']))
    msg = f'Olá, PersonalizaArte! Tenho interesse no {p["nome"]} (cód. {p["codigo"]}).'
    destaques = ''.join(f'<li>{CHECK}{esc(x)}</li>' for x in p['destaques'])
    ideal = ''.join(f'<span class="chip">{esc(x)}</span>' for x in p['sub'].get('ideal', []))
    gravar = ''.join(f'<span class="chip">{x}</span>' for x in GRAVAR)
    ncor = len(p['cores'])
    cor_txt = esc(p['cores'][0][0]) if ncor == 1 else f'{ncor} opções: ' + esc(', '.join(n for n, _ in p['cores']))
    rows = ([['Código', p['codigo']], ['Categoria', p['sub']['nome']]] + p.get('specs', [])
            + [['Cores', None], ['Pedido mínimo', '1 unidade' if p['min'] == 1 else f"{p['min']} unidades"],
               *([['Fabricação', 'Impressão 3D sob encomenda em Hortolândia-SP']] if is3d(p) else
                 [['Personalização', 'Gravação a laser de nome, logo, frase ou data'], ['Prévia da arte', 'Sim, você aprova antes de gravar']])])
    specs = ''.join(f'<tr><th scope="row">{esc(k)}</th><td>{cor_txt if v is None else esc(v)}</td></tr>' for k, v in rows)
    main = f'''  <nav class="crumbs in" aria-label="Você está em"><a href="/">Início</a><span>›</span><a href="/#{p['sub']['id']}">{esc(p['sub']['nome'])}</a><span>›</span><span aria-current="page">{esc(p['nome'])}</span></nav>
  <section class="band pdp">
    <div class="in pdp-grid">
      <div class="pdp-media">{selo_html(p)}
{galeria_html(p)}
      </div>
      <div class="pdp-info" {data_attrs(p)}>
        <div class="eyebrow">{esc(p['sub']['nome'])} · Cód. {p['codigo']}</div>
        <h1>{esc(p['nome'])}</h1>
        <p class="pdp-rate"><span class="stars" aria-hidden="true">★★★★★</span> <b>5,0</b> no Google · 39 avaliações</p>
        <p class="pdp-desc">{esc(p['resumo'])}</p>
        <fieldset class="cores"><legend>Cor: <b class="cor-nome">{esc(p['cores'][0][0])}</b></legend>{cores}</fieldset>
        <div class="qtd-row">
          <label class="qtd"><span>Quantidade</span><span class="qtd-box"><button type="button" class="q-menos" aria-label="Diminuir">−</button><input type="number" class="q-val" min="{p['min']}" value="{p['min']}" inputmode="numeric" aria-label="Quantidade"><button type="button" class="q-mais" aria-label="Aumentar">+</button></span></label>
          <span class="min">{min_html(p)}</span>
        </div>
        <div class="pdp-ctas">
          <button type="button" class="btn primary big pdp-add">Adicionar ao carrinho</button>
          <a class="btn ghost pdp-wa" href="{WA}?text={quote(msg)}" target="_blank" rel="noopener"><svg><use href="#wa"/></svg>Tirar dúvida no WhatsApp</a>
        </div>
        <ul class="selos">{SELOS_3D if is3d(p) else SELOS}</ul>
      </div>
    </div>
  </section>

  <section class="band pdp-det">
    <div class="in det-grid">
      <div class="det-txt">
        <h2>Detalhes do produto</h2>
        <p>{esc(p['descricao'])}</p>
        <ul class="det-list">{destaques}</ul>
        <h3>Ideal para</h3>
        <div class="chips">{ideal}</div>
{'' if is3d(p) else '        <h3>O que podemos gravar</h3>' + chr(10) + '        <div class="chips">' + gravar + '</div>'}
      </div>
      <div class="det-spec">
        <h2>Especificações</h2>
        <table class="spec">{specs}</table>
      </div>
    </div>
  </section>

{STEPS_3D if is3d(p) else STEPS}

  <section class="band shop">
    <div class="in">
      <div class="head"><div class="eyebrow">Veja também</div><h2>Outros modelos</h2></div>
      <div class="pgrid">
        {(chr(10) + '        ').join(card(q) for q in rel[:4])}
      </div>
    </div>
  </section>
'''
    fem = p['nome'].split()[0] in ('Caneca', 'Garrafa', 'Caneta', 'Taça')
    adj = 'Personalizada' if fem else 'Personalizado'
    titulo = p['nome'] if 'personalizad' in p['nome'].lower() else f"{p['nome']} {adj}"
    if is3d(p):
        titulo, desc_meta = f"{p['nome']} Impresso em 3D", f"{p['nome']} impresso em 3D em Hortolândia-SP. {p['resumo']} Cód. {p['codigo']}, {min_txt(p)}."
    else:
        desc_meta = f'{titulo if titulo != p["nome"] or "personalizad" in p["nome"].lower() else p["nome"]} com gravação a laser em Hortolândia. {p["resumo"]} Cód. {p["codigo"]}, {min_txt(p)}.'
    write(f'produtos/{p["slug"]}/', f'{titulo} | PersonalizaArte', desc_meta,
          main, image=f'/img/produtos/{p["foto"]}-800.webp')

# ---------- carrinho em todas as páginas ----------
for dirpath, _, files in os.walk(ROOT):
    if '.git' in dirpath or 'ferramentas' in dirpath: continue
    for fn in files:
        if fn != 'index.html' and not (fn == '404.html'): continue
        if fn == '404.html': continue
        f = os.path.join(dirpath, fn); s = open(f, encoding='utf-8').read(); o = s
        s = re.sub(r'/assets/loja\.(css|js)\?v=\d+', lambda m: f'/assets/loja.{m.group(1)}?v={V}', s)
        if LOJA_HEAD.split('?')[0] not in s:
            s = s.replace(SITE_CSS, SITE_CSS + '\n' + LOJA_HEAD, 1)
        if '/assets/loja.js' not in s:
            s = s.replace('</body>', LOJA_JS + '\n</body>', 1)
        s = re.sub(r'\n*<a class="wa-float".*?</a>\n*', '\n\n', s, count=1, flags=re.S)
        # rodapé: tira o depoimento que tinha ficado solto depois do </main> e coloca o rodapé do site
        s = re.sub(r'(</main>\s*)<footer><span class="av">.*?</footer>\s*', r'\1', s, count=1, flags=re.S)
        if '<!-- RODAPE -->' in s:
            s = re.sub(r'<!-- RODAPE -->.*?<!-- /RODAPE -->', lambda m: footer, s, count=1, flags=re.S)
        elif '</main>' in s:
            s = s.replace('</main>', '</main>\n\n' + footer, 1)
        if s != o: open(f, 'w', encoding='utf-8', newline='').write(s); print('atualizado', os.path.relpath(f, ROOT))

# ---------- sitemap ----------
urls = ['', 'copos-personalizados/', 'brindes-corporativos/', 'gravacao-a-laser/', 'impressao-3d/', 'sobre/', 'orcamento/'] + [f'produtos/{p["slug"]}/' for p in PROD]
import datetime
hoje = datetime.date.today().isoformat()
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(
    f'  <url><loc>{SITE}/{u}</loc><lastmod>{hoje}</lastmod></url>\n' for u in urls) + '</urlset>\n'
open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='').write(sm)
print('sitemap', len(urls), 'urls')
