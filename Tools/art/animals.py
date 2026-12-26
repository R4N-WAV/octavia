"""Original animals with their own small skeletons and hand-keyed cycles. blender -b -P animals.py -- [names]. Front = -Y."""
import bpy,sys,os,math,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import strands
from mathutils import Vector,Euler,Matrix
A=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(os.path.dirname(A)));OUT=R+'\\SourceArt\\Animals';os.makedirs(OUT,exist_ok=True);pi=math.pi;V3=lambda *a:np.array(a,float)
def wipe():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    for d in(bpy.data.meshes,bpy.data.armatures,bpy.data.materials,bpy.data.actions,bpy.data.metaballs):
        for x in list(d):d.remove(x)
class Beast:
    """bones: name -> (parent, head, tail). body: capsules (bone, p0, r0, p1, r1) melted together into one skin"""
    def __init__(s,n,bones):s.n=n;s.B=bones;s.C=[];s.X=[]
    def cap(s,b,p0,r0,p1,r1,sx=1.):s.C.append((b,V3(*p0),r0,V3(*p1),r1,sx))
    def leg(s,names,P,R_):
        for sd,k in((1,'l'),(-1,'r')):
            q=[V3(sd*p[0],p[1],p[2]) for p in P]
            for i in range(len(P)-1):s.cap(names[min(i,len(names)-1)]+'_'+k,q[i],R_[i],q[i+1],R_[i+1])
    def extra(s,mat,V,F,bone,col=(.5,.5,0,0),smooth=True):s.X.append((mat,np.asarray(V,float),[tuple(dict.fromkeys(int(i) for i in f)) for f in F],bone,col,smooth))
    def ball(s,mat,c,r,bone,col=(.5,.5,0,0),sc=(1,1,1),n=12):
        t=np.linspace(0,pi,n//2+1);p=np.arange(n)*2*pi/n;V=[(c[0]+r*sc[0]*math.sin(a)*math.cos(b),c[1]+r*sc[1]*math.sin(a)*math.sin(b),c[2]+r*sc[2]*math.cos(a)) for a in t for b in p];i=np.arange(len(V)).reshape(-1,n);F=np.stack([i[1:],np.roll(i,-1,1)[1:],np.roll(i,-1,1)[:-1],i[:-1]],-1).reshape(-1,4);F=[f for f in F if len(set(map(tuple,np.round(np.array(V)[f],6))))>2];s.extra(mat,V,F,bone,col)
    def ear(s,bone,b,tip,w,col,th=.25):
        b,tip=V3(*b),V3(*tip);d=tip-b;sd=np.cross(d,[0,1,0]);sd/=np.linalg.norm(sd);n=np.cross(sd,d);n/=np.linalg.norm(n);u=np.linspace(0,1,7);V=[]
        for q in u:hw=w*math.sin(pi*min(q*.72+.28,1))**.9+.0008;c=b+d*q;V+=[c-sd*hw,c+n*hw*th*1.6,c+sd*hw,c-n*hw*th]
        i=np.arange(28).reshape(7,4);s.extra('fur',V,np.stack([i[:-1],np.roll(i,-1,1)[:-1],np.roll(i,-1,1)[1:],i[1:]],-1).reshape(-1,4),bone,col)
    def build(s,vox,paint,smooth=8):
        P0=np.array([c[1] for c in s.C]);lo=np.min([np.minimum(c[1]-c[2],c[3]-c[4]) for c in s.C],0)-.05;hi=np.max([np.maximum(c[1]+c[2],c[3]+c[4]) for c in s.C],0)+.05
        m=bpy.data.meshes.new('u');Vs,Fs=[],[];n=0
        for b,p0,r0,p1,r1,sx in s.C:
            k=max(3,int(np.linalg.norm(p1-p0)/(min(r0,r1)*.16+1e-6)));k=min(k,46)
            for u in np.linspace(0,1,k):
                c=p0+(p1-p0)*u;r=r0+(r1-r0)*u;t=np.linspace(0,pi,9);p=np.arange(14)*2*pi/14;v=np.array([(c[0]+sx*r*math.sin(a)*math.cos(q),c[1]+r*math.sin(a)*math.sin(q),c[2]+r*math.cos(a)) for a in t for q in p]);i=np.arange(len(v)).reshape(9,14)+n;f=np.stack([i[1:],np.roll(i,-1,1)[1:],np.roll(i,-1,1)[:-1],i[:-1]],-1).reshape(-1,4);Vs.append(v);Fs.append(f);n+=len(v)
        m.from_pydata([tuple(v) for v in np.concatenate(Vs)],[],[tuple(int(x) for x in f) for f in np.concatenate(Fs)]);o=bpy.data.objects.new('u',m);bpy.context.scene.collection.objects.link(o);q=o.modifiers.new('r','REMESH');q.mode='VOXEL';q.voxel_size=vox;q=o.modifiers.new('s','SMOOTH');q.factor=.55;q.iterations=smooth;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();V=np.array([v.co for v in e.vertices]);N=np.array([v.normal for v in e.vertices]);F=[tuple(p.vertices) for p in e.polygons];bpy.data.objects.remove(o)
        nm=list(s.B);W=np.zeros((len(V),len(nm)))
        for b,p0,r0,p1,r1,sx in s.C:
            d=p1-p0;u=np.clip(((V-p0)@d)/(d@d+1e-12),0,1);dd=np.linalg.norm(V-p0-u[:,None]*d,axis=1)/(r0+(r1-r0)*u);W[:,nm.index(b)]=np.maximum(W[:,nm.index(b)],1/np.maximum(dd,.25)**7)
        W[W<W.max(1,keepdims=True)*.06]=0;W/=W.sum(1,keepdims=True);C=paint(V,N);PV,PF,PW,PC,PM,PS=[V],[F],[W],[C],[0]*len(F),[True]*len(F);mats=['fur'];n=len(V)
        for mt,v,f,b,col,sm in s.X:
            if mt not in mats:mats.append(mt)
            w=np.zeros((len(v),len(nm)))
            if isinstance(b,str):w[:,nm.index(b)]=1
            else:w=b(v,nm)
            PV.append(v);PF.append([tuple(i+n for i in q) for q in f]);PW.append(w);PC.append(np.broadcast_to(col,(len(v),4)) if not callable(col) else col(v));PM+=[mats.index(mt)]*len(f);PS+=[sm]*len(f);n+=len(v)
        V=np.concatenate(PV);F=sum(PF,[]);W=np.concatenate(PW);C=np.concatenate(PC);me=bpy.data.meshes.new(s.n);me.from_pydata([tuple(v) for v in V],[],F);[me.materials.append(bpy.data.materials.new('MC_'+x)) for x in mats];me.polygons.foreach_set('material_index',PM);me.polygons.foreach_set('use_smooth',PS);l=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',l);S=np.ptp(V,0).max();uv=np.stack([np.arctan2(V[:,0],V[:,2]-V[:,2].mean())*.6,V[:,1]/S*4],-1);a=me.uv_layers.new(name='UVMap');a.data.foreach_set('uv',uv[l].astype('f4').ravel());c=me.color_attributes.new('Col','BYTE_COLOR','CORNER');c.data.foreach_set('color_srgb',np.clip(C,0,1)[l].astype('f4').ravel())
        ar=bpy.data.armatures.new('root');s.arm=bpy.data.objects.new('root',ar);bpy.context.scene.collection.objects.link(s.arm);bpy.context.view_layer.objects.active=s.arm;bpy.ops.object.mode_set(mode='EDIT')
        for k,(p,h,t) in s.B.items():b=ar.edit_bones.new(k);b.head,b.tail=h,t;b.roll=0;b.parent=ar.edit_bones.get(p) if p else None
        bpy.ops.object.mode_set(mode='OBJECT');s.o=bpy.data.objects.new(s.n,me);bpy.context.scene.collection.objects.link(s.o);s.o.parent=s.arm;s.o.modifiers.new('a','ARMATURE').object=s.arm
        for j,k in enumerate(nm):
            q=np.nonzero(W[:,j]>.01)[0]
            if len(q):
                g=s.o.vertex_groups.new(name=k)
                for i in q:g.add([int(i)],float(W[i,j]),'REPLACE')
        s.exp(f'SK_{s.n}.fbx',False);print('ANIMAL',s.n,len(V),'verts',len(nm),'bones',mats,flush=True)
    def coat(s,n,L,spec,res=512):
        """unwraps the skin, bakes its markings to a texture for the fur roots, and grows a combed strand coat. L(p,nm)->length, spec comb = +Y and down"""
        o=s.o;me=o.data;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.012);bpy.ops.object.mode_set(mode='OBJECT')
        me.calc_loop_triangles();T=me.loop_triangles;tv=np.empty(len(T)*3,int);T.foreach_get('vertices',tv);tl=np.empty(len(T)*3,int);T.foreach_get('loops',tl);mt=np.empty(len(T),int);T.foreach_get('material_index',mt);V=np.array([v.co for v in me.vertices]);N=np.array([v.normal for v in me.vertices]);uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);c=np.empty(len(me.loops)*4);me.color_attributes[0].data.foreach_get('color_srgb',c);c=c.reshape(-1,4)[:,0];tv,tl=tv.reshape(-1,3),tl.reshape(-1,3);keep=mt==0;tv,tl=tv[keep],tl[keep]
        I=np.full((res,res),np.nan)
        for a in tl:
            p=uv[a]*res;x0,y0=np.floor(p.min(0)).astype(int);x1,y1=np.ceil(p.max(0)).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,res-1),min(y1,res-1);X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(p[1,1]-p[2,1])*(p[0,0]-p[2,0])+(p[2,0]-p[1,0])*(p[0,1]-p[2,1])
            if abs(d)<1e-9:continue
            w0=((p[1,1]-p[2,1])*(X-p[2,0])+(p[2,0]-p[1,0])*(Y-p[2,1]))/d;w1=((p[2,1]-p[0,1])*(X-p[2,0])+(p[0,0]-p[2,0])*(Y-p[2,1]))/d;w2=1-w0-w1;ok=(w0>-.02)&(w1>-.02)&(w2>-.02);v=w0*c[a[0]]+w1*c[a[1]]+w2*c[a[2]];I[y0:y1+1,x0:x1+1]=np.where(ok,v,I[y0:y1+1,x0:x1+1])
        for _ in range(24):
            for ax,sh in((0,1),(0,-1),(1,1),(1,-1)):r_=np.roll(I,sh,ax);I=np.where(np.isnan(I),r_,I)
        I=np.nan_to_num(I,nan=.5);im=bpy.data.images.new('m',res,res);im.colorspace_settings.name='Non-Color';px=np.ones((res,res,4));px[...,:3]=I[...,None];im.pixels.foreach_set(px.astype('f4').ravel());im.filepath_raw=OUT+f'\\T_{s.n}_Fur.png';im.file_format='PNG';im.save()
        r=np.random.default_rng(8);A_=V[tv];ar=np.linalg.norm(np.cross(A_[:,1]-A_[:,0],A_[:,2]-A_[:,0]),axis=1);t=r.choice(len(tv),n,p=ar/ar.sum());b=r.random((n,2));b=np.where(b.sum(1,keepdims=True)>1,1-b,b);w=np.c_[1-b.sum(1),b];P=(V[tv[t]]*w[...,None]).sum(1);Nn=(N[tv[t]]*w[...,None]).sum(1);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True)+1e-9;ln=np.array([L(p) for p in P])*r.uniform(.72,1.15,n);cb=np.tile(np.array([0,1.,-.42]),(n,1));lg=P[:,2]<spec['leg'];cb[lg]=[0,.12,-1.];hd=P[:,1]<spec['face'];cb[hd]=[0,1.,.18];g=np.floor(P/spec['cl']).astype(int);h=(g*[73,179,283]).sum(1);j=np.stack([np.sin(h*1.7),np.cos(h*2.3),np.sin(h*3.1)],-1);cb=cb+.20*j+r.normal(0,.10,(n,3));tg=cb-(cb*Nn).sum(1,keepdims=True)*Nn;tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9;u=np.linspace(0,1,6);C=P[:,None]-Nn[:,None]*.0008+ln[:,None,None]*(Nn[:,None]*(.52*u*(1-.42*u))[None,:,None]+tg[:,None]*(.88*u**1.35)[None,:,None])+np.array([0,0,-1.])*(ln[:,None]*.12*u**2)[...,None]
        strands.write(R+f'\\SourceArt\\Groom\\GR_{s.n}.abc',[(C,spec['w'],spec['w']*.25)]);s.exp(f'SK_{s.n}.fbx',False)
    def exp(s,f,anim):
        bpy.ops.object.select_all(action='DESELECT');s.arm.select_set(True);s.o.select_set(True);bpy.context.view_layer.objects.active=s.arm;bpy.ops.export_scene.fbx(filepath=OUT+'\\'+f,use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=anim,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0,mesh_smooth_type='FACE',colors_type='SRGB')
    def anim(s,name,sec,fn,fps=30):
        """fn(t in 0..1, seconds) -> {bone: (rx,ry,rz degrees in model axes) or with a 4th item (dx,dy,dz)}"""
        sc=bpy.context.scene;sc.render.fps=fps;n=max(2,int(sec*fps));sc.frame_start,sc.frame_end=0,n;ac=bpy.data.actions.new(name);s.arm.animation_data_create();s.arm.animation_data.action=ac;M={b.name:b.matrix_local.to_3x3() for b in s.arm.data.bones}
        for f in range(n+1):
            P=fn(f/n,f/fps)
            for b in s.arm.pose.bones:
                a=P.get(b.name,(0,0,0));m=M[b.name];b.rotation_mode='QUATERNION';b.rotation_quaternion=(m.inverted()@Euler([math.radians(x) for x in a[:3]],'XYZ').to_matrix()@m).to_quaternion();b.location=m.inverted()@Vector(a[3]) if len(a)>3 else (0,0,0);b.keyframe_insert('rotation_quaternion',frame=f);b.keyframe_insert('location',frame=f)
        s.exp(f'AN_{s.n}_{name}.fbx',True);s.arm.animation_data.action=None
        for b in s.arm.pose.bones:b.rotation_quaternion=(1,0,0,0);b.location=(0,0,0)
        print('ANIM',s.n,name,sec,flush=True)
