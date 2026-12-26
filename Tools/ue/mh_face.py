DO='reset face skin eyes makeup'.split();ITER=4;GAIN=1.0
MOVES=[((1,28,2,29),.74,0,.25),((21,55),.84,0,.05),((43,63),.62,0,.35),((3,30),.72,.05,.35),((62,),1,.12,.35),((41,58),.955,.05,.10),((23,66),.90,.10,.10),((38,39,54,56),.93,0,0),
((45,67),.74,0,.04),((64,),1,-.25,.16),((70,74),.93,0,0),((40,57),.93,0,0),
((32,48),.88,.02,.05),((31,47),.92,.06,.03),((4,),1,.08,0),
((18,22),1.05,.02,.22),((35,51),1.03,.02,.14),((20,44),1.01,.02,.10),
((24,77),1.0,-.02,-.22),((10,26),1.02,-.02,-.16),((25,78),1.05,0,.02)]
SKIN=dict(u=.16,v=.36,body_texture_index=1,face_texture_index=7,roughness=.96)
FRECK=dict(density=.30,strength=.20,saturation=.6,tone_shift=.35)
ACC=dict(cheeks=(.50,.60,.55),lips=(.45,.56,.52),nose=(.5,.54,.5),under_eye=(.80,.48,.42))
EYE=dict(pattern=unreal.MetaHumanCharacterEyesIrisPattern.IRIS006,primary_color_u=.60,primary_color_v=.30,secondary_color_u=.35,secondary_color_v=.40)
LIP=((.36,.13,.10),.18);LINER='SOFT_SMOKEY';LINE_OP=.45
GROOMS={}
