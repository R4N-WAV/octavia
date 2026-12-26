"""Import static meshes: Nanite on, materials by slot name, no auto collision except the hidden collision shell and the ground."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
def opt(nan):
    o=unreal.FbxImportUI();o.import_mesh=True;o.import_as_skeletal=False;o.import_animations=False;o.import_materials=False;o.import_textures=False;o.mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH;o.automated_import_should_detect_type=False;d=o.static_mesh_import_data
    for k,v in dict(combine_meshes=True,vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,build_nanite=nan,generate_lightmap_u_vs=False,auto_generate_collision=False,remove_degenerates=False,build_reversed_index_buffer=False).items():
        try:d.set_editor_property(k,v)
        except Exception as e:log('opt',k,e)
    return o
NO_NANITE=('SM_HeartCore','SM_HeartAura','SM_Mote','SM_Water','SM_Collision','SM_Grass_A','SM_Grass_B','SM_Grass_C','SM_Reeds','SM_Bunting')
OV={('SM_HeartRoots','bark'):'M_heartroot',('SM_HeartCore','lamp'):'M_heartcore',('SM_HeartAura','lamp'):'M_heartaura',('SM_Mote','lamp'):'M_mote',('SM_Water','path'):'M_water',('SM_Bunting','cloth'):'M_flag',**{(f'SM_{g}','leaf'):'M_grass' for g in('Grass_A','Grass_B','Grass_C','Reeds')}}
def go(fs,dest):
    for f in fs:
        n=os.path.splitext(os.path.basename(f))[0];imp([f],dest,opt(n not in NO_NANITE));m=need(f'{dest}/{n}');S=m.get_editor_property('static_materials');used=[]
        for i,s in enumerate(S):
            k=str(s.get_editor_property('material_slot_name')).replace('M_','').split('.')[0];mt=OV.get((n,k),'M_'+k);used.append(mt);m.set_material(i,need(G+'/Mat/'+mt))
        if n not in NO_NANITE:
            q=m.get_editor_property('nanite_settings');q.set_editor_property('enabled',True);q.set_editor_property('position_precision',-1 if 'Town' not in n else 1)
            if any(x in n for x in('Tree','Conifer','Bush','Ivy')):
                for k,v in(('preserve_area',True),('shape_preservation',getattr(unreal,'NaniteShapePreservation',None) and unreal.NaniteShapePreservation.PRESERVE_AREA)):
                    try:q.set_editor_property(k,v);break
                    except Exception:pass
            m.set_editor_property('nanite_settings',q)
        b=m.get_editor_property('body_setup')
        if n in('SM_Collision','SM_Ground','SM_Stonework','SM_FarLand','SM_Landmarks') and b:b.set_editor_property('collision_trace_flag',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        bx=m.get_bounding_box();e=bx.max-bx.min;eal.save_loaded_asset(m);log(n,'size cm',int(e.x),int(e.y),int(e.z),'nanite',m.get_editor_property('nanite_settings').get_editor_property('enabled'),used)
w=os.environ.get('OCT_SET','props')
P=sorted(glob.glob(SA+'\\World\\'+('props' if w.startswith('props') else 'fbx')+'\\*.fbx'));k,n=[int(x) for x in os.environ.get('OCT_PART','0/1').split('/')];go(P[k::n],G+'/World');log('MESHES OK',w,k,n)
