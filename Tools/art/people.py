"""Original clothing, hair and heads for Octavia's people, fitted to Epic's template bodies and skeleton. blender -b -P people.py -- [names]"""
import bpy,sys,os,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import strands
A=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(os.path.dirname(A)));B=R+'\\SourceArt\\Base';OUT=R+'\\SourceArt\\People';os.makedirs(OUT,exist_ok=True);pi=math.pi
def wipe():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    for d in(bpy.data.meshes,bpy.data.armatures,bpy.data.materials,bpy.data.actions):
        for x in list(d):d.remove(x)
def ev(o):
    m=o.matrix_world;V=np.array([m@v.co for v in o.data.vertices]);F=[tuple(p.vertices) for p in o.data.polygons];return V,F
def ss(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
class Body:
    def __init__(s,n,slim=None):
        bpy.ops.import_scene.fbx(filepath=f'{B}\\{n}.fbx',automatic_bone_orientation=False,ignore_leaf_bones=False);s.arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];me=[o for o in bpy.data.objects if o.type=='MESH'][0];s.V,s.F=ev(me);s.names=[g.name for g in me.vertex_groups];s.W=np.zeros((len(s.V),len(s.names)),'f4')
        for i,v in enumerate(me.data.vertices):
            for g in v.groups:s.W[i,g.group]=g.weight
        s.W/=s.W.sum(1,keepdims=True)+1e-9;s.T=[]
        for f in s.F:
            for k in range(1,len(f)-1):s.T.append((f[0],f[k],f[k+1]))
        s.T=np.array(s.T);s.bvh=BVHTree.FromPolygons([Vector(v) for v in s.V],[tuple(int(i) for i in t) for t in s.T]);s.b={b.name:np.array(s.arm.matrix_world@b.head_local) for b in s.arm.data.bones};s.me=me
        ex=[b.name for b in s.arm.data.bones if b.name not in s.names];s.names+=ex;s.W=np.c_[s.W,np.zeros((len(s.W),len(ex)),'f4')]
        # closed smooth body: hides the mannequin's panel lines
        m=bpy.data.meshes.new('b');m.from_pydata([tuple(v) for v in s.V],[],s.F);o=bpy.data.objects.new('b',m);bpy.context.scene.collection.objects.link(o);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.0085;q=o.modifiers.new('s','SMOOTH');q.iterations=14;q.factor=.6;dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg).to_mesh();s.S=np.array([v.co for v in e.vertices]);s.SN=np.array([v.normal for v in e.vertices]);s.SF=np.array([list(p.vertices)[:4] if len(p.vertices)>=4 else list(p.vertices)+[p.vertices[-1]] for p in e.polygons]);bpy.data.objects.remove(o)
        if slim: # lighter young-adult build: flesh drawn towards the bones, skeleton untouched so every animation still fits
            Sg=[('upperarm','lowerarm',slim['arm']),('lowerarm','hand',slim['arm']),('thigh','calf',slim['leg']),('calf','foot',slim['leg'])];P=s.S.copy();num=np.zeros_like(P);den=np.zeros(len(P))+1e-9
            for a_,b_,k in Sg:
                for q in'lr':
                    a,b=s.b[f'{a_}_{q}'],s.b[f'{b_}_{q}'];d=b-a;u=((P-a)@d)/(d@d);uu=np.clip(u,0,1);c=a+uu[:,None]*d;r=np.linalg.norm(P-c,axis=1);w=np.exp(-(r/.085)**4)*ss(-.12,.12,u)*ss(1.15,.95,u);num+=(P-c)*((k-1)*w)[:,None];den+=0*w
            P=P+num;z=P[:,2];tor=np.exp(-((np.abs(P[:,0])/.21)**8))*ss(.92,1.0,z)*ss(1.52,1.44,z);wa=np.exp(-((z-1.10)/.095)**2);sh=ss(1.33,1.43,z)*ss(1.56,1.50,z);P[:,0]*=1-tor*((1-slim['torso'])+.055*wa)-.055*sh*np.exp(-((np.abs(P[:,0])-.13)/.09)**2);cy=.005;P[:,1]=cy+(P[:,1]-cy)*(1-tor*((1-slim['torso'])*.8+.03*wa));s.S=P
        s.SW=s.wt(s.S);s.sb=BVHTree.FromPolygons([Vector(v) for v in s.S],[tuple(int(i) for i in dict.fromkeys(t)) for t in s.SF]);s.mx=s.SW.argmax(1);s._t=~np.isin(s.mx,[i for i,n_ in enumerate(s.names) if any(x in n_ for x in('arm','hand','thumb','index','middle','ring','pinky'))]);s.tb=BVHTree.FromPolygons([Vector(v) for v in s.S],[tuple(int(i) for i in dict.fromkeys(t)) for t in s.SF if s._t[t].all()]);s.g=lambda *k:np.isin(s.mx,[i for i,n_ in enumerate(s.names) if any(x in n_ for x in k)])
    def wt(s,P):
        O=np.zeros((len(P),len(s.names)),'f4')
        for i,p in enumerate(P):
            c,n,f,d=s.bvh.find_nearest(Vector(p));t=s.T[f];a,b,e=s.V[t];v0,v1,v2=b-a,e-a,np.array(c)-a;d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1;q=d00*d11-d01*d01+1e-12;v=(d11*d20-d01*d21)/q;w=(d00*d21-d01*d20)/q;O[i]=np.clip([1-v-w,v,w],0,1)@s.W[t]
        return O/(O.sum(1,keepdims=True)+1e-9)
