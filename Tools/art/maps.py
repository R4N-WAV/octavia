"""Vein map for the streets (R glow line, G distance to the Heart along the street, B lamp-warmth) and the planting plan, written as binary instances."""
import json,os,math,struct,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
R=r'C:\Users\Ran\Desktop\Octavia';W=R+r'\SourceArt\World';J=json.load(open(W+r'\town.json'));T=np.load(W+r'\town.npz');MK=json.load(open(W+r'\marks.json'));FAR=np.load(W+r'\far.npz')['V'];rng=np.random.default_rng(5);O=8;pi=math.pi
def smp(G,e,n):
    x=np.clip((np.asarray(e,float)+O)*2,0,G.shape[1]-1.001);y=np.clip((np.asarray(n,float)+O)*2,0,G.shape[0]-1.001);i,j=y.astype(int),x.astype(int);fy,fx=y-i,x-j;return G[i,j]*(1-fy)*(1-fx)+G[i+1,j]*fy*(1-fx)+G[i,j+1]*(1-fy)*fx+G[i+1,j+1]*fy*fx
gz=lambda e,n:smp(T['ground'],e,n);sd=lambda e,n:smp(T['sdf'],e,n);cd=lambda e,n:smp(T['csdf'],e,n);HC=T['heart'][:2]
# --- veins
S=4096;px=lambda q:(q[0]/240*S,(1-q[1]/200)*S*200/240);H_=int(S*200/240);RT={k:np.array(v['pts']) for k,v in J['routes'].items()};keys=list(RT);XY=np.vstack([RT[k][:,:2] for k in keys]);ZZ=np.concatenate([RT[k][:,2] for k in keys]);off=np.cumsum([0]+[len(RT[k]) for k in keys]);I,J_,D=[],[],[]
for i,k in enumerate(keys):d=np.hypot(*np.diff(RT[k][:,:2],axis=0).T);I+=list(range(off[i],off[i+1]-1));J_+=list(range(off[i]+1,off[i+1]));D+=list(d+1e-6)
for a,b in cKDTree(XY).query_pairs(1.6):
    if abs(ZZ[a]-ZZ[b])<.7:I.append(a);J_.append(b);D.append(max(np.hypot(*(XY[a]-XY[b])),1e-6))
hub=len(XY)
for i in range(len(XY)):
    if np.hypot(*(XY[i]-HC))<11 and ZZ[i]<.6:I.append(i);J_.append(hub);D.append(np.hypot(*(XY[i]-HC)))
dist=dijkstra(coo_matrix((D,(I,J_)),shape=(hub+1,)*2).tocsr(),directed=False,indices=hub)[:-1];dist=np.where(np.isfinite(dist),dist,230)
line=Image.new('L',(S,H_),0);dl=ImageDraw.Draw(line);RK=dict(main=.30,lane=.20,back=.13,alley=.13)
def vein(P,D0,w,dep=0):
    P=np.array(P)
    for i in range(len(P)-1):
        if math.hypot(*(P[i+1]-P[i]))<3:f=1-.55*min(D0[i]/230,1);dl.line([px(P[i]),px(P[i+1])],fill=int(255*f),width=max(1,int(w*f/240*S)))
br=[]
for i,k in enumerate(keys):
    q=RT[k];n=len(q);ph=rng.uniform(0,6);tn=np.gradient(q[:,:2],axis=0);tn/=np.hypot(*tn.T)[:,None]+1e-9;nn=np.c_[-tn[:,1],tn[:,0]];s=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))];ds=dist[off[i]:off[i+1]];w=RK[J['routes'][k]['cls']]
    ss=np.arange(0,s[-1],.25);X=np.stack([np.interp(ss,s,q[:,j]) for j in(0,1)],-1);NN=np.stack([np.interp(ss,s,nn[:,j]) for j in(0,1)],-1);dd=np.interp(ss,s,ds);wd=np.interp(ss,s,q[:,3])
    for m in range(3 if w>.25 else 2):o=wd*(.10+.09*m)*np.sin(ss*(.33+.12*m)+ph+m*2.1)+.12*np.sin(ss*1.7+m);vein(X+NN*o[:,None],dd,w*(1-.3*m))
    for j in range(8,len(ss)-8,int(rng.integers(9,14))): # capillaries reach for the house fronts
        g=1 if rng.random()<.5 else -1;L=np.linspace(0,1,9);b=X[j]+NN[j]*g*(L*wd[j]*.62)[:,None]+(X[min(j+6,len(X)-1)]-X[j])*(L**1.6)[:,None]*.9+rng.normal(0,.05,(9,2))*L[:,None];vein(b,dd[j]+L*3,w*.42)
