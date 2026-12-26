"""Let MetaHuman bodies play the template animations; report hair colour controls."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
MH='/Game/MetaHumans';K=need('/Game/Characters/Mannequins/Meshes/SK_Mannequin');done=set()
for p in eal.list_assets(MH,True):
    if 'SKM_' in p and 'BodyMesh' in p and 'DNA' not in p:
        m=unreal.load_asset(p);s=m.get_editor_property('skeleton');log(p.split('/')[-1],'skeleton',s.get_path_name())
        for a,b in((s,K),(K,s)):
            try:a.add_compatible_skeleton(b);eal.save_loaded_asset(a,False);log('linked',a.get_name(),'->',b.get_name())
            except Exception as e:
                try:
                    q=[x for x in a.get_editor_property('compatible_skeletons')];q.append(b);a.set_editor_property('compatible_skeletons',q);eal.save_loaded_asset(a,False);log('linked2',a.get_name())
                except Exception as f:log('FAILED link',repr(e)[:150],repr(f)[:150])
        b=[str(x) for x in unreal.AnimPoseExtensions.get_bone_names(unreal.AnimPoseExtensions.get_reference_pose(s))];log('bones',len(b),b[:6])
for p in eal.list_assets(MH,True):
    a=unreal.load_asset(p)
    if isinstance(a,unreal.MaterialInstanceConstant) and any(k in p.lower() for k in('hair','groom','brow','lash')):
        n=[str(x) for x in mel.get_scalar_parameter_names(a)];log(p.split('/')[-1].split('.')[0],[(x,round(mel.get_material_instance_scalar_parameter_value(a,x),2)) for x in n if any(k in x.lower() for k in('melanin','redness','light'))][:8])
log('LINK OK')
