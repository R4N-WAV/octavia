"""Textures and every material in Octavia, built node by node. Colours follow palette A as proposed, chosen under the user's delegation."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
ET=unreal
def textures():
    fs=glob.glob(SA+'\\Textures\\*.png')+glob.glob(SA+'\\Animals\\T_*.png');imp(fs,G+'/Tex')
    for f in fs:
        n=os.path.splitext(os.path.basename(f))[0];t=need(f'{G}/Tex/{n}')
        if n.endswith('_N'):t.set_editor_property('compression_settings',ET.TextureCompressionSettings.TC_NORMALMAP);t.set_editor_property('srgb',False)
        elif n[-2:] in('_R','_M') or n.endswith('_Fur'):t.set_editor_property('compression_settings',ET.TextureCompressionSettings.TC_MASKS);t.set_editor_property('srgb',False)
        if n=='T_Veins_M':t.set_editor_property('address_x',ET.TextureAddress.TA_CLAMP);t.set_editor_property('address_y',ET.TextureAddress.TA_CLAMP)
        eal.save_loaded_asset(t)
    log('textures',len(fs))
ONLY=None
class M:
    def __init__(s,n,**k):
        if ONLY and n!=ONLY and n.startswith('M_'):n='M_scrap'
        p=G+'/Mat/'+n
        if eal.does_asset_exist(p):s.m=need(p);mel.delete_all_material_expressions(s.m)
        else:s.m=AT.create_asset(n,G+'/Mat',ET.Material,ET.MaterialFactoryNew())
        s.y=0
        for a,b in k.items():s.m.set_editor_property(a,b)
    def e(s,c,x=-900,**k):
        n=mel.create_material_expression(s.m,getattr(ET,'MaterialExpression'+c),x,s.y);s.y+=140
        for a,b in k.items():n.set_editor_property(a,b)
        return n
    def tex(s,t,uv=None,kind='C'):
        st={'C':ET.MaterialSamplerType.SAMPLERTYPE_COLOR,'N':ET.MaterialSamplerType.SAMPLERTYPE_NORMAL,'R':ET.MaterialSamplerType.SAMPLERTYPE_MASKS}[kind];n=s.e('TextureSampleParameter2D',-1100,texture=need(f'{G}/Tex/{t}'),parameter_name=t.replace('T_','')+('' if kind else ''),sampler_type=st,sampler_source=ET.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
        if uv:s.l(uv,n,'UVs')
        return n
    def l(s,a,b,i):
        o=''
        if isinstance(a,tuple):a,o=a
        if not mel.connect_material_expressions(a,o,b,i):raise Exception(f'link {a.get_name()}.{o} -> {b.get_name()}.{i}')
    def hl(s,code,out=3,**ins):
        n=s.e('Custom',-450,code=code,output_type={1:ET.CustomMaterialOutputType.CMOT_FLOAT1,2:ET.CustomMaterialOutputType.CMOT_FLOAT2,3:ET.CustomMaterialOutputType.CMOT_FLOAT3,4:ET.CustomMaterialOutputType.CMOT_FLOAT4}[out]);I=[]
        for k in ins:c=ET.CustomInput();c.set_editor_property('input_name',k);I.append(c)
        n.set_editor_property('inputs',I)
        for k,v in ins.items():s.l(v,n,k)
        return n
    def out(s,**k):
        for a,b in k.items():
            o=''
            if isinstance(b,tuple):b,o=b
            if not mel.connect_material_property(b,o,getattr(ET.MaterialProperty,'MP_'+a)):raise Exception('out '+a)
    def sc(s,n,v):return s.e('ScalarParameter',-1100,parameter_name=n,default_value=v)
    def vc(s,n,c):return s.e('VectorParameter',-1100,parameter_name=n,default_value=ET.LinearColor(*c,1))
    def mpc(s,n):return s.e('CollectionParameter',-1100,collection=need(G+'/Mat/MPC_Oct'),parameter_name=n)
    def done(s,*use):
        for u in use:s.m.set_editor_property('used_with_'+u,True)
        mel.recompile_material(s.m);eal.save_loaded_asset(s.m);log('material',s.m.get_name())
SM=('nanite','instanced_static_meshes','static_lighting');SK=('skeletal_mesh',)
WN='float2 h=P.xy*.01; float m=sin(h.x*.31+1.7*sin(h.y*.23))*sin(h.y*.37+1.3*sin(h.x*.19)); m=m*.5+.5;'
def collection():
    p=G+'/Mat/MPC_Oct';c=need(p) if eal.does_asset_exist(p) else AT.create_asset('MPC_Oct',G+'/Mat',ET.MaterialParameterCollection,ET.MaterialParameterCollectionFactoryNew());L=[]
    for n,v in(('Beat',0),('Awake',0),('Wind',1),('Lamps',1),('WaveR',-10),('VoidR',-1000),('VoidOn',0),('VoidZ',900000),('Under',0),('Wet',0)):q=ET.CollectionScalarParameter();q.set_editor_property('parameter_name',n);q.set_editor_property('default_value',float(v));L.append(q)
    c.set_editor_property('scalar_parameters',L);eal.save_loaded_asset(c)
def surf(n,t,tints,extra='',rough='R.g',spec=.4,nstr=1.,uvs=1.):
    m=M('M_'+n);uv=m.e('TextureCoordinate',-1400,u_tiling=uvs,v_tiling=uvs);C,N,R_=m.tex(f'T_{t}_C',uv),m.tex(f'T_{t}_N',uv,'N'),m.tex(f'T_{t}_R',uv,'R');V,P,NW=m.e('VertexColor'),m.e('WorldPosition'),m.e('VertexNormalWS');a,b,c=['float3(%.3f,%.3f,%.3f)'%x for x in tints]
    col=m.hl(WN+f'float g=V.g; float3 t=g<.5?lerp({b},{a},g*2):lerp({a},{c},g*2-1); float3 o=C*t*(.80+.40*V.r)*(.88+.24*m); float z=V.b*12; o*=lerp(.62,1,saturate(z*.55+.25*m)); {extra} return saturate(o);',3,C=(C,'RGB'),V=(V,''),P=P,N=NW,R=(R_,'RGB'))
    r=m.hl(f'float r={rough}; return clamp(r+ (V.r-.5)*.10,.12,1);',1,R=(R_,'RGB'),V=(V,''));nn=m.hl(f'return normalize(float3(N.xy*{nstr},N.z));',3,N=(N,'RGB'));m.out(BASE_COLOR=col,NORMAL=nn,ROUGHNESS=r,AMBIENT_OCCLUSION=(R_,'R'),SPECULAR=m.e('Constant',r=spec));m.done(*SM)
PAL='''float3 K[13]={float3(.62,.54,.40),float3(.40,.31,.19),float3(.42,.33,.20),float3(.33,.045,.030),float3(.34,.11,.030),float3(.52,.27,.035),float3(.36,.135,.055),float3(.44,.18,.065),float3(.40,.10,.16),float3(.055,.12,.22),float3(.10,.17,.12),float3(.30,.16,.38),float3(.66,.60,.50)}; float k=saturate(V.r)*12; int i=min((int)k,11); float3 pc=lerp(K[i],K[i+1],smoothstep(.35,.65,k-i));'''
def path():
    global surf
    k=surf;surf=lambda *a,**b:None;globals()['ONLY']='M_path'
    try:world()
    finally:surf=k;globals()['ONLY']=None
def world():
    surf('plaster','Plaster',((1.32,1.36,1.38),(1.42,1.40,1.32),(1.22,1.15,1.02)),nstr=1.);surf('timber','Timber',((.78,.78,.80),(.62,.60,.60),(.92,.88,.84)),rough='R.g+.02',nstr=1.2);surf('wood2','Timber',((1.35,1.30,1.22),)*3,nstr=1.2)
    surf('stone','Stone',((1,.98,.94),)*3,'float up=saturate(N.z*1.6-.5)*smoothstep(.45,.8,m); o=lerp(o,o*float3(.55,.66,.32)*1.25,up*.65);',nstr=1.15);surf('tile','Slate',((1.05,1.05,1.05),(.86,.90,.94),(1.18,1.12,1.02)),'o*=.72+.56*V.r; float mo=smoothstep(.60,.95,m)*saturate(N.z*1.4); o=lerp(o,float3(.115,.135,.055),mo*.42);',rough='R.g-.05',spec=.5,nstr=1.25)
    surf('bark','Bark',((1,1,1),)*3,nstr=1.2);m=M('M_iron');V=m.e('VertexColor');m.out(BASE_COLOR=m.hl('return lerp(float3(.035,.034,.036),float3(.16,.075,.035),smoothstep(.72,1,V.r)*.6);',3,V=(V,'')),ROUGHNESS=m.e('Constant',r=.46),METALLIC=m.e('Constant',r=.85));m.done(*SM)
    # streets, gardens and distant land share one sheet: cobbles with the Heart's veins glowing in the joints, grass and soil elsewhere
    m=M('M_path');P=m.e('WorldPosition');uA=m.hl('return P.xy/300;',2,P=P);uB=m.hl('return float2(P.x*.8-P.y*.6,P.x*.6+P.y*.8)/230;',2,P=P);uV=m.hl('return float2(P.x/24000,1+P.y/20000);',2,P=P);V=m.e('VertexColor');c1,n1,r1=m.tex('T_Cobble_C',uA),m.tex('T_Cobble_N',uA,'N'),m.tex('T_Cobble_R',uA,'R');c2,n2,r2=m.tex('T_Grass_C',uB),m.tex('T_Grass_N',uB,'N'),m.tex('T_Grass_R',uB,'R');ve=m.tex('T_Veins_M',uV,'R');T=m.e('Time');NW=m.e('VertexNormalWS')
    w=m.hl(WN+'float b=V.r*1.35-.18+(H-.5)*.75+(m-.5)*.22; return smoothstep(.36,.62,b);',1,V=(V,''),H=(r1,'B'),P=P)
    uR=m.hl('float3 a=abs(N); return (a.x>a.y?P.yz:P.xz)/1500;',2,P=P,N=NW);uR2=m.hl('float3 a=abs(N); return (a.x>a.y?P.yz:P.xz)/13000;',2,P=P,N=NW);uF=m.hl('return P.xy/900;',2,P=P);c3,n3=m.tex('T_Rock_C',uR),m.tex('T_Rock_N',uR,'N');c4=m.tex('T_Rock_C',uR2);c4.set_editor_property('parameter_name','RockFar');c5=m.tex('T_Forest_C',uF)
    col=m.hl(WN+"""float2 q=P.xy*.01; float dd=length(q-float2(120,-100)); float far=smoothstep(95,230,dd); float3 g=G*float3(.62,.72,.42)*(.70+.62*m);
