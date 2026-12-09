# -*- coding: utf-8 -*-
"""Сборка сайта Ботаники.
python3 build.py            -> dist/     (для GitHub Pages: чистые адреса /menu/, sitemap, robots)
python3 build.py --preview  -> preview/  (плоские menu.html — для предпросмотра без сервера)
"""
import json, os, re, shutil, sys
from html import escape as E
from content import SITE, PAGES, IMG, DISH_IMG
try:
    from content import HOME_PROSE
except ImportError:
    HOME_PROSE = ''

PREVIEW = '--preview' in sys.argv
OUT = 'preview' if PREVIEW else 'dist'
SHOW_TOUR = False  # видео-прогулка на главной: включить, когда будет хорошее видео
BYSLUG = {p['slug']: p for p in PAGES}
EXT = ('menu_pdf', 'halls_pdf', 'eda', 'card_form', 'max', 'maps')
def ext(t): return ' target="_blank" rel="noopener"' if t in EXT or str(t).startswith('http') else ''

def _paths(f): return re.findall(r' d="([^"]+)"', open(f, encoding='utf-8').read())
_LP = _paths('assets/logo-wine.svg'); _LS = _paths('assets/logo-white.svg')
def logo(cls='', since=False):
    ps = _LS if since else _LP
    vb = '80 80 1400 445' if since else '80 80 1400 320'
    return (f'<svg class="lg {cls}" viewBox="{vb}" role="img" aria-label="Ботаника" focusable="false">'
            + ''.join(f'<path d="{d}" fill="currentColor"/>' for d in ps) + '</svg>')
STRIP = lambda s: s.replace('⟨Пример⟩ ', '').replace('⟨пример⟩', '').strip()

def href(target):
    """'menu' | 'menu#x' | '#x' | 'tel' | '' -> url"""
    if target == 'tel': return 'tel:' + SITE['phone_raw']
    if target == 'tel2': return 'tel:' + SITE['phone2_raw']
    if target in EXT: return SITE[target]
    if target.startswith(('#', 'http', 'mailto:', 'tel:')): return target
    slug, _, frag = target.partition('#')
    frag = '#' + frag if frag else ''
    if PREVIEW: return (slug or 'index') + '.html' + frag
    return '/' + (slug + '/' if slug else '') + frag

def asset(p): return p if PREVIEW else '/' + p
def src(key):
    v = IMG.get(key, key)
    return v if v.startswith('http') else asset(v)

def srcset(key):
    v = IMG.get(key, key)
    sm = re.sub(r'\.jpg$', '-900.jpg', v)
    if v.endswith('.jpg') and os.path.exists(sm): return f' srcset="{E(asset(sm))} 900w, {E(asset(v))} 1800w" sizes="(max-width: 900px) 100vw, 50vw"'
    return ''

def img(key, label='', cls='img', eager=False, extra=''):
    return (f'<div class="{cls}" data-label="{E(label)}"{extra}><img src="{E(src(key))}"{srcset(key)} alt="{E(label)}"'
            f'{"" if eager else " loading=\"lazy\""} decoding="async"></div>')

# ---------- blocks ----------
def b_prose(s):
    cols = ''.join(f'<p data-rv>{E(STRIP(c))}</p>' for c in s.get('cols', []))
    return f'<section class="sec"><div class="wrap"><p class="prose" data-words>{E(STRIP(s["text"]))}</p>{f"<div class=cols>{cols}</div>" if cols else ""}</div></section>'

def head(s):
    if not s.get('title'): return ''
    lead = f'<p>{E(STRIP(s["lead"]))}</p>' if s.get('lead') else ''
    return f'<div class="head" data-rv><h2>{E(s["title"])}</h2>{lead}</div>'

def b_splits(s):
    out = []
    for i, it in enumerate(s['items']):
        specs = ''.join(f'<div><b>{E(v)}</b><span>{E(l)}</span></div>' for v, l in it.get('specs', []))
        out.append(f'<div class="split{" rev" if i % 2 else ""}">{img(it["img"], it.get("label", it["title"]), "img ph")}'
                   f'<div data-rv><div class="num">{E(it.get("num", ""))}</div><h3>{E(it["title"])}</h3><p>{E(STRIP(it["text"]))}</p>'
                   f'{f"<div class=specs>{specs}</div>" if specs else ""}</div></div>')
    return f'<section class="sec"><div class="wrap">{head(s)}{"".join(out)}</div></section>'

