"""Phone lock-screen notification reel for Windrova.
Usage: python3 phone_reel.py spec.json out.mp4 [--stills t1 t2 ...]
spec: {"hook":["line1","line2"], "date":"Monday, 28 December", "clock":"07:42",
       "cards":[{"app":"Windrova","icon":"windrova|snow|wind|rain|warn|heat|wave","text":"...","when":"now"}],
       "end":["Free live weather map & alerts","No login. No ads."], "cjk":false, "seed":3}
Cards appear one by one (newest on top). Audio: soft pad + gentle chime per card.
"""
import numpy as np, cv2, subprocess, json, wave, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__))
W,H,FPS=1080,1920,30
IF='/usr/share/fonts/opentype/inter/'; CJK='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; CJKR='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
spec=json.load(open(sys.argv[1])); OUT=sys.argv[2]
use_cjk=spec.get('cjk',False)
def font(kind,s):
    if use_cjk:
        return ImageFont.truetype(CJK if kind in('bold','semi','disp') else CJKR,s)
    return ImageFont.truetype(IF+{'bold':'InterDisplay-Bold.otf','disp':'InterDisplay-Bold.otf','semi':'Inter-SemiBold.otf','reg':'Inter-Regular.otf','med':'Inter-Medium.otf'}[kind],s)
