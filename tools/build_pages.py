import re
import os, textwrap
import pathlib; R=str(pathlib.Path(__file__).resolve().parent.parent)
YT='https://www.youtube.com/@HalewoodSystems'
DON='https://buy.stripe.com/14AcMY4rr24U6Pqec0dUY02'
MAIL='halewoodsystems@gmail.com'
# Gumroad checkout links (fill in when the products exist); empty = "On sale soon"
LIVE=False   # turn on once the Gumroad products are published
G='https://halewoodsystems.gumroad.com/l/'
BUY={k:(G+v if LIVE else '') for k,v in {'driver':'kyrofix-driver-updater-pro','cleaner':'kyrofix-cleaner-pro','backup':'kyrofix-backup-pro','space':'kyrofix-space-pro','shredder':'kyrofix-shredder-pro','photo':'kyrofix-photo-cleaner-pro'}.items()}
def buybtn(k,label='Buy Pro'):
    return f'<a class="btn p" href="{BUY[k]}" target="_blank" rel="noopener">{label}</a>' if BUY[k] else '<span class="btn p off">On sale soon</span>'
SALEBADGE=lambda k:'<span class="badge live">Pro</span>' if BUY[k] else '<span class="badge soon">Pro</span>'
PRONOTE='<p class="updated" style="text-align:center">One-time payment, no subscription. After buying you get your key at <a href="/activate/">halewoodsystems.com/activate</a>.</p>'
KF_ICO='<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/></svg>'
SG_ICO='<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="11" rx="4"/><path d="M7 11v3M5.5 12.5h3M15 12h.01M18 13h.01"/></svg>'
import json as _json
def ldjson(path):
    """Structured data so search engines understand the page."""
    org={"@type":"Organization","name":"Halewood Systems","url":"https://halewoodsystems.com/","logo":"https://halewoodsystems.com/apple-touch-icon.png","sameAs":["https://www.youtube.com/@HalewoodSystems","https://windrova.com/"]}
    if path=='index.html':
        d={"@context":"https://schema.org","@graph":[org,{"@type":"WebSite","name":"Halewood Systems","url":"https://halewoodsystems.com/"}]}
        return '<script type="application/ld+json">'+_json.dumps(d,ensure_ascii=False)+'</script>'
    if 'CAT' not in globals(): return ''
    for k,v in CAT.items():
        if path=='products'+v[0][len('/products'):]+'index.html'.lstrip('/') or path==v[0].lstrip('/')+'index.html':
            game=v[3].lower().startswith(('phone','browser','web')) or 'play' in v[7].lower()
            win='Windows' in v[3]
            d={"@context":"https://schema.org","@type":"SoftwareApplication","name":v[1],"description":v[2],
               "url":"https://halewoodsystems.com"+v[0],"applicationCategory":"UtilitiesApplication" if win else ("WeatherApplication" if "windrova" in v[0] else "GameApplication"),
               "operatingSystem":"Windows 10, Windows 11" if win else "Web, Android",
               "offers":{"@type":"Offer","price":"0","priceCurrency":"EUR"},"publisher":org}
            return '<script type="application/ld+json">'+_json.dumps(d,ensure_ascii=False)+'</script>'
    return ''

def page(path,title,desc,body):
    body=enhance(path,body) if 'enhance' in globals() else body
    if path.startswith('products/kyrofix'):  # one download place per page: the top of the page
        body=re.sub(r'<a class="btn g" href="/downloads/[^"]+\.exe" download>[^<]*</a>','',body)
        body=re.sub(r'(<div class="band">.*?)<a class="btn p" href="/downloads/[^"]+\.exe" download>[^<]*</a>',r'\1<a class="btn p" href="#plans">Compare Free and Pro</a>',body,flags=re.S)
    body=re.sub(r'<section class="alt">(<div class="wrap">(?:(?!</section>).)*?<div class="plans">)',r'<section class="alt" id="plans">\1',body,count=1,flags=re.S)
    html=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://halewoodsystems.com/img/og.jpg">
<meta property="og:type" content="website">
<meta name="theme-color" content="#07090d">
<link rel="icon" href="/favicon-48.png" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/site.css?v=16">
{ldjson(path)}
</head>
<body>
<header id="nav"></header>
<main>
{body}
</main>
<footer id="foot"></footer>
<script src="/assets/site.js?v=10"></script>
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "a11dfd5ee7a843d0b247e834f27c971c"}}'></script>
</body>
</html>
'''
    fp=os.path.join(R,path); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'w').write(html)

CARDS=f'''<div class="grid">
  <a class="card" href="/products/windrova/"><div class="ico"><img src="/img/windrova-icon.png" alt=""></div><span class="badge live">● Live</span><h3>Windrova</h3><p>Live weather map for the whole world, with three forecast models and an activity planner.</p><div class="meta"><span>Web · Free</span><span>Mobile app soon</span></div></a>
  <a class="card" href="/products/potion-sort/"><div class="ico kc"><img src="/img/potion-sort/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Potion Sort</h3><p>Pour the potions until every bottle holds one colour. Endless relaxing levels.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>
  <a class="card" href="/products/triple-bloom/"><div class="ico kc"><img src="/img/triple-bloom/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Triple Bloom</h3><p>Tap tiles and match three of a kind to clear the garden.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>
  <a class="card" href="/products/skystack/"><div class="ico kc"><img src="/img/skystack/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Skystack</h3><p>Tap to drop the block. Stack as high as you can.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>
  <a class="card" href="/products/starfuse/"><div class="ico kc"><img src="/img/starfuse/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Starfuse</h3><p>Drop planets, merge matching ones and grow them into stars and black holes. Plays on any phone.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>
  <a class="card" href="/products/slipgate/"><div class="ico sg">{SG_ICO}</div><span class="badge free">Free to play</span><h3>Slipgate</h3><p>A tricky puzzle game that starts easy and gets hard fast. Play it free in your browser.</p><div class="meta"><span>Browser · Free</span></div></a>