def b_cards(s):
    cols = {2: ' c2', 3: '', 4: ' c4'}[s.get('cols', 3)]
    items = []
    for it in s['items']:
        tag = 'a' if it.get('href') else 'div'
        h = f' href="{E(href(it["href"]))}"' if it.get('href') else ''
        meta = f'<div class="meta"><span>{E(it["meta"][0])}</span><span>{E(it["meta"][1])}</span></div>' if it.get('meta') else ''
        more = f'<span class="more ulink">{E(it["more"])} →</span>' if it.get('more') else ''
        items.append(f'<{tag} class="card" data-rv{h}>{img(it["img"], it["title"])}<h3>{E(it["title"])}</h3><p>{E(STRIP(it.get("text", "")))}</p>{meta}{more}</{tag}>')
    return f'<section class="sec"><div class="wrap">{head(s)}<div class="cards{cols}">{"".join(items)}</div></div></section>'

def b_tcards(s):
    n = len(s['items'])
    items = ''.join(f'<div class="tcard" data-rv><div class="n">{E(a)}</div><h3 style="font-size:clamp(22px,2vw,28px);margin:8px 0 10px">{E(b)}</h3><p class="mute">{E(STRIP(c))}</p></div>' for a, b, c in s['items'])
    return f'<section class="sec"><div class="wrap">{head(s)}<div class="cards{" c4" if n == 4 else ""}">{items}</div></div></section>'

def b_facts(s):
    out = []
    for v, unit, label, count in s['items']:
        val = f'<span data-count="{E(v)}">{E(v)}</span>' if count else E(v)
        out.append(f'<div class="fact" data-rv><div class="fact-v">{val}{f"<small>{E(unit)}</small>" if unit else ""}</div><div class="fact-l">{E(label)}</div></div>')
    return f'<section class="sec"><div class="wrap"><div class="facts">{"".join(out)}</div></div></section>'

CAM = '<svg class="cam" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 8h3l2-3h6l2 3h3v11H4z" fill="none" stroke="currentColor" stroke-width="1.4"/><circle cx="12" cy="13" r="3.5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'

MARK = '<svg viewBox="0 0 40 40" aria-hidden="true"><text x="20" y="28" text-anchor="middle" font-family="Oswald,sans-serif" font-size="22" fill="currentColor">Б</text></svg>'
SEARCH = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M16 16l4.5 4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'

def dish_img(n, ph):
    return DISH_IMG.get(n) or (ph[0] if ph else '')

def b_menu(s):
    chips = ''.join(f'<a href="#{c["id"]}"{" class=on" if i == 0 else ""}>{E(c["title"])}</a>' for i, c in enumerate(s['cats']))
    cats = []
    for c in s['cats']:
        rows = [(n, d, p, t, dish_img(n, ph)) for n, d, p, t, *ph in c['dishes']]
        grid = any(k for *_, k in rows)
        items = []
        for n, d, p, t, k in rows:
            tag = f'<span class="mc-tag">{E(t)}</span>' if t else ''
            data = f'data-name="{E(n)}" data-desc="{E(d)}" data-price="{E(p)}" data-tag="{E(t)}" data-q="{E((n + " " + d).lower())}"'
            if grid:
                ph = (f'<div class="mc-ph"><img src="{E(src(k))}" alt="{E(n)}" loading="lazy" decoding="async"></div>' if k
                      else f'<div class="mc-ph none">{MARK}</div>')
                items.append(f'<article class="mc" tabindex="0" role="button" {data} data-img="{E(src(k)) if k else ""}">{ph}'
                             f'<div class="mc-b"><b class="mc-p">{E(p)}</b><h3>{E(n)}</h3>{f"<p>{E(d)}</p>" if d else ""}{tag}</div></article>')
            else:
                items.append(f'<div class="ml" {data}><div><h3>{E(n)}</h3>{f"<p>{E(d)}</p>" if d else ""}{tag}</div><b class="mc-p">{E(p)}</b></div>')
        sub = f'<span>{E(STRIP(c["sub"]))}</span>' if c.get('sub') else ''
        cats.append(f'<section class="ym-cat" id="{c["id"]}"><h2>{E(c["title"])}{sub}</h2><div class="{"ym-grid" if grid else "ym-list"}">{"".join(items)}</div></section>')
    modal = ('<div class="ym-modal" hidden role="dialog" aria-modal="true" aria-labelledby="ymT"><div class="ym-box">'
             '<button type="button" class="ym-x" aria-label="Закрыть">×</button><div class="ym-img"></div>'
             '<div class="ym-in"><h3 id="ymT"></h3><p class="ym-d"></p><span class="mc-tag"></span><div class="ym-row"><b class="mc-p"></b>'
             f'<a class="btn" href="{href("contacts#bron")}">Забронировать стол</a></div></div></div></div>')
    return (f'<section class="sec ym" style="padding-top:0"><div class="ym-bar"><div class="wrap"><nav class="ym-chips" aria-label="Разделы меню">{chips}</nav>'
            f'<label class="ym-search">{SEARCH}<input type="search" placeholder="Найти блюдо" aria-label="Поиск по меню"></label></div></div>'
            f'<div class="wrap">{"".join(cats)}<p class="ym-empty" hidden>Ничего не нашлось. Попробуйте другое название.</p>'
            f'<p class="note">{E(s.get("note", ""))}</p></div>{modal}</section>')