class Char:
    def __init__(s,b):s.b=b;s.P=[]
    def add(s,mat,V,F,W=None,col=(.5,.5,0,0),uv=None,smooth=True):
        V=np.asarray(V,float);F=np.asarray(F,int).reshape(-1,4);W=s.b.wt(V) if W is None else(s.one(W,len(V)) if isinstance(W,(str,dict)) else W);C=np.broadcast_to(np.asarray(col,float),(len(V),4)).copy();s.P.append((mat,V,F,W,C,uv,smooth))
    def one(s,w,n):
        w={w:1.} if isinstance(w,str) else w;O=np.zeros((n,len(s.b.names)),'f4')
        for k,v in w.items():O[:,s.b.names.index(k)]=v
        return O
    def shell(s,mat,mask,off,col=(.5,.5,0,0),fold=0,ff=(26,9,34),W=None,it=0):
        """garment cut from the smooth body: keeps the body's own skin weights"""
        b=s.b;f=b.SF[mask[b.SF].all(1)];ids=np.unique(f);mp=np.full(len(b.S),-1);mp[ids]=np.arange(len(ids));P,N=b.S[ids],b.SN[ids];o=off(P) if callable(off) else off;fo=fold(P) if callable(fold) else fold
        w=np.sin(P[:,2]*ff[0]*2+4*np.sin(P[:,0]*ff[1]+P[:,1]*ff[1]*.7))+.6*np.sin(P[:,2]*ff[2]*1.7+P[:,0]*ff[0]+P[:,1]*19);V=P+N*(o+fo*w)[:,None];s.add(mat,V,mp[f],b.SW[ids],col);return ids
    def tube(s,mat,P,r,n=10,W=None,col=(.5,.5,0,0),flat=1.,cap=True):
        P=np.array(P,float);r=np.broadcast_to(np.asarray(r,float),(len(P),));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;a=np.cross(T,[0,.12,1.]);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;c=np.cross(T,a);t=np.arange(n)*2*pi/n;V=(P[:,None]+r[:,None,None]*(np.cos(t)[None,:,None]*a[:,None]+flat*np.sin(t)[None,:,None]*c[:,None])).reshape(-1,3);i=np.arange(len(P)*n).reshape(-1,n);F=np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4)
        if cap:F=np.concatenate([F]+[np.array([[q[0],q[j],q[j+1],q[j+1]] if fl else [q[0],q[j+1],q[j],q[j]] for j in range(1,n-1)]) for q,fl in((i[0],0),(i[-1],1))])
        if isinstance(W,np.ndarray):W=np.repeat(W,n,0)
        s.add(mat,V,F,W,col)
    def ring(s,mat,z,r0,r1,n,prof,W=None,col=(.5,.5,0,0),cen=None):
        """horizontal band that hugs the body: prof = [(outward offset, dz)]"""
        t=np.arange(n)*2*pi/n;Z=[]
        for o,dz in prof:
            for a in t:Z.append(s.hug(a,z+dz,cen)+np.array([math.cos(a),math.sin(a),0])*o)
        i=np.arange(len(prof)*n).reshape(-1,n);s.add(mat,Z,np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),W,col)
    def hug(s,a,z,cen=None):
        c=np.array([0,.0,z]) if cen is None else np.array([*cen,z]);d=np.array([math.cos(a),math.sin(a),0]);h=s.b.sb.ray_cast(Vector(c+d*.34),Vector(-d),.34);p=np.array(h[0]) if h[0] else c+d*.1;return p
    def skirt(s,mat,z0,z1,off,flare,nf,amp,col,open_=0,lag=.6,sc=.8):
        """hanging cloth with pleats; follows the pelvis at the top and the thighs lower down"""
        n,m=120,26;t=np.arange(n+1)*2*pi/n if not open_ else np.linspace(-pi/2+open_,1.5*pi-open_,n+1);V=[];C=[];W=[];b=s.b;ip,il,ir=[b.names.index(k) for k in('pelvis','thigh_l','thigh_r')];top=np.array([s.hug(a,z0) for a in t])
        for j in range(m):
            u=j/(m-1);z=z0+(z1-z0)*u;f=1+.25*np.sin(3*t+1);w=np.sin(nf*t+.6*np.sin(2*t))*amp*u**.8*f+.35*amp*u*np.sin(2.3*nf*t+4*u);r=off+flare*u**1.15*(sc+.2*np.cos(2*t))+w;D=np.stack([np.cos(t),np.sin(t),0*t],-1);P=top*np.array([1,1,0])+D*r[:,None];P[:,2]=z+.012*u*np.sin(5*t);V.append(P);l=np.clip(.62*ss(.1,.95,u),0,1);sx=ss(-.13,.13,P[:,0]);q=np.zeros((n+1,len(b.names)),'f4');q[:,ip]=1-l;q[:,il]=l*sx;q[:,ir]=l*(1-sx);W.append(q);c=np.tile(col,(n+1,1)).astype(float);c[:,2]=lag*u*u;C.append(c)
        V,W,C=np.concatenate(V),np.concatenate(W),np.concatenate(C);k=np.arange(m*(n+1)).reshape(m,n+1);F=np.stack([k[1:,:-1],k[1:,1:],k[:-1,1:],k[:-1,:-1]],-1).reshape(-1,4);s.add(mat,V,F,W,C);s.add(mat,V*np.array([.985,.985,1.]),F[:,::-1],W,C)
    def cape(s,mat,z1,col,wid=1.25,hood=True,z0=1.50):
        n,m=96,40;t=np.linspace(-pi/2+.62/wid,1.5*pi-.62/wid,n);V,W,C=[],[],[];b=s.b;ix=lambda k:b.names.index(k)
        for j in range(m):
            u=j/(m-1);z=z0+(z1-z0)*u;sh=ss(0,.17,u);D=np.stack([np.cos(t),np.sin(t),0*t],-1);k_=.90 if getattr(s,'slim',False) else 1.;rx=.078+.178*sh*k_+.10*u*(k_-.08);ry=.078+.085*sh+.17*u*k_;P=np.stack([D[:,0]*rx,D[:,1]*ry+.015+.035*u,np.full(n,z)],-1);P[:,2]-=.085*sh*np.abs(D[:,0])**1.5*(1-.4*u);fo=np.sin(11*t+1.2*np.sin(2*t))*(.004+.026*u)+.4*np.sin(25*t+3*u)*.012*u;P+=D*fo[:,None]
            for i in range(n):
                if u<.62:
                    h=b.tb.find_nearest(Vector(P[i]));q,nn=np.array(h[0]),np.array(h[1]);dd=(P[i]-q)@nn
                    if dd<.034:P[i]=P[i]+nn*(.034-dd)
            V.append(P);q=np.zeros((n,len(b.names)),'f4');l=ss(.05,.5,u);ar=.34*sh*(1-l)*ss(.35,.9,np.abs(D[:,0]));q[:,ix('spine_05')]=(1-l)-ar;q[:,ix('clavicle_l')]=np.where(D[:,0]>0,ar,0);q[:,ix('clavicle_r')]=np.where(D[:,0]<=0,ar,0);q[:,ix('spine_03')]=l*(1-ss(.5,.95,u)*.55);q[:,ix('pelvis')]=l*ss(.5,.95,u)*.55;W.append(q);c=np.tile(col,(n,1)).astype(float);c[:,2]=ss(.22,1,u);C.append(c)
        V,W,C=map(np.concatenate,(V,W,C));k=np.arange(m*n).reshape(m,n);F=np.stack([k[1:,:-1],k[1:,1:],k[:-1,1:],k[:-1,:-1]],-1).reshape(-1,4);s.add(mat,V,F,W,C);s.add(mat,V-np.stack([np.cos(np.tile(t,m)),np.sin(np.tile(t,m)),0*np.tile(t,m)],-1)*.006,F[:,::-1],W,C)
        if hood: # hood resting on the back, plus a soft rolled collar
            for rr,zz,yy,w_,f_ in((.078,1.520,.010,.017,1.5),(.086,1.500,.014,.018,1.5),(.096,1.482,.022,.018,1.5)):
                a=np.linspace(0,2*pi,49);s.tube(mat,np.stack([rr*np.cos(a)*1.06,yy+rr*np.sin(a),zz+.022*np.sin(a)+.006*np.sin(5*a)],-1),w_*(1+.22*np.sin(7*a+1+zz*90)+.12*np.sin(13*a)),12,{'spine_05':.75,'neck_01':.25},col,f_,False)
            a=np.linspace(-.15,pi+.15,26);U=np.linspace(0,1,14);P=[]
            for u in U:R_=.105+.055*math.sin(pi*u)**.8;P.append(np.stack([R_*np.cos(a)*1.12,.05+R_*np.sin(a)*(.72+.35*u)+.03*math.sin(pi*u),1.53-.27*u+.035*np.cos(2*a)*u+.007*np.sin(9*a+5*u)],-1))
            P=np.array(P);k=np.arange(14*26).reshape(14,26);F=np.stack([k[1:,:-1],k[1:,1:],k[:-1,1:],k[:-1,:-1]],-1).reshape(-1,4);s.add(mat,P.reshape(-1,3),F,{'spine_05':1.},col);s.add(mat,P.reshape(-1,3)*np.array([.96,.985,1]),F[:,::-1],{'spine_05':1.},col)
    def head(s,fem=True,skin=.5,lip=.5,brow=.3,hs=1.,seed=0):
        global FACE
        V,F,M,UV=FACE;V=V.copy();b=s.b.b;fb=np.array([0,.0,1.44]);r=np.random.default_rng(seed);E=np.array([.031,-.093,1.603])
        x,y,z=V.T;ax=np.abs(x);front=ss(.02,-.06,y)
        if fem: # narrower jaw, softer brow, smaller nose, fuller lips, slightly larger eyes
            j=ss(1.575,1.49,z)*ss(1.44,1.475,z);V[:,0]*=1-.085*j;V[:,1]+=.004*j*front;no=np.exp(-((x/.019)**2+((z-1.567)/.024)**2))*ss(-.09,-.115,y);V[:,0]*=1-.16*no;V[:,1]+=.0045*no;bz=np.exp(-((z-1.629)/.014)**2)*front;V[:,1]+=.0032*bz;ck=np.exp(-(((ax-.046)/.02)**2+((z-1.563)/.02)**2))*front;V[:,1]-=.0032*ck;li=np.exp(-((x/.022)**2+((z-1.533)/.0085)**2))*front;V[:,1]-=.0028*li
        else:j=ss(1.575,1.49,z)*ss(1.44,1.475,z);V[:,0]*=1+.05*j;V[:,1]-=.003*j*front;bz=np.exp(-((z-1.629)/.013)**2)*front;V[:,1]-=.002*bz
        yg=getattr(s,'young',0.)
        if yg: # 18-19: rounder cheeks, shorter lower face, small nose and chin, larger eyes, smoother brow
            x,y,z=V.T.copy();ax=np.abs(x);front=ss(.02,-.06,y)
            for sd in(-1,1):
                c0=np.array([sd*E[0],-.088,E[2]]);d=(V-c0)*np.array([1,.8,1]);g=np.exp(-((d**2).sum(1)/.0215**2)**1.5);V=c0+(V-c0)*(1+.095*g*yg)[:,None]
            lo=ss(1.575,1.50,z);V[:,2]+=.0065*lo*ss(1.44,1.485,z)*yg;V[:,0]*=1-.05*yg*ss(1.545,1.495,z)*ss(1.44,1.475,z)
            ck=np.exp(-(((ax-.043)/.019)**2+((z-1.548)/.019)**2))*front;V[:,1]-=.0042*ck*yg;V[:,0]+=np.sign(x)*.0024*ck*yg
            no=np.exp(-((x/.017)**2+((z-1.562)/.02)**2))*ss(-.092,-.118,y);V[:,0]*=1-.13*no*yg;V[:,1]+=.0042*no*yg;V[:,2]+=.0016*no*yg
            tm=np.exp(-(((ax-.052)/.016)**2+((z-1.60)/.03)**2));V[:,0]+=np.sign(x)*.0016*tm*yg;chn=np.exp(-((x/.02)**2+((z-1.487)/.013)**2))*front;V[:,1]+=.0025*chn*yg;x,y,z=V.T.copy();ax=np.abs(x)
        V[:,0]*=1+r.normal(0,.018)*ss(1.5,1.6,V[:,2]);V[:,2]+=r.normal(0,.0022)*np.exp(-((z-1.57)/.02)**2)*front;c=np.array([0,-.01,1.54]);V=c+(V-c)*hs;V+=np.array([0,b['head'][1]+.012,b['head'][2]-1.54+.004]);dz=b['head'][2]-1.54+.004;zz=V[:,2]-dz
        W=np.zeros((len(V),len(s.b.names)),'f4');h=ss(1.475,1.53,zz-.35*V[:,1]*0);n2=ss(1.44,1.485,zz)*(1-h);W[:,s.b.names.index('head')]=h;W[:,s.b.names.index('neck_02')]=n2;W[:,s.b.names.index('neck_01')]=1-h-n2
        # face paint in vertex colour: R lips, G blush, B brow/lash line, A skin tone
        lipm=np.exp(-(((x/.0245)**2)+((z-1.533)/.0078)**2)**2)*ss(-.095,-.11,y);bl=np.exp(-(((ax-.043)/.021)**2+((z-1.565)/.017)**2))*front+.7*np.exp(-((x/.012)**2+((z-1.566)/.012)**2))*front;arc=1.6305+.0055*(1-((ax-.034)/.024)**2);brm=np.exp(-((z-arc)/.0033)**2)*ss(.009,.014,ax)*ss(.061,.050,ax)*front
        col=np.stack([lipm*lip*1.6,bl,brm*brow*2.4,np.full(len(V),skin)],-1).clip(0,1);s.hc=np.array([0,b['head'][1]+.012+.012,b['head'][2]+.095]);s.dz=dz;s.HV=V[M==0]
        for k,nm in((0,'skin'),(1,'teeth'),(3,'eye'),(4,'eye')):
            f=F[M==k] if False else F[np.array([M[q[0]]==k for q in F])]
            if k==0:f=f[(zz[f]>1.405+.35*np.maximum(np.abs(V[f][:,:,0])-.055,0)).all(1)&(np.abs(V[f][:,:,0])<.10).all(1)]
            if len(f):ids=np.unique(f);mp=np.full(len(V),-1);mp[ids]=np.arange(len(ids));s.add(nm,V[ids],mp[f],W[ids],col[ids],UV[ids])
    def scalp(s,th,ph,off):
        """point on the skull in spherical angles (th from the crown, ph 0 = left ear, -90 = face)"""
        d=np.array([math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)]);h=s.hb.ray_cast(Vector(s.hc+d*.3),Vector(-d),.3);p=np.array(h[0]) if h[0] else s.hc+d*.1;return p+d*off,d
    def hair(s,col,style='braid',seed=3,hat=False):
        r=np.random.default_rng(seed);V,F,M,UV=FACE;f=F[np.array([M[q[0]]==0 for q in F])];ids=np.unique(f);mp=np.full(len(V),-1);mp[ids]=np.arange(len(ids));P=[p for p in s.P if p[0]=='skin'][-1];s.hb=BVHTree.FromPolygons([Vector(v) for v in P[1]],[tuple(int(i) for i in dict.fromkeys(q)) for q in P[2]]);nape=np.array([0,s.hc[1]+.098,s.hc[2]-.085]);line=lambda ph:.99+.26*ss(-.97,-.5,np.sin(ph))+1.02*ss(-.35,.55,np.sin(ph))
        s.line=line;N,Mm=64,20;cap=[]
        for j in range(Mm):
            for i in range(N):ph=2*pi*i/N;cap.append(s.scalp(line(ph)*j/(Mm-1)*.915+1e-3,ph,.0055*(1-ss(.8,1,j/(Mm-1))*.75))[0])
        k=np.arange(N*Mm).reshape(Mm,N);s.add('hair',cap,np.stack([k[1:],np.roll(k,-1,1)[1:],np.roll(k,-1,1)[:-1],k[:-1]],-1).reshape(-1,4),'head',(col,.35,0,0),np.stack([np.tile(np.arange(N)/N*9,Mm),np.repeat(np.arange(Mm)/Mm,N)],-1))
        def strip(Q,w,nrm,W,c):
            Q=np.array(Q);T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;sd=np.cross(T,nrm);sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9;m=len(Q);u=np.linspace(0,1,m);ww=w*np.sin(pi*np.clip(u*.93+.05,0,1))**.45;X=np.concatenate([Q-sd*ww[:,None],Q+nrm*ww[:,None]*.45,Q+sd*ww[:,None]]);k=np.arange(3*m).reshape(3,m);f=np.concatenate([np.stack([k[a,:-1],k[a+1,:-1],k[a+1,1:],k[a,1:]],-1) for a in(0,1)]);uv=np.stack([np.repeat([0,.5,1],m)+r.random()*7,np.tile(u,3)],-1);s.add('hair',X,np.concatenate([f,f[:,::-1]]),W,(np.clip(c+r.normal(0,.05),0,1),r.random(),0,0),uv)
        tgt=nape if style in('braid','bun') else None
        for i in range(0):
            ph=r.uniform(0,2*pi);th0=line(ph)*math.sqrt(r.uniform(.03,1.));Q,Nn=[],[];off=r.uniform(.007,.0135);a0=np.array([math.sin(th0)*math.cos(ph),math.sin(th0)*math.sin(ph),math.cos(th0)])
            if tgt is not None:a1=nape-s.hc;a1/=np.linalg.norm(a1);mid=np.array([a0[0]*1.15,.10+.35*abs(a0[0]),1.02-.55*abs(a0[0])]);bk=float(ss(.25,-.15,a0[1]));mid=mid*bk+(1-bk)*(a0+a1)*.75;K=np.linspace(0,1,16);D=[(1-q)**2*a0+2*q*(1-q)*1.25*mid+q*q*a1 for q in K]
            else:
                dn=np.array([a0[0]*1.1+(1.9 if a0[0]>=0 else -1.9)*max(0,-a0[1])**.7,a0[1]*.8+.55,-1.]);D=[];q=a0.copy()
                for _ in range(12):D.append(q.copy());q=q+.13*(dn-(dn@q)*q);q/=np.linalg.norm(q)
            for d in D:d=d/np.linalg.norm(d);p,_=s.scalp(math.acos(np.clip(d[2],-1,1)),math.atan2(d[1],d[0]),off);Q.append(p);Nn.append(d)
            Q=np.array(Q)
            if tgt is None and style=='long':
                e=Q[-1];ex=np.array([[e[0]*1.02+r.normal(0,.004),e[1]+.012*math.sin(q*3)+r.normal(0,.004),e[2]-.17*q] for q in np.linspace(.12,1,8)]);Q=np.concatenate([Q,ex]);Nn+= [Nn[-1]]*8
            strip(Q,r.uniform(.0016,.0034),np.array(Nn),'head',col)
        if style=='braid':
            L_=np.linspace(0,1,64);base=np.stack([.012+.085*ss(0,.4,L_),nape[1]+.012-.0*L_-.145*ss(.15,.62,L_)*1.0,nape[2]-.015-.40*L_],-1);sw=s.b
            rd=.017*(1-.45*L_)*(1-ss(.93,1,L_)*.5)
            for i in range(len(base)): # hug the back of the neck so the braid grows out of the gathered hair
                if base[i][2]>1.50:
                    h=s.hb.ray_cast(Vector((base[i][0],.4,base[i][2])),Vector((0,-1,0)),.5)
                    if h[0]:base[i][1]=h[0][1]+rd[i]*(.55+.5*min(1,i/6))
            for i in range(len(base)):
                h=sw.sb.find_nearest(Vector(base[i]));q,nn=np.array(h[0]),np.array(h[1]);dd=(base[i]-q)@nn
                if dd<.05 and base[i][2]<1.56:base[i]+=nn*(.05-dd)
            for _ in range(6):base[1:-1]=.25*base[:-2]+.5*base[1:-1]+.25*base[2:]
            W=np.zeros((64,len(s.b.names)),'f4');h=1-ss(.02,.3,L_);W[:,s.b.names.index('head')]=h;W[:,s.b.names.index('spine_05')]=(1-h)*.8;W[:,s.b.names.index('spine_04')]=(1-h)*.2;rd=.017*(1-.45*L_)*(1-ss(.93,1,L_)*.5)
            for k in range(3):
                q=L_*2*pi*6.5+2*pi*k/3;P=base+np.stack([np.cos(q)*rd*1.05,np.sin(2*q)*rd*.55,0*q],-1);s.tube('hair',P,rd*.80,9,W,(np.clip(col+.04*(k-1),0,1),.2+.3*k,0,0))
            s.braid=(base,rd)
            s.tube('leather',base[56:59],.0165,10,W[56:59],(.3,.5,0,0));s.tube('hair',np.concatenate([base[58:],[base[-1]+[0,0,-.03],base[-1]+[.004,0,-.06]]]),[.012,.014,.015,.015,.014,.013,.008,.002][:len(base[58:])+2],9,np.concatenate([W[58:],W[-1:],W[-1:]]),(col,.6,0,0))
            for sd in(-1,1): # loose strands beside the face
                for q in range(0):a_=(-.92+.022*q);p0,d0=s.scalp(line(a_)*.97,a_ if sd>0 else pi-a_,.004);u=np.linspace(0,1,10);strip(np.stack([p0[0]+sd*(.013*np.sin(u*2.4+.05*q)+.010*u),p0[1]-.007*np.sin(u*pi)+.010*u+.0009*q,p0[2]-(.105+.0045*((q*7)%16))*u],-1),.0011,np.tile(np.array([sd*.8,-.6,0]),(10,1)),'head',col+.05)
        if style=='bun':
            for q in range(5):a=np.linspace(0,2*pi,30);rr=.03-.005*q;s.tube('hair',np.stack([rr*np.cos(a),nape[1]+.022+.006*q+.004*np.sin(3*a+q),nape[2]+.05+rr*np.sin(a)],-1),.0125,8,'head',(np.clip(col+.03*(q-2),0,1),.2*q,0,0),1.,False)
    def groom(s,style,n,seed=3,hat=False,wave=.0016):
        """true strands: grown from the scalp, combed over the skull, gathered into the hairstyle"""
        r=np.random.default_rng(seed+50);nape=np.array([0,s.hc[1]+.098,s.hc[2]-.085]);line=s.line;K=22;C=[];gather=style in('braid','bun');ncl=420;cl=r.normal(0,1,(ncl,4))
        for i in range(n):
            ph=r.uniform(0,2*pi);u=math.sqrt(r.uniform(.0,1.));th=line(ph)*u*(1+r.normal(0,.012));a0=np.array([math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th)]);c=cl[int((ph/(2*pi)*30)%30)*14+int(u*13.99)];q=np.linspace(0,1,K)[:,None]
            if gather:a1=nape-s.hc;a1/=np.linalg.norm(a1);mid=np.array([a0[0]*1.15,.10+.35*abs(a0[0]),1.02-.55*abs(a0[0])]);bk=float(ss(.25,-.15,a0[1]));mid=mid*bk+(1-bk)*(a0+a1)*.75;D=(1-q)**2*a0+2*q*(1-q)*1.25*mid+q*q*(a1+np.array([r.normal(0,.05),0,r.normal(0,.05)]));m=K
            else:
                side=1 if a0[0]+.02*c[0]>=0 else -1;dn=np.array([a0[0]*1.1+1.9*side*max(0,-a0[1])**.7,a0[1]*.8+.55,-1.])+.10*c[:3];D=[];d=a0.copy();lim=1.62 if style=='long' else 1.42+.12*c[1]
                for _ in range(K):D.append(d.copy());d=d+(.115 if math.acos(np.clip(d[2],-1,1))<lim else 0)*(dn-(dn@d)*d);d/=np.linalg.norm(d)
                D=np.array(D)
            lift=.0022+.0085*r.random()**1.3;tt=np.linspace(0,1,K);off=.0006+lift*np.sin(pi*np.clip(tt*1.15,0,1))**.6*(1. if not gather else (1-ss(.75,1,tt)*.6));P=np.empty((K,3))
            for j,d in enumerate(D):
                d=d/(np.linalg.norm(d)+1e-9);h=s.hb.ray_cast(Vector(s.hc+d*.3),Vector(-d),.3);P[j]=(np.array(h[0]) if h[0] else s.hc+d*.1)+d*off[j]
            if style=='braid': # carry on into the top of the braid
                a_=r.uniform(0,2*pi);q_=s.braid[1][5]*.9*math.sqrt(r.random());e=s.braid[0][7]+np.array([math.cos(a_)*q_,math.sin(a_)*q_*.7,0]);f=np.linspace(0,1,8)[1:,None];X=np.concatenate([P[:-3],P[-4]*(1-f)**2+2*f*(1-f)*(P[-1]*.4+.6*np.array([e[0],P[-1][1]+.004,P[-1][2]]))+e*f*f]);P=np.array([[np.interp(x,np.linspace(0,1,len(X)),X[:,k]) for k in range(3)] for x in np.linspace(0,1,K)])
            w=wave*(.3+c[3]*.25);P+=np.stack([np.sin(tt*9+c[0]*3),np.cos(tt*7+c[1]*3),np.sin(tt*8+c[2]*3)],-1)*w*tt[:,None]+r.normal(0,.00035,(K,3))*tt[:,None]
            if style=='long':
                L=.15+.06*r.random()+.01*c[0];e=P[-1].copy();o_=np.array([D[-1][0],D[-1][1],0]);o_/=np.linalg.norm(o_)+1e-9;f=np.linspace(0,1,12)[1:,None];P=np.concatenate([P[::2],e+o_*(.012*np.sin(f*3+c[1])+.004)+np.array([0,.02,-1.])*L*f+np.c_[np.sin(f*8+c[0]),np.cos(f*7+c[2]),0*f]*.0045*f])
                P=np.array([np.array([np.interp(x,np.linspace(0,1,len(P)),P[:,k]) for k in range(3)]) for x in np.linspace(0,1,K)])
            C.append(P)
        G=[(np.array(C),.000042,.000014)]
        if style=='braid':
            L_=np.linspace(0,1,64);base,rd=s.braid;pl=[]
            for k in range(3):
                q=L_*2*pi*6.5+2*pi*k/3;ax=base+np.stack([np.cos(q)*rd*1.05,np.sin(2*q)*rd*.55,0*q],-1);T=np.gradient(ax,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;a=np.cross(T,[0,.12,1.]);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(T,a)
                for i in range(1500):
                    rr=rd*.98*math.sqrt(r.random())*(1+.12*r.normal());an=r.uniform(0,2*pi)+L_*r.uniform(-1.4,1.4);X=ax+a*(np.cos(an)*rr)[:,None]+b*(np.sin(an)*rr)[:,None]+r.normal(0,.00022,(64,3));e=int(r.integers(44,64));X=X[:e]
                    if r.random()<.10:X=X+np.outer(np.linspace(0,1,e)**4,r.normal(0,.011,3))
                    pl.append(np.array([[np.interp(x,np.linspace(0,1,e),X[:,j]) for j in range(3)] for x in np.linspace(0,1,40)]))
            tl=[];e=base[-1];d=base[-1]-base[-5];d/=np.linalg.norm(d)
            for i in range(1100):a=r.uniform(0,2*pi);rr=.0085*math.sqrt(r.random());o_=np.array([math.cos(a)*rr,math.sin(a)*rr,0]);f=np.linspace(0,1,10)[:,None];tl.append(base[57]+o_+(e-base[57])*f*1.1+np.array([0,0,-1.])*f*f*(.045+.02*r.random())+o_*np.sin(f*2.6)*.9)
            G+=[(np.array(pl),.00004,.000016),(np.array(tl),.00004,.00001)]
        if gather: # soft baby hairs round the face, and loose strands
            fl=[]
            for i in range(520):
                sd=1 if r.random()<.5 else -1;a_=r.uniform(-1.25,-.35);ph=a_ if sd>0 else pi-a_;d=np.array([math.sin(line(ph))*math.cos(ph),math.sin(line(ph))*math.sin(ph),math.cos(line(ph))]);h=s.hb.ray_cast(Vector(s.hc+d*.3),Vector(-d),.3);p=np.array(h[0]) if h[0] else s.hc+d*.1;L=r.uniform(.012,.045) if i>150 else r.uniform(.06,.125);f=np.linspace(0,1,14)[:,None];u=f[:,0];fl.append(p+d*(.001+.010*np.sin(f*2.1)*L/.1)+np.c_[sd*(.010*u+.006*np.sin(u*4+i)),.012*u-.004*np.sin(u*3),-u]*np.array([1,1,L])+r.normal(0,.0005,(14,3))*f)
            G.append((np.array(fl),.000032,.000008))
        s.G=getattr(s,'G',[])+G
    def groom_beard(s,L_,seed=4,n=5200):
        r=np.random.default_rng(seed);C=[]
        tries=0
        while len(C)<n and tries<n*12:
            tries+=1
            a=r.uniform(-1.3,1.3);z=1.468+.072*r.random()+.030*abs(a)
            if abs(a)>.75 and r.random()<.35:continue
            d=np.array([math.sin(a),-math.cos(a),0]);h=s.hb.ray_cast(Vector(np.array([0,.0,z+s.dz])+d*.2),Vector(-d),.2)
            if not h[0]:continue
            p=np.array(h[0])
            if abs(p[0])<.023 and 1.520<z<1.543:continue
            N=np.array(h[1]);u=np.linspace(0,1,8)[:,None];L=L_*r.uniform(.55,1.1)*(1-.35*abs(a));C.append(p+N*(.0004+.010*np.sin(u*1.6)*min(L/.04,1.2))+np.array([p[0]*.35,-.05,-1.])*u*L+np.c_[np.sin(u*6+p[0]*220),np.cos(u*5+p[2]*200),0*u]*.0016*u+r.normal(0,.0004,(8,3))*u)
        s.G=getattr(s,'G',[])+[(np.array(C),.00005,.00002)]
    def beard(s,col,L_=.05,seed=4):
        r=np.random.default_rng(seed);z0=s.dz
        for i in range(420):
            a=r.uniform(-1.25,1.25);z=1.475+.06*r.random()+.028*abs(a);d=np.array([math.sin(a),-math.cos(a),0]);h=s.hb.ray_cast(Vector(np.array([0,.0,z+z0])+d*.2),Vector(-d),.2)
            if not h[0]:continue
            p=np.array(h[0])
            if abs(p[0])<.024 and 1.523<z<1.545:continue
            u=np.linspace(0,1,5)[:,None];Q=p+d*(.003+.008*np.sin(u*2))+np.array([0,0,-1.])*u*L_*r.uniform(.5,1.1)+d*u*.01;sd=np.array([d[1],-d[0],0])*.0035;X=np.concatenate([Q-sd*(1-u*.8),Q+sd*(1-u*.8)]);k=np.arange(10).reshape(2,5);f=np.stack([k[0,:-1],k[1,:-1],k[1,1:],k[0,1:]],-1);s.add('hair',X,np.concatenate([f,f[:,::-1]]),'head',(np.clip(col+r.normal(0,.06),0,1),r.random(),0,0),np.stack([np.repeat([0,1],5)+r.random()*5,np.tile(u[:,0],2)],-1))
    def finish(s,name):
        if getattr(s,'G',None):strands.write(R+'\\SourceArt\\Groom\\GR_'+name+'.abc',s.G)
        mats=[];vs,fs,ws,cs,us,mi,sm=[],[],[],[],[],[],[];n=0
        for m,V,F,W,C,uv,smo in s.P:
            if m not in mats:mats.append(m)
            if uv is None:uv=np.stack([np.arctan2(V[:,1],V[:,0])*.55+V[:,0]*.2,V[:,2]*1.6],-1) if m!='leather' else np.stack([V[:,0]*1.7+V[:,1]*1.2,V[:,2]*1.7],-1)
            vs.append(V);fs.append(F+n);ws.append(W);cs.append(C);us.append(uv);mi+= [mats.index(m)]*len(F);sm+=[smo]*len(F);n+=len(V)
        V,F,W,C,U=map(np.concatenate,(vs,fs,ws,cs,us));me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],[tuple(dict.fromkeys(int(i) for i in f)) for f in F]);[me.materials.append(bpy.data.materials.new('MC_'+m)) for m in mats];ok=[len(set(f))>2 for f in F];assert len(me.polygons)==len(F),(len(me.polygons),len(F))
        me.polygons.foreach_set('material_index',mi);me.polygons.foreach_set('use_smooth',sm);l=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',l);a=me.uv_layers.new(name='UVMap');a.data.foreach_set('uv',U[l].astype('f4').ravel());c=me.color_attributes.new('Col','BYTE_COLOR','CORNER');c.data.foreach_set('color_srgb',C[l].astype('f4').ravel());o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);W=np.where(W<.01,0,W);top=np.sort(W,1)[:,-6][:,None];W=np.where(W<top,0,W);W/=W.sum(1,keepdims=True)+1e-9
        for j,nm in enumerate(s.b.names):
            q=np.nonzero(W[:,j])[0]
            if len(q):
                g=o.vertex_groups.new(name=nm)
                for i in q:g.add([int(i)],float(W[i,j]),'REPLACE')
        o.parent=s.b.arm;md=o.modifiers.new('a','ARMATURE');md.object=s.b.arm;bpy.data.objects.remove(s.b.me)
        for e in [e for e in bpy.data.objects if e.type=='EMPTY']:bpy.data.objects.remove(e)
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);s.b.arm.select_set(True);bpy.context.view_layer.objects.active=s.b.arm
        bpy.ops.export_scene.fbx(filepath=f'{OUT}\\SK_{name}.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',colors_type='SRGB',use_armature_deform_only=False,armature_nodetype='NULL');print('PERSON',name,len(V),'verts',len(F),'faces',mats,flush=True);return o