for a in np.arange(26)*2*pi/26: # roots spreading under the Heart's square
    L=np.linspace(0,1,40);q=a+.35*np.sin(L*5+a*3);vein(HC+np.c_[np.cos(q),np.sin(q)]*(2.2+7.6*L)[:,None],L*9,.26*(1.1-.7*L[:1])[0])
a=np.asarray(line,'f4')/255;g=np.asarray(line.filter(ImageFilter.GaussianBlur(5)),'f4')/255;R_=np.clip(a*.75+g*1.1,0,1);X,Y=np.meshgrid((np.arange(0,S,4)+2)/S*240,(1-(np.arange(0,H_,4)+2)/H_)*200);_,ix=cKDTree(np.r_[XY,[HC]]).query(np.c_[X.ravel(),Y.ravel()]);dm=np.r_[dist,0][ix].reshape(X.shape)+0;hr=np.hypot(X-HC[0],Y-HC[1]);dm=np.where(hr<11,hr,dm);G=np.asarray(Image.fromarray((np.clip(dm/230,0,1)*255).astype('u1')).resize((S,H_),1).filter(ImageFilter.GaussianBlur(9)),'f4')/255
L=np.array(J['lamps']);dl_,_=cKDTree(L[:,:2]).query(np.c_[X.ravel(),Y.ravel()]);B=np.asarray(Image.fromarray((np.exp(-(dl_.reshape(X.shape)/2.6)**2)*255).astype('u1')).resize((S,H_),1),'f4')/255
sq=np.zeros((S,S,3),'f4');im=Image.fromarray((np.stack([R_,G,B],-1)*255).astype('u1')).resize((S,S),1);im.save(R+r'\SourceArt\Textures\T_Veins_M.png')
# --- planting and props: name -> [e,n,z,yaw(deg, ccw from east-facing-north model front -Y),pitch,roll,scale]
INS={}
def put(n,e,nn,z=None,yaw=0,s=1.,p=0,r=0):INS.setdefault(n,[]).append((e,nn,float(gz(e,nn)) if z is None else z,yaw,p,r,s))
hs=T['houses'];HB=[(r[:2],r[2:4],r[4:6],r[6],r[7]) for r in hs]
P=[];[P.append(o+t*u*w+n*v*d) for o,t,n,w,d in HB for u in np.linspace(0,1,5) for v in np.linspace(0,1,5)];KH=cKDTree(np.array(P))
def inhouse(e,n,m=.3):
    for i in {j//25 for j in KH.query_ball_point((e,n),7)}:
        o,t,nn,w,d=HB[i];q=np.array([e,n])-o
        if -m<q@t<w+m and -m<q@nn<d+m:return True
    return False
LB=[v['box'] for v in J['landmarks'].values()]
def inlm(e,n,m=.6):
    for b in LB:
        a=math.radians(b[4]);d=np.array([e-b[0],n-b[1]]);x=d@[math.cos(a),math.sin(a)];y=d@[-math.sin(a),math.cos(a)]
        if abs(x)<b[2]/2+m and abs(y)<b[3]/2+m:return True
    return False
free=lambda e,n,m=.3:cd(e,n)>m and not inhouse(e,n,m) and not inlm(e,n,m)
fy=lambda d:math.degrees(math.atan2(d[1],d[0]))+90      # yaw that turns a -Y front towards d
for e,n,z,dx,dy in J['lamps']:put('LampPost',e,n,None,fy((dx,dy)))
for k in J['nooks']:b=np.array(k['back']);put('Nook',*k['c'],None,fy(-b));put('LampPost',*(np.array(k['c'])+b/np.hypot(*b)*3.25),None,fy(-b))
NK=np.array([k['c'] for k in J['nooks']]);VA=np.array([75.5,146.8]);VT=(HC-VA)/np.hypot(*(HC-VA))
insight=lambda e,n:0<(np.array([e,n])-VA)@VT<62 and abs((np.array([e,n])-VA)@[-VT[1],VT[0]])<4.5
for e,n,r in T['trees']:
    if not free(e,n,1.6) or insight(e,n) or sd(e,n)<1.6:continue
    k=rng.random();put('Tree_A' if k<.4 else 'Tree_B' if k<.72 else 'Tree_C' if k<.86 else 'Conifer_B',e,n,None,rng.uniform(0,360),(.55+.19*r)*(1 if k<.86 else .75))
    for _ in range(3):
        a,q=rng.uniform(0,2*pi),rng.uniform(1.2,2.8);x,y=e+q*math.cos(a),n+q*math.sin(a)
        if free(x,y,.7) and sd(x,y)>.9:put('Bush_B' if rng.random()<.45 else 'Bush_A',x,y,None,rng.uniform(0,360),rng.uniform(.5,1.05))
# grass everywhere that is not street, house or water; dense near the paths where the player looks
tot=0;st=.46
for n in np.arange(-6,206,st):
    e=np.arange(-6,246,st)+rng.uniform(-.5,.5,len(np.arange(-6,246,st)))*st;m=n+rng.uniform(-.5,.5,len(e))*st;s_,c_=sd(e,m),cd(e,m);ok=(s_>.62)&(c_>.55)
    for x,y,q in zip(e[ok],m[ok],s_[ok]):
        if q>9 and rng.random()<min(.72,(q-9)/22):continue
        if inhouse(x,y,.12) or inlm(x,y,.2):continue
        g=math.sin(x*.21+1.3*math.sin(y*.17))+math.sin(y*.27+x*.05);sl=insight(x,y);k=rng.random();nm='Grass_C' if (sl and k<.55) or k<.20+.12*g else ('Grass_B' if g>.5 and k<.75 else 'Grass_A');put(nm,x,y,None,rng.uniform(0,360),rng.uniform(.75,1.25)*(.72 if q<1.2 else 1.))
for q in np.arange(0,1,.0016): # reeds along the banks
    c=np.array(J['canal']['poly']);i=int(q*(len(c)-1));t=c[(i+1)%len(c)]-c[i];nn=np.array([t[1],-t[0]])/(np.hypot(*t)+1e-9)
    if rng.random()<.34:
        for g in(-1,1):
            z=c[i]+nn*g*rng.uniform(.25,.6)
            if cd(*z)<-.1:put('Reeds',*z,-1.5,rng.uniform(0,360),rng.uniform(.6,1.))
# marks from the houses: flower boxes, wall lamps, signs, ivy
used=[]
for m in MK:
    k,P_,D_,x,hid=m[0],np.array(m[1:4]),np.array(m[4:7]),m[7],m[8];y=fy(D_[:2])
    base=float(gz(*(P_[:2]+D_[:2]*1.0)))
    if k=='win' and .9<x<2.7 and P_[2]-base>3.2 and P_[2]-base<8 and rng.random()<.26:put('FlowerBox',*P_[:2],P_[2],y,min(x,1.7)/1.05)
    if k=='win' and P_[2]-base<8 and rng.random()<.055:put('Ivy_C',*(P_[:2]+D_[:2]*.02),P_[2]-1.5,y,rng.uniform(.8,1.2))
    if k=='door':
        s=np.array([-D_[1],D_[0]]);g=1 if rng.random()<.5 else -1;w=P_[:2]+s*g*1.05+D_[:2]*.06
        if rng.random()<.55:put('WallLamp',*w,P_[2]+1.45,y)
        elif rng.random()<.5:put('Sign_'+'ABC'[rng.integers(3)],*w,P_[2]+1.95,y)
        q=P_[:2]-s*g*1.35+D_[:2]*.62
        if rng.random()<.6:put(['Pot','Barrel','Pot','Crates','Barrels','Sacks'][rng.integers(6)],*q,None,y+rng.uniform(-20,20),rng.uniform(.85,1.05))
for i,(o,t,n,w,d) in enumerate(HB):
    for _ in range(2 if w>6 else 1):
        if rng.random()<.62:u=rng.uniform(.06,.94);f=o+t*w*u;put('Ivy_A' if rng.random()<.6 else 'Ivy_B',*(f-n*.03),float(gz(*(f-n*.6)))-.05,fy(-n),rng.uniform(.8,1.35))
    for sgn,sx in((-1,0),(1,w)):
        if rng.random()<.35:f=o+t*sx+n*d*rng.uniform(.3,.7);put('Ivy_A',*(f+t*sgn*.03),float(gz(*(f+t*sgn*.5)))-.05,fy(t*sgn),rng.uniform(.9,1.4))
# market, wells, carts, boats, laundry
rm=J['rooms'];mx,my=rm['market'][:2]
for i,(dx,dy,nm) in enumerate(((-6.1,3.4,'Stall_Bread'),(-1.2,4.6,'Stall_Fruit'),(3.9,4.2,'Stall_Pottery'),(-5.2,-3.4,'Stall_Fruit'),(3.2,-4.3,'Stall_Bread'))):put(nm,mx+dx,my+dy,None,fy(np.array([-dx*.25,-dy])))
for dx,dy,nm in((6.6,.6,'HandCart'),(1.0,3.0,'FruitCrate'),(1.8,3.2,'Sacks'),(-3.6,3.4,'Barrels'),(-7.2,-.8,'Crates'),(5.4,-2.6,'Sacks')):put(nm,mx+dx,my+dy,None,rng.uniform(0,360))
yx,yy=rm['yard'][:2];put('Well',yx+2.6,yy+1.2,None,20);mlx,mly=rm['millyard'][:2];put('HandCart',mlx-2.6,mly+1.5,None,70);put('Sacks',mlx-1.2,mly+2.1,None,10);put('Sacks',mlx-.3,mly+2.3,None,80);lx,ly=rm['landing'][:2];put('Crates',lx-2.6,ly+.6,None,5);put('Barrels',lx+2.4,ly+.7,None,50);bx,by=rm['bell'][:2];put('Bench',bx-1.5,by+3.3,None,180);put('Bench',bx+3.6,by+1.8,None,150);put('Table',HC[0]-7.4,HC[1]-2.2,None,30);put('Table',HC[0]-6.8,HC[1]+1.5,None,110);ox,oy=rm['outlook'][:2];put('Bench',ox+1.4,oy-1.6,None,-95);put('Bench',ox+1.5,oy+1.9,None,-80)
cx=np.array(J['canal']['xy']);cs=np.r_[0,np.cumsum(np.hypot(*np.diff(cx,axis=0).T))]
for f,g in((.36,1),(.43,-1),(.505,1),(.545,1),(.60,-1),(.68,1),(.75,-1),(.29,1)):
    i=int(np.searchsorted(cs,f*cs[-1]));t=cx[i+1]-cx[i-1];t/=np.hypot(*t);nn=np.array([-t[1],t[0]])*g;put('Boat',*(cx[i]+nn*1.85),-1.5,fy(t)+(0 if rng.random()<.5 else 180)+rng.uniform(-4,4),.95);put('Mooring',*(cx[i]+nn*2.9+t*1.9),-1.3,0)
for k in range(26):
    i=rng.integers(len(HB));o,t,n,w,d=HB[i];q=o+t*w/2+n*(d+2.2)
    if free(*q,.6) and sd(*q)>1.2:put('Laundry',*q,float(gz(*q))+1.95,fy(n),1.1)
for i in rng.permutation(len(HB))[:70]:
    o,t,n,w,d=HB[i];q0=o+n*(d+rng.uniform(3.5,6))
    for u in np.arange(0,w,2.2):q=q0+t*u;(put('Fence',*q,None,fy(n)) if free(*q,.5) and sd(*q)>1.0 and not insight(*q) else None)
# bunting: spans between facing houses over the main streets, broken into 1 m links that follow the sag
fr=[(o+t*w/2,n,i) for i,(o,t,n,w,d) in enumerate(HB)];BN=[];used=set()
for k in('gate','market','high','mill','garden'):
    q=RT[k][:,:2];s=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]
    for u in np.arange(6,s[-1]-4,11.5):
        c=np.array([np.interp(u,s,q[:,j]) for j in(0,1)]);t=np.array([np.interp(u+1,s,q[:,j]) for j in(0,1)])-c;t/=np.hypot(*t)+1e-9;nn=np.array([-t[1],t[0]]);e=[]
        for g in(-1,1):
            h=next((c+nn*g*x for x in np.arange(1.5,7.5,.1) if inhouse(*(c+nn*g*x),.0)),None);e.append(h)
        if e[0] is None or e[1] is None:continue
        z=float(gz(*c))+rng.uniform(5.0,6.0);a_,b_=e[0]+t*rng.uniform(-1.5,1.5),e[1]+t*rng.uniform(-1.5,1.5);L_=np.hypot(*(b_-a_));m=max(3,int(L_));sag=L_*.09
        for i in range(m):u0,u1=i/m,(i+1)/m;p0=np.r_[a_+(b_-a_)*u0,z-sag*4*u0*(1-u0)];p1=np.r_[a_+(b_-a_)*u1,z-sag*4*u1*(1-u1)];d=p1-p0;c0=(p0+p1)/2;INS.setdefault('Bunting',[]).append((*c0,math.degrees(math.atan2(d[1],d[0])),math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),0,float(np.linalg.norm(d))))
