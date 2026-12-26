"""Maren's fitted base outfit, cut from her exported MetaHuman body. blender -b -P outfit.py"""
import bpy,os,math,numpy as np
R='C:/Users/Ran/Desktop/Octavia/';bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=R+'SourceArt/Base/Maren_MHC_Maren_FullBody.fbx')
ms=[o for o in bpy.data.objects if o.type=='MESH'];o=max(ms,key=lambda m:len(m.data.vertices));me=o.data;M=np.array(o.matrix_world);V=np.array([v.co for v in me.vertices]);V=V@M[:3,:3].T+M[:3,3];s=1.67/(V[:,2].max()-V[:,2].min());V*=s;V[:,2]-=V[:,2].min()
G=[g.name for g in o.vertex_groups];dom=np.array([G[max(v.groups,key=lambda g:g.weight).group] if v.groups else '' for v in me.vertices]);print('verts',len(V),'bbox',V.min(0).round(2),V.max(0).round(2),sorted(set(d.rstrip('0123456789') for d in dom))[:90],flush=True)
F=[tuple(p.vertices) for p in me.polygons];me.calc_loop_triangles();n=np.zeros_like(V);T=np.array([t.vertices for t in me.loop_triangles]);fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
for i in range(3):np.add.at(n,T[:,i],fn)
n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
kind=lambda ks:np.array([any(k in d for k in ks) for d in dom]);arm=kind(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky','wrist','bicep','tricep'));toe=kind(('toe','ball','foot'));arm&=~toe;hand=kind(('hand','thumb','index','middle','ring','pinky'))&~toe;z=V[:,2]
# weld cut lines to clean heights
torso=~arm;leg=kind(('thigh','calf'))|toe;B=V.copy();neckc=V[torso&(z>1.40)&(z<1.45)].mean(0);nd=np.hypot(V[:,0]-neckc[0],(V[:,1]-neckc[1])*1.05)
# woven cloth spans hollows: pull the trunk out towards the convex outline of each horizontal slice
A=np.linspace(-math.pi,math.pi,73);trunk=torso&~kind(('head','neck'))
def hull(h,w=.012):
    q=V[trunk&(abs(z-h)<w)][:,:2];c=(q.max(0)+q.min(0))/2;return c,np.array([((q-c)@np.array([math.cos(a),math.sin(a)])).max() for a in A])
HZ=np.arange(.78,1.36,.02);HU=[hull(h) for h in HZ]
def ring(h):
    i=min(max((h-HZ[0])/.02,0),len(HZ)-1.001);k=int(i);f=i-k;return HU[k][0]*(1-f)+HU[k+1][0]*f,HU[k][1]*(1-f)+HU[k+1][1]*f
def rad(h,th):
    c,su=ring(h);b=th[...,None]-A;cs=np.cos(b);q=np.where(cs>.2,su/np.maximum(cs,.2),9);return c,q.min(-1)
CL=V.copy()
for i in np.where(trunk&(z>.80)&(z<1.34))[0]:
    c,_=ring(z[i]);d=V[i,:2]-c;e=np.hypot(*d);c,h=rad(z[i],np.array(math.atan2(d[1],d[0])));k=.80*min(1,max(0,(1.34-z[i])/.05));CL[i,:2]=c+d/e*(e+(max(float(h),e)-e)*k)
def shell(name,mask,off,mat,smooth=2,thick=.0022,src=None,cut=()):
    ids=np.where(mask)[0];mp=-np.ones(len(V),int);fs=[f for f in F if all(mask[i] for i in f)];u=sorted({i for f in fs for i in f});mp[u]=np.arange(len(u));P_=(V if src is None else src)[u]+n[u]*off;ec={};[ec.__setitem__(tuple(sorted(e)),ec.get(tuple(sorted(e)),0)+1) for f in fs for e in zip(f,f[1:]+f[:1])];bd={i for e,k in ec.items() if k==1 for i in e}
    for a,i in enumerate(u):
        if i in bd:
            for h in cut:
                if abs(z[i]-h)<.03 and not arm[i]:P_[a,2]=h
    m=bpy.data.meshes.new(name);m.from_pydata(P_.tolist(),[],[[int(mp[i]) for i in f] for f in fs]);q=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(q);m.materials.append(mat);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    if smooth:a=q.modifiers.new('s','LAPLACIANSMOOTH' if False else 'SMOOTH');a.factor=.5;a.iterations=smooth
    b=q.modifiers.new('t','SOLIDIFY');b.thickness=thick;b.offset=1;c=q.modifiers.new('d','SUBSURF');c.levels=c.render_levels=1;return q
def mat(name,tex,tint,scale,rough,bump=.25,sat=1):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;b=N['Principled BSDF'];c=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3;L.new(c.outputs['Object'],mp.inputs[0])
    def im(k,cs):
        i=N.new('ShaderNodeTexImage');i.image=bpy.data.images.load(R+f'SourceArt/Textures/T_{tex}_{k}.png');i.image.colorspace_settings.name=cs;i.projection='BOX';i.projection_blend=.25;L.new(mp.outputs[0],i.inputs[0]);return i
    a=im('C','sRGB');x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;L.new(a.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*tint,1);L.new(x.outputs[2],b.inputs['Base Color']);h=im('R','Non-Color');sp=N.new('ShaderNodeSeparateColor');L.new(h.outputs[0],sp.inputs[0]);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.002;L.new(sp.outputs[2],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=rough;return m
linen=mat('linen','Cloth',(2.0,1.75,1.4),5,.85);lea=mat('leather','Leather',(.85,.72,.70),3,.55,.5);dark=mat('leggings','Wool',(.16,.13,.115),7,.9);boot=mat('boots','Leather',(.50,.42,.42),3,.5,.5);skin=bpy.data.materials.new('skin');skin.use_nodes=True;skin.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.62,.40,.30,1);skin.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.5
collar=(nd>.088)|(z<1.33);cover=~kind(('head','neck_02'))
shell('top',(torso&(z>.90)&(z<1.46)&collar&cover&~leg)|(arm&~hand),.0045,linen,5,src=CL);shell('bodice',torso&(z>.965)&(z<1.165),.0105,lea,7,.003,CL,(.965,1.165));shell('leggings',torso&(z>.30)&(z<.97),.003,dark,2);shell('boots',torso&(z<.40),.009,boot,5,.004,None,(.40,));shell('skin',hand|(torso&(z>1.30)&(z<1.47)&~arm),0,skin,0,.0001)
# tunic skirt: hangs from the waist, flares, soft irregular folds
nt,nh=160,26;th=np.linspace(-math.pi,math.pi,nt,endpoint=False);P=[];rg=np.random.default_rng(4);ph=rg.uniform(0,6.28,5)
for j in range(nh):
    u=j/(nh-1);h=.985-.385*u;c,q=rad(max(h,.86),th);c,q2=rad(.90,th);q=np.maximum(q,q2*min(1,u*3)) if u>.2 else q;fo=(.5*np.sin(9*th+ph[0])+.3*np.sin(14*th+ph[1])+.2*np.sin(5*th+ph[2]))*.017*u**1.2;rr=q+.009+.075*u**1.25+fo;P+=np.c_[c[0]+rr*np.cos(th),c[1]+rr*np.sin(th),np.full(nt,h)+.012*u*np.sin(2*th+ph[3])].tolist()
Q=[[j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i] for j in range(nh-1) for i in range(nt)];m=bpy.data.meshes.new('skirt');m.from_pydata(P,[],Q);k_=bpy.data.objects.new('skirt',m);bpy.context.collection.objects.link(k_);m.materials.append(linen);m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));b_=k_.modifiers.new('t','SOLIDIFY');b_.thickness=.0025
# lacing down the front of the bodice
front=lambda h,x:min((CL[i,1] for i in np.where(torso&(abs(z-h)<.012)&(abs(V[:,0]-x)<.02))[0]),default=-.1)-.0165
def cord(P,r,m):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;q=c.splines.new('POLY');q.points.add(len(P)-1);[setattr(q.points[i],'co',(*p,1)) for i,p in enumerate(P)];c.materials.append(m);k=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(k)
hs=np.linspace(.975,1.145,8)
for a,b in zip(hs[:-1],hs[1:]):
    for sg in(-1,1):cord([(sg*.022,front(a,sg*.022),a),(-sg*.022,front(b,-sg*.022),b)],.0018,linen)
