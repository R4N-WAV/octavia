"""The in-game map: bold cut-paper look. Ink ground, bone streets, dark teal canal, ember Heart."""
import numpy as np,json
from PIL import Image,ImageDraw,ImageFilter
R='C:/Users/Ran/Desktop/Octavia/';z=np.load(R+'SourceArt/World/town.npz');S=10;W,H=2400,2000;yy,xx=np.mgrid[0:H,0:W];E=(xx+.5)/S;N=(H-yy-.5)/S
def smp(g):
    x=np.clip((E+8)*2,0,g.shape[1]-1.001);y=np.clip((N+8)*2,0,g.shape[0]-1.001);i,j=y.astype(int),x.astype(int);f,h=(y-i).astype('f4'),(x-j).astype('f4');return g[i,j]*(1-f)*(1-h)+g[i+1,j]*f*(1-h)+g[i,j+1]*(1-f)*h+g[i+1,j+1]*f*h
g,s,c=(smp(z[k]) for k in('ground','sdf','csdf'));lvl=np.floor((g+4)/1.6);im=np.zeros((H,W,3),'f4');im[:]=np.array([31,34,27]);im+=(lvl[...,None]*np.array([3.2,3.4,2.4]));edge=np.zeros((H,W),bool);edge[1:,1:]=(lvl[1:,1:]!=lvl[:-1,1:])|(lvl[1:,1:]!=lvl[1:,:-1]);im[edge]*=.72
def lay(m,col,a=1.):
    global im;m=np.clip(m,0,1)[...,None]*a;im=im*(1-m)+np.array(col,'f4')*m
lay(1-(c+.35)*3,(12,12,11));lay(-c*3,(38,92,92));lay(-(c+1.6)*2,(48,112,108));lay(1-(s-.2)*3,(14,13,11));lay(-s*3+.5,(206,184,146))
I=Image.fromarray(np.clip(im,0,255).astype('u1'));d=ImageDraw.Draw(I);h=z['houses'];print('house row',h[0].round(2))
import collections
T=json.load(open(R+'SourceArt/World/town.json'));print({k:(type(v).__name__,len(v) if hasattr(v,'__len__') else v) for k,v in T.items()})
P=lambda e,n:(e*S,H-n*S)
def box(e,n,w,dp,a,col,o=(12,11,10)):
    a=np.radians(a);u=np.array([np.cos(a),np.sin(a)])*w/2;v=np.array([-np.sin(a),np.cos(a)])*dp/2;q=[P(*(np.array([e,n])+x*u+y*v)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];d.polygon(q,fill=col,outline=o);d.line(q+[q[0]],fill=o,width=5)
for k,r in enumerate(h):box(r[0],r[1],r[6],r[7],float(np.degrees(np.arctan2(r[3],r[2]))),[(126,64,40),(143,78,48),(108,54,36),(96,72,54)][k%4])
for k,v in json.load(open(R+'Repo/Content/Data/town.json'))['landmarks'].items():box(*v['box'],(214,150,74))
x,y=P(118,98);gl=Image.new('L',(W,H));ImageDraw.Draw(gl).ellipse((x-90,y-90,x+90,y+90),fill=255);gl=gl.filter(ImageFilter.GaussianBlur(46));I=Image.composite(Image.new('RGB',(W,H),(255,96,24)),I,gl);d=ImageDraw.Draw(I);d.ellipse((x-34,y-34,x+34,y+34),fill=(255,196,112),outline=(255,90,20),width=10)
d.rectangle((0,0,W-1,H-1),outline=(214,196,160),width=16);d.rectangle((26,26,W-27,H-27),outline=(214,196,160),width=4);I=I.resize((2048,1707),Image.LANCZOS).resize((2048,2048),Image.LANCZOS);I.save(R+'SourceArt/Textures/T_Map.png');I.resize((900,750)).save(R+'Local/Temp/map.jpg')
