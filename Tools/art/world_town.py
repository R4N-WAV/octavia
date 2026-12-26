"""Houses, landmarks, terrain, canal, bridges, garden walls and collision for the approved map. blender -b -P world_town.py"""
import sys,os,json,math,copy,numpy as np
A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,A);import bpy,kit,windows,house_shapes as hs
from kit import Part,rot
R=os.environ.get('OCT_ART_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(A)));W=R+'/SourceArt/World';OUT=W+'/fbx';os.makedirs(OUT,exist_ok=True)
T=np.load(W+'/town.npz');J=json.load(open(W+'/town.json'));O=8;FIT=windows.Fit(T['ground'],T['csdf']);hs.Part=Part;kit.clear()
_b,_c,_d=hs.band,hs.chimney,hs.door
def band(p,x0,x1,z,h,n,y=0,sill=True,room=0):
    k=FIT.k;b=FIT.next(z,h)
    if b:_b(p,x0,x1,*b,n,y,sill);p.marks.append(('win',((x0+x1)/2,y-.16,b[0]-.1),(0,-1,0),(float(x1-x0),k,b[1],room)))
    return b
def chimney(p,x,y,z0,z1,near):_c(p,x,y,z0,z1,near);p.marks.append(('smoke',(x,y,z1+.6),(0,0,1),1.))
def door(p,x,y,near):
    z=FIT.next_door();q=Part();_d(q,x,y,near)
    p.merge(q,(0,0,z));p.marks.append(('door',(x,y,1.+z),(0,-1,0),1.))
hs.band,hs.chimney,hs.door=band,chimney,door
def smp(G,e,n):
    e=np.asarray(e,float);n=np.asarray(n,float);x=np.clip((e+O)*2,0,G.shape[1]-1.001);y=np.clip((n+O)*2,0,G.shape[0]-1.001);i,j=np.floor(y).astype(int),np.floor(x).astype(int);fy,fx=y-i,x-j;return G[i,j]*(1-fy)*(1-fx)+G[i+1,j]*fy*(1-fx)+G[i,j+1]*(1-fy)*fx+G[i+1,j+1]*fy*fx
gz=lambda e,n:float(smp(T['ground'],e,n));marks=[];COL=Part();CN=[] # CN: who each collision block belongs to, in order
def put(p,o,t,n,z):
    q=Part();q.merge(p,(o[0],o[1],z),((t[0],n[0]),(t[1],n[1])));return q
def colbox(o,t,n,x0,x1,y0,y1,z0,z1,who):
    CN.append(who);c=[(o[0]+t[0]*x+n[0]*y,o[1]+t[1]*x+n[1]*y) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))];COL.add('path',[(*q,z) for z in(z0,z1) for q in c],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[3,2,1,0]])
