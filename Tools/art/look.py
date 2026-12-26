"""Quick turnaround render of an exported character or animal. args: fbx out.png [angle...]"""
import bpy,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];bpy.ops.import_scene.fbx(filepath=a[0]);sc=bpy.context.scene
C=dict(cape=(.05,.13,.10),tunic=(.55,.47,.35),leather=(.10,.05,.028),trousers=(.075,.06,.05),skirt=(.13,.055,.05),skin=(.52,.30,.21),hair=(.10,.042,.02),eye=(.55,.55,.52),teeth=(.7,.65,.55),lash=(.02,.015,.01),metal=(.6,.38,.16),ember=(1,.45,.1),fur=(.3,.2,.12),dark=(.02,.02,.02),beak=(.5,.3,.08))
for m in bpy.data.materials:
    k=m.name.split('.')[0].replace('MC_','');m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    if not b:continue
    at=m.node_tree.nodes.new('ShaderNodeVertexColor');at.layer_name='Col';b.inputs['Base Color'].default_value=(*C.get(k,(.4,.4,.4)),1);b.inputs['Roughness'].default_value=.3 if k in('eye','metal') else .75;b.inputs['Metallic'].default_value=1. if k=='metal' else 0
    if k=='skin':
        s=m.node_tree.nodes.new('ShaderNodeSeparateColor');m.node_tree.links.new(at.outputs[0],s.inputs[0]);p=C['skin']
        for i,c in enumerate(((.42,.11,.09),(.55,.22,.16),(.06,.03,.02))):
            x=m.node_tree.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[7].default_value=(*c,1);m.node_tree.links.new(s.outputs[i],x.inputs[0])
            if i==0:x.inputs[6].default_value=(*p,1)
            else:m.node_tree.links.new(prev.outputs[2],x.inputs[6])
            prev=x
        m.node_tree.links.new(prev.outputs[2],b.inputs['Base Color']);b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.012,.004,.002);b.inputs['Roughness'].default_value=.45
    if k=='hair':b.inputs['Roughness'].default_value=.42
    if k=='eye': # preview iris from the eye's own UVs; the game has its own eye material
        nt=m.node_tree;u=nt.nodes.new('ShaderNodeUVMap');d=nt.nodes.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.inputs[1].default_value=(.5,.5,0);r=nt.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position,e[0].color=0,(.004,.004,.004,1);e[1].position,e[1].color=.055,(.006,.006,.006,1)
        for p_,c_ in((.065,(.16,.24,.12,1)),(.125,(.07,.12,.07,1)),(.145,(.02,.03,.02,1)),(.17,(.62,.59,.55,1))):q=e.new(p_);q.color=c_
        nt.links.new(u.outputs[0],d.inputs[0]);nt.links.new(d.outputs['Value'],r.inputs[0]);nt.links.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.05
    if k=='ember':b.inputs['Emission Color'].default_value=(1,.45,.12,1);b.inputs['Emission Strength'].default_value=6
bpy.context.view_layer.update();P=[o.matrix_world@Vector(c) for o in bpy.data.objects if o.type=='MESH' for c in o.bound_box];lo=Vector([min(p[i] for p in P) for i in range(3)]);hi=Vector([max(p[i] for p in P) for i in range(3)]);ce=(lo+hi)/2;H=max(hi.z-lo.z,(hi-lo).x*.8,(hi-lo).y*.8)
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,lo.z))
for r,e,c in(((.95,0,.8),4,(1,.86,.7)),((1.1,0,-2.2),2.2,(.6,.72,1.))):s=bpy.data.lights.new('s','SUN');s.energy=e;s.color=c;s.angle=.1;o=bpy.data.objects.new('s',s);o.rotation_euler=r;sc.collection.objects.link(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45
c=bpy.data.cameras.new('c');c.lens=70;co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.threads_mode='FIXED';sc.render.threads=9;V=a[2:] or ['25','180','face'];fn=[]
for i,v in enumerate(V):
    if v=='face':t=Vector((0,-.02,hi.z-.16));d=.92;an=22
    else:t=ce;d=H*2.35;an=float(v)
    q=math.radians(an);co.location=t+Vector((math.sin(q)*d,-math.cos(q)*d,d*.06));co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler();wide=(hi.y-lo.y)>(hi.z-lo.z)*.9;sc.render.resolution_x,sc.render.resolution_y=(900,700) if wide else (560,860);sc.render.filepath=a[1].replace('.png','_%d.png'%i);bpy.ops.render.render(write_still=True)
