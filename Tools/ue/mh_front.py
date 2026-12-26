"""Front view only: narrow the face. Depth (y) and height (z) targets stay where they are, so the profile is kept."""
import unreal,os
LOG=open(os.path.dirname(os.path.abspath(__file__))+'/../../../Local/Temp/oct_front.txt','w')
def log(*a):LOG.write(' '.join(map(str,a))+'\n');LOG.flush()
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem);c=unreal.load_asset('/Game/Octavia/MH/MHC_Maren')
W=[((1,28,2,29),.90),((21,55),.91),((43,63),.86),((3,30),.90),((41,58),.945),((23,66),.95),((69,73),.95),((38,39,54,56),.93),((0,27,42,61),.96),((71,75),.965),((45,67),.88),((70,74),.94),((40,57),.93),((32,48),.93),((31,47,9,16),.96),((19,33),.985),((18,22),1.0),((20,44,35,51,36,52,37,53),1.0),((24,77),.96),((10,26,25,78),.985)]
try:
    L0=[v for v in S.get_face_landmarks(c)];T={}
    for ids,x in W:
        for i in ids:T[i]=(L0[i].x*x,L0[i].y,L0[i].z)
    for i in(5,4,6,7,11,17,59,62,64,65,50):T[i]=(L0[i].x,L0[i].y,L0[i].z)
    k=sorted(T)
    for r in range(7):
        L=[v for v in S.get_face_landmarks(c)];e=[abs(T[i][0]-L[i].x) for i in k];log('round',r,'mean width miss',round(sum(e)/len(e),3));S.translate_face_landmarks(c,k,[unreal.Vector(T[i][0]-L[i].x,T[i][1]-L[i].y,T[i][2]-L[i].z) for i in k])
    S.commit_face_state(c);L=[v for v in S.get_face_landmarks(c)]
    for n,i in(('jaw',28),('jaw high',55),('chin',43),('cheek',41),('nose',45),('mouth',32),('eye outer',18)):log(n,round(abs(L0[i].x),2),'->',round(abs(L[i].x),2))
    log('profile moved mm: nose',round((L[64].y-L0[64].y)*10,1),'chin',round((L[62].y-L0[62].y)*10,1),'lips',round((L[5].y-L0[5].y)*10,1))
    unreal.EditorAssetLibrary.save_loaded_asset(c,False);log('FRONT OK')
except Exception as e:log('FAILED',repr(e)[:400])
