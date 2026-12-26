"""Hand-keyed townsfolk gestures on the template skeleton: talk, wave, sweep, sit, warm hands, kneel to pet, touch the Heart."""
import bpy,sys,os,math
from mathutils import Euler,Vector
R=r'C:\Users\Ran\Desktop\Octavia';OUT=R+'\\SourceArt\\Gestures';os.makedirs(OUT,exist_ok=True);pi=math.pi
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)];bpy.ops.import_scene.fbx(filepath=R+'\\SourceArt\\Base\\Idle.fbx',automatic_bone_orientation=False);arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0];sc=bpy.context.scene;sc.render.fps=30
S=lambda x:math.sin(2*pi*x)
def step(a,b,x):t=min(max((x-a)/(b-a),0),1);return t*t*(3-2*t)
idle=arm.animation_data.action;f0=int(idle.frame_range[0]);n0=int(idle.frame_range[1])-f0;print('ANIM idle frames',n0,'bones',len(arm.pose.bones))
base=[]
for f in range(0,n0+1):
    sc.frame_set(f0+f);base.append({b.name:b.matrix.copy() for b in arm.pose.bones})
order=[];q=[b for b in arm.pose.bones if b.parent is None]
while q:b=q.pop(0);order.append(b.name);q+=list(b.children)
par={b.name:(b.parent.name if b.parent else None) for b in arm.pose.bones}
MW=arm.matrix_world.to_3x3().normalized();Mi=MW.inverted()
def gap(M,k):
    """metres between a hand or elbow and the skin of the trunk, taken as a 13 cm wide, flattened column from hips to chest. A pointer for the eye, not a verdict"""
    s=arm.matrix_world.to_scale()[0];a,b,p=[M[x].translation*s for x in('pelvis','spine_05',k)];t=min(max((p-a).dot(b-a)/max((b-a).dot(b-a),1e-9),0),1);d=MW@(p-a-(b-a)*t);return math.hypot(d.x,d.y*1.25)-.13-(.04 if 'hand' in k else .045) if .02<t<.98 else 9.
