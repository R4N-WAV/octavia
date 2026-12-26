"""Simulates the townsfolk for several days with the game's own planning and walking code (Source/Octavia/OctLives.cpp), without Unreal.
Needs numpy, scipy and a C++ compiler (g++ or clang++). usage: python Tools/check/lives.py [days] [people] [picture.png]
Four towns run at once: the one the game uses (seed 46), two others, and a rough one with uneven frames, hitches, the heroine greeting people
mid-walk and standing on doorsteps, and leaps in time. diary.txt in .cache/lives follows four residents of the game's own town."""
import json,os,subprocess,sys,shutil,numpy as np
from scipy.spatial import cKDTree
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,R+'/Tools/check');sys.path.insert(0,R+'/Tools/art');import props_shape as ps
days=int(sys.argv[1]) if len(sys.argv)>1 else 3;people=int(sys.argv[2]) if len(sys.argv)>2 else 46;pic=sys.argv[3] if len(sys.argv)>3 else ''
J=json.load(open(R+'/Content/Data/town.json'));D=json.load(open(R+'/Content/Data/doors.json'));H=np.load(R+'/SourceArt/World/town.npz')['houses'];M={int(m[8]):m for m in json.load(open(R+'/SourceArt/World/marks.json')) if m[0]=='door' and m[8]<900}
# the street graph, joined by the same rules as FOctTown::Load. Unreal space: cm, Y = -north
RK=dict(main=0,lane=1,back=2,alley=3);N=[];E=set();rk=[];hw=[]
for v in J['routes'].values():
    for k,p in enumerate(v['pts']):
        if k:E.add((len(N)-1,len(N)))
        N.append((p[0]*100,-p[1]*100,p[2]*100));rk.append(RK[v['cls']]);hw.append(p[3]*50)
N=np.array(N);heart=np.array([11800,-9800.])
E|={(a,b) for a,b in cKDTree(N[:,:2]).query_pairs(169.99) if abs(N[a,2]-N[b,2])<70}
sq=[a for a in range(len(N)) if np.hypot(*(N[a,:2]-heart))<1080 and N[a,2]<60];E|={(a,b) for a in sq for b in sq if a<b and np.hypot(*((N[a,:2]+N[b,:2])/2-heart))>430}
o=[f'nodes {len(N)}']+[f'{x} {y} {z} {r} {w}' for (x,y,z),r,w in zip(N,rk,hw)]+[f'edges {len(E)}']+[f'{a} {b}' for a,b in E]
o+=[f'doors {len(D)}']+[f'{d[0]*100} {-d[1]*100} {d[2]} {-d[3]}' for d in D]
I=ps.instances(R);S=[];SOL=ps.solid(R);ARC=SOL.pop('nook_arc')
for q in I['Nook']: # curved seat backs, as turned boxes
    for g in ARC:c=np.array(ps.arc_corners(q,g)).mean(0);S.append((c[0]*100,-c[1]*100,-q[3]-float(np.degrees(g[0])),(g[2]-g[1])*50*q[6],g[3]*100*q[6]))
for k,B in SOL.items():
    for q in I.get(k,()):
        if k.startswith(('Tree','Conifer')) and np.hypot(q[0]-120,q[1]-100)>130:continue
        for b in B:c=np.array(ps.corners(q,b)).mean(0);S.append((c[0]*100,-c[1]*100,-q[3],(b[3]-b[0])*50*q[6],(b[4]-b[1])*50*q[6]))
