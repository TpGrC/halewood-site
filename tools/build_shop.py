#!/usr/bin/env python3
"""Builds the commercial pages in all 9 languages:
store, checkout, account, business, contact, support, about.

Run from the repo root:  python3 tools/build_shop.py
Texts: tools/shop_text.py. Cart and checkout logic: assets/shop.js. Look: assets/shop.css (+ home.css).
Payments: Gumroad (merchant of record). Forms post to windrova-api worker /hw/contact -> Halewood Mail.
"""
import os, sys, html, json
sys.path.insert(0, os.path.dirname(__file__))
from shop_text import TEXT

LANGS = ['en', 'el', 'de', 'es', 'fr', 'it', 'pl', 'pt', 'ru']
SITE = 'https://halewoodsystems.com'
GR = 'https://halewoodsystems.gumroad.com/l/'
FORM_URL = 'https://windrova-api.thomaslipknot1.workers.dev/hw/contact'
V = 'v=1'
PAGES = ['store', 'checkout', 'account', 'business', 'contact', 'support', 'about']
NOINDEX = {'checkout'}

E = html.escape
AR = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9M8.5 4.5 12 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
I = {  # simple line icons
 'lock': '<path d="M6 10V7a6 6 0 0 1 12 0v3M5 10h14v11H5z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'bolt': '<path d="M13 2 4 14h7l-1 8 9-12h-7z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'doc': '<path d="M6 2h9l4 4v16H6zM14 2v5h5M9 12h7M9 16h7" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'shield': '<path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5z M8.5 12l2.5 2.5 4.5-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'box': '<path d="M3 7l9-4 9 4v10l-9 4-9-4zM3 7l9 4 9-4M12 11v10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'key': '<circle cx="8" cy="15" r="4" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M11 12l9-9M17 6l3 3M15 8l2 2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
 'cycle': '<path d="M20 12a8 8 0 0 1-14.3 5M4 12a8 8 0 0 1 14.3-5M18 3v4h-4M6 21v-4h4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
 'book': '<path d="M4 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4zM20 4h-6a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h6z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'mail': '<path d="M3 5h18v14H3zM3 6l9 7 9-7" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'users': '<circle cx="9" cy="8" r="3.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M2.5 20c.8-3.4 3.4-5.5 6.5-5.5s5.7 2.1 6.5 5.5M16 4.8a3.5 3.5 0 0 1 0 6.5M18 14.8c1.8.8 3 2.6 3.5 5.2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
 'card': '<path d="M3 6h18v12H3zM3 10h18M7 15h4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
 'code': '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
 'globe': '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z" fill="none" stroke="currentColor" stroke-width="1.6"/>',
 'chat': '<path d="M4 4h16v12H9l-5 4z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
}
def ic(n, cls='ci'): return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{I[n]}</svg>'

def pre(l): return '' if l == 'en' else '/' + l
def path(l, page): return f'{pre(l)}/{page}/'
def exists(p): return os.path.exists(p.strip('/') + '/index.html') if p.strip('/') else True
def svc(l): return {'en': '/services/', 'el': '/el/ypiresies/'}.get(l) or (f'/{l}/services/' if exists(f'/{l}/services/') else '/services/')
def helpp(l): return f'{pre(l)}/help/' if exists(f'{pre(l)}/help/') else '/help/'
def legal(l, x): return f'{pre(l)}/legal/{x}/' if exists(f'{pre(l)}/legal/{x}/') else f'/legal/{x}/'
def prod(l, x): return f'{pre(l)}/products/{x}/' if exists(f'{pre(l)}/products/{x}/') else f'/products/{x}/'

