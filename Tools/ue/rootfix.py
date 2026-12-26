"""Characters exported from Blender carry a root bone at scale 100; animations use 1. Set it to 1, keep every child's local pose."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
def S(p):
    m=unreal.SkeletonModifier();m.set_skeletal_mesh(need(p));return m,m.get_bone_transform('root',False)
P=[p.split('.')[0] for p in eal.list_assets(G+'/People') if '/SK_' in p]
A=[p.split('.')[0] for p in eal.list_assets(G+'/Animals') if '/SK_' in p and not p.split('.')[0].endswith('_Skeleton')]
for p in P+A:
    try:
        if p in A:
            n=p.split('/')[-1][3:];q=unreal.AnimPoseExtensions.get_anim_pose_at_time(need(p.rsplit('/',1)[0]+'/AN_'+n+('_Swim' if n=='Fish' else '_Idle')),0.1,unreal.AnimPoseEvaluationOptions());a=q.get_bone_pose('root',unreal.AnimPoseSpaces.LOCAL).scale3d.x;m,t=S(p);log(n,'mesh root',round(t.scale3d.x,2),'anim root',round(a,2))
            if abs(a-t.scale3d.x)<.01:continue
        m,t=S(p);t.scale3d=unreal.Vector(1,1,1);ok=m.set_bone_transform('root',t,True);c=m.commit_skeleton_to_skeletal_mesh();eal.save_loaded_asset(need(p),False);_,u=S(p);e=need(p).get_bounds().box_extent;log(p.split('/')[-1],'set',ok,'commit',c,'root now',round(u.scale3d.x,2),'height',int(e.z*2))
    except Exception as e:log('FAILED',p,e)
