"""Full-detail strand hair for assembled MetaHumans, bound to each one's own head."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
AR=unreal.AssetRegistryHelpers.get_asset_registry();AR.scan_paths_synchronous(['/MetaHumanCharacter/Optional/Grooms','/Game/MetaHumans'],True);P='/MetaHumanCharacter/Optional/Grooms/GroomAssets';allp=[p.split('.')[0] for p in eal.list_assets(P,True)];GL=unreal.GroomLibrary
for n in os.environ['WHO'].split():
    try:
        d=f'/Game/MetaHumans/MHC_{n}/Grooms';F=need(f'/Game/MetaHumans/MHC_{n}/Face/SKM_MHC_{n}_FaceMesh');o=f'{G}/Hair/{n}'
        for p in eal.list_assets(d,True):
            a=unreal.load_asset(p)
            if not isinstance(a,unreal.GroomAsset):continue
            nm=a.get_name();src=next((x for x in allp if x.endswith('/'+nm)),None)
            if not src:log(n,'no original for',nm);continue
            q=f'{o}/{nm}';g=need(q) if eal.does_asset_exist(q) else eal.duplicate_asset(src,q);mi=[x.split('.')[0] for x in eal.list_assets(f'/Game/MetaHumans/MHC_{n}',True) if '/MI_WI_' in x and nm in x and x.split('.')[0].endswith('_Hair')];mt=unreal.load_asset(mi[0]) if mi else unreal.load_asset('/Game/MetaHumans/Common/Materials/MI_Hair');L=[]
            for x in g.get_editor_property('hair_groups_materials'):x.set_editor_property('material',mt);L.append(x)
            g.set_editor_property('hair_groups_materials',L);eal.delete_asset(f'{o}/GB_{nm}') if eal.does_asset_exist(f'{o}/GB_{nm}') else None;b=GL.create_new_groom_binding_asset_with_path(f'{o}/GB_{nm}',g,F,100,need('/MetaHumanCharacter/Optional/Grooms/GroomMesh/SKM_Groom_Head_Legacy01'),0);log(n,nm,'binding',b is not None,'material',mt.get_name(),'curves',[x.get_editor_property('num_curves') for x in g.get_editor_property('hair_groups_info')])
        eal.save_directory(o,False,True)
    except Exception as e:log('FAILED',n,repr(e)[:300])
log('STRANDS OK')