# ---- houses, grouped into chunks
ch={}
for i,r in enumerate(T['houses']):
    o,t,n,w,dp,h,z=r[:2],r[2:4],r[4:6],r[6],r[7],r[8],r[9];c=o+t*w/2+n*dp/2;g=np.random.default_rng(300+i);k='low' if h<5 else('wing' if w>6.6 else 'gable');k='turret' if k=='gable' and g.random()<.4 else k;k='low' if h>=5 and g.random()<.12 else k
    q=FIT.build(lambda:put(hs.grown(w,max(dp,4.2),h,True,copy.deepcopy(g),k),o,t,n,z),kit,i);key=(int(c[0]//48),int(c[1]//48));C=ch.setdefault(key,dict(p=Part(),t={m:[] for m in kit.MATS}));tint=float(np.random.default_rng(900+i).random())
    for m in kit.MATS:
        if q.v[m]:C['t'][m].append(np.full(sum(map(len,q.v[m])),tint))
    C['p'].merge(q);marks+=[(a,*P,*D,x,i) for a,P,D,x in q.marks];up=3.0;who=f'house {i}';dc=min(max(dp,4.2),7.2) if k=='wing' else max(dp,4.2) # a long house is never built deeper than 7.2 m, so its collision must not be either
    colbox(o,t,n,0,w,0,dc,z-2,z+up,who);colbox(o,t,n,-.1,w+.1,-.85,dc+.1,z+up,z+(9 if k=='low' else 15),who)
    if k=='wing':gw=min(max(w*.5,3.7),4.6);dx=float((next(P for a,P,D,x in q.marks if a=='door')[:2]-o)@t);colbox(o,t,n,dx-gw/2,dx+gw/2,-.55,0,z-2,z+up,who) # the cross-gable with the door stands forward
obs=[]
def flush(name,p,tint=None,**k):
    if tint:p.tint={m:(np.concatenate(v) if v else None) for m,v in tint.items()}
    ob=kit.to_mesh(name,p,**k);kit.export([ob],f'{OUT}/{name}.fbx');kit.clear()
for (a,b),C in sorted(ch.items()):flush(f'SM_Town_{a}_{b}',C['p'],C['t'],wob=.012)
# ---- landmarks
L=J['landmarks'];LMK=Part()
def lm(k,f):
    e,n,w,d,ang=L[k]['box'];a=math.radians(ang);z=gz(e,n)
    def make():p=Part();f(p,w,d);q=Part();q.merge(p,(e,n,z),rot(a));return q
    LMK.merge(FIT.build(make,kit,L[k]['name']));q=Part();q.box('path',-w/2,w/2,-d/2,d/2,-2,13)
    c=[(e+x*math.cos(a)-y*math.sin(a),n+x*math.sin(a)+y*math.cos(a)) for x,y in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
    if k=='c': # the market hall is open below: twelve posts and the floor above, not a solid block
        o,t,m=np.array([e,n]),np.array([math.cos(a),math.sin(a)]),np.array([-math.sin(a),math.cos(a)]);[colbox(o,t,m,x-.3,x+.3,y-.3,y+.3,z-1,z+3.45,L[k]['name']) for x in np.linspace(-w/2+.4,w/2-.4,6) for y in(-d/2+.4,d/2-.4)];colbox(o,t,m,-w/2,w/2,-d/2,d/2,z+3.45,z+13,L[k]['name'])
    elif k!='a':CN.append(L[k]['name']);COL.add('path',[(*q,zz) for zz in(z-2,z+(34 if k=='e' else 13)) for q in c],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[3,2,1,0]])
    return e,n,z,a
rg=lambda s:np.random.default_rng(s);G_=(3.2,'s')
def inn(p,w,d):q,e,r,_=hs.volume(w,d,0,[(3.3,'s'),(2.6,'t'),(2.5,'t'),(2.4,'t')],rg(1),True,.42,.9,'arch');p.merge(q,(-w/2,-d/2,0));o=Part();hs.balcony(o,.4,w-.4,-.45,3.3,True);hs.door(o,w*.5,0,True);hs.shop(o,.5,w*.34,0);hs.shop(o,w*.66,w-.5,0);p.merge(o,(-w/2,-d/2,0));hs.turret(p,w/2-.2,-d/2-.6,4,12.6,1.5,rg(2),True);hs.chimney(p,-w*.2,1,e,e+r+2,True)
def hall(p,w,d):
    for x in np.linspace(-w/2+.4,w/2-.4,6):
        for y in(-d/2+.4,d/2-.4):p.box('stone',x-.32,x+.32,y-.32,y+.32,-1,.7);p.box('timber',x-.2,x+.2,y-.2,y+.2,.7,3.5);[p.beam('timber',(x+f*.1,2.5),(x+f*1.0,3.45),.17,y-.1,y+.1,.1*f) for f in(-1,1)]
    p.box('timber',-w/2,w/2,-d/2,d/2,3.45,3.75);q,e,r,_=hs.volume(d,w,3.7,[(2.6,'t')],rg(3),True,0,.85,'arch');p.merge(q,(-w/2,d/2,0),hs.ROT);p.merge(hs.face(w,3.7,2.6,'cross',rg(4),True),(-w/2,-d/2-.02,0));hs.cone(p,0,0,e+r-.4,1.1,4.2,8)
def mill(p,w,d):q,e,r,_=hs.volume(w,d,-.5,[(3.6,'s'),(2.5,'t')],rg(5),True,.35,.95,'arch');p.merge(q,(-w/2,-d/2,0));o=Part();hs.door(o,w*.3,0,True);p.merge(o,(-w/2,-d/2,0));hs.chimney(p,-1,1,e,e+r+1.4,True)
def tower(p,w,d):
    p.box('stone',-w/2,w/2,-d/2,d/2,-3,19)
    for x in(-w/2,w/2):
        for y in(-d/2,d/2):
            for k in range(24):o=.18 if k%2 else .3;p.box('stone',x-o,x+o,y-o,y+o,-1+k*.84,-1+k*.84+.8)
    for zz in(5.2,10.4,15.6):p.box('stone',-w/2-.18,w/2+.18,-d/2-.18,d/2+.18,zz,zz+.3)
    for f in range(4):
        for zz in(6.8,12.):q=Part();hs.band(q,-.5,.5,zz,1.7,2);p.merge(q,(0,0,0),rot(f*math.pi/2)) if False else None;c,s=math.cos(f*math.pi/2),math.sin(f*math.pi/2);p.merge(q,(s*w/2,-c*d/2,0),((c,-s),(s,c)))
    r_=w/2+.55;p.box('timber',-r_,r_,-r_,r_,18.8,19.15)
    for x in(-1,1):
        for y in(-1,1):p.box('timber',x*(r_-.2)-.2,x*(r_-.2)+.2,y*(r_-.2)-.2,y*(r_-.2)+.2,19,23.3)
    for f in range(4):
        c,s=math.cos(f*math.pi/2),math.sin(f*math.pi/2);q=Part();q.beam('timber',(-r_,19.95),(r_,19.95),.16,-.08,.08);q.beam('timber',(-r_,23.2),(r_,23.2),.3,-.14,.14)
        for x in np.arange(-r_+.3,r_,.32):q.box('timber',x-.05,x+.05,-.05,.05,19.1,19.9)
        for g in(-1,1):q.beam('timber',(g*r_*.95,21.6),(g*r_*.2,23.1),.2,-.1,.1,.35*g)
        p.merge(q,(s*(r_-.15),-c*(r_-.15),0),((c,-s),(s,c)))
    hs.cone(p,0,0,23.2,5.4,11,4 if False else 8);p.lathe('iron',0,0,[(.02,22.6),(.3,22.5),(.42,22.1),(.5,21.5),(.75,21.1),(.78,21.0),(.7,20.98),(.02,21.1)],20)
def gate(p,w,d):
    for f in(-1,1):
        x=f*(w/2-2.55);p.box('stone',x-2.4,x+2.4,-d/2,d/2,-2,7.5)
        for zz in(3.4,7.3):p.box('stone',x-2.55,x+2.55,-d/2-.15,d/2+.15,zz,zz+.28)
        hs.turret(p,x,-d/2+.3,7.4,11.2,2.3,rg(8+f),True,True);q=Part();hs.band(q,-.5,.5,4.6,1.3,2);p.merge(q,(x,-d/2,0))
    q,e,r,_=hs.volume(d-.6,w-5,5.4,[(2.7,'t')],rg(7),True,0,.85,'arch');p.merge(q,(-(w-5)/2,d/2-.3,0),hs.ROT);p.merge(hs.face(w-5,5.4,2.7,'cross',rg(6),True),(-(w-5)/2,-d/2+.28,0))
    t=np.linspace(0,math.pi,17)
    for y in(-d/2+.25,d/2-.75):
        for a0,a1 in zip(t[:-1],t[1:]):
            A=[(rr*math.cos(q),3.0+rr*.95*math.sin(q)) for rr in(2.65,3.35) for q in(a0+.012,a1-.012)];p.add('stone',[(A[k][0],yy,A[k][1]) for yy in(y,y+.5) for k in(0,1,3,2)],[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
def dye(p,w,d):q,e,r,_=hs.volume(d,w,0,[(2.6,'s'),(2.3,'t')],rg(11),True,0,.7,'close');p.merge(q,(-w/2,d/2,0),hs.ROT);hs.chimney(p,w*.2,0,e,e+r+1.2,True)
def boat(p,w,d):q,e,r,_=hs.volume(w,d,0,[(2.7,'t'),(2.2,'t')],rg(12),True,.3,.8,'cross');p.merge(q,(-w/2,-d/2,0))
def bake(p,w,d):q,e,r,_=hs.volume(w,d,0,[(3,'s'),(2.4,'t')],rg(13),True,.4,.85,'arch');p.merge(q,(-w/2,-d/2,0));o=Part();hs.door(o,w*.3,0,True);hs.shop(o,w*.5,w-.4,0);hs.pent(o,w*.45,w-.2,0,2.6,rg(14),True);p.merge(o,(-w/2,-d/2,0));hs.chimney(p,w*.25,1,e,e+r+2.4,True)
pos={k:lm(k,f) for k,f in dict(a=gate,b=inn,c=hall,d=mill,e=tower,f=dye,g=boat,h=bake).items()};marks+=[(a,*P,*D,x,900) for a,P,D,x in LMK.marks]
e,n,z,_=pos['a']
for f in(-1,1):colbox((e,n),(1,0),(0,1),min(f*3.2,f*8),max(f*3.2,f*8),-3.7,3.7,-2,14,'Gatehouse')
flush('SM_Landmarks',LMK,wob=.008)
# ---- ground sheet, snapped to the canal edge, colour R = path mask
G,SD,CD=T['ground'],T['sdf'],T['csdf'];ny,nx=G.shape;E,N=np.meshgrid(np.arange(nx)/2-O,np.arange(ny)/2-O);ge,gn=np.gradient(CD,.5)[1],np.gradient(CD,.5)[0];l=np.hypot(ge,gn)+1e-6;nr=np.abs(CD)<.36;P=np.stack([np.where(nr,E-ge/l*CD,E),np.where(nr,N-gn/l*CD,N),G],-1);P[...,2]=smp(G,P[...,0],P[...,1]);ins=(CD<-.3);k=np.arange(ny*nx).reshape(ny,nx);q=np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1]],-1).reshape(-1,4);keep=~ins.reshape(-1)[q].any(1)
bump=.035*np.sin(E*1.9+np.sin(N*1.3))*np.sin(N*2.1);P[...,2]+=np.where(SD>.6,bump,bump*.25);g=Part();g.add('path',P.reshape(-1,3),q[keep],np.clip(.5-(SD-.55)/2.4,0,1).reshape(-1));flush('SM_Ground',g,smooth=('path',))
# ---- canal walls, coping, bed
cw=Part();C=np.array(J['canal']['poly'])[:-1];s2=np.sum(C[:,0]*np.roll(C[:,1],-1)-np.roll(C[:,0],-1)*C[:,1]);C=C if s2>0 else C[::-1]
RT={k:np.array(v['pts']) for k,v in J['routes'].items()};CX=np.array(J['canal']['xy']);BR=[]
for k_,p_ in RT.items():
    d_=np.array([np.hypot(*(CX-q[:2]).T).min() for q in p_]);i=int(d_.argmin())
    if d_[i]<1.2 and 2<i<len(p_)-3:BR.append((k_,i))
def under(e,n):return any(np.hypot(*(RT[k_][max(i-14,0):i+15,:2]-[e,n]).T).min()<RT[k_][i][3]/2+.25 for k_,i in BR)
for i in range(0,len(C)):
    p0,p1=C[i],C[(i+1)%len(C)];t=(p1-p0);L_=np.hypot(*t)
    if L_<1e-3 or min(p0[0],p1[0])<-5 or max(p0[1],p1[1])>205:continue
    t/=L_;nn=np.array([t[1],-t[0]]);m_=(p0+p1)/2;zt=gz(*(m_+nn*.7));cw.add('stone',[(*p0,-5.8),(*p1,-5.8),(*p1,zt+.02),(*p0,zt+.02)],[[0,1,2,3]][0:1] if False else [[1,0,3,2]])
    if i%2==0:
        p2=C[(i+2)%len(C)]
        if not under(*m_):
            for a_,b_,z0,z1 in((-.1,.46,zt-.05,zt+.16),):A=[p0-nn*.1,p2-nn*.1,p2+nn*.46,p0+nn*.46];cw.add('stone',[(*q,z0) for q in A]+[(*q,z1+.015*math.sin(i)) for q in A],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]])