# forest: trees ring the town and climb the hills
nr,na,_=FAR.shape;n0=0
for _ in range(9000):
    j=min(int(rng.random()**1.25*62),nr-2);i=rng.integers(na);f,g=rng.random(2);q=(FAR[j,i]*(1-f)+FAR[j,(i+1)%na]*f)*(1-g)+(FAR[j+1,i]*(1-f)+FAR[j+1,(i+1)%na]*f)*g;d=np.hypot(q[0]-120,q[1]-100);dens=math.sin(q[0]*.021+2*math.sin(q[1]*.013))+math.sin(q[1]*.027)
    if q[2]<-1.9 or d>950 or dens<-.35+.3*(d<175):continue
    k=rng.random();nm='Conifer_A' if k<.42 else 'Conifer_C' if k<.72 else 'Conifer_B' if k<.86 else 'Tree_A';put(nm,q[0],q[1],q[2]-.2,rng.uniform(0,360),rng.uniform(.75,1.35));n0+=1
for _ in range(1500): # wooded rim inside the town sheet
    e,n=rng.uniform(-6,246),rng.uniform(-6,206)
    if sd(e,n)>15 and free(e,n,2.5):put('Conifer_A' if rng.random()<.5 else 'Tree_B' if rng.random()<.5 else 'Conifer_B',e,n,None,rng.uniform(0,360),rng.uniform(.6,1.05))