def load_face():
    global FACE
    bpy.ops.import_scene.fbx(filepath=B+'\\Face.fbx');o=[o for o in bpy.data.objects if o.type=='MESH'][0];me=o.data;V=np.array([o.matrix_world@v.co for v in me.vertices]);keep=[p for p in me.polygons if p.material_index in(0,1,3,4,6)];F=np.array([list(p.vertices)[:4] if len(p.vertices)>3 else list(p.vertices)+[p.vertices[-1]] for p in keep]);M=np.full(len(V),-1);UV=np.zeros((len(V),2));ul=me.uv_layers[0].data
    for p in keep:
        for li in p.loop_indices:vi=me.loops[li].vertex_index;M[vi]=p.material_index;UV[vi]=ul[li].uv
    FACE=(V,F,M,UV);wipe()
def common(c,b,boot=.40,trz=1.03,tr=(.5,.5,0,0),glove=True):
    S=b.S;arm=b.g('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky');leg=b.g('thigh','calf','foot','ball','pelvis')&~arm;z=S[:,2]
    c.shell('trousers',leg&(z<trz)&(z>boot-.05),lambda P:.007+.006*ss(boot+.12,boot+.02,P[:,2]),tr,lambda P:.0028*ss(.3,.55,P[:,2])*ss(.95,.6,P[:,2])+.001)
    c.shell('leather',(b.g('calf','foot','ball'))&(z<boot),lambda P:.0095+.004*ss(boot-.07,boot,P[:,2])+.005*ss(.05,.0,P[:,2]),(.25,.5,0,0),lambda P:.0018*ss(.06,.14,P[:,2])*ss(.36,.2,P[:,2]))
    for sd,k in((1,'l'),(-1,'r')):
        cx,cy=b.b['calf_'+k][0]+(b.b['foot_'+k][0]-b.b['calf_'+k][0])*.2,b.b['calf_'+k][1]+.012;W={'calf_'+k:1.}
        a=np.arange(28)*2*pi/28;P=[];h=[]
        for o,dz in((.004,-.012),(.017,-.008),(.02,.02),(.016,.046),(.006,.05)):
            for q in a:d=np.array([math.cos(q),math.sin(q),0]);r=b.sb.ray_cast(Vector(np.array([cx,cy,boot-.02])+d*.11),Vector(-d),.11);p=np.array(r[0]) if r[0] else np.array([cx,cy,boot-.02])+d*.055;P.append(np.array([p[0],p[1],boot-.02+dz])+d*(o+.008))
        i=np.arange(140).reshape(5,28);c.add('leather',P,np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),W,(.42,.5,0,0))
    if glove:c.shell('leather',b.g('hand','thumb','index','middle','ring','pinky'),.0032,(.3,.5,0,0))
    else:c.shell('skin',b.g('hand','thumb','index','middle','ring','pinky'),.0012,(0,.12,0,c.sk))
    if glove: # gauntlets: leather from the hand to mid forearm
        for sd,k in((1,'l'),(-1,'r')):
            a,h=b.b['lowerarm_'+k],b.b['hand_'+k];u=((b.S-a)@(h-a))/((h-a)@(h-a));m=(u>.40)&(u<1.12)&(np.linalg.norm(b.S-a-np.outer(u,h-a),axis=1)<.075)&(b.S[:,0]*sd>.2);c.shell('leather',m,lambda P:(.0165 if getattr(c,'slim',False) else .0235)+.005*ss(.52,.40,((P-a)@(h-a))/((h-a)@(h-a))),(.33,.5,0,0),.0009)
    else: # shirt cuffs
        for sd,k in((1,'l'),(-1,'r')):
            a,h=b.b['lowerarm_'+k],b.b['hand_'+k];u=((b.S-a)@(h-a))/((h-a)@(h-a));m=(u>.84)&(u<1.10)&(np.linalg.norm(b.S-a-np.outer(u,h-a),axis=1)<.075)&(b.S[:,0]*sd>.2);c.shell('tunic',m,.0135,(.5,.5,0,0),.0014)
    return arm,z
