import unreal,os
c=unreal.load_asset('/Game/Octavia/MH/MHC_Maren');S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
if S.is_object_added_for_editing(c):S.remove_object_to_edit(c)
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([c])
os.environ['MHSTEP2']='body';d=os.path.dirname(os.path.abspath(__file__));exec(compile(open(d+'/mh_again.py').read(),d+'/mh_again.py','exec'),{'__file__':d+'/mh_again.py','__name__':'a'})