S=lambda x:math.sin(2*pi*x);Co=lambda x:math.cos(2*pi*x);step=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
def quad(n,L,H,rb,leg,neck,head,tail,vox,paint,ears,eye,muz,foot=.02,legx=.09,belly=1.):
    """generic four-legged walker. L body length, H back height, neck/head end points, tail points"""
    yF,yB=-L/2,L/2;zs=H-rb;nk,hd=V3(*neck),V3(*head);tl=[V3(*q) for q in tail];nose=hd+V3(0,-muz[0],-muz[1]);up=zs-.25*rb;kn=zs*.50;an=zs*.17
    B={'body':(None,(0,0,zs),(0,-.1*L,zs)),'hips':('body',(0,.1*L,zs),(0,yB,zs)),'chest':('body',(0,-.05*L,zs),(0,yF,zs+.02)),'neck':('chest',(0,yF,zs+rb*.4),tuple(nk)),'head':('neck',tuple(nk),tuple(hd)),'jaw':('head',tuple(hd),tuple(nose))}
    for i in range(len(tl)-1):B[f'tail{i}']=('hips' if i==0 else f'tail{i-1}',tuple(tl[i]),tuple(tl[i+1]))
    for k,sd in(('l',1),('r',-1)):
        for q,y,by,p in(('f',yF+.06*L,.0,'chest'),('b',yB-.07*L,.10*H,'hips')):
            B[f'{q}up_{k}']=(p,(sd*legx,y,up),(sd*legx,y+by*.0,kn));B[f'{q}lo_{k}']=(f'{q}up_{k}',(sd*legx,y+by*.0,kn),(sd*legx,y+by,an));B[f'{q}ft_{k}']=(f'{q}lo_{k}',(sd*legx,y+by,an),(sd*legx,y+by-.05*H,foot));B[f'ear_{k}']=('head',(sd*ears[0][0],*ears[0][1:]),(sd*ears[1][0],*ears[1][1:]))
    b=Beast(n,B);b.cap('hips',(0,0,zs+.10*rb),rb*.86*belly,(0,yB-.10*L,zs+.08*rb),rb*.84,.84);b.cap('chest',(0,0,zs+.06*rb),rb*.88*belly,(0,yF+.08*L,zs-.10*rb),rb*1.0,.82);b.cap('neck',(0,yF+.02*L,zs+rb*.25),rb*.70,tuple(nk),muz[3]*.86);b.cap('head',tuple(nk),muz[3]*.92,tuple(hd),muz[3]);b.cap('head',tuple(hd),muz[3]*.9,tuple(nose),muz[2])
    for i in range(len(tl)-1):b.cap(f'tail{i}',tl[i],tail_r[n][i],tl[i+1],tail_r[n][i+1])
    r=leg
    for k,sd in(('l',1),('r',-1)):
        for q,y,by,m in(('f',yF+.06*L,.0,1.),('b',yB-.07*L,.10*H,1.35)):
            b.cap(f'{q}up_{k}',(sd*legx*.72,y-(.0 if q=='f' else .02*L),up+.30*rb),r[0]*m*1.28,(sd*legx,y,kn+.10*H),r[1]*1.5*m,.72);b.cap(f'{q}up_{k}',(sd*legx,y,kn+.10*H),r[1]*1.4*m,(sd*legx,y,kn),r[1]*(1+.2*(m-1)));b.cap(f'{q}lo_{k}',(sd*legx,y,kn),r[1],(sd*legx,y+by,an),r[2]);b.cap(f'{q}ft_{k}',(sd*legx,y+by,an),r[2],(sd*legx,y+by-.02*H,foot),r[2]*1.05);b.cap(f'{q}ft_{k}',(sd*legx,y+by-.02*H,foot),r[2]*1.1,(sd*legx,y+by-.02*H-r[2]*1.3,foot*.9),r[2]*1.02)
        b.ear(f'ear_{k}',(sd*ears[0][0],*ears[0][1:]),(sd*ears[1][0],*ears[1][1:]),ears[2],(ears[3],.5,.6,0));b.ball('eye',(sd*(eye[0]-.42*eye[3]),eye[1]+.25*eye[3],eye[2]),eye[3]*.88,'head',(.1,.5,0,0))
    b.ball('dark',tuple(nose+V3(0,-muz[2]*.80,muz[2]*.35)),muz[2]*.42,'head',(.1,.5,0,0),(1.1,.7,.7));b.cap('chest',(0,.02*L,zs-.10*rb),rb*.90*belly,(0,yF+.12*L,zs-.16*rb),rb*1.02,.88);b.cap('hips',(0,-.04*L,zs+.10*rb),rb*.84*belly,(0,yB-.02*L,zs+.13*rb),rb*.93,.92);b.cap('hips',(0,yB-.12*L,zs+.16*rb),rb*.88,(0,yB+.02*L,zs-.02*rb),rb*.80,.95);b.cap('neck',(0,yF+.10*L,zs+.22*rb),rb*.80,tuple(V3(0,yF+.02*L,zs+rb*.25)*.45+nk*.55),rb*.40+muz[3]*.42);b.build(vox,paint,20);return b
