import sys,os,time,traceback; sys.path.insert(0,'tools/social'); import build as B, story as S
os.makedirs('stills',exist_ok=True)
D=[c for c in B.c_disasters() if '-WF-' in c[1] or '-VO-' in c[1]][:2]
for n,c in enumerate([q for q in B.c_space() if 'storm' in q[1]]+D[:1]):
    B.TELL.clear(); t=time.time()
    try:
        r=c[3](); k=dict(B.TELL); print(c[1],c[0],bool(r),{a:b for a,b in k.items() if a!='photos'},len(k.get('photos') or []),round(time.time()-t),'s'); 
        if not r or not k.get('photos'): continue
        print(repr(B.retag(r[2],c[1],c[2],'ig')))
        S.make(k['kind'],B.geo,[],k['times'],k['lon'],k['lat'],k['q'],k['a'],k['f'],k['src'],f'stills/s{n}',half=k['half'],wide=k['wide'],marks=[(k['lon'],k['lat'],k['m'])] if k.get('m') else [],still=[1,3,5,8],photos=k['photos'],lines=k.get('lines',True),reveal=k.get('reveal',0))
    except Exception: traceback.print_exc()
for c in B.c_space():
    if 'storm' in c[1] or 'usa' in c[1] or 'guess' in c[1]:
        B.TELL.clear(); r=c[3](); k=dict(B.TELL)
        if r and k: S.make(k['kind'],B.geo,[],k['times'],k['lon'],k['lat'],k['q'],k['a'],k['f'],k['src'],'stills/'+c[1].split('-')[1]+'.mp4',half=k['half'],wide=k['wide'],marks=[],photos=k['photos'],lines=k.get('lines',True),reveal=k.get('reveal',0))
