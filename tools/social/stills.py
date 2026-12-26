# runs where the network is open: one still per topic
import sys,os; sys.path.insert(0,'tools/social'); import build as B, story as S
os.makedirs('stills',exist_ok=True)
for fn in (B.c_warnings,B.c_us_alerts,B.c_disasters,B.c_cyclones,B.c_quakes,B.c_fillers):
    try: cs=sorted(fn(),key=lambda c:-c[0])
    except Exception as e: print(fn.__name__,'ERR',e); continue
    for n,c in enumerate(cs[:2]):
        B.SPEC.clear();B.TELL.clear()
        try:
            r=c[3](); k=dict(B.TELL); print(c[1],{a:b for a,b in k.items() if a not in('paint',)}, B.retag(r[2],c[1],c[2],'ig')[-160:].replace('\n',' '))
            fl=[B.field(k['var'])[0]*k['mul']] if k.get('var') else []
            S.make(k['kind'],B.geo,fl,['Now'] if fl else [],k['lon'],k['lat'],k['q'],k['a'],k['f'],k.get('src') or 'NOAA forecast',f'stills/{fn.__name__}{n}',half=k.get('half',17),wide=k.get('wide',2.3),marks=k.get('marks') or ([(k['lon'],k['lat'],k['m'])] if k.get('m') else []),still=[4],paint=k.get('paint',()),names=k.get('names'),leg=k.get('leg'))
        except Exception as e:
            import traceback; traceback.print_exc()