def gait(a,ph,kn=1.6,lift=0):
    """walk pose: swing a degrees, four-beat phase, knees fold on the way forward"""
    P={}
    for k,q,o in(('l','b',0),('l','f',.25),('r','b',.5),('r','f',.75)):
        x=(ph+o)%1;sw=a*Co(x);fl=max(0,S(x))**1.3*a*kn;P[f'{q}up_{k}']=(-sw,0,0);P[f'{q}lo_{k}']=(fl if q=='f' else -fl*.2+fl*.9,0,0);P[f'{q}ft_{k}']=(-fl*.5+sw*.35,0,0)
    return P
tail_r={'Cat':[.026,.022,.018,.012],'Deer':[.03,.026,.008],'Rabbit':[.028,.034],'Dog':[.035,.03,.024,.01],'Horse':[.05,.07,.06,.02]}
def cat():
    def pt(V,N):
        st=.5+.5*np.sin(V[:,1]*95+4*np.sin(V[:,0]*30));w=np.clip((.13-V[:,2])/.05,0,1)*.5+np.clip((-.17-V[:,1])/.04,0,1)*np.clip((.235-V[:,2])/.02,0,1);return np.stack([.42-.22*st*np.clip((V[:,2]-.12)/.05,0,1)+.5*np.clip(w,0,1),0*st+.5,.5+0*st,0*st],-1)
    b=quad('Cat',.30,.235,.062,(.034,.022,.0145),(0,-.17,.245),(0,-.205,.275),[(0,.145,.2),(0,.21,.25),(0,.235,.34),(0,.20,.42)],.0052,pt,[(.026,-.195,.305),(.034,-.192,.35),.02,.35],(.0205,-.2335,.283,.0085),(.036,.012,.0165,.0405),.012,.036)
    tl=lambda t,a:{f'tail{i}':(a*.3*S(t+.1*i),0,a*S(t-.13*i)) for i in range(3)}
    b.coat(30000,lambda p:.0125+.010*max(0,min(1,(p[1]-.10)/.08))+.006*max(0,min(1,(.17-p[2])/.05))*(abs(p[1])<.12)-.0075*(p[1]<-.215)-.005*(p[2]<.07),dict(leg=.11,face=-.19,cl=.006,w=.00007))
    b.anim('Idle',6,lambda t,s:{'chest':(1.2*S(t*3),0,0),'neck':(2*S(t),0,14*S(t)*step(.1,.4,t)),'head':(3*S(t*2),0,8*S(t+.1)),**tl(t*2,16),'ear_l':(0,0,12*max(0,S(t*5))**8)});b.anim('Walk',.9,lambda t,s:{**gait(24,t),'body':(0,0,3*S(t),(0,0,.004*S(2*t))),'hips':(0,0,-5*S(t)),'neck':(-6+2*S(2*t),0,2*S(t)),**tl(t,9)})
    sit={'body':(-30,0,0,(0,.03,-.022)),'hips':(-14,0,0),'chest':(4,0,0),'neck':(18,0,0),'head':(16,0,0),**{f'bup_{k}':(-62,0,0) for k in'lr'},**{f'blo_{k}':(118,0,0) for k in'lr'},**{f'bft_{k}':(-12,0,0) for k in'lr'},**{f'fup_{k}':(27,0,0) for k in'lr'}}
    b.anim('Sit',7,lambda t,s:{**sit,'neck':(18+2*S(t),0,20*S(t)),'head':(16+3*S(t*2),0,8*S(t)),'chest':(4+1.2*S(t*4),0,0),**{f'tail{i}':(55 if i==0 else 8,0,24*S(t*2-.15*i)) for i in range(3)}});b.anim('Pet',3.2,lambda t,s:{**sit,'neck':(34,10*S(t),8*S(t)),'head':(26+5*S(t*2),22*S(t),0),'chest':(8+2*S(t*4),0,0),**{f'tail{i}':(50 if i==0 else 14,0,14*S(t-.15*i)) for i in range(3)}})