def b_gallery(s):
    names = {'all': 'Все', 'zaly': 'Залы', 'kuhnya': 'Кухня', 'bar': 'Бар', 'sobytiya': 'События'}
    fil = ''.join(f'<button type="button" data-f="{k}"{" class=on" if k == "all" else ""}>{v}</button>' for k, v in names.items())
    shape = ['g-t', '', '', 'g-w', '', '', '', 'g-t', 'g-w', '']
    figs = ''.join(f'<figure class="{shape[i % len(shape)]}" data-c="{c}" data-full="{E(src(k))}" tabindex="0" role="button" aria-label="Открыть фото: {E(l)}">{img(k, l)}'
                   f'<figcaption><span class="g-cat">{E(names.get(c, ""))}</span><span class="g-name">{E(l)}</span></figcaption></figure>' for i, (k, l, c) in enumerate(s['items']))
    lb = ('<div class="lb" hidden role="dialog" aria-modal="true" aria-label="Просмотр фото"><img alt=""><p></p>'
          '<button type="button" class="lb-x" aria-label="Закрыть">×</button><button type="button" class="lb-p" aria-label="Предыдущее">←</button><button type="button" class="lb-n" aria-label="Следующее">→</button></div>')
    return f'<section class="sec"><div class="wrap"><div class="gfil" role="group" aria-label="Фильтр галереи">{fil}</div><div class="gal">{figs}</div></div>{lb}</section>'

def b_faq(s):
    items = ''.join(f'<details><summary>{E(q)}</summary><p>{E(STRIP(a))}</p></details>' for q, a in s['items'])
    return f'<section class="sec"><div class="wrap">{head(s)}<div class="faq" data-rv>{items}</div></div></section>'

def field(label, name, typ='text', req=False, full=False, opts=None):
    r = ' required' if req else ''
    if opts: ctl = f'<select name="{name}"{r}>' + ''.join(f'<option>{E(o)}</option>' for o in opts) + '</select>'
    elif typ == 'textarea': ctl = f'<textarea name="{name}"{r}></textarea>'
    else: ctl = f'<input type="{typ}" name="{name}"{r}{" autocomplete=name" if name == "name" else ""}{" autocomplete=tel inputmode=tel" if typ == "tel" else ""}>'
    return f'<label{" class=full" if full else ""}>{E(label)}{" *" if req else ""}{ctl}</label>'

def b_form(s):
    k = s['kind']
    f = [field('Имя', 'name', req=True), field('Телефон', 'phone', 'tel', req=True)]
    if k == 'booking':
        f += [field('Дата', 'date', 'date', True), field('Время', 'time', 'time', True), field('Гостей', 'guests', opts=[str(i) for i in range(1, 11)] + ['Больше 10']), field('Зал', 'hall', opts=['Любой', 'Левый зал', 'Правый зал']), field('Комментарий', 'comment', 'textarea', full=True)]
        btn, ok = 'Забронировать', 'Спасибо! Мы перезвоним, чтобы подтвердить бронь.'
    elif k == 'banquet':
        f += [field('Дата', 'date', 'date'), field('Гостей', 'guests', 'number'), field('Формат', 'format', opts=['Банкет', 'День рождения', 'Свадьба', 'Корпоратив', 'Фуршет', 'Другое']), field('Зал', 'hall', opts=['Левый зал — до 40', 'Правый зал — до 35', 'Полное закрытие — до 100']), field('Пожелания', 'comment', 'textarea', full=True)]
        btn, ok = 'Отправить заявку', 'Спасибо! Менеджер свяжется с вами в течение часа.'
    elif k == 'cert':
        f += [field('Номинал', 'amount', opts=['5 000 ₽', '10 000 ₽', '20 000 ₽', 'Дегустация', 'Своя сумма']), field('Формат', 'format', opts=['Электронный', 'В конверте']), field('Пожелание получателю', 'comment', 'textarea', full=True)]
        btn, ok = 'Заказать', 'Спасибо! Свяжемся для оплаты и доставки сертификата.'
    else:
        f += [field('Событие', 'event', opts=['Вина Пьемонта', 'Ужин трюфеля', 'Новогодний вечер']), field('Гостей', 'guests', opts=['1', '2', '3', '4'])]
        btn, ok = 'Записаться', 'Спасибо! Подтвердим место звонком.'
    return (f'<section class="sec alt" id="{s["id"]}"><div class="wrap">{head(s)}<form class="form" data-rv novalidate data-kind="{k}">{"".join(f)}<label class="hp" aria-hidden="true">Сайт<input type="text" name="website" tabindex="-1" autocomplete="off"></label>'
            f'<div class="row"><span class="note">Нажимая кнопку, вы соглашаетесь с <a class="ulink" href="{href('privacypolicy')}">политикой обработки персональных данных</a>.</span><button class="btn" type="submit" data-magnet>{btn}</button></div>'
            f'<p class="ok" role="status">{ok}</p><p class="err" role="alert">Не получилось отправить заявку. Позвоните нам: <a href="tel:{SITE["phone_raw"]}">{E(SITE["phone"])}</a>.</p></form></div></section>')