def tunic(c,b,arm,z,col,low=.97,sleeve=1.,fold=.0032,mat='tunic'):
    tor=(b.g('spine','clavicle','pelvis')|(b.g('upperarm','thigh')))&(z>low)&(z<1.52);c.shell(mat,tor|b.g('upperarm','lowerarm'),lambda P:(.0065 if getattr(c,'slim',False) else .011)+(.0035 if getattr(c,'slim',False) else .006)*ss(.26,.34,np.abs(P[:,0]))*ss(.44,.38,np.abs(P[:,0])),col,lambda P:fold*(.45+ss(.17,.3,np.abs(P[:,0]))))
def belt(c,z,mat='leather',col=(.2,.5,0,0),h=.045,o=.02,W=None):c.ring(mat,z,0,0,60,[(o-.006,-h/2),(o+.004,-h/2+.004),(o+.004,h/2-.004),(o-.006,h/2)],W or {'spine_01':.5,'pelvis':.5},col)
def maren():
    b=Body('Quinn',dict(arm=.80,leg=.88,torso=.93));c=Char(b);c.sk=.42;c.slim=True;arm,z=common(c,b,.44);tunic(c,b,arm,z,(.86,.5,0,0));c.skirt('tunic',1.03,.70,.012,.105,15,.009,(.84,.5,0,0),open_=0,lag=.45)
    c.shell('leather',(b.g('spine','pelvis','clavicle'))&~arm&(z>1.0)&(z<1.335-.0*z)&(np.abs(b.S[:,0])<.19),.0215,(.36,.5,0,0),.0006)
    for k in range(6):
        zz=1.06+k*.043
        for sd in(-1,1):p=c.hug(-pi/2+sd*.16,zz);q=c.hug(-pi/2-sd*.16,zz+.03);m=(p+q)/2+[0,-.006,0];c.tube('leather',np.array([p,m,q])+[0,-.028,0],.0028,6,{'spine_03':.6,'spine_02':.4},(.12,.5,0,0))
    belt(c,1.005,h=.05,o=.03);bx=c.hug(-pi/2,1.005);a=np.linspace(0,2*pi,21);c.tube('metal',np.stack([bx[0]+.026*np.cos(a),0*a+bx[1]-.04,1.005+.026*np.sin(a)],-1),.0045,7,'pelvis',(.6,.5,0,0),1.,False)
    c.cape('cape',.60,(.30,.5,0,0),1.12)
    for sd in(-1,1): # leaf clasps
        p=np.array([sd*.052,-.108,1.468]);c.tube('metal',np.array([p+[sd*.03,.006,.014],p+[sd*.012,-.004,.004],p+[-sd*.004,-.006,-.006],p+[-sd*.018,-.004,-.016]]),[.002,.011,.0095,.002],8,{'spine_05':1.},(.6,.5,0,0),.4)
    P=[c.hug(q,zz)+np.array([math.cos(q),math.sin(q),0])*.034 for q,zz in zip(np.linspace(-pi/2-.75,-pi/2+1.35,14),np.linspace(1.43,1.02,14))];c.tube('leather',P,.014,8,None,(.18,.5,0,0),.28)
    q=.42;p=c.hug(q,.96)+np.array([math.cos(q),math.sin(q),0])*.062;W={'pelvis':.72,'thigh_l':.28};n=8;t=np.arange(n)*2*pi/n # belt lantern
    def lt(mat,pr,col):i=np.arange(len(pr)*n).reshape(-1,n);c.add(mat,[p+[r*math.cos(x),r*math.sin(x),h] for r,h in pr for x in t],np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),W,col,None,False)
    lt('metal',[(0,.03),(.012,.026),(.03,.0),(.032,-.006),(0,-.007)],(.6,.5,0,0));lt('ember',[(.022,-.007),(.026,-.045),(.02,-.066)],(.9,.5,0,0));lt('metal',[(0,-.064),(.024,-.066),(.026,-.078),(0,-.084)],(.6,.5,0,0));[c.tube('metal',[p+[.028*math.cos(x),.028*math.sin(x),-.005],p+[.03*math.cos(x),.03*math.sin(x),-.04],p+[.024*math.cos(x),.024*math.sin(x),-.068]],.0018,5,W,(.6,.5,0,0)) for x in t[::2]];c.tube('leather',[p+[0,0,.03],p+[-.01,-.004,.05],p+[-.02,-.008,.062]],.004,6,W)
    c.young=1.;c.head(True,.36,.6,.38,1.035);c.hair(.42,'braid');c.groom('braid',26000);return c.finish('Maren')
