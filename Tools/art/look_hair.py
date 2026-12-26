"""Render check of grooms: name:angle:mode list. mode = body|face"""
import bpy,sys,math
from mathutils import Vector
R=r'C:\Users\Ran\Desktop\Octavia\SourceArt';a=sys.argv[sys.argv.index('--')+1:];sc=bpy.context.scene
HC=dict(Maren=(.16,.065,.03),Cat=(.32,.2,.11),Deer=(.36,.2,.1),Rabbit=(.33,.26,.2),Dog=(.24,.11,.045))
for k,spec in enumerate(a):
    n,an,mode=spec.split(':');[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    f=R+('\\People' if n=='Maren' else '\\Animals')+f'\\SK_{n}.fbx';bpy.ops.import_scene.fbx(filepath=f);ms=[o for o in bpy.data.objects if o.type=='MESH']
    C=dict(cape=(.05,.13,.10),tunic=(.55,.47,.35),leather=(.10,.05,.028),trousers=(.075,.06,.05),skin=(.55,.33,.24),hair=tuple(c*.5 for c in HC['Maren']),eye=(.02,.012,.006),teeth=(.7,.65,.55),metal=(.6,.38,.16),ember=(1,.45,.1),fur=tuple(c*.7 for c in HC[n]),dark=(.02,.015,.012))
    for m in ms[0].data.materials:
        q=m.name.split('.')[0].replace('MC_','');m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
        if b:b.inputs['Base Color'].default_value=(*C.get(q,(.4,.4,.4)),1);b.inputs['Roughness'].default_value=.08 if q=='eye' else .7
    bpy.ops.wm.alembic_import(filepath=R+f'\\Groom\\GR_{n}.abc',as_background_job=False);h=[o for o in bpy.data.objects if o.type in('CURVES','CURVE') ][-1];h.scale=(.01,)*3;m=bpy.data.materials.new('H');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();s=nt.nodes.new('ShaderNodeBsdfHairPrincipled');s.parametrization='COLOR';s.inputs['Color'].default_value=(*HC[n],1);s.inputs['Roughness'].default_value=.32;s.inputs['Radial Roughness'].default_value=.45;s.inputs['Random Roughness'].default_value=.3;o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(s.outputs[0],o.inputs[0])
    if n!='Maren':
        t=nt.nodes.new('ShaderNodeRGB');t.outputs[0].default_value=(*HC[n],1)
    h.data.materials.clear();h.data.materials.append(m);bpy.context.view_layer.update();P=[ms[0].matrix_world@Vector(c) for c in ms[0].bound_box];lo=Vector([min(p[i] for p in P) for i in range(3)]);hi=Vector([max(p[i] for p in P) for i in range(3)]);t=(lo+hi)/2;H=max(hi.z-lo.z,(hi-lo).y*.75);d=H*2.3
    if mode=='face':t=Vector((0,-.02,hi.z-.15)) if n=='Maren' else Vector((0,lo.y+(hi.y-lo.y)*.18,lo.z+(hi.z-lo.z)*.72));d=.95 if n=='Maren' else H*1.15
    if k==0:print('INS',h.name,h.type,[round(x,2) for x in h.dimensions])
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,lo.z));g=bpy.data.materials.new('g');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.16,.2,.08,1);bpy.context.object.data.materials.append(g)
    for r,e,c in(((1.12,0,2.5),6,(1,.62,.34)),((.9,0,.5),1.6,(.75,.82,1.))):l=bpy.data.lights.new('s','SUN');l.energy=e;l.color=c;l.angle=.03;o=bpy.data.objects.new('s',l);o.rotation_euler=r;sc.collection.objects.link(o)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.42,.42,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55;c=bpy.data.cameras.new('c');c.lens=70;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;q=math.radians(float(an));co.location=t+Vector((math.sin(q)*d,-math.cos(q)*d,d*.08));co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.render.threads_mode='FIXED';sc.render.threads=9;sc.view_settings.view_transform='AgX';sc.render.resolution_x=sc.render.resolution_y=720;sc.render.filepath=r'C:\Users\Ran\Desktop\Octavia\Local\Temp\h_%d.png'%k;bpy.ops.render.render(write_still=True)
