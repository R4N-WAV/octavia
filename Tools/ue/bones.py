import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
def d(p,B):
    m=unreal.SkeletonModifier();m.set_skeletal_mesh(need(p));N=[str(x) for x in m.get_all_bone_names()];log(p.split('/')[-1],len(N),N[:4])
    for b in B:
        if b in N:t=m.get_bone_transform(b,False);r=t.rotation.rotator();log('  ',b,'T',*[round(x,2) for x in(t.translation.x,t.translation.y,t.translation.z)],'R',*[round(x,1) for x in(r.roll,r.pitch,r.yaw)],'S',round(t.scale3d.x,3))
B=['root','pelvis','spine_01','spine_03','thigh_l','calf_l','upperarm_l','lowerarm_l','hand_l','head']
d('/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple',B);d(G+'/People/SK_Maren',B);d(G+'/People/SK_Baker',B[:5])
d(G+'/Animals/Cat/SK_Cat',B[:2])
for a in('/Game/Octavia/Gestures/AN_P_Wave','/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle'):
    o=unreal.AnimPoseEvaluationOptions();q=unreal.AnimPoseExtensions.get_anim_pose_at_time(need(a),0.5,o);log(a.split('/')[-1])
    for b in B[:8]:t=q.get_bone_pose(b,unreal.AnimPoseSpaces.LOCAL);r=t.rotation.rotator();log('  ',b,'T',*[round(x,2) for x in(t.translation.x,t.translation.y,t.translation.z)],'R',*[round(x,1) for x in(r.roll,r.pitch,r.yaw)],'S',round(t.scale3d.x,3))
