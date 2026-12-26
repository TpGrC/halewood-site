"""Real satellite pictures (NASA GIBS, public domain) cut to the same view as story.Geo.
Americas: NOAA GOES GeoColor every 30 minutes, so the clouds really move. Elsewhere: the best daily VIIRS pass."""
import io, math, urllib.request, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
from PIL import Image

URL = 'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&SRS=EPSG:4326&STYLES=&FORMAT=image/jpeg&LAYERS={}&BBOX={:.4f},{:.4f},{:.4f},{:.4f}&WIDTH={}&HEIGHT={}&TIME={}'
DAILY = ('VIIRS_NOAA20_CorrectedReflectance_TrueColor', 'VIIRS_NOAA21_CorrectedReflectance_TrueColor', 'VIIRS_SNPP_CorrectedReflectance_TrueColor')
CREDIT_GOES, CREDIT_DAY = 'NOAA GOES satellite · NASA', 'NOAA / NASA VIIRS satellite'


def grab(layer, g, time, w=None):
    w = w or g.w; h = round(g.h * w / g.w); lo = (g.lo0 + 180) % 360 - 180; span = g.dx * g.w; la0 = g.la1 - g.dy * g.h
    parts = [(lo, min(180, lo + span))] + ([(-180, lo + span - 360)] if lo + span > 180 else []); im = []
    for a, b in parts:
        pw = max(1, round(w * (b - a) / span)); r = urllib.request.urlopen(urllib.request.Request(URL.format(layer, a, la0, b, g.la1, pw, h, time), headers={'User-Agent': 'windrova-social'}), timeout=60).read()
        im.append(np.asarray(Image.open(io.BytesIO(r)).convert('RGB')))
    return cv2.resize(np.concatenate(im, 1), (w, h), interpolation=cv2.INTER_AREA)


dark = lambda a: float((a.max(2) < 14).mean())     # night or no data
white = lambda a: float((a.min(2) > 165).mean())   # cloud (or snow)


def goes(lon, lat):
    for name, c in (('GOES-East_ABI_GeoColor', -75), ('GOES-West_ABI_GeoColor', -137)):
        d = math.degrees(math.acos(max(-1, min(1, math.cos(math.radians(lat)) * math.cos(math.radians(lon - c))))))
        if d < 52: return name


def loop(g, layer, now, hours=6):
    """Pictures from the last hours, oldest first, with their times."""
    end = now - dt.timedelta(minutes=70); end = end.replace(minute=end.minute // 30 * 30, second=0, microsecond=0)
    ts = [end - dt.timedelta(minutes=30 * k) for k in range(hours * 2, -1, -1)]
    def one(t):
        try: a = grab(layer, g, t.strftime('%Y-%m-%dT%H:%M:00Z')); return (t, a) if dark(a) < .12 else None
        except Exception: return None
    with ThreadPoolExecutor(4) as ex: ok = [x for x in ex.map(one, ts) if x]
    return ok if len(ok) >= 6 else []


def daily(g, now, days=3, clear=False, most=.1):
    """The best single daily picture: complete, daylight, newest first (or the least cloudy one)."""
    best = None
    for back in range(days):
        day = now - dt.timedelta(days=back)
        for layer in DAILY:
            try: a = grab(layer, g, day.strftime('%Y-%m-%d'), 320)
            except Exception: continue
            if dark(cv2.GaussianBlur(a, (3, 3), 0)) > most: continue
            s = white(a) if clear else back
            if best is None or s < best[0]: best = (s, layer, day)
        if best and not clear: break
    if best is None: return None
    return best[2], grab(best[1], g, best[2].strftime('%Y-%m-%d')), best[0]


# "Can you guess this place from space?"  name, lon, lat, half width in degrees, one plain true line
PLACES = [
    ('The Nile Delta, Egypt', 31, 30.4, 3.2, 'Green farmland in the middle of the desert'), ('Iceland', -18.8, 64.9, 6, 'The land of volcanoes and glaciers'),
    ('The Alps', 10, 46.4, 4.5, 'Mont Blanc reaches about 4,806 m'), ('The Bahamas', -77.2, 24.4, 3.2, 'The bright blue is very shallow water'),
    ('Italy', 12.8, 42, 6.5, 'The boot, seen from above'), ('Lake Chad', 14.2, 13.2, 2.5, 'A lake at the edge of the Sahara'),
    ('Sri Lanka', 80.8, 7.8, 3.5, 'An island just off the tip of India'), ('The Himalayas', 86.5, 28.3, 4, 'Mount Everest is in this picture'),
    ('New Zealand, South Island', 170.4, -43.9, 5, 'The Southern Alps run along the west coast'), ('The Red Sea and Sinai', 34.5, 28.3, 4, 'Two gulfs that look like rabbit ears'),
    ('Florida, USA', -81.8, 27.6, 4.5, 'With the Everglades at the southern tip'), ('Madagascar', 46.8, -19.2, 8, 'The fourth largest island on Earth'),
    ('The Great Barrier Reef, Australia', 147, -18.6, 4, 'The largest coral reef system on Earth'), ('Patagonia ice fields', -73.4, -49.3, 3.2, 'Glaciers between Chile and Argentina'),
    ('The Richat Structure, Mauritania', -11.4, 21.1, 1.3, 'Also called the Eye of the Sahara'), ('Crete, Greece', 24.9, 35.2, 2.4, 'The largest Greek island'),
    ('The Caspian Sea', 51, 41.6, 8, 'The largest inland body of water on Earth'), ('Cuba', -79.5, 21.7, 6, 'The largest island in the Caribbean'),
    ('The Okavango Delta, Botswana', 22.9, -19.4, 2.2, 'A river that never reaches the sea'), ('Lake Victoria', 33, -1, 3.5, 'The largest lake in Africa'),
    ('Tasmania, Australia', 146.6, -42.1, 3.5, 'An island south of the mainland'), ('Baja California, Mexico', -112.4, 27.4, 6, 'One of the longest peninsulas on Earth'),
    ('The Dead Sea', 35.5, 31.5, 1.6, 'The lowest place on land on Earth'), ('The Persian Gulf', 52, 26.6, 5.5, 'Desert on one side, mountains on the other'),
    ('Salar de Uyuni, Bolivia', -67.5, -20.2, 2.2, 'The largest salt flat on Earth')]
