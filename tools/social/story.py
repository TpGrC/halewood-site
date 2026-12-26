"""Animated, designed weather story (1080x1920): one question, one clean map that zooms to the place, falling snow /
rain / wind on top, one answer in plain words. Used by build.py for rain, wind, waves, snow, temperature, cyclones and quakes."""
import os, math, subprocess, tempfile
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, LEN = 1080, 1920, 30, 11
CX, CY, CW, CH = 50, 640, 980, 800   # map card
NAVY = (16, 36, 74)


def font(sz, wght=700):
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'Fredoka.ttf'), sz)
    f.set_variation_by_axes([wght, 100]) if f.get_variation_axes()[0]['name'] in (b'Weight', 'Weight') else f.set_variation_by_axes([100, wght])
    return f


# sky top, sky bottom, sea, land, bands [(from value, colour)], legend unit + labels, particle style
T = {
    'rain':  dict(sky=((38, 92, 168), (112, 178, 226)), sea=(205, 226, 240), land=(244, 243, 236), bands=[(.5, (168, 212, 245)), (2, (98, 168, 232)), (6, (44, 112, 208)), (12, (92, 62, 190)), (22, (206, 44, 130))], leg=['light', 'heavy', 'extreme'], fx='rain'),
    'storm': dict(sky=((30, 110, 122), (128, 204, 196)), sea=(208, 232, 234), land=(244, 243, 236), bands=[(45, (190, 230, 190)), (65, (250, 218, 112)), (85, (247, 160, 62)), (105, (232, 84, 60)), (130, (164, 34, 110))], leg=['windy', 'storm', 'violent'], fx='wind'),
    'waves': dict(sky=((14, 76, 140), (84, 184, 216)), sea=(214, 236, 246), land=(244, 243, 236), bands=[(2, (160, 214, 240)), (4, (88, 170, 226)), (6, (42, 112, 200)), (8, (84, 60, 180)), (10, (206, 48, 128))], leg=['small', 'big', 'huge'], fx='wave'),
    'snow':  dict(sky=((52, 92, 172), (156, 196, 236)), sea=(212, 224, 236), land=(116, 156, 124), bands=[(.02, (166, 196, 226)), (.08, (196, 218, 240)), (.2, (222, 236, 250)), (.5, (255, 255, 255))], leg=['dusting', 'snow', 'deep snow'], fx='snow'),
    'temp':  dict(sky=((226, 104, 62), (252, 190, 98)), sea=(214, 230, 240), land=(244, 243, 236), bands=[(-90, (96, 60, 170)), (-25, (62, 104, 214)), (-10, (110, 176, 236)), (0, (176, 220, 226)), (10, (196, 226, 150)), (20, (252, 214, 98)), (30, (246, 142, 56)), (38, (214, 50, 48))], leg=['freezing', 'mild', 'hot'], fx=None),
    'quake': dict(sky=((108, 40, 62), (226, 116, 84)), sea=(208, 224, 236), land=(244, 243, 236), bands=[], leg=None, fx=None),
}
T['alert'] = dict(sky=((150, 44, 44), (240, 146, 84)), sea=(208, 226, 240), land=(238, 238, 232), bands=[], leg=None, fx=None)
T['space'] = dict(T['alert'], sky=((6, 10, 30), (38, 62, 120)), fx='star')
T['world'] = dict(T['alert'], sky=((30, 52, 104), (96, 150, 206)))
T['heat'] = dict(T['temp'])
T['cyclone'] = dict(T['storm'], sky=((58, 44, 112), (150, 124, 200)))


