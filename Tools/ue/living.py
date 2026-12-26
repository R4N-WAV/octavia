"""Import people, animals, gestures, strand grooms and sound."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
SKEL='/Game/Characters/Mannequins/Meshes/SK_Mannequin'
def ui(skel=None,anim=False,mesh=True):
    o=unreal.FbxImportUI();o.automated_import_should_detect_type=False;o.import_materials=False;o.import_textures=False;o.import_as_skeletal=True;o.import_mesh=mesh;o.import_animations=anim;o.create_physics_asset=False;o.mesh_type_to_import=unreal.FBXImportType.FBXIT_SKELETAL_MESH if mesh else unreal.FBXImportType.FBXIT_ANIMATION
    if skel:o.skeleton=need(skel)
    d=o.skeletal_mesh_import_data
    for k,v in dict(vertex_color_import_option=unreal.VertexColorImportOption.REPLACE,normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS,update_skeleton_reference_pose=False,use_t0_as_ref_pose=False,preserve_smoothing_groups=False).items():d.set_editor_property(k,v)
    if anim:o.anim_sequence_import_data.set_editor_property('animation_length',unreal.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
    return o
def dress(m,who,mp):
    S=m.get_editor_property('materials');L=[]
    for s in S:
        k=str(s.get_editor_property('material_slot_name')).replace('MC_','').split('.')[0];s.set_editor_property('material_interface',need(mp(k)));L.append(s)
    m.set_editor_property('materials',L);eal.save_loaded_asset(m);b=m.get_bounds();e=b.box_extent;log(who,'cm',*[int(x*2) for x in(e.x,e.y,e.z)],'slots',len(L))
def people():
    for f in sorted(glob.glob(SA+'\\People\\SK_*.fbx')):
        n=os.path.basename(f)[3:-4];imp([f],G+'/People',ui(SKEL));m=need(f'{G}/People/SK_{n}')
        def mp(k,n=n):
            
            q={'hair':'haircap'}.get(k,k)
            for i in(f'{G}/Mat/I/MI_{n}_{k}',f'{G}/Mat/MC_{q}'):
                if eal.does_asset_exist(i):return i
            log('  no material for',n,k,'- cloth used');return G+'/Mat/MC_cloth'
        dress(m,n,mp)
def animals():
    for f in sorted(glob.glob(SA+'\\Animals\\SK_*.fbx')):
        n=os.path.basename(f)[3:-4];d=f'{G}/Animals/{n}';imp([f],d,ui());m=need(f'{d}/SK_{n}');dress(m,n,lambda k:next((x for x in(G+'/Mat/'+({'fur':f'I/MI_{n}_fur','eye':'MC_beasteye'}.get(k,'MC_'+k)),f'{G}/Mat/MC_{k}') if eal.does_asset_exist(x)),G+'/Mat/MC_fur'));sk=m.get_editor_property('skeleton').get_path_name()
        A=sorted(glob.glob(SA+f'\\Animals\\AN_{n}_*.fbx'))
        for a in A:imp([a],d,ui(sk,True,False))
        save(d);log('  anims',[x.split('/')[-1].split('.')[0] for x in eal.list_assets(d) if '/AN_' in x])
def gestures():
    fs=sorted(glob.glob(SA+'\\Gestures\\*.fbx'))
    for f in fs:imp([f],G+'/Gestures',ui(SKEL,True,False));a=need(G+'/Gestures/'+os.path.basename(f)[:-4]);log(a.get_name(),round(a.get_editor_property('sequence_length'),2) if hasattr(a,'sequence_length') else a.get_play_length());eal.save_loaded_asset(a)
def sounds():
    fs=glob.glob(SA+'\\Audio\\*.wav');imp(fs,G+'/Audio')
    for f in fs:
        n=os.path.splitext(os.path.basename(f))[0];s=need(f'{G}/Audio/{n}');s.set_editor_property('looping',n.endswith('_L') or n.startswith('Music'));eal.save_loaded_asset(s)
    log('sounds',len(fs))
def grooms():
    for f in sorted(glob.glob(SA+'\\Groom\\*.abc')):
        n=os.path.basename(f)[3:-4];an=n in('Cat','Deer','Rabbit','Dog')
        if an:continue   # no fur until the animal models are approved
        o=unreal.GroomImportOptions();c=o.get_editor_property('conversion_settings');c.set_editor_property('rotation',unreal.Vector(*ROT));c.set_editor_property('scale',unreal.Vector(*SCL));o.set_editor_property('conversion_settings',c);imp([f],G+'/Groom',o);g=need(f'{G}/Groom/GR_{n}')
        try:gm=g.get_editor_property('hair_groups_materials')
        except Exception:gm=[]
        L=[]
        for x in gm:x.set_editor_property('material',need(f'{G}/Mat/I/MI_{n}_strand'));L.append(x)
        g.set_editor_property('hair_groups_materials',L);eal.save_loaded_asset(g);m=need(f'{G}/Animals/{n}/SK_{n}' if an else f'{G}/People/SK_{n}');b=GL.create_new_groom_binding_asset_with_path(f'{G}/Groom/GB_{n}',g,m,100,None,0);eal.save_directory(G+'/Groom',False,True);bb=g.get_editor_property('hair_groups_info')
        log(n,'groups',len(gm),'binding',b is not None,'bounds',str(g.get_editor_property('hair_groups_info')[0].get_editor_property('num_curves')) if g.get_editor_property('hair_groups_info') else '?')
GL=getattr(unreal,'GroomLibrary',None) or getattr(unreal,'GroomBlueprintLibrary',None);log('groom library',GL)
ROT=[float(x) for x in os.environ.get('GROT','90,0,0').split(',')];SCL=[float(x) for x in os.environ.get('GSCL','1,-1,1').split(',')]
for f in os.environ.get('OCT_STEP','people animals gestures sounds').split():
    try:globals()[f]()
    except Exception as e:log('STEP FAILED',f,e)
log('LIVING OK')
