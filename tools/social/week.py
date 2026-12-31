"""Builds one forecast reel per day for the next 7 days (Japan-snow style, story.py), so they can be queued in Buffer.
Each reel shows the NOAA GFS forecast for that day as published on windrova.com, labelled with the day and the
run date. Writes assets/social/week/<date>.mp4 and assets/social/week/week.json (captions)."""
import os, json, datetime as dt
import numpy as np
import build as B
import story

OUT = os.path.join(B.ROOT, 'assets', 'social', 'week'); os.makedirs(OUT, exist_ok=True)
REG = dict(B.SNOWREG); VIEW = dict(B.SNOWVIEW)
TAGS = {'Europe': '#europe #alps', 'North America': '#usa #canada', 'East Asia': '#japan #korea #大雪'}
PLAN = [('snow', 'Europe'), ('storm', 'North America'), ('snow', 'East Asia'), ('temp', 'North America'),
        ('snow', 'North America'), ('storm', 'Europe'), ('temp', 'Europe')]
lat = 90 - np.arange(361) * 0.5; lon = np.arange(720) * 0.5; lon = np.where(lon > 180, lon - 360, lon)
mask = B.landmask(); run = dt.datetime.fromtimestamp(B.data()[1]['runTime'], dt.timezone.utc)
out = []
for i, (kind, nm) in enumerate(PLAN):
    day = (B.NOW + dt.timedelta(days=i + 1)).replace(hour=12, minute=0, second=0, microsecond=0)
    lbl = day.strftime('%a %-d %b'); ts = day.timestamp()
    x0, y0, x1, y1 = REG[nm]; box = np.ix_((lat > y0) & (lat < y1), (lon > x0) & (lon < x1)); lm = mask[box]
    try:
        if kind == 'snow':
            a, when = B.field('n', at=ts); mul = 1; var = 'n'
            cov = float(((a[box] > 0.02) & lm).sum() / max(1, lm.sum()) * 100)
            q = f'Snow on {lbl} in {nm}?'; ans = f'About {cov:.0f}% of the land white'
            cap = f"❄️ Snow on {lbl} in {nm}?\n\nThe NOAA GFS forecast (run {run:%-d %b}) puts snow on the ground across about {cov:.0f}% of the land in {nm} on {lbl}. Forecasts can still change.\n\nIs it snowing where you are? 👇 Check your town live 👉 windrova.com (link in bio)\n\n#snow #winter #weather #snowforecast #weathertok {TAGS[nm]}"
        elif kind == 'storm':
            a, when = B.field('g', at=ts); a = a * 3.6; mul = 3.6; var = 'g'
            v = np.where(lm, a[box], np.nan); top = float(np.nanmax(v))
            q = f'Windy {lbl} in {nm}?'; ans = f'Gusts up to about {top:.0f} km/h on land'
            cap = f"💨 Windy {lbl} in {nm}?\n\nThe NOAA GFS forecast (run {run:%-d %b}) shows wind gusts up to about {top:.0f} km/h over land in {nm} on {lbl}. Forecasts can still change.\n\nHow windy is it where you are? 👇 Live wind map 👉 windrova.com (link in bio)\n\n#wind #storm #weather #windstorm #weathertok {TAGS[nm]}"
        else:
            a, when = B.field('t', at=ts); mul = 1; var = 't'
            v = np.where(lm, a[box], np.nan); low = float(np.nanmin(v))
            q = f'Freezing {lbl} in {nm}?'; ans = f'Coldest spot about {low:.0f}°C'
            cap = f"🥶 Freezing {lbl} in {nm}?\n\nThe NOAA GFS forecast (run {run:%-d %b}) shows temperatures down to about {low:.0f}°C over land in {nm} on {lbl}. Forecasts can still change.\n\nHow cold is it where you are? 👇 Live temperature map 👉 windrova.com (link in bio)\n\n#cold #winter #weather #coldwave #weathertok {TAGS[nm]}"
        name = f'{day:%Y-%m-%d}.mp4'; p = os.path.join(OUT, name)
        story.make(kind, B.geo, [a], [lbl], VIEW[nm][0], VIEW[nm][1], q, ans, f'Forecast for {lbl} · can still change', f'NOAA GFS forecast · run {run:%-d %b}', p,
                   half=VIEW[nm][2], wide=1.35, marks=[])
        out.append({'date': f'{day:%Y-%m-%d}', 'file': name, 'title': q, 'instagram': cap,
                    'tiktok': cap.split('\n\n')[0] + ' Live map: windrova.com #weathertok #weather ' + TAGS[nm]})
        print('ok', name, q, ans, when)
    except Exception as e:
        print('failed', i, kind, nm, repr(e))
json.dump(out, open(os.path.join(OUT, 'week.json'), 'w'), ensure_ascii=False, indent=1)
