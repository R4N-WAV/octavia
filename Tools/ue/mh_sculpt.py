"""Shape Maren from the average MetaHuman. Local only."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('OCT_LOG','sculpt')
from oct import *
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);C='/MetaHumanCharacter/Optional';p=G+'/MH/MHC_Maren';c=need(p)
def step(n,f):
    try:f();log('ok',n)
    except Exception as e:log('FAILED',n,repr(e)[:300])
own=not S.is_object_added_for_editing(c)
if own:S.try_add_object_to_edit(c)
def body():
    B=[x for x in S.get_body_constraints(c)];T={'Height':168,'Masculine/Feminine':1.0,'Fat':-.5,'Muscularity':-.3,'Waist':64}
    for b in B:
        if str(b.name) in T:b.is_active=True;b.target_measurement=T[str(b.name)]
    S.set_body_constraints(c,B);S.commit_body_state(c);log({str(b.name):round(b.target_measurement,1) for b in S.get_body_constraints(c) if str(b.name) in('Height','Waist','Hip','Chest','Masculine/Feminine')})
def face():
    L=S.get_face_landmarks(c);d={}
    def mv(ids,x=1.,y=0.,z=0.):
        for i in ids:d[i]=(L[i].x*(x-1),y,z)
    mv((1,28,2,29),.90);mv((21,55),.93);mv((43,63),.86,0,.12);mv((3,30),.90,0,.12);mv((62,),1,0,.18);mv((41,58),.975);mv((23,66),1,.12,.05)
    mv((64,),1,-.28,.14);mv((45,67),.84);mv((65,),1,-.1,.08);mv((6,),1,-.05)
    mv((20,44),1.01,.02,.17);mv((35,51),1.02,.02,.13);mv((36,52),1.,.02,.15);mv((37,53),1,.02,-.07);mv((18,22),1.03,0,.08);mv((10,26),1,-.08,.16);mv((24,77),1.04,-.1,.08);mv((25,78),1,-.08,.14)
    mv((31,47),1,.10,.07);mv((5,),1,.08,.05);mv((4,),1,.14,-.05);mv((9,16),1,.12,-.05);mv((32,48),.97,.02,.04)
    k=sorted(d);S.translate_face_landmarks(c,k,[unreal.Vector(*d[i]) for i in k]);S.commit_face_state(c)
def skin():
    s=unreal.MetaHumanCharacterSkinProperties();s.u=.32;s.v=.36;s.body_texture_index=1;s.face_texture_index=int(os.environ.get('FT','3'));s.roughness=1.0;s.show_top_underwear=True
    f=unreal.MetaHumanCharacterFrecklesProperties();f.density=.28;f.strength=.32;f.saturation=.6;f.tone_shift=.3;f.mask=unreal.MetaHumanCharacterFrecklesMask.TYPE1
    q=unreal.MetaHumanCharacterSkinSettings();q.skin=s;q.freckles=f;c.preview_material_type=unreal.MetaHumanCharacterSkinPreviewMaterial.EDITABLE;S.commit_skin_settings(c,q)
def eyes():
    e=unreal.MetaHumanCharacterEyesSettings()
    for side in('eye_left','eye_right'):
        x=e.get_editor_property(side);i=x.iris;i.pattern=unreal.MetaHumanCharacterEyesIrisPattern.IRIS004;i.primary_color_u=.62;i.primary_color_v=.35;i.secondary_color_u=.35;i.secondary_color_v=.45;x.iris=i;e.set_editor_property(side,x)
    S.commit_eyes_settings(c,e)
def groom(slot,wi,**par):
    k=c.internal_collection.try_add_item_from_wardrobe_item(slot,need(f'{C}/Grooms/Bindings/{wi}'));c.internal_collection.default_instance.try_add_slot_selection(unreal.MetaHumanPipelineSlotSelection(slot_name=slot,selected_item=k));return k
def grooms():
    K=[groom('Hair','Hair/WI_Hair_S_UpdoBraids'),groom('Eyebrows','Eyebrows/WI_Eyebrows_M_Natural'),groom('Eyelashes','Eyelashes/WI_Eyelashes_L_SlightCurl'),groom('Peachfuzz','Peachfuzz/'+[x.split('/')[-1].split('.')[0] for x in eal.list_assets(C+'/Grooms/Bindings/Peachfuzz') if 'WI_' in x][0])]
    S.assemble_for_preview(character=c)
    for k,(m,r) in zip(K,((.52,.42),(.60,.35),(.9,.1),(.3,.2))):
        for q in c.internal_collection.default_instance.get_instance_parameters(item_path=unreal.MetaHumanPaletteItemPath(item_key=k)):
            if str(q.name)=='Melanin':q.set_float(value=m)
            elif str(q.name)=='Redness':q.set_float(value=r)
def dress():
    k=c.internal_collection.try_add_item_from_wardrobe_item('Outfits',need(C+'/Clothing/WI_DefaultGarment'));c.internal_collection.default_instance.try_add_slot_selection(unreal.MetaHumanPipelineSlotSelection(slot_name='Outfits',selected_item=k));S.assemble_for_preview(character=c)
for n,f in(('body',body),('face',face),('skin',skin),('eyes',eyes),('grooms',grooms),('dress',dress)):
    if n in os.environ.get('MHSTEP','body face skin eyes grooms').split():step(n,f)
if own and not os.environ.get('KEEP'):S.remove_object_to_edit(c)
eal.save_loaded_asset(c,False);log('SCULPT OK')