</div>'''


def gcards(hs):
    return '<div class="grid">'+''.join(FULL[h] for h in hs)+'</div>'
FULL={'/products/windrova/': '  <a class="card" href="/products/windrova/"><div class="ico"><img src="/img/windrova-icon.png" alt=""></div><span class="badge live">● Live</span><h3>Windrova</h3><p>Live weather map for the whole world, with three forecast models and an activity planner.</p><div class="meta"><span>Web · Free</span><span>Mobile app soon</span></div></a>\n', '/products/potion-sort/': '  <a class="card" href="/products/potion-sort/"><div class="ico kc"><img src="/img/potion-sort/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Potion Sort</h3><p>Pour the potions until every bottle holds one colour. Endless relaxing levels.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>\n', '/products/triple-bloom/': '  <a class="card" href="/products/triple-bloom/"><div class="ico kc"><img src="/img/triple-bloom/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Triple Bloom</h3><p>Tap tiles and match three of a kind to clear the garden.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>\n', '/products/skystack/': '  <a class="card" href="/products/skystack/"><div class="ico kc"><img src="/img/skystack/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Skystack</h3><p>Tap to drop the block. Stack as high as you can.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>\n', '/products/starfuse/': '  <a class="card" href="/products/starfuse/"><div class="ico kc"><img src="/img/starfuse/icon.png" alt="" width="34" height="34"></div><span class="badge live">New · Free to play</span><h3>Starfuse</h3><p>Drop planets, merge matching ones and grow them into stars and black holes. Plays on any phone.</p><div class="meta"><span>Phone &amp; browser · Free</span></div></a>\n', '/products/slipgate/': '  <a class="card" href="/products/slipgate/"><div class="ico sg">{SG_ICO}</div><span class="badge free">Free to play</span><h3>Slipgate</h3><p>A tricky puzzle game that starts easy and gets hard fast. Play it free in your browser.</p><div class="meta"><span>Browser · Free</span></div></a>\n'}
GAMES=['/products/starfuse/', '/products/potion-sort/', '/products/triple-bloom/', '/products/skystack/', '/products/slipgate/']
GPLAY={'/products/starfuse/':'/games/starfuse/','/products/potion-sort/':'/games/potion-sort/','/products/triple-bloom/':'/games/triple-bloom/','/products/skystack/':'/games/skystack/','/products/slipgate/':'https://halewood-systems.itch.io/slipgate'}
def gameCard(h):
    c=FULL[h];m=re.search(r'<h3>(.*?)</h3><p>(.*?)</p>',c);ico=re.search(r'<img src="([^"]+)"',c)
    icon=f'<img src="{ico.group(1)}" alt="" width="72" height="72" style="border-radius:18px">' if ico else '<div class="ico sg" style="width:72px;height:72px">'+SG_ICO+'</div>'
    ext=' target="_blank" rel="noopener"' if GPLAY[h].startswith('http') else ''
    return f'<div class="card gcard">{icon}<h3 style="margin-top:14px">{m.group(1)}</h3><p>{m.group(2)}</p><div class="cta" style="margin-top:16px"><a class="btn p s" href="{GPLAY[h]}"{ext}>▶ Play free</a><a class="btn g s" href="{h}">Details</a></div></div>'

# ---------- catalogue ----------
KY=lambda slug:f'<img src="/img/{slug}/icon.png" alt="" width="56" height="56">'
CAT={
 'starfuse':('/products/starfuse/','Starfuse','Drop planets and merge matching ones until you make a black hole.','Phone and browser','Free','optional ads','/games/starfuse/','Play','<img src="/img/starfuse/icon.png" alt="" width="56" height="56">'),
 'potion':('/products/potion-sort/','Potion Sort','Pour coloured potions until every bottle holds one colour.','Phone and browser','Free','optional ads','/games/potion-sort/','Play','<img src="/img/potion-sort/icon.png" alt="" width="56" height="56">'),
 'bloom':('/products/triple-bloom/','Triple Bloom','Match three garden tiles at a time and clear the board.','Phone and browser','Free','optional ads','/games/triple-bloom/','Play','<img src="/img/triple-bloom/icon.png" alt="" width="56" height="56">'),
 'stack':('/products/skystack/','Skystack','Tap to drop each block and build the tallest tower you can.','Phone and browser','Free','optional ads','/games/skystack/','Play','<img src="/img/skystack/icon.png" alt="" width="56" height="56">'),
 'slipgate':('/products/slipgate/','Slipgate','Slide blocks out through the gates of their colour. 200 levels.','Browser','Free','','https://halewood-systems.itch.io/slipgate','Play','<div class="ico sg">'+SG_ICO+'</div>'),
 'windrova':('/products/windrova/','Windrova','Live wind, rain, waves and three forecast models for every place on Earth.','Web, Android soon','Free','Premium later','https://windrova.com','Open','<img src="/img/windrova-icon.png" alt="" width="56" height="56">'),
}
NEW={'potion','bloom','stack'}
def rows(keys):
    out='<ul class="rows">'
    for k in keys:
        h,n,d,pl,c1,c2,url,lab,ic=CAT[k]
        ext=' target="_blank" rel="noopener"' if url.startswith('http') else (' download' if url.endswith('.exe') else '')
        nw='<span class="new">New</span>' if k in NEW else ''
        bc='g' if lab=='Download' else 'p'
        if url.endswith('.exe'): url,lab,ext=h,'Details',''   # downloads only on the app's own page
        out+=f'<li><a class="ri" href="{h}" aria-hidden="true" tabindex="-1">{ic}</a><div class="rn"><a href="{h}">{n}</a>{nw}<p>{d}</p></div><div class="rp">{pl}</div><div class="rc"><b>{c1}</b><span>{c2}</span></div><div class="ra"><a class="btn {bc} s" href="{url}"{ext}>{lab}</a></div></li>'
    return out+'</ul>'
def fam(cls,title,desc,keys,more=None):
    m=f'<a href="{more[0]}">{more[1]}</a>' if more else ''
    return f'<div class="fam"><div class="famhead {cls}"><i></i><h2>{title}</h2><p>{desc}</p>{m}</div>{rows(keys)}</div>'
KY_ALL=[];GM_ALL=['starfuse','potion','bloom','stack','slipgate']

# ---------- product page upgrade: two-column hero, download box, questions, related ----------
SLUG2KEY={v[0].strip('/').split('/')[-1]:k for k,v in CAT.items()}
FAQ_KF=[('Is it safe to install?','Yes. Kyrofix installs only itself, with no toolbars or extra programs, and you can remove it any time in Windows Settings, Apps.'),
 ('Why does Windows show a SmartScreen warning?','New programs from small studios are not yet known to SmartScreen. Click "More info" and then "Run anyway". The warning goes away as more people use the app.'),
 ('Is the free version really free?','Yes, for as long as you want. Pro adds extra features, it does not unlock basic ones.'),
 ('How do I activate Pro?','After buying, open halewoodsystems.com/activate, paste the licence key from your receipt and copy your Kyrofix key into the app, under Pro. One key works on up to 3 of your PCs.'),
 ('Can I get a refund?','Yes, within 14 days of buying, even if you already activated the key. Email halewoodsystems@gmail.com.')]
FAQ_GM=[('Is it free?','Yes. You can play every level for free. Optional ads give you extra coins, power-ups or a second chance.'),
 ('Do I need to download anything?','No. It plays in your browser on phone or computer. To keep it on your phone, choose "Add to Home Screen" in Safari or "Install app" in Chrome.'),
 ('Is my progress saved?','Yes, on your device, in your browser. Clearing your browser data resets it.'),
 ('Does it work offline?','Yes, after you have opened it once.')]
def _size(url):
    try: return f"{os.path.getsize(os.path.join(R,url.lstrip('/')))/1048576:.1f} MB"
    except Exception: return ''
GPS='<a class="gpsoon" href="/news/google-play/"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M5 3.5v17l14-8.5z"/></svg>Coming soon to Google Play</a>'
def enhance(path,body):
    m=re.match(r'products/([a-z0-9-]+)/index\.html$',path)
    if not m or m.group(1) not in SLUG2KEY: return body
    key=SLUG2KEY[m.group(1)]
    if key=='windrova': return body
    h,n,d,pl,c1,c2,url,lab,ic=CAT[key];kf=key in KY_ALL
    hs=body.find('<section class="hero">');he=body.find('</section>',hs)
    hero=body[hs:he];sm=re.search(r'\s*<div class="shot"[^>]*>.*?</div>',hero,re.S)
    if hs<0: return body
    slug=m.group(1)
    if sm:
        shot=sm.group(0).strip().replace(' style="margin-top:34px"','');left=hero.replace(sm.group(0),'')
    else:
        im=next((f'/img/{slug}/{n}' for n in ('s1.jpg','play.jpg') if os.path.exists(os.path.join(R,'img',slug,n))),None)
        if os.path.exists(os.path.join(R,'img',slug,'play.mp4')):
            shot=f'<div class="pphone"><video src="/img/{slug}/play.mp4" poster="/img/{slug}/poster.jpg" autoplay muted loop playsinline width="360" height="780" aria-label="{n} being played"></video></div>'
        else:
            shot=f'<div class="pphone"><img src="{im}" alt="{n} on a phone" width="390" height="844"></div>' if im else ''
        left=hero
    if kf:
        ver=re.search(r'Version ([0-9.]+)',left);ver=ver.group(1) if ver else '1.0.0'
        box=f'<div class="dl"><div><b>{url.split("/")[-1]}</b><span>{_size(url)} · version {ver} · {pl}, 64-bit</span></div><span class="dlnote">Installs in under a minute. Remove it any time in Windows Settings.</span></div>'
        left=re.sub(r'<div class="meta"[^>]*>.*?</div>',box,left,count=1,flags=re.S)
    if not kf: left=re.sub(r'(<div class="cta">.*?</div>)',lambda mm:mm.group(1)+GPS,left,count=1,flags=re.S)
    left=left.replace('<section class="hero"><div class="wrap">','<section class="hero"><div class="wrap phero"><div class="pl">',1)
    if not left.rstrip().endswith('</div>'): return body
    left=left.rstrip()[:-6]
    hero=left+'</div><div class="pr">'+shot+'</div></div>'
    body=body[:hs]+hero+body[he:]
    # strip the closing </div> that belonged to the old wrap (hero ended with '</div>' before </section>)
    faq=FAQ_KF if kf else FAQ_GM
    qa='<section><div class="wrap"><h2>Questions</h2><div class="faq">'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq)+'</div></div></section>'
    pool=KY_ALL if kf else GM_ALL;i=pool.index(key);others=[pool[(i+j)%len(pool)] for j in range(1,4)]
    rel='<section class="alt"><div class="wrap">'+fam('kf' if kf else 'gm','More from Kyrofix' if kf else 'More games','',others,('/software/','All PC software') if kf else ('/games/','All games'))+'</div></section>'
    bi=body.rfind('<div class="band">')
    return body[:bi]+qa+body[bi:] if bi>0 else body+qa

# ---------- home ----------
page('index.html','Halewood Systems — games and weather','Halewood Systems makes free games for phone and browser and the Windrova weather map. Every product has a free version.',f'''
<section class="hero center hmin"><div class="wrap">
  <h1>Games for your phone, weather for everywhere.</h1>
  <p class="lead">Halewood Systems is a small software studio in the EU. Everything we make has a free version that does the job, with nothing extra installed.</p>
