"""Original tileable PBR textures for Octavia, generated from noise. Output: _C colour (sRGB), _N normal (DirectX), _R = AO, roughness, height."""
import numpy as np,os,sys
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates
OUT=sys.argv[1];N=2048;rng=np.random.default_rng(17)
U,V=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N)
def fbm(f0,oct=6,gain=.5,seed=0,ax=(1,1)):
    """tileable noise: band-limited random spectrum"""
    r=np.random.default_rng(seed);F=np.fft.rfft2(r.standard_normal((N,N)));ky=np.fft.fftfreq(N,1/N)[:,None]*ax[1];kx=np.fft.rfftfreq(N,1/N)[None]*ax[0];k=np.hypot(kx,ky)
    b=1+2*np.log2(1/gain)*0.5+1;m=np.where((k>=f0*.6)&(k<f0*2**oct),(np.maximum(k,1e-6)/f0)**(-b),0);z=np.fft.irfft2(F*m,s=(N,N));z-=z.mean();return z/(z.std()+1e-9)
def unit(z,lo=-2,hi=2):return np.clip((z-lo)/(hi-lo),0,1)
def vor(nx,ny,j=.8,seed=0,warp=0,off=None):
    """tileable cell pattern: F1, F2-F1 border distance, cell id"""
    r=np.random.default_rng(seed);px=(np.arange(nx)[None]+.5+j*(r.random((ny,nx))-.5));py=(np.arange(ny)[:,None]+.5+j*(r.random((ny,nx))-.5))
    if off:px=px+(np.arange(ny)[:,None]%2)*off
    x,y=U*nx,V*ny
    if warp:x=x+warp*fbm(5,4,seed=seed+5);y=y+warp*fbm(5,4,seed=seed+6)
    x%=nx;y%=ny;ix,iy=np.floor(x).astype(int),np.floor(y).astype(int);best=np.full((2,N,N),9.);ID=np.zeros((N,N),int)
    for dy in(-2,-1,0,1,2):
        for dx in(-2,-1,0,1,2):
            gx,gy=ix+dx,iy+dy;cx,cy=gx%nx,gy%ny;d=np.hypot(px[cy,cx]+(gx-cx)-x,py[cy,cx]+(gy-cy)-y);c=d<best[0];best[1]=np.where(c,best[0],np.minimum(best[1],d));best[0]=np.where(c,d,best[0]);ID=np.where(c,cy*nx+cx,ID)
    return best[0],best[1]-best[0],ID
hexc=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)])/255.
def ramp(t,cols):
    t=np.clip(t,0,1)[...,None]*(len(cols)-1);i=np.minimum(t.astype(int),len(cols)-2);c=np.array([hexc(x) for x in cols]);f=t-i;return c[i[...,0]]*(1-f)+c[i[...,0]+1]*f