def folk(name,body,fem,col,skin,hair,hc,**k):
    b=Body(body);c=Char(b);c.sk=skin;sd=k.get('seed',1);arm,z=common(c,b,k.get('boot',.3),tr=(k.get('tr',.3),.5,0,0),glove=k.get('glove',False));tunic(c,b,arm,z,(col,.5,0,0),fold=.0036)
    if k.get('skirt'):c.skirt('skirt',1.05,k['skirt'],.018,.24,15,.017,(k.get('sc',.45),.5,0,0),lag=.35)
    else:c.skirt('tunic',1.02,.74,.02,.09,11,.01,(col,.5,0,0),lag=.3)
    if k.get('vest'):c.shell('cape',(b.g('spine','pelvis','clavicle'))&~arm&(z>.98)&(z<1.46)&((np.abs(b.S[:,0])>.045)|(b.S[:,1]>-.02)),.021,(k['vest'],.5,0,0),.001)
    if k.get('apron'):
        n,m=26,30;t=np.linspace(-pi/2-.72,-pi/2+.72,n);V=[];W=[];ip,il,ir=[b.names.index(q) for q in('pelvis','thigh_l','thigh_r')]
        for j in range(m):
            u=j/(m-1);zz=1.06+( .52-1.06)*u;f=.03+.22*u**1.1+.012*u*np.sin(9*t);P=np.array([c.hug(a,1.05) for a in t])*[1,1,0]+np.stack([np.cos(t),np.sin(t),0*t],-1)*f[:,None];P[:,2]=zz;V.append(P);l=.6*ss(.1,.95,u);sx=ss(-.13,.13,P[:,0]);q=np.zeros((n,len(b.names)),'f4');q[:,ip]=1-l;q[:,il]=l*sx;q[:,ir]=l*(1-sx);W.append(q)
        kk=np.arange(n*m).reshape(m,n);c.add('tunic',np.concatenate(V),np.stack([kk[1:,:-1],kk[1:,1:],kk[:-1,1:],kk[:-1,:-1]],-1).reshape(-1,4),np.concatenate(W),(k['apron'],.5,.1,0))
    belt(c,1.03,h=.045,o=.03)
    if k.get('cape'):c.cape('cape',k.get('cz',.75),(k['cape'],.5,0,0),1.05,hood=not k.get('hoodup'))
    elif k.get('scarf'):
        for rr,zz,w_ in((.082,1.515,.028),(.09,1.49,.03)):a=np.linspace(0,2*pi,41);c.tube('cape',np.stack([rr*np.cos(a)*1.08,.012+rr*np.sin(a),zz+.018*np.sin(a)+.006*np.sin(6*a)],-1),w_*(1+.12*np.sin(5*a)),10,{'spine_05':.7,'neck_01':.3},(k['scarf'],.5,0,0),1.1,False)
    c.head(fem,skin,.35 if fem else .12,.45,1. if fem else 1.03,sd);c.hair(hc,hair,sd+3,bool(k.get('hat')));c.groom(hair,9000 if not k.get('hat') else 6500,sd,wave=.0024)
    if k.get('beard'):c.groom_beard(k['beard'],sd)
    if k.get('hat'):
        n=40;a=np.arange(n)*2*pi/n;h=c.hc+[0,.006,.045];pr=dict(straw=[(.205,-.022),(.2,-.014),(.118,.0),(.112,.03),(.1,.072),(.06,.092),(0,.096)],cap=[(.118,-.03),(.125,-.012),(.13,.03),(.115,.066),(.07,.088),(0,.093)],felt=[(.185,-.03),(.182,-.02),(.112,-.006),(.108,.04),(.092,.095),(.05,.125),(0,.128)])[k['hat']];V=[h+[r*math.cos(q)*.94,r*math.sin(q)*1.06,z_+(.012*math.sin(2*q+1) if r>.15 else 0)] for r,z_ in pr for q in a];i=np.arange(len(pr)*n).reshape(-1,n);f=np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4);c.add('cape',V,f,'head',(k.get('hcol',.6),.5,0,0));c.add('cape',np.array(V)-[0,0,.004],f[:,::-1],'head',(k.get('hcol',.6),.5,0,0))
    return c.finish(name)