def ease(x): x=max(0.,min(1.,x)); return 1-(1-x)**3
cards=spec['cards']; n=len(cards)
STEP=spec.get('step',1.0); T0=0.8
starts=[T0+STEP*i for i in range(n)]
END=starts[-1]+2.6; DUR=END+3.2
rng=np.random.default_rng(spec.get('seed',3))
# background
bg=Image.new('RGB',(W//4,H//4)); d=ImageDraw.Draw(bg)
for y in range(H//4):
    t=y/(H//4); d.line([(0,y),(W//4,y)],fill=(int(40+30*t),int(28+10*t),int(30+20*(1-t))))
for _ in range(18):
    x,y,r=rng.integers(0,W//4),rng.integers(0,H//4),rng.integers(10,40)
    c=tuple(int(v) for v in rng.choice([[255,170,90],[255,210,140],[120,150,255],[255,120,80]]))
    d.ellipse([x-r,y-r,x+r,y+r],fill=c)
bg=bg.filter(ImageFilter.GaussianBlur(14)).resize((W,H),Image.BICUBIC)
bg=Image.blend(bg,Image.new('RGB',(W,H),(15,12,18)),0.35)
PX0,PY0,PX1,PY1=150,250,930,1860; S=2
ph=Image.new('RGBA',((PX1-PX0)*S,(PY1-PY0)*S),(0,0,0,0)); pd=ImageDraw.Draw(ph); pw,phh=ph.size
pd.rounded_rectangle([0,0,pw-1,phh-1],radius=120*S,fill=(18,18,22,255))
pd.rounded_rectangle([3*S,3*S,pw-3*S,phh-3*S],radius=118*S,outline=(90,90,100,255),width=3*S)
wall=Image.new('RGB',(pw-44*S,phh-44*S)); wd=ImageDraw.Draw(wall)
top,bot=spec.get('wall',[[40,50,130],[80,70,100]])
for y in range(wall.height):
    t=y/wall.height; wd.line([(0,y),(wall.width,y)],fill=tuple(int(top[k]*(1-t)+bot[k]*t) for k in range(3)))
m=Image.new('L',wall.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,wall.width-1,wall.height-1],radius=98*S,fill=255)
ph.paste(wall,(22*S,22*S),m)
pd.rounded_rectangle([pw//2-110*S,46*S,pw//2+110*S,100*S],radius=30*S,fill=(0,0,0,255))
pd.text((pw//2,170*S),spec.get('date','Monday, 28 December'),font=font('semi',36*S),fill=(230,230,240,255),anchor='mm')
pd.text((pw//2,300*S),spec.get('clock','07:42'),font=ImageFont.truetype(IF+'InterDisplay-Bold.otf',200*S),fill=(240,240,248,255),anchor='mm')
ph=ph.resize((PX1-PX0,PY1-PY0),Image.LANCZOS)
base=bg.convert('RGBA'); base.alpha_composite(ph,(PX0,PY0)); bd=ImageDraw.Draw(base)
h1,h2=spec['hook']
def fit(txt,kind,size,maxw):
    while size>30 and bd.textlength(txt,font=font(kind,size))>maxw: size-=2
    return font(kind,size)
bd.text((W//2,130),h1,font=fit(h1,'bold',58,1000),fill='white',anchor='mm')
bd.text((W//2,200),h2,font=fit(h2,'bold',58,1000),fill=(255,214,120),anchor='mm')
basearr=np.array(base.convert('RGB'))
# icons
def icon(kind,sz):
    if kind=='windrova':
        im=Image.open(os.path.join(HERE,'windrova-icon.png')).convert('RGBA').resize((sz,sz),Image.LANCZOS)
    else:
        colors={'snow':(90,160,255),'wind':(40,170,200),'rain':(60,110,230),'warn':(240,150,40),'heat':(240,90,50),'wave':(30,140,210)}
        im=Image.new('RGBA',(sz,sz),(0,0,0,0)); dd=ImageDraw.Draw(im)
        dd.rounded_rectangle([0,0,sz-1,sz-1],radius=sz//4,fill=colors.get(kind,(120,120,140))+(255,))
        c=sz//2; w=max(3,sz//16)
        if kind=='snow':
            for a in range(3):
                ang=np.pi*a/3; dx,dy=np.cos(ang)*sz*0.32,np.sin(ang)*sz*0.32
                dd.line([c-dx,c-dy,c+dx,c+dy],fill='white',width=w)
        elif kind=='wind':
            for i,yy in enumerate([0.36,0.52,0.68]): dd.line([sz*0.2,sz*yy,sz*(0.8-0.1*i),sz*yy],fill='white',width=w)
        elif kind=='rain':
            for xx in [0.32,0.5,0.68]: dd.line([sz*xx,sz*0.3,sz*(xx-0.08),sz*0.72],fill='white',width=w)
        elif kind=='wave':
            pts=[(sz*(0.15+0.7*i/20),sz*(0.5+0.12*np.sin(i/20*2*np.pi*2))) for i in range(21)]
            dd.line(pts,fill='white',width=w)
        elif kind=='heat':
            dd.ellipse([sz*0.3,sz*0.3,sz*0.7,sz*0.7],fill='white')
        else:
            dd.polygon([(c,sz*0.2),(sz*0.82,sz*0.78),(sz*0.18,sz*0.78)],outline='white',width=w)
            dd.line([c,sz*0.4,c,sz*0.6],fill='white',width=w); dd.ellipse([c-w,sz*0.66,c+w,sz*0.66+2*w],fill='white')
    msk=Image.new('L',(sz,sz),0); ImageDraw.Draw(msk).rounded_rectangle([0,0,sz-1,sz-1],radius=sz//4,fill=255)
    im.putalpha(Image.fromarray(np.minimum(np.array(im.split()[3]),np.array(msk)))); return im
CW,CH=720,170
def card(c,when):
    im=Image.new('RGBA',(CW*S,CH*S),(0,0,0,0)); cd=ImageDraw.Draw(im)
    cd.rounded_rectangle([0,0,CW*S-1,CH*S-1],radius=40*S,fill=(38,38,52,218))
    im.alpha_composite(icon(c.get('icon','windrova'),72*S),(24*S,(CH*S-72*S)//2))
    cd.text((116*S,30*S),c.get('app','Windrova'),font=font('semi',30*S),fill=(255,255,255,255))
    cd.text((CW*S-28*S,32*S),when,font=font('reg',25*S),fill=(180,180,195,255),anchor='ra')
    fo=font('reg',28*S); lines=['']
    toks=list(c['text']) if use_cjk and not ' ' in c['text'] else c['text'].split(' ')
    sep='' if (use_cjk and ' ' not in c['text']) else ' '
    for tk in toks:
        tst=(lines[-1]+sep+tk) if lines[-1] else tk
        if cd.textlength(tst,font=fo)>CW*S-150*S: lines.append(tk)
        else: lines[-1]=tst
    for i,l in enumerate(lines[:3]): cd.text((116*S,(74+36*i)*S),l,font=fo,fill=(235,235,245,255))
    return np.array(im.resize((CW,CH),Image.LANCZOS))
labels=['now','1m ago','2m ago','3m ago','5m ago','6m ago','8m ago']
cache={}
def getcard(i,age):
    k=(i,age)
    if k not in cache: cache[k]=card(cards[i],cards[i].get('when') or labels[min(age,len(labels)-1)] if age==0 else labels[min(age,len(labels)-1)])
    return cache[k]
cx0=(W-CW)//2; Y0=700; GAP=CH+16
end=Image.new('RGBA',(W,H),(8,12,28,235)); ed=ImageDraw.Draw(end)
logo=Image.open(os.path.join(HERE,'windrova-icon.png')).convert('RGBA').resize((260,260),Image.LANCZOS)
end.alpha_composite(logo,((W-260)//2,560))
ed.text((W//2,920),'Windrova',font=ImageFont.truetype(IF+'InterDisplay-Bold.otf',110),fill='white',anchor='mm')
e1,e2=spec.get('end',['Free live weather map & alerts','No login. No ads.'])
ed.text((W//2,1030),e1,font=fit(e1,'med',48,960),fill=(200,215,255),anchor='mm')
ed.text((W//2,1100),e2,font=fit(e2,'med',48,960),fill=(200,215,255),anchor='mm')
ed.rounded_rectangle([W//2-300,1190,W//2+300,1300],radius=55,fill=(255,214,120))
ed.text((W//2,1245),'windrova.com',font=ImageFont.truetype(IF+'InterDisplay-Bold.otf',62),fill=(15,20,40),anchor='mm')
endA=np.array(end).astype(np.float32)
def frame(t):
    img=basearr.copy(); shown=[i for i in range(n) if t>=starts[i]]
    for i in shown:
        newer=[j for j in shown if j>i]; pos=sum(ease((t-starts[j])/0.4) for j in newer)
        a=ease((t-starts[i])/0.35); y=int(Y0+pos*GAP-40*(1-a))
        if y+CH>PY1-40: continue
        c=getcard(i,len(newer)); al=(c[...,3:4].astype(np.float32)/255)*a
        reg=img[y:y+CH,cx0:cx0+CW].astype(np.float32)
        img[y:y+CH,cx0:cx0+CW]=(reg*(1-al)+c[...,:3]*al).astype(np.uint8)
    z=1+0.05*(t/DUR); M=cv2.getRotationMatrix2D((W/2,H/2),0,z); img=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    if t>END:
        a=ease((t-END)/0.6); al=endA[...,3:4]/255*a; img=(img*(1-al)+endA[...,:3]*al).astype(np.uint8)
    return img
if '--stills' in sys.argv:
    for t in map(float,sys.argv[sys.argv.index('--stills')+1:]): Image.fromarray(frame(t)).save(f'{OUT}_{t}.jpg',quality=85)
    sys.exit()
# audio: warm pad (Am - F - C - G) + soft chimes
sr=44100; N=int(sr*DUR); tt=np.arange(N)/sr; au=np.zeros(N)
chords=[[220.0,261.63,329.63],[174.61,220.0,261.63],[130.81,196.0,261.63],[196.0,246.94,293.66]]
seg=2.4
for k in range(int(DUR/seg)+1):
    a0=int(k*seg*sr); a1=min(N,int((k+1)*seg*sr+0.6*sr))
    if a0>=N: break
    t_=np.arange(a1-a0)/sr; env=np.minimum(1,t_/0.8)*np.exp(-np.maximum(0,t_-seg)/0.4)
    for fq in chords[k%4]:
        au[a0:a1]+=env*(np.sin(2*np.pi*fq*t_)+0.25*np.sin(2*np.pi*2*fq*t_))*0.07
au=np.convolve(au,np.ones(30)/30,'same')
for s in starts:
    m_=int(sr*0.7); t_=np.arange(m_)/sr
    tone=(np.sin(2*np.pi*1046.5*t_)+0.4*np.sin(2*np.pi*1568*t_))*np.exp(-t_*7)*0.12
    i0=int(s*sr); au[i0:i0+m_]+=tone[:N-i0]
au*=np.minimum(1,tt/0.5)*np.minimum(1,(DUR-tt)/1.0)
au=au/max(1e-6,np.abs(au).max())*0.6
wav=OUT+'.wav'
with wave.open(wav,'wb') as w_:
    w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(sr); w_.writeframes((au*32767).astype(np.int16).tobytes())
tmp=OUT[:-4]+'.part.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wav,'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
for i in range(int(DUR*FPS)): p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close(); p.wait(); os.remove(wav)
if p.returncode==0: os.replace(tmp,OUT); print('ok',OUT,round(DUR,1),'s')
else: print('ffmpeg failed'); sys.exit(1)
