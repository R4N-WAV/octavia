"""The Heart, distant hills and the vein map. blender -b -P world_far.py"""
import sys,os,json,math,numpy as np
A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,A);import bpy,kit
from kit import Part
R=os.path.dirname(os.path.dirname(os.path.dirname(A)));W=R+'\\SourceArt\\World';OUT=W+'\\props';pi=math.pi;kit.clear();J=json.load(open(W+'\\town.json'));T=np.load(W+'\\town.npz');rng=np.random.default_rng(31)
def out(n,p,**k):ob=kit.to_mesh('SM_'+n,p,**k);kit.export([ob],f'{OUT}\\SM_{n}.fbx');kit.clear()
# Heart: a slow knot of living roots cradling a many-lobed core; pivot at the square's paving
p=Part()
for i in range(15):
    a0=2*pi*i/15+rng.uniform(-.12,.12);tw=rng.uniform(1.1,1.9)*(1 if i%2 else -1);n=46;u=np.linspace(0,1,n);r=2.9*(1-u)**1.7+.30+.92*np.sin(pi*np.clip(u*1.02,0,1))**1.4*(.72+.12*math.sin(i*2.1));z=-.12+3.75*u**1.22+.20*np.sin(u*9+i);a=a0+tw*u**1.3+.10*np.sin(u*13+i*1.7);p.tube('bark',np.stack([r*np.cos(a),r*np.sin(a),z],-1),(.155*(1-u)**.8+.022)*(1+.15*np.sin(u*30+i)),10,True,np.repeat(u,10))
    for k in range(3):
        j=int(n*rng.uniform(.25,.8));m=16;v=np.linspace(0,1,m);aa=a[j]+(.9*v)*(1 if k%2 else -1);rr=r[j]*(1-.45*v)+.05;zz=z[j]+(.9*v-.35*v*v);p.tube('bark',np.stack([rr*np.cos(aa),rr*np.sin(aa),zz],-1),.036*(1-v)+.006,7,True,np.repeat(u[j]+0*v,7))
out('HeartRoots',p,smooth=('bark',))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6);o=bpy.context.object;V=np.array([v.co for v in o.data.vertices]);F=np.array([list(q.vertices)+[q.vertices[2]] for q in o.data.polygons]);bpy.data.objects.remove(o);d=V/np.linalg.norm(V,axis=1,keepdims=True)
f=np.zeros(len(V))
for s in range(7):q=rng.normal(0,1,3);q/=np.linalg.norm(q);f+=np.exp((d@q-1)*5.5)*rng.uniform(.5,1)
rg=np.abs(np.sin(6*d[:,0]+4*np.sin(3*d[:,2]))*np.sin(5*d[:,1]+3*d[:,2]));p=Part();p.add('lamp',d*(.60+.17*f+.05*rg)[:,None]*np.array([1,1,1.22])+[0,0,2.15],F,np.clip(f*.6,0,1));out('HeartCore',p,smooth=('lamp',))
p=Part();[p.lathe('lamp',0,0,[(0,2.15-r*1.25),(r*.6,2.15-r),(r*.95,2.15-r*.45),(r,2.15),(r*.95,2.15+r*.45),(r*.6,2.15+r),(0,2.15+r*1.25)],40,np.full(280,k)) for r,k in((1.25,.2),(1.7,.6))];out('HeartAura',p,smooth=('lamp',))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.5);o=bpy.context.object;V=np.array([v.co for v in o.data.vertices]);F=np.array([list(q.vertices)+[q.vertices[2]] for q in o.data.polygons]);bpy.data.objects.remove(o);p=Part();p.add('lamp',V,F,np.full(len(V),.5));out('Mote',p,smooth=('lamp',))
# distant land: starts at the edge of the 0.5 m town sheet, rises to forested hills, valley left open for the canal
G=T['ground'];O=8;C=np.array([120.,100.])
def smp(e,n):x=np.clip((np.asarray(e)+O)*2,0,G.shape[1]-1.001);y=np.clip((np.asarray(n)+O)*2,0,G.shape[0]-1.001);i,j=y.astype(int),x.astype(int);fy,fx=y-i,x-j;return G[i,j]*(1-fy)*(1-fx)+G[i+1,j]*fy*(1-fx)+G[i,j+1]*(1-fy)*fx+G[i+1,j+1]*fy*fx
na,nr=720,230;a=np.arange(na)*2*pi/na;hw,hh=127.5,107.5;edge=np.minimum(hw/np.maximum(np.abs(np.cos(a)),1e-6),hh/np.maximum(np.abs(np.sin(a)),1e-6));V=[]
# mountains: ridged noise with domain warping, so crests, spurs and gullies form as in worn alpine rock
tb=rng.random((256,256))
def vn(x,y):
    i,j=np.floor(x).astype(int),np.floor(y).astype(int);f,g=x-i,y-j;f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);h=lambda u,v:tb[u&255,v&255];return (h(i,j)*(1-f)+h(i+1,j)*f)*(1-g)+(h(i,j+1)*(1-f)+h(i+1,j+1)*f)*g
def fbm(x,y,o=4):return sum(.5**k*(vn(x*2.03**k+17.1*k,y*2.03**k+9.7*k)*2-1) for k in range(o))
def ridge(x,y,o=7):
    x,y=x+.55*fbm(x*.9+5,y*.9),y+.55*fbm(x*.9,y*.9+8);s=0;w=1;am=.5;fr=1.
    for k in range(o):n=(1-np.abs(vn(x*fr+31*k,y*fr+7*k)*2-1))**2*w;s=s+n*am;w=np.clip(n*1.9,0,1);am*=.5;fr*=2.07
    return s
canal=np.array(J['canal']['xy'])
for j in range(nr):
    u=j/(nr-1);rr=edge+(5200-edge)*u**2.3;e=C[0]+rr*np.cos(a);n=C[1]+rr*np.sin(a);dd=rr-edge;t=np.clip(dd/110,0,1);t=t*t*(3-2*t);foot=np.clip((dd-60)/900,0,1);hi=np.clip((dd-380)/2100,0,1);hi=hi*hi*(3-2*hi)
    hl=-4+foot*(26+34*fbm(e/330,n/330,5))+hi*(130+1150*ridge(e/1500,n/1500)**1.25)+18*hi*fbm(e/60,n/60,3);z=smp(e,n)*(1-t)+t*hl
    for q0,dr in((canal[0],np.array([.42,1.])),(canal[-1],np.array([-1.,-.32]))):dr=dr/np.linalg.norm(dr);v=np.stack([e-q0[0],n-q0[1]],-1);al=v@dr;ac=np.abs(v@np.array([-dr[1],dr[0]])+14*np.sin(al/90));k=np.exp(-(ac/(9+al*.05))**2)*(al>-15);z=z*(1-k)+(-5.6)*k
    V.append(np.stack([e,n,z],-1))
print('far heights',round(float(np.max(V)),0),flush=True);V=np.concatenate(V);k=np.arange(na*nr).reshape(nr,na);F=np.stack([k[:-1],np.roll(k,-1,1)[:-1],np.roll(k,-1,1)[1:],k[1:]],-1).reshape(-1,4)[:,::-1];p=Part();p.add('path',V,F,np.zeros(len(V)));out('FarLand',p,smooth=('path',));np.savez_compressed(W+'\\far.npz',V=V.reshape(nr,na,3).astype('f4'))
# canal water beyond the frame
p=Part();p.add('path',[(-900,-900,-1.55),(1140,-900,-1.55),(1140,1100,-1.55),(-900,1100,-1.55)],[[0,1,2,3]],np.zeros(4));out('Water',p)
