"""Runs Tools/art/world_town.py without Blender and keeps the geometry it would have exported, so checks look at the final shapes and not at the generator's own notes.
Blender is only used by the generator to write files, so a stand-in is enough. Nothing in SourceArt or Content is written.
use: import town_geometry as tg; G=tg.load()       G.parts[name].v / .f / .c by material, G.cn -> owner of each collision block, G.marks, G.out
     load() keeps the result in .cache/town and rebuilds only when the generator or the map changes (about 35 s, otherwise 2 s)
     python Tools/check/town_geometry.py            builds and prints a summary"""
import os,sys,json,types,shutil,time,contextlib,io,runpy,hashlib,pickle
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
class Shape:pass
def load(art=None,work=None,fresh=False):
    """build(), kept on disk under a hash of everything that decides the result"""
    a=art or os.path.join(ROOT,'Tools','art');w=work or CACHE;h=hashlib.sha256()
    for f in[os.path.join(a,n) for n in('world_town.py','house_shapes.py','kit.py','windows.py')]+[os.path.join(ROOT,'SourceArt','World',n) for n in('town.npz','town.json')]+[os.path.abspath(__file__)]:h.update(open(f,'rb').read() if os.path.exists(f) else b'-')
    p=os.path.join(w,'geometry_'+h.hexdigest()[:16]+'.pickle')
    if os.path.exists(p) and not fresh:d=pickle.load(open(p,'rb'))
    else:
        import numpy as np
        G=build(art,work);d=dict(marks=G.marks,out=G.out,cn=list(G.ns.get('CN',[])),parts={n:{k:{m:[np.concatenate(getattr(q,k)[m])] for m in q.v if q.v[m]} for k in 'vfc'} for n,q in G.parts.items()})
        for f in os.listdir(w):
            if f.startswith('geometry_'):os.remove(os.path.join(w,f))
        with open(p+'.part','wb') as f:pickle.dump(d,f,5)
        os.replace(p+'.part',p)
    G=Town();G.marks,G.out,G.cn=d['marks'],d['out'],d['cn'];G.parts={}
    for n,q in d['parts'].items():S=Shape();S.v,S.f,S.c=q['v'],q['f'],q['c'];G.parts[n]=S
    return G
if __name__=='__main__':
    t=time.time();G=load();print(G.out[-300:]);print({n:sum(len(a) for m in p.v.values() for a in m) for n,p in G.parts.items()});print('%.1f s'%(time.time()-t))