class Geo:
    """Equirectangular view with cos(lat) correction; px = pixel size of the whole wide picture."""
    def __init__(s, lon, lat, half, w, h):
        k = math.cos(math.radians(max(-70, min(70, lat)))); s.w, s.h = w, h
        s.dx = 2 * half / w; s.dy = s.dx * k
        s.lo0 = lon - half; s.la1 = min(88, max(lat + s.dy * h / 2, -88 + s.dy * h))
    def xy(s, lon, lat):
        c = s.lo0 + s.dx * s.w / 2; lon = c + (lon - c + 180) % 360 - 180
        return (lon - s.lo0) / s.dx, (s.la1 - lat) / s.dy
    def ring(s, r):
        a = np.asarray([p[:2] for p in r], dtype=np.float64); c = s.lo0 + s.dx * s.w / 2
        base = c + (a[0, 0] - c + 180) % 360 - 180; lon = a[:, 0] - a[0, 0] + base
        return np.stack([(lon - s.lo0) / s.dx, (s.la1 - a[:, 1]) / s.dy], 1)


def rings(f):
    g = f['geometry']; return [g['coordinates'][0]] if g['type'] == 'Polygon' else [p[0] for p in g['coordinates']]


def maps(kind, fields, g, geo, lab=30, pins=(), paint=(), names=None):
    """One finished map picture per forecast hour."""
    th = T[kind]; polys = []
    for f in geo('admin_0_countries')['features']:
        for r in rings(f):
            p = g.ring(r)
            if len(p) > 2 and p[:, 0].max() > 0 and p[:, 0].min() < g.w and p[:, 1].max() > 0 and p[:, 1].min() < g.h: polys.append((p * 8).astype(np.int32).reshape(-1, 1, 2))
    base = np.empty((g.h, g.w, 3), np.uint8); base[:] = th['sea']; mask = np.zeros((g.h, g.w), np.uint8)
    for p in polys: cv2.fillPoly(base, [p], th['land'], cv2.LINE_AA, 3); cv2.fillPoly(mask, [p], 255, cv2.LINE_8, 3)
    for rs, c in paint:
        for q in rs:
            p = (g.ring(q) * 8).astype(np.int32).reshape(-1, 1, 2); cv2.fillPoly(base, [p], c, cv2.LINE_AA, 3); cv2.polylines(base, [p], True, (90, 108, 132), 2, cv2.LINE_AA, 3)
    if kind == 'quake':   # state and province lines help people find themselves
        for f in geo('admin_1_states_provinces')['features']:
            cv2.polylines(base, [(g.ring(r) * 8).astype(np.int32).reshape(-1, 1, 2) for r in rings(f)], True, (178, 186, 198), 2, cv2.LINE_AA, 3)
    out = []
    for a in fields or [None]:
        im = base.copy()
        if a is not None:
            xs = ((g.lo0 + (np.arange(g.w) + .5) * g.dx) % 360 * 2).astype(np.float32); ys = ((90 - (g.la1 - (np.arange(g.h) + .5) * g.dy)) * 2).astype(np.float32)
            b = np.nan_to_num(np.concatenate([a, a[:, :2]], 1), nan=0).astype(np.float32); b = cv2.GaussianBlur(b, (3, 3), 0) if kind != 'waves' else b
            v = cv2.remap(b, np.tile(xs, (g.h, 1)), np.tile(ys[:, None], (1, g.w)), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
            for lo, c in th['bands']:
                m = v >= lo
                if kind == 'waves': m &= mask == 0
                if kind in ('snow', 'temp'): m &= mask > 0
                im[m] = c
            im = cv2.GaussianBlur(im, (3, 3), 0)
        cv2.polylines(im, polys, True, (90, 108, 132), 2, cv2.LINE_AA, 3)
        out.append(im)
    # country names
    pil = Image.new('RGBA', (g.w, g.h), (0, 0, 0, 0)); d = ImageDraw.Draw(pil); used = [(x - 130, y - 120, x + 130, y + 40) for x, y in pins]
    for lo, la, t in names or []:
        x, y = g.xy(lo, la)
        if any(abs(x - q[0]) < lab * 1.7 and abs(y - q[1]) < lab * 1.1 for q in used): continue
        used.append((x, y, x, y)); d.text((x, y), t, font=font(lab, 600), fill=(40, 56, 84, 235), anchor='mm', stroke_width=4, stroke_fill=(255, 255, 255, 190))
    fs = [] if names is not None else sorted(geo('admin_0_countries')['features'], key=lambda f: f['properties'].get('LABELRANK') or 9)
    for f in fs:
        p = f['properties']; x, y = g.xy(p.get('LABEL_X') or 0, p.get('LABEL_Y') or 0); nm = {'United States of America': 'USA'}.get(p.get('NAME'), p.get('NAME') or '')
        fo = font(lab, 500); tw = d.textlength(nm, font=fo); bx = (x - tw / 2 - 10, y - lab * .8, x + tw / 2 + 10, y + lab * .8)
        if bx[0] < 0 or bx[2] > g.w or bx[1] < 0 or bx[3] > g.h or any(bx[0] < u[2] and bx[2] > u[0] and bx[1] < u[3] and bx[3] > u[1] for u in used): continue
        area = max((np.ptp(g.ring(r)[:, 0]) for r in rings(f)), default=0)
        if area < tw * .8: continue
        used.append(bx); d.text((x, y), nm, font=fo, fill=(40, 56, 84, 235), anchor='mm', stroke_width=4, stroke_fill=(255, 255, 255, 190))
    lab = np.asarray(pil); al = lab[..., 3:].astype(np.float32) / 255
    return [np.clip(im * (1 - al) + lab[..., :3] * al, 0, 255).astype(np.uint8) for im in out]


def borders(photos, g, geo):
    """thin country lines over satellite pictures"""
    ps = [(g.ring(r) * 8).astype(np.int32).reshape(-1, 1, 2) for f in geo('admin_0_countries')['features'] for r in rings(f)]; out = []
    for a in photos:
        b = a.copy(); cv2.polylines(b, ps, True, (255, 246, 190), 2, cv2.LINE_AA, 3); out.append(cv2.addWeighted(b, .6, a, .4, 0))
    return out


def fit(d, text, wmax, size, wght=700, low=40):
    while size > low and d.textlength(text, font=font(size, wght)) > wmax: size -= 2
    return font(size, wght)


def two_lines(d, text, wmax, size):
    ws = text.split(); best = None
    for i in range(1, len(ws)):
        a, b = ' '.join(ws[:i]), ' '.join(ws[i:]); m = max(d.textlength(a, font=font(size)), d.textlength(b, font=font(size)))
        if best is None or m < best[0]: best = (m, a, b)
    return [text] if best is None else [best[1], best[2]]


def cloud(d, x, y, s, c):
    for dx, dy, r in ((-1.5, .1, .62), (-.7, -.35, .85), (.3, -.5, 1), (1.2, -.1, .75), (1.9, .2, .5)): d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=c)
    d.rounded_rectangle([x - 2.1 * s, y, x + 2.4 * s, y + .7 * s], radius=.35 * s, fill=c)