def b_contacts(s):
    S = SITE
    q = 'https://yandex.ru/map-widget/v1/?text=' + S['maps'].split('text=')[1] + '&z=16'
    return (f'<section class="sec"><div class="wrap"><div class="split wide"><div class="map-col" data-rv><div class="map">'
            f'<a class="map-static" href="{E(S["maps"])}" target="_blank" rel="noopener" aria-label="Открыть Ботанику в Яндекс Картах"><img src="{E(asset("media/map.jpg"))}" alt="Карта: {E(S["address"])}, рядом метро {E(S["metro"])}" loading="lazy" decoding="async"><span class="map-pin" aria-hidden="true"></span></a>'
            + ('' if PREVIEW else f'<iframe src="{E(q)}" title="Ботаника на Яндекс Картах" loading="lazy" allowfullscreen onload="this.classList.add(\'on\')"></iframe>')
            + f'</div><a class="map-link ulink" href="{E(S["maps"])}" target="_blank" rel="noopener">Открыть в Яндекс Картах →</a></div>'
            f'<div data-rv><div class="num">Адрес</div><h3>{E(S["city"])}, {E(S["address"])}</h3>'
            f'<p>Метро: {E(S["metro"])}<br>{E(S["hours"])}<br>{E(S["breakfast"])}</p>'
            f'<div class="specs contacts-specs"><div><b style="font-size:26px"><a href="tel:{S["phone_raw"]}">{E(S["phone"])}</a></b><span>бронирование</span></div>'
            f'<div><b style="font-size:26px"><a href="tel:{S["phone2_raw"]}">{E(S["phone2"])}</a></b><span>банкеты и мероприятия</span></div></div>'
            f'<p style="margin-top:22px"><a class="ulink" href="mailto:{S["email"]}">{E(S["email"])}</a> · <a class="ulink" href="{E(S["max"])}" target="_blank" rel="noopener">Написать в Max</a></p></div></div></div></section>')

def b_wallet(s):
    lis = ''.join(f'<li style="padding:14px 0;border-bottom:1px solid var(--line)">{E(STRIP(b))}</li>' for b in s['bullets'])
    return (f'<section class="sec" id="{s["id"]}"><div class="wrap"><div class="split"><div style="display:grid;place-items:center;padding:40px 0" data-rv>'
            f'<div class="wallet"><div class="t"><span>Ботаника</span><span>Бонусная карта</span></div><div class="nm">500</div>'
            f'<div class="b"><span>Приветственных бонусов</span><span>Кешбэк<b>5–10%</b></span></div></div></div>'
            f'<div data-rv><h3>{E(s["title"])}</h3><p>{E(s["text"])}</p><ul style="list-style:none;padding:0;margin:20px 0 28px">{lis}</ul>'
            f'<a class="btn" href="{E(SITE["card_form"])}" target="_blank" rel="noopener" data-magnet>Оформить карту</a></div></div></div></section>')

def b_links(s):
    btns = ''.join(f'<a class="btn{" ghost" if i else ""}" href="{E(href(u))}"{ext(u)}>{E(t)}</a>' for i, (t, u) in enumerate(s['items']))
    note = f'<p class="note" style="margin-top:16px">{E(s["note"])}</p>' if s.get('note') else ''
    return f'<section class="sec" style="padding-top:0"><div class="wrap"><div style="display:flex;flex-wrap:wrap;gap:12px" data-rv>{btns}</div>{note}</div></section>'

def b_note(s): return f'<section class="sec" style="padding-top:0"><div class="wrap"><p class="note">{E(s["text"])}</p></div></section>'

GULL = '<svg viewBox="0 0 60 20" aria-hidden="true"><path d="M2 14 C12 2, 22 2, 30 12 C38 2, 48 2, 58 14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'

