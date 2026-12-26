"""Original props and plants for Octavia. blender -b -P world_props.py . Every prop has its pivot at ground centre, front = -Y."""
import sys,os,json,math,numpy as np
A=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,A);import bpy,kit
from kit import Part,rot
R=os.path.dirname(os.path.dirname(os.path.dirname(A)));W=R+'\\SourceArt\\World';OUT=W+'\\props';os.makedirs(OUT,exist_ok=True);kit.clear();rng=np.random.default_rng(77);pi=math.pi
def out(n,p,**k):ob=kit.to_mesh('SM_'+n,p,**k);kit.export([ob],f'{OUT}\\SM_{n}.fbx');kit.clear()
def arc(c,r,a0,a1,n=12,ax='xz'):
    t=np.linspace(a0,a1,n);z=np.zeros(n);x,y=c[0]+r*np.cos(t),r*np.sin(t);return np.stack([x,z+c[1],c[2]+y],-1) if ax=='xz' else np.stack([x,c[1]+y,z+c[2]],-1)
def lantern(p,x,y,z,s=1.):
    """six-sided iron lantern; glass is a separate glowing material"""
    p.lathe('iron',x,y,[(.02*s,z+.52*s),(.05*s,z+.5*s),(.05*s,z+.45*s),(.17*s,z+.37*s),(.19*s,z+.345*s),(.0,z+.34*s)],6);p.lathe('lamp',x,y,[(.075*s,z+.05*s),(.13*s,z+.34*s)],6);p.lathe('iron',x,y,[(.0,z-.04*s),(.05*s,z-.02*s),(.1*s,z+.03*s),(.1*s,z+.05*s),(.0,z+.05*s)],6)
    for i in range(6):a=i*pi/3;p.tube('iron',[(x+.08*s*math.cos(a),y+.08*s*math.sin(a),z+.04*s),(x+.138*s*math.cos(a),y+.138*s*math.sin(a),z+.35*s)],.009*s,5)
def lamppost():
    p=Part();p.box('stone',-.2,.2,-.2,.2,-.4,.28);p.lathe('iron',0,0,[(.11,.28),(.12,.34),(.07,.45),(.055,.6),(.05,1.2),(.065,1.24),(.045,1.3),(.036,2.9),(.055,2.94),(.03,3.0),(.02,3.3)],12)
    p.tube('iron',np.stack([np.zeros(12),-np.linspace(0,.55,12),3.0+.28*np.sin(np.linspace(0,pi*.95,12))],-1),.02,7);t=np.linspace(0,1.6*pi,14);p.tube('iron',np.stack([0*t,-.16-.09*(1-t/9)*np.cos(t),2.95-.09*(1-t/9)*np.sin(t)],-1),.012,6);p.tube('iron',[(0,-.55,3.02),(0,-.55,2.94)],.01,5);lantern(p,0,-.55,2.42);out('LampPost',p,smooth=('iron',))
def walllamp():
    p=Part();p.box('iron',-.06,.06,-.03,.0,-.2,.25);p.tube('iron',np.stack([np.zeros(10),-np.linspace(0,.45,10),.1+.16*np.sin(np.linspace(0,pi,10))],-1),.016,6);lantern(p,0,-.45,-.45,.85);out('WallLamp',p,smooth=('iron',))
def barrel(p,x,y,z,s=1.,lid=True):
    n=16;pr=[(.24,0),(.29,.16),(.315,.38),(.315,.5),(.29,.72),(.24,.88)]
    for i in range(n):
        a0,a1=2*pi*i/n+.012,2*pi*(i+1)/n-.012;v=[(x+s*r*math.cos(a),y+s*r*math.sin(a),z+s*h) for r,h in pr for a in(a0,a1)];p.add('wood2',v,[[2*k,2*k+1,2*k+3,2*k+2] for k in range(5)])
    for h,r in((.1,.275),(.24,.306),(.64,.306),(.78,.275)):p.lathe('iron',x,y,[(s*r,z+s*(h-.025)),(s*(r+.012),z+s*(h-.02)),(s*(r+.012),z+s*(h+.02)),(s*r,z+s*(h+.025))],24)
    if lid:
        for i in range(5):yy=-.2+i*.09;hw=math.sqrt(max(.0,.232**2-(yy+.02)**2));p.box('wood2',x-s*hw,x+s*hw,y+s*(yy-.042),y+s*(yy+.042),z+s*.8,z+s*.84)
def crate(p,x,y,z,s=.6,a=0):
    q=Part()
    for f in range(4):
        r=rot(f*pi/2);g=Part()
        for k in range(4):g.box('wood2',-s/2,s/2,-s/2,-s/2+.025,.02+k*s/4,.02+(k+1)*s/4-.015)
        for xx in(-s/2+.04,s/2-.04):g.box('wood2',xx-.04,xx+.04,-s/2-.022,-s/2,0,s)
        q.merge(g,(0,0,0),r)
    for k in range(4):q.box('wood2',-s/2,s/2,-s/2+k*s/4+.01,-s/2+(k+1)*s/4-.01,.03,.05)
    p.merge(q,(x,y,z),rot(a))
