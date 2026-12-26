"""Films the live Windrova map (windrova.com) for a story: real animated wind/rain/waves, the forecast
playing hour by hour, with a branded header and footer on top. Used by build.py when FILM=1 (GitHub Actions)."""
import os, subprocess, glob, shutil, tempfile, time
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
HIDE = '#newsTick,#newsBtn,#top,#rail,#tools,#timeline,#models,#toast,#panel,#settings,#ask,#premium,#acct,#xmas,#results,#snow,.xlights,.leaflet-control-container{display:none!important}'
LEN = 13  # seconds of finished video


def f(b, s): return ImageFont.truetype(FB if b else FR, s)


def overlay(sp, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, 660):  # top shade
        d.line([(0, y), (W, y)], fill=(6, 10, 16, int(235 * (1 - y / 660) ** 1.1)))
    for y in range(1260, 1760):  # lower-third shade (the map legend stays visible below it)
        a = int(225 * min(1, (y - 1260) / 180)) if y < 1600 else int(225 * max(0, (1760 - y) / 160))
        d.line([(0, y), (W, y)], fill=(6, 10, 16, a))
    acc = tuple(sp.get('accent', (77, 163, 255)))
    bf = f(1, 36); tw = d.textlength(sp['badge'], font=bf)
    # keep text clear of the Instagram/TikTok header (first ~215 px) and of the sides, which tall phones crop
    d.rounded_rectangle([100, 236, 100 + tw + 44, 296], radius=14, fill=acc + (255,)); d.text((122, 245), sp['badge'], font=bf, fill='white')
    ts = 84
    while ts > 44 and d.textlength(sp['title'], font=f(1, ts)) > 880: ts -= 2
    tf = f(1, ts)
    d.text((100, 312), sp['title'], font=tf, fill='white', stroke_width=2, stroke_fill=(0, 0, 0))
    ss = 42
    while ss > 28 and d.textlength(sp['sub'], font=f(0, ss)) > 880: ss -= 1
    d.text((100, 430), sp['sub'], font=f(0, ss), fill=(220, 228, 238), stroke_width=1, stroke_fill=(0, 0, 0))
    y = 1330
    for ln in sp.get('facts', [])[:3]:
        d.text((100, y), '• ' + str(ln)[:44], font=f(0, 40), fill=(235, 240, 246)); y += 58
    d.text((100, 1530), 'windrova.com', font=f(1, 70), fill=(77, 163, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((102, 1620), f"Live weather map · Source: {sp.get('src', '')}"[:60], font=f(0, 30), fill=(170, 185, 200))
    im.save(path)


def check(video, tmp):
    """Refuses a broken recording (empty grey or black areas), so it is never posted."""
    for i, t in enumerate((2, 6, 11)):
        fr = os.path.join(tmp, f'c{i}.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', video, '-frames:v', '1', '-vf', 'scale=270:480', fr], check=True)
        px = list(Image.open(fr).convert('RGB').crop((0, 170, 270, 310)).getdata())
        grey = sum(max(p) - min(p) <= 6 and 118 <= p[0] <= 138 for p in px) / len(px)
        black = sum(max(p) <= 6 for p in px) / len(px)
        if grey > .12 or black > .6: raise RuntimeError(f'broken picture at {t}s: grey {grey:.0%}, black {black:.0%}')


def make(sp, out):
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp()
    url = f"https://windrova.com/?noxmas=1&me=1#{sp['lat']:.2f},{sp['lon']:.2f},{sp['z']},{sp['layer']}"
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        # the recorder captures at the page's own size: a bigger record_video_size only leaves the rest of the frame grey
        ctx = b.new_context(viewport={'width': 540, 'height': 960}, device_scale_factor=2,
                            record_video_dir=tmp, record_video_size={'width': 540, 'height': 960}, locale='en-US')
        ctx.add_init_script("try{localStorage.setItem('gl-premium','true');localStorage.setItem('wr_me','1');localStorage.setItem('gl-tc','false')}catch(e){}")
        pg = ctx.new_page()
        t0 = time.time()
        pg.goto(url, wait_until='networkidle', timeout=90000)
        pg.add_style_tag(content=HIDE)
        pg.evaluate("""(ov)=>{for(const k of ov){const b=document.getElementById(k+'Btn'); if(b) b.click();}}""", sp.get('ov', []))
        pg.add_style_tag(content=HIDE)
        pg.wait_for_timeout(5000)
        start = time.time() - t0
        # press the app's own play button: the forecast runs forward smoothly while the map animates
        pg.evaluate("()=>{document.getElementById('play').click()}")
        pg.wait_for_timeout(LEN * 1000 + 800)
        ctx.close(); b.close()
    vids = glob.glob(os.path.join(tmp, '*.webm'))
    if not vids: raise RuntimeError('no recording')
    ov = os.path.join(tmp, 'ov.png'); overlay(sp, ov)
    part = out + '.part.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{start + 0.5:.2f}', '-i', vids[0], '-loop', '1', '-i', ov,
                    '-filter_complex', f"[0:v]scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,fps=30,setpts=PTS-STARTPTS[m];[1:v]format=rgba,fade=t=in:st=0:d=0.6:alpha=1[o];[m][o]overlay=0:0:shortest=1,format=yuv420p,fade=t=in:st=0:d=0.4",
                    '-t', str(LEN), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-movflags', '+faststart', part], check=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', part], capture_output=True, text=True).stdout or 0)
    if dur < 8: raise RuntimeError(f'recording too short: {dur:.1f}s')
    check(part, tmp)
    os.replace(part, out); shutil.rmtree(tmp, ignore_errors=True)