def b_chef(s):
    paras = ''.join(f'<p>{E(p)}</p>' for p in s['paras'])
    gulls = ''.join(f'<span class="gull g{i}">{GULL}</span>' for i in range(1, 4))
    top = (f'<section class="sec chef-light" aria-labelledby="chefName"><div class="wrap chef-in">'
           f'<figure class="chef-pic" data-rv><img src="{E(src(s["img"]))}"{srcset(s["img"])} alt="{E(s["name"])}, {E(s["role"]).lower()}" loading="lazy" decoding="async">'
           f'<figcaption><b>{E(s["name"])}</b>{E(s["role"])}</figcaption></figure>'
           f'<div class="chef-txt"><div class="num" data-rv>{E(s["kicker"])}</div><h2 id="chefName" data-rv>{E(s["name"])}</h2>'
           f'<p class="chef-role" data-rv>{E(s["role"])}</p>'
           f'<p class="chef-intro" data-rv>{E(s.get("intro", ""))}</p>'
           f'<dl class="chef-facts" data-rv>{"".join(f"<div><dt>{E(a)}</dt><dd>{E(d)}</dd></div>" for a, d in s.get("facts", []))}</dl>'
           f'<a class="btn" href="{href("menu")}" data-rv data-magnet>Смотреть меню шефа</a></div></div></section>')
    mask = ('<svg class="story-mask" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><defs><mask id="italiaMask" maskUnits="userSpaceOnUse" x="-4000" y="-4000" width="9600" height="8900">'
            '<rect x="-4000" y="-4000" width="9600" height="8900" fill="#fff"/><text class="story-word" x="800" y="560" text-anchor="middle">ITALIA</text></mask></defs>'
            '<rect class="story-veil" x="-4000" y="-4000" width="9600" height="8900" mask="url(#italiaMask)"/></svg>')
    story = (f'<section class="chef-story" aria-label="История шефа"><div class="story-stage" aria-hidden="true"><div class="chef-bg">'
             f'<img src="{E(src(s["bg2"]))}"{srcset(s["bg2"])} alt="" loading="lazy" decoding="async"></div><div class="story-shade"></div>{mask}'
             f'<p class="story-hint">Родом с юга Италии</p></div>'
             f'<div class="wrap story-in"><div class="story-txt">{paras}</div><blockquote>{E(s["quote"])}</blockquote></div>'
             f'<p class="chef-place">{E(" · ".join(x for x in (s["place2"], s["credit2"]) if x))}</p></section>')
    return top + story

def b_bullets(s):
    lis = ''.join(f'<li>{E(b)}</li>' for b in s['items'])
    return (f'<section class="sec"><div class="wrap"><div class="split">{img(s["img"], s["title"], "img ph")}'
            f'<div data-rv><h3>{E(s["title"])}</h3><ul class="blist">{lis}</ul></div></div></div></section>')

