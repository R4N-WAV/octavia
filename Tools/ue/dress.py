"""Bring in the townsfolk's own clothes, each with its own colours."""
import sys,os;d=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,d)
from oct import *
src=open(d+'/living.py',encoding='utf8').read();exec(src[src.index('def ui('):src.index('def people()')],globals())
ms=open(d+'/materials.py',encoding='utf8').read();exec(ms[ms.index('ET=unreal'):ms.index("for f in(os.environ.get('OCT_STEP')")].replace('from oct import *',''),globals())
C=dict(Elder=((.13,.13,.17),(.42,.38,.30),(.20,.17,.15)),Weaver=((.34,.10,.13),(.5,.4,.3),(.2,.16,.14)),Merchant=((.10,.17,.26),(.7,.5,.2),(.26,.19,.13)),Baker=((.52,.44,.33),(.6,.3,.2),(.25,.2,.17)))
for n in os.environ['WHO'].split():
    try:
        co,sc,tr=C.get(n,C['Baker'])
        for k,tx,tint,til,ro in((f'MT_{n}_coat','Wool' if n!='Baker' else 'Cloth',co,7,.93),(f'MT_{n}_scarf','Wool',sc,8,.95),(f'MT_{n}_trousers','Cloth',tr,8,.92)):
            m=M(k,two_sided=True);uv=m.e('TextureCoordinate',u_tiling=til,v_tiling=til);c,N,R_=m.tex(f'T_{tx}_C',uv),m.tex(f'T_{tx}_N',uv,'N'),m.tex(f'T_{tx}_R',uv,'R');m.out(BASE_COLOR=m.hl('return C*float3(%g,%g,%g);'%tint,3,C=(c,'RGB')),NORMAL=(N,'RGB'),ROUGHNESS=m.hl('return %g*(.75+.35*R.g);'%ro,1,R=(R_,'RGB')),AMBIENT_OCCLUSION=(R_,'R'),SPECULAR=m.e('Constant',r=.3));m.done('skeletal_mesh')
        p=f'{G}/People/SK_{n}Dress';imp([f'{SA}\\People\\SK_{n}Dress.fbx'],G+'/People',ui());m=need(p);dress(m,n+'Dress',lambda k:next(x for x in(G+'/Mat/'+k.replace('MT_',f'MT_{n}_'),G+'/Mat/'+k,G+'/Mat/MT_coat') if eal.does_asset_exist(x)));q=unreal.SkeletonModifier();q.set_skeletal_mesh(m);t=q.get_bone_transform('root',False);log(n,'root',round(t.scale3d.x,2));eal.save_directory(G+'/People',True,True)
    except Exception as e:log('FAILED',n,repr(e)[:250])
log('DRESS OK')
