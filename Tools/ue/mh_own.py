"""Maren rev 5: the preset's face is left exactly as made. Only height and a slimmer waist are set, then her body is exported for tailoring."""
import unreal,os
R=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..');LOG=open(R+'/Local/Temp/oct_own.txt','w')
def log(*a):LOG.write(' '.join(map(str,a))+'\n');LOG.flush()
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);c=unreal.load_asset('/Game/Octavia/MH/MHC_Maren')
def step(n,f):
    try:f();log('ok',n)
    except Exception as e:log('FAILED',n,repr(e)[:400])
def body():
    B=[b for b in S.get_body_constraints(c)];T={'Height':167,'Waist':59,'Hip':90,'High Hip':76,'Chest':83,'Thigh':50}
    for b in B:
        if str(b.name) in T:b.is_active=True;b.target_measurement=T[str(b.name)]
    S.set_body_constraints(c,B);S.commit_body_state(c)
def body_out():
    p=unreal.MetaHumanGeometryExportParams();p.project_path='/Game/Octavia/MH/Geo';p.head_skeletal_mesh=False;p.body_skeletal_mesh=False;p.full_body_skeletal_mesh=True;p.overwrite_existing_assets=True;unreal.MetaHumanCharacterExportBlueprintLibrary.export_geometry(c,p)
    o=unreal.load_asset('/Game/Octavia/MH/Geo/MHC_Maren_FullBody');t=unreal.AssetExportTask();t.object=o;t.filename=R+'/SourceArt/Base/Maren_MHC_Maren_FullBody.fbx';t.automated=True;t.prompt=False;t.replace_identical=True;f=unreal.FbxExportOption();f.level_of_detail=False;f.collision=False;f.export_morph_targets=False;t.options=f;log('fbx',unreal.Exporter.run_asset_export_task(t))
for n,f in(('body',body),('body_out',body_out)):step(n,f)
unreal.EditorAssetLibrary.save_loaded_asset(c,False);log('OWN OK')