def b_legal(s):
    out = []
    for ln in open('legal.txt', encoding='utf-8').read().strip().split('\n'):
        if ln.startswith('### '): out.append(f'<h3>{E(ln[4:])}</h3>')
        elif ln.startswith('## '): out.append(f'<h2>{E(ln[3:])}</h2>')
        else:
            t = E(ln)
            t = re.sub(r'(https?://[^\s]+)', r'<a href="\1">\1</a>', t)
            t = t.replace(SITE['email'], f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>')
            out.append(f'<p>{t}</p>')
    return f'<section class="sec"><div class="wrap"><article class="legal">{"".join(out)}</article></div></section>'

BLOCKS = {k[2:]: v for k, v in globals().items() if k.startswith('b_')}

# ---------- shared ----------
def cta():
    S = SITE
    return (f'<section class="cta"><div class="marq" aria-hidden="true">{"Завтраки · Ужины · Банкеты · Мероприятия · Доставка · " * 2}</div><div class="wrap">'
            f'<h2>Ваш стол<br><em>уже накрывают</em></h2><div class="cta-grid">'
            f'<div><p><b>{E(S["address"])}</b>{E(S["hours"])}. {E(S["breakfast"])}</p></div>'
            f'<div><p><b><a href="tel:{S["phone_raw"]}">{E(S["phone"])}</a></b><a href="tel:{S["phone2_raw"]}">{E(S["phone2"])}</a></p></div>'
            f'<div><a class="btn" href="{href("contacts#bron")}" data-magnet>Забронировать стол</a></div></div></div></section>')

def header(cur):
    nav = ''.join(f'<a href="{href(p["slug"])}"{" aria-current=page" if p["slug"] == cur else ""}>{E(p.get("short", p["name"]))}</a>' for p in PAGES if p.get('nav'))
    items = ''.join(f'<li><a href="{href(p["slug"])}"{" aria-current=page" if p["slug"] == cur else ""}>{E(p["name"])}</a></li>' for p in PAGES if not p.get('footer_only'))
    S = SITE
    return (f'<a class="skip" href="#main">К содержанию</a><header class="hdr"><div class="wrap"><a href="{href("")}" class="logo" aria-label="Ботаника — на главную">{logo()}</a>'
            f'<nav class="nav" aria-label="Основное меню">{nav}</nav><a class="tel" href="tel:{S["phone_raw"]}">{E(S["phone"])}</a>'
            f'<a class="btn" href="{href("contacts#bron")}" data-magnet>Забронировать</a>'
            f'<button class="burger" type="button" aria-expanded="false" aria-controls="mnav"><i></i><span>Меню</span></button></div></header>'
            f'<div class="mnav" id="mnav"><ol>{items}</ol><aside><p><b>{E(S["address"])}</b>{E(S["city"])}</p><p><b>{E(S["hours"])}</b>{E(S["breakfast"])}</p>'
            f'<p><b><a href="tel:{S["phone_raw"]}">{E(S["phone"])}</a></b><a href="mailto:{S["email"]}">{E(S["email"])}</a></p><p><b>Метро</b>{E(S["metro"])}</p></aside></div>')

def footer():
    S = SITE
    col = lambda title, slugs: f'<div><h4>{title}</h4><ul>' + ''.join(f'<li><a href="{href(s)}">{E(BYSLUG[s]["name"])}</a></li>' for s in slugs) + '</ul></div>'
    return (f'<footer class="ftr"><div class="wrap"><div class="ftr-grid"><div><a class="logo" href="{href("")}" aria-label="Ботаника">{logo("since", True)}</a>'
            f'<p>{E(S["city"])}, {E(S["address"])}<br>{E(S["hours"])}<br><a href="tel:{S["phone_raw"]}">{E(S["phone"])}</a> · <a href="tel:{S["phone2_raw"]}">{E(S["phone2"])}</a><br>м. {E(S["metro"])}</p></div>'
            f'{col("Ресторан", ["menu", "kitchen", "breakfast", "bar", "about"])}{col("Мероприятия", ["halls", "events", "gallery"])}{col("Гостям", ["contacts", "delivery", "specials", "card"])}</div>'
            f'<div class="ftr-bot"><span>© Ботаника, {S["since"]}–2026 · {E(S["legal"])}</span>'
            f'<span><a href="mailto:{S["email_footer"]}">{S["email_footer"]}</a> · <a href="{E(S["max"])}" target="_blank" rel="noopener">Max</a> · <a href="{href("privacypolicy")}">Политика конфиденциальности</a></span></div></div></footer>')

def jsonld(p):
    S = SITE
    rest = {"@context": "https://schema.org", "@type": "Restaurant", "name": S['name'], "url": S['url'] + '/',
            "image": S['url'] + '/media/p/hall-main.jpg', "foundingDate": S['since'], "telephone": S['phone'], "email": S['email'],
            "servesCuisine": ["Итальянская"], "acceptsReservations": True, "menu": S['url'] + '/menu/',
            "address": {"@type": "PostalAddress", "streetAddress": S['street_schema'], "addressLocality": S['city'], "addressCountry": "RU"},
            "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "10:00", "closes": "23:59"}]}
    out = [rest]
    if p['slug']:
        out.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": S['url'] + '/'},
            {"@type": "ListItem", "position": 2, "name": p['name'], "item": f"{S['url']}/{p['slug']}/"}]})
    for s in p.get('sections', []):
        if s['type'] == 'faq':
            out.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": STRIP(a)}} for q, a in s['items']]})
        if s['type'] == 'menu' and p['slug'] == 'menu':
            out.append({"@context": "https://schema.org", "@type": "Menu", "name": "Меню ресторана Ботаника", "hasMenuSection": [
                {"@type": "MenuSection", "name": c['title'], "hasMenuItem": [
                    {"@type": "MenuItem", "name": n, "description": d, "offers": {"@type": "Offer", "price": re.sub(r'\D', '', pr), "priceCurrency": "RUB"}} for n, d, pr, t, *_ in c['dishes']]} for c in s['cats']]})
    return ''.join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in out)

def page_hero(p):
    acts = ''.join(f'<a class="btn{" ghost" if i else ""} fade" href="{E(href(u))}"{ext(u)}{" data-magnet" if not i else ""}>{E(t)}</a>' for i, (t, u) in enumerate(p.get('acts', [])))
    if p.get('video'):
        media = f'<div class="img" data-label="{E(p["h1"])}"><video data-loop autoplay muted loop playsinline preload="metadata" poster="{E(src(p["img"]))}" src="{E(asset(p["video"]))}"></video></div>'
    else:
        media = img(p['img'], p['h1'], eager=True)
    slot = '<!-- VIDEO: замените картинку на видеопетлю — добавьте video="media/....mp4" странице в content.py -->' if p.get('video_slot') else ''
    return (f'<section class="phero {p.get("hero_cls", "")}">{slot}{media}<div class="shade"></div><div class="wrap">'
            f'<ol class="crumbs fade" aria-label="Хлебные крошки"><li><a href="{href("")}">Главная</a></li><li aria-current="page">{E(p["name"])}</li></ol>'
            f'<h1>{E(p["h1"])}</h1><p class="lead fade">{E(p["lead"])}</p>{f"<div class=acts>{acts}</div>" if acts else ""}</div></section>')

