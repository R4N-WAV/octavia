"""Maren the traveller: weather-dark wool travel coat, scarf, belt, satchel strap, trousers, laced boots. Cut to her body and skinned to her skeleton."""
import bpy,os,math,numpy as np,mathutils
R='C:/Users/Ran/Desktop/Octavia/';WHO=os.environ.get('WHO','Maren');ST=os.environ.get('STYLE','travel');NM='SK_MarenTravel' if WHO=='Maren' else 'SK_'+WHO+'Dress';SKL,GAP,SAT,SCF=dict(Maren=(.44,.10,1,1),Elder=(.66,.02,0,1),Weaver=(.80,.0,0,0),Merchant=(.30,.05,1,0),Baker=(.78,.0,0,0)).get(WHO,(.40,.05,0,0));bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R+'SourceArt/Base/Maren_MHC_Maren_FullBody.fbx' if WHO=='Maren' else R+f'SourceArt/Base/{WHO}_FullBody.fbx',automatic_bone_orientation=False)
arm_o=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];ms=[o for o in bpy.data.objects if o.type=='MESH'];o=max(ms,key=lambda m:len(m.data.vertices));me=o.data;M=np.array(o.matrix_world);W0=np.array([v.co for v in me.vertices])@M[:3,:3].T+M[:3,3];s=1.67/np.ptp(W0[:,2]);z0=W0[:,2].min();V=W0*s;V[:,2]-=z0*s;print('scale',s,'z0',z0)
G=[g.name for g in o.vertex_groups];wt=[[(G[g.group],g.weight) for g in v.groups if g.weight>.004] for v in me.vertices];dom=np.array([max(w,key=lambda q:q[1])[0] if w else '' for w in wt]);F=[tuple(p.vertices) for p in me.polygons];me.calc_loop_triangles();T=np.array([t.vertices for t in me.loop_triangles]);n=np.zeros_like(V);fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
for i in range(3):np.add.at(n,T[:,i],fn)
n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;kind=lambda ks:np.array([any(k in d for k in ks) for d in dom]);z=V[:,2];toe=kind(('toe','ball','foot'));arm=kind(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky','wrist','bicep','tricep'))&~toe;hand=kind(('hand','thumb','index','middle','ring','pinky'))&~toe;head=kind(('head','neck'));leg=kind(('thigh','calf'))|toe;trunk=~arm&~head
KD=mathutils.kdtree.KDTree(len(V));[KD.insert(V[i],i) for i in range(len(V))];KD.balance();TK=mathutils.kdtree.KDTree(int((~arm).sum()));[TK.insert(V[i],i) for i in np.where(~arm)[0]];TK.balance()
A=np.linspace(-math.pi,math.pi,73);HZ=np.arange(.72,1.36,.02)
def hull(h):
    q=V[~arm&~head&(abs(z-h)<.012)][:,:2];c=(q.max(0)+q.min(0))/2;return c,np.array([((q-c)@np.array([math.cos(a),math.sin(a)])).max() for a in A])
HU=[hull(h) for h in HZ]
def rad(h,th):
    i=min(max((h-HZ[0])/.02,0),len(HZ)-1.001);k=int(i);f=i-k;c=HU[k][0]*(1-f)+HU[k+1][0]*f;su=HU[k][1]*(1-f)+HU[k+1][1]*f;b=np.asarray(th)[...,None]-A;cs=np.cos(b);return c,np.where(cs>.2,su/np.maximum(cs,.2),9).min(-1)
CL=V.copy()
for i in np.where(trunk&(z>.80)&(z<1.34))[0]:
    c,_=rad(z[i],0.);d=V[i,:2]-c;e=np.hypot(*d);c,h=rad(z[i],math.atan2(d[1],d[0]));CL[i,:2]=c+d/e*(e+(max(float(h),e)-e)*.85*min(1,(1.34-z[i])/.05))
PV=[];PF=[];PM=[];PW=[];PU=[];SL=['skin_hide','coat','scarf','trousers','boots','belt','metal'];off=0
def put0(P,Q,m,w):
    global off
    PV.append(np.asarray(P,float));PF.extend([[a+off for a in q] for q in Q]);PM.extend([SL.index(m)]*len(Q));PW.extend(w);off+=len(P)
put=lambda *a:put0(*a)
def wmix(p,kd=TK,k=4):
    r={};ds=kd.find_n(mathutils.Vector(p),k);t=sum(1/(d+.004) for _,_,d in ds)
    for _,i,d in ds:
        for g,w in wt[i]:r[g]=r.get(g,0)+w/(d+.004)/t
    return sorted(r.items(),key=lambda q:-q[1])[:8]
def shell(mask,offs,m,src,sm,keep=True):
    fs=[f for f in F if all(mask[i] for i in f)];u=np.array(sorted({i for f in fs for i in f}));mp={int(i):k for k,i in enumerate(u)};q=[[mp[i] for i in f] for f in fs];nb=[set() for _ in u];ec={}
    for f in q:
        for a,b in zip(f,f[1:]+f[:1]):nb[a].add(b);nb[b].add(a);ec[(min(a,b),max(a,b))]=ec.get((min(a,b),max(a,b)),0)+1
    bd=np.zeros(len(u),bool);bn=[[] for _ in u]
    for (a,b),k in ec.items():
        if k==1:bd[a]=bd[b]=True;bn[a].append(b);bn[b].append(a)
    P=src[u]+n[u]*offs;mx=max(len(x) for x in nb);I=np.array([list(x)+[k]*(mx-len(x)) for k,x in enumerate(nb)]);Ib=np.array([(x+[k,k])[:2] for k,x in enumerate(bn)])
    for r in range(sm):Q=P*.45+P[I].mean(1)*.55;Q[bd]=P[bd]*.4+P[Ib[bd]].mean(1)*.6;P=Q
    dn=(P-V[u]);k=(dn*n[u]).sum(1);P+=n[u]*(np.maximum(0,offs*.55-k)*(1 if keep else np.clip((z[u]-.09)/.05,0,1)))[:,None] # cloth never sinks into her; boots may bridge the toes
    hem=np.where(bd)[0];ins={int(a):k+len(u) for k,a in enumerate(hem)};E=P[hem]-n[u[hem]]*offs*.9;q2=q+[[a,b,ins[b],ins[a]] for (a,b),k in ec.items() if k==1];w=[sorted(wt[i],key=lambda q:-q[1])[:8] for i in u];put(np.r_[P,E],q2,m,w+[w[a] for a in hem])
def loft(rings,m,close=True,wf=None):
    nt=len(rings[0]);P=np.concatenate(rings);Q=[[j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i] for j in range(len(rings)-1) for i in range(nt if close else nt-1)];put(P,Q,m,[(wf or wmix)(p) for p in P])
nk=V[head&(z>1.42)&(z<1.46)].mean(0);nd=np.hypot(V[:,0]-nk[0],V[:,1]-nk[1])
shell((trunk&(z>.93)&(z<1.47)&~leg&((nd>.070)|(z<1.36)))|(arm&~hand),.0085,'coat',CL,7);shell(~arm&(z>.30)&(z<.99)&~head,.0045,'trousers',V,4);BT=V.copy();fo=toe&(z<.10)
for sd in(-1,1):
    ix=np.where(fo&(V[:,0]*sd>0))[0];yy=V[ix,1]
    for i,y in zip(ix,yy):
        w=V[ix][abs(yy-y)<.012];x0,x1,zt=w[:,0].min(),w[:,0].max(),w[:,2].max();cx=(x0+x1)/2;a=np.clip((V[i,0]-cx)/max((x1-x0)/2,.004),-1,1)
        if n[i,2]>-.3:BT[i,2]=max(V[i,2],zt*math.sqrt(max(0,1-abs(a)**2.6))*.98)
shell(~arm&(z<.415),.0115,'boots',BT,34,False)
# coat skirt: split at the front, longer at the back
nt=150;rg=np.random.default_rng(6);ph=rg.uniform(0,6.28,5);gap=max(GAP,.0001);th=np.linspace(-math.pi/2+gap,1.5*math.pi-gap,nt);tw=(th+math.pi)%(2*math.pi)-math.pi;rs=[]
for th_o in(0,-.004):
    for j in range(30):
        u=j/29;L=SKL+(.07 if WHO=='Maren' else 0)*np.cos(th-math.pi/2)*-1*-1;h=1.0-u*L;hh=np.maximum(h,.80);r=np.array([float(rad(float(a),float(b))[1]) for a,b in zip(hh,tw)]);r2=np.array([float(rad(.90,float(b))[1]) for b in tw]);r=np.maximum(r,r2*min(1,u*4));c=np.array([rad(float(a),0.)[0] for a in hh]);fo=(.5*np.sin(7*th+ph[0])+.3*np.sin(12*th+ph[1])+.25*np.sin(4*th+ph[2]))*.02*u**1.1;rr=r+.0125+th_o+.085*u**1.2+fo;rs.append(np.stack([c[:,0]+rr*np.cos(th),c[:,1]+rr*np.sin(th),h],-1))
def skirtw(p):
    u=min(1,max(0,(1.0-p[2])/.45));base=dict(wmix((p[0],p[1],max(p[2],.93))));side='l' if p[0]>0 else 'r';k=.55*min(1,u*1.0)*min(1,abs(p[0])/.07)*(.7 if SKL>.6 else 1);r={g:w*(1-k) for g,w in base.items()};r['thigh_'+side]=r.get('thigh_'+side,0)+k;return sorted(r.items(),key=lambda q:-q[1])[:8]
loft(rs[:30],'coat',False,skirtw);loft([r[::-1] for r in rs[30:]],'coat',False,skirtw)
def band(h0,h1,o0,m,tilt=0,seg=90,puff=.004):
    t=np.linspace(-math.pi,math.pi,seg,endpoint=False);R_=[]
    for k in range(9):f=k/8;h=h0+(h1-h0)*f;c,r=rad(h,t);rr=r+o0+puff*math.sin(math.pi*f);R_.append(np.stack([c[0]+rr*np.cos(t),c[1]+rr*np.sin(t),h+tilt*np.cos(t)],-1))
    loft(R_,m)
band(1.012,1.056,.013,'belt')
def box(c,e,m,w,rnd=.25):
    P=[];Q=[];k=10
    for a in range(k+1):
        for b in range(2*k):
            la=math.pi*(a/k-.5);lo=math.pi*b/k;f=lambda x:math.copysign(abs(x)**rnd,x);P.append((c[0]+e[0]*f(math.cos(la))*f(math.cos(lo)),c[1]+e[1]*f(math.cos(la))*f(math.sin(lo)),c[2]+e[2]*f(math.sin(la))))
    for a in range(k):
        for b in range(2*k):Q.append([a*2*k+b,a*2*k+(b+1)%(2*k),(a+1)*2*k+(b+1)%(2*k),(a+1)*2*k+b])
    put(P,Q,m,[w]*len(P))
c,r=rad(1.034,np.array([-math.pi/2,0.35,math.pi-.1]));yb=c[1]-r[0]-.018;box((c[0],yb,1.034),(.021,.004,.026),'metal',wmix((c[0],yb,1.034)),.5)
# satchel on her left hip and its strap over the right shoulder
if not SAT:put=lambda *a:None
hp=np.array([c[0]+(r[1]+.055)*math.cos(.35),c[1]+(r[1]+.055)*math.sin(.35),.905]);pw=[('pelvis',1.)];box(hp,(.036,.105,.080),'belt',pw,.35);box(hp+[.034,0,.022],(.008,.100,.060),'belt',pw,.35);box(hp+[.044,0,-.03],(.004,.013,.011),'metal',pw,.5)
sp=[];
for t in np.linspace(0,1,90):
    ang=2*math.pi*t;x=math.cos(ang);y=math.sin(ang);p=np.array([.16*x-.0,.125*y+.0,1.16-.255*x-.0]);sp.append(p)
cn=V[trunk&(z>1.0)&(z<1.3)].mean(0);SP=[]
import mathutils.bvhtree as bt
allP=np.concatenate(PV[:1]);bv=bt.BVHTree.FromPolygons([tuple(p) for p in allP],[tuple(f) for f in PF[:sum(1 for f in PF if max(f)<len(allP))]])
for p in sp:
    q=np.array([p[0],p[1]+cn[1],p[2]]);h=q[2];ctr=np.array([0,cn[1],h]);d=q-ctr;d[2]=.25*(1 if h>1.33 else 0);d/=np.linalg.norm(d)+1e-9;hit=bv.ray_cast(mathutils.Vector(ctr+d*.6),mathutils.Vector(-d));SP.append(np.array(hit[0])+d*.013 if hit[0] else ctr+d*.15)
SP=np.array(SP)
for _ in range(2):SP=(np.roll(SP,1,0)+SP*2+np.roll(SP,-1,0))/4
tg=np.roll(SP,-1,0)-np.roll(SP,1,0);tg/=np.linalg.norm(tg,axis=1)[:,None];ou=SP-np.array([0,cn[1],1.16]);ou-=tg*(ou*tg).sum(1)[:,None];ou/=np.linalg.norm(ou,axis=1)[:,None];bi=np.cross(tg,ou);SR=[SP+bi*a+ou*b for a,b in((-.019,0),(-.018,.005),(.018,.005),(.019,0),(-.019,0))]
loft(SR,'belt')
put=lambda *a:put0(*a)
if not SCF:put=lambda *a:None
tt=np.linspace(0,2*math.pi,110,endpoint=False)
for k,(h,R1,r1,tl) in enumerate(((1.395,.083,.030,.020),(1.428,.074,.026,-.012))):
    rr=[]
    for a in np.linspace(0,2*math.pi,17):
        rad1=r1*(1+.16*np.sin(3*tt+k*2)+.10*np.sin(7*tt+1.7*k)+.10*np.sin(11*a+5*tt));rr.append(np.stack([nk[0]+(R1*1.05+rad1*math.cos(a)*.85)*np.cos(tt),nk[1]+.004+(R1*.98+rad1*math.cos(a)*.85)*np.sin(tt),h+tl*np.sin(tt)+rad1*math.sin(a)+.006*np.sin(4*tt+k)],-1))
    loft(rr,'scarf',True,lambda p:[('spine_05',.55),('neck_01',.45)])
if os.environ.get('FAST'):bpy.app.driver_namespace['fast']=1
P=np.concatenate(PV);mn=np.zeros_like(P);W_=P.copy();W_[:,2]+=z0*s;W_/=s
m=bpy.data.meshes.new('SK_MarenTravel');inv=np.linalg.inv(np.array(arm_o.matrix_world));L=W_@inv[:3,:3].T+inv[:3,3];m.from_pydata(L.tolist(),[],PF);[m.materials.append(bpy.data.materials.new('MT_'+x)) for x in SL];m.polygons.foreach_set('material_index',PM);m.polygons.foreach_set('use_smooth',[True]*len(PF));uv=m.uv_layers.new(name='UV');co=P;li=np.array([l.vertex_index for l in m.loops]);nr=np.zeros((len(PF),3));m.update();U=np.zeros((len(li),2));fi=np.repeat(np.arange(len(PF)),[len(f) for f in PF])
fc=np.array([co[f].mean(0) for f in PF]);ang=np.arctan2(co[li,1]-.0,co[li,0]);fa=np.arctan2(fc[fi,1],fc[fi,0]);ang=np.where(ang-fa>math.pi,ang-2*math.pi,np.where(ang-fa<-math.pi,ang+2*math.pi,ang));U[:,0]=ang*.17*1.0;U[:,1]=co[li,2];uv.data.foreach_set('uv',U.reshape(-1))
q=bpy.data.objects.new('SK_MarenTravel',m);bpy.context.collection.objects.link(q);q.parent=arm_o;gr={}
for i,w in enumerate(PW):
    t=sum(x for _,x in w) or 1
    for g,x in w:
        if g not in gr:gr[g]=q.vertex_groups.new(name=g)
        gr[g].add([i],x/t,'REPLACE')
md=q.modifiers.new('a','ARMATURE');md.object=arm_o;[bpy.data.objects.remove(x) for x in ms];import bmesh
b=bmesh.new();b.from_mesh(m);b.normal_update();b.to_mesh(m);b.free();print('OUTFIT verts',len(P),'faces',len(PF),'bones',len(gr),flush=True)
bpy.ops.object.select_all(action='DESELECT');q.select_set(True);arm_o.select_set(True);bpy.context.view_layer.objects.active=arm_o;bpy.ops.export_scene.fbx(filepath=R+f'SourceArt/People/{NM}.fbx',use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE',use_armature_deform_only=False,armature_nodetype='NULL');bpy.ops.wm.save_as_mainfile(filepath=R+f'SourceArt/People/{NM}.blend')
if os.environ.get('FAST'):bpy.ops.wm.quit_blender()
def mat(k,tex,tint,sc,rough):
    a=[x for x in m.materials if x.name=='MT_'+k][0];a.use_nodes=True;N=a.node_tree.nodes;l=a.node_tree.links;b=N['Principled BSDF'];u=N.new('ShaderNodeUVMap');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(sc,)*3;l.new(u.outputs[0],mp.inputs[0]);i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(R+f'SourceArt/Textures/T_{tex}_C.png');l.new(mp.outputs[0],i.inputs[0]);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;l.new(i.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*tint,1);l.new(x.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
mat('coat','Wool',(.17,.24,.22),6,.9);mat('scarf','Wool',(1.0,.42,.16),7,.95);mat('trousers','Cloth',(.42,.33,.24),6,.9);mat('boots','Leather',(.55,.46,.42),3,.5);mat('belt','Leather',(1.0,.8,.62),4,.5);mt=[x for x in m.materials if x.name=='MT_metal'][0];mt.use_nodes=True;mt.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1;mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.55,.38,.18,1)
g=(1/s);sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.38,1)
def area(p,e,sz,col):
    l=bpy.data.lights.new('l','AREA');l.energy=e*g*g;l.size=sz*g;l.color=col;k=bpy.data.objects.new('l',l);k.location=mathutils.Vector(p)*g;bpy.context.collection.objects.link(k);k.rotation_euler=(mathutils.Vector((0,0,1))-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-2,-2.4,2.4),110,1.4,(1,.93,.85));area((2.4,-1.2,1.6),35,1.8,(.8,.88,1));area((1.2,2.2,2.2),90,1,(1,.86,.7));cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=1.55*g;cam.clip_end=1e5;ck=bpy.data.objects.new('c',cam);bpy.context.collection.objects.link(ck);sc.camera=ck;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=True;sc.render.resolution_x=640;sc.render.resolution_y=840;sc.view_settings.view_transform='AgX';sc.render.threads_mode='FIXED';sc.render.threads=9
for nme,a in(('front',-20),('back',150)):
    t=math.radians(a);p=mathutils.Vector((math.sin(t)*4,-math.cos(t)*4,.74+z0*s*0))*g;ck.location=p;ck.rotation_euler=(mathutils.Vector((0,0,.74*g))-p).to_track_quat('-Z','Y').to_euler();sc.render.filepath=R+f'Work/studies/G03/maren/r5_{nme}.png';bpy.ops.render.render(write_still=True);print('RENDER',nme,flush=True)