cw.add('path',[(-8,-8,-5.6),(248,-8,-5.6),(248,208,-5.6),(-8,208,-5.6)],[[0,1,2,3]],np.zeros(4))
# ---- arched bridges on every approved crossing
for k_,i in BR:
    p_=RT[k_];s_=np.r_[0,np.cumsum(np.hypot(*np.diff(p_[:,:2],axis=0).T))];s0=s_[i];S=np.arange(-8.5,8.51,.5);S=S[(S+s0>0)&(S+s0<s_[-1])];X=np.stack([np.interp(S+s0,s_,p_[:,j]) for j in range(4)],-1);tn=np.gradient(X[:,:2],axis=0);tn/=np.hypot(*tn.T)[:,None];nn=np.c_[-tn[:,1],tn[:,0]];h0=X[len(X)//2,2];ra=3.85;rise=min(h0+1.5-.55,3.6);zs=h0-.55-rise;ar=lambda s:zs+rise*math.sqrt(max(0,1-(s/ra)**2)) if abs(s)<ra else -5.8;w=X[:,3]/2+.05
    for a in range(len(S)-1):
        for f in(-1,1):
            A,B=X[a,:2]+nn[a]*f*(w[a]+.42),X[a+1,:2]+nn[a+1]*f*(w[a+1]+.42);a2,b2=X[a,:2]+nn[a]*f*w[a],X[a+1,:2]+nn[a+1]*f*w[a+1];z0,z1=X[a,2],X[a+1,2];edge=abs(S[a])<7.4;hh=.86 if edge else .3
            cw.add('stone',[(*A,ar(S[a])),(*B,ar(S[a+1])),(*B,z1+hh),(*A,z0+hh)],[[0,1,2,3] if f<0 else [3,2,1,0]]);cw.add('stone',[(*a2,z0-.1),(*b2,z1-.1),(*b2,z1+hh),(*a2,z0+hh)],[[3,2,1,0] if f<0 else [0,1,2,3]])
            o=.08;A2,B2=A+nn[a]*f*o,B+nn[a+1]*f*o;a3,b3=a2-nn[a]*f*o,b2-nn[a+1]*f*o;cw.add('stone',[(*q,z) for z,zz in((hh,0),(hh+.17,1)) for q,z in((A2,z0+z),(B2,z1+z),(b3,z1+z),(a3,z0+z))],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]])
        cw.add('path',[(*(X[a,:2]-nn[a]*w[a]),X[a,2]+.03),(*(X[a+1,:2]-nn[a+1]*w[a+1]),X[a+1,2]+.03),(*(X[a+1,:2]+nn[a+1]*w[a+1]),X[a+1,2]+.03),(*(X[a,:2]+nn[a]*w[a]),X[a,2]+.03)],[[0,1,2,3]],np.ones(4))
        if abs(S[a])<ra+.1:cw.add('stone',[(*(X[a,:2]-nn[a]*(w[a]+.42)),ar(S[a])),(*(X[a+1,:2]-nn[a+1]*(w[a+1]+.42)),ar(S[a+1])),(*(X[a+1,:2]+nn[a+1]*(w[a+1]+.42)),ar(S[a+1])),(*(X[a,:2]+nn[a]*(w[a]+.42)),ar(S[a]))],[[3,2,1,0]])
    m_=len(X)//2;t=np.linspace(.03,math.pi-.03,20)
    for f in(-1,1):
        o=X[m_,:2]+nn[m_]*f*(w[m_]+.42);T3=np.r_[tn[m_],0];N3=np.r_[nn[m_]*f,0]
        for a0,a1 in zip(t[:-1],t[1:]):
            A=[(-(ra+g_)*math.cos(q),zs+(rise+g_)*math.sin(q)) for g_ in(-.02,.44) for q in(a0+.01,a1-.01)];v=[np.r_[o,0]+T3*A[j][0]+np.array([0,0,A[j][1]])+N3*dx for dx in(.12,-.05) for j in(0,1,3,2)];cw.add('stone',v,[[0,1,2,3],[7,6,5,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
# ---- garden slope walls, seat walls, covered walkway over Gate Street
for st in J['steps']:
    st=np.array(st)
    for p0,p1 in zip(st[:-1],st[1:]):
        if np.hypot(*(p1-p0))<.05:continue
        z=max(gz(*p0),gz(*p1));t=(p1-p0)/np.hypot(*(p1-p0));nn=np.array([-t[1],t[0]])*.2;A=[p0-nn,p1-nn,p1+nn,p0+nn];cw.add('stone',[(*q,z-1) for q in A]+[(*q,z+.42) for q in A],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]])
p=Part();x0,x1,yb,bz=112.4,120.8,78.5,5.1;p.box('timber',x0,x1,yb-1.1,yb+1.1,bz-.3,bz);p.box('plaster',x0,x1,yb-1,yb+1,bz,bz+2.2);f=hs.face(x1-x0,bz,2.2,'band',rg(5),True);p.merge(f,(x0,yb-1,0));p.merge(f,(x1,yb+1,0),((-1,0),(0,-1)));q=Part();hs.roof(q,2.2,0,x1-x0,bz+2.2,1.7,True,rg(6),0,.35,.08,False);p.merge(q,(x0,yb+1.1,0),hs.ROT)
for s_ in(x0+1.6,x1-1.6):
    for yy in(yb-.9,yb+.9):p.beam('timber',(s_+(-1.2 if s_<116 else 1.2),bz-1.6),(s_+(.5 if s_<116 else -.5),bz-.25),.22,yy-.1,yy+.1,.12 if s_<116 else -.12)
cw.merge(p);flush('SM_Stonework',cw)
ob=kit.to_mesh('SM_Collision',COL);kit.export([ob],OUT+'/SM_Collision.fbx')
json.dump([[m[0]]+[round(float(x),3) for x in m[1:]] for m in marks],open(W+'/marks.json','w'));print('DOORS raised to street level',FIT.doors);print('LOW WINDOWS changed in',len(FIT.log),'buildings: raised or shortened',sum(q[1] for q in FIT.log),'left out',sum(q[2] for q in FIT.log),FIT.log);print('MARKS',len(marks),'BRIDGES',[b[0] for b in BR])