PEOPLE=dict(Maren=maren,
 Baker=lambda:folk('Baker','Manny',False,.88,.45,'short',.25,apron=.93,beard=.03,hat='cap',hcol=.92,tr=.25,seed=5),
 Weaver=lambda:folk('Weaver','Quinn',True,.7,.6,'bun',.15,skirt=.10,sc=.62,apron=.82,scarf=.35,seed=6),
 Fisher=lambda:folk('Fisher','Manny',False,.4,.35,'short',.6,vest=.22,beard=.09,hat='felt',hcol=.25,tr=.35,boot=.42,seed=7),
 Merchant=lambda:folk('Merchant','Quinn',True,.55,.75,'bun',.08,skirt=.12,sc=.32,cape=.55,seed=8),
 Elder=lambda:folk('Elder','Manny',False,.6,.4,'long',.95,skirt=.14,sc=.5,cape=.42,cz=.55,beard=.15,seed=9),
 Gardener=lambda:folk('Gardener','Quinn',True,.78,.3,'braid',.7,apron=.4,hat='straw',hcol=.75,tr=.4,boot=.36,glove=True,seed=10),
 Smith=lambda:folk('Smith','Manny',False,.3,.55,'short',.12,vest=.15,apron=.2,beard=.05,tr=.2,boot=.38,glove=True,seed=11),
 Traveller=lambda:folk('Traveller','Quinn',True,.45,.5,'long',.33,cape=.68,cz=.5,tr=.3,boot=.42,glove=True,seed=12))
if __name__=='__main__':
    wipe();load_face();a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];
    for n in a or PEOPLE:
        o=PEOPLE[n]();bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}\\{n}.blend',compress=True) if n=='Maren' else None;wipe()