def deer():
    def pt(V,N):
        r=np.random.default_rng(2);P=np.c_[r.uniform(-.2,.2,90),r.uniform(-.45,.5,90),r.uniform(.72,1.02,90)];d=np.min(np.linalg.norm(V[:,None]-P[None],axis=2),1);sp=np.clip(1-(d/.021)**4,0,1)*np.clip((V[:,2]-.72)/.06,0,1)*(V[:,1]>-.42);w=np.clip((.70-V[:,2])/.08,0,1)*np.clip((V[:,2]-.5)/.05,0,1)*.45+np.clip((V[:,1]-.53)/.03,0,1)*.4;return np.stack([.40+.05*np.sin(V[:,1]*9)+.5*np.clip(sp+w,0,1),.5+0*d,.5+0*d,0*d],-1)
    b=quad('Deer',1.02,1.0,.185,(.088,.044,.026),(0,-.74,1.24),(0,-.83,1.335),[(0,.52,.86),(0,.585,.80),(0,.60,.70)],.0125,pt,[(.055,-.80,1.40),(.15,-.76,1.47),.04,.4],(.058,-.885,1.35,.0185),(.165,.055,.038,.078),.03,.095)
    b.coat(46000,lambda p:.017+.02*(p[1]>.50)*(p[2]>.6)-.008*(p[1]<-.80)-.007*(p[2]<.45),dict(leg=.62,face=-.78,cl=.02,w=.00013))
    b.anim('Idle',7,lambda t,s:{'chest':(.8*S(t*3),0,0),'neck':(5*S(t),0,24*S(t)),'head':(4*S(t*2),0,12*S(t+.08)),'ear_l':(0,0,30*max(0,S(t*4))**6),'ear_r':(0,0,-30*max(0,S(t*3+.3))**6),'tail0':(0,0,30*S(t*14)*step(.6,.65,t)*step(.8,.75,t))});b.anim('Walk',1.25,lambda t,s:{**gait(21,t),'body':(0,0,1.5*S(t),(0,0,.012*S(2*t))),'neck':(5+5*S(2*t),0,0),'head':(-4-4*S(2*t),0,0)})
    b.anim('Graze',7,lambda t,s:(lambda g:{'body':(5*g,0,0),'neck':(92*g,0,5*S(t*2)*g),'head':(-6*g+4*S(t*9)*g,0,6*S(t*3)*g),'jaw':(6*max(0,S(t*18))*g,0,0),'ear_l':(0,0,18*max(0,S(t*5))**6),'fup_l':(-14*g,0,0),'fup_r':(9*g,0,0)})(step(0,.14,t)*step(1,.86,t)));b.anim('Run',.55,lambda t,s:{**{f'fup_{k}':(-42*S(t+o),0,0) for k,o in(('l',0),('r',.07))},**{f'flo_{k}':(55*max(0,Co(t+o)),0,0) for k,o in(('l',0),('r',.07))},**{f'bup_{k}':(42*S(t+.12+o),0,0) for k,o in(('l',0),('r',.06))},**{f'blo_{k}':(45*max(0,-Co(t+.12+o)),0,0) for k,o in(('l',0),('r',.06))},'body':(8*S(t+.2),0,0,(0,0,.09*S(t))),'neck':(-8*S(t+.2)+8,0,0)})