</div></section>
<section class="shows"><div class="wrap">
  <a class="show wr big" href="/products/windrova/"><div class="st"><h2>Windrova</h2><p>Live weather for every place on Earth.</p><span class="btn w s">Open the map</span></div>
    <div class="sa wra"><img src="/img/windrova/hero.jpg" alt="" width="1440" height="810"></div></a>
  <a class="show gm" href="/games/"><div class="st"><h2>Games</h2><p>Five free puzzle and arcade games for phone and computer.</p><span class="btn w s">Play now</span></div>
    <div class="sa gma"><img src="/img/starfuse/play.jpg" alt="" width="390" height="844"><img src="/img/potion-sort/s1.jpg" alt="" width="390" height="844"><img src="/img/triple-bloom/s1.jpg" alt="" width="390" height="844"></div></a>
  <a class="show wr big" href="/e-rechnung/" style="margin-top:18px"><div class="st"><h2>E-Rechnung</h2><p>Create German e-invoices (XRechnung) in one minute, right in the browser. First month free.</p><span class="btn w s">Learn more</span></div>
    <div class="sa wra"><img src="/img/e-rechnung/app.jpg" alt="" width="1100" height="825"></div></a>
</div></section>
<div class="band"><h2>Questions about a product or a purchase?</h2><p class="lead">We answer every email, usually within a day.</p><div class="cta"><a class="btn p" href="/support/">Contact support</a><a class="btn g" href="{DON}" target="_blank" rel="noopener">Support the studio</a></div></div>
''')

# ---------- products ----------
# (removed: products/index.html — redirects to the product pages)
page('games/index.html','Free games — Halewood Systems','Free puzzle and arcade games by Halewood Systems. Play instantly on your phone or computer, no download.',f'''
<section class="hero"><div class="wrap"><h1>Games</h1><p class="lead">Quick to learn and hard to put down. Every game runs in your browser on phone or computer. Add one to your home screen and it works offline.</p></div></section>
<section><div class="wrap">'''+fam('gm','Puzzle','',['starfuse','potion','bloom','slipgate'])+fam('gm','Arcade','',['stack'])+'''</div></section>''')

# Windrova
page('products/windrova/index.html','Windrova — Live weather map for the whole world','Windrova: free live weather map with wind, rain, waves, satellite, hurricanes and ECMWF, GFS and GEM models. 13 languages.',f'''
<section class="hero"><div class="wrap feat">
  <div>
    <p class="crumb"><a href="/">Halewood Systems</a> / Windrova</p>
    <span class="badge live">● Live · Free</span>
    <h1 style="font-size:clamp(38px,5vw,60px);margin-top:16px">Windrova</h1>
    <p class="lead">The whole world's weather, live. Wind, rain, waves and storms for any place on Earth, right in your browser.</p>
    <div class="cta"><a class="btn p" href="https://windrova.com" target="_blank" rel="noopener">Open Windrova, free →</a><span class="btn g off">📱 Mobile app coming soon</span></div>
    <div class="meta" style="margin-top:22px"><span>Web (any browser)</span><span>13 languages</span><span>No account needed</span></div>
  </div>
  <div class="shot"><img src="/img/windrova/hero.jpg" alt="Windrova wind map" width="1440" height="810"></div>
