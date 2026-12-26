import unreal,os,glob,json
R=os.environ['OCT'];SA=R+'\\SourceArt';G='/Game/Octavia';mel=unreal.MaterialEditingLibrary;eal=unreal.EditorAssetLibrary;AT=unreal.AssetToolsHelpers.get_asset_tools()
LF=R+'\\Local\\Temp\\oct_'+os.environ.get('OCT_LOG','x')+'.txt'
def log(*a):
    with open(LF,'a',encoding='utf8') as f:f.write(' '.join(str(x) for x in a)+'\n')
def imp(files,dest,opt=None):
    T=[]
    for f in files:
        t=unreal.AssetImportTask();t.filename=f;t.destination_path=dest;t.automated=True;t.replace_existing=True;t.save=False
        if opt:t.options=opt() if callable(opt) else opt
        T.append(t)
    AT.import_asset_tasks(T);return [list(t.get_editor_property('imported_object_paths')) for t in T]
def save(p):eal.save_directory(p,only_if_is_dirty=True,recursive=True)
def need(p):
    a=unreal.load_asset(p)
    if a is None:raise Exception('OCT missing '+p)
    return a