float big=sin(q.x*.013+2*sin(q.y*.009))*sin(q.y*.011+2*sin(q.x*.007)); float al=P.z*.01; float st=smoothstep(.86,.62,N.z+.05*big); float3 fo=FO*float3(.34,.42,.20)*(.75+.5*m); float3 fd=float3(.018,.032,.014)*(1+.5*big); float hz=smoothstep(500,1700,dd); fo=lerp(fo,fd,hz*.85);
float3 ro=lerp(RO,RF,.35+.4*hz)*float3(.62,.62,.60); float tree=smoothstep(520+120*big,380+120*big,al); float3 f=lerp(ro*float3(.8,.85,.7),fo,tree); f=lerp(f,ro,st); float sn=smoothstep(760+90*big,980+90*big,al)*smoothstep(.52,.74,N.z); f=lerp(f,float3(.72,.75,.80),sn);
g=lerp(g,f,far); float pud=smoothstep(.60,.92,m); float3 c=C*(.80+.3*m)*lerp(1,.62,pud*.6); return lerp(g,c,W*(1-far));""",3,C=(c1,'RGB'),G=(c2,'RGB'),FO=(c5,'RGB'),RO=(c3,'RGB'),RF=(c4,'RGB'),W=w,P=P,N=NW)
    wet=m.hl(WN+'float pud=smoothstep(.62,.95,m)*(1-R.b); return lerp(G.g,saturate(R.g-.10-.48*pud),W);',1,R=(r1,'RGB'),G=(r2,'RGB'),W=w,P=P);em=m.hl('''float d=S.g*230; float u=P.x*.01,v=-P.y*.01; if(u<0||u>240||v<0||v>200) return 0; float ph=d*.055-T*1.05; float pulse=pow(saturate(.5+.5*sin(ph)),6)+.55*pow(saturate(.5+.5*sin(ph+.95)),8);
float wave=exp(-pow((d-WR)/7,2))*3.2; float joint=saturate(1.12-H*1.35); joint=joint*joint; float fade=.35+.65*exp(-d*.012); float I=S.r*joint*W*(.22+1.05*pulse+wave+.5*A)*fade; float3 hot=lerp(float3(1.,.21,.055),float3(1.,.52,.16),saturate(pulse+wave*.4)); return hot*I*7.5;''',3,S=(ve,'RGB'),P=P,T=T,H=(r1,'B'),W=w,WR=m.mpc('WaveR'),A=m.mpc('Awake'))
    m.out(BASE_COLOR=col,NORMAL=m.hl('return normalize(lerp(float3(B.xy*.9,B.z),float3(A.xy*1.25,A.z),W));',3,A=(n1,'RGB'),B=(n2,'RGB'),W=w),ROUGHNESS=wet,AMBIENT_OCCLUSION=m.hl('return lerp(1,A,W);',1,A=(r1,'R'),W=w),EMISSIVE_COLOR=em,SPECULAR=m.e('Constant',r=.42));m.done(*SM)
    # windows: about half are lit, each with its own warmth, curtain fall-off and slow flicker
    m=M('M_glass');V,UV,T,P=m.e('VertexColor'),m.e('TextureCoordinate'),m.e('Time'),m.e('WorldPosition');em=m.hl('float on=step(.44,V.r); float r=frac(V.r*37.3); float f=.92+.08*sin(T*(1.3+2*r)+r*40)*sin(T*2.7+r*9); float z=frac(P.z*.0061+r); float s=.45+.75*smoothstep(0,.6,z)*(1-.55*smoothstep(.6,1,z)); float3 c=lerp(float3(1,.36,.09),float3(1,.56,.22),r); return on*c*f*s*(3.4+3.6*r)*L;',3,V=(V,''),T=T,P=P,L=m.mpc('Lamps'));m.out(BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.018,.022,.026,1)),ROUGHNESS=m.hl('return .10+.12*frac(V.r*91);',1,V=(V,'')),EMISSIVE_COLOR=em,SPECULAR=m.e('Constant',r=.7));m.done(*SM)
    m=M('M_lamp');T,PI=m.e('Time'),m.e('ObjectPositionWS');m.out(BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.5,.3,.12,1)),EMISSIVE_COLOR=m.hl('float r=frac(dot(P.xy,float2(.013,.0171))); float f=.88+.12*sin(T*(3.1+r*2)+r*50)*sin(T*7.3+r*20); return float3(1,.43,.115)*26*f*L*(1+.6*A);',3,T=T,P=PI,L=m.mpc('Lamps'),A=m.mpc('Awake')),ROUGHNESS=m.e('Constant',r=.3));m.done(*SM)
    m=M('M_cloth',two_sided=True,shading_model=ET.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE);uv=m.e('TextureCoordinate',u_tiling=3,v_tiling=3);C,N,R_=m.tex('T_Cloth_C',uv),m.tex('T_Cloth_N',uv,'N'),m.tex('T_Cloth_R',uv,'R');V=m.e('VertexColor');b=m.hl(PAL+'return pc*C.r*1.25;',3,V=(V,''),C=(C,'RGB'));L,T,P=m.e('LocalPosition'),m.e('Time'),m.e('WorldPosition');m.out(BASE_COLOR=b,NORMAL=(N,'RGB'),ROUGHNESS=(R_,'G'),SUBSURFACE_COLOR=m.hl('return b*.7;',3,b=b));m.done(*SM)
    m=M('M_flag',two_sided=True,shading_model=ET.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE);V,L,T,P,O_=m.e('VertexColor'),m.e('LocalPosition'),m.e('Time'),m.e('WorldPosition'),m.e('ObjectPositionWS');b=m.hl('float3 K[5]={float3(.40,.05,.035),float3(.55,.30,.045),float3(.05,.13,.25),float3(.62,.54,.40),float3(.09,.18,.12)}; int i=((int)floor(V.r*3+.001)+(int)floor(abs(O.x+O.y)*.01))%5; return K[i];',3,V=(V,''),O=O_);m.out(BASE_COLOR=b,ROUGHNESS=m.e('Constant',r=.9),SUBSURFACE_COLOR=m.hl('return b*1.1;',3,b=b),WORLD_POSITION_OFFSET=m.hl('float k=saturate(-L.z/36); float a=T*2.6+P.x*.012+P.y*.015; return float3(sin(a)*7,cos(a*1.2)*7,sin(a*1.7)*1.5)*k*k*W;',3,L=L,T=T,P=P,W=m.mpc('Wind')));m.done(*SM)
def plants():
    LC='''float k=V.r; float3 c; if(k<.20) c=lerp(float3(.012,.028,.012),float3(.030,.055,.022),k*5); else if(k<.56) c=lerp(float3(.045,.085,.018),float3(.155,.170,.040),(k-.20)/.36); else if(k<.72) c=lerp(float3(.42,.33,.15),float3(.60,.16,.24),(k-.56)/.16); else if(k<.80) c=float3(.62,.22,.36); else if(k<.88) c=float3(.74,.48,.06); else c=lerp(float3(.70,.55,.66),float3(.86,.84,.78),(k-.88)/.12);'''
    m=M('M_leaf',two_sided=True,shading_model=ET.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE);V,L,T,P,O_=m.e('VertexColor'),m.e('LocalPosition'),m.e('Time'),m.e('WorldPosition'),m.e('ObjectPositionWS');b=m.hl(LC+'float r=frac(dot(O.xy,float2(.0131,.0177))); c*=lerp(float3(.80,.86,.8),float3(1.24,1.10,.95),r); return c*(.8+.4*frac(V.r*53));',3,V=(V,''),O=O_);m.out(BASE_COLOR=b,ROUGHNESS=m.e('Constant',r=.58),SPECULAR=m.e('Constant',r=.32),SUBSURFACE_COLOR=m.hl('return b*float3(1.5,1.45,.75);',3,b=b),WORLD_POSITION_OFFSET=m.hl('float h=saturate(L.z/900); float a=T*.9+O.x*.0031+O.y*.0043; float g=.6+.4*sin(T*.31+O.x*.0007); float3 s=float3(sin(a),cos(a*.83),0)*h*h*15*g; float f=T*4.1+dot(P,float3(.031,.027,.037)); return (s+float3(sin(f),cos(f*1.1),sin(f*.7))*1.1*g)*W;',3,L=L,T=T,O=O_,P=P,W=m.mpc('Wind')));m.done(*SM)
    # grass: roots dark and damp, blades translucent, tips bleached, gusts rolling across the gardens
    m=M('M_grass',two_sided=True,shading_model=ET.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE);V,L,T,P,O_=m.e('VertexColor'),m.e('LocalPosition'),m.e('Time'),m.e('WorldPosition'),m.e('ObjectPositionWS');NW=m.e('VertexNormalWS');b=m.hl('''float k=V.r; float h=saturate(L.z/34); float2 q=O.xy*.01; float mo=.5+.5*sin(q.x*.31+1.7*sin(q.y*.23))*sin(q.y*.37+1.3*sin(q.x*.19)); float r=frac(dot(O.xy,float2(.0131,.0177)));
float3 root=float3(.016,.022,.007), mid=lerp(float3(.050,.088,.018),float3(.120,.135,.034),saturate((k-.2)/.4)), tip=lerp(mid*1.35,float3(.36,.28,.12),saturate((k-.38)*2.4)*.75+.18*mo); float3 c=lerp(root,mid,smoothstep(0,.42,h)); c=lerp(c,tip,smoothstep(.55,1.05,h)); c*=lerp(float3(.82,.92,.8),float3(1.22,1.08,.9),mo*.7+r*.3);
if(k>.62&&k<.78) c=lerp(float3(.30,.22,.10),float3(.48,.36,.17),r); if(k>.78&&k<.88) c=float3(.70,.42,.03); if(k>.9) c=float3(.80,.79,.74); return c;''',3,V=(V,''),L=L,O=O_);ss=m.hl('return b*float3(1.75,1.6,.7)*smoothstep(.0,.5,L.z/30);',3,b=b,L=L)
    m.out(BASE_COLOR=b,SUBSURFACE_COLOR=ss,ROUGHNESS=m.hl('return lerp(.85,.48,saturate(L.z/28));',1,L=L),SPECULAR=m.e('Constant',r=.28),AMBIENT_OCCLUSION=m.hl('return lerp(.35,1,saturate(L.z/16));',1,L=L),NORMAL=m.hl('return normalize(lerp(N,float3(0,0,1),.45));',3,N=NW),WORLD_POSITION_OFFSET=m.hl('''float h=saturate(L.z/40); float2 q=O.xy*.01; float gust=pow(saturate(.5+.5*sin(q.x*.23+q.y*.11-T*1.25+.8*sin(q.y*.31))),2.2); float a=T*2.9+q.x*1.7+q.y*2.3; float2 d=float2(.86,.5)*(gust*13+2.2*sin(a))+float2(-.5,.86)*1.8*cos(a*1.27); float2 j=float2(sin(T*6+P.x*.09),cos(T*5.3+P.y*.08))*.7;
float3 o=float3((d+j)*h*h,0); o.z=-length(o.xy)*.32*h; float2 v=P.xy-C.xy; float l=length(v); float s=saturate(1-l/62)*saturate(1-abs(P.z-C.z)/140); o+=float3(v/max(l,1)*26*s*h,-13*s*h); return o*W;''',3,L=L,T=T,O=O_,P=P,W=m.mpc('Wind'),C=m.vc('Walker',(0,0,-1e5))));m.m.set_editor_property('tangent_space_normal',False);m.done('instanced_static_meshes','nanite')
def water():
    m=M('M_water');P,T=m.e('WorldPosition'),m.e('Time');u1=m.hl('return P.xy/520+T*float2(-.012,.009);',2,P=P,T=T);u2=m.hl('return P.yx/210+T*float2(.017,-.021);',2,P=P,T=T);a,b=m.tex('T_Ripple_N',u1,'N'),m.tex('T_Ripple_N',u2,'N');b.set_editor_property('parameter_name','Ripple2');m.out(NORMAL=m.hl('return normalize(float3((A.xy+B.xy)*.34,1));',3,A=(a,'RGB'),B=(b,'RGB')),ROUGHNESS=m.e('Constant',r=.055),SPECULAR=m.e('Constant',r=.35),BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(0,0,0,1)),OPACITY=m.e('Constant',r=0.));w=m.e('SingleLayerWaterMaterialOutput');s=lambda c:m.e('Constant3Vector',constant=ET.LinearColor(*c,1));m.l(s((.0011,.0017,.0013)),w,'ScatteringCoefficients');m.l(s((.0095,.0052,.0060)),w,'AbsorptionCoefficients');m.l(m.e('Constant',r=.2),w,'PhaseG');m.m.set_editor_property('shading_model',ET.MaterialShadingModel.MSM_SINGLE_LAYER_WATER);m.done(*SM[:2])
def heart():
    m=M('M_heartroot');uv=m.e('TextureCoordinate');C,N,R_=m.tex('T_Bark_C',uv),m.tex('T_Bark_N',uv,'N'),m.tex('T_Bark_R',uv,'R');V,T,P=m.e('VertexColor'),m.e('Time'),m.e('WorldPosition');m.out(BASE_COLOR=m.hl('return C*float3(.55,.42,.36);',3,C=(C,'RGB')),NORMAL=(N,'RGB'),ROUGHNESS=(R_,'G'),EMISSIVE_COLOR=m.hl('float cr=saturate(1.05-H*1.5); cr*=cr; float f=pow(saturate(.5+.5*sin(V.r*16-T*2.1)),5); return lerp(float3(1,.17,.045),float3(1,.5,.15),f)*cr*(1.2+7*f+11*B*V.r+9*A);',3,H=(R_,'B'),V=(V,''),T=T,B=m.mpc('Beat'),A=m.mpc('Awake')));m.done(*SM)
    m=M('M_heartcore',shading_model=ET.MaterialShadingModel.MSM_UNLIT);V,T,P,O_=m.e('VertexColor'),m.e('Time'),m.e('WorldPosition'),m.e('ObjectPositionWS');F=m.e('Fresnel',exponent=2.2,base_reflect_fraction=.02);N=m.e('VertexNormalWS');nz='float3 q=(P-O)*.028; float s=0,a=1; [loop] for(int i=0;i<4;i++){ s+=a*sin(q.x+1.7*sin(q.y+T*.45)+T*.3)*sin(q.y*1.1+1.3*sin(q.z-T*.5))*sin(q.z*.9+1.1*sin(q.x+T*.35)); q=q.yzx*1.93+2.1; a*=.55; } s=abs(s);';m.out(EMISSIVE_COLOR=m.hl(nz+'float v=pow(saturate(1-s*2.6),3); float3 c=lerp(float3(.55,.035,.012),float3(1,.30,.06),saturate(.35+V.r)); c=lerp(c,float3(1,.72,.34),v); c=lerp(c,float3(1,.16,.06),F*.65); return c*(3.2+9*v+13*B+12*A);',3,P=P,O=O_,T=T,V=(V,''),F=F,B=m.mpc('Beat'),A=m.mpc('Awake')),WORLD_POSITION_OFFSET=m.hl('float3 q=(P-O)*.03; return N*(5.5*B+3*A+1.6*sin(q.x+T)*sin(q.y*1.3-T*.8)*sin(q.z+T*.6)*2);',3,N=N,P=P,O=O_,T=T,B=m.mpc('Beat'),A=m.mpc('Awake')));m.done(*SM[:2])
    m=M('M_heartaura',blend_mode=ET.BlendMode.BLEND_ADDITIVE,shading_model=ET.MaterialShadingModel.MSM_UNLIT,two_sided=False);T,P,O_=m.e('Time'),m.e('WorldPosition'),m.e('ObjectPositionWS');F=m.e('Fresnel',exponent=1.,base_reflect_fraction=0.);D=m.e('DepthFade',fade_distance_default=60.);m.out(EMISSIVE_COLOR=m.hl(nz+'float e=saturate(1-F); e=pow(e,1.8); float v=pow(saturate(1-s*2.),2); return float3(1,.24,.07)*e*(.10+.42*v+.55*B+.8*A);',3,P=P,O=O_,T=T,F=F,B=m.mpc('Beat'),A=m.mpc('Awake')),OPACITY=D);m.done('instanced_static_meshes')
    m=M('M_mote',blend_mode=ET.BlendMode.BLEND_ADDITIVE,shading_model=ET.MaterialShadingModel.MSM_UNLIT);r=m.e('PerInstanceRandom');T=m.e('Time');m.out(EMISSIVE_COLOR=m.hl('float f=pow(.5+.5*sin(T*(1+2*r)+r*60),2); return lerp(float3(1,.30,.08),float3(1,.62,.26),r)*(2+16*f)*(1+A);',3,r=r,T=T,A=m.mpc('Awake')));m.done('instanced_static_meshes')
    m=M('M_smoke',blend_mode=ET.BlendMode.BLEND_TRANSLUCENT,two_sided=True,shading_model=ET.MaterialShadingModel.MSM_DEFAULT_LIT);m.m.set_editor_property('translucency_lighting_mode',ET.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL);uv,T,r=m.e('TextureCoordinate'),m.e('Time'),m.e('PerInstanceRandom');age=m.e('PerInstanceCustomData',data_index=0,const_default_value=.5);D=m.e('DepthFade',fade_distance_default=120.);m.out(BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.44,.38,.36,1)),OPACITY=m.hl('float2 p=uv*2-1; float d=length(p); float2 q=uv*4+r*30; float n=0,a=.5; [loop] for(int i=0;i<4;i++){ n+=a*sin(q.x+1.9*sin(q.y*1.1+T*.22))*sin(q.y+1.7*sin(q.x*.9-T*.17)); q=q.yx*1.87+3.1; a*=.55; } float m=saturate(1.05-d-.45*abs(n)); return m*m*.42*saturate(g*7)*pow(saturate(1-g),1.5)*D;',1,uv=uv,T=T,r=r,g=age,D=D));m.done('instanced_static_meshes')
def reality():
    """Full-screen layer: the Heart's other world, the dust front that carries you there, and the look underwater."""
    m=M('M_reality');m.m.set_editor_property('material_domain',ET.MaterialDomain.MD_POST_PROCESS)
    for n in('BL_SCENE_COLOR_BEFORE_DOF','BL_BEFORE_TRANSLUCENCY','BL_SCENE_COLOR_AFTER_DOF'):
        if hasattr(ET.BlendableLocation,n):m.m.set_editor_property('blendable_location',getattr(ET.BlendableLocation,n));break
    st=lambda i:m.e('SceneTexture',scene_texture_id=getattr(ET.SceneTextureId,i));S,Z,K=st('PPI_POST_PROCESS_INPUT0'),st('PPI_SCENE_DEPTH'),st('PPI_CUSTOM_STENCIL');P,C,T=m.e('WorldPosition'),m.e('CameraPositionWS'),m.e('Time')
    m.out(EMISSIVE_COLOR=m.hl("""struct F{ float h(float3 p){ p=frac(p*float3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return frac((p.x+p.y)*p.z); }
 float n(float3 p){ float3 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z); }
 float dust(float3 rd,float s,float T){ float2 u=float2(atan2(rd.y,rd.x)*s,rd.z*s*1.6-T*.35); float2 i=floor(u),f=frac(u)-.5; float r=h(float3(i,s)); float2 o=(float2(r,frac(r*17.3))-.5)*.7; float d=length(f-o); return pow(saturate(1-d*(5+9*r)),4)*(.3+.7*sin(T*(1+3*r)+r*40)*sin(T*(1+3*r)+r*40))*step(.45,r); } } q;
float3 sc=S.rgb; float z=min(Z.r,120000); float3 rd=normalize(P-C); float hero=step(.5,K.r); float3 W=C+rd*(z/max(.2,1)); W=Z.r>120000?C+rd*90000:P;
if(U>.5&&On<.5&&R<-1){ float a=1-exp(-min(z,6000)*.00115); float ca=pow(saturate(q.n(float3(W.xy*.018+T*.6,T*.5))*1.5-.45),2)*exp(-z*.0011); float3 wc=lerp(float3(.0018,.0105,.0100),float3(.0095,.042,.036),saturate(rd.z*.8+.35)); return lerp(sc*float3(.50,.90,.84)*exp(-z*float3(.0011,.00025,.0003))*(1+2.6*ca),wc,a); }
float3 H0=float3(11800,-9800,220); float d=length(W-H0); float nz=q.n(W*.012+T*.8)*.6+q.n(W*.045-T*1.3)*.4; float w=130+R*.045; float e=R-d+(nz-.5)*w*2.2; float ins=max(smoothstep(0,w*.35,e),On); float act=(1-On)*step(-399,R); float edge=exp(-abs(e)/w)*act;
float t=rd.z<-.0015?(VZ-C.z)/rd.z:1e6; float3 f=C+rd*min(t,60000); float2 g=f.xy*.0042; float v1=abs(q.n(float3(g*1.7,1.3))-.5),v2=abs(q.n(float3(g*4.1,7.1))-.5); float r0=length(f.xy); float pu=pow(saturate(.5+.5*sin(r0*.0045-T*2.2)),6); float ve=pow(saturate(1-v1*11),3)*(.35+1.7*pu+2.2*B)+pow(saturate(1-v2*13),4)*(.12+.5*pu);
float3 fl=float3(.055,.020,.012)+float3(1,.33,.075)*ve*1.5; float fg=t>1e5?1:1-exp(-t*.00042); float hz=exp(-abs(rd.z)*4.5); float cl=q.n(float3(rd.xy*3+T*.03,rd.z*5-T*.05))*.6+q.n(float3(rd.xy*8-T*.05,rd.z*11))*.4; float3 sky=lerp(float3(.060,.022,.020),float3(1.05,.46,.17),hz)*(.55+.75*cl)*(1+.35*B); float3 vo=lerp(fl,sky,fg);
float du=q.dust(rd,9,T)+q.dust(rd,17,T*1.2+5)*.7+q.dust(rd,31,T*1.5+9)*.5; vo+=float3(1,.58,.24)*du*4.5;
float sp=pow(q.n(W*.11+T*2.2),7)*9+pow(q.n(W*.31-T*3),9)*14; float3 o=lerp(sc,vo,ins)+float3(1,.46,.13)*edge*(1.1+sp*1.6); float3 hc=sc*lerp(1,1.12,On)+float3(1,.4,.1)*edge*.35; return lerp(o,hc,hero);""",3,S=(S,'Color'),Z=(Z,'Color'),K=(K,'Color'),P=P,C=C,T=T,R=m.mpc('VoidR'),On=m.mpc('VoidOn'),VZ=m.mpc('VoidZ'),U=m.mpc('Under'),B=m.mpc('Beat')));m.done()
    m=M('M_drop');m.out(BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.55,.62,.65,1)),ROUGHNESS=m.e('Constant',r=.04),SPECULAR=m.e('Constant',r=1.),METALLIC=m.e('Constant',r=.6));m.done('instanced_static_meshes')