for _ in range(120):
    e,n=rng.uniform(-4,244),rng.uniform(-4,204)
    if sd(e,n)>2.5 and free(e,n,.8) and not insight(e,n):put('Rock_%d'%rng.integers(2),e,n,None,rng.uniform(0,360),rng.uniform(.25,1.1))
with open(R+r'\Repo\Content\Data\instances.bin','wb') as f:
    f.write(struct.pack('<i',len(INS)))
    for k,v in INS.items():b=k.encode();f.write(struct.pack('<i',len(b))+b+struct.pack('<i',len(v)));f.write(np.array(v,'<f4').tobytes())
J['marks']=[[m[0]]+m[1:4] for m in MK if m[0]=='smoke' and (hash(m[8])%5<3)];J['deep']=dict(dist=[round(float(x),1) for x in dist]);json.dump(J,open(R+r'\Repo\Content\Data\town.json','w'))
G=T['ground'].astype('<f4');open(R+r'\Repo\Content\Data\fields.bin','wb').write(struct.pack('<ii',*G.shape)+G.tobytes()+T['sdf'].astype('<f4').tobytes()+T['csdf'].astype('<f4').tobytes())
print({k:len(v) for k,v in INS.items()});print('total',sum(map(len,INS.values())),'smoke',len(J['marks']))