def rabbit():
    def pt(V,N):w=np.clip((V[:,1]-.105)/.02,0,1)*.6+np.clip((.045-V[:,2])/.02,0,1)*.4;return np.stack([.55+.06*np.sin(V[:,1]*40)+.4*np.clip(w,0,1),.5+0*w,.5+0*w,0*w],-1)
    b=quad('Rabbit',.19,.165,.062,(.034,.021,.0125),(0,-.115,.165),(0,-.145,.182),[(0,.115,.10),(0,.135,.12)],.0048,pt,[(.015,-.128,.21),(.03,-.105,.31),.0165,.6],(.0265,-.158,.192,.0082),(.03,.013,.0155,.034),.011,.033,1.06)
    b.coat(26000,lambda p:.0125+.010*(p[1]>.10)-.0065*(p[2]>.205)-.006*(p[1]<-.155),dict(leg=.05,face=-.13,cl=.005,w=.00006))
    b.anim('Idle',5,lambda t,s:{'chest':(1.5*S(t*5),0,0),'head':(4*S(t)+2.5*S(t*22),0,10*S(t)),'ear_l':(8*S(t*2),0,14*max(0,S(t*3))**4),'ear_r':(8*S(t*2+.1),0,-14*max(0,S(t*2+.4))**4)});b.anim('Hop',.62,lambda t,s:(lambda j:{'body':(-16*S(t)*j,0,0,(0,0,.085*j)),**{f'bup_{k}':(55*S(t-.06),0,0) for k in'lr'},**{f'blo_{k}':(-28*S(t),0,0) for k in'lr'},**{f'fup_{k}':(-46*S(t+.08),0,0) for k in'lr'},'ear_l':(26*j,0,0),'ear_r':(26*j,0,0),'neck':(9*S(t),0,0)})(max(0,math.sin(pi*t))));b.anim('Graze',4,lambda t,s:{'neck':(48*step(0,.12,t)*step(1,.88,t),0,0),'head':(8+4*S(t*16),0,0),'ear_l':(12,0,0),'ear_r':(12*S(t),0,0)})
