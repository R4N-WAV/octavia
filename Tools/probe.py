import unreal
def show(n):
    c=getattr(unreal,n,None);unreal.log('OCT '+n+' '+('MISSING' if c is None else ' '.join(m for m in dir(c) if not m.startswith('_'))[:1500]))
for n in('BlueprintToolset','BlueprintDslToolset','AnimBlueprintToolset','GeometryScript_MeshAssetFunctions','InterchangeManager','MaterialEditingLibrary','WidgetBlueprintLibrary'):show(n)
import inspect
for f in('write','read','schema'):
    d=getattr(getattr(unreal,'BlueprintDslToolset',None),f,None);unreal.log('OCT DOC %s %s'%(f,(d.__doc__ or '')[:700] if d else None))
unreal.log('OCT toolsets '+' '.join(x for x in dir(unreal) if 'Toolset' in x)[:1500])