def make(name,sec,fn):
    """fn(t,s) -> {bone:(rx,ry,rz[, (dx,dy,dz) metres])} rotations in world axes (x right-left, y front-back, z up) layered over breathing idle"""
    if os.environ.get("OCT_ONLY") and name not in os.environ["OCT_ONLY"].split():return
    ac=bpy.data.actions.new(name);arm.animation_data.action=ac;n=int(sec*30);sc.frame_start,sc.frame_end=0,n;near=(9e9,0,'')
    for f in range(n+1):
        P=fn(f/n,f/30);B=base[int(f%max(n0,1))];new={}
        for k in order:
            p=par[k];M=B[k].copy() if p is None else new[p]@(B[p].inverted()@B[k])
            if k in P:
                a=P[k];rot=(Mi@Euler([math.radians(x) for x in a[:3]],'XYZ').to_matrix()@MW).to_4x4();h=M.translation.copy();M=rot@M;M.translation=h
                if len(a)>3:M.translation+=Mi@Vector(a[3])/arm.matrix_world.to_scale()[0]
            new[k]=M
        near=min([near]+[(gap(new,k),f/30,k) for k in('hand_l','hand_r','lowerarm_l','lowerarm_r')])
        for k in order:
            b=arm.pose.bones[k];rl=b.bone.matrix_local;L=(rl.inverted()@new[k]) if par[k] is None else ((b.parent.bone.matrix_local.inverted()@rl).inverted()@(new[par[k]].inverted()@new[k]));lo,ro,_=L.decompose();b.rotation_mode='QUATERNION';b.location=lo;b.rotation_quaternion=ro;b.scale=(1,1,1);b.keyframe_insert('location',frame=f);b.keyframe_insert('rotation_quaternion',frame=f)
    bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm;bpy.ops.export_scene.fbx(filepath=OUT+f'\\AN_P_{name}.fbx',use_selection=True,object_types={'ARMATURE'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0);print('ANIM',name,sec,'closest to the body:',near[2],'%.0f cm at %.1f s'%(near[0]*100,near[1])+('  <- likely inside the clothes' if near[0]<.02 else ''),flush=True)
env=lambda t,a=.12:step(0,a,t)*step(1,1-a,t)
make('TalkA',6,lambda t,s:(lambda e:{'upperarm_r':(-26*e+7*S(t*3)*e,-6*e,0),'lowerarm_r':(-58*e+14*S(t*3+.12)*e,0,18*S(t*2)*e),'hand_r':(0,24*S(t*3+.2)*e,0),'head':(5*S(t*4)*e,0,9*S(t*1.0)*e),'spine_03':(2*S(t*2)*e,0,5*S(t)*e),'upperarm_l':(-6*e,3*e,0)})(env(t)))
make('TalkB',7,lambda t,s:(lambda e:{'upperarm_r':(-20*e+6*S(t*2)*e,-14*e,0),'upperarm_l':(-20*e+6*S(t*2+.5)*e,14*e,0),'lowerarm_r':(-52*e+16*S(t*3)*e,0,-10*e),'lowerarm_l':(-52*e+16*S(t*3+.45)*e,0,10*e),'hand_l':(0,-20*S(t*3)*e,0),'hand_r':(0,20*S(t*3)*e,0),'head':(4*S(t*5)*e,6*S(t*2)*e,-10*S(t)*e),'spine_02':(3*S(t*1)*e,0,0)})(env(t)))
make('Wave',3,lambda t,s:(lambda e:{'upperarm_r':(-38*e,-62*e,0),'lowerarm_r':(-34*e,-44*e+18*S(t*7)*e,0),'hand_r':(0,14*S(t*7+.15)*e,0),'head':(-3*e,6*e,0)})(env(t,.2)))
make('Sweep',2.4,lambda t,s:{'spine_01':(12,0,8*S(t)),'spine_03':(9,0,12*S(t)),'upperarm_r':(-44+8*S(t),16,14*S(t)),'lowerarm_r':(-46,0,20),'upperarm_l':(-30-8*S(t),-22,14*S(t)),'lowerarm_l':(-62,0,-24),'head':(10,0,-10*S(t)),'pelvis':(0,0,5*S(t),(.02*S(t),0,-.03))})
sit={'pelvis':(0,0,0,(0,.02,-.47)),'thigh_l':(-84,-7,0),'thigh_r':(-84,7,0),'calf_l':(86,4,0),'calf_r':(86,-4,0),'foot_l':(-3,0,0),'foot_r':(-3,0,0)}
make('Sit',8,lambda t,s:{**sit,'spine_01':(6,0,0),'spine_03':(4+1.2*S(t*2),0,3*S(t)),'upperarm_l':(-26,4,0),'upperarm_r':(-26,-4,0),'lowerarm_l':(-46,0,-26),'lowerarm_r':(-46,0,26),'head':(3+3*S(t),0,16*S(t))})
make('SitTalk',7,lambda t,s:(lambda e:{**sit,'spine_01':(8,0,0),'spine_03':(4+2*S(t*2),0,8*S(t)),'upperarm_l':(-26,4,0),'lowerarm_l':(-46,0,-26),'upperarm_r':(-34+8*S(t*3)*e,-8,0),'lowerarm_r':(-64+16*S(t*3+.1)*e,0,14),'hand_r':(0,20*S(t*3)*e,0),'head':(4*S(t*4),0,20)})(env(t)))
make('WarmHands',6,lambda t,s:{'spine_02':(7,0,0),'upperarm_l':(-46+2*S(t),7,0),'upperarm_r':(-46+2*S(t+.3),-7,0),'lowerarm_l':(-34,0,-10),'lowerarm_r':(-34,0,10),'hand_l':(-28+6*S(t*2),0,0),'hand_r':(-28+6*S(t*2+.4),0,0),'head':(9+2*S(t),0,5*S(t))})
def kn(e):return{'pelvis':(14*e,0,0,(0,-.02*e,-.50*e)),'thigh_l':(-108*e,-8*e,0),'calf_l':(122*e,0,0),'foot_l':(-14*e,0,0),'thigh_r':(-34*e,9*e,0),'calf_r':(112*e,0,0),'foot_r':(-70*e,0,0),'ball_r':(-30*e,0,0)}
make('Pet',4.2,lambda t,s:(lambda e:{**kn(e),'spine_02':(15*e,0,0),'spine_04':(9*e,0,-6*e),'upperarm_r':(-34*e+7*S(t*4)*e,-3*e,0),'lowerarm_r':(-22*e+9*S(t*4+.2)*e,0,6*e),'hand_r':(26*e,8*S(t*4)*e,0),'upperarm_l':(-24*e,6*e,0),'lowerarm_l':(-54*e,0,-22*e),'head':(12*e,-6*e,0)})(step(0,.2,t)*step(1,.8,t)))
make('TouchHeart',7,lambda t,s:(lambda e:{'spine_03':(3*e,0,-6*e),'clavicle_r':(0,-6*e,0),'upperarm_r':(-66*e+1.5*S(t*3)*e,-8*e,0),'lowerarm_r':(-14*e,0,4*e),'hand_r':(-46*e,0,0),'upperarm_l':(-8*e,4*e,0),'head':(-7*e+2*S(t*2)*e,0,-4*e)})(step(0,.17,t)*step(1,.83,t)))
make('Drink',5,lambda t,s:(lambda e,d:{'upperarm_r':(-30*e-24*d,-8*e,0),'lowerarm_r':(-74*e-42*d,0,18*e),'hand_r':(-10*d,0,0),'head':(-12*d,0,8*S(t)),'spine_03':(-3*d,0,0)})(env(t),step(.3,.42,t)*step(.68,.56,t)))

def cyc(a,b,c,d,t):
    """0 before a, 1 between b and c, 0 after d; periodic"""
    t%=1.;return step(a,b,t)*(1-step(c,d,t))
def breast(t,s):
    pl=cyc(.10,.38,.46,.62,t);rc=cyc(.36,.54,.60,.86,t);kb=cyc(.40,.62,.66,.78,t);kw=cyc(.60,.72,.76,.94,t);g=1-max(pl,rc)
    P={'spine_03':(-6*pl+4*g,0,0),'head':(-34-10*pl,0,0),'neck_01':(-14,0,0),'pelvis':(3*S(t),0,0)}
    for k,f in(('r',-1),('l',1)):P['clavicle_'+k]=(0,f*10*g,0);P['upperarm_'+k]=(-162+38*pl+76*rc,f*(6+58*pl*(1-.6*rc)),0);P['lowerarm_'+k]=(-6-34*pl-78*rc,0,-f*26*rc);P['hand_'+k]=(18*pl,f*16*pl,0);P['thigh_'+k]=(6-50*kb,f*(5+26*kb+24*kw),0);P['calf_'+k]=(4+98*kb*(1-.7*kw),-f*10*kb,0);P['foot_'+k]=(48-62*kb,0,f*22*kb)
    return P
def tread(t,s):
    P={'spine_02':(4,0,0),'head':(-8+2*S(t),0,4*S(t))}
    for k,f,o in(('r',-1,0),('l',1,.5)):P['upperarm_'+k]=(-34+8*S(t*2+o),f*(38+14*S(t*2)),f*12*S(t*2));P['lowerarm_'+k]=(-46,f*8*S(t*2+.2),-f*22*S(t*2+.25));P['hand_'+k]=(-14*S(t*2+.25),0,0);P['thigh_'+k]=(-46+16*S(t*2+o),f*(16+9*S(t*2+o+.25)),0);P['calf_'+k]=(66+26*S(t*2+o+.25),f*8*S(t*2+o),0);P['foot_'+k]=(26*S(t*2+o+.4),0,0)
    return P
make('Swim',1.7,breast);make('Tread',2.4,tread)
