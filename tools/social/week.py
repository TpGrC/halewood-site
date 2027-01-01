"""Builds one forecast reel per day for the next 7 days (Japan-snow style, story.py), so they can be queued in Buffer.
Each reel shows the NOAA GFS forecast for that day as published on windrova.com, labelled with the day and the
run date. Writes assets/social/week/<date>.mp4 and assets/social/week/week.json (captions)."""
import os, json, datetime as dt
import numpy as np
import build as B
import story

OUT = os.path.join(B.ROOT, 'assets', 'social', 'week'); os.makedirs(OUT, exist_ok=True)
REG = dict(B.SNOWREG); VIEW = dict(B.SNOWVIEW)
REG['Australia'] = (112, -44, 154, -10); VIEW['Australia'] = (134, -27, 24)
TAGS = {'Europe': '#europe #uk #germany #france #italy', 'North America': '#usa #canada #weatheralert #nyc',
        'East Asia': '#japan #korea #大雪 #japansnow #tokyo', 'Australia': '#australia #heatwave #summer #sydney #aussie'}
SLOT = {'morning': 9, 'noon': 14, 'evening': 20}   # Athens time
MORN = [('snow', 'East Asia'), ('heat', 'Australia'), ('temp', 'East Asia'), ('heat', 'Australia'), ('snow', 'East Asia'), ('heat', 'Australia'), ('storm', 'East Asia')]
NOON = [('snow', 'Europe'), ('storm', 'Europe'), ('temp', 'Europe'), ('snow', 'Europe'), ('storm', 'Europe'), ('temp', 'Europe'), ('snow', 'Europe')]
EVE = [('storm', 'North America'), ('temp', 'North America'), ('snow', 'North America'), ('storm', 'North America'), ('temp', 'North America'), ('snow', 'North America'), ('temp', 'North America')]
AHEAD = int(os.environ.get('AHEAD', '3'))
def _k(i): j = (B.NOW + dt.timedelta(days=i + 1)).toordinal() % 7; return j
PLAN = [(i, s, k) for i in range(AHEAD) for s, k in (('morning', MORN[_k(i)]), ('noon', NOON[_k(i)]), ('evening', EVE[_k(i)]))]
_jp = os.path.join(OUT, 'week.json')
try: OLD = json.load(open(_jp))
except Exception: OLD = []
_cut = (B.NOW - dt.timedelta(days=2)).strftime('%Y-%m-%d')
OLD = [o for o in OLD if o['date'] >= _cut]
HAVE = {(o['date'], o['slot']) for o in OLD}
for f in os.listdir(OUT):
    if f.endswith('.mp4') and f[:10] < _cut: os.remove(os.path.join(OUT, f))
lat = 90 - np.arange(361) * 0.5; lon = np.arange(720) * 0.5; lon = np.where(lon > 180, lon - 360, lon)
mask = B.landmask(); run = dt.datetime.fromtimestamp(B.data()[1]['runTime'], dt.timezone.utc)
out = list(OLD)
for i, slot, (kind, nm) in PLAN:
    day = (B.NOW + dt.timedelta(days=i + 1)).replace(hour=12, minute=0, second=0, microsecond=0)
    if (f'{day:%Y-%m-%d}', slot) in HAVE: continue
    lbl = day.strftime('%a %-d %b'); ts = day.timestamp()
    x0, y0, x1, y1 = REG[nm]; box = np.ix_((lat > y0) & (lat < y1), (lon > x0) & (lon < x1)); lm = mask[box]
    try:
        if kind == 'snow':
            a, when = B.field('n', at=ts); mul = 1; var = 'n'
            cov = float(((a[box] > 0.02) & lm).sum() / max(1, lm.sum()) * 100)
            q = f'Snow on {lbl} in {nm}?'; ans = f'About {cov:.0f}% of the land white'
            cap = f"❄️ Snow on {lbl} in {nm}?\n\nThe NOAA GFS forecast (run {run:%-d %b}) puts snow on the ground across about {cov:.0f}% of the land in {nm} on {lbl}. Forecasts can still change.\n\nIs it snowing where you are? 👇 Check your town live 👉 windrova.com (link in bio)\n\n#snow #winter #weather #snowforecast #weathertok #snowday #forecast {TAGS[nm]}"
        elif kind == 'storm':
            a, when = B.field('g', at=ts); a = a * 3.6; mul = 3.6; var = 'g'
            v = np.where(lm, a[box], np.nan); top = float(np.nanmax(v))
            q = f'Windy {lbl} in {nm}?'; ans = f'Gusts up to about {top:.0f} km/h on land'
            cap = f"💨 Windy {lbl} in {nm}?\n\nThe NOAA GFS forecast (run {run:%-d %b}) shows wind gusts up to about {top:.0f} km/h over land in {nm} on {lbl}. Forecasts can still change.\n\nHow windy is it where you are? 👇 Live wind map 👉 windrova.com (link in bio)\n\n#wind #storm #weather #windstorm #weathertok #stormwarning #forecast {TAGS[nm]}"
        elif kind == 'heat':
            a, when = B.field('t', at=ts); mul = 1; var = 't'; kind = 'temp'
            v = np.where(lm, a[box], np.nan); hi = float(np.nanmax(v))
            q = f'Heatwave {lbl} in {nm}?'; ans = f'Hottest spot about {hi:.0f}°C'
            cap = f"🔥 Heatwave {lbl} in {nm}?\n\nThe NOAA GFS forecast (run {run:%-d %b}) shows temperatures up to about {hi:.0f}°C over land in {nm} on {lbl}. Forecasts can still change.\n\nHow hot is it where you are? 👇 Live temperature map 👉 windrova.com (link in bio)\n\n#heat #weather #hotweather #weathertok #forecast {TAGS[nm]}"
        else:
            a, when = B.field('t', at=ts); mul = 1; var = 't'
            v = np.where(lm, a[box], np.nan); low = float(np.nanmin(v))
            q = f'Freezing {lbl} in {nm}?'; ans = f'Coldest spot about {low:.0f}°C'
            cap = f"🥶 Freezing {lbl} in {nm}?\n\nThe NOAA GFS forecast (run {run:%-d %b}) shows temperatures down to about {low:.0f}°C over land in {nm} on {lbl}. Forecasts can still change.\n\nHow cold is it where you are? 👇 Live temperature map 👉 windrova.com (link in bio)\n\n#cold #winter #weather #coldwave #weathertok #freezing #forecast {TAGS[nm]}"
        name = f'{day:%Y-%m-%d}-{slot}.mp4'; p = os.path.join(OUT, name)
        story.make(kind, B.geo, [a], [lbl], VIEW[nm][0], VIEW[nm][1], q, ans, f'Forecast for {lbl} · can still change', f'NOAA GFS forecast · run {run:%-d %b}', p,
                   half=VIEW[nm][2], wide=1.35, marks=[])
        out.append({'date': f'{day:%Y-%m-%d}', 'slot': slot, 'due': f'{day:%Y-%m-%d}T{SLOT[slot]:02d}:00:00+02:00', 'file': name, 'title': q, 'instagram': cap,
                    'tiktok': cap.split('\n\n')[0] + ' Live map: windrova.com #weathertok #weather #fyp ' + TAGS[nm]})
        print('ok', name, q, ans, when)
    except Exception as e:
        print('failed', i, kind, nm, repr(e))
out.sort(key=lambda o: o['due'])
json.dump(out, open(_jp, 'w'), ensure_ascii=False, indent=1)
