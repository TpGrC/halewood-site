"""Make one Windrova post in the house style (Fredoka, soft sky, one clean map) from a JSON file.

python post.py event.json out.mp4    an event on the map, 11 s vertical video
  {"kind": "rain|storm|snow|temp|cyclone|quake|alert", "lon": 23.7, "lat": 38, "half": 12, "q": "Question or headline?", "a": "Answer", "f": "One plain fact", "m": "label on the pin", "src": "who confirmed it"}
  half = half width of the map in degrees. rain/storm/snow/temp/cyclone also draw the live NOAA forecast, hour by hour.
python post.py card.json out.jpg     a designed tips / humour card, 1080x1350
  {"kind": "waves|rain|storm|snow|temp|quake|space", "q": "Headline", "rows": [["Big short line", "small explanation"], ...3 to 6 rows], "foot": "One closing line", "url": "optional other address on the button"}
Always look at the result before posting."""
import sys, json, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import build as B, story as S


def event(k, out):
    v = {'rain': ('r', 1), 'storm': ('g', 3.6), 'cyclone': ('g', 3.6), 'snow': ('n', 1), 'temp': ('t', 1), 'waves': ('w', 1)}.get(k['kind'])
    B.tell(**dict(k, **({'var': v[0], 'mul': v[1]} if v else {}), src=k.get('src', '') + (' · NOAA forecast' if v and k.get('src') else '')))
    B.tell_film(out)


def card(k, out):
    W, H = 1080, 1350; a, b = (np.array(c, float) for c in S.T[k['kind']]['sky']); t = np.linspace(0, 1, H)[:, None, None]
    im = Image.fromarray(np.broadcast_to(a + (b - a) * t, (H, W, 3)).astype(np.uint8)).convert('RGBA'); l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    for x, y, s in ((70, 40, 110), (980, 60, 130)): S.cloud(d, x, y, s, (255, 255, 255, 34))
    im = Image.alpha_composite(im, l); d = ImageDraw.Draw(im); size = 96
    while True:
        ls = [k['q']] if d.textlength(k['q'], font=S.font(size)) <= 940 else S.two_lines(d, k['q'], 940, size)
        if max(d.textlength(s, font=S.font(size)) for s in ls) <= 940 or size < 50: break
        size -= 4
    y = 190 - (len(ls) - 1) * size * .55
    for s in ls: d.text((W / 2, y + 5), s, font=S.font(size), fill=S.NAVY + (120,), anchor='mm'); d.text((W / 2, y), s, font=S.font(size), fill='white', anchor='mm'); y += size * 1.08
    top, bot = 330, 1160; sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([50, top + 12, 1030, bot + 12], radius=48, fill=(8, 20, 48, 110)); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im); d.rounded_rectangle([50, top, 1030, bot], radius=48, fill=(255, 255, 255, 250)); n = len(k['rows']); h = (bot - top - 40) / n
    cols = [(44, 132, 216), (28, 160, 146), (246, 160, 50), (222, 72, 84), (128, 88, 206), (60, 92, 160)]
    for i, (big, small) in enumerate(k['rows']):
        y = top + 20 + h * (i + .5); d.ellipse([86, y - 38, 162, y + 38], fill=cols[i % 6]); d.text((124, y), str(i + 1), font=S.font(46), fill='white', anchor='mm')
        d.text((194, y - (26 if small else 0)), big, font=S.fit(d, big, 800, 50), fill=S.NAVY, anchor='lm')
        if small: d.text((194, y + 30), small, font=S.fit(d, small, 800, 36, 500, 26), fill=(84, 100, 130), anchor='lm')
        if i: d.line([(194, y - h / 2), (990, y - h / 2)], fill=(226, 232, 242), width=2)
    if k.get('foot'): d.text((W / 2, 1210), k['foot'], font=S.fit(d, k['foot'], 940, 40, 500, 28), fill='white', anchor='mm')
    f = S.font(40, 600); tw = d.textlength(k.get('url', 'windrova.com'), font=f); d.rounded_rectangle([W / 2 - tw / 2 - 28, 1254, W / 2 + tw / 2 + 28, 1318], radius=32, fill='white'); d.text((W / 2, 1286), k.get('url', 'windrova.com'), font=f, fill=S.NAVY, anchor='mm')
    im.convert('RGB').save(out, quality=93)


if __name__ == '__main__':
    k = json.load(open(sys.argv[1])); (card if sys.argv[2].endswith('.jpg') else event)(k, sys.argv[2])