def barrels():p=Part();barrel(p,0,0,0);barrel(p,.7,.12,0,.92);barrel(p,.33,-.5,0,.78);out('Barrels',p);p=Part();barrel(p,0,0,0);out('Barrel',p)
def crates():
    p=Part();crate(p,0,0,0,.7,.1);crate(p,.78,.05,0,.6,-.2);crate(p,.25,.02,.71,.5,.4);out('Crates',p,extra=None)
    p=Part();crate(p,0,0,0,.62,0)
    for i in range(34):a,r=rng.uniform(0,2*pi),.23*math.sqrt(rng.random());q=.055;p.lathe('cloth',r*math.cos(a),r*math.sin(a),[(0,.50+i*.004),(q,.53+i*.004),(q*.9,.58+i*.004),(0,.605+i*.004)],9,np.full(36,rng.random()))
    out('FruitCrate',p,smooth=('cloth',))
def sacks():
    p=Part()
    for x,y,z,a in((0,0,0,0),(.5,.1,0,.5),(.22,.03,.3,1.2)):
        t=np.linspace(0,2*pi,15)[:-1];v=[]
        for h,r in((0,.2),(.06,.27),(.2,.29),(.34,.24),(.42,.11),(.47,.07),(.53,.11)):v+=[(x+r*math.cos(q+a)*(1+.07*math.sin(3*q+h*9)),y+.8*r*math.sin(q+a),z+h*.95) for q in t]
        i_=np.arange(7*14).reshape(7,14);p.add('cloth',v,np.stack([i_[:-1],np.roll(i_,-1,1)[:-1],np.roll(i_,-1,1)[1:],i_[1:]],-1).reshape(-1,4),np.full(98,.12))
    out('Sacks',p,smooth=('cloth',))
def wheel(p,x,y,z,r=.45,ax=0):
    q=Part();n=18
    for i in range(n):
        a0,a1=2*pi*i/n,2*pi*(i+1)/n;v=[(rr*math.cos(a),yy,rr*math.sin(a)) for yy in(-.035,.035) for rr in(r-.07,r) for a in(a0,a1)];q.add('wood2',v,[[0,1,3,2],[6,7,5,4],[2,3,7,6],[5,4,0,1][::-1]])
    q.lathe('iron',0,0,[(.0,0),(.0,0)],4) if False else None
    for i in range(8):a=i*pi/4;q.beam('wood2',(.06*math.cos(a),.06*math.sin(a)),((r-.06)*math.cos(a),(r-.06)*math.sin(a)),.05,-.022,.022)
    q.tube('wood2',[(0,-.11,0),(0,.11,0)],.075,10);p.merge(q,(x,y,z),rot(ax))
def cart():
    p=Part()
    for k in range(6):p.box('wood2',-.42+k*.142,-.42+k*.142+.132,-1.0,.9,.62,.66)
    for s in(-1,1):
        for k in range(2):p.box('wood2',s*.45-.015,s*.45+.015,-1,.9,.68+k*.15,.68+k*.15+.13)
        for y in(-.95,0,.85):p.box('wood2',s*.47-.03,s*.47+.03,y-.035,y+.035,.55,1.0)
        p.beam('wood2',(0,0),(0,0),.05,0,0);p.tube('wood2',[(s*.36,-1.0,.6),(s*.32,-2.1,.72)],.033,8);wheel(p,s*.58,.15,.46,.46,pi/2)
    p.tube('iron',[(-.6,.15,.46),(.6,.15,.46)],.03,8);p.box('wood2',-.4,-.34,-1.0,-.94,0,.62);p.box('wood2',.34,.4,-1.0,-.94,0,.62)
    for i in range(40):
        a=rng.uniform(0,pi);L_=rng.uniform(.3,.55);c=np.array([rng.uniform(-.3,.3),rng.uniform(-.8,.7),.72+rng.random()*.35]);d=np.array([math.cos(a),math.sin(a),rng.uniform(-.2,.3)])*L_;[p.tube('leaf',[c-d+e,c+e*.7,c+d+e],[.012,.014,.004],3,False,np.full(9,.93)) for e in rng.normal(0,.06,(5,3))]
    out('HandCart',p)
def canopy(p,w,d,z0,z1,col,stripes=8,sc=.12):
    n=stripes*4;m=8
    for s in range(stripes):
        x=np.linspace(-w/2+w*s/stripes,-w/2+w*(s+1)/stripes,5);t=np.linspace(0,1,m);X,TT=np.meshgrid(x,t,indexing='ij');Y=-d/2+d*TT;Z=z0+(z1-z0)*TT-sc*np.sin(pi*TT)*(.7+.3*np.sin(X*9))-.04*np.abs(np.sin((X+w/2)/w*pi*4));v=np.stack([X,Y,Z],-1).reshape(-1,3);k=np.arange(5*m).reshape(5,m);f=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,4);c=np.full(len(v),col if s%2 else .02);p.add('cloth',v,f,c);p.add('cloth',v-[0,0,.012],f[:,::-1],c)
        q=np.linspace(0,1,5);dr=.24*np.sqrt(np.clip(1-(2*q-1)**2,0,1))+.06;e=np.stack([X[:,0],Y[:,0],Z[:,0]],-1);g=e-np.stack([0*dr,0*dr+.02,dr],-1);v=np.concatenate([e,g]);f=np.array([[i,5+i,6+i,1+i] for i in range(4)]);p.add('cloth',v,f,np.full(10,col if s%2 else .02));p.add('cloth',v+[0,.008,0],f[:,::-1],np.full(10,col if s%2 else .02))