</div></section>
<section class="alt"><div class="wrap"><h2>Everything you need to read the weather</h2>
  <div class="gallery">
    <figure><img src="/img/windrova/models.jpg" alt="Forecast models" loading="lazy"><figcaption>ECMWF, GFS and GEM models in one click</figcaption></figure>
    <figure><img src="/img/windrova/storm.jpg" alt="Hurricane tracking" loading="lazy"><figcaption>Track hurricanes and storms live</figcaption></figure>
    <figure><img src="/img/windrova/waves.jpg" alt="Waves" loading="lazy"><figcaption>Waves and swell for sailors and surfers</figcaption></figure>
    <figure><img src="/img/windrova/satellite.jpg" alt="Satellite" loading="lazy"><figcaption>Live satellite of the whole planet</figcaption></figure>
    <figure><img src="/img/windrova/wind.jpg" alt="Wind animation" loading="lazy"><figcaption>Animated wind at the surface and at altitude</figcaption></figure>
    <figure><img src="/img/windrova/planner.jpg" alt="Activity planner" loading="lazy"><figcaption>Best hours for beach, sailing and kitesurf</figcaption></figure>
  </div></div></section>
<section><div class="wrap"><h2>Features</h2>
  <div class="grid two">
    <div><ul class="ticks"><li>Wind, gusts, temperature, rain, clouds, pressure, humidity</li><li>Sea waves and wave period</li><li>Thunderstorms, snow depth and isobars</li><li>Live satellite and satellite rain</li></ul></div>
    <div><ul class="ticks"><li>Hurricanes, lightning, earthquakes and wildfires</li><li>10-day forecast and 48-hour chart for any place</li><li>"Best time for" planner: beach, sailing, kitesurf, hiking</li><li>Search any city in the world, in 13 languages</li></ul></div>
  </div>
  <p class="updated">Weather data: MET Norway, ECMWF, NOAA, Environment Canada, EUMETSAT, NASA and others, under their open licences.</p>
</div></section>
<section class="alt"><div class="wrap"><h2>Pricing</h2>
  <div class="plans">
    <div class="plan hl"><span class="badge live">Available now</span><h3 style="margin-top:12px">Windrova Free</h3><div class="price">€0</div><div class="note">Forever free</div><ul><li>All weather maps and models</li><li>10-day forecast for any place</li><li>Storms, lightning, earthquakes, fires</li><li>No account, no ads</li></ul><a class="btn p" href="https://windrova.com" target="_blank" rel="noopener">Open free</a></div>
    <div class="plan"><span class="badge soon">Coming soon</span><h3 style="margin-top:12px">Windrova Premium</h3><div class="price">€2.49 <small>/ month</small></div><div class="note">or €19.99 / year</div><ul><li>Everything in Free</li><li>Extra features for power users</li><li>Mobile app extras</li><li>Supports development</li></ul><span class="btn g off">Coming soon</span></div>
  </div></div></section>
<div class="band"><h2>Open Windrova now.</h2><p class="lead">It's free and runs in any browser.</p><div class="cta"><a class="btn p" href="https://windrova.com" target="_blank" rel="noopener">Open Windrova</a></div></div>''')

# New games
page('products/potion-sort/index.html','Potion Sort — Free game for phones','Potion Sort: Pour the potions until every bottle holds one colour. Endless relaxing levels. Free to play on any phone or computer, no download needed.',f'''
<section class="hero"><div class="wrap">
  <p class="crumb"><a href="/games/">Games</a> / Potion Sort</p>
  <div class="ico kc" style="width:72px;height:72px"><img src="/img/potion-sort/icon.png" alt="" width="64" height="64"></div>
  <span class="badge live">Free to play · Phone &amp; browser</span>
  <h1 style="font-size:clamp(36px,5vw,60px);margin-top:16px">Potion Sort</h1>
  <p class="lead">A colour-sorting puzzle with endless levels. Tap a bottle, tap another, and pour. Every level can be solved.</p>
  <div class="cta"><a class="btn p" href="/games/potion-sort/">Play free now</a></div>
  <div class="meta" style="margin-top:22px"><span>No download</span><span>Works offline after first play</span><span>Add to your home screen</span></div>
</div></section>
<section class="alt"><div class="wrap"><h2>Screenshots</h2><div class="gallery">
  <figure><img src="/img/potion-sort/s0.jpg" alt="Potion Sort menu" loading="lazy"></figure><figure><img src="/img/potion-sort/s1.jpg" alt="Potion Sort gameplay" loading="lazy"></figure>
</div></div></section>
<section><div class="wrap"><h2>How to play</h2><div class="grid"><div class="card"><h3>1</h3><p>Tap a bottle to pick it up, tap another to pour.</p></div><div class="card"><h3>2</h3><p>You can only pour onto the same colour or into an empty bottle.</p></div><div class="card"><h3>3</h3><p>Finish when every bottle holds one colour.</p></div></div>
  <p class="updated">On iPhone: open the game in Safari, tap Share, then "Add to Home Screen". On Android: Chrome menu, then "Install app".</p></div></section>
<div class="band"><h2>Ready to play?</h2><div class="cta"><a class="btn p" href="/games/potion-sort/">Play Potion Sort free</a></div></div>''')

