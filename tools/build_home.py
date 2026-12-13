#!/usr/bin/env python3
"""Builds the corporate home page (index.html) for all 9 languages.

Run from the repo root:  python3 tools/build_home.py
Keeps each language's <head> (title, meta, hreflang, ads) and replaces <main>.
Links per language are read from the previous home page version in git (HEAD~N).
"""
import re, subprocess, html

LANGS = ['en', 'el', 'de', 'es', 'fr', 'it', 'pl', 'pt', 'ru']

T = {
'en': dict(
  eye='Halewood Systems', h1='Technology for a planet in motion.',
  lead='Weather intelligence, business software and games. Engineered in Europe, used around the world.',
  c1='Explore our products', c2='Contact us',
  data='Built on open data from',
  wk='What we do', wh='Three businesses. One standard of quality.',
  p1h='Earth & Weather Intelligence', p1t='Live maps of the atmosphere, earthquakes, wildfires and space weather, updated around the clock.',
  p2h='Business Software', p2t='Tools that take the busywork out of running a small firm, from document collection to websites and search.',
  p3h='Games', p3t='Polished puzzle and arcade games for phone and browser, free to play.',
  more='Learn more',
  fk='Featured', fh='Windrova. The whole atmosphere, live.',
  ft='Wind, rain, temperature and pressure for every place on Earth, on a fast interactive map. Free on the web and on Android.',
  f1='Three global forecast models: GFS, ECMWF and GEM', f2='New model runs loaded automatically as soon as they are published', f3='Satellite base map, in your language',
  fc='Open Windrova',
  n1='live platforms', n2='global forecast models', n3='games', n4='languages',
  nk='Newsroom', nh='Latest from Halewood', nall='All news',
  bh='Build with Halewood.', bt='Websites, search optimisation and online stores for businesses that want to look as good as they are.',
  b1='Our services', b2='Talk to our team'),
'el': dict(
  eye='Halewood Systems', h1='Τεχνολογία για έναν πλανήτη σε κίνηση.',
  lead='Μετεωρολογική πληροφορία, λογισμικό για επιχειρήσεις και παιχνίδια. Σχεδιασμένα στην Ευρώπη, σε χρήση σε όλο τον κόσμο.',
  c1='Δείτε τα προϊόντα μας', c2='Επικοινωνία',
  data='Με ανοιχτά δεδομένα από',
  wk='Τι κάνουμε', wh='Τρεις δραστηριότητες. Ένα επίπεδο ποιότητας.',
  p1h='Καιρός & Γη σε πραγματικό χρόνο', p1t='Ζωντανοί χάρτες για την ατμόσφαιρα, τους σεισμούς, τις πυρκαγιές και τον διαστημικό καιρό, όλο το εικοσιτετράωρο.',
  p2h='Λογισμικό για επιχειρήσεις', p2t='Εργαλεία που βγάζουν τη ρουτίνα από μια μικρή επιχείρηση, από τη συλλογή εγγράφων ως τις ιστοσελίδες και το SEO.',
  p3h='Παιχνίδια', p3t='Προσεγμένα παιχνίδια παζλ και arcade για κινητό και browser, δωρεάν.',
  more='Μάθετε περισσότερα',
  fk='Προτεινόμενο', fh='Windrova. Όλη η ατμόσφαιρα, ζωντανά.',
  ft='Άνεμος, βροχή, θερμοκρασία και πίεση για κάθε σημείο της Γης, σε έναν γρήγορο διαδραστικό χάρτη. Δωρεάν στο web και στο Android.',
  f1='Τρία παγκόσμια μοντέλα πρόγνωσης: GFS, ECMWF και GEM', f2='Οι νέες προγνώσεις φορτώνουν αυτόματα μόλις δημοσιευτούν', f3='Δορυφορικός χάρτης, στη γλώσσα σας',
  fc='Άνοιγμα Windrova',
  n1='ζωντανές πλατφόρμες', n2='παγκόσμια μοντέλα πρόγνωσης', n3='παιχνίδια', n4='γλώσσες',
  nk='Νέα', nh='Τα τελευταία από τη Halewood', nall='Όλα τα νέα',
  bh='Χτίστε με τη Halewood.', bt='Ιστοσελίδες, SEO και ηλεκτρονικά καταστήματα για επιχειρήσεις που θέλουν να δείχνουν όσο καλές είναι.',
  b1='Οι υπηρεσίες μας', b2='Μιλήστε με την ομάδα μας'),
'de': dict(
  eye='Halewood Systems', h1='Technologie für einen Planeten in Bewegung.',
  lead='Wetterdaten, Unternehmenssoftware und Spiele. Entwickelt in Europa, genutzt auf der ganzen Welt.',
  c1='Unsere Produkte', c2='Kontakt',
  data='Mit offenen Daten von',
  wk='Was wir tun', wh='Drei Geschäftsbereiche. Ein Qualitätsanspruch.',
  p1h='Wetter- & Erddaten', p1t='Live-Karten für Atmosphäre, Erdbeben, Waldbrände und Weltraumwetter, rund um die Uhr aktualisiert.',
  p2h='Unternehmenssoftware', p2t='Werkzeuge, die kleinen Firmen Routinearbeit abnehmen: von der Dokumentensammlung bis zu Website und Suchmaschinen.',
  p3h='Spiele', p3t='Ausgefeilte Puzzle- und Arcade-Spiele für Handy und Browser, kostenlos.',
  more='Mehr erfahren',
  fk='Im Fokus', fh='Windrova. Die ganze Atmosphäre, live.',
  ft='Wind, Regen, Temperatur und Luftdruck für jeden Ort der Erde auf einer schnellen interaktiven Karte. Kostenlos im Web und auf Android.',
  f1='Drei globale Vorhersagemodelle: GFS, ECMWF und GEM', f2='Neue Modellläufe werden automatisch geladen, sobald sie erscheinen', f3='Satelliten-Basiskarte, in Ihrer Sprache',
  fc='Windrova öffnen',
  n1='Live-Plattformen', n2='globale Vorhersagemodelle', n3='Spiele', n4='Sprachen',
  nk='Newsroom', nh='Neues von Halewood', nall='Alle News',
  bh='Bauen Sie mit Halewood.', bt='Websites, Suchmaschinenoptimierung und Onlineshops für Unternehmen, die so gut aussehen wollen, wie sie sind.',
  b1='Unsere Leistungen', b2='Mit unserem Team sprechen'),
'es': dict(
  eye='Halewood Systems', h1='Tecnología para un planeta en movimiento.',
  lead='Inteligencia meteorológica, software para empresas y juegos. Diseñados en Europa, usados en todo el mundo.',
  c1='Ver nuestros productos', c2='Contacto',
  data='Con datos abiertos de',
  wk='Qué hacemos', wh='Tres negocios. Un mismo nivel de calidad.',
  p1h='Inteligencia meteorológica y terrestre', p1t='Mapas en vivo de la atmósfera, terremotos, incendios y clima espacial, actualizados a todas horas.',
  p2h='Software para empresas', p2t='Herramientas que quitan trabajo rutinario a las pequeñas empresas, desde la recogida de documentos hasta la web y el SEO.',
  p3h='Juegos', p3t='Juegos de puzles y arcade cuidados al detalle para móvil y navegador, gratis.',
  more='Más información',
  fk='Destacado', fh='Windrova. Toda la atmósfera, en vivo.',
  ft='Viento, lluvia, temperatura y presión para cualquier lugar de la Tierra en un mapa interactivo y rápido. Gratis en la web y en Android.',
  f1='Tres modelos globales de previsión: GFS, ECMWF y GEM', f2='Las nuevas ejecuciones se cargan solas en cuanto se publican', f3='Mapa base por satélite, en su idioma',
  fc='Abrir Windrova',
  n1='plataformas en vivo', n2='modelos globales de previsión', n3='juegos', n4='idiomas',
  nk='Noticias', nh='Lo último de Halewood', nall='Todas las noticias',
  bh='Construya con Halewood.', bt='Webs, SEO y tiendas online para empresas que quieren verse tan bien como son.',
  b1='Nuestros servicios', b2='Hable con nuestro equipo'),
'fr': dict(
  eye='Halewood Systems', h1='La technologie d’une planète en mouvement.',
  lead='Météo en temps réel, logiciels pour entreprises et jeux. Conçus en Europe, utilisés dans le monde entier.',
  c1='Découvrir nos produits', c2='Nous contacter',
  data='Avec les données ouvertes de',
  wk='Ce que nous faisons', wh='Trois métiers. Une seule exigence de qualité.',
  p1h='Météo & Terre en temps réel', p1t='Cartes en direct de l’atmosphère, des séismes, des incendies et de la météo spatiale, mises à jour en continu.',
  p2h='Logiciels pour entreprises', p2t='Des outils qui allègent le quotidien des petites entreprises, de la collecte de documents au site web et au référencement.',
  p3h='Jeux', p3t='Des jeux de réflexion et d’arcade soignés pour mobile et navigateur, gratuits.',
  more='En savoir plus',
  fk='À la une', fh='Windrova. Toute l’atmosphère, en direct.',
  ft='Vent, pluie, température et pression pour chaque point du globe, sur une carte interactive rapide. Gratuit sur le web et sur Android.',
  f1='Trois modèles de prévision mondiaux : GFS, ECMWF et GEM', f2='Les nouvelles prévisions se chargent automatiquement dès leur publication', f3='Fond de carte satellite, dans votre langue',
  fc='Ouvrir Windrova',
  n1='plateformes en direct', n2='modèles de prévision mondiaux', n3='jeux', n4='langues',
  nk='Actualités', nh='Les dernières nouvelles de Halewood', nall='Toutes les actualités',
  bh='Construisez avec Halewood.', bt='Sites web, référencement et boutiques en ligne pour les entreprises qui veulent paraître à la hauteur de ce qu’elles sont.',
  b1='Nos services', b2='Parler à notre équipe'),
'it': dict(
  eye='Halewood Systems', h1='Tecnologia per un pianeta in movimento.',
  lead='Meteo in tempo reale, software per le aziende e giochi. Progettati in Europa, usati in tutto il mondo.',
  c1='Scopri i prodotti', c2='Contattaci',
  data='Con dati aperti di',
  wk='Cosa facciamo', wh='Tre attività. Un solo standard di qualità.',
  p1h='Meteo e Terra in tempo reale', p1t='Mappe dal vivo di atmosfera, terremoti, incendi e meteo spaziale, aggiornate a ogni ora.',
  p2h='Software per le aziende', p2t='Strumenti che tolgono lavoro ripetitivo alle piccole imprese, dalla raccolta documenti al sito web e alla SEO.',
  p3h='Giochi', p3t='Giochi puzzle e arcade curati nei dettagli per telefono e browser, gratis.',
  more='Scopri di più',
  fk='In evidenza', fh='Windrova. Tutta l’atmosfera, dal vivo.',
  ft='Vento, pioggia, temperatura e pressione per ogni luogo della Terra, su una mappa interattiva veloce. Gratis sul web e su Android.',
  f1='Tre modelli di previsione globali: GFS, ECMWF e GEM', f2='Le nuove corse dei modelli si caricano da sole appena pubblicate', f3='Mappa satellitare, nella tua lingua',
  fc='Apri Windrova',
  n1='piattaforme live', n2='modelli di previsione globali', n3='giochi', n4='lingue',
  nk='Notizie', nh='Le ultime da Halewood', nall='Tutte le notizie',
  bh='Costruisci con Halewood.', bt='Siti web, SEO e negozi online per aziende che vogliono apparire all’altezza di ciò che sono.',
  b1='I nostri servizi', b2='Parla con il nostro team'),
'pl': dict(
  eye='Halewood Systems', h1='Technologia dla planety w ruchu.',
  lead='Dane pogodowe, oprogramowanie dla firm i gry. Projektowane w Europie, używane na całym świecie.',
  c1='Poznaj nasze produkty', c2='Kontakt',
  data='Na otwartych danych z',
  wk='Czym się zajmujemy', wh='Trzy obszary. Jeden standard jakości.',
  p1h='Pogoda i Ziemia na żywo', p1t='Mapy na żywo: atmosfera, trzęsienia ziemi, pożary i pogoda kosmiczna, aktualizowane przez całą dobę.',
  p2h='Oprogramowanie dla firm', p2t='Narzędzia, które zdejmują rutynę z małych firm: od zbierania dokumentów po strony www i SEO.',
  p3h='Gry', p3t='Dopracowane gry logiczne i zręcznościowe na telefon i przeglądarkę, za darmo.',
  more='Dowiedz się więcej',
  fk='Wyróżnione', fh='Windrova. Cała atmosfera na żywo.',
  ft='Wiatr, deszcz, temperatura i ciśnienie dla każdego miejsca na Ziemi na szybkiej, interaktywnej mapie. Za darmo w sieci i na Androidzie.',
  f1='Trzy globalne modele prognoz: GFS, ECMWF i GEM', f2='Nowe przebiegi modeli ładują się automatycznie zaraz po publikacji', f3='Mapa satelitarna, w Twoim języku',
  fc='Otwórz Windrova',
  n1='platform na żywo', n2='globalne modele prognoz', n3='gier', n4='języków',
  nk='Aktualności', nh='Najnowsze z Halewood', nall='Wszystkie aktualności',
  bh='Twórz z Halewood.', bt='Strony internetowe, SEO i sklepy online dla firm, które chcą wyglądać tak dobrze, jak pracują.',
  b1='Nasze usługi', b2='Porozmawiaj z zespołem'),
'pt': dict(
  eye='Halewood Systems', h1='Tecnologia para um planeta em movimento.',
  lead='Inteligência meteorológica, software para empresas e jogos. Concebidos na Europa, usados em todo o mundo.',
  c1='Conhecer os produtos', c2='Contacto',
  data='Com dados abertos de',
  wk='O que fazemos', wh='Três negócios. Um só padrão de qualidade.',
  p1h='Meteorologia e Terra em tempo real', p1t='Mapas ao vivo da atmosfera, sismos, incêndios e clima espacial, atualizados a toda a hora.',
  p2h='Software para empresas', p2t='Ferramentas que tiram trabalho repetitivo às pequenas empresas, da recolha de documentos ao site e SEO.',
  p3h='Jogos', p3t='Jogos de puzzle e arcade cuidados para telemóvel e browser, gratuitos.',
  more='Saber mais',
  fk='Em destaque', fh='Windrova. Toda a atmosfera, ao vivo.',
  ft='Vento, chuva, temperatura e pressão para qualquer lugar da Terra, num mapa interativo rápido. Grátis na web e no Android.',
  f1='Três modelos globais de previsão: GFS, ECMWF e GEM', f2='Novas previsões carregadas automaticamente assim que são publicadas', f3='Mapa de satélite, no seu idioma',
  fc='Abrir Windrova',
  n1='plataformas ao vivo', n2='modelos globais de previsão', n3='jogos', n4='idiomas',
  nk='Notícias', nh='O mais recente da Halewood', nall='Todas as notícias',
  bh='Construa com a Halewood.', bt='Sites, SEO e lojas online para empresas que querem parecer tão boas quanto são.',
  b1='Os nossos serviços', b2='Fale com a nossa equipa'),
'ru': dict(
  eye='Halewood Systems', h1='Технологии для планеты в движении.',
  lead='Погодная аналитика, программы для бизнеса и игры. Разработано в Европе, используется по всему миру.',
  c1='Наши продукты', c2='Связаться с нами',
  data='На открытых данных',
  wk='Что мы делаем', wh='Три направления. Один стандарт качества.',
  p1h='Погода и Земля онлайн', p1t='Карты атмосферы, землетрясений, пожаров и космической погоды в реальном времени, круглосуточно.',
  p2h='Программы для бизнеса', p2t='Инструменты, которые избавляют малый бизнес от рутины: от сбора документов до сайтов и SEO.',
  p3h='Игры', p3t='Продуманные головоломки и аркады для телефона и браузера, бесплатно.',
  more='Подробнее',
  fk='В центре внимания', fh='Windrova. Вся атмосфера в реальном времени.',
  ft='Ветер, осадки, температура и давление для любой точки Земли на быстрой интерактивной карте. Бесплатно в браузере и на Android.',
  f1='Три глобальные модели прогноза: GFS, ECMWF и GEM', f2='Новые прогнозы загружаются автоматически сразу после публикации', f3='Спутниковая подложка, на вашем языке',
  fc='Открыть Windrova',
  n1='онлайн-платформ', n2='глобальные модели прогноза', n3='игр', n4='языков',
  nk='Новости', nh='Последние новости Halewood', nall='Все новости',
  bh='Создавайте с Halewood.', bt='Сайты, SEO и интернет-магазины для компаний, которые хотят выглядеть так же хорошо, как работают.',
  b1='Наши услуги', b2='Поговорить с командой'),
}