def head(l, t, page, title, desc):
    alts = ''.join(f'<link href="{SITE}{path(x, page)}" hreflang="{x}" rel="alternate"/>' for x in LANGS) + f'<link href="{SITE}{path("en", page)}" hreflang="x-default" rel="alternate"/>'
    robots = '<meta content="noindex" name="robots"/>' if page in NOINDEX else ''
    return f'''<!DOCTYPE html>
<html lang="{l}">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width,initial-scale=1" name="viewport"/>
<title>{E(title)}</title>
<meta content="{E(desc)}" name="description"/>{robots}
<meta content="{E(title)}" property="og:title"/>
<meta content="{E(desc)}" property="og:description"/>
<meta content="https://halewoodsystems.com/img/og.jpg" property="og:image"/>
<meta content="website" property="og:type"/>
<meta content="#05070a" name="theme-color"/>
<link href="/favicon-48.png" rel="icon" type="image/png"/><link href="/apple-touch-icon.png" rel="apple-touch-icon"/>
<link href="/assets/site.css?v=25" rel="stylesheet"/><link href="/assets/shop.css?{V}" rel="stylesheet"/>
<link href="{SITE}{path(l, page)}" rel="canonical"/>
{alts}
</head>
<body class="sp-page">
<header id="nav"></header>
<main class="sp">
'''

FOOT = '''</main>
<footer id="foot"></footer>
<script src="/assets/site.js?v=28"></script>
<script data-cf-beacon='{"token": "a11dfd5ee7a843d0b247e834f27c971c"}' defer="" src="https://static.cloudflareinsights.com/beacon.min.js"></script>
</body>
</html>
'''

def hero(t, eye, h1, lead, cta=''):
    return f'<section class="s-hero"><div class="c-wrap"><p class="c-eye">{E(eye)}</p><h1>{E(h1)}</h1><p class="c-lead">{E(lead)}</p>{f"<div class=c-cta>{cta}</div>" if cta else ""}</div></section>\n'

