"""Writes Content/Data/doors.json from the doors that were really built. Run after world_town.py. Needs numpy only: python Tools/art/doors.py
One row per house: east, north of the spot in front of the door, outward direction east, north, house width, depth, distance to the street,
then the floor plan for the walkers: centre east, north, half width along the front, half depth."""
import json,os,sys,numpy as np
A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,A);import windows as wn
R=os.path.dirname(os.path.dirname(A));T=np.load(R+'/SourceArt/World/town.npz');M={int(m[8]):m for m in json.load(open(R+'/SourceArt/World/marks.json')) if m[0]=='door' and m[8]<900};D=[]
for i,r in enumerate(T['houses']):m=M[i];d=np.array(m[4:6]);d/=np.hypot(*d);p=np.array(m[1:3])+d*.55;o,t,n,w,dp=r[:2],r[2:4],r[4:6],r[6],max(r[7],4.2);b=max(0.,-float((np.array(m[1:3])-o)@n));c=o+t*w/2+n*(dp-b)/2;D.append([round(float(x),2) for x in(*p,*d,r[6],r[7],wn.smp(T['sdf'],*p),*c,w/2,(dp+b)/2)])
json.dump(D,open(R+'/Content/Data/doors.json','w'));print(len(D),'doors written')