def old_home(lang):
    """Previous card-style home page from git, for this language's links."""
    path = ('' if lang == 'en' else lang + '/') + 'index.html'
    for rev in ['HEAD', 'HEAD~1', 'HEAD~2', 'HEAD~3']:
        s = subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, text=True).stdout
        if 'class="show wr' in s:
            return s
    raise SystemExit('no old home for ' + lang)

def link(s, cls):
    return re.search(r'<a class="show %s[^"]*" href="([^"]+)"' % cls, s).group(1)

def news(lang):
    pre = '' if lang == 'en' else lang + '/'
    out = []
    for slug in ['windrova-launch', 'five-games', 'google-play']:
        try:
            s = open(f'{pre}news/{slug}/index.html', encoding='utf-8').read()
        except FileNotFoundError:
            s = open(f'news/{slug}/index.html', encoding='utf-8').read(); pre2 = ''
        else:
            pre2 = pre
        h = re.search(r'<h1>([^<]+)', s).group(1).strip()
        d = re.search(r'<meta content="([^"]+)" name="description"', s)
        out.append((f'/{pre2}news/{slug}/', h, d.group(1) if d else ''))
    return out

ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h9M8.5 4.5 12 8l-3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'

def main_html(lang, old):
    t = T[lang]; pre = '' if lang == 'en' else '/' + lang
    wr, gm, tq, ig, pw = (link(old, c) for c in ('wr', 'gm', 'tq', 'ig', 'pw'))
    dn = link(old, 'dn')
    svc = re.search(r'<a class="btn p" href="([^"]+)"', old).group(1)
    sup = re.search(r'<a class="btn p" href="([^"]+support[^"]*)"', old).group(1)
    nw = news(lang)
    a = lambda h, txt, cls='': f'<a class="{cls}" href="{h}">{txt}{ARROW}</a>'
    extra = '<li>' + a('/seismos-tora/', 'Σεισμός τώρα – Ελλάδα') + '</li>' if lang == 'el' else ''
    news_cards = ''.join(f'<a class="cn" href="{h}"><span class="cnk">{t["nk"]}</span><h3>{html.escape(ti)}</h3><p>{html.escape(de)}</p><span class="cnl">{t["more"]}{ARROW}</span></a>' for h, ti, de in nw)
    return f'''<main class="corp">
<section class="c-hero">
<div class="c-hero-bg" aria-hidden="true"><img class="c-globe" alt="" src="/img/brand/globe.webp" width="1400" height="1400" fetchpriority="high"/><div class="c-grid"></div></div>
<div class="c-wrap">
<p class="c-eye">{t["eye"]}</p>
<h1>{t["h1"]}</h1>
<p class="c-lead">{t["lead"]}</p>
<div class="c-cta"><a class="c-btn c-btn-p" href="#products">{t["c1"]}{ARROW}</a><a class="c-btn c-btn-s" href="{sup}">{t["c2"]}</a></div>
</div>
<div class="c-data"><div class="c-wrap"><span>{t["data"]}</span><ul><li>NOAA</li><li>ECMWF</li><li>Environment Canada</li><li>NASA</li><li>USGS</li><li>EMSC</li></ul></div></div>
</section>

<section class="c-sec" id="products"><div class="c-wrap">
<p class="c-eye">{t["wk"]}</p><h2 class="c-h2">{t["wh"]}</h2>
<div class="c-pillars">
<article class="c-pil"><a href="{wr}" class="c-pil-img c-pil-earth"><img alt="" src="/img/windrova/hero.jpg" loading="lazy" width="1440" height="810"/></a>
<div class="c-pil-body"><span class="c-num">01</span><h3>{t["p1h"]}</h3><p>{t["p1t"]}</p>
<ul class="c-links"><li>{a(wr,"Windrova")}</li><li>{a(tq,"Tectorra")}</li><li>{a(ig,"WildfireLive")}</li><li>{a(pw,"PlanetWatchLive")}</li>{extra}</ul></div></article>
<article class="c-pil"><a href="{svc}" class="c-pil-img c-pil-biz"><div class="c-doc"><b>Maria Lopez · 2026</b><i><i></i></i><p><span>Payslips</span><em class="ok">✓</em></p><p><span>Bank statements</span><em class="ok">✓</em></p><p><span>Receipts</span><em>…</em></p><p><span>Photo ID</span><em>…</em></p></div></a>
<div class="c-pil-body"><span class="c-num">02</span><h3>{t["p2h"]}</h3><p>{t["p2t"]}</p>
<ul class="c-links"><li>{a(dn,"DocNudge")}</li><li>{a(svc,t["b1"])}</li></ul></div></article>
<article class="c-pil"><a href="{gm}" class="c-pil-img c-pil-games"><img alt="" src="/img/starfuse/play.jpg" loading="lazy" width="390" height="844"/><img alt="" src="/img/potion-sort/s1.jpg" loading="lazy" width="390" height="844"/><img alt="" src="/img/triple-bloom/s1.jpg" loading="lazy" width="390" height="844"/></a>
<div class="c-pil-body"><span class="c-num">03</span><h3>{t["p3h"]}</h3><p>{t["p3t"]}</p>
<ul class="c-links"><li>{a(gm,t["p3h"])}</li></ul></div></article>
</div></div></section>

<section class="c-feat"><div class="c-wrap c-feat-in">
<div class="c-feat-txt"><p class="c-eye">{t["fk"]}</p><h2 class="c-h2">{t["fh"]}</h2><p class="c-lead">{t["ft"]}</p>
<ul class="c-ticks"><li>{t["f1"]}</li><li>{t["f2"]}</li><li>{t["f3"]}</li></ul>
<a class="c-btn c-btn-p" href="{wr}">{t["fc"]}{ARROW}</a></div>
<a class="c-feat-img" href="{wr}"><img alt="Windrova" src="/img/windrova/hero.jpg" loading="lazy" width="1440" height="810"/></a>
</div></section>

<section class="c-nums"><div class="c-wrap"><div><b>10+</b><span>{t["n1"]}</span></div><div><b>3</b><span>{t["n2"]}</span></div><div><b>5</b><span>{t["n3"]}</span></div><div><b>9</b><span>{t["n4"]}</span></div></div></section>

<section class="c-sec c-news"><div class="c-wrap">
<div class="c-row"><div><p class="c-eye">{t["nk"]}</p><h2 class="c-h2">{t["nh"]}</h2></div><a class="c-more" href="{pre}/news/">{t["nall"]}{ARROW}</a></div>
<div class="c-cards">{news_cards}</div>
</div></section>

<section class="c-close"><div class="c-wrap"><h2>{t["bh"]}</h2><p class="c-lead">{t["bt"]}</p>
<div class="c-cta"><a class="c-btn c-btn-p" href="{svc}">{t["b1"]}{ARROW}</a><a class="c-btn c-btn-s" href="{sup}">{t["b2"]}</a></div></div></section>
</main>'''

for lang in LANGS:
    path = ('' if lang == 'en' else lang + '/') + 'index.html'
    old = old_home(lang)
    cur = open(path, encoding='utf-8').read()
    new = re.sub(r'(?s)<main>.*?</main>|<main class="corp">.*?</main>', lambda m: main_html(lang, old), cur, count=1)
    new = new.replace('<body>', '<body class="home">', 1)
    open(path, 'w', encoding='utf-8').write(new)
    print('built', path)