def backdrop(kind, question, answer, fact, src, legend=True):
    th = T[kind]; a, b = np.array(th['sky'][0], float), np.array(th['sky'][1], float)
    t = np.linspace(0, 1, H)[:, None, None]; im = Image.fromarray(np.broadcast_to(a + (b - a) * t, (H, W, 3)).astype(np.uint8)).convert('RGBA')
    l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    if th['fx'] in ('rain', 'snow', 'wind'):
        for x, y, s, o in ((60, 90, 120, 46), (430, 40, 150, 60), (860, 90, 140, 46), (1060, 210, 90, 34)): cloud(d, x, y, s, (255, 255, 255, o))
    im = Image.alpha_composite(im, l)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rounded_rectangle([CX, CY + 14, CX + CW, CY + CH + 14], radius=46, fill=(8, 20, 48, 110)); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im); d.rounded_rectangle([CX - 10, CY - 10, CX + CW + 10, CY + CH + 10], radius=54, fill=(255, 255, 255, 255))
    base = np.asarray(im.convert('RGB')); im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # words go on their own layer, above the weather
    # question
    size = 112
    while True:
        ls = two_lines(d, question, 940, size)
        if max(d.textlength(s, font=font(size)) for s in ls) <= 940 or size < 60: break
        size -= 4
    y = 425 - (len(ls) - 1) * size * .55
    for s in ls:
        d.text((W / 2, y + 6), s, font=font(size), fill=NAVY + (120,), anchor='mm'); d.text((W / 2, y), s, font=font(size), fill='white', anchor='mm'); y += size * 1.08
    # answer
    d.text((70, 1512), answer, font=fit(d, answer, 860, 74), fill='white', anchor='lm')
    d.text((70, 1586), fact, font=fit(d, fact, 850, 44, 500, 30), fill=(255, 255, 255, 235), anchor='lm')
    f = font(40, 600); tw = d.textlength('windrova.com', font=f); d.rounded_rectangle([66, 1626, 66 + tw + 52, 1690], radius=32, fill='white'); d.text((92, 1658), 'windrova.com', font=f, fill=NAVY, anchor='lm')
    d.text((66 + tw + 74, 1658), src, font=font(26, 500), fill=(255, 255, 255, 215), anchor='lm')
    return base, np.asarray(im)


