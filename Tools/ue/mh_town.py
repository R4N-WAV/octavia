"""Head-less: turn Epic presets into rigged townsfolk and export their bodies for tailoring. WHO='Preset:Trade ...'"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);t0=time.time()
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/MetaHumanCharacter/Optional'],True)
for w in os.environ['WHO'].split():
    pr,n=w.split(':');p=f'{G}/MH/MHC_{n}'
    try:
        c=need(p) if eal.does_asset_exist(p) else eal.duplicate_asset('/MetaHumanCharacter/Optional/Presets/'+pr,p);S.try_add_object_to_edit(c)
        if not S.can_build_meta_human(c,False):
            q=unreal.MetaHumanCharacterAutoRiggingRequestParams();q.blocking=True;q.report_progress=False;q.rig_type=unreal.MetaHumanRigType.JOINTS_ONLY;S.request_auto_rigging(c,q);q=unreal.MetaHumanCharacterTextureRequestParams();q.blocking=True;q.report_progress=False;S.request_texture_sources(c,q);eal.save_loaded_asset(c,False)
        log(int(time.time()-t0),pr,'->',n,'ready',S.can_build_meta_human(c,False));S.remove_object_to_edit(c)
    except Exception as e:log(int(time.time()-t0),'FAILED',w,repr(e)[:250])
log('TOWN OK')