HOME_TOUR = [(0, 'I — Зал', 'Тёплое дерево и кирпич', 'Интерьер обновлён в 2019 году по проекту архитектора Евгения Митты: фактурный кирпич, тёплое дерево и мягкий свет.'),
             (10.5, 'II — Встреча', 'Большая Грузинская, 61с1', 'Между Белорусской и Маяковской. Открыты ежедневно с 10:00 до 00:00.'),
             (14.5, 'III — Правый зал', 'Винный шкаф и камин', 'Правый зал вмещает до 35 гостей — с винным шкафом и камином.'),
             (23.5, 'IV — Левый зал', 'Винил и экран', 'Левый зал — до 40 гостей, с проигрывателем винила и экраном. При полном закрытии ресторан принимает до 100 гостей.'),
             (28, 'V — Вино', 'Более 150 позиций', 'Винная карта — более 150 позиций. Каждый месяц — специальные предложения.')]

def home():
    S = SITE
    caps = ''.join(f'<div class="cap" data-t="{t}"><div class="cap-n">{E(n)}</div><h3>{E(h)}</h3><p>{E(d)}</p></div>' for t, n, h, d in HOME_TOUR)
    chaps = ''.join(f'<li>{E(n.split("— ")[1])}</li>' for _, n, _, _ in HOME_TOUR)
    sections = [dict(img='tartare', title='Меню', text='Итальянская классика и сезонные блюда.', href='menu', more='Смотреть меню'),
                dict(img='s164', title='Кухня и шеф', text='Шеф готовит у стола: паста в сырной голове, тартар, фламбе.', href='kitchen', more='О кухне'),
                dict(img='i5', title='Залы', text='Левый зал до 40 гостей, правый — до 35, полное закрытие — до 100.', href='halls', more='Смотреть залы'),
                dict(img='L50', title='Мероприятия', text='Банкеты от 3 500 ₽ на гостя, свадьбы, дни рождения, корпоративы.', href='events', more='Форматы и заявка'),
                dict(img='benedict', title='Завтраки', text='Будни 10:00–13:00, выходные 10:00–16:00.', href='breakfast', more='Меню завтраков'),
                dict(img='L54', title='Бар и вино', text='Более 150 позиций винной карты и авторские коктейли.', href='bar', more='Винная карта')]
    TOUR_HTML = (f'<section class="tour" id="tour" aria-label="Прогулка по ресторану" data-duration="32.6">'
            f'<video id="tourVideo" muted playsinline preload="auto" poster="{asset("media/poster.jpg")}" data-src="{asset("media/tour-1280.mp4")}" data-src-sm="{asset("media/tour-854.mp4")}"></video>'
            f'<div class="shade2" aria-hidden="true"></div><p class="tour-hint">Прогулка по ресторану · листайте</p>{caps}'
            f'<nav class="chap" aria-hidden="true"><ul>{chaps}</ul></nav><div class="tour-prog"></div><button type="button" class="tour-skip" data-skip aria-label="Пропустить видео-прогулку и перейти дальше"><span>Пропустить прогулку</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button></section>')
    return (f'<div class="pre" aria-hidden="true"><div class="pre-name">{logo()}</div><div class="pre-count">0</div><div class="pre-line"></div></div>'
            f'<section class="hero" aria-label="Ботаника">{img("hero", "Зал Ботаники: круглый стол под люстрой, винные полки и деревянные панели", eager=True)}<div class="shade"></div>'
            f'<div class="hero-in wrap"><p class="kicker fade">Итальянский ресторан на Большой Грузинской с историей более 20 лет</p>'
            f'<h1 class="hero-title"><span class="sr">Ботаника — итальянский ресторан в Москве</span>{logo()}</h1><div class="hero-bar">'
            f'<div class="fade"><b>{E(S["address"])}</b>{E(S["city"])}</div><div class="fade"><b>{E(S["hours"])}</b>м. {E(S["metro"])}</div>'
            + (f'<div class="fade"><b>Листайте вниз</b>Покажем ресторан изнутри<button type="button" class="skip-link" data-skip>Пропустить прогулку ↓</button></div>' if SHOW_TOUR else f'<div class="fade"><b><a href="tel:{S["phone_raw"]}">{E(S["phone"])}</a></b>бронирование столов</div>') + f'<a class="btn fade" href="{href("contacts#bron")}" data-magnet>Забронировать стол</a></div></div></section>'
            + (TOUR_HTML if SHOW_TOUR else '')
            + b_prose(dict(text=HOME_PROSE))
            + b_facts(dict(items=[('2006', '', 'год открытия на Большой Грузинской', False), ('150+', '', 'позиций в винной карте', False), ('до 100', '', 'гостей при полном закрытии', False)]))
            + b_cards(dict(title='Ботаника изнутри', lead='Всё, что нужно знать до визита.', cols=3, items=sections))
            + f'<section class="sec atmo"><div class="wrap atmo-grid">'
            f'<div class="atmo-txt" data-rv><div class="atmo-head"><div class="num">Атмосфера</div><h2>Вечер в&nbsp;Ботанике</h2>'
            f'<p>Свет становится тише, зал наполняется разговорами, а у винной стены выбирают бутылку к ужину.</p></div>'
            f'<div class="acts"><a class="btn ghost" href="{href("halls")}">Смотреть залы</a><a class="ulink" href="{href("gallery")}">Галерея →</a></div></div>'
            + ''.join((f'<figure class="img ph atmo-{i}" data-label="{l}" style="margin:0"><video data-inview muted loop playsinline preload="metadata" poster="{src(pk)}" src="{asset(v)}" aria-label="{l}"></video>' if v else
                       f'<figure class="img ph atmo-{i}" data-label="{l}" style="margin:0"><img src="{E(src(pk))}"{srcset(pk)} alt="{l}" loading="lazy" decoding="async">')
                      + f'<figcaption><span>0{i}</span>{l}</figcaption></figure>'
                      for i, (v, pk, l) in enumerate([('media/n/v4458.mp4', 'v4458', 'Вход на Большой Грузинской'), ('', 'L54', 'Коктейль у бара'), ('media/loop-wine.mp4', 'wine', 'Винная стена'), ('', 'wheel', 'Шеф у стола'), ('media/n/v4374r.mp4', 'v4374r', 'Ужин')], 1))
            + f'</div></section>')

