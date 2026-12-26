"""Measures the walk clip everybody uses and writes Content/Data/strides.json, so villagers' feet keep step with the ground. Run once on the PC: bash Tools/ue/run.sh stride.py
Prints what it found. Changes no asset. Not run on the cloud machine: the clip exists only on the PC."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
A='/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd'
def world(): # the setting's name in Python differs between engine versions
    S=unreal.AnimPoseSpaces
    for n in('WORLD','WORLD_SPACE','COMPONENT'):
        if hasattr(S,n):return getattr(S,n)
    raise Exception('no world space in '+str([x for x in dir(S) if x.isupper()]))
s=need(A);T=s.get_play_length();X=unreal.AnimPoseExtensions;W=world();o=unreal.AnimPoseEvaluationOptions();n=120;feet={'ball_l':[],'ball_r':[],'root':[]}
for i in range(n+1):
    p=X.get_anim_pose_at_time(s,min(T*i/n,T-1e-4),o)
    for b in feet:t=X.get_bone_pose(p,b,W).translation;feet[b].append((t.x,t.y,t.z))
r=feet['root'];gone=((r[-1][0]-r[0][0])**2+(r[-1][1]-r[0][1])**2)**.5;log('clip',round(T,3),'s, root travels',round(gone,1),'cm')
V=[]
for b in('ball_l','ball_r'):
    q=feet[b];low=min(z for _,_,z in q);q=[(x-a[0],y-a[1],z) for (x,y,z),a in zip(q,r)] # relative to the root: the way a planted foot slides back under the body
    for a,c in zip(q[:-1],q[1:]):
        if max(a[2],c[2])<low+2.0:V.append(((c[0]-a[0])**2+(c[1]-a[1])**2)**.5/(T/n))
V.sort();stance=V[len(V)//2] if V else 0;v=gone/T if gone>20 else stance;log('planted foot moves back at',round(stance,1),'cm/s, by root',round(gone/T,1),'cm/s; the two should agree')
if v>40:
    f=R+'\\Repo\\Content\\Data\\strides.json';json.dump({'Person':round(v,1)},open(f,'w'));log('STRIDE OK wrote',f,'Person',round(v,1))
else:log('STRIDE FAILED: speed not believable, nothing written, the game keeps 150')
