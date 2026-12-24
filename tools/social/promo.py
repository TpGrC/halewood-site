"""~50 s vertical promo of Windrova filmed from the live site: one feature per scene, then the giveaway end card.
Run by .github/workflows/promo.yml. Output: assets/social/test/windrova-promo.mp4"""
import os, subprocess, glob, tempfile, time, shutil
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

W, H = 1080, 1920
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'assets', 'social', 'test', 'windrova-promo.mp4')
HIDE = '#top,#rail,#tools,#timeline,#models,#toast,#panel,#settings,#ask,#premium,#acct,#xmas,#results,#snow,.xlights,.leaflet-control-container{display:none!important}'
SEG = 3.9
# lat, lon, zoom, layer, overlays, small label, big caption
SCENES = [
    (25, 0, 2, 'wind', [], 'WINDROVA', 'The whole world’s weather, live'),
    (55, -20, 4, 'gust', [], 'WIND & GUSTS', 'Animated in real time'),
    (47, 8, 4, 'rain', [], 'RAIN & STORMS', 'Hour by hour, 10 days ahead'),
    (30, 15, 2, 'temp', [], 'TEMPERATURE', 'Anywhere on Earth'),
    (42, -25, 3, 'waves', [], 'WAVES & SWELL', 'For surfers and sailors'),
    (38, 5, 3, 'sat', [], 'SATELLITE', 'Live clouds from space'),
    (46, 10, 4, 'snow', [], 'SNOW', 'Snow depth for skiers and drivers'),
    (35, 138, 4, 'wind', ['eq'], 'EARTHQUAKES', 'Every quake, as it happens'),
    (18, 135, 3, 'wind', ['tc'], 'HURRICANES', 'Track every tropical storm'),
    (50, 12, 4, 'wind', ['warn'], 'WEATHER WARNINGS', 'Official alerts, country by country'),
]


def f(b, s): return ImageFont.truetype(FB if b else FR, s)


def scene_overlay(label, cap, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, 260): d.line([(0, y), (W, y)], fill=(6, 10, 16, int(200 * (1 - y / 260))))
    d.text((60, 80), 'windrova.com', font=f(1, 46), fill=(77, 163, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    for y in range(1300, 1760):
        a = int(230 * min(1, (y - 1300) / 160)) if y < 1620 else int(230 * max(0, (1760 - y) / 140))
        d.line([(0, y), (W, y)], fill=(6, 10, 16, a))
    bf = f(1, 38); tw = d.textlength(label, font=bf)
    d.rounded_rectangle([60, 1420, 60 + tw + 44, 1484], radius=14, fill=(77, 163, 255, 255)); d.text((82, 1430), label, font=bf, fill='white')
    cf = f(1, 64 if len(cap) <= 26 else 52)
    d.text((60, 1505), cap, font=cf, fill='white', stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(path)


def end_card(path):
    im = Image.new('RGB', (W, H), (8, 12, 18)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(10 + 20 * t), int(24 + 10 * t), int(48 - 20 * t)))
    def c(y, s, fnt, fill):
        w = d.textlength(s, font=fnt); d.text(((W - w) / 2, y), s, font=fnt, fill=fill)
    bf = f(1, 44); w = d.textlength('GIVEAWAY', font=bf)
    d.rounded_rectangle([(W - w) / 2 - 30, 330, (W + w) / 2 + 30, 410], radius=18, fill=(240, 180, 40)); c(342, 'GIVEAWAY', bf, 'white')
    c(470, 'Win 1 year of', f(1, 76), 'white'); c(565, 'Windrova Premium', f(1, 80), (255, 215, 106))
    c(690, '5 winners', f(0, 54), (220, 228, 238))
    y = 840
    for ln in ['1  Follow', '2  Like the post', '3  Tag a friend', '4  Share it']:
        c(y, ln, f(0, 50), 'white'); y += 80
    c(1210, 'Ends 7 January · winners picked at random', f(0, 38), (190, 200, 214))
    c(1480, 'windrova.com', f(1, 96), (77, 163, 255))
    c(1600, 'Free live weather map for the whole world', f(0, 36), (170, 185, 200))
    im.save(path)


def main():
    tmp = tempfile.mkdtemp(); marks = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = b.new_context(viewport={'width': 540, 'height': 960}, device_scale_factor=2, record_video_dir=tmp,
                            record_video_size={'width': 540, 'height': 960}, locale='en-US')
        ctx.add_init_script("try{localStorage.setItem('gl-premium','true');localStorage.setItem('wr_me','1');localStorage.setItem('gl-tc','false')}catch(e){}")
        pg = ctx.new_page(); t0 = time.time()
        for k, (lat, lon, z, layer, ov, label, cap) in enumerate(SCENES):
            pg.goto(f'https://windrova.com/?noxmas=1&me=1&s={k}#{lat},{lon},{z},{layer}', wait_until='networkidle', timeout=90000)
            pg.add_style_tag(content=HIDE)
            pg.evaluate("(ov)=>{for(const k of ov){const b=document.getElementById(k+'Btn'); if(b) b.click();}}", ov)
            pg.add_style_tag(content=HIDE)
            pg.wait_for_timeout(4500)
            pg.evaluate("()=>{const b=document.getElementById('play'); if(b) b.click();}")
            marks.append(time.time() - t0 + 0.3)
            pg.wait_for_timeout(int(SEG * 1000) + 600)
            # leave the overlays off for the next page load
            pg.evaluate("(ov)=>{for(const k of ov){const b=document.getElementById(k+'Btn'); if(b) b.click();}}", ov)
        ctx.close(); b.close()
    vid = glob.glob(os.path.join(tmp, '*.webm'))[0]
    parts = []
    for k, (lat, lon, z, layer, ov, label, cap) in enumerate(SCENES):
        o = os.path.join(tmp, f'o{k}.png'); scene_overlay(label, cap, o)
        out = os.path.join(tmp, f's{k:02d}.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{marks[k]:.2f}', '-i', vid, '-loop', '1', '-i', o, '-filter_complex',
                        f"[0:v]scale={W}:{H}:flags=lanczos,fps=30,setpts=PTS-STARTPTS[m];[m][1:v]overlay=0:0:shortest=1,fade=t=in:st=0:d=0.25,format=yuv420p",
                        '-t', str(SEG), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-r', '30', out], check=True)
        parts.append(out)
    ec = os.path.join(tmp, 'end.png'); end_card(ec); eo = os.path.join(tmp, 's99.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', ec, '-vf', 'format=yuv420p,loop=-1:1,trim=duration=9,fade=t=in:st=0:d=0.5',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-r', '30', eo], check=True)
    parts.append(eo)
    lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{q}'\n" for q in parts))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', OUT + '.part.mp4'], check=True)
    os.replace(OUT + '.part.mp4', OUT); shutil.rmtree(tmp, ignore_errors=True)
    print('promo done', OUT)


if __name__ == '__main__':
    main()