def people():
    SP=G+'/Mat/SP_Skin'
    if not eal.does_asset_exist(SP):AT.create_asset('SP_Skin',G+'/Mat',ET.SubsurfaceProfile,ET.SubsurfaceProfileFactory())
    m=M('MC_cloth');uv=m.e('TextureCoordinate',u_tiling=9,v_tiling=9);C,N,R_=m.tex('T_Cloth_C',uv),m.tex('T_Cloth_N',uv,'N'),m.tex('T_Cloth_R',uv,'R');V,T,P,L=m.e('VertexColor'),m.e('Time'),m.e('WorldPosition'),m.e('LocalPosition');tint=m.vc('Tint',(.4,.35,.25));F=m.e('Fresnel',exponent=3.,base_reflect_fraction=.02)
    m.out(BASE_COLOR=m.hl('float z=saturate(L.z/170); float n=.5+.5*sin(L.x*.21+2*sin(L.z*.13))*sin(L.y*.27+L.z*.11); float3 c=t*C.r*1.35*(.86+.26*n); c*=lerp(.62,1,smoothstep(.0,.42,z)); return c+t*F*.35;',3,t=tint,C=(C,'RGB'),L=L,F=F),NORMAL=m.hl('return normalize(float3(N.xy*.9,N.z));',3,N=(N,'RGB')),ROUGHNESS=m.e('Constant',r=.88),SPECULAR=m.e('Constant',r=.22),AMBIENT_OCCLUSION=(R_,'R'),WORLD_POSITION_OFFSET=m.hl('float k=V.b; float a=T*1.7+P.x*.021+P.z*.03; return (float3(sin(a),cos(a*.9),.3*sin(a*1.3))*1.6*W+D.xyz)*k*k;',3,V=(V,''),T=T,P=P,W=m.mpc('Wind'),D=m.vc('Lag',(0,0,0))));m.m.set_editor_property('two_sided',True);m.done(*SK)
    m=M('MC_leather');uv=m.e('TextureCoordinate',u_tiling=3.2,v_tiling=3.2);C,N,R_=m.tex('T_Leather_C',uv),m.tex('T_Leather_N',uv,'N'),m.tex('T_Leather_R',uv,'R');V=m.e('VertexColor');m.out(BASE_COLOR=m.hl('return t*C.r*1.5*(.72+.75*V.r);',3,t=m.vc('Tint',(.13,.062,.032)),C=(C,'RGB'),V=(V,'')),NORMAL=(N,'RGB'),ROUGHNESS=m.hl('return saturate(R.g-.06);',1,R=(R_,'RGB')),AMBIENT_OCCLUSION=(R_,'R'),SPECULAR=m.e('Constant',r=.45));m.m.set_editor_property('two_sided',True);m.done(*SK)
    m=M('MC_metal');uv=m.e('TextureCoordinate',u_tiling=4,v_tiling=4);R_=m.tex('T_Leather_R',uv,'R');m.out(BASE_COLOR=m.vc('Tint',(.72,.44,.17)),METALLIC=m.e('Constant',r=1.),ROUGHNESS=m.hl('return .20+.30*R.g;',1,R=(R_,'RGB')));m.done(*SK)
    m=M('MC_ember');T=m.e('Time');m.out(EMISSIVE_COLOR=m.hl('return float3(1,.40,.10)*(20+5*sin(T*4)*sin(T*7.1)+18*B);',3,T=T,B=m.mpc('Beat')),BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.4,.2,.08,1)));m.done(*SK)
    m=M('MC_skin',shading_model=ET.MaterialShadingModel.MSM_SUBSURFACE_PROFILE);m.m.set_editor_property('subsurface_profile',need(SP));V,L,uv=m.e('VertexColor'),m.e('LocalPosition'),m.e('TextureCoordinate',u_tiling=16,v_tiling=16);N,R_=m.tex('T_Leather_N',uv,'N'),m.tex('T_Leather_R',uv,'R');m.out(BASE_COLOR=m.hl('float a=VA; float3 c=a<.5?lerp(float3(.70,.43,.32),float3(.52,.28,.19),a*2):lerp(float3(.52,.28,.19),float3(.15,.066,.040),a*2-1); float m=.5+.5*sin(L.x*2.3+1.9*sin(L.z*1.7))*sin(L.z*2.1+1.6*sin(L.y*2.2)); c*=.95+.10*m; float f=smoothstep(.80,.97,frac(sin(dot(floor(L*4.6),float3(12.98,78.2,37.7)))*43758.5))*V.g; c*=1-.16*f; c=lerp(c,c*float3(1.10,.62,.56),saturate(V.g)*.62); c=lerp(c,float3(.40,.105,.090)*(1.25-.7*a),saturate(V.r)*.85); c=lerp(c,float3(.030,.016,.010),saturate(V.b)*.90); return c;',3,V=(V,''),L=L,VA=(V,'A')),NORMAL=m.hl('return normalize(float3(N.xy*.14,N.z));',3,N=(N,'RGB')),ROUGHNESS=m.hl('return lerp(.46+.08*R.g,.27,saturate(V.r));',1,R=(R_,'RGB'),V=(V,'')),SPECULAR=m.e('Constant',r=.38),OPACITY=m.e('Constant',r=.85));m.done(*SK)
    m=M('MC_eye');uv=m.e('TextureCoordinate');m.out(BASE_COLOR=m.hl('float2 p=uv-.5; float d=length(p); float a=atan2(p.y,p.x); float fb=.72+.38*sin(a*23+3*sin(a*7))*sin(a*41+d*60); float3 w=lerp(float3(.66,.62,.58),float3(.50,.30,.25),smoothstep(.16,.42,d)); float3 ir=t*fb*lerp(1.5,.8,smoothstep(.055,.13,d)); float3 c=lerp(ir,t*.10,smoothstep(.122,.145,d)); c=lerp(c,w,smoothstep(.142,.158,d)); return c*smoothstep(.046,.056,d);',3,uv=uv,t=m.vc('Tint',(.13,.20,.09))),ROUGHNESS=m.e('Constant',r=.045),SPECULAR=m.e('Constant',r=.6));m.done(*SK)
    m=M('MC_teeth');m.out(BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.42,.34,.27,1)),ROUGHNESS=m.e('Constant',r=.35));m.done(*SK)
    m=M('MC_haircap');m.out(BASE_COLOR=m.hl('return t*.55;',3,t=m.vc('Tint',(.10,.042,.02))),ROUGHNESS=m.e('Constant',r=.62),SPECULAR=m.e('Constant',r=.3));m.m.set_editor_property('two_sided',True);m.done(*SK)
    m=M('MC_strand',shading_model=ET.MaterialShadingModel.MSM_HAIR,two_sided=False);h=m.e('HairAttributes');m.out(BASE_COLOR=m.hl('float3 c=t*lerp(.70,1.42,S); c=lerp(c,c*float3(1.35,1.12,.85),smoothstep(.45,1,U)*.55); return c;',3,t=m.vc('Tint',(.115,.046,.021)),S=(h,'Seed'),U=(h,'U')),ROUGHNESS=m.hl('return .30+.14*S;',1,S=(h,'Seed')),SPECULAR=m.e('Constant',r=.5),SCATTER=m.e('Constant',r=.65)) if hasattr(ET.MaterialProperty,'MP_SCATTER') else m.out(BASE_COLOR=m.hl('float3 c=t*lerp(.70,1.42,S); c=lerp(c,c*float3(1.35,1.12,.85),smoothstep(.45,1,U)*.55); return c;',3,t=m.vc('Tint',(.115,.046,.021)),S=(h,'Seed'),U=(h,'U')),ROUGHNESS=m.hl('return .30+.14*S;',1,S=(h,'Seed')),SPECULAR=m.e('Constant',r=.5));m.done('hair_strands')
    FM='float3 c=k<.5?lerp(a,b,k*2):lerp(b,w,k*2-1);'
    m=M('MC_furstrand',shading_model=ET.MaterialShadingModel.MSM_HAIR);h=m.e('HairAttributes');X=m.tex('T_Cat_Fur',(h,'Root UV'),'R');X.set_editor_property('parameter_name','Markings');m.out(BASE_COLOR=m.hl('float k=X;'+FM+' c*=lerp(.68,1.35,S)*lerp(.62,1.16,smoothstep(0,.7,U)); return c;',3,X=(X,'R'),S=(h,'Seed'),U=(h,'U'),a=m.vc('Dark',(.05,.03,.018)),b=m.vc('Mid',(.24,.14,.075)),w=m.vc('Light',(.70,.62,.52))),ROUGHNESS=m.hl('return .42+.16*S;',1,S=(h,'Seed')),SPECULAR=m.e('Constant',r=.35));m.done('hair_strands')
    m=M('MC_fur');uv=m.e('TextureCoordinate',u_tiling=5,v_tiling=5);C,N=m.tex('T_Fur_C',uv),m.tex('T_Fur_N',uv,'N');V=m.e('VertexColor');m.m.set_editor_property('two_sided',True);m.out(BASE_COLOR=m.hl('float k=V.r;'+FM+'return c*C.r*1.15;',3,V=(V,''),C=(C,'RGB'),a=m.vc('Dark',(.05,.03,.018)),b=m.vc('Mid',(.24,.14,.075)),w=m.vc('Light',(.70,.62,.52))),NORMAL=(N,'RGB'),ROUGHNESS=m.e('Constant',r=.82),SPECULAR=m.e('Constant',r=.25));m.done(*SK)
    for n,c,r in(('MC_dark',(.018,.012,.010),.35),('MC_beak',(.34,.17,.045),.45),('MC_beasteye',(.012,.007,.004),.05)):m=M(n);m.out(BASE_COLOR=m.vc('Tint',c),ROUGHNESS=m.e('Constant',r=r),SPECULAR=m.e('Constant',r=.6 if 'eye' in n else .4));m.done(*SK)