def save(name,col,h,rough,depth,ao_r=18,alpha=None):
    """depth = height range in texture widths, controls normal strength"""
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*N*depth;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*N*depth;n=np.stack([-dx,-dy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    ao=np.clip(1-np.maximum(gaussian_filter(h,ao_r,mode='wrap')-h,0)*2.2-np.maximum(gaussian_filter(h,ao_r/4,mode='wrap')-h,0)*1.6,0.15,1)
    im=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1'))
    c=im(col) if alpha is None else im(np.dstack([col,alpha]));c.save(f'{OUT}/T_{name}_C.png');im(n*.5+.5).save(f'{OUT}/T_{name}_N.png');im(np.stack([ao,rough,(h-h.min())/(np.ptp(h)+1e-9)],-1)).save(f'{OUT}/T_{name}_R.png');print(name,flush=True)
def plaster():
    a=fbm(3,7,seed=1);b=fbm(24,6,.55,seed=2);tro=fbm(6,5,seed=3,ax=(.35,1));cr=np.abs(fbm(5,6,.55,seed=4));cr=np.clip(1-cr*14,0,1)*(unit(fbm(3,3,seed=9))>.62)
    h=.5+.10*a*.5+.05*b+.06*tro*.5-cr*.35;chip=unit(fbm(4,6,.6,seed=11),1.5,1.75);h-=chip*.35
    stain=unit(fbm(3,5,seed=5,ax=(.5,2.4)),-.6,2.2);c=ramp(unit(a*.6+b*.25),['#cdb68a','#d9c49a','#e4d3b0','#ddc89f']);c*=(1-.30*stain[...,None]*np.array([.6,.9,1.25]));c=c*(1-chip[...,None])+ramp(unit(b),['#a08a68','#b49c78'])*chip[...,None];c*=(1-.6*cr)[...,None]
    save('Plaster',c,h,.80+.08*unit(b)+.05*stain,.016)
def timber():
    w=fbm(2,5,seed=21,ax=(.25,1));y=V*9+.16*w;ring=np.sin(2*np.pi*(y+.35*np.sin(2*np.pi*U)*0));fib=fbm(40,5,.6,seed=22,ax=(.04,1));fib2=fbm(120,3,.6,seed=23,ax=(.03,1));cr=np.clip(1-np.abs(fbm(9,4,.5,seed=24,ax=(.035,1)))*9,0,1)*(unit(fbm(3,3,seed=25,ax=(.4,1)))>.5)
    h=.5+.06*ring+.09*fib+.04*fib2-.5*cr;c=ramp(unit(ring*.5+fib*.8+w*.4),['#33211a','#4f3529','#674636','#7b5644']);grey=unit(fbm(3,4,seed=26,ax=(.5,1)),.2,2.4)[...,None];c=c*(1-.45*grey)+np.array([.44,.40,.36])*.45*grey;c*=(1-.65*cr)[...,None];save('Timber',c,h,.70+.12*unit(fib)+.1*grey[...,0],.012,10)
def stone():
    f1,e,i=vor(7,9,.75,31,.06);r=np.random.default_rng(3);t=r.random(63)[i];edge=np.clip(e/.13,0,1);edge=edge*edge*(3-2*edge);n1=fbm(12,6,.55,seed=32);n2=fbm(60,5,.6,seed=33);tilt=(r.random(63)-.5)[i]*(U*7%1-.5)*.3
    h=edge*(.62+.16*t+.07*n1*.5+.05*n2*.5+tilt)+(1-edge)*(.16+.04*n2*.5);c=ramp(np.clip(t*.7+unit(n1)*.4,0,1),['#7d7466','#978d7c','#a99f8d','#b8ad98','#9c8f7a']);c*=(.88+.16*unit(n2))[...,None];mor=ramp(unit(n2),['#8d8371','#a69b86']);m=(1-edge)[...,None];moss=(unit(fbm(4,5,seed=36),.7,2.0)*unit(-h,-.55,-.2))[...,None];c=c*(1-m)+mor*m;c=c*(1-moss*.75)+hexc('#56613a')*moss*.75;save('Stone',c,h,.84-.1*t*edge+.08*moss[...,0],.045,26)
def cobble():
    f1,e,i=vor(11,14,.55,41,.03,.5);r=np.random.default_rng(4);t=r.random(154)[i];ed=np.clip(e/.32,0,1);dome=np.sqrt(np.clip(1-(1-ed)**2,0,1));n1=fbm(16,6,.55,seed=42);n2=fbm(80,4,.6,seed=43);h=dome*(.7+.2*t)+.05*n1*.5+.03*n2*.5
    c=ramp(np.clip(t*.8+.25*unit(n1),0,1),['#5b554e','#726a60','#857c70','#7a7468','#8f8577']);c*=(.85+.22*unit(n2))[...,None];g=(1-np.clip(ed*2.4,0,1))[...,None];dirt=ramp(unit(n1),['#3b3226','#54483a']);c=c*(1-g)+dirt*g;moss=(unit(fbm(3,5,seed=46),.5,1.8)[...,None]*np.clip(g*1.6,0,1));c=c*(1-moss*.7)+hexc('#4d5a30')*moss*.7;worn=np.clip(dome*1.3-.35,0,1);save('Cobble',c,h,.80-.24*worn+.06*unit(n2),.035,22)
def slate():
    """face of a single hand-split slate: riven layers, chipped edges, lichen. Rows come from real geometry"""
    lay=fbm(5,7,.58,seed=53,ax=(.6,1.5));n1=fbm(26,5,.55,seed=52);st=np.floor(unit(lay)*7)/7+.16*unit(n1);h=.35+.5*gaussian_filter(st,1.2,mode='wrap')+.05*n1*.5;c=ramp(np.clip(unit(lay)*.6+unit(n1)*.4,0,1),['#66767d','#7b8b91','#8e9c9f','#9ba5a3']);lich=unit(fbm(10,5,.62,seed=55),1.25,1.7)[...,None];c=c*(1-lich*.7)+ramp(unit(n1),['#9c9a70','#bdb98e'])*lich*.7;moss=unit(fbm(4,6,seed=56),1.0,2.)[...,None];c=c*(1-moss*.6)+hexc('#59643e')*moss*.6;save('Slate',c,h,.60+.16*unit(n1)+.14*moss[...,0],.022,14)
def ground():
    n1=fbm(4,7,.55,seed=61);n2=fbm(40,5,.62,seed=62);bl=fbm(90,4,.7,seed=63,ax=(1,.35));bl2=fbm(90,4,.7,seed=64,ax=(.35,1));g=np.maximum(bl,bl2);h=.5+.12*n1*.5+.16*g*.5;c=ramp(unit(n1*.5+g*.55),['#2f3a1c','#47552a','#5f6f38','#7a8547','#8b8c50']);d=unit(fbm(5,6,.55,seed=65),1.1,1.9)[...,None];c=c*(1-d)+ramp(unit(n2),['#4b3d2b','#6b5840','#7d6a50'])*d;save('Grass',c,h,.90-.05*unit(g),.03,16)
def bark():
    a=np.abs(fbm(7,6,.55,seed=71,ax=(1,.22)));n=fbm(50,5,.6,seed=72);h=np.clip(a*.55,0,1)**.7+.05*n*.5;c=ramp(np.clip(h*1.1,0,1),['#231a13','#43352a','#67574a','#85776a']);m=unit(fbm(3,5,seed=73),.4,2.)[...,None];c=c*(1-m*.6)+hexc('#56633a')*m*.6;save('Bark',c,h,.9+.0*h,.05,18)
def cloth():
    k=160;wx,wy=np.sin(2*np.pi*U*k),np.sin(2*np.pi*V*k);o=((np.floor(U*k*2)+np.floor(V*k*2))%2);w=np.where(o>0,np.abs(wx),np.abs(wy));n=fbm(20,6,.55,seed=81);h=.5+.35*w+.07*n*.5;c=ramp(unit(n*.7+(w-.5)),['#8d8d8d','#b5b5b5','#d2d2d2']);save('Cloth',c,h,.88-.05*w,.0035,5)
def leather():
    f1,e,i=vor(70,70,.9,91,.10);n=fbm(6,7,.55,seed=92);cr=np.clip(1-np.abs(fbm(10,6,.55,seed=93))*8,0,1);h=.55+.3*np.clip(e*2.2,0,1)+.08*n*.5-.25*cr;c=ramp(unit(n),['#6f6f6f','#a4a4a4','#c9c9c9']);c*=(1-.4*cr)[...,None];save('Leather',c,h,.52+.16*unit(n)+.12*cr,.006,8)
def fur():
    s=fbm(70,5,.7,seed=101,ax=(1,.10));l=fbm(9,5,.5,seed=102,ax=(1,.4));h=.5+.22*s*.5+.08*l;c=ramp(unit(s*.7+l*.5),['#7c7c7c','#a9a9a9','#cfcfcf','#e4e4e4']);save('Fur',c,h,.86+0*h,.012,8)
def water():
    a=fbm(5,6,.5,seed=111);save('Ripple',ramp(unit(a),['#777777','#888888']),.5+.2*a*.5,.05+0*a,.03,8)
F=dict(plaster=plaster,timber=timber,stone=stone,cobble=cobble,slate=slate,ground=ground,bark=bark,cloth=cloth,leather=leather,fur=fur,water=water)
for k in sys.argv[2:] or F:F[k]()
