"""Windrova social clips — builds one short vertical video + captions from live open data.
Run by .github/workflows/social.yml (4 times a day). Each run scores every candidate story from live data
(tropical cyclones, strong quakes, red/orange warnings, storm gusts, big waves, heavy rain, snow, heat/cold extremes,
hazards, global wind) and posts the most newsworthy one not used recently (history.json), so posts follow what is happening.
Writes assets/social/auto/<stamp>.mp4 and assets/social/auto/latest.json. Facts only from the data; no predictions.
"""
import re, os, sys, json, math, io, subprocess, datetime as dt, urllib.request, shutil, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'assets', 'social', 'test' if os.environ.get('TEST') else 'auto')
W, H = 1080, 1920
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
UA = {'User-Agent': 'WindrovaSocial/1.0 (+https://windrova.com)'}
NOW = dt.datetime.now(dt.timezone.utc)
SPEC = {}  # how to film the live Windrova map for this story (lat, lon, zoom, layer, overlays, header text)
def spec(**k): SPEC.clear(); SPEC.update(k)
TELL = {}  # the designed animated story (story.py): kind, var, place, question, answer, fact
def tell(**k): TELL.clear(); TELL.update(k)


def get(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
    return b if binary else json.loads(b.decode('utf8'))


def font(b, s): return ImageFont.truetype(FB if b else FR, s)


GEO = {}
def geo(name):
    if name not in GEO:
        p = f'/tmp/ne_{name}.json'
        if not os.path.exists(p):
            open(p, 'wb').write(get(f'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_{name}.geojson', True))
        GEO[name] = json.load(open(p))
    return GEO[name]


def n3(props):
    # Natural Earth gives France and Norway ISO_N3 = -99; fall back to ISO_N3_EH
    v = str(props.get('ISO_N3') or '')
    if not v.isdigit(): v = str(props.get('ISO_N3_EH') or '')
    return v.zfill(3)


WTYPE = {'coastalevent': 'Coastal event', 'snow-ice': 'Snow / ice', 'rain-flood': 'Rain flood', 'forest-fire': 'Forest fire',
         'high-temperature': 'High temperature', 'low-temperature': 'Low temperature', 'avalanches': 'Avalanches',
         'thunderstorm': 'Thunderstorm', 'flooding': 'Flooding', 'wind': 'Wind', 'fog': 'Fog', 'rain': 'Rain'}
def wtype(t):
    t = str(t or '').strip()
    k = t.lower()
    return WTYPE.get(k) or (k.replace('-', ' ').replace('_', ' ').capitalize() if k else 'Warning')


class Map:
    def __init__(self, bbox, w=W, h=1080):
        self.w, self.h = w, h
        lo0, la0, lo1, la1 = bbox
        # keep aspect: equirectangular with cos(lat) correction
        mid = math.radians((la0 + la1) / 2)
        need = (lo1 - lo0) * math.cos(mid) / (la1 - la0)
        if need > w / h:
            c = (la0 + la1) / 2; half = (lo1 - lo0) * math.cos(mid) * h / w / 2; la0, la1 = c - half, c + half
        else:
            c = (lo0 + lo1) / 2; half = (la1 - la0) * w / h / math.cos(mid) / 2; lo0, lo1 = c - half, c + half
        self.b = (lo0, max(-85, la0), lo1, min(85, la1))
        self.im = Image.new('RGB', (w, h), (10, 24, 42))
        self.d = ImageDraw.Draw(self.im)

    def xy(self, lon, lat):
        lo0, la0, lo1, la1 = self.b
        return ((lon - lo0) / (lo1 - lo0) * self.w, (la1 - lat) / (la1 - la0) * self.h)

    def polys(self, feat):
        g = feat['geometry']; cs = g['coordinates']
        rings = [cs[0]] if g['type'] == 'Polygon' else [p[0] for p in cs]
        for r in rings:
            yield [self.xy(x, y) for x, y in r]

    def land(self, fill=(52, 66, 82), outline=(110, 128, 150)):
        for f in geo('land')['features']:
            for p in self.polys(f):
                if len(p) > 2: self.d.polygon(p, fill=fill, outline=outline)

    def countries(self, colors):
        for f in geo('admin_0_countries')['features']:
            iso = n3(f['properties'])
            col = colors.get(iso)
            for p in self.polys(f):
                if len(p) > 2: self.d.polygon(p, fill=col or (34, 44, 56), outline=(80, 96, 116))

    def grid(self):
        lo0, la0, lo1, la1 = self.b
        for lon in range(-180, 181, 30):
            x, _ = self.xy(lon, 0); self.d.line([(x, 0), (x, self.h)], fill=(20, 38, 60))
        for lat in range(-60, 61, 30):
            _, y = self.xy(0, lat); self.d.line([(0, y), (self.w, y)], fill=(20, 38, 60))


def frame(mapimg, badge, title, sub, lines, foot, accent):
    c = Image.new('RGB', (W, H), (8, 12, 18))
    c.paste(mapimg.resize((W, H)).filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * .35)), (0, 0))
    c.paste(mapimg, (0, 330))
    d = ImageDraw.Draw(c)
    d.rectangle([0, 0, W, 330], fill=(8, 12, 18))
    f = font(1, 34); tw = d.textlength(badge, font=f)
    d.rounded_rectangle([60, 80, 60 + tw + 40, 138], radius=12, fill=accent); d.text((80, 88), badge, font=f, fill='white')
    tf = font(1, 70 if len(title) < 22 else 56); d.text((60, 140), title, font=tf, fill='white')
    d.text((60, 245), sub, font=font(0, 38), fill=(200, 210, 222))
    y = 330 + mapimg.height
    d.rectangle([0, y, W, H], fill=(8, 12, 18))
    y += 30
    for ln in lines[:5]:
        d.text((60, y), ln[:46], font=font(0, 36), fill=(225, 232, 240)); y += 52
    d.text((60, H - 190), 'windrova.com', font=font(1, 56), fill=(77, 163, 255))
    d.text((60, H - 115), foot, font=font(0, 26), fill=(130, 145, 160))
    return c


def sev_col(level):
    return {1: (59, 191, 90), 2: (242, 210, 48), 3: (242, 138, 30), 4: (229, 50, 45)}.get(level, (120, 120, 120))


# ---------------------------------------------------------------- topics
def quakes(eid=None):
    j = get('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson')
    fs = [f for f in j['features'] if f['properties']['mag'] is not None]
    big = sorted(fs, key=lambda f: -f['properties']['mag'])
    top = next((f for f in big if f['id'] == eid), big[0]); p = top['properties']; lon, lat, dep = top['geometry']['coordinates']
    m = Map((lon - 28, lat - 16, lon + 28, lat + 16)); m.grid(); m.land()
    for f in sorted(fs, key=lambda f: f['properties']['mag']):
        x, y = m.xy(*f['geometry']['coordinates'][:2]); r = 4 + max(0, f['properties']['mag'] - 2.5) * 6
        age = (NOW.timestamp() * 1000 - f['properties']['time']) / 3.6e6
        col = (255, 59, 59) if age < 3 else (255, 159, 26) if age < 12 else (255, 215, 106)
        m.d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=(0, 0, 0))
    x, y = m.xy(lon, lat)
    for rr in (34, 52): m.d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 90, 54), width=4)
    n45 = sum(1 for f in fs if f['properties']['mag'] >= 4.5)
    place = p['place'] or 'Unknown location'
    region = place.split(', ')[-1] if ', ' in place else place
    t = dt.datetime.fromtimestamp(p['time'] / 1000, dt.timezone.utc).strftime('%b %d, %H:%M UTC')
    lines = [f"M{f['properties']['mag']:.1f}  {f['properties']['place'][:38]}" for f in big[:5]]
    tell(kind='quake', half=12, lon=lon, lat=lat, q='Did you feel this earthquake?' if p['mag'] < 6.3 else 'Where was the strong earthquake?', a=f"M{p['mag']:.1f} · {region}", f=place, m=f"M{p['mag']:.1f}", src=f'USGS · {t}')
    spec(lat=lat, lon=lon, z=5, layer='wind', ov=['eq'], badge='EARTHQUAKE', title=f"M{p['mag']:.1f} · {region[:22]}", sub=f'{place[:44]}', facts=[f'Depth {dep:.0f} km · {t}', f'{n45} quakes M4.5+ worldwide in 24 h'], accent=(255, 90, 54), src='USGS')
    img = frame(m.im, 'EARTHQUAKE', f"M{p['mag']:.1f} · {region.upper()[:20]}", f"{place[:40]} · {dep:.0f} km deep", lines, f'Source: USGS · {t}', (255, 90, 54))
    tags = '#earthquake #' + ''.join(ch for ch in region.title() if ch.isalnum()) + ' #seismic'
    x_txt = f"🔴 M{p['mag']:.1f} earthquake — {place}, {dep:.0f} km deep (USGS, {t}).\n\n{n45} quakes of M4.5+ worldwide in the last 24 h. Follow them live:\nwindrova.com\n\n{tags}"
    ig = f"🔴 M{p['mag']:.1f} earthquake — {region}\n\n📍 {place}\n📏 Depth: {dep:.0f} km\n🕔 {t} (source: USGS)\n\nDid you feel it? Tell us where you were 👇\n\n{n45} earthquakes of magnitude 4.5+ were recorded worldwide in the last 24 hours. The strongest:\n" + '\n'.join('• ' + l for l in lines) + f"\n\nFollow earthquakes, wildfires, storms and wind live 👉 windrova.com (link in bio)\n\n{tags} #Windrova"
    return img, x_txt, ig, f"Earthquake M{p['mag']:.1f} {region}"