def over(dst, rgba, x, y, k=1.):
    """alpha paste of a small RGBA picture, clipped to the frame"""
    h, w = rgba.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:].astype(np.float32) * (k / 255); r = dst[y0:y1, x0:x1]
    r[:] = (r * (1 - a) + s[..., :3] * a).astype(np.uint8)


def pill(text, sz=46, fg='white', bg=(214, 40, 84), pad=26):
    f = font(sz, 700); d = ImageDraw.Draw(Image.new('L', (4, 4))); w = int(d.textlength(text, font=f)) + 2 * pad; h = int(sz * 1.7)
    im = Image.new('RGBA', (w, h + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=bg); d.text((w / 2, h / 2), text, font=f, fill=fg, anchor='mm'); return np.asarray(im)


def keys(leg):
    f = font(28, 500); d = ImageDraw.Draw(Image.new('L', (4, 4))); w = int(sum(d.textlength(t, font=f) + 72 for _, t in leg)) + 24
    im = Image.new('RGBA', (w, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, 63], radius=22, fill=(255, 255, 255, 235)); x = 22
    for c, t in leg: d.ellipse([x, 18, x + 28, 46], fill=c); d.text((x + 38, 32), t, font=f, fill=NAVY, anchor='lm'); x += d.textlength(t, font=f) + 72
    return np.asarray(im)


def legend(kind):
    th = T[kind]; cs = [c for _, c in th['bands']]; im = Image.new('RGBA', (430, 92), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 429, 91], radius=24, fill=(255, 255, 255, 235)); w = 382 / len(cs)
    for i, c in enumerate(cs): d.rectangle([24 + i * w, 18, 24 + (i + 1) * w, 42], fill=c, outline=(150, 164, 184))
    for t, x, an in zip(th['leg'], (24, 215, 406), ('lm', 'mm', 'rm')): d.text((x, 64), t, font=font(26, 500), fill=NAVY, anchor=an)
    return np.asarray(im)