for sg in(-1,1):cord([(sg*.024,front(h,sg*.024)+.002,h) for h in np.linspace(.96,1.16,14)],.0032,boot)
wa=V[torso&(abs(z-1.045)<.02)];print('waist width/depth cm',(np.ptp(wa,0)[:2]*100).round(1));[bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.type=='ARMATURE' or q in ms]
bpy.ops.wm.save_as_mainfile(filepath=R+'SourceArt/People/Maren_outfit.blend')
sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.30,.31,.33,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
def area(p,e,sz,col):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=sz;l.color=col;k=bpy.data.objects.new('l',l);k.location=p;bpy.context.collection.objects.link(k);d=np.array([0,0,1.0])-np.array(p);import mathutils;k.rotation_euler=mathutils.Vector(d).to_track_quat('-Z','Y').to_euler()
area((-2,-2.4,2.4),95,1.4,(1,.93,.85));area((2.4,-1.2,1.6),30,1.8,(.8,.88,1));area((1.2,2.2,2.2),80,1,(1,.86,.7))
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=1.52;ck=bpy.data.objects.new('c',cam);bpy.context.collection.objects.link(ck);sc.camera=ck;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.render.resolution_x=760;sc.render.resolution_y=1000;sc.view_settings.view_transform='AgX';sc.render.threads_mode='FIXED';sc.render.threads=9;import mathutils
for nme,a in(('front',0),('side',90),('back34',215)):
    t=math.radians(a);p=mathutils.Vector((math.sin(t)*4,-math.cos(t)*4,.72));ck.location=p;ck.rotation_euler=(mathutils.Vector((0,0,.72))-p).to_track_quat('-Z','Y').to_euler();sc.render.filepath=R+f'Work/studies/G03/maren/r4_{nme}.png';bpy.ops.render.render(write_still=True);print('RENDER',nme,flush=True)
