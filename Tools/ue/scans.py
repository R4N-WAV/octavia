"""Bring the CC0 scans in as Nanite meshes and write their sizes for the room builder."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
D={};S=SA+'\\PolyHaven\\models';J=R+'\\Repo\\Content\\Data\\scans.json'
for n in sorted(os.listdir(S)):
    d=G+'/Scan/'+n
    try:
        if not eal.does_directory_exist(d) or not eal.list_assets(d):
            t=unreal.AssetImportTask();t.filename=f'{S}\\{n}\\{n}.gltf';t.destination_path=d;t.automated=True;t.replace_existing=True;t.save=False;AT.import_asset_tasks([t])
        ms=[]
        for p in eal.list_assets(d,True):
            a=unreal.load_asset(p)
            if isinstance(a,unreal.StaticMesh):
                q=a.get_editor_property('nanite_settings');q.set_editor_property('enabled',True);a.set_editor_property('nanite_settings',q);b=a.get_bounding_box();ms.append(dict(p=p.split('.')[0],lo=[round(b.min.x,1),round(b.min.y,1),round(b.min.z,1)],hi=[round(b.max.x,1),round(b.max.y,1),round(b.max.z,1)]))
        eal.save_directory(d,False,True);D[n]=ms;log(n,len(ms),[[round(h-l) for l,h in zip(m['lo'],m['hi'])] for m in ms][:3])
    except Exception as e:log('FAILED',n,repr(e)[:200])
json.dump(D,open(J,'w'));log('SCANS OK',len(D))
