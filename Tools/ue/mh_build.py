"""Runs inside the open editor: waits for the rig, fetches skin textures, assembles Maren for the game. One step per tick, so the window stays usable."""
import unreal,os,time
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..');LG=open(R+'/Local/Temp/oct_build.txt','w')
def log(*a):LG.write(time.strftime('%H:%M:%S ')+' '.join(map(str,a))+'\n');LG.flush()
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);c=unreal.load_asset('/Game/Octavia/MH/MHC_Maren');st={'s':0,'t':0.,'n':0}
def ask(n,*a):
    f=getattr(S,n,None) or getattr(c,n,None);return f(*a) if f else None
def tick(dt):
    st['t']+=dt
    if st['t']<2:return
    st['t']=0;st['n']+=1
    try:
        if st['s']==0:
            p=unreal.MetaHumanCharacterTextureRequestParams();p.blocking=False;p.report_progress=True;S.request_texture_sources(c,p);log('textures requested');st['s']=1
        elif st['s']==1:
            ok=S.can_build_meta_human(c,False)
            if st['n']%10==1:log('can build',ok)
            if ok:
                p=unreal.MetaHumanCharacterEditorBuildParameters();p.pipeline_type=unreal.MetaHumanDefaultPipelineType.OPTIMIZED;p.pipeline_quality=unreal.MetaHumanQualityLevel.MEDIUM;p.absolute_build_path='/Game/MetaHumans';p.common_folder_path='/Game/MetaHumans/Common';p.enable_wardrobe_item_validation=False;st['s']=2;log('assembling');S.build_meta_human(c,p);unreal.EditorAssetLibrary.save_directory('/Game/MetaHumans',False,True);unreal.EditorAssetLibrary.save_loaded_asset(c,False);log('files',len(unreal.EditorAssetLibrary.list_assets('/Game/MetaHumans',True)));log('BUILD OK');unreal.unregister_slate_post_tick_callback(H)
    except Exception as e:log('FAILED',st['s'],repr(e)[:500]);unreal.unregister_slate_post_tick_callback(H)
H=unreal.register_slate_post_tick_callback(tick);log('watching',[x for x in dir(S) if 'rig' in x.lower() or 'textur' in x.lower()][:30])
