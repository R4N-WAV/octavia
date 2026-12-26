"""Approved map (G01.layout rev 4) -> SourceArt/World/town.npz + town.json. Metres; east, north, up."""
import os,sys,json,numpy as np
R=r'C:\Users\Ran\Desktop\Octavia';S=R+r'\Work\studies\G01\r004\map';OUT=R+r'\SourceArt\World';sys.path.insert(0,S)
g={'__file__':S+r'\build_map.py','__name__':'m'};src=open(g['__file__'],encoding='utf8').read().split("rep['cozy']")[0].split("out=[];tow=[]")[0]
exec(compile(src,'map','exec'),g)
assert hasattr(g['canal'],'segmentize')
from scipy.ndimage import distance_transform_edt as edt
d,O=g['d'],g['O'];walk=g['inside'](g['walk'])|g['inside'](g['cov']);sdf=(edt(~walk)-edt(walk))*d;can=g['cm'];csdf=(edt(~can)-edt(can))*d
gr=np.where(can,g['near'],g['ground'])
H=[]
for (poly,h,c),t0,(a,na,b,nb) in zip(g['BL'],g['TINT'],g['PL']):
    n=na+nb;n/=np.hypot(*n);t=np.array([n[1],-n[0]]);q=np.array(poly.exterior.coords);u=q@t;w=(u.max()-u.min())*.97;dp=poly.area/w;ce=np.array(poly.centroid.coords[0]);o=ce-t*w/2-n*dp/2
    f=o+t*w/2;H.append([*o,*t,*n,w,dp,t0,float(gr[int((f[1]+O)*2),int((f[0]+O)*2)]),dict(main=0,lane=1,back=2,alley=3)[c]])
rt={k:dict(cls=g['CL'][k],name=r.name,pts=np.c_[r.xy[::6],r.h[::6],r.w[::6]].round(3).tolist()) for k,r in g['R'].items()}
lp=[]
for k,r in g['R'].items():
    for j,u in enumerate(np.arange(5,r.run[-1]-3,11.)):
        i=int(np.argmin(abs(r.run-u)));t=r.xy[min(i+3,len(r.xy)-1)]-r.xy[max(i-3,0)];t/=np.hypot(*t);s=1 if j%2 else -1;n=np.array([-t[1],t[0]])*s;p=r.xy[i]+n*(r.w[i]/2-.3);lp.append([*p,float(r.h[i]),*(-n)])
lp=[p for i,p in enumerate(lp) if all(np.hypot(p[0]-q[0],p[1]-q[1])>4 for q in lp[:i])]
J=dict(routes=rt,lamps=np.round(lp,3).tolist(),nooks=[dict(c=n['c'].round(3).tolist(),h=round(n['h'],3),r=n['k'],back=np.round(np.array(n['arc'].centroid.coords[0])-n['c'],3).tolist()) for n in g['NK']],rooms=g['D']['rooms'],landmarks={k:dict(name=v[0],box=g['D']['landmarks'][k][1:]) for k,v in g['LM'].items()},slope=[np.round(np.array(q.exterior.coords)[::2],2).tolist() for q in g['polys'](g['slope'])],steps=[np.round(np.array(l.coords)[::3],2).tolist() for s in g['STEP'] for l in getattr(s,'geoms',[s]) if not l.is_empty],canal=dict(xy=g['cxy'][::4].round(3).tolist(),width=7,h=-1.5,basin=g['D']['canal']['basin'],poly=np.round(np.array(max(g['polys'](g['canal'].intersection(g['box'](-6,-6,246,206))),key=lambda q:q.area).segmentize(.6).exterior.coords),3).tolist()),land=np.round(np.array(g['land'].exterior.coords)[::4],2).tolist())
json.dump(J,open(OUT+r'\town.json','w'))
np.savez_compressed(OUT+r'\town.npz',houses=np.array(H),ground=gr.astype('f4'),sdf=sdf.astype('f4'),csdf=csdf.astype('f4'),trees=np.array(g['SC']),heart=np.array([*g['HC'],0.]))
print(len(H),'houses',len(lp),'lamps',len(J['nooks']),'nooks',len(g['SC']),'trees',len(J['steps']),'garden walls')
