"""Mesh kit: chamfered parts, per-part random colour, metre-true UVs, FBX export. Runs inside Blender."""
import bpy,math,os,numpy as np
MATS=['plaster','timber','stone','tile','glass','iron','cloth','leaf','bark','lamp','wood2','path']
TILE=dict(plaster=3.2,timber=1.5,stone=2.6,tile=1.1,glass=1.,iron=1.,cloth=1.,leaf=1.,bark=1.6,lamp=1.,wood2=1.5,path=3.)
R_=np.random.default_rng(4242)
def _chbox():
    V=[];ix={}
    for i in range(8):
        s=np.array([1 if i>>k&1 else -1 for k in range(3)])
        for a in range(3):ix[i,a]=len(V);V.append((s,a))
    F=[]
    for a in range(3):
        o=[k for k in range(3) if k!=a]
        for s in(0,1):
            c=[i for i in range(8) if (i>>a&1)==s];c=[c[0],c[1],c[3],c[2]];F.append([ix[i,a] for i in c])
    for e in range(3):
        a,b=[k for k in range(3) if k!=e]
        for i in range(8):
            if not i>>e&1:j=i|1<<e;F.append([ix[i,a],ix[j,a],ix[j,b],ix[i,b]])
    for i in range(8):F.append([ix[i,0],ix[i,1],ix[i,2],ix[i,2]])
    P=np.array([[s[k]*(1. if k==a else .9) for k in range(3)] for s,a in V]);out=[]
    for f in F:
        q=P[f];n=np.cross(q[1]-q[0],q[2]-q[0]);out.append(f if n@q.mean(0)>0 else ([f[0],f[2],f[1],f[1]] if f[2]==f[3] else f[::-1]))
    return np.array([s for s,_ in V],float),np.array([a for _,a in V]),np.array(out)