S+=[(d[7]*100,-d[8]*100,float(np.degrees(np.arctan2(-d[2],-d[3]))),d[9]*100,d[10]*100) for d in D]+[(v['box'][0]*100,-v['box'][1]*100,-v['box'][4],v['box'][2]*50,v['box'][3]*50) for v in J['landmarks'].values() if v['name'] not in('Market Hall','Gatehouse')]
o+=[f'solids {len(S)}']+[' '.join(map(str,s)) for s in S]
o+=[f'stalls {sum(len(I[k]) for k in("Stall_Bread","Stall_Fruit","Stall_Pottery"))}']+[f'{q[0]*100} {-q[1]*100} {-q[3]}' for k in('Stall_Bread','Stall_Fruit','Stall_Pottery') for q in I[k]]
o+=[f'seats {len(J["nooks"])}']+[f'{n["c"][0]*100} {-n["c"][1]*100} {np.degrees(np.arctan2(n["back"][1],-n["back"][0]))}' for n in J['nooks']]
o+=[f'rooms {len(J["rooms"])}']+[f'{k} {v[0]*100} {-v[1]*100} {v[2]*100} {v[3]*100} {-v[4]}' for k,v in J['rooms'].items()]
o+=[f'marks {len(J["landmarks"])}']+[f'{v["name"].replace(" ","_")} {v["box"][0]*100} {-v["box"][1]*100} {v["box"][2]*50} {v["box"][3]*50} {-v["box"][4]}' for v in J['landmarks'].values()]
F=[]  # true footprints, only for judging: the walkers never see them
for i,r in enumerate(H):
    O,t,n,w,d=r[:2],r[2:4],r[4:6],r[6],max(r[7],4.2);F.append([O,O+t*w,O+t*w+n*d,O+n*d]);dx=(np.array(M[i][1:3])-O)@t;y=(np.array(M[i][1:3])-O)@n
    if y<-.3:g=min(max(w*.5,3.7),4.6)/2;F.append([O+t*(dx-g)-n*.55,O+t*(dx+g)-n*.55,O+t*(dx+g),O+t*(dx-g)])
o+=[f'houses {len(F)}']+[' '.join(f'{p[0]*100} {-p[1]*100}' for p in q) for q in F]
t=R+'/.cache/lives';os.makedirs(t,exist_ok=True)
if True:
    open(t+'/town.txt','w').write('\n'.join(o)+'\n');cc=shutil.which('g++') or shutil.which('clang++') or sys.exit('no C++ compiler found')
    subprocess.run([cc,'-std=c++17','-O2','-o',t+'/lives',R+'/Tools/check/lives_test.cpp',R+'/Source/Octavia/OctLives.cpp'],check=True)
    subprocess.run([cc,'-std=c++17','-O2','-o',t+'/beasts',R+'/Tools/check/beasts_test.cpp',R+'/Source/Octavia/OctBeasts.cpp',R+'/Source/Octavia/OctLives.cpp'],check=True)
    q=[subprocess.Popen([t+'/lives',t+'/town.txt',R+'/Content/Data/fields.bin',str(days),str(people),str(s),t+f'/trail{s}'],stdout=subprocess.PIPE,text=True) for s in(46,1,2)]+[subprocess.Popen([t+'/lives',t+'/town.txt',R+'/Content/Data/fields.bin',str(days),str(people),'7',t+'/trail7','rough'],stdout=subprocess.PIPE,text=True)];bad=0 # three calm towns and one rough one, at once
    for s,p in zip((46,1,2,'7, rough'),q):out=p.communicate()[0];bad+=p.returncode!=0;print(f'--- seed {s}\n{out}',end='')
    open(t+'/diary.txt','w').write('\n'.join(l for l in subprocess.run([t+'/lives',t+'/town.txt',R+'/Content/Data/fields.bin','2',str(people),'46',t+'/trail',"diary"],stdout=subprocess.PIPE,text=True).stdout.split('\n') if l[4:5]==':'))
    if pic:
        from PIL import Image
        P=np.fromfile(t+'/trail46','<f4').reshape(-1,2)/100;I_=np.zeros((1080,1280));y=((-P[:,1]+8)*5).astype(int);x=((P[:,0]+8)*5).astype(int);k=(x>=0)&(y>=0)&(x<1280)&(y<1080);np.add.at(I_,(y[k],x[k]),1);Image.fromarray((255*(1-np.clip(np.log1p(I_)/6,0,1))).astype('u1')[::-1]).save(pic)
    b=[subprocess.Popen([t+'/beasts',t+'/town.txt',R+'/Content/Data/fields.bin',str(min(days,3)),str(k)],stdout=subprocess.PIPE,text=True) for k in(1,2,3)]
    for k,p in enumerate(b,1):out=p.communicate()[0];bad+=p.returncode!=0;print(f'--- animals {k}\n{out}',end='')
    print('all days passed' if not bad else f'{bad} of 7 runs found problems');sys.exit(bad>0)
