import unreal,os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mh_sculpt.py'),encoding='utf8').read(),'mh_sculpt.py','exec'),{'__file__':os.path.abspath(__file__),'__name__':'sculpt'})
unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([unreal.load_asset('/Game/Octavia/MH/MHC_Maren')])
