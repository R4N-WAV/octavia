"""Keeps windows above the ground on slopes. Plain numpy, so world_town.py and Tools/check/windows_check.py share one rule.
A house floor is set by the street at the middle of its front wall, but the hill can climb metres along its sides and back. So each building
is made once to see where its windows land, then again with every low window raised, shortened from below, or, if the wall is buried, left out."""
import numpy as np
SILL=.70   # least height of a sill above the highest ground in front of that window, metres
LEAST=.55  # a window shorter than this is not worth having: solid wall instead
STEP=.05   # ground may stand this far up a door before the door is raised
DOOR_UP=.45 # the stone arch still fits under the first storey (2.48 m + .45 < 3.0 m)
def smp(G,e,n,O=8):
    e=np.asarray(e,float);n=np.asarray(n,float);x=np.clip((e+O)*2,0,G.shape[1]-1.001);y=np.clip((n+O)*2,0,G.shape[0]-1.001);i,j=np.floor(y).astype(int),np.floor(x).astype(int);fy,fx=y-i,x-j;return G[i,j]*(1-fy)*(1-fx)+G[i+1,j]*fy*(1-fx)+G[i,j+1]*(1-fy)*fx+G[i+1,j+1]*fy*fx
WATER=-1.5 # the height map is filled with street level across the canal; what a wall over the canal really looks down on is the water
def top_ground(G,P,D,w,C=None):
    """highest ground along the whole window, from the wall face to 0.9 m out. C: distance to the canal, negative over it. P mark position (0.16 m out of the wall), D outward direction"""
    d=np.array(D[:2],float);d/=np.hypot(*d);a=np.linspace(-w/2-.2,w/2+.2,max(3,int(w/.25)+2));b=np.linspace(-.1,.75,5);A,B=np.meshgrid(a,b);e,n=P[0]-d[1]*A+d[0]*B,P[1]+d[0]*A+d[1]*B;z=smp(G,e,n)
    return float((z if C is None else np.where(smp(C,e,n)<-.05,WATER,z)).max())
class Fit:
    """numbers the windows of one building in the order they are made and changes the ones that sit too low"""
    def __init__(s,G,C=None):s.G=G;s.C=C;s.plan={};s.k=0;s.on=False;s.log=[];s.lift={};s.kd=0;s.doors=[]
    def next_door(s):
        """how far to raise the next door above the house floor, metres"""
        k=s.kd;s.kd+=1;return s.lift.get(k,0.) if s.on else 0.
    def next(s,z,h):
        """what to build for the next window: (sill, height), or None for solid wall"""
        k=s.k;s.k+=1
        if s.on and k in s.plan:dz,nh=s.plan[k];return None if nh is None else (z+dz,nh)
        return z,h
    def judge(s,marks):
        s.plan={};s.lift={};dk=-1
        for a,P,D,x in marks:
            if a=='door': # the street can climb past a door that is not in the middle of its wall: keep its foot at most STEP under the ground in front
                dk+=1;up=top_ground(s.G,(P[0]+D[0]*.16,P[1]+D[1]*.16),D,1.0,s.C)-(P[2]-1.)-.1-STEP
                if up>0:s.lift[dk]=float(min(up,DOOR_UP))
            if a!='win':continue
            w,k,h,room=x;sill=P[2]+.1;need=top_ground(s.G,P,D,w,s.C)+SILL
            if sill>=need-1e-6:continue
            nh=min(h,sill+h+room-need);s.plan[k]=(need-sill,nh if nh>=LEAST else None)
        return bool(s.plan or s.lift)
    def build(s,make,kit,name=''):
        """make() returns the placed building. The shared colour generator ends where it would have, so no other building changes"""
        g=kit.R_.bit_generator;st=g.state;s.on=True;s.plan={};s.lift={};s.k=s.kd=0;q=make();end=g.state
        if s.judge(q.marks):
            if s.plan:s.log.append((name,sum(v[1] is not None for v in s.plan.values()),sum(v[1] is None for v in s.plan.values())))
            if s.lift:s.doors.append((name,round(max(s.lift.values()),2)))
            g.state=st;s.k=s.kd=0;q=make();g.state=end
        s.on=False;s.plan={};s.lift={};q.marks=[(a,P,D,x[0] if a=='win' else x) for a,P,D,x in q.marks];return q