class FX:
    def __init__(s, kind):
        r = np.random.default_rng(7); n = {'rain': 260, 'snow': 230, 'wind': 90, 'star': 130}.get(kind, 0); s.k = kind; s.x = r.uniform(0, W, n); s.y = r.uniform(0, H, n); s.z = r.uniform(.35, 1, n); s.p = r.uniform(0, 6.28, n)
    def draw(s, im, t):
        if s.k == 'wave':
            for i, (c, y0, am, sp) in enumerate((((30, 104, 176), 1760, 26, 70), ((20, 82, 152), 1800, 24, -95), ((12, 60, 122), 1845, 20, 130))):
                xs = np.arange(-20, W + 40, 20); ys = y0 + am * np.sin((xs + t * sp * 2) / 95 + i) + 8 * np.sin((xs - t * sp) / 41)
                cv2.fillPoly(im, [np.concatenate([np.stack([xs, ys], 1), [[W + 40, H], [-20, H]]]).astype(np.int32)], c, cv2.LINE_AA)
            return
        if s.k == 'star':
            for x, y, z, p in zip(s.x, s.y, s.z, s.p):
                if not (CY - 14 < y < CY + CH + 14): b = int(90 + 130 * z * (.5 + .5 * math.sin(t * 2 + p))); cv2.circle(im, (int(x), int(y)), 1 + int(z * 2.6), (b, b, min(255, b + 25)), -1, cv2.LINE_AA)
            return
        if not len(s.x): return
        lay = im.copy()
        for x, y, z, p in zip(s.x, s.y, s.z, s.p):
            if s.k == 'rain':
                yy = (y + t * 1500 * z) % (H + 120) - 60; xx = (x - t * 260 * z) % W; cv2.line(lay, (int(xx), int(yy)), (int(xx + 8 * z), int(yy - 46 * z)), (232, 244, 255), 2 if z < .8 else 3, cv2.LINE_AA)
            elif s.k == 'snow':
                yy = (y + t * 210 * z) % (H + 60) - 30; xx = (x + 34 * math.sin(t * 1.1 + p)) % W; cv2.circle(lay, (int(xx * 16), int(yy * 16)), int(11 * z * 16), (255, 255, 255), -1, cv2.LINE_AA, 4)
            else:
                xx = (x + t * 1250 * z) % (W + 500) - 250; q = np.arange(0, 1.01, .1); pts = np.stack([xx - q * 230 * z, y + 14 * np.sin(q * 5 + p + t * 3)], 1).astype(np.int32); cv2.polylines(lay, [pts], False, (255, 255, 255), 2 if z < .8 else 4, cv2.LINE_AA)
        cv2.addWeighted(lay, {'rain': .5, 'snow': .92, 'wind': .5}[s.k], im, 1 - {'rain': .5, 'snow': .92, 'wind': .5}[s.k], 0, im)


ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else 1 - (1 - x) ** 3
def pop(x): return 0 if x <= 0 else 1 if x >= 1 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


SOUND = {'rain': 'anoisesrc=color=pink:amplitude=0.35,highpass=f=500,lowpass=f=7000', 'storm': 'anoisesrc=color=brown:amplitude=0.9,bandpass=f=420:w=500,tremolo=f=0.23:d=0.6', 'snow': 'anoisesrc=color=brown:amplitude=0.5,bandpass=f=300:w=300,tremolo=f=0.15:d=0.5', 'waves': 'anoisesrc=color=pink:amplitude=0.6,lowpass=f=1500,tremolo=f=0.2:d=0.85'}
SOUND['cyclone'] = SOUND['storm']