def stall(nm,col,goods):
    p=Part();w,d=2.6,1.7
    for x in(-w/2+.08,w/2-.08):
        for y,h in((-d/2+.05,2.15),(d/2-.05,2.6)):p.box('wood2',x-.05,x+.05,y-.05,y+.05,-.1,h)
    for y,h in((-d/2+.05,2.1),(d/2-.05,2.55)):p.box('wood2',-w/2,w/2,y-.04,y+.04,h-.08,h)
    for k in range(5):p.box('wood2',-w/2+.05,w/2-.05,-d/2+.1+k*.19,-d/2+.1+k*.19+.18,.86,.9)
    for k in range(9):p.box('wood2',-w/2+.08+k*.273,-w/2+.08+k*.273+.255,-d/2+.12,-d/2+.15,.1,.86)
    canopy(p,w+.5,d+.7,2.12,2.75,col);lantern(p,w/2-.35,-d/2+.1,1.62,.8);p.tube('iron',[(w/2-.35,-d/2+.1,2.05),(w/2-.35,-d/2+.1,2.14)],.008,4)
    if goods=='bread':
        for i in range(26):x,y=-1.1+(i%9)*.27,-.62+(i//9)*.26;L_=.11;p.tube('cloth',[(x-L_,y,.93),(x-L_*.6,y,.955),(x,y,.965),(x+L_*.6,y,.955),(x+L_,y,.93)],[.01,.05,.058,.05,.01],8,True,np.full(40,.55+.05*rng.random()))
    elif goods=='fruit':
        for b in range(4):
            x=-1.05+b*.6;p.box('wood2',x-.02,x+.5,-.7,-.2,.9,1.02)
            for i in range(26):xx,yy=x+.05+(i%5)*.095,-.63+(i//5%5)*.085;r=.045;zz=1.02+.03*rng.random();p.lathe('cloth',xx,yy,[(0,zz-r),(r*.9,zz-r*.5),(r,zz),(r*.8,zz+r*.6),(0,zz+r*.8)],8,np.full(40,[.2,.33,.42,.62][b]))
    else:
        for i in range(12):x,y=-1.1+(i%6)*.42,-.58+(i//6)*.34;h=rng.uniform(.16,.34);r=rng.uniform(.06,.1);p.lathe('cloth',x,y,[(0,.9),(r*.7,.9),(r,.9+h*.4),(r*.5,.9+h*.75),(r*.35,.9+h*.85),(r*.5,.9+h),(r*.4,.9+h)],12,np.full(84,rng.choice([.08,.47,.72,.8])))
    out('Stall_'+nm,p,smooth=('cloth',))
def boat():
    p=Part();n=17;s=np.linspace(-1,1,n);W_=.62*np.power(np.clip(1-np.abs(s)**2.4,0,1),.75)+.015;ke=-.18+.55*np.abs(s)**3.2;gu=.34+.62*np.abs(s)**3;sec=np.linspace(0,1,7)
    def shell(off,fl):
        v=[]
        for i in range(n):
            for sd in(-1,1):
                for q in sec:a=q*pi/2;v.append((sd*max(W_[i]-off,.004)*math.sin(a)**.8,s[i]*(2.45-off),ke[i]+off+(gu[i]-ke[i]-off)*(1-math.cos(a))))
        k=np.arange(n*14).reshape(n,2,7)
        for sd in(0,1):
            f=np.stack([k[:-1,sd,:-1],k[1:,sd,:-1],k[1:,sd,1:],k[:-1,sd,1:]],-1)
            for j in range(6):q=f[:,j];q=q if (sd==1)!=fl else q[:,::-1];ids=np.unique(q);mp={o:e for e,o in enumerate(ids)};p.add('wood2',np.array(v)[ids],np.vectorize(mp.get)(q))
    shell(0,False);shell(.035,True)
    for sd in(-1,1):p.tube('wood2',np.stack([sd*W_,s*2.45,gu+.01],-1),.032,6)
    for y,w in((-1.2,.5),(0,.6),(1.2,.5)):p.box('wood2',-w,w,y-.13,y+.13,.16,.2)
    p.tube('wood2',[(0,-2.42,.9),(0,-2.62,1.35)],[.04,.025],8);p.tube('wood2',[(.35,-1.6,.42),(.2,1.7,.5)],.022,7);p.box('wood2',.17,.25,1.6,2.1,.49,.51)
    p.tube('iron',arc((0,-2.55,1.05),.09,0,2*pi,12),.01,5,False);lantern(p,0,-2.62,.94,.7);out('Boat',p,smooth=('wood2',))
def bench():
    p=Part()
    for x in(-.75,.75):p.box('stone',x-.1,x+.1,-.2,.2,-.1,.42)
    for k in range(3):p.box('wood2',-.95,.95,-.21+k*.145,-.21+k*.145+.13,.42,.475)
    out('Bench',p)
def nook():
    """sheltered seat: curved stone back, timber bench, open towards -Y"""
    p=Part();r=2.55;t=np.linspace(pi*.09,pi*.91,24)
    for z in range(5):
        for i in range(23):
            o=.5 if z%2 else 0;a0,a1=t[i]+o*(t[1]-t[0]),min(t[i]+(1+o)*(t[1]-t[0]),t[-1]);j=rng.uniform(-.02,.02);A=[(R0*math.cos(a),R0*math.sin(a)) for R0 in(r+j,r+.42) for a in(a0+.006,a1-.006)];zz=-.3+z*.31;p.add('stone',[(*A[k],h) for h in(zz,zz+.302) for k in(0,1,3,2)],[[1,0,3,2],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
    for i in range(23):A=[(R0*math.cos(a),R0*math.sin(a)) for R0 in(r-.07,r+.49) for a in(t[i],t[i+1])];p.add('stone',[(*A[k],h) for h in(1.25,1.36) for k in(0,1,3,2)],[[1,0,3,2],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
    for k in range(3):
        for i in range(2,21):R0=r-.16-k*.16;A=[(rr*math.cos(a),rr*math.sin(a)) for rr in(R0-.145,R0) for a in(t[i]+.002,t[i+1]-.002)];p.add('wood2',[(*A[j],h) for h in(.42,.47) for j in(0,1,3,2)],[[1,0,3,2],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
    for i in(3,8,14,19):a=t[i];q=Part();q.box('stone',-.1,.1,-.24,.24,-.1,.42);p.merge(q,((r-.36)*math.cos(a),(r-.36)*math.sin(a),0),rot(a+pi/2))
    out('Nook',p)
def flags():
    """bunting: 1 m unit strip along X; the game bends it between houses"""
    p=Part()
    for i in range(3):
        x=-.5+(i+.5)/3;w,h=.115,.36;v=np.array([(x-w,0,0),(x+w,0,0),(x+w*.55,.012,-h*.5),(x,.0,-h),(x-w*.55,-.012,-h*.5)]);c=np.full(5,(i+.5)/3)
        p.add('cloth',v,[[0,4,2,1],[4,3,2,2]],c);p.add('cloth',v+[0,.004,0],[[1,2,4,0],[2,3,4,4]],c)
    p.tube('cloth',[(-.5,0,0),(.5,0,0)],.008,4,False,np.full(8,.1));out('Bunting',p)
def sign():
    for n,c in(('A',.33),('B',.47),('C',.72)):
        p=Part();p.box('iron',-.03,.03,-.02,0,-.25,.12);p.tube('iron',[(0,0,.06),(0,-.95,.06)],.018,7);t=np.linspace(0,1.7*pi,16);p.tube('iron',np.stack([0*t,-.28-.2*(1-t/8)*np.cos(t),-.13-.17*(1-t/8)*np.sin(t)],-1),.011,6)
        for y in(-.3,-.8):p.tube('iron',[(0,y,.05),(0,y,-.12)],.007,4)
        th=np.linspace(0,2*pi,25)[:-1];sh=lambda a:(.31 if n=='A' else .28)*(1+(.10*math.cos(6*a) if n=='B' else (.0 if n=='A' else .14*abs(math.cos(2*a)))));v=[(x,-.55+sh(a)*math.cos(a),-.43+sh(a)*math.sin(a)*1.05) for x in(-.025,.025) for a in th];p.add('wood2',v+[(-.025,-.55,-.43),(.025,-.55,-.43)],[[48,(i+1)%24,i,i] for i in range(24)]+[[49,24+i,24+(i+1)%24,24+(i+1)%24] for i in range(24)]+[[i,(i+1)%24,24+(i+1)%24,24+i] for i in range(24)])
        for s in(-1,1):
            if n=='A':[p.tube('cloth',[(s*.034,-.55+.02*k,-.6),(s*.034,-.55+.1*k,-.4),(s*.034,-.55+.13*k,-.25)],[.012,.03,.006],6,True,np.full(18,c)) for k in(-1,0,1)]
            elif n=='B':p.tube('cloth',np.stack([np.full(20,s*.034),-.55+.14*np.cos(np.linspace(0,2*pi,20)),-.43+.14*np.sin(np.linspace(0,2*pi,20))],-1),.022,6,False,np.full(120,c));p.lathe('cloth',s*.0,-.55,[(0,-.47),(.05,-.43),(0,-.39)],8,np.full(24,c))
            else:p.tube('cloth',[(s*.034,-.72,-.48),(s*.034,-.62,-.36),(s*.034,-.55,-.46),(s*.034,-.48,-.36),(s*.034,-.38,-.48)],.02,6,True,np.full(30,c))
        out('Sign_'+n,p,smooth=('iron','cloth'))
def well():
    p=Part()
    for z in range(4):
        for i in range(14):a0,a1=2*pi*(i+(z%2)*.5)/14+.01,2*pi*(i+1+(z%2)*.5)/14-.01;A=[(r*math.cos(a),r*math.sin(a)) for r in(.78,1.12+rng.uniform(-.02,.02)) for a in(a0,a1)];p.add('stone',[(*A[k],h) for h in(z*.23-.1,z*.23+.12) for k in(0,1,3,2)],[[1,0,3,2],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
    for s in(-1,1):p.box('wood2',s*.98-.08,s*.98+.08,-.08,.08,.7,2.35);p.beam('wood2',(s*.98,1.7),(s*.45,2.25),.1,-.05,.05,.1*s)
    p.tube('wood2',[(-1.05,0,1.75),(1.05,0,1.75)],.09,12);p.tube('wood2',[(0,0,1.7),(0,0,1.05)],.012,5);barrel(p,0,0,.72,.42,False)
    for s in(-1,1):
        for k in range(6):
            for x in np.arange(-1.3,1.25,.26):y0=s*(1.0-k*.17);y1=s*(1.0-(k+1.2)*.17);z0=2.05+k*.13;z1=2.05+(k+1.2)*.13;v=[(x,y0,z0+.05),(x+.245,y0,z0+.05),(x+.245,y1,z1+.02),(x,y1,z1+.02),(x,y0,z0),(x+.245,y0,z0)];f=[[0,1,2,3],[4,5,1,0]];p.add('tile',v,f if s<0 else [q[::-1] for q in f])
    p.add('stone',[(.78*math.cos(a),.78*math.sin(a),.25) for a in np.linspace(0,2*pi,17)[:-1]],[[0,i,i+1,i+1] for i in range(1,15)]);out('Well',p)
def pots():
    p=Part();p.lathe('cloth',0,0,[(0,0),(.16,0),(.24,.28),(.25,.34),(.22,.34),(.2,.28),(0,.27)],16,np.full(112,.55));plant(p,0,0,.27,.26,60,True);out('Pot',p,smooth=('cloth',))
    p=Part();p.box('wood2',-.5,.5,-.2,.0,-.2,.0);
    for x in(-.4,.4):p.box('wood2',x-.03,x+.03,-.18,0,-.34,-.2)
    for x in np.linspace(-.42,.42,7):plant(p,x,-.1,-.02,.15,34,True)
    out('FlowerBox',p)
def leafcard(p,c,d,u,L_,w,col,m='leaf'):
    """one folded leaf: 4 triangles, real geometry"""
    d=d/np.linalg.norm(d);s=np.cross(d,u);s/=np.linalg.norm(s)+1e-9;n=np.cross(s,d);v=[c,c+d*L_*.45+s*w-n*w*.35,c+d*L_-n*L_*.18,c+d*L_*.45-s*w-n*w*.35,c+d*L_*.5+n*w*.12];p.add(m,v,[[0,1,4,4],[1,2,4,4],[2,3,4,4],[3,0,4,4]],np.full(5,col))
def flower(p,c,r,col):
    n=5;t0=rng.uniform(0,6)
    for i in range(n):a=t0+2*pi*i/n;d=np.array([math.cos(a),math.sin(a),.5]);leafcard(p,c,d,np.array([0,0,1.]),r,r*.42,col)
def plant(p,x,y,z,r,n,fl):
    for i in range(n):a=rng.uniform(0,2*pi);e=rng.uniform(.1,1.2);d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]);c=np.array([x,y,z])+d*r*rng.uniform(.1,.8);leafcard(p,c,d+rng.normal(0,.3,3),np.array([0,0,1.]),r*.42,r*.11,rng.uniform(.25,.5))
    if fl:
        k=rng.choice([.62,.72,.82,.92])
        for i in range(max(5,n//7)):a=rng.uniform(0,2*pi);e=rng.uniform(.4,1.3);d=np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)]);flower(p,np.array([x,y,z])+d*r*rng.uniform(.75,1.05),r*.22,k+rng.uniform(-.03,.03))
def branch(p,P,d,L_,r,lv,tips,mx=4,bend=.25,up=.15,sp=(3,5)):
    n=7 if lv<2 else 5;pts=[np.array(P,float)];d=np.array(d,float)
    for i in range(n):d=d+rng.normal(0,bend/n**.5,3)+np.array([0,0,up/n]);d/=np.linalg.norm(d);pts.append(pts[-1]+d*L_/n)
    pts=np.array(pts);p.tube('bark',pts,r*np.linspace(1,.42 if lv<mx else .15,n+1),max(4,9-2*lv),False)
    if lv>=mx-1:tips+=[(pts[j],d.copy()) for j in range(1,n+1)]
    if lv<mx:
        for k in range(rng.integers(*sp)):
            u=rng.uniform(.35,1.) if lv else rng.uniform(.45,1.);j=min(int(u*n),n-1);a=rng.uniform(0,2*pi);s=np.cross(d,[math.cos(a),math.sin(a),.1]);s/=np.linalg.norm(s)+1e-9;branch(p,pts[j]+(pts[j+1]-pts[j])*(u*n-j if u*n-j<1 else .9),d*.62+s*rng.uniform(.55,.95),L_*rng.uniform(.55,.75),r*rng.uniform(.42,.58),lv+1,tips,mx,bend*1.15,up,sp)
def tree(nm,h,r,col,nl,mx=3,up=.25,seed=1,ls=.16):
    global rng;rng=np.random.default_rng(seed);p=Part();tips=[];branch(p,(0,0,-.3),(rng.normal(0,.05),rng.normal(0,.05),1),h*.55,r,0,tips,mx,.22,up,(4,7))
    for i in range(6):a=i*pi/3+rng.uniform(-.3,.3);p.tube('bark',[(0,0,.35),(r*1.1*math.cos(a),r*1.1*math.sin(a),.12),(r*3*math.cos(a),r*3*math.sin(a),-.12)],[r*.6,r*.42,r*.1],6,False)
    T_=[tips[i] for i in rng.integers(0,len(tips),nl)]
    for c,d in T_:q=rng.normal(0,1,3);q/=np.linalg.norm(q);leafcard(p,c+q*rng.uniform(.0,.5),q+d*.4-np.array([0,0,.3]),rng.normal(0,.35,3)+np.array([0,0,1.]),ls*rng.uniform(.7,1.3),ls*.3,np.clip(col+rng.normal(0,.035),0,1))
    out('Tree_'+nm,p,smooth=('bark',))
def conifer(nm,h,seed):
    global rng;rng=np.random.default_rng(seed);p=Part();p.tube('bark',[(0,0,-.4),(.05,0,h*.5),(0,.04,h)],[h*.022,h*.013,.015],8,False);z=h*.14
    while z<h*.985:
        R0=(h-z)*.24+.12;k=int(6+R0*2.2)
        for i in range(k):
            a=2*pi*i/k+rng.uniform(-.3,.3);L_=R0*rng.uniform(.75,1.1);d=np.array([math.cos(a),math.sin(a),0]);pts=np.array([[*(d[:2]*L_*u),z+L_*(.12*u-.42*u*u)] for u in(0,.35,.7,1.)]);p.tube('bark',pts,[.022*L_+.006,.014*L_,.008*L_,.003],4,False)
            for u in np.arange(.12,1.02,.09/max(L_,.5)**.5):
                c=np.array([np.interp(u,(0,.35,.7,1.),pts[:,j]) for j in range(3)]);s=np.array([-d[1],d[0],0])
                for g in(-1,1):leafcard(p,c,s*g+d*.75-np.array([0,0,.32]),np.array([0,0,1.]),L_*.30*(1.12-u*.7)+.08,.045+.012*L_,np.clip(.12+rng.normal(0,.03),0,1))
        z+=.2+R0*.16
    out('Conifer_'+nm,p,smooth=('bark',))
def blade3(p,b,t,H,k,w,c0,tw):
    """one grass blade: 5 rows, folded along its midrib, thinning to a point. Vertex R = hue, B (height) drives dry tips and light bleed"""
    d=np.array([math.cos(t),math.sin(t),0]);v=[]
    for j,u in enumerate((0,.3,.58,.82,1.)):
        q=t+tw*u;sd=np.array([-math.sin(q),math.cos(q),0])*w*(1-u**1.7)*(.75 if j==0 else 1);c=b+d*k*u**1.9+np.array([0,0,H*(u-.32*(k/H)*u*u)]);n=d*w*.55*(1-u);v+=[c-sd,c-n,c+sd] if j<4 else [c]
    f=[]
    for j in range(3):a=3*j;f+=[[a,a+1,a+4,a+3],[a+1,a+2,a+5,a+4]]
    f+=[[9,10,12,12],[10,11,12,12]];p.add('leaf',v,f,np.full(13,c0))
def grass():
    global rng
    for nm,n,h,R0,s,seed,fl in(('A',150,.24,.36,5,3,0),('B',120,.44,.38,6,12,0),('C',130,.15,.36,7,0,1)):
        rng=np.random.default_rng(s);p=Part()
        for i in range(n):
            a,rr=rng.uniform(0,2*pi),R0*rng.random()**.62;b=np.array([rr*math.cos(a),rr*math.sin(a),-.02]);H=h*np.clip(rng.normal(1,.26),.4,1.7);blade3(p,b,a+rng.normal(0,.9),H,H*rng.uniform(.12,.75),rng.uniform(.0016,.0034),np.clip(rng.normal(.42,.10),.15,.62),rng.normal(0,.7))
        for i in range(seed): # seed heads
            a,rr=rng.uniform(0,2*pi),R0*rng.random();x,y=rr*math.cos(a),rr*math.sin(a);H=h*rng.uniform(1.35,1.8);l=rng.normal(0,.06,2);P=np.array([[x+l[0]*u*u,y+l[1]*u*u,H*u] for u in np.linspace(0,1,6)]);p.tube('leaf',P,.0009,3,False,np.full(18,.66))
            for j in range(16):u=.72+.28*j/16;c=np.array([np.interp(u,np.linspace(0,1,6),P[:,k]) for k in range(3)]);q=j*2.4;d=np.array([math.cos(q)*.5,math.sin(q)*.5,.85]);leafcard(p,c,d,np.array([0,0,1.]),.015,.0024,.70)
        if fl:
            for i in range(26): # clover
                a,rr=rng.uniform(0,2*pi),R0*math.sqrt(rng.random());x,y=rr*math.cos(a),rr*math.sin(a);z=rng.uniform(.04,.10);[leafcard(p,np.array([x,y,z]),np.array([math.cos(q),math.sin(q),.12]),np.array([0,0,1.]),.017,.0072,.33) for q in np.arange(3)*2.094+rng.random()]
            for i in range(8): # daisies
                a,rr=rng.uniform(0,2*pi),R0*rng.random();x,y=rr*math.cos(a),rr*math.sin(a);H=rng.uniform(.11,.2);t=rng.normal(0,.02,2);p.tube('leaf',[(x,y,0),(x+t[0]*.4,y+t[1]*.4,H*.6),(x+t[0],y+t[1],H)],.0010,3,False,np.full(9,.40));c=np.array([x+t[0],y+t[1],H])
                for q in np.arange(13)*2*pi/13:leafcard(p,c,np.array([math.cos(q),math.sin(q),.10+.05*math.sin(3*q)]),np.array([0,0,1.]),.0125,.0021,.965)
                p.lathe('leaf',c[0],c[1],[(.0036,H-.0005),(.0034,H+.0014),(.0,H+.0026)],7,np.full(21,.825))
        out('Grass_'+nm,p)
    rng=np.random.default_rng(9);p=Part()
    for i in range(40):
        a,rr=rng.uniform(0,2*pi),.22*math.sqrt(rng.random());b=np.array([rr*math.cos(a),rr*math.sin(a),-.5]);d=np.array([math.cos(a),math.sin(a),0]);sd=np.array([-d[1],d[0],0])*.012;H=rng.uniform(1.2,2.0);v=[]
        for u in(0,.35,.7,1.):q=b+d*.35*u*u+[0,0,H*u];v+=[q-sd*(1-u*.9),q+sd*(1-u*.9)]
        p.add('leaf',v,[[0,1,3,2],[2,3,5,4],[4,5,7,6]],np.full(8,rng.uniform(.3,.5)))
    out('Reeds',p)
def ivy():
    global rng
    for nm,w,h,s,fl in(('A',1.7,2.6,11,0),('B',2.6,1.5,12,0),('C',1.6,1.7,13,1)):
        rng=np.random.default_rng(s);p=Part();C=[]
        for i in range(9):
            x=rng.uniform(-w*.3,w*.3);P=[np.array([x,-.03,0. if nm!='C' else h])]
            for j in range(13):P.append(P[-1]+np.array([rng.normal(0,w*.05),rng.normal(0,.006),(h/13 if nm!='C' else -h/13)*rng.uniform(.5,1.25)]))
            P=np.array(P);P[:,0]=np.clip(P[:,0],-w/2,w/2);p.tube('bark',P,np.linspace(.011,.003,14),4,False);C+=list(P[1:])
        C=np.array(C)
        for i in range(620):c=C[rng.integers(len(C))]+np.array([rng.normal(0,.15),-abs(rng.normal(0,.045)),rng.normal(0,.13)]);d=np.array([rng.normal(0,.6),-.55,-.8+rng.normal(0,.4)]);leafcard(p,c,d,np.array([0,-1,.3]),rng.uniform(.06,.115),rng.uniform(.028,.045),rng.uniform(.18,.42))
        if fl:
            for i in range(130):c=C[rng.integers(len(C))]+np.array([rng.normal(0,.17),-.08-abs(rng.normal(0,.05)),rng.normal(0,.13)]);flower(p,c,.042,.75+rng.uniform(-.04,.04))
        out('Ivy_'+nm,p)
def bush():
    global rng;rng=np.random.default_rng(15)
    for nm,fl in(('A',0),('B',1)):
        p=Part()
        for i in range(1500):q=rng.normal(0,1,3);q/=np.linalg.norm(q);q[2]=abs(q[2]);c=q*np.array([.62,.55,.62])*rng.uniform(.72,1.02)*(1+.12*math.sin(5*q[0]+3*q[1]));leafcard(p,c,q+rng.normal(0,.5,3),np.array([0,0,1.]),.1,.034,rng.uniform(.22,.42))
        if fl:
            for i in range(120):q=rng.normal(0,1,3);q/=np.linalg.norm(q);q[2]=abs(q[2]);flower(p,q*np.array([.65,.58,.66])*1.03,.05,.7+rng.uniform(-.05,.05))
        out('Bush_'+nm,p)
def rock():
    global rng;rng=np.random.default_rng(16)
    for k in range(2):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5);o=bpy.context.object;V=np.array([v.co for v in o.data.vertices]);F=np.array([list(q.vertices)+[q.vertices[2]] for q in o.data.polygons]);d=np.ones(len(V))
        for i in range(26):n=rng.normal(0,1,3);n/=np.linalg.norm(n);h=rng.uniform(.62,.93);d=np.minimum(d,np.where(V@n>1e-3,h/np.maximum(V@n,1e-3),9))
        V=V*d[:,None]*np.array([1.,.8,.62])+.012*np.sin(V*21);bpy.data.objects.remove(o);p=Part();p.add('stone',V,F,np.full(len(V),.4));out('Rock_%d'%k,p,smooth=('stone',))
def misc():
    p=Part()
    for i in range(9):p.box('wood2',-1.0+i*.25-.045,-1.0+i*.25+.045,-.012,.012,-.1,.85+.05*(i%2))
    for z in(.25,.65):p.box('wood2',-1.12,1.12,.012,.05,z-.04,z+.04)
    out('Fence',p);p=Part();p.tube('wood2',[(0,0,-1.6),(0,0,.75)],.09,10);p.tube('cloth',np.stack([.1*np.cos(np.linspace(0,6*pi,40)),.1*np.sin(np.linspace(0,6*pi,40)),np.linspace(.4,.52,40)],-1),.016,5,False,np.full(200,.12));out('Mooring',p,smooth=('wood2',))
    p=Part()
    for k,c in enumerate((.02,.33,.47)):
        x=np.linspace(-.9+k*.62,-.9+k*.62+.55,7);t=np.linspace(0,1,8);X,TT=np.meshgrid(x,t,indexing='ij');v=np.stack([X,.03*np.sin(X*17+TT*4)*TT,-.8*TT-.02],-1).reshape(-1,3);k_=np.arange(56).reshape(7,8);f=np.stack([k_[:-1,:-1],k_[1:,:-1],k_[1:,1:],k_[:-1,1:]],-1).reshape(-1,4);p.add('cloth',v,f,np.full(56,c));p.add('cloth',v+[0,.004,0],f[:,::-1],np.full(56,c))
    out('Laundry',p,smooth=('cloth',));p=Part();p.box('wood2',-.6,.6,-.4,.4,.72,.77)
    for x in(-.5,.5):
        for y in(-.3,.3):p.box('wood2',x-.04,x+.04,y-.04,y+.04,0,.72)
    p.lathe('cloth',.2,0,[(0,.77),(.05,.77),(.055,.88),(.045,.88),(.04,.79),(0,.79)],10,np.full(60,.12));lantern(p,-.2,.05,.81,.6)
    for s in(-1,1):p.lathe('wood2',0,s*.75,[(0,.45),(.18,.45),(.18,.41),(0,.41)],14);[p.tube('wood2',[(.1*math.cos(a),s*.75+.1*math.sin(a),.42),(.17*math.cos(a),s*.75+.17*math.sin(a),0)],.02,6) for a in(0,2.1,4.2)]
    out('Table',p)
def blade():
    p=Part();r=2.4
    for i in range(12):
        a=2*pi*i/12;q=Part();q.box('wood2',-.55,.55,-.03,.03,r-.35,r+.25);c,s=math.cos(a),math.sin(a);V=[]
        for m in('wood2',):
            for v,f,cc in zip(q.v[m],q.f[m],q.c[m]):w=v.copy();w[:,1]=v[:,1]*c-v[:,2]*s;w[:,2]=v[:,1]*s+v[:,2]*c;p.add(m,w,f,cc)
        for x in(-.45,.45):p.tube('wood2',[(x,0,0),(x,-r*s,r*c)],.045,6)
    for x in(-.45,.45):t=np.linspace(0,2*pi,37);p.tube('wood2',np.stack([0*t+x,r*np.cos(t),r*np.sin(t)],-1),.05,6,False)
    p.tube('wood2',[(-1.3,0,0),(1.3,0,0)],.12,12);out('MillWheel',p)
ONLY=os.environ.get('OCT_ONLY','').split()
L_=[lamppost,walllamp,barrels,crates,sacks,cart,lambda:stall('Bread',.33,'bread'),lambda:stall('Fruit',.47,'fruit'),lambda:stall('Pottery',.62,'pots'),boat,bench,nook,flags,sign,well,pots,grass,ivy,bush,rock,misc,blade,lambda:tree('A',9.5,.24,.36,15000,3,.25,1),lambda:tree('B',7.5,.2,.45,12000,3,.15,2),lambda:tree('C',6,.16,.68,11000,3,.1,3,.13),lambda:conifer('A',15,4),lambda:conifer('B',11,5),lambda:conifer('C',19,6)]
for f in L_:
    if not ONLY or f.__name__ in ONLY:f()
