"""Finds invisible walls: ground you can see is open but cannot walk on. Also checks that every front door can be reached on foot.
Runs the real town generator with its file export switched off, draws everything visible and everything solid between shin and head height on a 10 cm map, and compares.
Needs numpy, scipy, pillow. No Blender, no Unreal. usage: python Tools/check/walls.py [picture.png]"""
import sys,os,json,struct,math,types,shutil,tempfile,contextlib,io,numpy as np
from scipy import ndimage as nd
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));A=R+'/Tools/art';sys.path.insert(0,A);sys.path.insert(0,R+'/Tools/check')
import windows as wn,props_shape as ps
D=.1;O=8.;LO,HI=.5,1.7   # map cell, map origin, body band in metres above the ground: lower things are stepped over (step height 48 cm)
def town():
    """run world_town.py, keeping its parts instead of writing meshes"""
    sys.modules.setdefault('bpy',types.ModuleType('bpy'));import kit
    keep={};kit.to_mesh=lambda n,p,**k:keep.setdefault(n,p);kit.export=lambda *a,**k:None;kit.clear=lambda:None
    t=tempfile.mkdtemp();os.makedirs(t+'/SourceArt/World')
    for f in('town.npz','town.json'):shutil.copy(R+'/SourceArt/World/'+f,t+'/SourceArt/World/')
    os.environ['OCT_ART_ROOT']=t;g={'__file__':A+'/world_town.py','__name__':'town'}
    try:
        with contextlib.redirect_stdout(io.StringIO()):exec(compile(open(A+'/world_town.py',encoding='utf8').read(),'world_town.py','exec'),g)
        return keep,json.load(open(t+'/SourceArt/World/marks.json')),g
    finally:shutil.rmtree(t)