page('products/triple-bloom/index.html','Triple Bloom — Free game for phones','Triple Bloom: Tap tiles and match three of a kind to clear the garden. Free to play on any phone or computer, no download needed.',f'''
<section class="hero"><div class="wrap">
  <p class="crumb"><a href="/games/">Games</a> / Triple Bloom</p>
  <div class="ico kc" style="width:72px;height:72px"><img src="/img/triple-bloom/icon.png" alt="" width="64" height="64"></div>
  <span class="badge live">Free to play · Phone &amp; browser</span>
  <h1 style="font-size:clamp(36px,5vw,60px);margin-top:16px">Triple Bloom</h1>
  <p class="lead">A tile-matching puzzle in a garden. Tap a free tile to put it in your tray; three of the same disappear. Clear the board before the tray fills up.</p>
  <div class="cta"><a class="btn p" href="/games/triple-bloom/">Play free now</a></div>
  <div class="meta" style="margin-top:22px"><span>No download</span><span>Works offline after first play</span><span>Add to your home screen</span></div>
</div></section>
<section class="alt"><div class="wrap"><h2>Screenshots</h2><div class="gallery">
  <figure><img src="/img/triple-bloom/s0.jpg" alt="Triple Bloom menu" loading="lazy"></figure><figure><img src="/img/triple-bloom/s1.jpg" alt="Triple Bloom gameplay" loading="lazy"></figure>
</div></div></section>
<section><div class="wrap"><h2>How to play</h2><div class="grid"><div class="card"><h3>1</h3><p>Tap any tile that is not covered.</p></div><div class="card"><h3>2</h3><p>Three of the same in the tray disappear.</p></div><div class="card"><h3>3</h3><p>Clear every tile before your 7-slot tray is full.</p></div></div>
  <p class="updated">On iPhone: open the game in Safari, tap Share, then "Add to Home Screen". On Android: Chrome menu, then "Install app".</p></div></section>
<div class="band"><h2>Ready to play?</h2><div class="cta"><a class="btn p" href="/games/triple-bloom/">Play Triple Bloom free</a></div></div>''')

page('products/skystack/index.html','Skystack — Free game for phones','Skystack: Tap to drop the block. Stack as high as you can. Free to play on any phone or computer, no download needed.',f'''
<section class="hero"><div class="wrap">
  <p class="crumb"><a href="/games/">Games</a> / Skystack</p>
  <div class="ico kc" style="width:72px;height:72px"><img src="/img/skystack/icon.png" alt="" width="64" height="64"></div>
  <span class="badge live">Free to play · Phone &amp; browser</span>
  <h1 style="font-size:clamp(36px,5vw,60px);margin-top:16px">Skystack</h1>
  <p class="lead">A one-tap tower game. Drop each sliding block onto the tower. What hangs over gets cut off. Hit perfect drops in a row and your tower grows back.</p>
  <div class="cta"><a class="btn p" href="/games/skystack/">Play free now</a></div>
  <div class="meta" style="margin-top:22px"><span>No download</span><span>Works offline after first play</span><span>Add to your home screen</span></div>
</div></section>
<section class="alt"><div class="wrap"><h2>Screenshots</h2><div class="gallery">
  <figure><img src="/img/skystack/s0.jpg" alt="Skystack menu" loading="lazy"></figure><figure><img src="/img/skystack/s1.jpg" alt="Skystack gameplay" loading="lazy"></figure>
</div></div></section>
<section><div class="wrap"><h2>How to play</h2><div class="grid"><div class="card"><h3>1</h3><p>Tap anywhere to drop the sliding block.</p></div><div class="card"><h3>2</h3><p>Anything hanging over the edge falls off.</p></div><div class="card"><h3>3</h3><p>Six perfect drops in a row make the tower bigger again.</p></div></div>
  <p class="updated">On iPhone: open the game in Safari, tap Share, then "Add to Home Screen". On Android: Chrome menu, then "Install app".</p></div></section>
<div class="band"><h2>Ready to play?</h2><div class="cta"><a class="btn p" href="/games/skystack/">Play Skystack free</a></div></div>''')

# Starfuse
page('products/starfuse/index.html','Starfuse — Free space merge game for phones','Starfuse: drop planets, merge matching ones and grow them into stars and black holes. Free to play on any phone or computer, no download needed.',f'''
<section class="hero"><div class="wrap">
  <p class="crumb"><a href="/games/">Games</a> / Starfuse</p>
  <div class="ico kc" style="width:72px;height:72px"><img src="/img/starfuse/icon.png" alt="" width="64" height="64"></div>
  <span class="badge live">Free to play · Phone &amp; browser</span>
  <h1 style="font-size:clamp(36px,5vw,60px);margin-top:16px">Starfuse</h1>
  <p class="lead">Drop planets. Merge two of the same into a bigger one. Moons become planets, planets become stars, and two blue stars make a black hole. How far can you grow your cosmos?</p>
  <div class="cta"><a class="btn p" href="/games/starfuse/">Play free now</a></div>
  <div class="meta" style="margin-top:22px"><span>No download</span><span>Works offline after first play</span><span>Add to your home screen</span></div>
</div></section>
<section class="alt"><div class="wrap"><h2>Screenshots</h2>
  <div class="gallery">
    <figure><img src="/img/starfuse/menu.jpg" alt="Starfuse menu" loading="lazy"><figcaption>12 planets to discover</figcaption></figure>
    <figure><img src="/img/starfuse/play.jpg" alt="Starfuse gameplay" loading="lazy"><figcaption>Merge and chain combos</figcaption></figure>
    <figure><img src="/img/starfuse/over.jpg" alt="Starfuse black hole" loading="lazy"><figcaption>Make a black hole</figcaption></figure>
  </div></div></section>
<section><div class="wrap"><h2>How to play</h2>
  <div class="grid">
    <div class="card"><h3>Drop</h3><p>Slide your finger to aim, let go to drop the planet.</p></div>
    <div class="card"><h3>Merge</h3><p>Two of the same touch and fuse into the next, bigger planet. Chain merges for combos.</p></div>
    <div class="card"><h3>Don't overflow</h3><p>If planets stay above the line too long, your cosmos is full. Shake, Pop and Swap help you out.</p></div>
  </div>
  <p class="updated">On iPhone: open the game in Safari, tap Share, then "Add to Home Screen". On Android: Chrome menu, then "Install app".</p>
</div></section>
<div class="band"><h2>Ready to make a black hole?</h2><div class="cta"><a class="btn p" href="/games/starfuse/">Play Starfuse free</a></div></div>''')

# Slipgate
page('products/slipgate/index.html','Slipgate — Free puzzle game | Halewood Systems','Slipgate: a free puzzle game that starts easy and gets hard fast. Play in your browser.',f'''
<section class="hero"><div class="wrap">
  <p class="crumb"><a href="/games/">Games</a> / Slipgate</p>
  <div class="ico sg" style="width:72px;height:72px">{SG_ICO}</div>
  <span class="badge free">Free to play · Browser</span>
  <h1 style="font-size:clamp(36px,5vw,60px);margin-top:16px">Slipgate</h1>
  <p class="lead">A tricky puzzle game that starts easy and gets hard fast. No download, no sign-up. Just play.</p>
  <div class="cta"><a class="btn p" href="https://halewood-systems.itch.io/slipgate" target="_blank" rel="noopener">Play free on itch.io →</a></div>
  <div class="meta" style="margin-top:22px"><span>Browser</span><span>Free</span><span>Desktop &amp; mobile</span></div>
</div></section>''')

