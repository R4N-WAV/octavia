"""Assemble rigged MetaHumans in the real editor (its texture baker needs a ticking window), save, then quit. WHO = names under /Game/Octavia/MH."""
import unreal,os,time
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..');LG=open(R+'/Local/Temp/oct_assemble.txt','w')
def log(*a):LG.write(time.strftime('%H:%M:%S ')+' '.join(map(str,a))+'\n');LG.flush()
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);Q=os.environ.get('WHO','MHC_Maren').split();st={'t':0.,'i':0,'w':12.}
def tick(dt):
    st['t']+=dt
    if st['t']<st['w']:return
    st['t']=0;st['w']=4.
    if st['i']>=len(Q):
        log('ALL DONE');unreal.unregister_slate_post_tick_callback(H);unreal.SystemLibrary.quit_editor();return
    n=Q[st['i']];st['i']+=1
    try:
        c=unreal.load_asset('/Game/Octavia/MH/'+n);S.try_add_object_to_edit(c);log(n,'can build',S.can_build_meta_human(c,True));b=unreal.MetaHumanCharacterEditorBuildParameters();b.pipeline_type=unreal.MetaHumanDefaultPipelineType.OPTIMIZED;b.pipeline_quality=unreal.MetaHumanQualityLevel.MEDIUM;b.absolute_build_path='/Game/MetaHumans';b.common_folder_path='/Game/MetaHumans/Common';b.enable_wardrobe_item_validation=False
        if n!='MHC_Maren':
            try:
                g=unreal.MetaHumanGeometryExportParams();g.project_path='/Game/Octavia/MH/Geo';g.head_skeletal_mesh=False;g.body_skeletal_mesh=False;g.full_body_skeletal_mesh=True;g.overwrite_existing_assets=True;unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(c,g);o=unreal.load_asset(f'/Game/Octavia/MH/Geo/{n}_FullBody');x=unreal.AssetExportTask();x.object=o;x.filename=R+'/SourceArt/Base/'+n[4:]+'_FullBody.fbx';x.automated=True;x.prompt=False;x.replace_identical=True;f=unreal.FbxExportOption();f.level_of_detail=False;f.collision=False;f.export_morph_targets=False;x.options=f;log(n,'body',unreal.Exporter.run_asset_export_task(x))
            except Exception as e:log(n,'export',repr(e)[:160])
        try:S.build_meta_human(c,b)
        except Exception as e:log(n,'warning kept',repr(e)[:120])
        log(n,'saved',unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False,True));unreal.EditorLoadingAndSavingUtils.save_dirty_packages(False,True);S.remove_object_to_edit(c);log(n,'assets',len(unreal.EditorAssetLibrary.list_assets('/Game/MetaHumans/'+n,True)));unreal.SystemLibrary.collect_garbage()
    except Exception as e:log('FAILED',n,repr(e)[:300])
H=unreal.register_slate_post_tick_callback(tick);log('start',Q)