def warnings():
    j = get('https://windrova-api.thomaslipknot1.workers.dev/warnings')
    C = j.get('countries', {})
    cfeat = {n3(f['properties']): f['properties']['NAME'] for f in geo('admin_0_countries')['features']}
    cfeat.setdefault('250', 'France'); cfeat.setdefault('578', 'Norway')
    if not C: return None
    m = Map((-25, 34, 45, 71)); m.countries({k: sev_col(v['level']) for k, v in C.items()})
    items = []
    for k, v in C.items():
        for it in v['items'][:3]:
            if k not in cfeat: continue  # never print a bare country code
            items.append((it['level'], cfeat[k], wtype(it['type']), it['area']))
    items.sort(key=lambda x: -x[0])
    seen = set(); items = [it for it in items if not ((it[1], it[2]) in seen or seen.add((it[1], it[2])))]
    lvname = {2: 'Yellow', 3: 'Orange', 4: 'Red'}
    if not items: return None
    worst = items[0]
    lines = [f"{lvname.get(l, '')} · {c}: {ty}"[:46] for l, c, ty, a in items[:5]]
    n = len(C)
    lv = {k: v['level'] for k, v in C.items()}; COL = {2: (250, 212, 84), 3: (246, 146, 52), 4: (222, 52, 60)}
    paint = [(shape(f), COL[c]) for f in geo('admin_0_countries')['features'] for c in [lv.get(n3(f['properties']), lv.get({'France': '250', 'Norway': '578'}.get(f['properties'].get('NAME'))))] if c in COL]
    tell(kind='alert', lon=12, lat=52, half=27, wide=1.35, q='Is there a weather warning where you live?', a=f'{n} countries in Europe have one', f=f'Worst now: {worst[2].lower()} in {worst[1]} ({lvname.get(worst[0], "")})', paint=paint, leg=[(COL[2], 'Yellow'), (COL[3], 'Orange'), (COL[4], 'Red')], src='MeteoAlarm')
    spec(lat=50, lon=12, z=4, layer='wind', ov=['warn'], badge='WEATHER WARNINGS', title='Europe right now', sub=f'{n} countries with active warnings', facts=lines[:3], accent=sev_col(worst[0]), src='MeteoAlarm / EUMETNET')
    img = frame(m.im, 'WEATHER WARNINGS', 'Europe right now', f'{n} countries with active warnings', lines, 'Source: MeteoAlarm / EUMETNET', sev_col(worst[0]))
    x_txt = f"⚠️ Weather warnings are active in {n} European countries right now — worst: {lvname.get(worst[0], '')} for {worst[2].lower()} in {worst[1]}.\n\nSee every warning on the live map:\nwindrova.com\n\n#weather #Europe #weatherwarning"
    ig = f"⚠️ Weather warnings across Europe\n\n{n} countries have active warnings right now. The most severe:\n" + '\n'.join('• ' + l for l in lines) + "\n\nTap any country on the Windrova map to see each warning, the area and how long it lasts 👉 windrova.com (link in bio)\n\nSource: MeteoAlarm / EUMETNET\n\n#weather #Europe #weatherwarning #storm #wind #rain #Windrova"
    return img, x_txt, ig, 'Weather warnings Europe'


def hazards():
    g = get('https://www.gdacs.org/gdacsapi/api/events/geteventlist/EVENTS4APP')
    ev = []
    for f in g.get('features', []):
        p = f['properties']; lv = {'Red': 4, 'Orange': 3, 'Green': 1}.get(p.get('alertlevel'), 1)
        try: to = dt.datetime.fromisoformat(str(p.get('todate')).replace('Z', '+00:00'))
        except Exception: continue
        if to.tzinfo is None: to = to.replace(tzinfo=dt.timezone.utc)
        if (NOW - to).days > 3 or p.get('eventtype') == 'DR': continue
        ty = {'EQ': 'Earthquake', 'TC': 'Tropical cyclone', 'FL': 'Flood', 'VO': 'Volcano', 'WF': 'Wildfire', 'DR': 'Drought'}.get(p.get('eventtype'), p.get('eventtype'))
        lo, la = f['geometry']['coordinates'][:2]
        nm = (p.get('name') or p.get('country') or '').replace('Earthquake in ', '').replace('Earthquake ', '')
        ev.append((lv, ty, nm[:40], lo, la))
    try:
        e = get('https://eonet.gsfc.nasa.gov/api/v3/events?status=open&days=7')
        for x in e['events']:
            gg = x['geometry'][-1]
            if gg['type'] != 'Point': continue
            c = (x['categories'][0] or {}).get('title', '')
            if c in ('Wildfires', 'Severe Storms', 'Volcanoes') and 'prescribed' not in x['title'].lower():
                ev.append((2, c.rstrip('s') if c != 'Severe Storms' else 'Severe storm', x['title'][:40], gg['coordinates'][0], gg['coordinates'][1]))
    except Exception:
        pass
    if not ev: return None
    m = Map((-180, -60, 180, 75), h=760); m.grid(); m.land()
    for lv, ty, nm, lo, la in sorted(ev, key=lambda z: z[0]):
        x, y = m.xy(lo, la); r = 6 + lv * 3
        m.d.ellipse([x - r, y - r, x + r, y + r], fill=sev_col(lv if lv > 1 else 2), outline=(0, 0, 0))
    ev.sort(key=lambda z: -z[0])
    lines = [f"{ty}: {nm}"[:46] for lv, ty, nm, lo, la in ev[:5]]
    top, spots = ev[0], []
    for e in sorted(ev, key=lambda e: [q[1] for q in ev[:ev.index(e)]].count(e[1])):   # one of each kind first
        if len(spots) < 5 and abs((e[3] - top[3] + 180) % 360 - 180) < 58 and abs(e[4] - top[4]) < 42 and all(abs(e[3] - q[0]) > 38 or abs(e[4] - q[1]) > 15 for q in spots): spots.append((e[3], e[4], e[1]))
    tell(kind='world', lon=top[3], lat=max(-35, min(45, top[4])), half=62, wide=1.2, q='What is our planet doing right now?', a=f'{len(ev)} active events worldwide', f='Storms, floods, wildfires, quakes and volcanoes', marks=spots, src='GDACS · NASA EONET')
    spec(lat=15, lon=10, z=2, layer='wind', ov=['eq', 'fire', 'tc', 'vol'], badge='ACTIVE HAZARDS', title='Around the world now', sub=f'{len(ev)} storms, fires, quakes, volcanoes', facts=lines[:3], accent=(229, 50, 45), src='GDACS · NASA EONET')
    img = frame(m.im, 'ACTIVE HAZARDS', 'Around the world now', f'{len(ev)} active events · storms, fires, floods', lines, 'Sources: GDACS (EU/UN) · NASA EONET', (229, 50, 45))
    x_txt = f"🌍 {len(ev)} natural hazards are active around the world right now — including {lines[0]}.\n\nEarthquakes, wildfires, storms and volcanoes on one live map:\nwindrova.com\n\n#naturaldisaster #weather #wildfire"
    ig = "🌍 Active natural hazards worldwide\n\n" + '\n'.join('• ' + l for l in lines) + f"\n\n{len(ev)} events tracked right now by GDACS and NASA EONET.\n\nFollow them live on Windrova 👉 windrova.com (link in bio)\n\n#naturaldisaster #hurricane #wildfire #flood #volcano #weather #Windrova"
    return img, x_txt, ig, 'Active hazards worldwide'