def rooms():
    """Interior surfaces, mapped in world space so any wall or beam size stays in scale."""
    for n,tx,sz,ro,sp in(('wall','Plaster',210,.92,.3),('floor','Floor',230,.70,.4),('beam','Timber',150,.82,.35),('stone','Stone',190,.9,.35),('rug','Wool',60,.98,.15)):
        m=M('M_room_'+n);P,NW=m.e('WorldPosition'),m.e('VertexNormalWS');uv=m.hl('float3 a=abs(N); float2 u=a.z>max(a.x,a.y)?P.xy:(a.x>a.y?P.yz:P.xz); return float2(u.x,-u.y)/%d;'%sz,2,P=P,N=NW);C,N,R_=m.tex(f'T_{tx}_C',uv),m.tex(f'T_{tx}_N',uv,'N'),m.tex(f'T_{tx}_R',uv,'R');m.out(BASE_COLOR=m.hl('return saturate(C*t);',3,C=(C,'RGB'),t=m.vc('Tint',(1,1,1))),ROUGHNESS=m.hl('return saturate(R.g*.6+%g*.42);'%ro,1,R=(R_,'RGB')),AMBIENT_OCCLUSION=(R_,'R'),NORMAL=(N,'RGB'),SPECULAR=m.e('Constant',r=sp));m.done(*SM[:2])
    m=M('M_room_glow');P=m.e('WorldPosition');m.out(EMISSIVE_COLOR=m.hl('float v=.75+.25*sin(P.x*.05+1.7*sin(P.z*.04)); return t*v*2.2;',3,P=P,t=m.vc('Tint',(1,.62,.32))),BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.02,.02,.02,1)));m.done(*SM[:2])