# Pricing

# (removed: pricing/index.html — redirects to the product pages)
page('support/index.html','Support & contact — Halewood Systems','Get help with Halewood Systems products, or contact us.',f'''
<section class="hero"><div class="wrap"><h1>Support</h1><p class="lead">Questions, bugs or ideas? We read every message.</p>
  <div class="cta"><a class="btn p" href="mailto:{MAIL}">Email us</a><a class="btn g" href="{YT}" target="_blank" rel="noopener">YouTube</a></div>
  <p class="updated" style="margin-top:16px">Email: <b style="color:var(--txt)">{MAIL}</b> · We usually reply within 2 working days.</p>
</div></section>
<section style="padding-top:0"><div class="wrap" style="max-width:820px;margin:0 auto">
  <h2 style="font-size:28px">Frequently asked</h2>
  <details><summary>Is Windrova really free?</summary><p>Yes. All weather maps, models and the 10-day forecast are free, with no account and no ads.</p></details>
  <details><summary>When is the Windrova mobile app coming?</summary><p>Soon. Until then, open windrova.com on your phone and use "Add to home screen". It works like an app.</p></details>
  <details><summary>Something isn't working. What do I send?</summary><p>Tell us which product, what you did, and what happened. A screenshot helps a lot.</p></details>
  <details><summary>How do I delete my data?</summary><p>We keep almost no data. If you emailed us, ask and we'll delete your messages. See our <a href="/legal/privacy/" style="color:#7fb0ff">Privacy policy</a>.</p></details>
</div></section>''')

# About
page('about/index.html','About — Halewood Systems','Halewood Systems is an independent software studio in the EU.',f'''
<section class="hero"><div class="wrap doc"><h1>About</h1>
  <p class="lead">Halewood Systems is an independent software studio based in the European Union.</p>
  <p style="margin-top:28px">We make tools we want to use ourselves: fast, simple and honest. No bundled extras, no dark patterns, no selling your data.</p>
  <p>Our first product, <a href="/products/windrova/">Windrova</a>, brings professional weather models to everyone, free. We also make games, like <a href="/products/starfuse/">Starfuse</a>, <a href="/products/potion-sort/">Potion Sort</a>, <a href="/products/triple-bloom/">Triple Bloom</a>, <a href="/products/skystack/">Skystack</a> and <a href="/products/slipgate/">Slipgate</a>.</p>
  <p>Want to follow along? Watch us build on <a href="{YT}" target="_blank" rel="noopener">YouTube</a>.</p>
</div></section>''')

# ---------- legal ----------
UPD='<p class="updated">Last updated: 21 November 2026</p>'
def legal(slug,title,desc,content):
    page(f'legal/{slug}/index.html',f'{title} — Halewood Systems',desc,f'<section class="hero" style="padding-bottom:30px"><div class="wrap doc"><p class="crumb">Legal</p><h1 style="font-size:clamp(34px,5vw,52px)">{title}</h1>{UPD}</div></section><section style="padding-top:0"><div class="wrap doc">{content}</div></section>')

legal('notice','Legal notice','Legal notice and provider information for Halewood Systems.',f'''
<h2>Provider</h2><p>Halewood Systems is an independent software project operated in Greece, European Union.</p>
<p>Email: <b>{MAIL}</b><br>Website: halewoodsystems.com</p>
<h2>Responsibility for content</h2><p>We take care to keep the information on this site accurate, but it may change without notice. Links to other websites are provided for convenience; we are not responsible for their content.</p>
<h2>Weather information</h2><p>Windrova shows forecasts from public weather services. Forecasts can be wrong. Do not rely on them alone for safety decisions at sea, in the mountains or in the air; always check official warnings.</p>
<h2>Copyright</h2><p>All content on this site, including text, design and logos, belongs to Halewood Systems unless stated otherwise. Third-party data and trademarks belong to their owners.</p>''')

legal('terms','Terms of use','Terms of use for Halewood Systems websites and software.',f'''
<p>These terms apply when you use halewoodsystems.com and our products (Windrova, Slipgate and others). By using them you agree to these terms. If you are a consumer, nothing here limits your rights under the law of your country of residence in the EU.</p>
<h2>1. Our products</h2><p>We offer free versions of our products, and in the future paid plans (for example Windrova Premium). The features of each plan are described on its product page at the time you get it.</p>
<h2>2. Licence</h2><p>We give you a personal, non-exclusive, non-transferable licence to use our software for your own purposes. You may not resell it, copy it for distribution, remove notices, or try to break its protections, except where the law allows.</p>
<h2>3. Paid plans</h2><ul><li>Payments are processed by our reseller Gumroad, which is the seller of record and handles VAT. We never see your card details.</li><li>Keys that were refunded or charged back stop working.</li><li>Your right of withdrawal is explained in <a href="/legal/refunds/">Refunds &amp; withdrawal</a>.</li></ul>
<h2>4. Acceptable use</h2><p>Do not use our services to break the law, to attack or overload our systems, or to copy our data in bulk with automated tools.</p>
<h2>5. Weather and system information</h2><p>Windrova forecasts come from public weather services and can be wrong. Keep backups of important files.</p>
<h2>6. Legal guarantee</h2><p>If a product does not work as described, you have the rights given by EU law for digital content and services (Directive (EU) 2019/770), including repair, a price reduction or a refund.</p>
<h2>7. Liability</h2><p>We are fully liable for damage caused intentionally or through gross negligence, and for injury to life, body or health. Otherwise, to the extent the law allows, we are not liable for indirect or unforeseeable damage. Free products are provided as they are.</p>
<h2>8. Changes</h2><p>We may update these terms. If a change affects a paid plan you have, we will tell you in advance, and you may cancel.</p>
<h2>9. Law and disputes</h2><p>Greek law applies, without removing the protection of the law of your country of residence if you are a consumer. If something goes wrong, please contact us first at {MAIL}. You can also contact your national consumer authority; in Greece, the Hellenic Consumer Ombudsman (<a href="https://www.synigoroskatanaloti.gr" target="_blank" rel="noopener">synigoroskatanaloti.gr</a>).</p>''')