T=np.load(R+'/SourceArt/World/town.npz');J=json.load(open(R+'/SourceArt/World/town.json'));G=T['ground'];NY,NX=[int((s-1)/2/D) for s in G.shape]
ce,cn=np.meshgrid((np.arange(NX)+.5)*D-O,(np.arange(NY)+.5)*D-O);GZ=wn.smp(G,ce,cn);CD=wn.smp(T['csdf'],ce,cn);SD=wn.smp(T['sdf'],ce,cn)
cell=lambda e,n:(np.clip(((np.asarray(n)+O)/D).astype(int),0,NY-1),np.clip(((np.asarray(e)+O)/D).astype(int),0,NX-1))
def draw(mask,p,skip=()):
    """mark every cell where a surface of part p passes through the body band"""
    for m in p.v:
        if m in skip or not p.v[m]:continue
        V=np.concatenate(p.v[m]);F=np.concatenate(p.f[m]);Q=V[F];z=wn.smp(G,V[:,0],V[:,1]);z=z[F];ok=(Q[...,2]-z).max(1)>LO;ok&=(Q[...,2]-z).min(1)<HI;Q=Q[ok]
        n=np.ceil(np.maximum(np.linalg.norm(Q[:,1]-Q[:,0],axis=1),np.maximum(np.linalg.norm(Q[:,2]-Q[:,1],axis=1),np.linalg.norm(Q[:,3]-Q[:,0],axis=1)))/.07).astype(int)+1
        for lo in 2**np.arange(0,10):
            q=Q[(n>=lo)&(n<lo*2)]
            for q in np.array_split(q,len(q)*lo*lo*4//3000000+1):
                if not len(q):continue
                u=np.linspace(0,1,2*lo);a,b=np.meshgrid(u,u);a=a.ravel()[:,None];b=b.ravel()[:,None];P=(q[:,None,0]*(1-a)+q[:,None,1]*a)*(1-b)+(q[:,None,3]*(1-a)+q[:,None,2]*a)*b;P=P.reshape(-1,3);h=P[:,2]-wn.smp(G,P[:,0],P[:,1]);P=P[(h>LO)&(h<HI)];mask[cell(P[:,0],P[:,1])]=True
def prism(mask,c,z0,z1):
    """mark the cells under a solid with a four-cornered floor plan"""
    c=np.array(c);y0,x0=cell(*c.min(0));y1,x1=cell(*c.max(0));s=np.s_[y0:y1+1,x0:x1+1];e,n=ce[s],cn[s];k=np.ones(e.shape,bool);ar=sum(c[i][0]*c[(i+1)%4][1]-c[(i+1)%4][0]*c[i][1] for i in range(4))
    for i in range(4):a,b=c[i],c[(i+1)%4];k&=((b[0]-a[0])*(n-a[1])-(b[1]-a[1])*(e-a[0]))*np.sign(ar)>=0
    mask[s]|=k&(z0<GZ[s]+HI)&(z1>GZ[s]+LO)
def names(g,n):
    H=len(T['houses']);L=[v['name'] for k,v in J['landmarks'].items()];return g['CN'] if 'CN' in g else [f'house {i//2}' for i in range(2*H)]+[f'{x}' for x in L if x!='Gatehouse']+['Gatehouse']*2
def main():
    keep,marks,g=town();vis=np.zeros((NY,NX),bool)
    for n,p in keep.items():
        if n not in('SM_Collision','SM_Ground'):draw(vis,p,('path',))
    INS=ps.instances(R);solidprops=[]
    for k,B in ps.LOOK.items():
        for q in INS.get(k,()):
            for b in B:prism(vis,ps.corners(q,b),q[2]+b[2]*q[6],q[2]+b[5]*q[6])
    stone=np.zeros_like(vis);draw(stone,keep['SM_Stonework'],('path',))
    col=stone.copy();C=[v for v in keep['SM_Collision'].v['path']];N=names(g,len(C));owner=[]
    for v,nm in zip(C,N):m=np.zeros_like(vis);prism(m,v[:4,:2],v[:,2].min(),v[:,2].max());col|=m;owner.append((nm,m if m.any() else None))
    for k,B in ps.solid(R).items():
        for q in INS.get(k,()):
            if k.startswith(('Tree','Conifer')) and wn.smp(T['sdf'],q[0],q[1])>=12 or k=='LampPost' and wn.smp(T['sdf'],q[0],q[1])>=4:continue
            for b in B:m=np.zeros_like(vis);prism(m,ps.corners(q,b),q[2]+b[2]*q[6],q[2]+b[5]*q[6]);col|=m;owner.append((f'{k} at {q[0]:.0f},{q[1]:.0f}',m))
    # open ground: what the eye says can be reached from the Heart square without passing a visible wall
    water=(CD<.05)&(SD>-.05);seed=cell(J['rooms']['heart'][0]+6,J['rooms']['heart'][1]);seenopen=~(nd.binary_dilation(vis,iterations=1)|water);lab,_=nd.label(seenopen);seen=lab==lab[seed]
    ghost=seen&col&(nd.distance_transform_edt(~vis)*D>.35);lab,n=nd.label(ghost);rep=[]
    for i,s in enumerate(nd.find_objects(lab)):
        m=lab[s]==i+1;a=m.sum()*D*D
        if a<.15:continue
        y,x=nd.center_of_mass(m);e,nn=ce[0,s[1].start+int(x)],cn[s[0].start+int(y),0];who=sorted({nm for nm,o in owner if o is not None and (o[s]&m).any()});rep.append((a,e,nn,who,float(SD[s][m].min())))
    rep.sort(reverse=True);print('INVISIBLE WALLS (m2, east, north, distance to street, blocker)')
    for a,e,nn,who,sd in rep[:40]:print(f'  {a:6.1f}  {e:6.1f} {nn:6.1f}  {sd:5.1f}  {", ".join(who)}')
    print(f'{len(rep)} places, {sum(r[0] for r in rep):.0f} m2 of open-looking ground blocked')
    # doors
    r=int(.32/D+.01);disk=np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r+.2;free=~(nd.binary_dilation(col,disk)|water);lab,_=nd.label(free);walk=lab==lab[seed];near=nd.distance_transform_edt(~walk)*D
    DR=np.array(json.load(open(R+'/Content/Data/doors.json')));dm={int(m[8]):m for m in marks if m[0]=='door' and m[8]<900};bad=0
    for i,d in enumerate(DR):
        miss=math.hypot(d[0]-dm[i][1],d[1]-dm[i][2]);reach=near[cell(d[0],d[1])];ex=near[cell(d[0]+.45*d[2],d[1]+.45*d[3])];why=[]
        if miss>1.2:why.append(f'{miss:.1f} m from the door you see')
        if reach>.9:why.append(f'cannot be walked to, nearest free spot {reach:.1f} m')
        if ex>.5:why.append(f'stepping out lands {ex:.1f} m inside a wall')
        elif ex>.15:print(f'  note, door {i}: tight step out, {ex:.1f} m from the nearest roomy spot')
        if why:bad+=1;print(f'  door {i}: '+'; '.join(why)) if bad<=12 else None
    print(f'{len(DR)} doors, {bad} with a problem')
    if len(sys.argv)>1:
        from PIL import Image
        I=np.full((NY,NX,3),(196,205,170),'u1');I[SD<0]=(225,214,190);I[water]=(120,160,190);I[col]=(150,140,130);I[vis]=(60,50,45);I[nd.binary_dilation(ghost,iterations=2)]=(230,40,30)
        for d in DR:y,x=cell(d[0],d[1]);I[y-3:y+4,x-3:x+4]=(30,90,220)
        Image.fromarray(I[::-1]).save(sys.argv[1])
    return len(rep)+bad
if __name__=='__main__':sys.exit(main()>0)
