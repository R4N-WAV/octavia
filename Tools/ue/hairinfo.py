import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
d='/Game/MetaHumans/MHC_Maren/Grooms'
for p in eal.list_assets(d,True):
    a=unreal.load_asset(p)
    if isinstance(a,unreal.GroomBindingAsset):log(a.get_name(),'groom',a.get_editor_property('groom').get_path_name(),'target',a.get_editor_property('target_skeletal_mesh').get_path_name() if a.get_editor_property('target_skeletal_mesh') else None)
    if isinstance(a,unreal.GroomAsset):
        for k in('hair_groups_lod','hair_groups_cards','hair_groups_meshes','hair_groups_materials'):
            try:
                v=a.get_editor_property(k);log(a.get_name(),k,len(v))
                for x in list(v)[:8]:
                    if k=='hair_groups_lod':log('   lods',[(str(l.get_editor_property('geometry_type')).split('.')[-1],round(l.get_editor_property('screen_size'),3),l.get_editor_property('visible') if hasattr(l,'visible') else '?') for l in x.get_editor_property('lo_ds')])
                    elif k=='hair_groups_materials':log('   mat',x.get_editor_property('slot_name'),x.get_editor_property('material').get_name() if x.get_editor_property('material') else None)
                    elif k=='hair_groups_cards':log('   card',str(x.get_editor_property('material_slot_name')),x.get_editor_property('lod_index'),x.get_editor_property('imported_mesh').get_name() if x.get_editor_property('imported_mesh') else None)
            except Exception as e:log(k,repr(e)[:120])
b=unreal.load_asset('/Game/MetaHumans/MHC_Maren/BP_MHC_Maren')
s=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);L=unreal.SubobjectDataBlueprintFunctionLibrary
for h in s.k2_gather_subobject_data_for_blueprint(b):
    o=L.get_object(L.get_data(h));log('comp',o.get_name(),type(o).__name__,(o.get_editor_property('groom_asset') and o.get_editor_property('groom_asset').get_name()) if isinstance(o,unreal.GroomComponent) else '')
log('HAIR OK')