def make(kind, geo, fields, times, lon, lat, question, answer, fact, src, out, half=17, wide=2.3, marks=None, still=None, paint=(), names=None, leg=None, photos=None, lines=True, reveal=0):
    """fields: list of 0.5 degree arrays (now first), times: their captions; marks: [(lon, lat, label)]"""
    th = T[kind]; marks = marks if marks is not None else [(lon, lat, '')]
    g = Geo(lon, lat, half * wide, 1900, int(1900 * CH / CW)); M = (borders(photos, g, geo) if lines else photos) if photos else maps(kind, fields, g, geo, int(30 * min(2, 2.2 / wide)), [g.xy(a, b) for a, b, _ in marks], paint, names); fx = FX(th['fx']); bg, words = backdrop(kind, question, answer, fact, src)
    m = Image.new('L', (CW, CH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, CW - 1, CH - 1], radius=40, fill=255); m = np.asarray(m)[..., None].astype(np.float32) / 255
    pins = [(g.xy(a, b), pill(c) if c else None) for a, b, c in marks]; chips = [pill(c, 34, NAVY, (255, 255, 255, 240), 22) for c in times]; leg = keys(leg) if leg else legend(kind) if th['leg'] and fields else None
    waits = [backdrop(kind, question, f'Answer in {n}...', 'Look at the shapes and the colours', src)[1] for n in (3, 2, 1)] if reveal else []
    lx, ly = g.xy(lon, lat); z0 = CW / g.w

    def frame(i):
        t = i / FPS; im = bg.copy(); e = ease((t - .5) / 1.6); z = z0 * (wide * .98) ** e * (1 + .006 * t)
        cx = g.w / 2 + (lx - g.w / 2) * e; cy = g.h / 2 + (ly - g.h / 2) * e; hw, hh = CW / z / 2, CH / z / 2; cx = min(max(cx, hw), g.w - hw); cy = min(max(cy, hh), g.h - hh)
        A = np.float32([[z, 0, CW / 2 - cx * z], [0, z, CH / 2 - cy * z]])
        s = ((t * (len(M) + 2) / 5.4) % (len(M) + 2) if photos else max(0, (t - 4) / 5.2 * (len(M) - 1))) if len(M) > 1 else 0; s = min(len(M) - 1, s); k = int(s); fr = s - k
        warp = lambda q: cv2.warpAffine(q, A, (CW, CH), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        c = warp(M[k]); c = cv2.addWeighted(c, 1 - fr, warp(M[k + 1]), fr, 0) if fr > .01 else c
        for n, ((px, py), lab) in enumerate(pins if not reveal or t > reveal else []):
            x, y = px * z + A[0, 2], py * z + A[1, 2]; p = pop((t - max(1.7, reveal) - .35 * n) / .45)
            if p <= 0: continue
            for q in (0, .5):
                w = (t * .8 + q) % 1; lay = c.copy(); cv2.circle(lay, (int(x), int(y)), int(20 + 80 * w), (214, 40, 84), 6, cv2.LINE_AA); cv2.addWeighted(lay, .75 * (1 - w), c, 1 - .75 * (1 - w), 0, c)
            cv2.circle(c, (int(x), int(y)), int(20 * p), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(c, (int(x), int(y)), int(13 * p), (214, 40, 84), -1, cv2.LINE_AA)
            if lab is not None:
                s2 = cv2.resize(lab, None, fx=p, fy=p, interpolation=cv2.INTER_AREA) if p != 1 else lab; ty = y - 44 - s2.shape[0]; over(c, s2, min(max(16, x - s2.shape[1] / 2), CW - s2.shape[1] - 16), ty if ty > 90 else y + 40)
        if chips: over(c, chips[min(len(chips) - 1, int(s + .5))], 22, 22)
        if leg is not None: over(c, leg, 22, CH - 22 - leg.shape[0])
        r = im[CY:CY + CH, CX:CX + CW]; r[:] = (r * (1 - m) + c * m).astype(np.uint8); zones = [(slice(300, 590), slice(40, 1040)), (slice(1465, 1700), slice(50, 960))]; keep = [im[q].copy() for q in zones]; fx.draw(im, t); wd = words if t >= reveal else waits[max(0, min(2, int(3 - (reveal - t) / (reveal / 3))))]
        if fx.k not in ('wave', 'star'):   # calm weather behind the words, so they stay easy to read
            for q, o in zip(zones, keep): im[q] = cv2.addWeighted(o, .78, im[q], .22, 0)
        over(im, wd[220:CY], 0, 220); over(im, wd[CY + CH:1720], 0, CY + CH); return im

    if still:
        for n, t in enumerate(still): cv2.imwrite(f'{out}.{n}.png', frame(int(t * FPS))[..., ::-1])
        return
    part = out + '.part.mp4'; snd = SOUND.get(kind, 'anullsrc=r=44100:cl=stereo')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-f', 'lavfi', '-i', snd, '-t', str(LEN),
                          '-af', f'afade=t=in:d=0.8,afade=t=out:st={LEN - 1}:d=1,volume=0.7', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-ac', '2', '-ar', '44100', '-movflags', '+faststart', part], stdin=subprocess.PIPE)
    for i in range(LEN * FPS): p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError('ffmpeg failed')
    os.replace(part, out)
