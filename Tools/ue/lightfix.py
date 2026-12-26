"""Finer bounce-light data for the merged town blocks: more Lumen cards and sharper distance fields."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
k,n=[int(x) for x in os.environ.get('OCT_PART','0/1').split('/')]
P=sorted(p.split('.')[0] for p in eal.list_assets(G+'/World') if '/SM_Town_' in p or p.split('.')[0].endswith(('SM_Landmarks','SM_Stonework','SM_Ground')))[k::n]
E=unreal.EditorStaticMeshLibrary if hasattr(unreal,'EditorStaticMeshLibrary') else None
for p in P:
    try:
        m=need(p);S=unreal.StaticMesh;ok=[]
        b=E.get_lod_build_settings(m,0) if E else None
        if b:
            for a,v in(('max_lumen_mesh_cards',48),('distance_field_resolution_scale',2.0)):
                try:b.set_editor_property(a,v);ok.append(a)
                except Exception as e:log(a,repr(e)[:80])
            E.set_lod_build_settings(m,0,b)
        eal.save_loaded_asset(m,False);log(p.split('/')[-1],ok)
    except Exception as e:log('FAILED',p,repr(e)[:200])
log('LIGHT OK',len(P))