def dog():
    def pt(V,N):w=np.clip((-.33-V[:,1])/.05,0,1)*np.clip((.5-V[:,2])/.06,0,1)+np.clip((.12-V[:,2])/.05,0,1);return np.stack([.33+.04*np.sin(V[:,1]*22)+.55*np.clip(w,0,1),.5+0*w,.5+0*w,0*w],-1)
    b=quad('Dog',.62,.56,.115,(.06,.034,.0235),(0,-.36,.60),(0,-.41,.645),[(0,.30,.49),(0,.41,.55),(0,.49,.63),(0,.50,.73)],.0085,pt,[(.05,-.385,.70),(.105,-.40,.665),.034,.22],(.036,-.464,.668,.0125),(.115,.035,.030,.066),.022,.062)
    b.coat(40000,lambda p:.026+.03*(p[1]>.29)*(p[2]>.45)+.016*(p[1]<-.2)*(p[2]>.35)*(p[1]>-.40)-.019*(p[1]<-.43)-.012*(p[2]<.25),dict(leg=.30,face=-.40,cl=.014,w=.0001))
    wag=lambda t,a,f:{f'tail{i}':(0,0,a*S(t*f-.08*i)) for i in range(3)};b.anim('Idle',4,lambda t,s:{'chest':(1.4*S(t*4),0,0),'neck':(3*S(t),0,16*S(t)),'head':(0,8*S(t*2),0),'jaw':(6+4*S(t*12),0,0),**wag(t,20,8)});b.anim('Walk',.85,lambda t,s:{**gait(24,t),'body':(0,0,2*S(t),(0,0,.009*S(2*t))),'neck':(3*S(2*t),0,0),**wag(t,14,2)})
    b.anim('Pet',2.4,lambda t,s:{'body':(-24,0,0,(0,.05,-.07)),'neck':(6+4*S(t),0,0),'head':(4,16*S(t),0),'jaw':(9+5*S(t*8),0,0),**wag(t,34,9),**{f'bup_{k}':(-56,0,0) for k in'lr'},**{f'blo_{k}':(108,0,0) for k in'lr'},**{f'bft_{k}':(-20,0,0) for k in'lr'},**{f'fup_{k}':(24,0,0) for k in'lr'}})
