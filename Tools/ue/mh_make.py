"""Create the heroine's MetaHuman (original design, adult, 19). Everything here is local; nothing is sent anywhere."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);D=G+'/MH';n='MHC_Maren';p=f'{D}/{n}'
c=need(p) if eal.does_asset_exist(p) else AT.create_asset(n,D,unreal.MetaHumanCharacter,unreal.MetaHumanCharacterFactoryNew())
log('made',c,'edit',S.try_add_object_to_edit(c))
try:
    B=S.get_body_constraints(c)
    for b in B:log('body',b.name,'target',round(b.target_measurement,1),'range',round(b.min_measurement,1),round(b.max_measurement,1),b.is_active)
    L=S.get_face_landmarks(c);log('landmarks',len(L))
    for i,v in enumerate(L):log('lm',i,round(v.x,2),round(v.y,2),round(v.z,2))
    log('coeffs',len(S.get_face_model_coefficients(c)))
    for t in('MetaHumanCharacterEyesIrisPattern','MetaHumanCharacterFrecklesMask','MetaHumanCharacterEyelashesType'):
        e=getattr(unreal,t,None);log(t,[x for x in dir(e) if x.isupper()] if e else None)
    log('collection slots',[str(x) for x in c.internal_collection.get_editor_property('default_instance').get_slot_selection_data()] if hasattr(c.internal_collection.default_instance,'get_slot_selection_data') else [x for x in dir(c.internal_collection.default_instance) if not x.startswith('_')])
finally:
    S.remove_object_to_edit(c);eal.save_loaded_asset(c)
log('MH OK')
