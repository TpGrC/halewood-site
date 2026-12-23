"""Windrova social clips — builds one short vertical video + captions from live open data.
Run by .github/workflows/social.yml (4 times a day). Slot (0-3) picks the topic:
 0 earthquakes (USGS) · 1 weather warnings Europe (MeteoAlarm via Windrova) · 2 active hazards (GDACS + NASA EONET) · 3 global wind (Windrova GFS)
Writes assets/social/auto/<stamp>.mp4 and assets/social/auto/latest.json. Facts only from the data; no predictions.
"""
import os, sys, json, math, io, subprocess, datetime as dt, urllib.request, shutil, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'assets', 'social', 'auto')
W, H = 1080, 1920
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
UA = {'User-Agent': 'WindrovaSocial/1.0 (+https://windrova.com)'}
NOW = dt.datetime.now(dt.timezone.utc)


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
def quakes():
    j = get('https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson')
    fs = [f for f in j['features'] if f['properties']['mag'] is not None]
    big = sorted(fs, key=lambda f: -f['properties']['mag'])
    top = big[0]; p = top['properties']; lon, lat, dep = top['geometry']['coordinates']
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
    img = frame(m.im, 'EARTHQUAKE', f"M{p['mag']:.1f} · {region.upper()[:20]}", f"{place[:40]} · {dep:.0f} km deep", lines, f'Source: USGS · {t}', (255, 90, 54))
    tags = '#earthquake #' + ''.join(ch for ch in region.title() if ch.isalnum()) + ' #seismic'
    x_txt = f"🔴 M{p['mag']:.1f} earthquake — {place}, {dep:.0f} km deep (USGS, {t}).\n\n{n45} quakes of M4.5+ worldwide in the last 24 h. Follow them live:\nwindrova.com\n\n{tags}"
    ig = f"🔴 M{p['mag']:.1f} earthquake — {region}\n\n📍 {place}\n📏 Depth: {dep:.0f} km\n🕔 {t} (source: USGS)\n\nStrongest of {n45} earthquakes of magnitude 4.5+ recorded worldwide in the last 24 hours.\n\nTop 5:\n" + '\n'.join('• ' + l for l in lines) + f"\n\nFollow earthquakes, wildfires, storms and wind live 👉 windrova.com (link in bio)\n\n{tags} #geology #earthscience #livemap #Windrova"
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
    img = frame(m.im, 'ACTIVE HAZARDS', 'Around the world now', f'{len(ev)} active events · storms, fires, floods', lines, 'Sources: GDACS (EU/UN) · NASA EONET', (229, 50, 45))
    x_txt = f"🌍 {len(ev)} natural hazards are active around the world right now — including {lines[0]}.\n\nEarthquakes, wildfires, storms and volcanoes on one live map:\nwindrova.com\n\n#naturaldisaster #weather #wildfire"
    ig = "🌍 Active natural hazards worldwide\n\n" + '\n'.join('• ' + l for l in lines) + f"\n\n{len(ev)} events tracked right now by GDACS and NASA EONET.\n\nFollow them live on Windrova 👉 windrova.com (link in bio)\n\n#naturaldisaster #hurricane #wildfire #flood #volcano #weather #Windrova"
    return img, x_txt, ig, 'Active hazards worldwide'


def wind():
    meta = get('https://windrova.com/data/latest.json')
    steps = meta['steps']; rt = meta['runTime']
    s = min(steps, key=lambda k: abs(rt + k * 3600 - NOW.timestamp()))
    base = 'https://windrova.com/' + meta['path']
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
    img = frame(m.im, 'WIND', 'The planet’s winds now', 'Live global wind speed', lines, 'Data: NOAA GFS · map: Windrova', (77, 163, 255))
    x_txt = f"💨 The strongest surface wind on the planet right now: about {sp:.0f} km/h at {pos} (NOAA GFS, {when}).\n\nWatch the winds move live:\nwindrova.com\n\n#wind #weather #storm"
    ig = f"💨 The planet’s winds right now\n\nThe strongest surface wind in the latest forecast is about {sp:.0f} km/h at {pos} ({when}).\n\nWind, gusts, rain, snow, waves and storms — 4 forecast models on one live map 👉 windrova.com (link in bio)\n\n#wind #weather #storm #weatherforecast #meteorology #Windrova"
    return img, x_txt, ig, 'Global wind now'


def render(img, out):
    tmp = out + '.png'; img.save(tmp)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', tmp, '-vf',
                    "scale=1188:2112,zoompan=z='1+0.00018*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=300:s=720x1280:fps=30,format=yuv420p,fade=t=in:st=0:d=0.4",
                    '-t', '10', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-movflags', '+faststart', out + '.part.mp4'], check=True)
    os.replace(out + '.part.mp4', out); os.remove(tmp)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    slot = int(sys.argv[1]) if len(sys.argv) > 1 else NOW.hour * 4 // 24
    order = [quakes, warnings, hazards, wind]
    res = None
    for k in range(4):
        fn = order[(slot + k) % 4]
        try:
            res = fn()
        except Exception as e:
            print('topic failed', fn.__name__, e)
            res = None
        if res: break
    if not res: sys.exit('no content')
    img, x_txt, ig, title = res
    stamp = NOW.strftime('%Y%m%d-%H%M')
    name = f'{stamp}.mp4'
    render(img, os.path.join(OUT, name))
    for old in sorted(glob.glob(os.path.join(OUT, '*.mp4')))[:-8]:
        os.remove(old)
    meta = {'created': NOW.isoformat(), 'title': title, 'video': f'https://halewoodsystems.com/assets/social/auto/{name}', 'x': x_txt if len(x_txt) <= 280 else x_txt.rsplit('\n\n', 1)[0][:280], 'instagram': ig, 'facebook': ig.replace('windrova.com (link in bio)', 'https://windrova.com')}
    json.dump(meta, open(os.path.join(OUT, 'latest.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False, indent=1))