def bird(n,s,col,sky):
    """small bird: body, neck, head, two-part wings, tail, legs"""
    B={'body':(None,(0,0,.10*s),(0,-.05*s,.11*s)),'neck':('body',(0,-.07*s,.125*s),(0,-.10*s,.165*s)),'head':('neck',(0,-.10*s,.165*s),(0,-.135*s,.18*s)),'tail':('body',(0,.09*s,.10*s),(0,.2*s,.095*s))}
    for k,sd in(('l',1),('r',-1)):B[f'wing_{k}']=('body',(sd*.035*s,-.045*s,.135*s),(sd*.17*s,-.05*s,.135*s));B[f'tip_{k}']=(f'wing_{k}',(sd*.17*s,-.05*s,.135*s),(sd*.36*s,.02*s,.135*s));B[f'leg_{k}']=('body',(sd*.022*s,.012*s,.06*s),(sd*.022*s,.0,.0))
    b=Beast(n,B);b.cap('body',(0,-.06*s,.115*s),.047*s,(0,.055*s,.103*s),.038*s,.92);b.cap('body',(0,.05*s,.103*s),.034*s,(0,.10*s,.1*s),.014*s);b.cap('neck',(0,-.07*s,.13*s),.034*s,(0,-.10*s,.165*s),.024*s);b.cap('head',(0,-.10*s,.168*s),.027*s,(0,-.112*s,.173*s),.026*s)
    for k,sd in(('l',1),('r',-1)):
        b.ball('eye',(sd*.0215*s,-.122*s,.178*s),.0048*s,'head',(.1,.5,0,0),n=8)
        for m in range(8): # overlapping flight feathers, folded in the rest pose by the idle animation
            x0=.035+.017*m;V=[(sd*x0*s,-.055*s,.1355*s+.0006*m*s),(sd*(x0+.024)*s,-.055*s,.1355*s+.0006*m*s),(sd*(x0+.030)*s,(.06+.003*m)*s,.131*s),(sd*(x0+.004)*s,(.065+.003*m)*s,.131*s)];b.extra('fur',V+V,[(0,1,2,3) if sd>0 else (3,2,1,0),(7,6,5,4) if sd>0 else (4,5,6,7)],f'wing_{k}',(col[1],.5,.5,0),False)
        for m in range(9):a=.10+.165*m;x0,y0=.165+.004*m,-.052+.004*m;L=.205-.009*abs(m-1);dx,dy=math.cos(a)*L,math.sin(a)*L;w=.0135;nx,ny=-math.sin(a)*w,math.cos(a)*w;V=[(sd*(x0-nx)*s,(y0-ny)*s,.1355*s),(sd*(x0+dx-nx*.5)*s,(y0+dy-ny*.5)*s,.134*s),(sd*(x0+dx+nx*.8)*s,(y0+dy+ny*.8)*s,.134*s),(sd*(x0+nx*1.6)*s,(y0+ny*1.6)*s,.1355*s)];b.extra('fur',V+V,[(0,1,2,3) if sd>0 else (3,2,1,0),(7,6,5,4) if sd>0 else (4,5,6,7)],f'tip_{k}',(col[2],.5,.5,0),False)
        for q in(-1,0,1):b.extra('beak',[(sd*.022*s-.0022*s,.0,.004*s),(sd*.022*s+.0022*s,.0,.004*s),(sd*.022*s+q*.014*s,-.026*s,.0015*s)],[(0,1,2),(2,1,0)],f'leg_{k}',(.4,.5,0,0),False)
        t=np.arange(6)*2*pi/6;V=[(sd*.022*s+.0026*s*math.cos(a),.004*s*(z>.03*s)+.0026*s*math.sin(a),z) for z in(.002*s,.07*s) for a in t];b.extra('beak',V,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],f'leg_{k}',(.4,.5,0,0))
    for m in range(7):a=(m-3)*.085;V=[(-.007*s,.085*s,.102*s),(.007*s,.085*s,.102*s),(math.sin(a)*.135*s+.013*s,.085*s+math.cos(a)*.135*s,.097*s),(math.sin(a)*.135*s-.013*s,.085*s+math.cos(a)*.135*s,.097*s)];b.extra('fur',V+V,[(0,1,2,3),(7,6,5,4)],'tail',(col[2],.5,.5,0),False)
    bl=sky[1];t=np.arange(8)*2*pi/8;V=[((.0095*s*bl)*math.cos(a),-.131*s,.171*s+.0075*s*math.sin(a)) for a in t]+[(0,-.131*s-.032*s*sky[0],.166*s)];b.extra('beak',V,[(i,(i+1)%8,8) for i in range(8)],'head',(.45,.5,0,0))
    def pt(V,N):h=np.clip((-.085*s-V[:,1])/(.01*s),0,1)*np.clip((V[:,2]-.15*s)/(.008*s),0,1);be=np.clip((.10*s-V[:,2])/(.03*s),0,1);return np.stack([np.clip(col[0]+(col[3]-col[0])*h+(col[4]-col[0])*be,0,1),.5+0*h,.5+0*h,0*h],-1)
    b.build(.0045*s,pt,5);fold={f'wing_{k}':(0,18*sd,-68*sd) for k,sd in(('l',1),('r',-1))};fold.update({f'tip_{k}':(0,4*sd,-24*sd*-1*-1) for k,sd in(('l',1),('r',-1))});tuck={'leg_l':(78,0,0),'leg_r':(78,0,0)}
    b.anim('Idle',5,lambda t,q:{**fold,'body':(1.5*S(t*3),0,0),'neck':(14*max(0,S(t*2))**4,0,26*(1 if S(t*1.0)>0 else -1)*step(.0,.05,(t*4)%1)),'head':(16*max(0,S(t*2+.1))**4,0,0),'tail':(7*max(0,S(t*4))**6,0,0)})
    b.anim('Fly',.42 if s<1.3 else .62,lambda t,q:{**tuck,'body':(-6,0,0,(0,0,-.012*s*Co(t))),**{f'wing_{k}':(0,-44*sd*Co(t)-6*sd,0) for k,sd in(('l',1),('r',-1))},**{f'tip_{k}':(0,-30*sd*Co(t-.16),0) for k,sd in(('l',1),('r',-1))},'neck':(6,0,0),'tail':(-6+4*Co(t),0,0)});b.anim('Glide',2,lambda t,q:{**tuck,**{f'wing_{k}':(0,-(9+2.5*S(t))*sd,0) for k,sd in(('l',1),('r',-1))},**{f'tip_{k}':(0,-(5+3*S(t+.1))*sd,0) for k,sd in(('l',1),('r',-1))}});b.anim('Peck',2.2,lambda t,q:(lambda g:{**fold,'body':(24*g,0,0),'neck':(48*g,0,0),'head':(26*g+10*S(t*6)*g,0,0)})(max(0,S(t*2))**.6));b.anim('Swim',2.6,lambda t,q:{**fold,**tuck,'body':(1.5*S(t),1.5*S(t+.2),0,(0,0,-.055*s+.004*s*S(t))),'neck':(5*S(2*t),0,14*S(t)),'tail':(0,0,10*max(0,S(t*3))**5)})