def faq(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{E(q)}</summary><p>{a}</p></details>' for q, a in items) + '</div>'

def form(l, t, topic=None, seats=False, fid='quote'):
    sel = ''
    if topic is None:
        opts = ''.join(f'<option value="{v}">{E(t["t_" + v])}</option>' for v in ['sales', 'support', 'billing', 'contact'])
        sel = f'<label class="full">{E(t["f_topic"])}<select name="topic">{opts}</select></label>'
    hid = f'<input type="hidden" name="topic" value="{topic}"/>' if topic else ''
    prods = ['Archstride Pro', 'Windrova Premium', 'Halewood E-Rechnung', 'DocNudge', t['svc_h'], t['p_other']]
    biz = (f'<label>{E(t["f_company"])}<input name="company" autocomplete="organization"/></label>'
           f'<label>{E(t["f_country"])}<input name="country" autocomplete="country-name"/></label>'
           f'<label>{E(t["f_product"])}<select name="product">{"".join(f"<option>{E(p)}</option>" for p in prods)}</select></label>'
           f'<label>{E(t["f_seats"])}<input name="seats" type="number" min="1" inputmode="numeric"/></label>') if seats else ''
    return f'''<form class="hw-form" id="{fid}" data-url="{FORM_URL}" data-ok="{E(t['f_ok'])}" data-err="{E(t['f_err'])}" data-lang="{l}" novalidate>{hid}{sel}
<label>{E(t["f_name"])} *<input name="name" required autocomplete="name"/></label>
<label>{E(t["f_email"])} *<input name="email" type="email" required autocomplete="email"/></label>
{biz}<label class="full">{E(t["f_msg"])} *<textarea name="message" required></textarea></label>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"/>
<div class="fx"><button class="c-btn c-btn-p" type="submit">{E(t["f_send"])}{AR}</button><small>{E(t["f_priv"])}</small></div>
</form>'''

def store(l, t):
    trust = ''.join(f'<div>{ic(i, "")}<p style="margin:0"><b>{E(t[h])}</b><span>{E(t[s])}</span></p></div>' for i, h, s in
                    [('lock', 'tr1h', 'tr1t'), ('bolt', 'tr2h', 'tr2t'), ('doc', 'tr3h', 'tr3t'), ('shield', 'tr4h', 'tr4t')])
    def card(pid, slug, name, img, tag, desc, price, unit, feats, page):
        fl = ''.join(f'<li>{E(t[f])}</li>' for f in feats)
        return f'''<article class="pc"><a class="pc-img" href="{page}"><img alt="{E(name)}" src="{img}" loading="lazy" width="1280" height="800"/></a>
<div class="pc-b"><span class="pc-tag">{E(t[tag])}</span><h3>{E(name)}</h3><p>{E(t[desc])}</p>
<div class="pc-pr"><b>{price}</b><span>{E(unit)}</span></div><ul>{fl}</ul>
<div class="pc-a"><button class="c-btn c-btn-p" type="button" data-add="{pid}">{E(t["add"])}</button><a class="c-btn c-btn-d" href="{GR}{slug}?wanted=true">{E(t["buy"])}</a></div>
<a class="pc-d" href="{page}">{E(t["details"])} →</a></div></article>'''
    cards = (card('archstride', 'archstride-pro', 'Archstride Pro', '/img/archstride/hero.jpg', 'a_tag', 'a_desc', '€79', t['unit_a'], ['a_f1', 'a_f2', 'a_f3', 'a_f4'], prod(l, 'archstride'))
             + card('windrova', 'windrova-premium', 'Windrova Premium', '/img/windrova/hero.jpg', 'w_tag', 'w_desc', '€2.49', t['per_m'], ['w_f1', 'w_f2', 'w_f3', 'w_f4'], prod(l, 'windrova'))
             + card('erechnung', 'e-rechnung', 'Halewood E-Rechnung', '/img/brand/erechnung.svg', 'e_tag', 'e_desc', '€7', t['per_m'], ['e_f1', 'e_f2', 'e_f3', 'e_f4'], GR + 'e-rechnung'))
    bans = (f'<div class="bans"><a class="ban" href="{path(l, "business")}"><div><h3>{E(t["biz_h"])}</h3><p>{E(t["biz_t"])}</p></div><span class="c-btn c-btn-p">{E(t["biz_b"])}{AR}</span></a>'
            f'<a class="ban l" href="{svc(l)}"><div><h3>{E(t["svc_h"])}</h3><p>{E(t["svc_t"])}</p></div><span class="c-btn c-btn-d">{E(t["svc_b"])}{AR}</span></a></div>')
    qa = [(t['q1'], E(t['a1'])), (t['q2'], E(t['a2'])), (t['q3'], E(t['a3'])), (t['q4'], E(t['a4'])), (t['q5'], E(t['a5'])),
          (t['q6'], f'{E(t["a6"])} <a href="{legal(l, "refunds")}">→</a>')]
    return (hero(t, t['st_eye'], t['st_h1'], t['st_lead']) + f'<div class="trust">{trust}</div>\n'
            + f'<section class="s-sec g"><div class="c-wrap"><div class="pgrid">{cards}</div>{bans}</div></section>\n'
            + f'<section class="s-sec"><div class="c-wrap"><h2 class="c-h2">{E(t["faq_h"])}</h2>{faq(qa)}</div></section>\n')

def checkout(l, t):
    keys = ['co_sum', 'co_edit', 'co_sub', 'co_vat', 'co_vatv', 'co_pay', 'co_payt', 'co_btn', 'co_multi', 'co_step', 'co_after', 'co_inv', 'co_invb', 'co_empty', 'co_back']
    data = {k: t[k] for k in keys}
    data['quote'] = path(l, 'business') + '#quote'; data['store'] = path(l, 'store')
    return (hero(t, t['st_eye'], t['co_h1'], t['co_lead'])
            + f'<section class="s-sec g"><div class="c-wrap"><div id="co"></div></div></section>\n'
            + f'<script>window.HWCO={json.dumps(data, ensure_ascii=False)}</script>\n')

def account(l, t):
    cta = (f'<a class="c-btn c-btn-p" href="https://gumroad.com/login">{E(t["ac_in"])}{AR}</a>'
           f'<a class="c-btn c-btn-s" href="https://gumroad.com/signup">{E(t["ac_new"])}</a>')
    lib = 'https://app.gumroad.com/library'
    cards = ''.join(f'<a class="cc" href="{lib}">{ic(i)}<h3>{E(t[h])}</h3><p>{E(t[d])}</p><span class="go">{E(t["ac_lib"])}{AR}</span></a>' for i, h, d in
                    [('box', 'ac1h', 'ac1t'), ('key', 'ac2h', 'ac2t'), ('cycle', 'ac3h', 'ac3t'), ('doc', 'ac4h', 'ac4t')])
    return (hero(t, t['ac_eye'], t['ac_h1'], t['ac_lead'], cta)
            + f'<section class="s-sec g"><div class="c-wrap"><div class="cg">{cards}</div><p class="ac-note">{E(t["ac_note"])}</p></div></section>\n'
            + f'<section class="s-sec"><div class="c-wrap fw"><div><h2 class="c-h2">{E(t["ac_help"])}</h2><p class="c-lead" style="color:#5b6472">{E(t["ac_helpt"])}</p>'
            + f'<p style="margin-top:28px"><a class="c-btn c-btn-d" href="mailto:billing@halewoodsystems.com">billing@halewoodsystems.com</a></p></div>{form(l, t, "billing", fid="help")}</div></section>\n')

def business(l, t):
    cta = f'<a class="c-btn c-btn-p" href="#quote">{E(t["bz_cta"])}{AR}</a><a class="c-btn c-btn-s" href="mailto:sales@halewoodsystems.com">sales@halewoodsystems.com</a>'
    cards = ''.join(f'<div class="cc">{ic(i)}<h3>{E(t[h])}</h3><p>{E(t[d])}</p></div>' for i, h, d in
                    [('users', 'bz1h', 'bz1t'), ('card', 'bz2h', 'bz2t'), ('code', 'bz3h', 'bz3t')])
    steps = ''.join(f'<li>{E(t[s])}</li>' for s in ['s1', 's2', 's3', 's4'])
    return (hero(t, t['bz_eye'], t['bz_h1'], t['bz_lead'], cta)
            + f'<section class="s-sec"><div class="c-wrap"><div class="cg c3">{cards}</div></div></section>\n'
            + f'<section class="s-sec g"><div class="c-wrap"><h2 class="c-h2">{E(t["bz_sh"])}</h2><ol class="steps">{steps}</ol></div></section>\n'
            + f'<section class="s-sec"><div class="c-wrap fw"><div><p class="c-eye">{E(t["t_sales"])}</p><h2 class="c-h2">{E(t["f_h"])}</h2><p class="c-lead" style="color:#5b6472">{E(t["bz_lead"])}</p>'
            + f'<p style="margin-top:28px"><a class="c-btn c-btn-d" href="mailto:sales@halewoodsystems.com">sales@halewoodsystems.com</a></p></div>{form(l, t, "sales", seats=True)}</div></section>\n')

def contact(l, t):
    deps = [('sales', 'users', 'd1t'), ('support', 'chat', 'd2t'), ('billing', 'card', 'd3t'), ('contact', 'mail', 'd4t')]
    cards = ''.join(f'<a class="cc" href="mailto:{u}@halewoodsystems.com">{ic(i)}<h3>{E(t["t_" + u])}</h3><p>{E(t[d])}</p><span class="ml">{u}@halewoodsystems.com</span></a>' for u, i, d in deps)
    return (hero(t, t['ct_eye'], t['ct_h1'], t['ct_lead'])
            + f'<section class="s-sec g"><div class="c-wrap"><div class="cg">{cards}</div></div></section>\n'
            + f'<section class="s-sec"><div class="c-wrap fw"><div><h2 class="c-h2">{E(t["ct_form"])}</h2><p class="c-lead" style="color:#5b6472">{E(t["ct_lead"])}</p></div>{form(l, t, None, fid="msg")}</div></section>\n')

def support(l, t):
    cards = [(path(l, 'account'), 'key', 'g1h', 'g1t'), (path(l, 'contact') + '?t=billing#msg', 'card', 'g2h', 'g2t'), (helpp(l), 'book', 'g3h', 'g3t'), (path(l, 'contact') + '?t=support#msg', 'chat', 'g4h', 'g4t')]
    cg = ''.join(f'<a class="cc" href="{h}">{ic(i)}<h3>{E(t[a])}</h3><p>{E(t[b])}</p><span class="go">{AR}</span></a>' for h, i, a, b in cards)
    qa = [(t['sq1'], E(t['sa1'])), (t['sq2'], E(t['sa2'])), (t['sq3'], E(t['sa3'])), (t['sq4'], E(t['sa4'])), (t['sq5'], E(t['sa5'])),
          (t['sq6'], f'{E(t["sa6"])} <a href="{legal(l, "privacy")}">→</a>')]
    cta = f'<a class="c-btn c-btn-p" href="{path(l, "contact")}?t=support#msg">{E(t["g4h"])}{AR}</a><a class="c-btn c-btn-s" href="mailto:support@halewoodsystems.com">support@halewoodsystems.com</a>'
    return (hero(t, t['sp_eye'], t['sp_h1'], t['sp_lead'], cta)
            + f'<section class="s-sec g"><div class="c-wrap"><div class="cg">{cg}</div></div></section>\n'
            + f'<section class="s-sec"><div class="c-wrap"><h2 class="c-h2">{E(t["sp_faq"])}</h2>{faq(qa)}</div></section>\n')

def about(l, t):
    pil = [(prod(l, 'windrova'), 'globe', 'w1h', 'w1t'), (svc(l), 'code', 'w2h', 'w2t'), (f'{pre(l)}/games/' if exists(f'{pre(l)}/games/') else '/games/', 'box', 'w3h', 'w3t')]
    cg = ''.join(f'<a class="cc" href="{h}"><span class="n">0{n}</span><h3>{E(t[a])}</h3><p>{E(t[b])}</p><span class="go">{AR}</span></a>' for n, (h, i, a, b) in enumerate(pil, 1))
    pr = ''.join(f'<div class="cc">{ic(i)}<h3>{E(t[a])}</h3><p>{E(t[b])}</p></div>' for i, a, b in [('globe', 'pr1h', 'pr1t'), ('shield', 'pr2h', 'pr2t'), ('doc', 'pr3h', 'pr3t')])
    cta = f'<a class="c-btn c-btn-p" href="{path(l, "contact")}">{E(t["ct_eye"])}{AR}</a><a class="c-btn c-btn-s" href="{path(l, "store")}">{E(t["st_eye"])}</a>'
    return (hero(t, t['ab_eye'], t['ab_h1'], t['ab_lead'])
            + f'<section class="s-sec"><div class="c-wrap ab-m"><p class="c-eye">{E(t["ab_mh"])}</p><p>{E(t["ab_mt"])}</p></div></section>\n'
            + f'<section class="s-sec g"><div class="c-wrap"><h2 class="c-h2">{E(t["ab_wh"])}</h2><div class="cg c3">{cg}</div></div></section>\n'
            + f'<section class="s-sec k"><div class="c-wrap"><h2 class="c-h2">{E(t["ab_ph"])}</h2><div class="cg c3">{pr}</div></div></section>\n'
            + f'<section class="s-hero" style="padding:110px 0;text-align:left"><div class="c-wrap"><h1 style="font-size:clamp(36px,4.6vw,64px)">{E(t["ab_ch"])}</h1><p class="c-lead">{E(t["ab_ct"])}</p><div class="c-cta">{cta}</div></div></section>\n')

BUILD = dict(store=(store, 'st_title', 'st_desc'), checkout=(checkout, 'co_title', 'co_lead'), account=(account, 'ac_title', 'ac_lead'),
             business=(business, 'bz_title', 'bz_lead'), contact=(contact, 'ct_title', 'ct_lead'), support=(support, 'sp_title', 'sp_lead'), about=(about, 'ab_title', 'ab_lead'))

for l in LANGS:
    t = TEXT[l]
    for page in PAGES:
        fn, tk, dk = BUILD[page]
        out = head(l, t, page, t[tk], t[dk]) + fn(l, t) + FOOT
        p = path(l, page).strip('/') + '/index.html'
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(out)
print('built', len(LANGS) * len(PAGES), 'pages')
