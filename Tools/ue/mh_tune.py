"""Shape the open heroine from the neutral base (repeatable: always the same result)."""
import unreal,os,json
os.environ['OCT_LOG']='tune';D=os.path.dirname(os.path.abspath(__file__));LOG=open(D+'/../../../Local/Temp/oct_tune.txt','w')
def log(*a):LOG.write(' '.join(map(str,a))+'\n');LOG.flush()
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);c=unreal.load_asset('/Game/Octavia/MH/MHC_Maren');B={int(k):v for k,v in json.load(open(D+'/mh_base.json')).items()};O='/MetaHumanCharacter/Optional/Grooms/Bindings/'
FTI=os.environ.get('FTI','7');exec(open(D+'/mh_face.py').read())
def step(n,f):
    try:f();log('ok',n)
    except Exception as e:log('FAILED',n,repr(e)[:400])
def face():
    base=B[13][2];L=[v for v in S.get_face_landmarks(c)];ref=[k for k in(13,14,72,76,60)];oz=sum(L[k].z-B[k][2] for k in ref)/len(ref);oy=sum(L[k].y-B[k][1] for k in ref)/len(ref);log('offset',round(oz,2),round(oy,2));d={k:[1.,0.,0.] for k in B}
    for ids,x,y,z in MOVES:
        for i in ids:d[i][0]*=x;d[i][1]+=y;d[i][2]+=z
    k=[i for i in sorted(d) if d[i]!=[1.,0.,0.]];T={i:(B[i][0]*d[i][0],B[i][1]+d[i][1]+oy,B[i][2]+d[i][2]+oz) for i in k}
    for r in range(ITER):
        L=[v for v in S.get_face_landmarks(c)];e=[max(abs(T[i][0]-L[i].x),abs(T[i][1]-L[i].y),abs(T[i][2]-L[i].z)) for i in k];log('round',r,'worst',round(max(e),2),'mean',round(sum(e)/len(e),3))
        S.translate_face_landmarks(c,k,[unreal.Vector(GAIN*(T[i][0]-L[i].x),GAIN*(T[i][1]-L[i].y),GAIN*(T[i][2]-L[i].z)) for i in k])
    S.commit_face_state(c);L=[v for v in S.get_face_landmarks(c)];log('jaw x',round(L[1].x,2),round(L[28].x,2),'want',round(T[28][0],2),'chinside',round(L[43].x,2),'want',round(T[43][0],2))
def skin():
    s=unreal.MetaHumanCharacterSkinProperties()
    for k,v in SKIN.items():s.set_editor_property(k,v)
    s.show_top_underwear=True;f=unreal.MetaHumanCharacterFrecklesProperties()
    for k,v in FRECK.items():f.set_editor_property(k,v)
    f.mask=unreal.MetaHumanCharacterFrecklesMask.TYPE1;q=unreal.MetaHumanCharacterSkinSettings();q.skin=s;q.freckles=f
    a=unreal.MetaHumanCharacterAccentRegions()
    for r,(l,rd,sa) in ACC.items():x=unreal.MetaHumanCharacterAccentRegionProperties();x.lightness=l;x.redness=rd;x.saturation=sa;a.set_editor_property(r,x)
    q.accents=a;S.commit_skin_settings(c,q)
def eyes():
    e=unreal.MetaHumanCharacterEyesSettings()
    for side in('eye_left','eye_right'):
        x=e.get_editor_property(side);i=x.iris
        for k,v in EYE.items():i.set_editor_property(k,v)
        x.iris=i;e.set_editor_property(side,x)
    S.commit_eyes_settings(c,e)
def grooms():
    I=c.internal_collection.default_instance;log('inst api',[x for x in dir(I) if 'slot' in x]);log('sel',[str(x)[:200] for x in I.get_slot_selection_data()])
    for slot,(wi,par) in GROOMS.items():
        k=c.internal_collection.try_add_item_from_wardrobe_item(slot,unreal.load_asset(O+wi));I.set_single_slot_selection(slot,k)
        S.assemble_for_preview(character=c)
        P=[p for p in I.get_instance_parameters(item_path=unreal.MetaHumanPaletteItemPath(item_key=k))];log(slot,[str(p.name) for p in P][:40])
        for p in P:
            if str(p.name) in par:
                v=par[str(p.name)];p.set_float(value=v) if isinstance(v,float) else p.set_color(value=v)
def makeup():
    m=unreal.MetaHumanCharacterMakeupSettings();b=unreal.MetaHumanCharacterBlushMakeupProperties();b.color=unreal.LinearColor(.62,.16,.13,1);b.intensity=.16;b.roughness=.6;b.type=unreal.MetaHumanCharacterBlushMakeupType.HIGH_CURVE;l=unreal.MetaHumanCharacterLipsMakeupProperties();l.color=unreal.LinearColor(*LIP[0],1);l.opacity=LIP[1];l.roughness=.38;l.metalness=0.;l.type=unreal.MetaHumanCharacterLipsMakeupType.NATURAL if hasattr(unreal.MetaHumanCharacterLipsMakeupType,'NATURAL') else unreal.MetaHumanCharacterLipsMakeupType.HOLLYWOOD
    e=unreal.MetaHumanCharacterEyeMakeupProperties();T=[x for x in dir(unreal.MetaHumanCharacterEyeMakeupType) if x.isupper()];log('eye makeup',T);e.type=getattr(unreal.MetaHumanCharacterEyeMakeupType,LINER);e.opacity=LINE_OP;e.metalness=0.;e.primary_color=unreal.LinearColor(.06,.03,.02,1);e.secondary_color=unreal.LinearColor(.20,.10,.07,1);m.blush=b;m.lips=l;m.eyes=e;S.commit_makeup_settings(c,m)
def reset():
    n=len([v for v in S.get_face_model_coefficients(c)]);S.set_face_model_coefficients(c,[0.0]*n);S.commit_face_state(c);L=[v for v in S.get_face_landmarks(c)];log('reset',n,'jaw',round(L[28].x,2))
for f in(reset,face,skin,eyes,makeup,grooms):
    if f.__name__ in DO:step(f.__name__,f)
unreal.EditorAssetLibrary.save_loaded_asset(c,False);log('TUNE OK')
