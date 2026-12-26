"""Runs Tools/art/world_town.py without Blender and keeps the geometry it would have exported, so checks look at the final shapes and not at the generator's own notes.
Blender is only used by the generator to write files, so a stand-in is enough. Nothing in SourceArt or Content is written.
use: import town_geometry as tg; G=tg.build()      G.parts[name] -> kit.Part, G.ns -> the generator's own variables, G.marks, G.out
     python Tools/check/town_geometry.py            builds and prints a summary"""
import os,sys,json,types,shutil,time,contextlib,io,runpy
sys.dont_write_bytecode=True
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));CACHE=os.path.join(ROOT,'.cache','town')
class Town:pass
def build(art=None,work=None):
    """art: folder holding the generator (default Tools/art). work: scratch folder, inside the project and ignored by git"""
    art=art or os.path.join(ROOT,'Tools','art');work=work or CACHE;w=os.path.join(work,'SourceArt','World');os.makedirs(w,exist_ok=True)
    for f in('town.npz','town.json'):shutil.copyfile(os.path.join(ROOT,'SourceArt','World',f),os.path.join(w,f))
    for m in('kit','windows','house_shapes','bpy'):sys.modules.pop(m,None)
    sys.modules['bpy']=types.ModuleType('bpy');sys.path.insert(0,art);old=os.environ.get('OCT_ART_ROOT');os.environ['OCT_ART_ROOT']=work;G=Town();G.parts={};buf=io.StringIO()
    try:
        import kit
        kit.to_mesh=lambda name,p,**k:G.parts.__setitem__(name,p) or name;kit.export=lambda *a,**k:None;kit.clear=lambda:None
        with contextlib.redirect_stdout(buf):G.ns=runpy.run_path(os.path.join(art,'world_town.py'))
    finally:
        sys.path.remove(art);sys.modules.pop('bpy',None)
        if old is None:os.environ.pop('OCT_ART_ROOT',None)
        else:os.environ['OCT_ART_ROOT']=old
    G.out=buf.getvalue();G.marks=json.load(open(os.path.join(w,'marks.json')));G.kit=kit;return G
if __name__=='__main__':
    t=time.time();G=build();print(G.out[-300:]);print({n:sum(p.n.values()) for n,p in G.parts.items()});print('%.1f s'%(time.time()-t))