legal('privacy','Privacy policy','How Halewood Systems handles personal data, under the EU GDPR.',f'''
<p>We collect as little personal data as possible. This policy explains what we process, why, and your rights under the EU General Data Protection Regulation (GDPR).</p>
<h2>Who is responsible</h2><p>Halewood Systems, Greece, EU. Contact: <b>{MAIL}</b>.</p>
<h2>What we process</h2>
<h3>Visiting our websites</h3><p>Our sites are hosted on GitHub Pages and use Cloudflare for some services. These providers process technical data such as your IP address and browser type to deliver the pages and keep them secure. We do not use advertising or tracking cookies. We count visits with Cloudflare Web Analytics, which uses no cookies and does not identify you.</p>
<h3>Windrova</h3><p>When you look up a forecast, the map position is sent to our weather relay and to public weather services (such as MET Norway) to get the data. Your settings (language, units, favourite places) are stored only in your own browser. Place search uses the Photon service.</p>
<h3>Emails</h3><p>If you email us, we use your email address and message only to answer you, and delete them when they are no longer needed.</p>
<h3>Games</h3><p>Our browser games save your progress, coins and settings only on your own device. They do not ask for an account.</p><h3>Ads in our Android apps</h3><p>Our Android games show ads from Google AdMob. To choose and measure ads, Google may use your device’s advertising ID, your approximate location from your IP address and information about how you use the app. In the EU, UK and Switzerland the app asks for your consent first, and you can change your choice later. Google processes this data under its own <a href="https://policies.google.com/technologies/ads" target="_blank" rel="noopener">advertising policy</a>. You can reset or delete your advertising ID in your phone’s settings.</p><h3>Donations</h3><p>Donations are handled by Stripe. Stripe processes your payment details under its own <a href="https://stripe.com/privacy" target="_blank" rel="noopener">privacy policy</a>. We receive only what we need for our records, such as the amount and date.</p>
<h2>Legal bases</h2><ul><li>Providing a service you asked for (Art. 6(1)(b) GDPR)</li><li>Our legitimate interest in running secure, working websites (Art. 6(1)(f))</li><li>Legal obligations, such as keeping invoices (Art. 6(1)(c))</li></ul>
<h2>Transfers outside the EU</h2><p>Some providers (for example GitHub, Cloudflare, Gumroad and Stripe) may process data outside the EU. They use safeguards approved by the European Commission, such as Standard Contractual Clauses or the EU–US Data Privacy Framework.</p>
<h2>How long we keep data</h2><p>Only as long as needed for the purpose, or as long as the law requires (for example, tax records).</p>
<h2>Your rights</h2><p>You can ask to access, correct or delete your data, to restrict or object to processing, and to receive your data in a portable format. Email {MAIL}. You can also complain to a data protection authority; in Greece this is the Hellenic Data Protection Authority (<a href="https://www.dpa.gr" target="_blank" rel="noopener">dpa.gr</a>).</p>
<h2>Children</h2><p>Our services are not aimed at children under 16, and we do not knowingly collect their data.</p>''')

legal('refunds','Refunds & withdrawal','Your 14-day right of withdrawal and refunds for Halewood Systems products, under EU law.',f'''
<p>Every product has a free version, so you can try it fully before you pay.</p>
<h2>14-day right of withdrawal</h2><p>If you are a consumer in the EU, you can withdraw from a purchase within 14 days without giving a reason (Directive 2011/83/EU). The 14 days start on the day you buy.</p>
<h2>Digital content you start using right away</h2><p>For software and digital content delivered immediately, the law allows the right of withdrawal to end once delivery starts, but only if you agreed to this at checkout and confirmed you understand you lose the right. We will always ask you clearly before that happens.</p>
<h2>If something doesn't work</h2><p>If a product does not work as described, you are entitled to have it fixed, or to a price reduction or refund, under EU law on digital content (Directive (EU) 2019/770). This applies regardless of the 14-day period.</p>
<h2>How to ask</h2><p>Email <b>{MAIL}</b> with the email address you used and the date of purchase. You can also use this sentence: "I hereby give notice that I withdraw from my contract for the following product: …". We refund within 14 days, to the same payment method, at no cost to you.</p>
<h2>Donations</h2><p>Donations are voluntary gifts and are not purchases. If you donated by mistake, contact us within 14 days and we will refund it.</p>''')

legal('cookies','Cookies','Cookie information for Halewood Systems websites.',f'''
<h2>Short version</h2><p>We do not use advertising or tracking cookies, so we don't show a cookie banner.</p>
<h2>What we store</h2><ul><li><b>halewoodsystems.com:</b> no cookies.</li><li><b>Windrova:</b> your settings (language, units, favourite places, last map view) are saved in your browser's local storage so the map remembers them. They never leave your device and you can clear them in your browser settings.</li></ul>
<h2>Third parties</h2><p>When you buy, Gumroad may set cookies needed for checkout, on its own pages. When you donate, Stripe may set cookies needed for secure payment and fraud prevention, on its own pages. See Stripe's policy.</p>
<h2>Changes</h2><p>If we ever add cookies that need your consent, we will ask you first.</p>''')

# 404