def render(p):
    S = SITE
    canon = S['url'] + ('/' + p['slug'] + '/' if p['slug'] else '/')
    og = src(p.get('img', 'hero')) if not PREVIEW else ''
    og_abs = og if og.startswith('http') else S['url'] + og
    body = home() if p.get('home') else page_hero(p) + ''.join(BLOCKS[s['type']](s) for s in p.get('sections', []))
    if p.get('cta', True): body += cta()
    return f'''<!DOCTYPE html>
<html lang="ru" class="js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(p['title'])}</title>
<meta name="description" content="{E(p['desc'])}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:locale" content="ru_RU"><meta property="og:site_name" content="Ботаника">
<meta property="og:title" content="{E(p['title'])}"><meta property="og:description" content="{E(p['desc'])}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{E(og_abs)}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#582d37">
<link rel="icon" href="{asset('assets/favicon.svg')}" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@300;400;500&family=Lora:ital,wght@0,400;0,500;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{asset('assets/site.css')}">
{jsonld(p)}
</head>
<body>
<div class="grain" aria-hidden="true"></div>
{header(p['slug'])}
<main id="main">{body}</main>
{footer()}
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/lenis@1.1.13/dist/lenis.min.js"></script>
<script src="{asset('assets/site.js')}"></script>
</body>
</html>'''

def not_found():
    p = dict(slug='404', name='Страница не найдена', h1='Такой страницы нет', lead='Возможно, она переехала. Начните с главной или загляните в меню.',
             img='hall', acts=[('На главную', ''), ('Меню', 'menu')], title='Страница не найдена — Ботаника', desc='Страница не найдена.', sections=[], cta=False)
    return render(p).replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="canonical"')

if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    shutil.copytree('assets', f'{OUT}/assets'); shutil.copytree('media', f'{OUT}/media')
    for p in PAGES:
        if PREVIEW: path = f'{OUT}/{p["slug"] or "index"}.html'
        else:
            d = f'{OUT}/{p["slug"]}' if p['slug'] else OUT; os.makedirs(d, exist_ok=True); path = f'{d}/index.html'
        open(path, 'w', encoding='utf-8').write(render(p))
    open(f'{OUT}/404.html', 'w', encoding='utf-8').write(not_found())
    if not PREVIEW:
        urls = ''.join(f'<url><loc>{SITE["url"]}/{p["slug"] + "/" if p["slug"] else ""}</loc></url>' for p in PAGES)
        open(f'{OUT}/sitemap.xml', 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
        open(f'{OUT}/robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE["url"]}/sitemap.xml\nHost: {SITE["url"]}\n')
        open(f'{OUT}/.nojekyll', 'w').write('')
        # committed copy for hosts that serve files as-is without running a build (Replit static)
        shutil.rmtree('site-dist', ignore_errors=True); shutil.copytree(OUT, 'site-dist')
    print('built', OUT, len(PAGES), 'pages')
