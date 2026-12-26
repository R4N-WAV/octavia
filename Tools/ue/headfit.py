import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
def bones(p):
    q=unreal.SkeletonModifier();q.set_skeletal_mesh(need(p));o=[]
    for b in('head','neck_01','spine_05','FACIAL_C_Forehead','pelvis'):
        try:t=q.get_bone_transform(b,True);o.append((b,[round(x,2) for x in(t.translation.x,t.translation.y,t.translation.z)],[round(x) for x in(t.rotation.rotator().roll,t.rotation.rotator().pitch,t.rotation.rotator().yaw)]))
        except Exception as e:o.append((b,'-'))
    m=need(p);bb=m.get_bounds();log(p.split('/')[-1],'bounds z',round(bb.origin.z-bb.box_extent.z,1),round(bb.origin.z+bb.box_extent.z,1),'y',round(bb.origin.y-bb.box_extent.y,1),round(bb.origin.y+bb.box_extent.y,1),o)
for p in('/MetaHumanCharacter/Face/SKM_Face','/Game/MetaHumans/MHC_Maren/Face/SKM_MHC_Maren_FaceMesh','/Game/MetaHumans/MHC_Maren/Body/SKM_MHC_Maren_BodyMesh','/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple'):
    try:bones(p)
    except Exception as e:log(p,repr(e)[:150])
for p in(G+'/Hair/Maren/GB_Hair_L_Straight1','/Game/MetaHumans/MHC_Maren/Grooms/Hair_L_Straight_Binding'):
    a=need(p);s=a.get_editor_property('source_skeletal_mesh');log(p.split('/')[-1],'source',s.get_path_name() if s else None,'target',a.get_editor_property('target_skeletal_mesh').get_name(),'points',a.get_editor_property('num_interpolation_points'),'type',a.get_editor_property('groom_binding_type'))
g=need(G+'/Hair/Maren/Hair_L_Straight');log([x for x in dir(g) if 'bound' in x.lower() or 'interp' in x.lower() or 'sim' in x.lower()][:12])
for i in(g.get_editor_property('hair_groups_interpolation') or []):log('interp',str(i)[:300])
log('FIT OK')
