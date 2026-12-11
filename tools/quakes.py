"""Builds static, indexable earthquake pages for Tectorra from EMSC data.

- Greek page for every quake in/around Greece with M >= 2.5  -> /seismos/<slug>/
- English page for every quake worldwide with M >= 5.0       -> /tectorra/earthquakes/<slug>/
- Greek landing "Σεισμός τώρα"                               -> /seismos-tora/
- English landing                                            -> /tectorra/earthquakes/
- sitemap-quakes.xml

Data: EMSC (seismicportal.eu), credited on every page. Stdlib only.
Run from the repo root:  python3 tools/quakes.py
"""
import json, math, os, re, sys, urllib.request, datetime, html
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://halewoodsystems.com'
DATA = os.path.join(ROOT, 'data')
ATH = ZoneInfo('Europe/Athens')
FDSN = 'https://www.seismicportal.eu/fdsnws/event/1/query'
GR_BOX = dict(minlat=33.5, maxlat=42.3, minlon=18.8, maxlon=30.2)
GR_MIN, WORLD_MIN = 2.5, 5.0
ADS = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9216946183751589" crossorigin="anonymous"></script>'

# Greek towns / islands: (Greek name, lat, lon)
TOWNS = [
 ('Αθήνα',37.984,23.728),('Πειραιάς',37.942,23.646),('Θεσσαλονίκη',40.640,22.944),('Πάτρα',38.246,21.735),
 ('Ηράκλειο',35.339,25.144),('Λάρισα',39.639,22.419),('Βόλος',39.362,22.942),('Ιωάννινα',39.665,20.853),
 ('Χανιά',35.514,24.018),('Ρέθυμνο',35.366,24.483),('Άγιος Νικόλαος',35.190,25.716),('Ιεράπετρα',35.010,25.740),
 ('Σητεία',35.207,26.105),('Χαλκίδα',38.463,23.594),('Λαμία',38.900,22.434),('Καλαμάτα',37.039,22.114),
 ('Τρίπολη',37.511,22.372),('Κόρινθος',37.939,22.932),('Λουτράκι',37.975,22.977),('Άργος',37.633,22.728),
 ('Ναύπλιο',37.568,22.806),('Σπάρτη',37.074,22.430),('Πύργος',37.675,21.441),('Αμαλιάδα',37.798,21.351),
 ('Αίγιο',38.250,22.081),('Μεσολόγγι',38.371,21.430),('Αγρίνιο',38.621,21.408),('Ναύπακτος',38.393,21.828),
 ('Άμφισσα',38.528,22.375),('Λιβαδειά',38.436,22.877),('Θήβα',38.320,23.319),('Καρπενήσι',38.912,21.794),
 ('Άρτα',39.160,20.985),('Πρέβεζα',38.959,20.752),('Ηγουμενίτσα',39.506,20.266),('Πάργα',39.285,20.399),
 ('Τρίκαλα',39.555,21.768),('Καρδίτσα',39.365,21.922),('Κοζάνη',40.300,21.789),('Κατερίνη',40.271,22.509),
 ('Βέροια',40.524,22.202),('Έδεσσα',40.802,22.044),('Φλώρινα',40.782,21.409),('Καστοριά',40.517,21.263),
 ('Γρεβενά',40.085,21.427),('Κιλκίς',40.993,22.875),('Σέρρες',41.086,23.548),('Δράμα',41.151,24.147),
 ('Καβάλα',40.937,24.413),('Ξάνθη',41.135,24.888),('Κομοτηνή',41.122,25.406),('Αλεξανδρούπολη',40.848,25.874),
 ('Ορεστιάδα',41.503,26.531),('Πολύγυρος',40.380,23.443),('Άγιον Όρος',40.157,24.327),('Νέα Μουδανιά',40.238,23.284),
 ('Κέρκυρα',39.624,19.922),('Λευκάδα',38.831,20.705),('Αργοστόλι',38.176,20.489),('Ληξούρι',38.201,20.437),
 ('Ζάκυνθος',37.787,20.899),('Ιθάκη',38.364,20.719),('Κύθηρα',36.150,22.990),('Αίγινα',37.746,23.428),
 ('Σαλαμίνα',37.964,23.493),('Πόρος',37.499,23.454),('Ύδρα',37.349,23.466),('Σπέτσες',37.263,23.158),
 ('Μέθανα',37.580,23.390),('Λαύριο',37.714,24.056),('Ραφήνα',38.022,24.009),('Μαραθώνας',38.153,23.963),
 ('Κάρυστος',38.016,24.420),('Κύμη',38.632,24.102),('Ιστιαία',38.955,23.153),('Σκιάθος',39.162,23.490),
 ('Σκόπελος',39.122,23.727),('Αλόννησος',39.148,23.866),('Σκύρος',38.904,24.565),('Λήμνος',39.876,25.063),
 ('Άγιος Ευστράτιος',39.537,24.989),('Σαμοθράκη',40.476,25.523),('Θάσος',40.780,24.709),('Λέσβος',39.106,26.555),
 ('Μυτιλήνη',39.106,26.555),('Χίος',38.368,26.136),('Ψαρά',38.540,25.565),('Σάμος',37.757,26.977),
 ('Ικαρία',37.611,26.296),('Φούρνοι',37.578,26.477),('Πάτμος',37.320,26.545),('Λέρος',37.149,26.849),
 ('Κάλυμνος',36.950,26.983),('Κως',36.893,27.288),('Νίσυρος',36.588,27.163),('Τήλος',36.425,27.370),
 ('Σύμη',36.613,27.838),('Ρόδος',36.434,28.217),('Λίνδος',36.092,28.087),('Κάρπαθος',35.507,27.213),
 ('Κάσος',35.416,26.920),('Καστελλόριζο',36.148,29.593),('Αστυπάλαια',36.547,26.353),('Αμοργός',36.834,25.899),
 ('Νάξος',37.105,25.376),('Πάρος',37.085,25.149),('Αντίπαρος',37.039,25.081),('Μύκονος',37.446,25.329),
 ('Τήνος',37.538,25.163),('Άνδρος',37.837,24.937),('Σύρος',37.445,24.943),('Κέα',37.634,24.330),
 ('Κύθνος',37.384,24.423),('Σέριφος',37.153,24.505),('Σίφνος',36.976,24.709),('Μήλος',36.723,24.444),
 ('Κίμωλος',36.795,24.574),('Φολέγανδρος',36.619,24.920),('Σίκινος',36.686,25.115),('Ίος',36.723,25.282),
 ('Σαντορίνη',36.417,25.432),('Ανάφη',36.354,25.778),('Γαύδος',34.840,24.083),('Μονεμβασιά',36.687,23.056),
 ('Γύθειο',36.759,22.566),('Αρεόπολη',36.667,22.383),('Πύλος',36.913,21.696),('Κυπαρισσία',37.252,21.669),
 ('Μεθώνη',36.819,21.705),('Κορώνη',36.796,21.958),('Φιλιατρά',37.156,21.585),('Κυλλήνη',37.937,21.144),
 ('Μέγαρα',37.996,23.344),('Ελευσίνα',38.041,23.543),('Ωρωπός',38.309,23.756),('Στυλίδα',38.912,22.616),
 ('Αλμυρός',39.180,22.761),('Αταλάντη',38.653,22.999),('Ελασσόνα',39.894,22.188),('Τύρναβος',39.738,22.287),
 ('Φάρσαλα',39.296,22.381),('Δομοκός',39.128,22.298),('Μέτσοβο',39.770,21.183),('Κόνιτσα',40.046,20.749),
 ('Καλαμπάκα',39.704,21.627),('Αμύνταιο',40.689,21.680),('Πτολεμαΐδα',40.513,21.679),('Σιάτιστα',40.258,21.551),
 ('Γιαννιτσά',40.792,22.409),('Νάουσα',40.629,22.068),('Λαγκαδάς',40.750,23.068),('Ιερισσός',40.398,23.879),
 ('Σιδηρόκαστρο',41.235,23.390),('Ζαχάρω',37.485,21.649),('Καλάβρυτα',38.032,22.112),('Μολάοι',36.808,22.851),
 ('Μοίρες',35.052,24.873),('Τυμπάκι',35.072,24.768),('Μάλια',35.284,25.464),('Κίσσαμος',35.494,23.655),
 ('Σφακιά',35.202,24.137),('Ζαρός',35.130,24.905),('Αρκαλοχώρι',35.144,25.266),
]
TOWNS = list({t[0]: t for t in TOWNS}.values())

