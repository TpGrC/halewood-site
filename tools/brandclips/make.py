"""Daily automatic clips for Sidegust and L'Essence de Nina. Each run makes one 9:16 video,
saves it under assets/social/<brand>/ (public on halewoodsystems.com) and drops a post into
tools/autopost/queue/<brand>/ so the auto-poster publishes it.

python make.py sidegust        live crosswind/ice forecast on a famous truck route (Open-Meteo)
python make.py lessencedenina  one summer product from the shop, photo slideshow
TEST=1 uses built-in sample data and writes to /tmp."""
import sys, os, json, math, random, datetime, subprocess, tempfile, pathlib, io
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / 'tools' / 'brandclips'
TEST = os.environ.get('TEST') == '1'
W, H, FPS = 1080, 1920, 30
NOW = datetime.datetime.now(datetime.timezone.utc)
STAMP = NOW.strftime('%Y%m%d-%H%M')


def F(name, size): return ImageFont.truetype(str(HERE / 'fonts' / name), size)


def wrap(d, text, font, wmax):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= wmax: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3


def encode(frames_dir, out, n):
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{frames_dir}/%04d.jpg',
                    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-movflags', '+faststart', str(out)], check=True)


# =============================== SIDEGUST ===============================
def routes():
    src = (ROOT / 'tools' / 'sidegust_routes.py').read_text().split('R = [', 1)[1].split('\n]', 1)[0]
    return eval('[' + src + ']')


def sidegust_data(r):
    slug, name, a, alat, alon, b, blat, blon, txt = r
    pts = [(alat + (blat - alat) * f, alon + (blon - alon) * f) for f in (0, .25, .5, .75, 1)]
    if TEST:
        rnd = random.Random(slug)
        hours = [[rnd.uniform(25, 85) for _ in range(24)] for _ in pts]; temps = [[rnd.uniform(-6, 8) for _ in range(24)] for _ in pts]
    else:
        q = {'latitude': ','.join(f'{p[0]:.3f}' for p in pts), 'longitude': ','.join(f'{p[1]:.3f}' for p in pts),
             'hourly': 'wind_gusts_10m,temperature_2m', 'forecast_days': 2, 'timezone': 'UTC'}
        js = requests.get('https://api.open-meteo.com/v1/forecast', params=q, timeout=60).json()
        js = js if isinstance(js, list) else [js]
        h0 = NOW.hour
        hours = [j['hourly']['wind_gusts_10m'][h0:h0 + 24] for j in js]; temps = [j['hourly']['temperature_2m'][h0:h0 + 24] for j in js]
    route_max = [max(h[i] for h in hours) for i in range(24)]
    worst_i = int(np.argmax(route_max)); best_i = int(np.argmin([max(route_max[i:i + 4]) for i in range(21)]))
    seg = int(np.argmax([max(h) for h in hours])); icy = min(min(t) for t in temps)
    return dict(slug=slug, name=name, a=a, b=b, gust=round(max(route_max)), worst=(NOW + datetime.timedelta(hours=worst_i)).strftime('%H:00'),
                best=(NOW + datetime.timedelta(hours=best_i)).strftime('%H:00'), best_gust=round(max(route_max[best_i:best_i + 4])),
                seg=['near ' + a, 'on the first stretch', 'midway', 'on the last stretch', 'near ' + b][seg], icy=icy, curve=route_max)