def fish():
    B={'body':(None,(0,0,0),(0,-.08,0)),'mid':('body',(0,.03,0),(0,.10,0)),'fin':('mid',(0,.10,0),(0,.19,0))};b=Beast('Fish',B);b.cap('body',(0,-.10,0),.017,(0,.0,0),.034,.6);b.cap('mid',(0,.0,0),.034,(0,.10,0),.016,.6);b.cap('fin',(0,.10,0),.015,(0,.135,0),.009,.6)
    for V in([(0,.13,.004),(0,.20,.045),(0,.18,.0),(0,.20,-.045)],[(0,-.03,.03),(0,.0,.06),(0,.05,.045),(0,.05,.026)]):b.extra('fur',V+V,[(0,1,2,3),(7,6,5,4)],'fin' if V[0][1]>.1 else 'body',(.6,.5,.5,0),False)
    [b.ball('eye',(sd*.0125,-.093,.006),.0042,'body',(.1,.5,0,0),n=8) for sd in(-1,1)];b.build(.004,lambda V,N:np.stack([.45+.4*np.clip(-V[:,2]/.02,0,1),.5+0*V[:,0],.5+0*V[:,0],0*V[:,0]],-1),4);b.anim('Swim',1.0,lambda t,s:{'body':(0,0,7*S(t)),'mid':(0,0,-14*S(t-.15)),'fin':(0,0,-26*S(t-.3))})
ALL=dict(Cat=cat,Deer=deer,Rabbit=rabbit,Dog=dog,Pigeon=lambda:bird('Pigeon',1.05,(.52,.45,.3,.36,.66),(.8,1)),Finch=lambda:bird('Finch',.55,(.42,.32,.25,.72,.85),(.55,1)),Duck=lambda:bird('Duck',2.0,(.38,.3,.22,.16,.7),(1.15,1.7)),Gull=lambda:bird('Gull',1.7,(.93,.6,.35,.95,.97),(1.2,.9)),Fish=fish)
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for n in a or ALL:wipe();ALL[n]()