MONTHS_EL = ['Ιανουαρίου','Φεβρουαρίου','Μαρτίου','Απριλίου','Μαΐου','Ιουνίου','Ιουλίου','Αυγούστου','Σεπτεμβρίου','Οκτωβρίου','Νοεμβρίου','Δεκεμβρίου']
MONTHS_EN = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
DIR_EL = ['Β','ΒΑ','Α','ΝΑ','Ν','ΝΔ','Δ','ΒΔ']
TR = dict(zip('αβγδεζηθικλμνξοπρστυφχψωάέήίόύώϊϋΐΰς', ['a','v','g','d','e','z','i','th','i','k','l','m','n','x','o','p','r','s','t','y','f','ch','ps','o','a','e','i','i','o','y','o','i','y','i','y','s']))
REGION_EN = {}

def slugify(s):
    s = ''.join(TR.get(c, c) for c in s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def km(a, b, c, d):
    p = math.pi / 180
    x = math.sin((c - a) * p / 2) ** 2 + math.cos(a * p) * math.cos(c * p) * math.sin((d - b) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))

def bearing(a, b, c, d):
    """direction of quake (c,d) as seen from town (a,b)"""
    p = math.pi / 180
    y = math.sin((d - b) * p) * math.cos(c * p)
    x = math.cos(a * p) * math.sin(c * p) - math.sin(a * p) * math.cos(c * p) * math.cos((d - b) * p)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