def sidegust(out):
    rs = routes(); r = rs[(NOW.timetuple().tm_yday + NOW.hour // 12) % len(rs)]; k = sidegust_data(r)
    danger = k['gust'] >= 70; warn = k['gust'] >= 50
    col = (255, 77, 77) if danger else (255, 170, 40) if warn else (60, 200, 140)
    verdict = 'DANGEROUS CROSSWIND' if danger else 'STRONG GUSTS' if warn else 'CALM WINDS'
    bg = Image.new('RGB', (W, H), (10, 13, 18)); gd = ImageDraw.Draw(bg)
    for y in range(H): gd.line([(0, y), (W, y)], fill=(10 + y // 90, 13 + y // 80, 18 + y // 50))
    bold, med = lambda s: F('Poppins-Bold.ttf', s), lambda s: F('Poppins-Medium.ttf', s)
    n = FPS * 11; tmp = tempfile.mkdtemp()
    curve = np.array(k['curve']); cmax = max(90, curve.max() + 5)
    for f in range(n):
        t = f / FPS; im = bg.copy(); d = ImageDraw.Draw(im)
        d.text((W / 2, 150), 'SIDEGUST', font=bold(54), fill=(130, 150, 175), anchor='mm')
        d.text((W / 2, 215), 'truck weather, next 24 h', font=med(34), fill=(110, 125, 150), anchor='mm')
        a = ease(t / .6)
        ls = wrap(d, k['name'], bold(92), 960); y = 360
        for s in ls: d.text((W / 2, y + (1 - a) * 40), s, font=bold(92), fill=(255, 255, 255), anchor='mm'); y += 100
        d.text((W / 2, y + 10), f"{k['a']}  –  {k['b']}", font=med(44), fill=(170, 185, 205), anchor='mm')
        if t > .8:  # big number
            a = ease((t - .8) / .7); val = int(k['gust'] * a)
            d.text((W / 2, 760), f'{val}', font=bold(300), fill=col, anchor='mm')
            d.text((W / 2, 920), 'km/h max gusts', font=med(52), fill=(220, 228, 240), anchor='mm')
            tw = d.textlength(verdict, font=bold(46)); d.rounded_rectangle([W / 2 - tw / 2 - 34, 985, W / 2 + tw / 2 + 34, 1065], radius=40, fill=col)
            d.text((W / 2, 1025), verdict, font=bold(46), fill=(10, 13, 18), anchor='mm')
        if t > 2.2:  # curve
            a = ease((t - 2.2) / 1.6); x0, x1, y0, y1 = 110, 970, 1440, 1150
            d.line([(x0, y0), (x1, y0)], fill=(60, 72, 90), width=3)
            for lim, lc in ((50, (255, 170, 40)), (70, (255, 77, 77))):
                yy = y0 - (y0 - y1) * lim / cmax; d.line([(x0, yy), (x1, yy)], fill=lc + (), width=2)
                d.text((x1 + 8, yy), f'{lim}', font=med(26), fill=lc, anchor='lm')
            m = max(2, int(24 * a)); pts = [(x0 + (x1 - x0) * i / 23, y0 - (y0 - y1) * curve[i] / cmax) for i in range(m)]
            d.line(pts, fill=(255, 255, 255), width=7, joint='curve')
            for i, lab in ((0, 'now'), (12, '+12 h'), (23, '+24 h')): d.text((x0 + (x1 - x0) * i / 23, y0 + 36), lab, font=med(28), fill=(130, 145, 170), anchor='mm')
        if t > 4.2:
            a = ease((t - 4.2) / .6); d.rounded_rectangle([90, 1530 + (1 - a) * 30, 990, 1680 + (1 - a) * 30], radius=36, fill=(22, 28, 38))
            d.text((W / 2, 1578 + (1 - a) * 30), f"Worst at {k['worst']} UTC, {k['seg']}", font=med(38), fill=(235, 240, 248), anchor='mm')
            d.text((W / 2, 1636 + (1 - a) * 30), f"Safest window: leave {k['best']} UTC", font=bold(42), fill=(60, 200, 140), anchor='mm')
        if t > 6.5:
            a = ease((t - 6.5) / .5); tw = d.textlength('sidegust.com', font=bold(56))
            d.rounded_rectangle([W / 2 - tw / 2 - 44, 1745, W / 2 + tw / 2 + 44, 1845], radius=50, fill=(255, 255, 255) if a > .5 else (60, 70, 85))
            d.text((W / 2, 1795), 'sidegust.com', font=bold(56), fill=(10, 13, 18), anchor='mm')
        im.save(f'{tmp}/{f:04d}.jpg', quality=90)
    encode(tmp, out, n)
    icy = ' Temperatures drop below 0 °C, watch for black ice.' if k['icy'] < 0.5 else ''
    text = (f"🚛 {k['name']} ({k['a']} → {k['b']}): crosswind gusts up to {k['gust']} km/h in the next 24 hours, worst around {k['worst']} UTC {k['seg']}."
            f"{icy}\n\nSafest time to leave: {k['best']} UTC (gusts under {k['best_gust']} km/h).\n\n"
            "Check your own route hour by hour before you drive 👉 sidegust.com\n\n#trucking #truckdriver #crosswind #roadsafety #logistics #trucker #weather #Sidegust")
    return dict(title=f"{k['name']}: {k['gust']} km/h crosswind for trucks", text=text,
                linkedin=text.replace('#trucker #weather', '#transport #fleetmanagement'), tags=['trucking', 'crosswind', 'truck weather', k['name']])


# =============================== L'ESSENCE DE NINA ===============================
def shop_product():
    if TEST:
        p = json.load(open('/tmp/lessence_sample.json')); return p
    js = requests.get('https://lessencedenina.com/collections/summer/products.json', params={'limit': 250}, timeout=60).json()['products']
    js = [p for p in js if len(p.get('images', [])) >= 2 and any(v.get('available') for v in p['variants'])]
    hist_f = HERE / 'used.json'; used = json.loads(hist_f.read_text()) if hist_f.exists() else []
    fresh = [p for p in js if p['handle'] not in used] or js
    p = random.Random(STAMP).choice(fresh); used = (used + [p['handle']])[-120:]; hist_f.write_text(json.dumps(used))
    return p


def lessence(out):
    p = shop_product(); imgs = []
    for im in p['images'][:4]:
        b = open(im['src'], 'rb').read() if TEST else requests.get(im['src'], timeout=60).content
        imgs.append(Image.open(io.BytesIO(b)).convert('RGB'))
    v = p['variants'][0]; price, cmp = float(v['price']), float(v.get('compare_at_price') or 0)
    off = round((1 - price / cmp) * 100) if cmp > price else 0
    title = p['title'].replace(' (Plus Size)', '')
    serif, serif_i, sans = lambda s: F('Cardo-Regular.ttf', s), lambda s: F('Cardo-Italic.ttf', s), lambda s: F('DMSans.ttf', s)
    per = 2.6; n = int(FPS * (per * len(imgs) + 2.8)); tmp = tempfile.mkdtemp()
    cream, ink, rose = (248, 243, 236), (34, 28, 26), (176, 112, 96)

    def cover(img, z, dx):
        s = max(W / img.width, H / img.height) * z; im = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
        x = (im.width - W) / 2 + dx * (im.width - W) / 2; y = (im.height - H) / 2
        return im.crop((int(x), int(y), int(x) + W, int(y) + H))

    for f in range(n):
        t = f / FPS; i = min(int(t // per), len(imgs) - 1); lt = t - i * per
        if t < per * len(imgs):
            fr = cover(imgs[i], 1.04 + .06 * lt / per, (.5 - lt / per) * (1 if i % 2 else -1) * .5)
            if lt > per - .35 and i + 1 < len(imgs):
                nx = cover(imgs[i + 1], 1.04, 0); fr = Image.blend(fr, nx, (lt - (per - .35)) / .35)
            sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rectangle([0, H - 700, W, H], fill=215); ImageDraw.Draw(sh).rectangle([0, 0, W, 130], fill=110); sh = sh.filter(ImageFilter.GaussianBlur(120))
            fr = Image.composite(Image.new('RGB', (W, H), (20, 14, 12)), fr, sh); d = ImageDraw.Draw(fr)
            d.text((W / 2, 120), "L'ESSENCE DE NINA", font=sans(40), fill=(255, 255, 255), anchor='mm')
            a = ease(t / .8); ls = wrap(d, title, serif(78), 940); y = H - 470 - (len(ls) - 1) * 44 + (1 - a) * 40
            for s in ls: d.text((W / 2, y), s, font=serif(78), fill=(255, 255, 255), anchor='mm'); y += 88
            tag = f'Summer Sale · {off}% off' if off >= 10 else 'New summer arrival'
            d.text((W / 2, y + 30), tag, font=serif_i(54), fill=(246, 214, 200), anchor='mm')
            d.text((W / 2, H - 150), 'Free shipping over A$99  ·  lessencedenina.com', font=sans(36), fill=(235, 230, 225), anchor='mm')
        else:  # end card
            lt = t - per * len(imgs); fr = Image.new('RGB', (W, H), cream); d = ImageDraw.Draw(fr); a = ease(lt / .8)
            th = cover(imgs[0], 1, 0).resize((620, 1102)); fr.paste(th, (230, 190))
            d.text((W / 2, 1420 + (1 - a) * 30), "L'Essence de Nina", font=serif(96), fill=ink, anchor='mm')
            d.text((W / 2, 1520), 'Elegant summer dresses & more', font=serif_i(50), fill=rose, anchor='mm')
            tw = d.textlength('SHOP NOW  ·  lessencedenina.com', font=sans(38))
            d.rounded_rectangle([W / 2 - tw / 2 - 40, 1610, W / 2 + tw / 2 + 40, 1700], radius=45, fill=ink)
            d.text((W / 2, 1655), 'SHOP NOW  ·  lessencedenina.com', font=sans(38), fill=cream, anchor='mm')
        fr.save(f'{tmp}/{f:04d}.jpg', quality=90)
    encode(tmp, out, n)
    url = f"https://lessencedenina.com/products/{p['handle']}"
    hook = random.Random(STAMP).choice(['Your new favourite summer look ☀️', 'Made for warm days and long evenings 🌸', 'Summer wardrobe, sorted ✨', 'The one you will wear all summer 💛'])
    sale = f' Now {off}% off in our Summer Sale.' if off >= 10 else ''
    base = f"{hook}\n\n{title}.{sale}\n\nFree shipping on orders over A$99."
    tags = '#summerdress #summerfashion #womensfashion #ootd #dress #fashion #australiafashion #nzfashion #LEssenceDeNina'
    return dict(title=f"{title} | L'Essence de Nina", facebook=f"{base}\n\nShop it 👉 {url}\n\n{tags}",
                instagram=f"{base}\n\nShop via the link in bio 🛍️\n\n{tags}", youtube=f"{base}\n\nShop: {url}\n\n{tags}",
                text=f"{base}\n\n{url}", tags=['summer dress', 'womens fashion', 'summer outfit'])


def main(brand):
    out = (pathlib.Path('/tmp') if TEST else ROOT / 'assets' / 'social' / brand) / f'{STAMP}.mp4'
    meta = {'sidegust': sidegust, 'lessencedenina': lessence}[brand](out)
    meta['video'] = f'https://halewoodsystems.com/assets/social/{brand}/{out.name}'
    meta['when'] = (NOW + datetime.timedelta(minutes=10)).strftime('%Y-%m-%dT%H:%M:%SZ')
    q = (pathlib.Path('/tmp') if TEST else ROOT / 'tools' / 'autopost' / 'queue' / brand) / f'{STAMP}.json'
    q.parent.mkdir(parents=True, exist_ok=True); q.write_text(json.dumps(meta, indent=1, ensure_ascii=False))
    # keep only the 20 newest clips in the repo
    if not TEST:
        for old in sorted((ROOT / 'assets' / 'social' / brand).glob('*.mp4'))[:-20]: old.unlink()
    print(out, q)


if __name__ == '__main__':
    main(sys.argv[1])