def maren():
    """Her travel clothes: scanned weaves and hide, darker and glossier when wet."""
    for n,tx,tint,til,ro in(('coat','Wool',(.115,.165,.150),7,.92),('scarf','Wool',(.72,.27,.10),8,.95),('trousers','Cloth',(.34,.26,.19),8,.92),('boots','Leather',(.55,.46,.42),3,.52),('belt','Leather',(1.05,.85,.66),4,.50),('skin_hide','Cloth',(.1,.1,.1),4,.9),('cape','Wool',(.155,.085,.060),4,.95)):
        m=M('MT_'+n,two_sided=True);uv=m.e('TextureCoordinate',u_tiling=til,v_tiling=til);C,N,R_=m.tex(f'T_{tx}_C',uv),m.tex(f'T_{tx}_N',uv,'N'),m.tex(f'T_{tx}_R',uv,'R');W=m.mpc('Wet');m.out(BASE_COLOR=m.hl('return C*float3(%g,%g,%g)*lerp(1,.45,W);'%tint,3,C=(C,'RGB'),W=W),NORMAL=(N,'RGB'),ROUGHNESS=m.hl('return lerp(%g*(.75+.35*R.g),.22,W*.85);'%ro,1,R=(R_,'RGB'),W=W),AMBIENT_OCCLUSION=(R_,'R'),SPECULAR=m.e('Constant',r=.35));m.done(*SK)
    m=M('MT_metal');m.out(BASE_COLOR=m.e('Constant3Vector',constant=ET.LinearColor(.45,.30,.13,1)),METALLIC=m.e('Constant',r=1.),ROUGHNESS=m.e('Constant',r=.38));m.done(*SK)
