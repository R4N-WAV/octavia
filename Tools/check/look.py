"""Before and after pictures of a spot in town, same camera, same light. Needs the Python package bpy 5.3 (or run with Blender's own Python) and numpy.
usage: python Tools/check/look.py out.jpg "east,north,up>east,north,up" [more views] [--old folder with the earlier generator]"""
import sys,os,math,numpy as np
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,R+'/Tools/check');import town_geometry as tg
arg=sys.argv[1:];old=None
if '--old' in arg:i=arg.index('--old');old=os.path.abspath(arg[i+1]);del arg[i:i+2]
S=([tg.load(old,R+'/.cache/other')] if old else [])+[tg.load()];import bpy
COL=dict(plaster=(.72,.66,.52),timber=(.09,.05,.03),stone=(.38,.36,.33),tile=(.30,.09,.05),glass=(1,.62,.28),path=(.16,.24,.09),iron=(.03,.03,.03));W,H=800,560;out=[]
def scene(G,at):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n,p in G.parts.items():
        if n=='SM_Collision':continue
        for m in p.v:
            V=p.v[m][0];F=p.f[m][0];k=np.hypot(*(V[F[:,0],:2]-at).T)<(26 if n!='SM_Ground' else 60);F=F[k]
            if not len(F):continue
            u,ix=np.unique(F,return_inverse=True);F=ix.reshape(-1,4);me=bpy.data.meshes.new(n+m);me.from_pydata(V[u].tolist(),[],[list(dict.fromkeys(q)) for q in F.tolist()]);ob=bpy.data.objects.new(n+m,me);bpy.context.scene.collection.objects.link(ob)
            t=bpy.data.materials.new(m);t.use_nodes=True;b=t.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*COL.get(m,(.4,.3,.2)),1);b.inputs['Roughness'].default_value=.9
            if m=='glass':b.inputs['Emission Color'].default_value=(1,.55,.22,1);b.inputs['Emission Strength'].default_value=1.2
            me.materials.append(t)
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9;L=bpy.data.lights.new('s','SUN');L.energy=3;L.angle=.05;o=bpy.data.objects.new('s',L);o.rotation_euler=(math.radians(50),0,math.radians(35));sc.collection.objects.link(o);return sc
from mathutils import Vector
for v in arg[1:]:
    a,b=[np.array([float(x) for x in q.split(',')]) for q in v.split('>')];row=[]
    for j,G in enumerate(S):
        sc=scene(G,b[:2]);c=bpy.data.cameras.new('c');c.lens=26;o=bpy.data.objects.new('c',c);o.location=a;o.rotation_euler=Vector(b-a).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o);sc.camera=o;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.seed=1;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=W,H;f=f'{R}/.cache/look_{j}.png';sc.render.filepath=f;bpy.ops.render.render(write_still=True)
        from PIL import Image
        row.append(Image.open(f).convert('RGB').copy())
    out.append(row)
from PIL import Image
I=Image.new('RGB',(W*len(S),H*len(out)))
for y,r in enumerate(out):
    for x,q in enumerate(r):I.paste(q,(x*W,y*H))
I.save(arg[0],quality=88);print('wrote',arg[0],I.size)