def nearest(lat, lon, n=3):
    out = []
    for name, tl, tn in TOWNS:
        out.append((km(tl, tn, lat, lon), name, DIR_EL[int((bearing(tl, tn, lat, lon) + 22.5) // 45) % 8]))
    out.sort()
    return out[:n]

def fetch(params):
    q = '&'.join(f'{k}={v}' for k, v in params.items())
    req = urllib.request.Request(f'{FDSN}?format=json&{q}', headers={'User-Agent': 'Tectorra/1.0 (halewoodsystems.com)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status == 204:
            return []
        return json.loads(r.read().decode('utf-8')).get('features', [])

def norm(f):
    p = f['properties']
    try:
        t = datetime.datetime.fromisoformat(p['time'].replace('Z', '+00:00'))
    except Exception:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=datetime.timezone.utc)
    if p.get('mag') is None:
        return None
    return dict(id=str(p.get('unid') or f.get('id')), t=t.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                mag=round(float(p['mag']), 1), mt=p.get('magtype') or '', dep=round(float(p.get('depth') or 0)),
                lat=round(float(p['lat']), 3), lon=round(float(p['lon']), 3), reg=(p.get('flynn_region') or '').strip())

def load(name):
    try:
        with open(os.path.join(DATA, name), encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}

def save(name, d):
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(DATA, name), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))

def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    try:
        with open(full, encoding='utf-8') as f:
            if f.read() == text:
                return
    except FileNotFoundError:
        pass
    with open(full, 'w', encoding='utf-8') as f:
        f.write(text)

def utc(q):
    return datetime.datetime.strptime(q['t'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)

def fmt_el(q):
    d = utc(q).astimezone(ATH)
    return f'{d.day} {MONTHS_EL[d.month-1]} {d.year}, {d:%H:%M}', f'{d:%d/%m/%Y %H:%M}'

def magc(m):
    return '#3fb6a8' if m < 3 else '#9bd34a' if m < 4 else '#ffd23f' if m < 5 else '#ff9a2e' if m < 6 else '#ff4b2b'

def mag_el(m):
    return f'{m:.1f}'.replace('.', ',')

CSS = """:root{--bg:#0b0f14;--panel:#121820;--line:#222c38;--ink:#e8edf2;--mute:#8a97a6;--acc:#ff5a36}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,-apple-system,Segoe UI,sans-serif}
a{color:#ff8a6b}header.top{display:flex;align-items:center;gap:10px;padding:14px 18px;border-bottom:1px solid var(--line)}
header.top a{color:var(--ink);text-decoration:none;font-weight:800;letter-spacing:-.02em;font-size:19px}
header.top .go{margin-left:auto;font-size:14px;font-weight:600;background:var(--acc);color:#fff;padding:8px 14px;border-radius:99px}
main{max-width:860px;margin:0 auto;padding:22px 18px 60px}h1{font-size:clamp(24px,4.4vw,34px);line-height:1.2;margin:6px 0 14px;letter-spacing:-.02em}
h2{font-size:20px;margin:34px 0 10px}.badge{display:inline-flex;align-items:center;justify-content:center;min-width:64px;height:64px;border-radius:16px;font:800 26px/1 system-ui;color:#111}
.hero{display:flex;gap:16px;align-items:center}.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin:18px 0}
.fact{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 14px}.fact span{display:block;color:var(--mute);font-size:13px}.fact b{font-size:18px}
#map{height:340px;border-radius:14px;border:1px solid var(--line);margin:18px 0;overflow:hidden}
ul.list{list-style:none;padding:0;margin:0}ul.list li{display:flex;gap:12px;align-items:center;padding:10px 4px;border-bottom:1px solid var(--line)}
ul.list .m{min-width:46px;text-align:center;font-weight:800;border-radius:8px;padding:4px 0;color:#111}ul.list a{color:var(--ink);text-decoration:none}ul.list small{display:block;color:var(--mute)}
.note{color:var(--mute);font-size:14px}.box{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
footer{color:var(--mute);font-size:13px;text-align:center;padding:30px 16px;border-top:1px solid var(--line)}footer a{color:var(--mute)}
.btn{display:inline-block;background:var(--acc);color:#fff;text-decoration:none;font-weight:700;padding:11px 18px;border-radius:99px;margin:6px 8px 6px 0}
.btn.alt{background:var(--panel);border:1px solid var(--line);color:var(--ink)}"""

def head(lang, title, desc, url, extra=''):
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0b0f14">
<link rel="icon" href="/tectorra/logo.svg?v=2">
<meta property="og:type" content="article"><meta property="og:site_name" content="Tectorra">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/tectorra/og.png">
<meta name="twitter:card" content="summary_large_image">
{extra}<style>{CSS}</style>
{ADS}
</head>
<body>
"""

def mapjs(lat, lon, zoom):
    return f"""<link rel="stylesheet" href="https://unpkg.com/maplibre-gl@5.6.0/dist/maplibre-gl.css">
<script src="https://unpkg.com/maplibre-gl@5.6.0/dist/maplibre-gl.js"></script>
<script>try{{const m=new maplibregl.Map({{container:'map',style:'https://tiles.openfreemap.org/styles/dark',center:[{lon},{lat}],zoom:{zoom},attributionControl:{{compact:true}}}});
const e=document.createElement('div');e.style.cssText='width:22px;height:22px;border-radius:50%;background:#ff4b2b;border:3px solid #fff;box-shadow:0 0 0 8px #ff4b2b55';
new maplibregl.Marker({{element:e}}).setLngLat([{lon},{lat}]).addTo(m);}}catch(e){{document.getElementById('map').style.display='none'}}</script>"""

# ---------------- Greek ----------------
def gr_slug(q):
    d = utc(q).astimezone(ATH)
    near = nearest(q['lat'], q['lon'], 1)[0][1]
    return f"{d:%Y-%m-%d-%H%M}-{str(q['mag']).replace('.', '-')}-richter-{slugify(near)}"

ABROAD = [('ALBANIA','στην Αλβανία'),('MACEDONIA','στη Βόρεια Μακεδονία'),('BULGARIA','στη Βουλγαρία'),('TURKEY','στην Τουρκία'),('TURKIYE','στην Τουρκία'),
          ('ITALY','στην Ιταλία'),('SICILY','στη Σικελία'),('SERBIA','στη Σερβία'),('CYPRUS','στην Κύπρο'),('LIBYA','στη Λιβύη'),('EGYPT','στην Αίγυπτο'),('MONTENEGRO','στο Μαυροβούνιο')]

def gr_title(q):
    (dk, dn, dr) = nearest(q['lat'], q['lon'], 1)[0]
    where = f'{round(dk)} χλμ. {dr} από {dn}' if dk >= 3 else f'στην περιοχή {dn}'
    if dk > 45:
        for k, v in ABROAD:
            if k in q.get('reg', '').upper():
                return f'{v} ({where})'
    return where

def gr_list(items, cur=None):
    li = []
    for q in items:
        if q['id'] == cur:
            continue
        long, short = fmt_el(q)
        li.append(f"<li><span class=\"m\" style=\"background:{magc(q['mag'])}\">{mag_el(q['mag'])}</span><a href=\"/seismos/{q['slug']}/\">{html.escape(gr_title(q))}<small>{short} · βάθος {q['dep']} χλμ.</small></a></li>")
    return '<ul class="list">' + ''.join(li) + '</ul>'

FOOT_EL = """<footer>Δεδομένα: <a href="https://www.emsc-csem.org/" rel="nofollow">EMSC</a>. Τα μεγέθη και οι θέσεις μπορεί να αναθεωρηθούν από τους σεισμολόγους.<br>
<a href="/tectorra/">Tectorra – ζωντανός χάρτης σεισμών</a> · <a href="/seismos-tora/">Σεισμός τώρα</a> · <a href="/">Halewood Systems</a></footer>"""

SAFETY_EL = """<h2>Τι κάνω σε σεισμό</h2><div class="box"><b>Σκύψε – Καλύψου – Κρατήσου.</b> Μπες κάτω από γερό τραπέζι ή δίπλα σε εσωτερικό τοίχο και κράτα το κεφάλι σου. Μην τρέχεις σε σκάλες και ασανσέρ.
Μετά τη δόνηση βγες με ψυχραιμία σε ανοιχτό χώρο, μακριά από κτίρια και κολόνες. Περίμενε μετασεισμούς και ακολούθησε τις οδηγίες της Πολιτικής Προστασίας (112).</div>"""

def gr_page(q, recent):
    long, short = fmt_el(q)
    where = gr_title(q)
    title = f"Σεισμός {mag_el(q['mag'])} Ρίχτερ {where} – {short}"
    desc = f"Σεισμός μεγέθους {mag_el(q['mag'])} {where} στις {long} (ώρα Ελλάδας), σε βάθος {q['dep']} χλμ. Χάρτης, κοντινές περιοχές και τελευταίοι σεισμοί."
    url = f"{SITE}/seismos/{q['slug']}/"
    near = nearest(q['lat'], q['lon'], 5)
    near_html = ''.join(f'<li><span class="m" style="background:#222c38;color:#e8edf2">{round(k)}</span><span>χλμ. {d} από <b>{html.escape(n)}</b></span></li>' for k, n, d in near)
    ld = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle", "headline": title, "datePublished": q['t'],
                     "dateModified": q['t'], "inLanguage": "el", "image": [f"{SITE}/tectorra/og.png"],
                     "author": {"@type": "Organization", "name": "Tectorra"},
                     "publisher": {"@type": "Organization", "name": "Halewood Systems", "logo": {"@type": "ImageObject", "url": f"{SITE}/tectorra/logo.svg"}},
                     "contentLocation": {"@type": "Place", "geo": {"@type": "GeoCoordinates", "latitude": q['lat'], "longitude": q['lon']}}}, ensure_ascii=False)
    return head('el', title + ' | Tectorra', desc, url, f'<script type="application/ld+json">{ld}</script>\n') + f"""<header class="top"><a href="/seismos-tora/">⚡ Tectorra</a><a class="go" href="/tectorra/">Ζωντανός χάρτης</a></header>
<main>
<div class="hero"><span class="badge" style="background:{magc(q['mag'])}">{mag_el(q['mag'])}</span><div><div class="note">Σεισμός · {html.escape(q['reg'].title())}</div><h1>Σεισμός {mag_el(q['mag'])} Ρίχτερ {html.escape(where)}</h1></div></div>
<div class="facts">
<div class="fact"><span>Ώρα (Ελλάδας)</span><b>{long}</b></div>
<div class="fact"><span>Μέγεθος</span><b>{mag_el(q['mag'])} {html.escape(q['mt'])}</b></div>
<div class="fact"><span>Βάθος</span><b>{q['dep']} χλμ.</b></div>
<div class="fact"><span>Συντεταγμένες</span><b>{q['lat']}, {q['lon']}</b></div>
</div>
<div id="map"></div>
<a class="btn" href="https://www.seismicportal.eu/eventdetails.html?unid={html.escape(q['id'])}" rel="nofollow">Το ένιωσες; Δήλωσέ το</a><a class="btn alt" href="/tectorra/">Όλοι οι σεισμοί ζωντανά</a>
<h2>Πόσο μακριά από κοντινές περιοχές</h2><ul class="list">{near_html}</ul>
{SAFETY_EL}
<h2>Τελευταίοι σεισμοί στην Ελλάδα</h2>{gr_list(recent[:15], q['id'])}
<p class="note" style="margin-top:18px"><a href="/seismos-tora/">Δες όλους τους σεισμούς τώρα →</a></p>
</main>
{FOOT_EL}
{mapjs(q['lat'], q['lon'], 7)}
</body></html>
"""

def gr_landing(recent):
    title = 'Σεισμός τώρα – Τελευταίοι σεισμοί στην Ελλάδα ζωντανά'
    desc = 'Σεισμός τώρα: οι τελευταίοι σεισμοί στην Ελλάδα σε πραγματικό χρόνο, με μέγεθος Ρίχτερ, ώρα, βάθος, χάρτη και απόσταση από κοντινές πόλεις.'
    url = f'{SITE}/seismos-tora/'
    gr = json.dumps(GR_BOX)
    return head('el', title, desc, url) + f"""<header class="top"><a href="/seismos-tora/">⚡ Tectorra</a><a class="go" href="/tectorra/">Ζωντανός χάρτης</a></header>
<main>
<h1>Σεισμός τώρα: τελευταίοι σεισμοί στην Ελλάδα</h1>
<p class="note" id="upd">Ενημερώνεται αυτόματα κάθε λεπτό. Ώρα Ελλάδας.</p>
<div id="live">{gr_list(recent[:60])}</div>
<p style="margin-top:20px"><a class="btn" href="/tectorra/">Άνοιξε τον ζωντανό χάρτη σεισμών</a></p>
{SAFETY_EL}
</main>
{FOOT_EL}
<script>
const B={gr},MC=m=>m<3?'#3fb6a8':m<4?'#9bd34a':m<5?'#ffd23f':m<6?'#ff9a2e':'#ff4b2b';
const AB={json.dumps(dict(ABROAD), ensure_ascii=False)},T={json.dumps([[n,a,b] for n,a,b in TOWNS], ensure_ascii=False)},D=['Β','ΒΑ','Α','ΝΑ','Ν','ΝΔ','Δ','ΒΔ'];
function near(la,lo){{let b=null;for(const[n,a,c]of T){{const p=Math.PI/180,x=Math.sin((la-a)*p/2)**2+Math.cos(a*p)*Math.cos(la*p)*Math.sin((lo-c)*p/2)**2,k=12742*Math.asin(Math.sqrt(x));if(!b||k<b[0]){{const y=Math.sin((lo-c)*p)*Math.cos(la*p),z=Math.cos(a*p)*Math.sin(la*p)-Math.sin(a*p)*Math.cos(la*p)*Math.cos((lo-c)*p);b=[k,n,D[Math.floor(((Math.atan2(y,z)*180/Math.PI+360)%360+22.5)/45)%8]]}}}}return b}}
async function load(){{try{{const s=new Date(Date.now()-3*864e5).toISOString().slice(0,19);
const r=await fetch(`https://www.seismicportal.eu/fdsnws/event/1/query?format=json&limit=60&orderby=time&minmag=2&starttime=${{s}}&minlat=${{B.minlat}}&maxlat=${{B.maxlat}}&minlon=${{B.minlon}}&maxlon=${{B.maxlon}}`);
const j=await r.json();const f=new Intl.DateTimeFormat('el-GR',{{timeZone:'Europe/Athens',day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit',hour12:false}});
document.getElementById('live').innerHTML='<ul class="list">'+j.features.map(e=>{{const p=e.properties,n=near(p.lat,p.lon),w0=n[0]>=3?`${{Math.round(n[0])}} χλμ. ${{n[2]}} από ${{n[1]}}`:`στην περιοχή ${{n[1]}}`,ab=n[0]>45?Object.keys(AB).find(k=>(p.flynn_region||'').toUpperCase().includes(k)):null,w=ab?`${{AB[ab]}} (${{w0}})`:w0,m=(+p.mag).toFixed(1);
const ago=Math.round((Date.now()-new Date(p.time))/6e4),a=ago<60?`πριν ${{ago}}′`:ago<1440?`πριν ${{Math.round(ago/60)}} ώρες`:'';
return `<li><span class="m" style="background:${{MC(+p.mag)}}">${{m.replace('.',',')}}</span><a href="/tectorra/">${{w}}<small>${{f.format(new Date(p.time))}} · βάθος ${{Math.round(p.depth)}} χλμ. ${{a?'· '+a:''}}</small></a></li>`}}).join('')+'</ul>';
document.getElementById('upd').textContent='Ζωντανά · τελευταία ενημέρωση '+new Date().toLocaleTimeString('el-GR',{{timeZone:'Europe/Athens'}})}}catch(e){{}}}}
load();setInterval(load,60000);
</script>
</body></html>
"""

# ---------------- English (world) ----------------
def en_place(q):
    return q['reg'].title() if q['reg'] else f"{q['lat']}, {q['lon']}"

def en_slug(q):
    d = utc(q)
    return f"{d:%Y-%m-%d-%H%M}-m{str(q['mag']).replace('.', '-')}-{slugify(q['reg'] or 'earthquake')}"

def en_date(q):
    d = utc(q)
    return f"{d.day} {MONTHS_EN[d.month-1]} {d.year}, {d:%H:%M} UTC"

def en_list(items, cur=None):
    li = []
    for q in items:
        if q['id'] == cur:
            continue
        li.append(f"<li><span class=\"m\" style=\"background:{magc(q['mag'])}\">{q['mag']:.1f}</span><a href=\"/tectorra/earthquakes/{q['slug']}/\">{html.escape(en_place(q))}<small>{en_date(q)} · depth {q['dep']} km</small></a></li>")
    return '<ul class="list">' + ''.join(li) + '</ul>'

FOOT_EN = """<footer>Data: <a href="https://www.emsc-csem.org/" rel="nofollow">EMSC</a>. Magnitudes and locations may be revised by seismologists.<br>
<a href="/tectorra/">Tectorra – live earthquake map</a> · <a href="/tectorra/earthquakes/">Latest strong earthquakes</a> · <a href="/">Halewood Systems</a></footer>"""

def en_page(q, recent):
    place = en_place(q)
    title = f"M{q['mag']:.1f} earthquake – {place} – {en_date(q)}"
    desc = f"A magnitude {q['mag']:.1f} earthquake struck {place} on {en_date(q)} at a depth of {q['dep']} km. Map, details and the latest strong earthquakes worldwide."
    url = f"{SITE}/tectorra/earthquakes/{q['slug']}/"
    ld = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle", "headline": title, "datePublished": q['t'], "dateModified": q['t'],
                     "inLanguage": "en", "image": [f"{SITE}/tectorra/og.png"], "author": {"@type": "Organization", "name": "Tectorra"},
                     "publisher": {"@type": "Organization", "name": "Halewood Systems", "logo": {"@type": "ImageObject", "url": f"{SITE}/tectorra/logo.svg"}}})
    return head('en', title + ' | Tectorra', desc, url, f'<script type="application/ld+json">{ld}</script>\n') + f"""<header class="top"><a href="/tectorra/earthquakes/">⚡ Tectorra</a><a class="go" href="/tectorra/">Live map</a></header>
<main>
<div class="hero"><span class="badge" style="background:{magc(q['mag'])}">{q['mag']:.1f}</span><div><div class="note">Earthquake</div><h1>M{q['mag']:.1f} earthquake – {html.escape(place)}</h1></div></div>
<div class="facts">
<div class="fact"><span>Time</span><b>{en_date(q)}</b></div>
<div class="fact"><span>Magnitude</span><b>{q['mag']:.1f} {html.escape(q['mt'])}</b></div>
<div class="fact"><span>Depth</span><b>{q['dep']} km</b></div>
<div class="fact"><span>Coordinates</span><b>{q['lat']}, {q['lon']}</b></div>
</div>
<div id="map"></div>
<a class="btn" href="https://www.seismicportal.eu/eventdetails.html?unid={html.escape(q['id'])}" rel="nofollow">Did you feel it? Report it</a><a class="btn alt" href="/tectorra/">All earthquakes live</a>
<h2>Latest strong earthquakes worldwide</h2>{en_list(recent[:15], q['id'])}
</main>
{FOOT_EN}
{mapjs(q['lat'], q['lon'], 5)}
</body></html>
"""

def en_landing(recent):
    title = 'Latest strong earthquakes today – worldwide (M5+) | Tectorra'
    desc = 'The latest strong earthquakes around the world (magnitude 5 and above) with time, depth, location and map. Updated automatically.'
    return head('en', title, desc, f'{SITE}/tectorra/earthquakes/') + f"""<header class="top"><a href="/tectorra/earthquakes/">⚡ Tectorra</a><a class="go" href="/tectorra/">Live map</a></header>
<main><h1>Latest strong earthquakes worldwide</h1><p class="note">Magnitude 5.0 and above. Updated automatically.</p>
{en_list(recent[:80])}
<p style="margin-top:20px"><a class="btn" href="/tectorra/">Open the live earthquake map</a></p></main>
{FOOT_EN}
</body></html>
"""

# ---------------- main ----------------
def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    start = (now - datetime.timedelta(days=int(os.environ.get('QUAKE_DAYS', '3')))).strftime('%Y-%m-%dT%H:%M:%S')
    gr = load('quakes-gr.json')
    wd = load('quakes-world.json')
    try:
        for f in fetch(dict(GR_BOX, minmag=GR_MIN, starttime=start, limit=1000, orderby='time')):
            q = norm(f)
            if q:
                q['slug'] = gr.get(q['id'], {}).get('slug') or gr_slug(q)
                gr[q['id']] = q
        for f in fetch(dict(minmag=WORLD_MIN, starttime=start, limit=500, orderby='time')):
            q = norm(f)
            if q:
                q['slug'] = wd.get(q['id'], {}).get('slug') or en_slug(q)
                wd[q['id']] = q
    except Exception as e:
        print('fetch failed:', e)
        if not gr and not wd:
            sys.exit(0)
    grl = sorted(gr.values(), key=lambda q: q['t'], reverse=True)
    wdl = sorted(wd.values(), key=lambda q: q['t'], reverse=True)
    fresh = now - datetime.timedelta(days=4)
    for q in grl:
        if utc(q) >= fresh or not os.path.exists(os.path.join(ROOT, 'seismos', q['slug'], 'index.html')):
            write(f"seismos/{q['slug']}/index.html", gr_page(q, grl))
    for q in wdl:
        if utc(q) >= fresh or not os.path.exists(os.path.join(ROOT, 'tectorra', 'earthquakes', q['slug'], 'index.html')):
            write(f"tectorra/earthquakes/{q['slug']}/index.html", en_page(q, wdl))
    write('seismos-tora/index.html', gr_landing(grl))
    write('tectorra/earthquakes/index.html', en_landing(wdl))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
          f'<url><loc>{SITE}/seismos-tora/</loc><changefreq>always</changefreq></url>',
          f'<url><loc>{SITE}/tectorra/earthquakes/</loc><changefreq>hourly</changefreq></url>']
    sm += [f"<url><loc>{SITE}/seismos/{q['slug']}/</loc><lastmod>{q['t'][:10]}</lastmod></url>" for q in grl[:45000]]
    sm += [f"<url><loc>{SITE}/tectorra/earthquakes/{q['slug']}/</loc><lastmod>{q['t'][:10]}</lastmod></url>" for q in wdl[:4000]]
    sm.append('</urlset>')
    write('sitemap-quakes.xml', '\n'.join(sm) + '\n')
    save('quakes-gr.json', gr)
    save('quakes-world.json', wd)
    print(f'greek: {len(grl)} pages, world: {len(wdl)} pages')

if __name__ == '__main__':
    main()