def inst(n,parent,**k):
    p=G+'/Mat/I/'+n;i=need(p) if eal.does_asset_exist(p) else AT.create_asset(n,G+'/Mat/I',ET.MaterialInstanceConstant,ET.MaterialInstanceConstantFactoryNew());mel.set_material_instance_parent(i,need(G+'/Mat/'+parent))
    for a,v in k.items():
        if isinstance(v,str):mel.set_material_instance_texture_parameter_value(i,a,need(v))
        else:mel.set_material_instance_vector_parameter_value(i,a,ET.LinearColor(*v,1))
    mel.update_material_instance(i);eal.save_loaded_asset(i);return i
def instances():
    D=dict(Maren=dict(cape=(.030,.088,.066),tunic=(.50,.42,.30),leather=(.135,.064,.032),trousers=(.052,.043,.036),hair=(.125,.050,.022),eye=(.12,.21,.085)),
     Baker=dict(tunic=(.52,.46,.36),cape=(.55,.50,.42),trousers=(.075,.055,.04),hair=(.045,.024,.014),eye=(.10,.055,.025)),Weaver=dict(tunic=(.40,.30,.19),skirt=(.21,.055,.050),cape=(.36,.21,.05),hair=(.022,.013,.009),eye=(.08,.045,.02)),
     Fisher=dict(tunic=(.155,.19,.21),cape=(.11,.075,.045),trousers=(.065,.06,.055),hair=(.20,.14,.09),eye=(.10,.17,.22)),Merchant=dict(tunic=(.36,.24,.10),skirt=(.045,.085,.13),cape=(.23,.040,.050),hair=(.014,.009,.007),eye=(.055,.03,.015)),
     Elder=dict(tunic=(.30,.27,.22),skirt=(.12,.10,.085),cape=(.085,.105,.12),hair=(.55,.52,.48),eye=(.12,.16,.18)),Gardener=dict(tunic=(.30,.33,.19),cape=(.48,.36,.16),trousers=(.10,.07,.045),hair=(.27,.12,.045),eye=(.10,.15,.07)),
     Smith=dict(tunic=(.13,.105,.085),cape=(.075,.05,.035),trousers=(.05,.042,.036),hair=(.018,.012,.009),eye=(.07,.04,.02)),Traveller=dict(tunic=(.28,.22,.15),cape=(.165,.075,.035),trousers=(.07,.058,.045),hair=(.075,.033,.017),eye=(.13,.09,.04)))
    for n,d in D.items():
        for s,c in d.items():inst(f'MI_{n}_{s}',{'leather':'MC_leather','hair':'MC_haircap','eye':'MC_eye'}.get(s,'MC_cloth'),Tint=c)
        inst(f'MI_{n}_strand','MC_strand',Tint=d['hair'])
    F=dict(Cat=((.035,.022,.014),(.27,.155,.075),(.74,.66,.56)),Deer=((.10,.05,.026),(.31,.165,.078),(.76,.70,.60)),Rabbit=((.13,.095,.07),(.30,.225,.16),(.80,.76,.70)),Dog=((.02,.013,.010),(.20,.088,.036),(.78,.72,.63)),Pigeon=((.05,.055,.065),(.17,.185,.215),(.42,.44,.47)),Finch=((.045,.035,.026),(.22,.14,.075),(.58,.32,.16)),Duck=((.026,.030,.026),(.19,.145,.10),(.55,.50,.43)),Gull=((.055,.06,.07),(.42,.44,.46),(.84,.84,.83)),Fish=((.05,.055,.04),(.20,.20,.15),(.55,.52,.42)))
    for n,(a,b,c) in F.items():
        inst(f'MI_{n}_fur','MC_fur',Dark=a,Mid=b,Light=c)
        if n in('Cat','Deer','Rabbit','Dog'):inst(f'MI_{n}_strand','MC_furstrand',Dark=a,Mid=b,Light=c,Markings=f'{G}/Tex/T_{n}_Fur')
    log('instances done')
for f in(os.environ.get('OCT_STEP') or 'textures collection world plants water heart people instances').split():globals()[f]()
log('MATERIALS OK')
