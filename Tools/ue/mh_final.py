"""Head-less: new hair, rig, skin textures, assembly for the game. Saves after each stage so a failure never costs the previous one."""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);c=need(G+'/MH/MHC_Maren');C='/MetaHumanCharacter/Optional/Grooms/Bindings/';t0=time.time();L=lambda *a:log(int(time.time()-t0),'s',*a)
L('edit',S.try_add_object_to_edit(c))
try:
    I=c.internal_collection.default_instance
    for slot,w in(('Hair',os.environ.get('HAIR','Hair/WI_Hair_L_Straight')),):
        k=c.internal_collection.try_add_item_from_wardrobe_item(slot,need(C+w));I.set_single_slot_selection(slot,k)
    eal.save_loaded_asset(c,False);L('hair set')
    if not S.can_build_meta_human(c,False):
        p=unreal.MetaHumanCharacterAutoRiggingRequestParams();p.blocking=True;p.report_progress=False;p.rig_type=unreal.MetaHumanRigType.JOINTS_ONLY;S.request_auto_rigging(c,p);eal.save_loaded_asset(c,False);L('rig returned')
        q=unreal.MetaHumanCharacterTextureRequestParams();q.blocking=True;q.report_progress=False;S.request_texture_sources(c,q);eal.save_loaded_asset(c,False);L('textures returned')
    ok=S.can_build_meta_human(c,True);L('can build',ok)
    if ok:
        b=unreal.MetaHumanCharacterEditorBuildParameters();b.pipeline_type=unreal.MetaHumanDefaultPipelineType.OPTIMIZED;b.pipeline_quality=unreal.MetaHumanQualityLevel.MEDIUM;b.absolute_build_path='/Game/MetaHumans';b.common_folder_path='/Game/MetaHumans/Common';b.enable_wardrobe_item_validation=False;S.build_meta_human(c,b);L('built');eal.save_directory('/Game/MetaHumans',False,True);A=eal.list_assets('/Game/MetaHumans',True);L('assets',len(A),[a.split('/')[-1].split('.')[0] for a in A if 'BP_' in a or 'SKM_' in a]);L('BUILD OK')
except Exception as e:L('FAILED',repr(e)[:400])
finally:S.remove_object_to_edit(c)