# ---------- news, help, download centre ----------
NEWS=[
 ('windrova-spots','20 December 2026','Wind forecasts for 300 water-sport spots, and a free widget','Kitesurf, windsurf, surf and sailing forecasts in knots, in five languages, plus a wind widget any school or club can put on its site.',
  '''<p><a href="https://windrova.com/spots/" target="_blank" rel="noopener">Windrova Spots</a> gives every rider and sailor a simple answer: is it on today?</p>
<ul><li>299 spots around the world, from Tarifa and Dakhla to Maui, Cumbuco and Paros.</li><li>Wind and gusts in knots, wind direction, and the best hours marked in green for your sport.</li><li>Pages in English, Spanish, Portuguese, French and German.</li></ul>
<h2>A free widget for schools and clubs</h2>
<p>Kite schools, surf shops, sailing clubs and marinas can show the live forecast for their spot on their own website. Pick the spot, copy the code, paste it: <a href="https://windrova.com/widget/" target="_blank" rel="noopener">windrova.com/widget</a>. Free, no sign-up, no ads.</p>
<h2>Windrova Premium</h2>
<p>Premium adds wave height, wave period and swell maps, satellite, live lightning and hurricane tracking, from €2.49 a month.</p>'''),
 ('google-play','20 November 2026','Our games are coming to Google Play','Starfuse, Potion Sort, Triple Bloom, Skystack and Slipgate are getting real Android apps. Here is what changes and when.',
  '''<p>All five Halewood games are getting their own Android apps on Google Play: <a href="/products/starfuse/">Starfuse</a>, <a href="/products/potion-sort/">Potion Sort</a>, <a href="/products/triple-bloom/">Triple Bloom</a>, <a href="/products/skystack/">Skystack</a> and <a href="/products/slipgate/">Slipgate</a>. The Windrova weather app comes along with them.</p>
<h2>What is different in the app?</h2>
<ul><li>It opens straight from your home screen, full screen.</li><li>Everything is inside the app, so it works with no internet at all.</li><li>Your progress, coins and stars stay on your phone.</li></ul>
<h2>When?</h2>
<p>New apps on Google Play first go through a short closed test. After that they open to everyone. Until then, every game is free to play right now in your browser, on phone or computer.</p>
<h2>Want to test early?</h2>
<p>We are looking for Android testers. <a href="mailto:halewoodsystems@gmail.com">Email us</a> the Gmail address you use on your phone and we will add you to the test.</p>'''),
 ('five-games','15 November 2026','Five free games you can play right now','From merging planets to sorting potions: five quick games that run on any phone or computer.',
  '''<p>No download, no account. Open a game and play. On your phone, add it to your home screen and it works offline.</p>
<ul><li><a href="/products/starfuse/">Starfuse</a>: drop and merge planets until you make a black hole.</li><li><a href="/products/potion-sort/">Potion Sort</a>: pour until every bottle holds one colour.</li><li><a href="/products/triple-bloom/">Triple Bloom</a>: match three tiles to clear the garden.</li><li><a href="/products/skystack/">Skystack</a>: tap at the right moment to build a tower.</li><li><a href="/products/slipgate/">Slipgate</a>: slide every block out through its own gate. 200 levels.</li></ul>
<p>Every puzzle level is checked by a computer before it ships, so it can always be solved.</p>'''),
 ('windrova-launch','10 November 2026','Windrova: the weather map for the whole world','Wind, rain, waves and three forecast models in one free map, in 13 languages.',
  '''<p><a href="/products/windrova/">Windrova</a> is a live weather map you can use anywhere in the world, for free and with no account.</p>
<ul><li>Wind, rain, temperature, waves, clouds and satellite.</li><li>Three forecast models side by side: ECMWF, GFS and GEM.</li><li>An activity planner that tells you the best time to go out.</li></ul>
<p>Open <a href="https://windrova.com" target="_blank" rel="noopener">windrova.com</a> on your phone and add it to your home screen. The Android app is on its way.</p>'''),
]
def ncard(s,d,t,x,_): return f'<a class="card post" href="/news/{s}/"><span class="date">{d}</span><h3>{t}</h3><p>{x}</p><span class="more">Read more</span></a>'
page('news/index.html','News — Halewood Systems','News and updates from Halewood Systems: new apps, new games and what is coming next.',
 '<section class="hero"><div class="wrap"><h1>News</h1><p class="lead">New apps, new games and what we are working on.</p></div></section><section><div class="wrap"><div class="grid two">'+''.join(ncard(*n) for n in NEWS)+'</div></div></section>')
for s,d,t,x,b in NEWS:
    page(f'news/{s}/index.html',f'{t} — Halewood Systems',x,f'<section class="hero"><div class="wrap doc"><p class="crumb"><a href="/news/">News</a></p><h1>{t}</h1><p class="updated">{d}</p><p class="lead">{x}</p>{b}<p style="margin-top:34px"><a href="/news/">All news</a></p></div></section>')

HELP=[
 ('games-home-screen','Play games offline on your phone','Add a Halewood game to your home screen so it opens like an app.',
  '''<h2>iPhone</h2><ol><li>Open the game in Safari.</li><li>Tap the <b>Share</b> button, then <b>Add to Home Screen</b>.</li></ol>
<h2>Android</h2><ol><li>Open the game in Chrome.</li><li>Tap the menu (three dots), then <b>Install app</b> or <b>Add to Home screen</b>.</li></ol>
<p>Open it once with internet. After that it works offline. Your coins and progress are saved on your phone.</p>'''),
]
page('help/index.html','Help and guides — Halewood Systems','Step-by-step guides for our games and Windrova.',
 '<section class="hero"><div class="wrap"><h1>Help and guides</h1><p class="lead">Short, step-by-step answers. Still stuck? <a href="/support/">Contact support</a>.</p></div></section><section><div class="wrap"><div class="grid">'+''.join(f'<a class="card post" href="/help/{s}/"><h3>{t}</h3><p>{x}</p><span class="more">Open guide</span></a>' for s,t,x,_ in HELP)+'</div></div></section>')
for s,t,x,b in HELP:
    page(f'help/{s}/index.html',f'{t} — Halewood Systems help',x,f'<section class="hero"><div class="wrap doc"><p class="crumb"><a href="/help/">Help</a></p><h1>{t}</h1><p class="lead">{x}</p>{b}<p style="margin-top:34px"><a href="/help/">All guides</a> · <a href="/support/">Contact support</a></p></div></section>')

def drow(key):
    h,n,d,pl,c1,c2,url,lab,ic=CAT[key]
    kf=key in KY_ALL
    right=f'<span class="dsize">{_size(url)}</span><a class="btn p s" href="{url}">Download</a>' if kf else f'<span class="gpsmall">Google Play soon</span><a class="btn p s" href="{url}"{" target=_blank rel=noopener" if url.startswith("http") else ""}>Play free</a>'
    return f'<div class="drow"><a href="{h}" class="dico">{ic}</a><div class="dtxt"><a href="{h}"><b>{n}</b></a><span>{d}</span></div><div class="dact">{right}</div></div>'
# (removed: download/index.html — redirects to the product pages)
page('404.html','Page not found — Halewood Systems','Page not found.','<section class="hero center"><div class="wrap"><h1>Page not found</h1><p class="lead">The page you were looking for doesn\'t exist.</p><div class="cta"><a class="btn p" href="/">Go home</a></div></div></section>')
print('ok')

# old overview pages: send visitors to the right place
REDIR={'products/index.html':'/','pricing/index.html':'/','download/index.html':'/'}
for _o in ['software','activate','products/kyrofix','products/kyrofix-cleaner','products/kyrofix-backup','products/kyrofix-space','products/kyrofix-shredder','products/kyrofix-photo-cleaner','news/six-kyrofix-apps','help/install-kyrofix','help/activate-pro','help/free-up-space','help/backup-files','help/windows-smartscreen']: REDIR[_o+'/index.html']='/'
for f,to in REDIR.items():
    for pre in ['']+['/'+l for l in ['el','de','es','fr','it','pl','pt','ru']]:
        fp=os.path.join(R,pre.lstrip('/'),f); os.makedirs(os.path.dirname(fp),exist_ok=True)
        open(fp,'w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={pre}{to}"><link rel="canonical" href="https://halewoodsystems.com{pre}{to}"><title>Halewood Systems</title></head><body><a href="{pre}{to}">Halewood Systems</a></body></html>')
