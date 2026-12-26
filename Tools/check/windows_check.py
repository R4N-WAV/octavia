"""Lists every house window whose sill is too close to the ground outside it. Needs numpy only, no Blender.
usage: python Tools/check/windows_check.py [marks.json]     default: SourceArt/World/marks.json, which world_town.py writes"""
import json,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,R+'/Tools/art');import windows as wn
T=np.load(R+'/SourceArt/World/town.npz');J=json.load(open(R+'/SourceArt/World/town.json'));M=[m for m in json.load(open(sys.argv[1] if len(sys.argv)>1 else R+'/SourceArt/World/marks.json')) if m[0]=='win']
def side(m,h):
    d=np.array(m[4:6]);t,n=h[2:4],h[4:6];return 'back' if d@n>.7 else 'front' if d@n<-.7 else 'side'
def owner(m):
    if m[8]<900:return 'house %d'%m[8]
    k=min(J['landmarks'].values(),key=lambda v:np.hypot(v['box'][0]-m[1],v['box'][1]-m[2])-max(v['box'][2:4])/2);return k['name']
bad={};n=0;under=0
for m in M:
    c=m[3]+.1-wn.top_ground(T['ground'],m[1:4],m[4:7],m[7],T['csdf'])
    if c<wn.SILL-.01:n+=1;under+=c<=0;bad.setdefault(owner(m),[]).append((round(c,2),side(m,T['houses'][int(m[8])]) if m[8]<900 else ''))
for k,v in sorted(bad.items(),key=lambda q:min(q[1])):print(f'{k:12s}',len(v),'low, lowest sill %+.2f m from the ground'%min(v)[0],sorted({s for _,s in v if s}))
print(f'{len(M)} windows, {n} with a sill under {wn.SILL} m, {under} of them at or below ground level, in {len(bad)} buildings');sys.exit(n>0)