CS,CA,CF=_chbox()
class Part:
    def __init__(s):s.v={m:[] for m in MATS};s.f={m:[] for m in MATS};s.c={m:[] for m in MATS};s.n={m:0 for m in MATS};s.marks=[]
    def add(s,m,v,f,c=None):
        v=np.array(v,float);k=len(v)
        if c is None:c=np.repeat(R_.random(k//6+1),6)[:k] if (m=='tile' and k>=30 and k%6==0) else np.full(k,R_.random())
        s.v[m].append(v);s.f[m].append(np.asarray(f).reshape(-1,4)+s.n[m]);s.c[m].append(np.asarray(c,float));s.n[m]+=k
    def box(s,m,x0,x1,y0,y1,z0,z1,ch=None):
        x0,x1=min(x0,x1),max(x0,x1);y0,y1=min(y0,y1),max(y0,y1);z0,z1=min(z0,z1),max(z0,z1);h=np.array([x1-x0,y1-y0,z1-z0])/2;c=np.array([x0+x1,y0+y1,z0+z1])/2;mn=h.min()*2
        if mn<.045 or m in('glass','lamp') or mn>1.4:s.add(m,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[3,2,1,0]]);return
        ch=ch or min(.02 if m!='stone' else .03,mn*.16);v=CS*h;ins=np.ones((24,3))*ch;ins[np.arange(24),CA]=0;s.add(m,c+v-np.sign(CS)*ins,CF)
    def beam(s,m,p,q,t,y0,y1,k=0):
        p,q=np.array(p,float),np.array(q,float);L=np.hypot(*(q-p))
        if L<.02:return
        e=(q-p)/L;nn=np.array([-e[1],e[0]]);N=1 if k==0 else 9;u=np.linspace(0,1,N+1);c=p+(q-p)*u[:,None]+nn*(k*np.sin(math.pi*u))[:,None];h=t/2;ch=min(.022,t*.16,abs(y1-y0)*.3)
        sec=[(-h,y0+ch),(-h+ch,y0),(h-ch,y0),(h,y0+ch),(h,y1),(-h,y1)];K=len(sec);v=np.stack([np.c_[(c+nn*o)[:,0],np.full(N+1,y),(c+nn*o)[:,1]] for o,y in sec],1).reshape(-1,3);i_=np.arange((N+1)*K).reshape(N+1,K)
        F=[np.stack([i_[:-1,i],i_[:-1,(i+1)%K],i_[1:,(i+1)%K],i_[1:,i]],-1) for i in range(K)];cap=lambda r,fl:[[r[0],r[a],r[a+1],r[a+1]][::1] if fl else [r[0],r[a+1],r[a],r[a]] for a in range(1,K-1)]
        s.add(m,v,np.concatenate(F+[cap(i_[0],1),cap(i_[-1],0)]))
    def tube(s,m,P,rad,n=8,cap=True,c=None):
        """round section swept along 3D points, radius per point"""
        P=np.array(P,float);rad=np.broadcast_to(np.asarray(rad,float),(len(P),));T_=np.gradient(P,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;ref=np.array([0,0,1.]) if abs(T_[0][2])<.9 else np.array([1.,0,0]);a=np.cross(T_,ref);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;b=np.cross(T_,a);t=np.arange(n)*2*math.pi/n
        v=(P[:,None]+rad[:,None,None]*(np.cos(t)[None,:,None]*a[:,None]+np.sin(t)[None,:,None]*b[:,None])).reshape(-1,3);i_=np.arange(len(P)*n).reshape(-1,n);F=[np.stack([i_[:-1],np.roll(i_,-1,1)[:-1],np.roll(i_,-1,1)[1:],i_[1:]],-1).reshape(-1,4)]
        if cap:
            for r,fl in((i_[0],0),(i_[-1],1)):F.append(np.array([[r[0],r[j],r[j+1],r[j+1]] if fl else [r[0],r[j+1],r[j],r[j]] for j in range(1,n-1)]))
        s.add(m,v,np.concatenate(F),c)
    def lathe(s,m,x,y,prof,n=16,c=None):
        t=np.arange(n)*2*math.pi/n;pr=np.array(prof,float);v=np.stack([np.stack([x+r*np.cos(t),y+r*np.sin(t),np.full(n,z)],-1) for r,z in pr]).reshape(-1,3);i_=np.arange(len(pr)*n).reshape(-1,n);s.add(m,v,np.stack([i_[:-1],np.roll(i_,-1,1)[:-1],np.roll(i_,-1,1)[1:],i_[1:]],-1).reshape(-1,4),c)
    def merge(s,q,o=(0,0,0),M=((1,0),(0,1))):
        M=np.array(M,float);o=np.array(o,float)
        for m in MATS:
            if q.v[m]:V=np.concatenate(q.v[m]);W=V.copy();W[:,:2]=V[:,:2]@M.T;s.add(m,W+o,np.concatenate(q.f[m]),np.concatenate(q.c[m]))
        for k,P,D,x in q.marks:P=np.array(P,float);D=np.array(D,float);s.marks.append((k,np.r_[M@P[:2],P[2]]+o,np.r_[M@D[:2],D[2]],x))
def rot(a):return((math.cos(a),-math.sin(a)),(math.sin(a),math.cos(a)))
def uvs(m,V,F,C):
    """metre-true UVs per face; beams get grain along their length, walls stay continuous in world space"""
    p0,p1,p2,p3=[V[F[:,i]] for i in range(4)];n=np.cross(p2-p0,p3-p1);bad=np.linalg.norm(n,axis=1)<1e-9;n[bad]=np.cross(p1-p0,p2-p0)[bad];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
    if m in('timber','wood2','bark','iron','cloth','tile'):
        e0,e1=p1-p0,p2-p1;sw=np.linalg.norm(e1,axis=1)>np.linalg.norm(e0,axis=1);u=np.where(sw[:,None],e1,e0);u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-12;sg=np.where(np.abs(u).max(1)==u[np.arange(len(u)),np.abs(u).argmax(1)],1,-1)[:,None];u=u*sg;v=np.cross(n,u);off=C[F[:,0]]*37.7
    else:
        u=np.cross([0,0,1.],n);fl=np.linalg.norm(u,axis=1)<.35;u[fl]=[1,0,0];u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-12;v=np.cross(n,u);off=np.zeros(len(F))
    P=V[F];return np.stack([(P*u[:,None]).sum(-1)+off[:,None],(P*v[:,None]).sum(-1)+off[:,None]*.61],-1)/TILE[m]
MAT={}
def mat(n):
    if n not in MAT:MAT[n]=bpy.data.materials.new('M_'+n)
    return MAT[n]
def to_mesh(name,part,tint=.5,wob=0,smooth=(),extra=None):
    """one mesh, one slot per material. Vertex colour: R part random, G house tint, B height above base, A free mask"""
    vs,fs,uv,co,mi=[],[],[],[],[];n=0;used=[m for m in MATS if part.v[m]]
    for k,m in enumerate(used):
        V=np.concatenate(part.v[m]);F=np.concatenate(part.f[m]);C=np.concatenate(part.c[m])
        if wob and m in('timber','plaster','tile','stone'):V=V+wob*np.stack([np.sin(V[:,2]*1.7+V[:,1]*.9)+.5*np.sin(V[:,2]*4.1+V[:,0]*2.3),np.sin(V[:,2]*1.3+V[:,0]*1.1)+.5*np.sin(V[:,0]*3.7),.8*np.sin(V[:,0]*1.2+V[:,1]*1.5)],-1)
        g=part.tint[m] if hasattr(part,'tint') and part.tint.get(m) is not None else np.full(len(V),tint);vs.append(V);fs.append(F+n);uv.append(uvs(m,V,F,C) if not (extra and m in extra) else extra[m]);co.append(np.c_[C,g,np.clip(V[:,2]/12,0,1),np.ones(len(V))]);mi.append(np.full(len(F),k));n+=len(V)
    V,F,UV,C,MI=np.concatenate(vs),np.concatenate(fs),np.concatenate(uv),np.concatenate(co),np.concatenate(mi);tri=F[:,2]==F[:,3];kp=np.ones((len(F),4),bool);kp[:,3]=~tri;ln=np.where(tri,3,4);lv=F[kp]
    me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f4').ravel());me.loops.add(len(lv));me.loops.foreach_set('vertex_index',lv.astype('i4'));me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(ln)[:-1]].astype('i4'));me.polygons.foreach_set('material_index',MI.astype('i4'))
    sm=np.isin(MI,[used.index(m) for m in smooth if m in used]);me.polygons.foreach_set('use_smooth',sm)
    l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',UV[kp].astype('f4').ravel());a=me.color_attributes.new('Col','BYTE_COLOR','CORNER');a.data.foreach_set('color_srgb',C[lv].astype('f4').ravel())
    for m in used:me.materials.append(mat(m))
    me.update(calc_edges=True);ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);return ob
def export(objs,path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={'MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE',use_tspace=False,colors_type='SRGB',bake_anim=False,add_leaf_bones=False)
    t=sum(len(p.vertices)-2 for o in objs for p in o.data.polygons);print('EXPORT',os.path.basename(path),len(objs),'mesh',t,'tris',flush=True)
def clear():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):bpy.data.meshes.remove(me)
