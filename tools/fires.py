"""Builds fires.json for WildfireLive from NASA FIRMS public 24h files (no key needed).
Hotspots are merged on a ~2 km grid to keep the file small."""
import csv, io, json, time, urllib.request, datetime, gzip

BASE = 'https://firms.modaps.eosdis.nasa.gov/data/active_fire/'
SRC = {
    'N': 'suomi-npp-viirs-c2/csv/SUOMI_VIIRS_C2_Global_24h.csv',
    'J1': 'noaa-20-viirs-c2/csv/J1_VIIRS_C2_Global_24h.csv',
    'J2': 'noaa-21-viirs-c2/csv/J2_VIIRS_C2_Global_24h.csv',
    'M': 'modis-c6.1/csv/MODIS_C6_1_Global_24h.csv',
}
G = 0.02  # grid size in degrees (~2 km)

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'WildfireLive/1.0 (halewoodsystems.com)'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode('utf-8', 'replace')

cells, used = {}, []
for sat, path in SRC.items():
    try:
        rows = csv.DictReader(io.StringIO(get(BASE + path)))
    except Exception as e:
        print('skip', sat, e)
        continue
    used.append(sat)
    for r in rows:
        try:
            conf = r['confidence'].strip()
            if conf in ('l', 'low') or (conf.isdigit() and int(conf) < 30):
                continue
            lat, lon, frp = float(r['latitude']), float(r['longitude']), float(r['frp'] or 0)
            t = r['acq_time'].zfill(4)
            ts = int(datetime.datetime.strptime(r['acq_date'] + t, '%Y-%m-%d%H%M')
                     .replace(tzinfo=datetime.timezone.utc).timestamp() // 60)
        except (KeyError, ValueError):
            continue
        k = (round(lat / G), round(lon / G))
        c = cells.get(k)
        if c is None:
            cells[k] = [lat, lon, frp, 1, ts, 1 if r.get('daynight') == 'N' else 0]
        else:
            if frp > c[2]:
                c[0], c[1] = lat, lon
            c[2] = max(c[2], frp)
            c[3] += 1
            if ts > c[4]:
                c[4] = ts
                c[5] = 1 if r.get('daynight') == 'N' else 0

if not cells:
    raise SystemExit('no data')
v = list(cells.values())
out = {
    't': int(time.time()), 'src': used, 'n': len(v),
    'la': [round(c[0] * 1000) for c in v], 'lo': [round(c[1] * 1000) for c in v],
    'f': [round(c[2]) for c in v], 'c': [c[3] for c in v], 'm': [c[4] for c in v], 'd': [c[5] for c in v],
}
s = json.dumps(out, separators=(',', ':'))
open('fires.json', 'w').write(s)
print('cells', len(v), 'bytes', len(s), 'gz', len(gzip.compress(s.encode())))
