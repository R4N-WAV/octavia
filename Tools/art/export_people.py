"""Export Epic's Quinn/Manny bodies, their skeleton pose and the MetaHuman template face to FBX so original clothing can be fitted in Blender."""
import unreal,os
OUT=os.environ['OCT']+'\\SourceArt\\Base';os.makedirs(OUT,exist_ok=True)
def ex(path,name):
    a=unreal.load_asset(path)
    if not a:unreal.log_error('OCT missing '+path);return
    t=unreal.AssetExportTask();t.object=a;t.filename=OUT+'\\'+name;t.automated=True;t.prompt=False;t.replace_identical=True
    o=unreal.FbxExportOption();o.collision=False;o.level_of_detail=False;o.export_morph_targets=False;t.options=o
    unreal.log('OCT export %s %s'%(name,unreal.Exporter.run_asset_export_task(t)))
for p,n in(('/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple','Quinn.fbx'),('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple','Manny.fbx'),('/MetaHumanCharacter/Face/SKM_Face','Face.fbx'),('/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle','Idle.fbx')):ex(p,n)