def wind():
    b0, meta = data()
    steps = meta['steps']; rt = meta['runTime']
    s = min(steps, key=lambda k: abs(rt + k * 3600 - NOW.timestamp()))
    base = b0 + meta['path']
    U = Image.open(io.BytesIO(get(f'{base}u_{s:03d}.png', True))).convert('L')
    V = Image.open(io.BytesIO(get(f'{base}v_{s:03d}.png', True))).convert('L')
    lo, hi = meta['ranges']['u']
    nx, ny = U.size
    up, vp = U.load(), V.load()
    spd = [[0] * nx for _ in range(ny)]
    best = (0, 0, 0)
    for j in range(ny):
        for i in range(nx):
            u = lo + up[i, j] / 255 * (hi - lo); v = lo + vp[i, j] / 255 * (hi - lo)
            sp = math.hypot(u, v) * 3.6; spd[j][i] = sp
            if sp > best[0] and abs(90 - j * 0.5) < 70: best = (sp, i, j)
    stops = [(0, (40, 52, 120)), (20, (46, 120, 190)), (40, (60, 170, 150)), (60, (200, 200, 70)), (80, (230, 130, 50)), (100, (220, 60, 70)), (130, (190, 50, 160))]
    def col(v):
        for k in range(len(stops) - 1):
            a, b = stops[k], stops[k + 1]
            if v <= b[0]:
                t = (v - a[0]) / (b[0] - a[0]); return tuple(int(a[1][c] + (b[1][c] - a[1][c]) * t) for c in range(3))
        return stops[-1][1]
    raw = Image.new('RGB', (nx, ny)); px = raw.load()
    for j in range(ny):
        for i in range(nx):
            px[(i + nx // 2) % nx, j] = col(spd[j][i])  # shift 0..360 to -180..180
    m = Map((-180, -70, 180, 75), h=760)
    lo0, la0, lo1, la1 = m.b
    crop = raw.crop((int((lo0 + 180) * 2), int((90 - la1) * 2), int((lo1 + 180) * 2), int((90 - la0) * 2))).resize((m.w, m.h), Image.BILINEAR)
    m.im.paste(crop, (0, 0)); m.d = ImageDraw.Draw(m.im)
    for f in geo('land')['features']:
        for p in m.polys(f):
            if len(p) > 2: m.d.line(p + [p[0]], fill=(230, 235, 240), width=1)
    sp, i, j = best; blon = i * 0.5 if i * 0.5 <= 180 else i * 0.5 - 360; blat = 90 - j * 0.5
    x, y = m.xy(blon, blat); m.d.ellipse([x - 26, y - 26, x + 26, y + 26], outline='white', width=4)
    when = dt.datetime.fromtimestamp(rt + s * 3600, dt.timezone.utc).strftime('%b %d, %H:%M UTC')
    ns = 'N' if blat >= 0 else 'S'; ew = 'E' if blon >= 0 else 'W'
    pos = f"{abs(blat):.1f}°{ns} {abs(blon):.1f}°{ew}"
    lines = [f"Strongest wind: {sp:.0f} km/h", f"at {pos}", f"Forecast time: {when}", 'Model: NOAA GFS 0.5°', 'Also on Windrova: ECMWF · ICON · GEM']
    tell(kind='storm', var='g', mul=3.6, half=26, lon=blon, lat=blat, q='Where is the windiest place on Earth?', a=place(blon, blat)[0] and f'Near {place(blon, blat)[0]}' or 'Far out at sea', f=f'Steady wind of {sp:.0f} km/h ({sp / 1.609:.0f} mph) right now', m=f'{sp:.0f} km/h')
    spec(lat=blat, lon=blon, z=3, layer='wind', ov=[], badge='WIND', title=f'{sp:.0f} km/h winds', sub=f'Strongest surface wind now · {pos}', facts=[f'Forecast time: {when}', 'Model: NOAA GFS'], accent=(77, 163, 255), src='NOAA GFS')
    img = frame(m.im, 'WIND', 'The planet’s winds now', 'Live global wind speed', lines, 'Data: NOAA GFS · map: Windrova', (77, 163, 255))
    x_txt = f"💨 The strongest surface wind on the planet right now: about {sp:.0f} km/h at {pos} (NOAA GFS, {when}).\n\nWatch the winds move live:\nwindrova.com\n\n#wind #weather #storm"
    ig = f"💨 The planet’s winds right now\n\nThe strongest surface wind in the latest forecast is about {sp:.0f} km/h at {pos} ({when}).\n\nWind, gusts, rain, snow, waves and storms — 4 forecast models on one live map 👉 windrova.com (link in bio)\n\n#wind #weather #storm #weatherforecast #meteorology #Windrova"
    return img, x_txt, ig, 'Global wind now'



# ---------------------------------------------------------------- forecast grids (Windrova GFS 0.5°)
import numpy as np
DATA = None
def data():
    global DATA
    if DATA is None:
        for base in ('https://windrova.com/', 'https://raw.githubusercontent.com/TpGrC/gustline/gh-pages/'):
            try:
                meta = get(base + 'data/latest.json'); DATA = (base, meta); break
            except Exception as e:
                print('data index failed', base, e)
    return DATA

def field(var, dh=0, at=None):
    base, meta = data()
    rt = meta['runTime']; s = min(meta['steps'], key=lambda k: abs(rt + k * 3600 - (at or NOW.timestamp() + dh * 3600)))
    q = np.asarray(Image.open(io.BytesIO(get(f"{base}{meta['path']}{var}_{s:03d}.png", True))).convert('L'), dtype=np.float32)
    if var == 'r': a = (q / 255 * 8) ** 2
    elif var == 'n': a = (q / 255 * 2) ** 2
    elif var in ('w', 'wp', 'wd'):
        lo, hi = meta['ranges'][var]; a = np.where(q == 0, np.nan, (q - 1) / 254 * hi)
    else:
        lo, hi = meta['ranges'][var]; a = lo + q / 255 * (hi - lo)
    when = dt.datetime.fromtimestamp(rt + s * 3600, dt.timezone.utc).strftime('%b %d, %H:%M UTC')
    return a, when

def lonlat(i, j):
    lon = i * 0.5; lon = lon - 360 if lon > 180 else lon
    return lon, 90 - j * 0.5

LANDMASK = None
def landmask():
    global LANDMASK
    if LANDMASK is None:
        im = Image.new('L', (720, 361), 0); d = ImageDraw.Draw(im)
        for f in geo('land')['features']:
            g = f['geometry']; rings = [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]
            for r in rings:
                for shift in (0, 360):
                    d.polygon([(((x + 360) % 360 if shift == 0 else x + 360) * 2, (90 - y) * 2) for x, y in r], fill=1)
        LANDMASK = np.asarray(im, dtype=bool)
    return LANDMASK

def inpoly(x, y, ring):
    c = False; n = len(ring)
    for k in range(n):
        x1, y1 = ring[k]; x2, y2 = ring[k - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: c = not c
    return c

SHORT = {'United States of America': 'USA', 'Russian Federation': 'Russia', 'United Kingdom': 'UK'}
def place(lon, lat):
    nm, inside = place0(lon, lat)
    if not nm: return nm, inside
    short = SHORT.get(nm, nm)
    try:  # add the state/province for big countries (Alaska, USA · Queensland, Australia ...)
        for f in geo('admin_1_states_provinces')['features']:
            p = f['properties']; g = f['geometry']
            if (p.get('admin') or '') != nm: continue
            rings = [g['coordinates'][0]] if g['type'] == 'Polygon' else [q[0] for q in g['coordinates']]
            for r in rings:
                xs = [x for x, y in r]; ys = [y for x, y in r]
                if min(xs) - 6 <= lon <= max(xs) + 6 and min(ys) - 6 <= lat <= max(ys) + 6:
                    return f"{p.get('name')}, {short}", inside
    except Exception as e:
        print('admin1 failed', e)
    return short, inside

def place0(lon, lat):
    """Country name for a point: inside a country, or 'off <country>' within ~700 km, else None (open ocean)."""
    best = (1e9, None)
    for f in geo('admin_0_countries')['features']:
        p = f['properties']; g = f['geometry']; nm = p.get('NAME') or p.get('ADMIN')
        rings = [g['coordinates'][0]] if g['type'] == 'Polygon' else [q[0] for q in g['coordinates']]
        for r in rings:
            if inpoly(lon, lat, r): return nm, True
        lx, ly = p.get('LABEL_X') or 0, p.get('LABEL_Y') or 0
        for r in rings:
            for x, y in r[::max(1, len(r) // 60)]:
                dkm = math.hypot((x - lon) * math.cos(math.radians(lat)), y - lat) * 111
                if dkm < best[0]: best = (dkm, nm)
    return (best[1], False) if best[0] < 700 else (None, False)

# ---------- hashtags: event + place + topic + evergreen, sized per network ----------
TOPIC_TAGS = {
    'cyclone': ['#hurricane', '#typhoon', '#tropicalstorm', '#stormtracker', '#hurricaneseason', '#weathernews'],
    'eq': ['#earthquake', '#breakingnews', '#seismic', '#quake', '#earthquakealert'],
    'FL': ['#flood', '#flooding', '#heavyrain', '#floodwarning', '#weathernews'],
    'WF': ['#wildfire', '#fire', '#bushfire', '#smoke', '#firewatch'],
    'VO': ['#volcano', '#eruption', '#volcanoeruption', '#breakingnews'],
    'DR': ['#drought', '#heatwave', '#climate'],
    'disaster': ['#naturaldisaster', '#breakingnews', '#weathernews'],
    'warnings': ['#weatherwarning', '#weatheralert', '#Europe', '#storm', '#severeweather'],
    'us': ['#weatheralert', '#severeweather', '#NWS', '#wxtwitter', '#storm'],
    'storm': ['#windstorm', '#storm', '#galeforce', '#wind', '#severeweather'],
    'waves': ['#bigwaves', '#surf', '#swell', '#oceanstorm', '#surfforecast'],
    'rain': ['#heavyrain', '#flood', '#rainfall', '#storm', '#severeweather'],
    'snow': ['#snow', '#snowfall', '#winter', '#ski', '#snowstorm'],
    'space': ['#satellite', '#fromspace', '#earthfromspace', '#clouds', '#nasa', '#space'],
    'temp': ['#temperature', '#heatwave', '#coldwave', '#extremeweather'],
    'hazards': ['#naturaldisaster', '#earthquake', '#wildfire', '#volcano', '#hurricane'],
    'wind': ['#wind', '#windmap', '#storm', '#meteorology'],
    'giveaway': ['#giveaway', '#giveawayalert', '#win', '#contest'],
}
LOCAL_QUAKE = {'#Japan': ['#地震'], '#Turkey': ['#deprem'], '#Türkiye': ['#deprem'], '#Indonesia': ['#gempa'], '#Philippines': ['#lindol'],
               '#Mexico': ['#sismo', '#temblor'], '#Chile': ['#sismo', '#temblor'], '#Peru': ['#sismo', '#temblor'], '#Colombia': ['#sismo'],
               '#Ecuador': ['#sismo'], '#Greece': ['#σεισμός'], '#Italy': ['#terremoto'], '#Taiwan': ['#地震'], '#Iran': ['#زلزله']}
EVERGREEN = ['#weather', '#weatherforecast', '#weathermap', '#Windrova']


def retag(text, key, topic, platform):
    body = re.sub(r'(\s*#[^\s#]+)+\s*$', '', text).rstrip()
    old = re.findall(r'#[^\s#]+', text[len(body):])
    kind = key.split('-')[0] if key.startswith(('eq-', 'gd-')) else topic
    if key.startswith('gd-'):
        kind = key.split('-')[1] if len(key.split('-')) > 1 else 'disaster'
    if key.startswith('eq-'): kind = 'eq'
    place = [t for t in old if t.lower() not in {x.lower() for v in TOPIC_TAGS.values() for x in v} and t.lower() not in {e.lower() for e in EVERGREEN}
             and t.lower() not in ('#disaster', '#naturaldisaster', '#breakingnews', '#rain', '#wind', '#weatheralert', '#geology', '#earthscience', '#livemap', '#seismic')]
    tt = TOPIC_TAGS.get(kind, []) + (TOPIC_TAGS['disaster'] if key.startswith('gd-') else [])
    extra = []
    if kind == 'eq':
        for pl in place:
            extra += LOCAL_QUAKE.get(pl, [])
            extra.append(pl + 'Earthquake')
    if kind in ('FL', 'WF') and place:
        extra.append(place[0] + ('Floods' if kind == 'FL' else 'Fires'))
    if kind == 'cyclone' and place:
        extra.append('#Storm' + place[0][1:])
    allt, seen = [], set()
    for t in place[:3] + extra + tt + EVERGREEN:
        if t.lower() not in seen:
            seen.add(t.lower()); allt.append(t)
    if platform == 'x':
        pick = (place[:1] + extra[:1] + tt[:2])[:3]
        out = body + '\n\n' + ' '.join(dict.fromkeys(pick))
        while len(out) > 280 and pick:
            pick = pick[:-1]; out = body + ('\n\n' + ' '.join(pick) if pick else '')
        return out
    if platform == 'tiktok':
        pick = place[:2] + extra[:1] + tt[:2] + ['#weathertok', '#Windrova']
        return body + '\n\n' + ' '.join(dict.fromkeys(pick))
    return body + '\n\n' + ' '.join(allt[:14])


def tag(s):
    """'British Columbia, Canada' -> '#BritishColumbia #Canada'"""
    parts = [''.join(ch for ch in q.title() if ch.isalnum()) for q in re.sub(r'\(.*?\)', '', str(s)).split(',')]
    return ' '.join('#' + q for q in parts if q)

def shape(f):
    g = f['geometry']; return [g['coordinates'][0]] if g['type'] == 'Polygon' else [q[0] for q in g['coordinates']]

def ramp(stops):
    def col(v):
        if v != v: return (12, 26, 44)
        for k in range(len(stops) - 1):
            a, b = stops[k], stops[k + 1]
            if v <= b[0]:
                t = max(0, (v - a[0]) / (b[0] - a[0])); return tuple(int(a[1][c] + (b[1][c] - a[1][c]) * t) for c in range(3))
        return stops[-1][1]
    return col

def field_map(a, bbox, col, h=1080, mark=None):
    m = Map(bbox, h=h); lo0, la0, lo1, la1 = m.b
    ny, nx = a.shape
    xs = np.linspace(lo0, lo1, m.w // 3); ys = np.linspace(la1, la0, m.h // 3)
    ii = (((xs % 360) * 2).round().astype(int)) % nx; jj = np.clip(((90 - ys) * 2).round().astype(int), 0, ny - 1)
    sub = a[np.ix_(jj, ii)]
    lut = {}
    small = Image.new('RGB', (len(xs), len(ys))); px = small.load()
    for y in range(len(ys)):
        for x in range(len(xs)):
            v = sub[y, x]; k = None if v != v else round(float(v), 1)
            if k not in lut: lut[k] = col(float('nan') if k is None else k)
            px[x, y] = lut[k]
    m.im.paste(small.resize((m.w, m.h), Image.BILINEAR), (0, 0)); m.d = ImageDraw.Draw(m.im)
    for f in geo('admin_0_countries')['features']:
        for p in m.polys(f):
            if len(p) > 2: m.d.line(p + [p[0]], fill=(235, 240, 245), width=2)
    if mark:
        x, y = m.xy(*mark)
        for rr in (30, 46): m.d.ellipse([x - rr, y - rr, x + rr, y + rr], outline='white', width=4)
    return m.im

GUST = ramp([(0, (40, 52, 120)), (30, (46, 120, 190)), (60, (60, 170, 150)), (90, (200, 200, 70)), (110, (230, 130, 50)), (130, (220, 60, 70)), (170, (190, 50, 160))])
WAVE = ramp([(0, (20, 40, 90)), (2, (30, 90, 170)), (4, (40, 160, 190)), (6, (90, 200, 120)), (8, (230, 200, 60)), (10, (235, 120, 40)), (13, (210, 40, 70))])
RAIN = ramp([(0, (22, 30, 44)), (0.5, (40, 80, 140)), (2, (40, 140, 200)), (5, (70, 200, 120)), (10, (240, 210, 60)), (20, (240, 110, 40)), (40, (200, 40, 120))])
TEMP = ramp([(-45, (120, 60, 160)), (-25, (60, 80, 200)), (-10, (70, 150, 220)), (0, (150, 210, 230)), (10, (120, 200, 120)), (22, (240, 210, 80)), (32, (240, 120, 40)), (45, (180, 30, 50))])
SNOW = ramp([(0, (30, 40, 56)), (0.02, (90, 110, 140)), (0.2, (160, 190, 220)), (0.6, (220, 235, 250)), (1.5, (255, 255, 255))])

def region_box(lon, lat, half=22):
    return (lon - half, lat - half * 0.62, lon + half, lat + half * 0.62)

def hotspot(a, mask, latmax=65):
    b = np.where(mask, a, -1e9)
    lat = 90 - np.arange(a.shape[0]) * 0.5
    b[np.abs(lat) > latmax, :] = -1e9
    j, i = np.unravel_index(np.nanargmax(np.nan_to_num(b, nan=-1e9)), b.shape)
    return float(a[j, i]), i, j

def near_land(dist_cells=4):
    m = landmask(); r = m.copy()
    for di in range(-dist_cells, dist_cells + 1):
        for dj in range(-dist_cells, dist_cells + 1):
            r |= np.roll(np.roll(m, di, 1), dj, 0)
    return r

def region(lon, lat):
    if abs(lat) < 35 and (lon < -120 or lon > 160): return 'pacific'
    if -35 <= lat <= 72 and -25 <= lon <= 45: return 'africa' if lat < 35 else 'europe'
    if lon < -30: return 'namerica' if lat > 15 else 'samerica'
    if lat < -10 and lon > 110: return 'oceania'
    if lon > 45 or (lat > 35 and lon > 25): return 'asia'
    return 'africa'

GD = {'FL': ('FLOOD', '🌊', 'Flooding', 'rain', [], (40, 140, 200), '#flood #flooding'),
      'VO': ('VOLCANO', '🌋', 'Volcanic activity', 'wind', ['vol'], (229, 80, 40), '#volcano #eruption'),
      'WF': ('WILDFIRE', '🔥', 'Wildfire', 'wind', ['fire'], (240, 110, 30), '#wildfire #fire'),
      'DR': ('DROUGHT', '☀️', 'Drought', 'temp', [], (220, 160, 40), '#drought #heat')}
def c_disasters():
    """Worldwide disasters from GDACS (EU/UN): floods, volcanoes, wildfires, droughts with an alert level."""
    out = []
    g = get('https://www.gdacs.org/gdacsapi/api/events/geteventlist/EVENTS4APP')
    for f in g.get('features', []):
        p = f['properties']; ty = p.get('eventtype')
        if ty not in GD: continue
        try: to = dt.datetime.fromisoformat(str(p.get('todate')).replace('Z', '+00:00'))
        except Exception: continue
        if to.tzinfo is None: to = to.replace(tzinfo=dt.timezone.utc)
        age = (NOW - to).total_seconds() / 3600
        if age > 72: continue
        lv = p.get('alertlevel', 'Green'); lon, lat = f['geometry']['coordinates'][:2]
        ctry = (p.get('country') or '').split(',')[0].strip() or (place(lon, lat)[0] or 'remote area')
        sc = {'Red': 95, 'Orange': 82}.get(lv, 30 if ty in ('FL', 'VO') else 12) - min(20, age / 4) - (25 if ty == 'DR' else 0)
        badge, emo, word, layer, ov, acc, tg0 = GD[ty]
        sev = ((p.get('severitydata') or {}).get('severitytext') or '').strip()
        if re.search(r'(?i)\bmagnitude\s*0(\.0+)?\b', sev) or re.fullmatch(r'[\W\d.]*', sev or ''): sev = ''
        mha = re.search(r'forest\s?fire in ([\d.]+) ha', sev)
        if mha: sev = f'Burning area: about {float(mha[1]):,.0f} hectares'
        def build(p=p, lon=lon, lat=lat, ctry=ctry, lv=lv, badge=badge, emo=emo, word=word, layer=layer, ov=ov, acc=acc, tg0=tg0, sev=sev, ty0=ty):
            title = f"{word} in {'the ' if ctry in ('United States', 'Philippines', 'Netherlands', 'United Kingdom', 'Dominican Republic', 'Bahamas', 'Maldives') else ''}{ctry}"
            facts = [f'GDACS alert level: {lv}'] + ([sev[:44]] if sev else []) + ['Live weather on the map']
            seen = False
            if ty0 in ('WF', 'VO'):   # fires and volcanoes: show the real place from space when the sky allows it
                try: seen = shot(title, lon, lat, 3, f'Alert level: {lv}' if lv != 'Green' else f'{word} reported now', sev if 0 < len(sev) < 60 else 'The real place, seen by satellite', m=word)
                except Exception as e: print('no satellite picture', e)
            if not seen: tell(kind={'rain': 'rain', 'temp': 'temp'}.get(layer, 'storm'), var={'rain': 'r', 'temp': 't'}.get(layer, 'g'), mul=1 if layer in ('rain', 'temp') else 3.6, lon=lon, lat=lat, q=title, a=f'Alert level: {lv}' if lv != 'Green' else f'{word} reported now', f=sev if 0 < len(sev) < 60 else 'The map shows ' + {'rain': 'the rain', 'temp': 'the temperature'}.get(layer, 'the wind') + ' there, hour by hour', m=word, src='GDACS · NOAA forecast')
            spec(lat=lat, lon=lon, z=5, layer=layer, ov=ov, badge=badge, title=(ctry if len(title) > 24 else title)[:24], sub=f'{word} · GDACS alert {lv}'[:44], facts=facts, accent=acc, src='GDACS (EU/UN) · NOAA GFS')
            a, when = field('r' if layer == 'rain' else 't' if layer == 'temp' else 'g')
            img0 = field_map(a, region_box(lon, lat, 14), RAIN if layer == 'rain' else TEMP if layer == 'temp' else GUST, mark=(lon, lat))
            img = frame(img0, badge, title[:22], f'GDACS alert {lv}', facts, 'Sources: GDACS (EU/UN) · NOAA GFS', acc)
            tg = f"{tg0} {tag(ctry)}"
            x = f"{emo} {title} — GDACS alert level {lv}." + (f" {sev}." if sev and len(sev) < 90 else '') + f"\n\nFollow the weather there live:\nwindrova.com\n\n{tg}"
            ig = f"{emo} {title}\n\n⚠️ GDACS alert level: {lv}" + (f"\n📊 {sev}" if sev else '') + f"\n\nCheck the live weather around the area: rain, wind and what comes next.\n\nFollow it live 👉 windrova.com (link in bio)\n\nSource: GDACS (European Commission / United Nations)\n\n{tg} #disaster #naturaldisaster #breakingnews #weather #Windrova"
            return img, x, ig, title
        out.append((sc, f"gd-{ty}-{p.get('eventid')}", 'disaster', build, region(lon, lat)))
    return out

# ---------------------------------------------------------------- story candidates (score, key, topic, builder, region)
def c_cyclones():
    out = []
    g = get('https://www.gdacs.org/gdacsapi/api/events/geteventlist/EVENTS4APP')
    for f in g.get('features', []):
        p = f['properties']
        if p.get('eventtype') != 'TC': continue
        try: to = dt.datetime.fromisoformat(str(p.get('todate')).replace('Z', '+00:00'))
        except Exception: continue
        if to.tzinfo is None: to = to.replace(tzinfo=dt.timezone.utc)
        if (NOW - to).total_seconds() > 36 * 3600: continue
        lv = p.get('alertlevel', 'Green'); lon, lat = f['geometry']['coordinates'][:2]
        nm = re.sub(r'-\d+$', '', (p.get('eventname') or p.get('name') or 'Tropical cyclone').strip()).title()
        sc = {'Red': 95, 'Orange': 85}.get(lv, 70)
        def build(p=p, lon=lon, lat=lat, nm=nm, lv=lv):
            a, when = field('g'); a = a * 3.6
            img0 = field_map(a, region_box(lon, lat, 18), GUST, mark=(lon, lat))
            ctry = p.get('country') or (place(lon, lat)[0] or 'open ocean')
            title = f'{nm.upper()[:22]}'
            lines = [f'GDACS alert level: {lv}', f'Near: {ctry}'[:46], f'Position: {abs(lat):.1f}°{"N" if lat >= 0 else "S"} {abs(lon):.1f}°{"E" if lon >= 0 else "W"}', f'Map: wind gusts, {when}', 'Live track and wind on windrova.com']
            tell(kind='cyclone', var='g', mul=3.6, lon=lon, lat=lat, q=f'Where is {nm} now?', a=f'Near {ctry}' if ctry else 'Out at sea', f=f'Tropical cyclone · GDACS alert: {lv}', m=nm)
            spec(lat=lat, lon=lon, z=4, layer='gust', ov=['tc'], badge='TROPICAL CYCLONE', title=nm[:24], sub=f'Near {ctry} · GDACS {lv}'[:44], facts=[f'Map: wind gusts · {when}'], accent=(229, 50, 45), src='GDACS · NOAA GFS')
            img = frame(img0, 'TROPICAL CYCLONE', title, f'Gusts around the storm · {when}', lines, 'Sources: GDACS (EU/UN) · NOAA GFS', (229, 50, 45))
            tg = f"#{''.join(ch for ch in nm.title() if ch.isalnum())} #tropicalcyclone #hurricane"
            x = f"🌀 {nm} is active near {ctry} — GDACS alert level {lv}.\n\nFollow its winds and rain live:\nwindrova.com\n\n{tg}"
            ig = f"🌀 {nm} — tropical cyclone near {ctry}\n\n📍 {abs(lat):.1f}°{'N' if lat >= 0 else 'S'}, {abs(lon):.1f}°{'E' if lon >= 0 else 'W'}\n⚠️ GDACS alert level: {lv}\n🗺️ The map shows forecast wind gusts around the storm ({when}).\n\nTrack it live with wind, gusts, rain and waves 👉 windrova.com (link in bio)\n\nSources: GDACS (EU/UN), NOAA GFS\n\n{tg} {tag(ctry)} #storm #weather #Windrova"
            return img, x, ig, f'Tropical cyclone {nm}'
        out.append((sc, f"tc-{p.get('eventid')}", 'cyclone', build, region(lon, lat)))
    return out

def c_quakes():
    j = get('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson')
    fs = [f for f in j['features'] if f['properties']['mag'] is not None]
    if not fs: return []
    out = []
    top = max(fs, key=lambda f: f['properties']['mag'])
    for f in fs:   # the strongest one, and every quake that many people really felt (USGS 'Did you feel it?' reports)
        q = f['properties']; mg = q['mag']; felt = q.get('felt') or 0
        if f is not top and mg < 5.8 and felt < 150: continue
        sc = max(45 + (mg - 5.5) * 30 if mg >= 5.5 else 15, min(85, 40 + 15 * math.log10(felt / 100)) if felt >= 150 else 0)
        c = f['geometry']['coordinates']; reg = region(c[0], c[1])
        out.append((sc + (8 if reg != 'europe' else 0), 'eq-' + f['id'], 'quake', lambda eid=f['id']: quakes(eid), reg))
    return out

def c_warnings():
    j = get('https://windrova-api.thomaslipknot1.workers.dev/warnings')
    C = j.get('countries', {})
    if not C: return []
    worst = max(v['level'] for v in C.values())
    reds = sorted(k for k, v in C.items() if v['level'] >= 4)
    sc = {4: 36, 3: 18}.get(worst, 8)   # routine European warnings are rarely the biggest story
    return [(sc, f"warn-{NOW:%Y%m%d}-{'-'.join(reds) or worst}", 'warnings', warnings, 'europe')]

def c_storm():
    a, when = field('g'); a = a * 3.6
    sp, i, j = hotspot(a, near_land(3), 62)
    lon, lat = lonlat(i, j); ctry, inside = place(lon, lat)
    if not ctry or sp < 100: return []   # only real storms
    def build():
        img0 = field_map(a, region_box(lon, lat, 20), GUST, mark=(lon, lat))
        where = ctry if inside else f'off {ctry}'
        lines = [f'Strongest gusts: about {sp:.0f} km/h', f'Where: {where}'[:46], f'Forecast time: {when}', 'Model: NOAA GFS 0.5°', 'Compare ECMWF · ICON · GEM on Windrova']
        tell(kind='storm', var='g', mul=3.6, lon=lon, lat=lat, q='Where is the wind strongest right now?', a=where[0].upper() + where[1:], f=f'Gusts up to {sp:.0f} km/h ({sp / 1.609:.0f} mph)', m=f'{sp:.0f} km/h')
        spec(lat=lat, lon=lon, z=5, layer='gust', ov=[], badge='STORM WINDS', title=f'Gusts {sp:.0f} km/h', sub=where[:44], facts=[f'Strongest near land on Earth', f'{when} · NOAA GFS'], accent=(230, 130, 50), src='NOAA GFS')
        img = frame(img0, 'STORM WINDS', f'Gusts {sp:.0f} km/h', f'{where} · {when}'[:44], lines, 'Data: NOAA GFS · map: Windrova', (230, 130, 50))
        tg = f"#wind #storm {tag(ctry)}"
        x = f"💨 Wind gusts of about {sp:.0f} km/h {'in' if inside else 'off'} {ctry} right now — the strongest near land on the planet (NOAA GFS, {when}).\n\nSee it live:\nwindrova.com\n\n{tg}"
        ig = f"💨 Storm-force gusts {'in' if inside else 'off'} {ctry}\n\nThe strongest gusts near land anywhere on Earth right now: about {sp:.0f} km/h ({when}, NOAA GFS).\n\nThe map shows forecast gusts across the region. Zoom in on your own town 👉 windrova.com (link in bio)\n\n{tg} #weather #windstorm #weatherforecast #Windrova"
        return img, x, ig, f'Storm gusts {ctry}'
    return [(min(80, sp * 0.6), f'storm-{ctry}-{NOW:%Y%m%d}', 'storm', build, region(lon, lat))]

def c_waves():
    a, when = field('w')
    sea_near = near_land(5) & ~landmask()
    hs, i, j = hotspot(np.nan_to_num(a, nan=-1), sea_near, 65)
    lon, lat = lonlat(i, j); ctry, _ = place(lon, lat)
    if not ctry or hs < 8: return []   # only dangerous seas
    def build():
        img0 = field_map(a, region_box(lon, lat, 22), WAVE, mark=(lon, lat))
        lines = [f'Highest waves near a coast: {hs:.1f} m', f'Off {ctry}'[:46], f'Forecast time: {when}', 'Model: NOAA WAVEWATCH III', 'Waves, swell and period on Windrova']
        tell(kind='waves', var='w', mul=1, lon=lon, lat=lat, q='Where are the biggest waves right now?', a=f'Off {ctry}', f=f'{hs:.0f} m high, like a {max(2, round(hs / 3))}-storey building', m=f'{hs:.0f} m')
        spec(lat=lat, lon=lon, z=5, layer='waves', ov=[], badge='BIG WAVES', title=f'{hs:.1f} m waves', sub=f'off {ctry}'[:44], facts=['Highest near any coast on Earth', f'{when} · NOAA GFS-Wave'], accent=(40, 160, 190), src='NOAA GFS-Wave')
        img = frame(img0, 'BIG WAVES', f'{hs:.1f} m waves', f'off {ctry} · {when}'[:44], lines, 'Data: NOAA GFS-Wave · map: Windrova', (40, 160, 190))
        tg = f"#waves #surf {tag(ctry)}"
        x = f"🌊 Waves of about {hs:.1f} m off {ctry} right now — the biggest near any coast on Earth (NOAA GFS-Wave, {when}).\n\nCheck the sea live:\nwindrova.com\n\n{tg}"
        ig = f"🌊 Big waves off {ctry}\n\nSignificant wave height of about {hs:.1f} m right now — the highest near any coastline on the planet ({when}).\n\nSurfing, sailing or fishing? Check waves, swell and wind before you go 👉 windrova.com (link in bio)\n\n{tg} #swell #sailing #ocean #surfforecast #Windrova"
        return img, x, ig, f'Big waves {ctry}'
    return [(min(75, hs * 6.5), f'waves-{ctry}-{NOW:%Y%m%d}', 'waves', build, region(lon, lat))]

def c_rain():
    a, when = field('r')
    mm, i, j = hotspot(a, landmask(), 60)
    lon, lat = lonlat(i, j); ctry, _ = place(lon, lat)
    if not ctry or mm < 25: return []   # only flash-flood rain
    def build():
        img0 = field_map(a, region_box(lon, lat, 18), RAIN, mark=(lon, lat))
        lines = [f'Heaviest rain on land: {mm:.0f} mm/h', f'Where: {ctry}'[:46], f'Forecast time: {when}', 'Model: NOAA GFS 0.5°', 'Rain radar + forecast on Windrova']
        tell(kind='rain', var='r', mul=1, lon=lon, lat=lat, q='Where is it pouring right now?', a=ctry, f=f'{mm:.0f} mm an hour: {mm:.0f} litres on every square metre', m=f'{mm:.0f} mm/h')
        spec(lat=lat, lon=lon, z=5, layer='rain', ov=[], badge='HEAVY RAIN', title=f'{mm:.0f} mm per hour', sub=f'{ctry}'[:44], facts=['Heaviest rain on land right now', f'{when} · NOAA GFS'], accent=(40, 140, 200), src='NOAA GFS')
        img = frame(img0, 'HEAVY RAIN', f'{mm:.0f} mm per hour', f'{ctry} · {when}'[:44], lines, 'Data: NOAA GFS · map: Windrova', (40, 140, 200))
        tg = f"#rain #weather {tag(ctry)}"
        x = f"🌧️ The heaviest rain on land right now: about {mm:.0f} mm per hour in {ctry} (NOAA GFS, {when}).\n\nFollow the rain live:\nwindrova.com\n\n{tg}"
        ig = f"🌧️ Downpour in {ctry}\n\nThe heaviest rainfall on land anywhere right now: about {mm:.0f} mm per hour ({when}, NOAA GFS).\n\nWatch rain bands move hour by hour 👉 windrova.com (link in bio)\n\n{tg} #heavyrain #flood #storm #weatherforecast #Windrova"
        return img, x, ig, f'Heavy rain {ctry}'
    return [(min(65, mm * 2.5), f'rain-{ctry}-{NOW:%Y%m%d}', 'rain', build, region(lon, lat))]

def c_extremes():
    a, when = field('t'); mask = landmask()
    hot, i1, j1 = hotspot(a, mask, 60); cold, i2, j2 = hotspot(-a, mask, 72); cold = -cold
    l1 = lonlat(i1, j1); l2 = lonlat(i2, j2); c1 = place(*l1)[0] or 'remote land'; c2 = place(*l2)[0] or 'remote land'
    def build():
        img0 = field_map(a, (-180, -60, 180, 78), TEMP, h=760)
        m = Map((-180, -60, 180, 78), h=760)
        d = ImageDraw.Draw(img0)
        for (lo, la), c in ((l1, (255, 80, 60)), (l2, (120, 170, 255))):
            x, y = m.xy(lo, la); d.ellipse([x - 22, y - 22, x + 22, y + 22], outline='white', width=4)
        gap = hot - cold
        lines = [f'Hottest: {hot:.0f}°C · {c1}'[:46], f'Coldest: {cold:.0f}°C · {c2}'[:46], f'A gap of {gap:.0f}°C on the same planet', f'Forecast time: {when}', 'Model: NOAA GFS 0.5°']
        if NOW.timetuple().tm_yday % 2: tell(kind='temp', var='t', mul=1, half=24, lon=l2[0], lat=l2[1], q='Where is the coldest place right now?', a=f'{cold:.0f}°C in {c2}', f=f'At the same moment: {hot:.0f}°C in {c1}', m=f'{cold:.0f}°C')
        else: tell(kind='temp', var='t', mul=1, half=24, lon=l1[0], lat=l1[1], q='Where is the hottest place right now?', a=f'{hot:.0f}°C in {c1}', f=f'At the same moment: {cold:.0f}°C in {c2}', m=f'{hot:.0f}°C')
        spec(lat=20, lon=20, z=2, layer='temp', ov=[], badge='TEMPERATURE', title='Hottest vs coldest', sub=f'{hot:.0f}°C {c1} · {cold:.0f}°C {c2}'[:44], facts=[f'A {gap:.0f}°C gap right now', f'{when} · NOAA GFS'], accent=(240, 120, 40), src='NOAA GFS')
        img = frame(img0, 'TEMPERATURE', 'Hottest vs coldest', f'Right now on Earth · {when}'[:44], lines, 'Data: NOAA GFS · map: Windrova', (240, 120, 40))
        tg = f"#weather #temperature {tag(c1)}"
        x = f"🌡️ Right now on Earth: {hot:.0f}°C in {c1} and {cold:.0f}°C in {c2} — a {gap:.0f}°C gap (NOAA GFS, {when}).\n\nCheck your town live:\nwindrova.com\n\n{tg}"
        ig = f"🌡️ Hottest vs coldest — right now\n\n🔥 {hot:.0f}°C · {c1}\n🥶 {cold:.0f}°C · {c2}\n\nA {gap:.0f}°C difference on the same planet at the same moment ({when}, NOAA GFS).\n\nCheck the temperature where you are 👉 windrova.com (link in bio)\n\n{tg} {tag(c2)} #heat #cold #climate #Windrova"
        return img, x, ig, 'Temperature extremes'
    return [(34, f'temp-{NOW:%Y%m%d}', 'temp', build, 'world')]

SNOWREG = {'Europe': (-15, 34, 45, 72), 'North America': (-130, 25, -55, 62), 'East Asia': (95, 28, 150, 60)}
SNOWVIEW = {'Europe': (14, 53, 27), 'North America': (-96, 44, 34), 'East Asia': (124, 42, 27)}

def c_newyear():
    """26-31 December: will New Year's Eve be white? From the forecast for 31 December 21:00 UTC."""
    if NOW.month != 12 or NOW.day < 26: return []
    ts = dt.datetime(NOW.year, 12, 31, 21, tzinfo=dt.timezone.utc).timestamp()
    if ts < NOW.timestamp(): return []
    a, when = field('n', at=ts); mask = landmask(); out = []
    lat = 90 - np.arange(361) * 0.5; lon = np.arange(720) * 0.5; lon = np.where(lon > 180, lon - 360, lon)
    for nm, (x0, y0, x1, y1) in SNOWREG.items():
        box = np.ix_((lat > y0) & (lat < y1), (lon > x0) & (lon < x1)); cov = float(((a[box] > 0.02) & mask[box]).sum() / max(1, mask[box].sum()) * 100)
        def build(nm=nm, cov=cov):
            img0 = field_map(a, SNOWREG[nm], SNOW)
            tell(kind='snow', var='n', mul=1, at=ts, half=SNOWVIEW[nm][2], wide=1.35, lon=SNOWVIEW[nm][0], lat=SNOWVIEW[nm][1], q="Will New Year's Eve be white?", a=f'Yes, for {cov:.0f}% of {nm}', f='Forecast for 31 December, it can still change')
            img = frame(img0, 'NEW YEAR', "A white New Year's Eve?", f'{nm} · {when}'[:44], [f'Snow on the ground: {cov:.0f}% of the land'], 'Data: NOAA GFS · map: Windrova', (160, 190, 220))
            x = f"❄️ Will New Year's Eve be white where you live? The forecast puts snow on the ground across about {cov:.0f}% of {nm} (NOAA GFS).\n\nCheck your town:\nwindrova.com\n\n#snow #NewYearsEve"
            ig = f"❄️ Will New Year's Eve be white where you live?\n\nThe latest forecast puts snow on the ground across about {cov:.0f}% of {nm} on 31 December (NOAA GFS, it can still change).\n\nTell us where you are 👇 and check your own town 👉 windrova.com (link in bio)\n\n#snow #NewYearsEve"
            return img, x, ig, f"White New Year's Eve {nm}"
        out.append((58, f'nye-{nm}-{NOW:%Y%m%d}', 'snow', build, {'Europe': 'europe', 'North America': 'namerica', 'East Asia': 'asia'}[nm]))
    return out

def c_snow():
    if NOW.month not in (11, 12, 1, 2, 3): return []
    a, when = field('n'); mask = landmask()
    lat = 90 - np.arange(361) * 0.5; lon = np.arange(720) * 0.5; lon = np.where(lon > 180, lon - 360, lon)
    best = None
    for nm, (x0, y0, x1, y1) in SNOWREG.items():
        box = np.ix_((lat > y0) & (lat < y1), (lon > x0) & (lon < x1))
        cov = float(((a[box] > 0.02) & mask[box]).sum() / max(1, mask[box].sum()) * 100)
        deep = float(np.where(mask[box], a[box], 0).max())
        if not best or cov > best[1]: best = (nm, cov, deep)
    nm, cov, deep = best
    def build():
        img0 = field_map(a, SNOWREG[nm], SNOW)
        lines = [f'Land under snow: about {cov:.0f}%', f'Deepest snow on the map: {deep * 100:.0f} cm', f'Region: {nm}', f'Forecast time: {when}', 'Snow depth + snowfall on Windrova']
        x0, y0, x1, y1 = SNOWREG[nm]
        tell(kind='snow', var='n', mul=1, half=SNOWVIEW[nm][2], wide=1.35, lon=SNOWVIEW[nm][0], lat=SNOWVIEW[nm][1], q='Is there snow where you live?', a=f'{cov:.0f}% of {nm} is white', f='Snow on the ground right now')
        spec(lat=(y0 + y1) / 2, lon=(x0 + x1) / 2, z=4, layer='snow', ov=[], badge='SNOW', title=f'Snow across {nm}'[:24], sub=f'About {cov:.0f}% of the land under snow', facts=[f'{when} · NOAA GFS'], accent=(160, 190, 220), src='NOAA GFS')
        img = frame(img0, 'SNOW', f'Snow across {nm}', f'Snow depth · {when}', lines, 'Data: NOAA GFS · map: Windrova', (160, 190, 220))
        x = f"❄️ About {cov:.0f}% of {nm}'s land is under snow right now (NOAA GFS, {when}).\n\nSee where the snow is:\nwindrova.com\n\n#snow {tag(nm)} #winter"
        ig = f"❄️ Snow across {nm} right now\n\nAbout {cov:.0f}% of the land on this map has snow on the ground ({when}, NOAA GFS).\n\nPlanning a ski trip or a winter drive? Check snow depth and snowfall live 👉 windrova.com (link in bio)\n\n#snow {tag(nm)} #winter #ski #weather #Windrova"
        return img, x, ig, f'Snow {nm}'
    return [(36, f'snow-{nm}-{NOW:%Y%m%d}', 'snow', build, {'Europe': 'europe', 'North America': 'namerica', 'East Asia': 'asia'}[nm])]

USBOX = (-126, 23, -66, 50)
def c_us_alerts():
    j = get('https://api.weather.gov/alerts/active?status=actual&message_type=alert&severity=Extreme,Severe')
    fs = j.get('features', [])
    if not fs: return []
    ev = {}
    for f in fs:
        p = f['properties']; e = p.get('event') or 'Alert'
        ev.setdefault(e, []).append(p)
    top = sorted(ev.items(), key=lambda kv: (-sum(1 for p in kv[1] if p.get('severity') == 'Extreme'), -len(kv[1])))
    name, ps = top[0]; n = len(fs)
    states = sorted({a.split(', ')[-1].strip() for p in ps for a in (p.get('areaDesc') or '').split('; ') if ', ' in a})
    sc = 78 if any(p.get('severity') == 'Extreme' for p in ps) else 30 + min(20, len(ps))
    def build():
        m = Map(USBOX)
        m.countries({})
        for f in fs:
            g = f.get('geometry')
            if not g: continue
            pr = f['properties']; colr = (229, 50, 45) if pr.get('severity') == 'Extreme' else (242, 138, 30)
            rings = [g['coordinates'][0]] if g['type'] == 'Polygon' else [q[0] for q in g['coordinates']]
            for r in rings:
                pts = [m.xy(x, y) for x, y in r]
                if len(pts) > 2: m.d.polygon(pts, fill=colr, outline=(255, 255, 255))
        lines = [f'{k}: {len(v)}'[:46] for k, v in top[:4]] + [('States: ' + ', '.join(states[:6]))[:46] if states else 'Source: US National Weather Service']
        hit, most = {}, {}
        for f in fs:
            for u in (f['properties'].get('geocode') or {}).get('UGC') or []:
                hit.setdefault(u[:2], set()).add(f['properties'].get('severity')); most[u[:2]] = most.get(u[:2], 0) + (f['properties'].get('event') == name)
        st50 = [q for q in geo('admin_1_states_provinces')['features'] if str(q['properties'].get('iso_3166_2')).startswith('US-')]
        code = lambda q: q['properties']['iso_3166_2'][3:]; on = [q for q in st50 if code(q) in hit and code(q) != 'DC']
        if on: tell(kind='alert', lon=-96, lat=38.5, half=31, wide=1.25, q='Is your state under a weather alert?', a=f"{len(on)} state{'s' if len(on) > 1 else ''} right now", f=f'Most common: {name}', src='US National Weather Service',
            paint=[(shape(q), ((222, 52, 60) if 'Extreme' in hit[code(q)] else (246, 146, 52)) if code(q) in hit else (238, 238, 232)) for q in st50],
            names=[(q['properties']['longitude'], q['properties']['latitude'], code(q)) for q in on], leg=[((246, 146, 52), 'Severe'), ((222, 52, 60), 'Extreme')])
        spec(lat=39, lon=-96, z=4, layer='wind', ov=['warn'], badge='USA WEATHER ALERTS', title=name[:24], sub=f'{n} severe or extreme alerts now', facts=lines[:3], accent=(229, 50, 45), src='US National Weather Service')
        img = frame(m.im, 'USA ALERTS', name[:22], f'{n} severe or extreme alerts now', lines, 'Source: US National Weather Service', (229, 50, 45))
        st = ' '.join(tag(s) for s in states[:2]) if states and all(len(s) > 2 for s in states[:2]) else '#USA'
        x = f"🇺🇸 {n} severe or extreme weather alerts are active in the US right now — mostly {name} ({len(ps)}).\n\nSee them on the live map:\nwindrova.com\n\n#weather #USA {tag(name)}"
        ig = f"🇺🇸 US weather alerts right now\n\n{n} severe or extreme alerts from the National Weather Service. The most common:\n" + '\n'.join('• ' + l for l in lines[:4]) + f"\n\nCheck wind, rain, snow and storms where you are 👉 windrova.com (link in bio)\n\nSource: US National Weather Service\n\n#weather #USA {tag(name)} #storm #weatheralert #Windrova"
        return img, x, ig, f'US alerts {name}'
    return [(sc, f"us-{name}-{NOW:%Y%m%d}", 'us', build, 'namerica')]

def giveaway():
    spec(lat=25, lon=10, z=2, layer='wind', ov=[], badge='🎁 GIVEAWAY'.replace('🎁 ', ''), title='Win 1 year Premium', sub='5 winners · ends 7 January', facts=['Follow + like + tag a friend + share', 'Waves, satellite, lightning, hurricanes', 'Winners picked at random on 7 Jan'], accent=(240, 180, 40), src='Windrova')
    img = Image.new('RGB', (W, H), (8, 12, 18))
    rules = "1️⃣ Follow @{acc}\n2️⃣ Like this post\n3️⃣ Tag a friend in the comments (each comment = 1 extra entry)\n4️⃣ Share / repost it"
    x = "🎁 GIVEAWAY: win 1 year of Windrova Premium — 5 winners!\n\nTo enter: follow @Windrovacom, like, repost and tag a friend below.\nEnds 7 January, winners picked at random.\n\nwindrova.com\n\n#giveaway #weather #Windrova"
    ig = ("🎁 GIVEAWAY — 5 × 1 year of Windrova Premium\n\nWaves and swell, satellite, live lightning and hurricane tracking on one live map — and we're giving away 5 yearly Premium keys.\n\nHow to enter:\n" + rules.replace('{acc}', 'windrova') +
          "\n\n📅 Ends 7 January 2027 at 23:59 (UTC). 5 winners picked at random and announced here; we'll message winners from this account only — we never ask for passwords or payment.\n\nOpen worldwide, 18+. This giveaway is not sponsored, endorsed or administered by Instagram, TikTok or X.\n\n👉 windrova.com (link in bio)\n\n#giveaway #giveawayalert #win #contest #free #weather #weatherapp #storm #surf #sailing #Windrova")
    return img, x, ig, 'Giveaway 5x Premium'

def shot(kind_q, lon, lat, half, a, f, m=None, wide=1.5, moving=True):
    """Fill TELL with real satellite pictures of a place; False when there is no good picture today."""
    import space, story
    g = story.Geo(lon, lat, half * wide, 1900, int(1900 * story.CH / story.CW)); layer = moving and space.goes(lon, lat); src = space.CREDIT_GOES
    ph = space.loop(g, layer, NOW) if layer else []; times = [t.strftime('%H:%M UTC') for t, _ in ph]
    if not ph:
        d = space.daily(g, NOW, days=2, most=.12)
        if not d: return False
        ph = [d[:2]]; times = [d[0].strftime('%d %B').lstrip('0')]; src = space.CREDIT_DAY
    tell(kind='space', lon=lon, lat=lat, half=half, wide=wide, q=kind_q, a=a, f=f, m=m, src=src, photos=[x for _, x in ph], times=times)
    return True

def c_space():
    """Real satellite pictures: cyclones, the deepest ocean storm, clouds moving over America, guess the place."""
    import space, story
    out = []; still = lambda head, sub, credit: frame(Image.fromarray(TELL['photos'][-1]).resize((960, 784)), 'FROM SPACE', head[:24], sub[:44], [], credit, (120, 160, 230))
    def cards(q, body, tags, title):
        c = TELL['src']; img = still(title, body, c)
        x = f"🛰️ {q}\n\n{body}\n\nLive map: windrova.com\n\n{tags}"
        ig = f"🛰️ {q}\n\n{body}\n\nReal satellite picture ({c}).\n\nSee the wind, rain and clouds live 👉 windrova.com (link in bio)\n\n{tags}"
        return img, x, ig, title
    try:
        for f in get('https://www.gdacs.org/gdacsapi/api/events/geteventlist/EVENTS4APP').get('features', []):
            p = f['properties']; to = dt.datetime.fromisoformat(str(p.get('todate')).replace('Z', '+00:00')); to = to if to.tzinfo else to.replace(tzinfo=dt.timezone.utc)
            if p.get('eventtype') != 'TC' or (NOW - to).total_seconds() > 30 * 3600: continue
            lon, lat = f['geometry']['coordinates'][:2]; nm = re.sub(r'-\d+$', '', (p.get('eventname') or p.get('name') or 'Tropical cyclone').strip()).title()
            def cyc(p=p, lon=lon, lat=lat, nm=nm):
                q = f'This is {nm} from space'; c = p.get('country') or place(lon, lat)[0]
                if not shot(q, lon, lat, 9, f'Near {c}' if c else 'Out at sea', f"Tropical cyclone · GDACS alert: {p.get('alertlevel', 'Green')}"): return None
                return cards(q, f"Tropical cyclone {nm}{', near ' + c if c else ', out at sea'}. GDACS alert level: {p.get('alertlevel', 'Green')}.", f"{tag(nm)} {tag(c or '')} #tropicalcyclone", f'{nm} from space')
            out.append((78, f"tcs-{p.get('eventid')}", 'space', cyc, region(lon, lat)))
    except Exception as e: print('space cyclones', e)
    pr, when = field('p'); la = (90 - np.arange(361) * .5)[:, None]; pr = np.where(((la > 28) & (la < 55)) | ((la < -30) & (la > -52)), pr, 2000.); pr = np.where(landmask(), 2000., pr)
    see = np.array([[bool(space.goes(((i * 5 + 180) % 360) - 180, 90 - j * 5)) for i in range(72)] for j in range(37)]); pr = np.where(np.kron(see, np.ones((10, 10), bool))[:361], pr, 2000.)   # only where the satellite takes a picture every few minutes
    lows = []
    for _ in range(5):   # the five deepest lows, far apart from each other
        j, i = np.unravel_index(int(np.argmin(pr)), pr.shape); lo_, la_ = lonlat(int(i), int(j)); lows.append((float(pr[j, i]), float(lo_), float(la_)))
        ii = np.arange(720); di = np.minimum((ii - i) % 720, (i - ii) % 720); pr[(np.abs(np.arange(361) - j)[:, None] < 36) & (di[None] < 60)] = 2000.
    def storm():
        q = 'What does a big ocean storm look like?'
        for low, slon, slat in lows:
            if low > 996: continue
            off = place(slon, slat)[0]
            if shot(q, slon, slat, 19, f'Off {off}' if off else 'Far out in the ocean', f'Air pressure down to about {low:.0f} hPa') and len(TELL['photos']) > 1 and space.white(TELL['photos'][-1]) < .6:
                return cards(q, f"This one is {'off ' + off if off else 'far out in the ocean'}, with air pressure down to about {low:.0f} hPa (NOAA GFS).", f"{tag(off) if off else ''} #storm #satellite", 'Ocean storm from space')
            TELL.clear(); print('no picture of the low at', slon, slat, low)
    if lows[0][0] < 992: out.append((60, f'space-storm-{NOW:%Y%m%d}', 'space', storm, 'world'))
    def usa():
        q = 'What are the clouds doing over America?'
        if not shot(q, -96, 38, 28, 'The last 6 hours from space', 'A real satellite, one picture every 30 minutes', wide=1.12): return None
        return cards(q, 'The last 6 hours over the United States, one picture every 30 minutes.', '#USA #satellite', 'Clouds over America')
    out.append((56, f'space-usa-{NOW:%Y%m%d}', 'space', usa, 'namerica'))
    n = NOW.timetuple().tm_yday * 2 + NOW.hour // 12
    def guess():
        best = None
        for k in range(6):   # the clearest of the next few places
            nm, lon, lat, half, line = space.PLACES[(n * 3 + k) % len(space.PLACES)]; g = story.Geo(lon, lat, half * 1.25, 1900, int(1900 * story.CH / story.CW)); d = space.daily(g, NOW, days=4, clear=True, most=.6 if lat < 55 else .1)
            if d and (best is None or d[2] < best[0][2]): best = (d, nm, lon, lat, half, line)
        if not best or best[0][2] > .55: return None
        d, nm, lon, lat, half, line = best; q = 'Can you guess this place from space?'
        tell(kind='space', lon=lon, lat=lat, half=half, wide=1.25, q=q, a=nm, f=line, m=None, src=space.CREDIT_DAY, photos=[d[1]], times=[d[0].strftime('%d %B').lstrip('0')], lines=False, reveal=6)
        return cards(q, 'Write your answer before the countdown ends 👇', '#geography #guesstheplace #satellite', 'Guess the place')
    out.append((57, f'space-guess-{NOW:%Y%m%d}', 'space', guess, 'world'))
    return out

def c_fillers():
    return [(24, f'haz-{NOW:%Y%m%d%H}', 'hazards', hazards, 'world'), (18, f'wind-{NOW:%Y%m%d%H}', 'wind', wind, 'world')]

def tell_film(out, still=None):
    """Draw what TELL describes with story.py"""
    import story
    k = dict(TELL); fields, times, src = [], k.get('times') or [], k.get('src') or 'NOAA forecast'
    if k.get('var'):
        for h in ([0] if k.get('at') else [0, 6, 12, 18, 24]):
            fields.append(field(k['var'], h, k.get('at'))[0] * k['mul']); times.append('31 December' if k.get('at') else 'Now' if not h else f'+{h} hours')
    story.make(k['kind'], geo, fields, times, k['lon'], k['lat'], k['q'], k['a'], k['f'], src, out, half=k.get('half', 17), wide=k.get('wide', 2.3), marks=k.get('marks') or ([(k['lon'], k['lat'], k['m'])] if k.get('m') else []),
               paint=k.get('paint', ()), names=k.get('names'), leg=k.get('leg'), photos=k.get('photos'), lines=k.get('lines', True), reveal=k.get('reveal', 0), still=still)

def render(img, out):
    tmp = out + '.png'; img.save(tmp)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', tmp, '-vf',
                    "scale=1188:2112,zoompan=z='1+0.00018*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=300:s=1080x1920:fps=30,format=yuv420p,fade=t=in:st=0:d=0.4",
                    '-t', '10', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-movflags', '+faststart', out + '.part.mp4'], check=True)
    os.replace(out + '.part.mp4', out); os.remove(tmp)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    hp = os.path.join(OUT, 'history.json')
    try: hist = json.load(open(hp))
    except Exception: hist = []
    hist = [h for h in hist if NOW.timestamp() - h['t'] < 5 * 86400]
    recent_keys = {h['key'] for h in hist if NOW.timestamp() - h['t'] < 48 * 3600}
    recent_keys |= {re.sub(r'-\d{8}$', '', k) for k in recent_keys}   # same storm/event on a new day is still a repeat
    last_topics = [h['topic'] for h in hist[-3:]]
    force = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].isdigit() else None
    cands = []
    for fn in (c_cyclones, c_disasters, c_quakes, c_warnings, c_us_alerts, c_storm, c_waves, c_rain, c_extremes, c_snow, c_newyear, c_space, c_fillers):
        try:
            cands += fn()
        except Exception as e:
            print('candidate failed', fn.__name__, e)
    last_regions = [h.get('region') for h in hist[-3:]]
    scored = []
    for c in cands:
        sc, key, topic, build = c[:4]; reg = c[4] if len(c) > 4 else 'world'
        if key in recent_keys: continue
        pen = 35 if last_topics[-1:] == [topic] else 15 if topic in last_topics else 0
        if reg != 'world': pen += 30 if last_regions[-1:] == [reg] else 12 if reg in last_regions else 0
        if reg == 'europe': pen += 10   # the audience is worldwide
        # posts go out around the clock: prefer stories where people are awake right now
        off = {'namerica': -6, 'samerica': -4, 'europe': 1, 'africa': 2, 'asia': 7, 'oceania': 10, 'pacific': -10}.get(reg)
        if off is not None:
            lh = (dt.datetime.now(dt.timezone.utc).hour + off) % 24
            pen += -12 if 7 <= lh <= 22 else 8
        scored.append((sc - pen, key, topic, build, reg))
    if force: scored = [c for c in scored if c[2] == force] or scored
    scored.sort(key=lambda c: -c[0])
    print('candidates:', [(round(c[0]), c[1], c[4]) for c in scored])
    import story
    stamp = NOW.strftime('%Y%m%d-%H%M'); name = f'{stamp}.mp4'; res = None
    for sc, key, topic, build, reg in scored:
        SPEC.clear(); TELL.clear()
        try:
            res = build()
            if not res: continue
            if not TELL: res = None; print('no story for', key); continue
            tell_film(os.path.join(OUT, name)); break
        except Exception as e:
            print('story failed', key, repr(e)); res = None
    if not res: sys.exit('no content')   # nothing is posted rather than something ugly
    img, x_txt, ig, title = res
    if TELL['q'][:12] not in ig[:40]: ig = TELL['q'] + '\n\n' + ig
    for old in sorted(glob.glob(os.path.join(OUT, '*.mp4')))[:-8]:
        os.remove(old)
    hist.append({'t': NOW.timestamp(), 'key': key, 'topic': topic, 'title': title, 'region': reg})
    json.dump(hist, open(hp, 'w'), indent=0)
    try:
        x_new, ig_new, tt_new = retag(x_txt, key, topic, 'x'), retag(ig, key, topic, 'ig'), retag(ig, key, topic, 'tiktok')
    except Exception as e:
        print('retag failed', e); x_new, ig_new, tt_new = x_txt, ig, ig
    meta = {'created': NOW.isoformat(), 'title': title, 'topic': topic, 'video': f'https://halewoodsystems.com/assets/social/auto/{name}', 'x': x_new if len(x_new) <= 280 else x_new.rsplit('\n\n', 1)[0][:280], 'instagram': ig_new, 'tiktok': tt_new, 'facebook': ig_new.replace('windrova.com (link in bio)', 'https://windrova.com')}
    json.dump(meta, open(os.path.join(OUT, 'latest.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False, indent=1))
