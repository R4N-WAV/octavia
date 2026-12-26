"""House shape language approved as G02.form.houses rev 2. Imported by world_town.py, which supplies Part."""
import math,numpy as np
Part=None
def band(p,x0,x1,z,h,n,y=0,sill=True,room=0):
    """a run of n leaded lights in one timber frame. room: how far the head may rise if the ground outside is high. Returns the sill and height built, None if left out"""
    p.box('glass',x0,x1,y-.02,y+.04,z,z+h);w=(x1-x0)/n
    for i in range(n+1):x=x0+w*i;p.box('timber',x-.05,x+.05,y-.1,y+.05,z-.05,z+h+.05)
    p.box('timber',x0-.12,x1+.12,y-.2,y+.05,z-.12,z-.02);p.box('timber',x0-.1,x1+.1,y-.14,y+.05,z+h,z+h+.1)
    for i in range(n):
        for j in range(1,3):x=x0+w*(i+j/3);p.box('timber',x-.012,x+.012,y-.04,y+.02,z,z+h)
    for j in range(1,4):zz=z+h*j/4;p.box('timber',x0,x1,y-.038,y+.02,zz-.012,zz+.012)
    return z,h
def face(W,z,sh,st,rng,near,win=True):
    """one storey of timber wall on the plane y=0, outward is -y"""
    p=Part();yb=(-.045,.06);p.beam('timber',(0,z+.13),(W,z+.13),.26,-.09,.08);p.beam('timber',(0,z+sh-.09),(W,z+sh-.09),.18,*yb)
    for x in(.1,W-.1):p.beam('timber',(x,z+.2),(x,z+sh-.1),.2,-.08,.08)
    if W<1.4:return p
    rail=z+.95
    if st=='band':
        n=max(3,int((W-.9)/.52));bw=min(n*.52,W-.6);x0=(W-bw)/2
        b=band(p,x0,x0+bw,rail+.08,sh-1.35,n) if win else 1
        p.beam('timber',(.1,rail),(W-.1,rail),.13,*yb)
        for x in np.arange(.45,W-.2,.42 if near else .9):p.beam('timber',(x,z+.24),(x,rail),.08,-.035,.05)
        for x in(x0-.05,x0+bw+.05):p.beam('timber',(x,z+.2),(x,z+sh-.1),.15,*yb)
        if b is None or b!=1 and b[0]>rail+.2: # window left out or raised: carry the studs up so the wall is not a blank patch
            for x in np.arange(.45,W-.2,.42 if near else .9):
                if x0<x<x0+bw:p.beam('timber',(x,rail),(x,b[0]-.12 if b else z+sh-.1),.08 if b else .12,-.035,.05)
    elif st=='close':
        n=max(1,round(W/2.8));c=[W*(i+.5)/n for i in range(n)]
        for x in np.arange(.6,W-.3,.62 if near else 1.0):
            if not win or all(abs(x-q)>.62 for q in c):p.beam('timber',(x,z+.2),(x,z+sh-.1),.12,-.035,.05)
            else:p.beam('timber',(x,z+.2),(x,rail),.12,-.035,.05)
        if win:
            for q in c:
                b=band(p,q-.52,q+.52,rail+.05,sh-1.3,2)
                if b is None or b[0]>rail+.2: # left out or raised: carry the studs up so the wall is not a blank patch
                    for x in np.arange(.6,W-.3,.62 if near else 1.0):
                        if abs(x-q)<=.62:p.beam('timber',(x,rail),(x,b[0]-.12 if b else z+sh-.1),.12,-.035,.05)
    else: # arch braces and crosses
        n=max(2,round(W/1.5));xs=np.linspace(.1,W-.1,n+1);p.beam('timber',(.1,rail),(W-.1,rail),.14,*yb);ph=rng.integers(0,2)
        for x in xs[1:-1]:p.beam('timber',(x,z+.2),(x,z+sh-.1),.16,*yb)
        for i in range(n):
            u,v_=xs[i],xs[i+1];m=(u+v_)/2
            if not(win and (i+ph)%2==0 and band(p,u+.17,v_-.17,rail+.08,sh-1.35,max(2,round((v_-u-.34)/.5)))): # no window here, or it was left out: braces
                for f0,f1 in((u,v_),(v_,u)):p.beam('timber',(f0,rail),(m,z+sh-.15),.13,*yb,.12*(1 if f1>f0 else -1))
            p.beam('timber',(u,z+.24),(v_,rail),.11,-.045,.05);p.beam('timber',(v_,z+.24),(u,rail),.11,-.044,.05)
    return p
CU=1.2
def roof(p,W,y0,y1,eave,rise,near,rng,over=.5,side=.5,sag=.1,barge=True):
    hw=W/2;q0=-side/hw;fz=lambda q:np.where(q>=0,rise*np.power(np.clip(q,0,1),CU),q*rise*.55);yo,ye=y0-over,y1+over*.6
    def surf(q,yy,f):q=np.asarray(q,float);yy=np.asarray(yy,float);return np.stack(np.broadcast_arrays(hw+f*hw*(1-q),yy,eave+fz(q)+.1-sag*np.sin(math.pi*np.clip((yy-yo)/(ye-yo),0,1))),-1)
    sl=math.hypot(hw*(1-q0),rise)
    for f in(-1,1):
        n,m=10,6;Q,Y=np.meshgrid(np.linspace(q0,1,n),np.linspace(yo,ye,m),indexing='ij');v=surf(Q,Y,f);k=np.arange(n*m).reshape(n,m);F_=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,4);p.add('tile',v.reshape(-1,3),F_);p.add('timber',(v-[0,0,.15]).reshape(-1,3),F_)
        if barge:
            for col,dy in((0,-.05),(m-1,.05)):
                for i in range(n-1):
                    A,B_=v[i,col],v[i+1,col];d=np.array([0,dy,0]);p.add('timber',[A+d+[0,0,.07],B_+d+[0,0,.07],B_+d-[0,0,.3],A+d-[0,0,.3],A-d+[0,0,.07],B_-d+[0,0,.07],B_-d-[0,0,.3],A-d-[0,0,.3]],[[0,1,2,3],[7,6,5,4],[0,4,5,1],[3,2,6,7]])
        nc=max(3,int(sl/(.23 if near else .55)));tw=.24 if near else .8;ny=max(2,int((ye-yo)/tw));qi,yi=[g.ravel() for g in np.meshgrid(np.arange(nc),np.arange(ny),indexing='ij')];dq=(1-q0)/nc;j=rng.normal(0,1,(len(qi),2))
        qa=q0+qi*dq+j[:,0]*dq*.1-dq*.12;qb=np.minimum(qa+dq*1.25,1);ya=yo+(yi+.5*(qi%2)-.25)*tw;yb_=ya+tw-.02;up=np.array([f*rise/sl,0,hw/sl]);l0=(.068+.014*j[:,1])[:,None]*up;l1=.02*up
        c=[surf(qa,np.clip(ya,yo,ye),f)+l0,surf(qa,np.clip(yb_,yo,ye),f)+l0,surf(qb,np.clip(yb_,yo,ye),f)+l1,surf(qb,np.clip(ya,yo,ye),f)+l1];v=np.stack(c+[c[0]-l0*.9,c[1]-l0*.9],1);b=np.arange(len(qa))[:,None]*6;p.add('tile',v.reshape(-1,3),np.concatenate([b+[0,1,2,3],b+[4,5,1,0],b+[4,0,3,3],b+[5,2,1,1]]))
    ys=np.linspace(yo,ye,max(2,int((ye-yo)/.4)))
    for u,w_ in zip(ys[:-1],ys[1:]):m=surf(1,(u+w_)/2,1)[2];p.box('tile',hw-.12,hw+.12,u,w_-.025,m-.05,m+.13)
    return fz
def gable(p,W,y,eave,rise,rng,st,near,sg=1):
    """timber gable end on plane y; sg=1 faces -y"""
    q=Part();hw=W/2;h=lambda z:hw*(1-(np.clip(z,0,rise)/rise)**(1/CU));Z=np.linspace(0,rise,9);yb=(-.06,.06)
    for z0,z1 in zip(Z[:-1],Z[1:]):q.add('plaster',[(hw-h(z0),0,eave+z0),(hw+h(z0),0,eave+z0),(hw+h(z1),0,eave+z1),(hw-h(z1),0,eave+z1)],[[0,1,2,3]])
    q.beam('timber',(0,eave+.1),(W,eave+.1),.24,-.1,.08);zc=min(1.75,rise*.42);cw=h(zc);q.beam('timber',(hw-cw,eave+zc),(hw+cw,eave+zc),.18,*yb);q.beam('timber',(hw,eave+zc),(hw,eave+rise*.94),.16,*yb)
    n=max(2,min(5,int((cw*2-.7)/.5)))
    if zc>1.2:band(q,hw-n*.25,hw+n*.25,eave+.5,zc-.72,n)
    if st=='arch' and W>3.5:
        for f in(-1,1):q.beam('timber',(hw+f*hw*.86,eave+.2),(hw+f*.05,eave+rise*.74),.2,-.13,.05,.34*f);q.beam('timber',(hw+f*cw*.55,eave+zc),(hw+f*h(rise*.68),eave+rise*.68),.12,*yb)
    else:
        for x in np.arange(hw-hw*.8,hw+hw*.81,.58):
            zt=rise*(1-abs(x-hw)/hw)**CU
            if abs(x-hw)>n*.25+.12 and zt>.35:q.beam('timber',(x,eave+.2),(x,eave+zt),.12,*yb)
            elif near and zt>zc+.3:q.beam('timber',(x,eave+zc),(x,eave+zt),.11,*yb)
    p.merge(q,(0,y,0) if sg>0 else (W,y,0),((1,0),(0,1)) if sg>0 else ((-1,0),(0,-1)))
def volume(W,D,z0,fl,rng,near,jet=.4,pitch=.8,gst='arch',sides=(1,1),styles=('cross','close','band'),win=True,over=.5):
    """framed block, gables on both short ends, front at y=0 (upper floors step forward)"""
    p=Part();z=z0;y=0;k=0
    for i,(sh,kd) in enumerate(fl):
        if kd=='t' and i>0:
            y-=jet
            if near:
                for x in np.arange(.25,W,.5):p.box('timber',x-.075,x+.075,y-.12,y+jet+.05,z-.2,z+.01)
                for x in(.14,W-.14):p.beam('timber',(x,z-.75),(x,z-.05),.17,y+jet-.12,y+jet+.05);p.add('timber',[(x-.08,y+jet,z-.75),(x+.08,y+jet,z-.75),(x+.08,y+.02,z-.1),(x-.08,y+.02,z-.1),(x-.08,y+jet,z-.35),(x+.08,y+jet,z-.35)],[[0,1,2,3],[0,3,4,4],[1,5,2,2]])
        p.box('stone' if kd=='s' else 'plaster',0,W,y,D,z-(1.4 if i==0 and z0<1 else 0),z+sh)
        if kd=='t':
            st=styles[k%len(styles)];k+=1;p.merge(face(W,z,sh,st,rng,near,win),(0,y,0));Ls=D-y;p.merge(face(W,z,sh,'close',rng,near),(W,D,0),((-1,0),(0,-1)))
            ss='cross' if st!='cross' else 'close'
            if sides[0]:p.merge(face(Ls,z,sh,ss,rng,near),(0,D,0),((0,1),(-1,0)))
            if sides[1]:p.merge(face(Ls,z,sh,ss,rng,near),(W,y,0),((0,-1),(1,0)))
        elif near:
            for s_,ox in((0,0),(1,W)):
                if sides[s_]:
                    q=Part();band(q,D*.3,D*.3+.9,z+1.1,.95,2,room=min(.5,sh-2.25));band(q,D*.7-.4,D*.7+.4,z+1.1,.95,2,room=min(.5,sh-2.25));p.merge(q,(ox,D if s_==0 else 0,0),((0,1),(-1,0)) if s_==0 else ((0,-1),(1,0)))
        z+=sh
    rise=W*pitch;gable(p,W,y,z,rise,rng,gst,near);gable(p,W,D,z,rise,rng,'close',near,-1);roof(p,W,y,D,z,rise,near,rng,over=over);return p,z,rise,y
def door(p,x,y,near):
    """round-headed plank door in a stone arch with steps"""
    r=.56;t=np.linspace(0,math.pi,11);p.box('timber',x-r,x+r,y-.04,y+.1,.1,1.65);p.add('timber',[(x,y-.04,1.65)]+[(x+r*math.cos(q),y-.04,1.65+r*math.sin(q)) for q in t],[[0,i,i+1,i+1] for i in range(1,11)])
    for i in range(10):
        A=[(x+R*math.cos(q),1.65+R*math.sin(q)) for R in(r,r+.27) for q in(t[i]+.02,t[i+1]-.02)];p.add('stone',[(A[k][0],yy,A[k][1]) for yy in(y-.13,y+.05) for k in(0,1,3,2)],[[0,1,2,3],[4,5,1,0],[1,5,6,2],[2,6,7,3],[3,7,4,0]])
    for f in(-1,1):
        for i in range(5):p.box('stone',x+f*(r+.14)-.14-(.05 if i%2 else 0),x+f*(r+.14)+.14+(.05 if i%2 else 0),y-.13,y+.05,.05+i*.32,.05+i*.32+.3)
    for i in range(4):xx=x-r+2*r*(i+1)/5;p.box('stone',xx-.008,xx+.008,y-.047,y-.035,.12,1.95)
    p.box('stone',x-.95,x+.95,y-.75,y,-1.1,.1);p.box('stone',x-1.1,x+1.1,y-1.05,y,-1.1,-.05) # deep enough to meet the street on a slope
def shop(p,x0,x1,y):
    n=max(3,int((x1-x0)/.5));b=band(p,x0,x1,.95,1.15,n,y,room=.25)
    if b:p.box('timber',x0-.1,x1+.1,y-.45,y,b[0]-.19,b[0]-.11)
def pent(p,x0,x1,y,z,rng,near,dp=.95):
    """little tiled roof running along the shop front"""
    q=Part();n=5
    for i in range(n):
        for x in np.arange(x0,x1-.05,.25 if near else .7):
            u=i/n;j=rng.normal(0,.008);xb=min(x+(.23 if near else .68),x1);a_=(y-dp*(1-u),z+.62*u+j);b_=(y-dp*(1-u-1.2/n),z+.62*(u+1.2/n)-.03);q.add('tile',[(x,a_[0],a_[1]+.06),(xb,a_[0],a_[1]+.06),(xb,b_[0],b_[1]+.03),(x,b_[0],b_[1]+.03),(x,a_[0],a_[1]),(xb,a_[0],a_[1])],[[0,1,2,3],[4,5,1,0]])
    q.add('timber',[(x0,y-dp,z-.04),(x1,y-dp,z-.04),(x1,y,z+.56),(x0,y,z+.56)],[[0,1,2,3]])
    for x in np.arange(x0+.15,x1,1.3):q.add('timber',[(x-.06,y,z-.75),(x+.06,y,z-.75),(x+.06,y-dp*.85,z),(x-.06,y-dp*.85,z),(x+.06,y,z-.45),(x-.06,y,z-.45)],[[0,1,2,3],[0,3,5,5],[1,4,2,2]])
    p.merge(q)
def oriel(p,x,y,z,sh,w,rng,near):
    """bay window on carved brackets with its own small roof"""
    q=Part();d=.7;q.box('plaster',-w/2,w/2,-d,.1,z+.1,z+sh);q.merge(face(w,z+.05,sh,'band',rng,near),(-w/2,-d,0))
    for f in(0,1):s_=Part();band(s_,.12,d-.1,z+1.08,sh-1.35,1);q.merge(s_,(-w/2,.0,0) if f==0 else (w/2,-d,0),((0,1),(-1,0)) if f==0 else ((0,-1),(1,0)))
    for i,s_ in enumerate((.92,.72,.48,.24)):q.box('timber',-w/2*s_,w/2*s_,-d*s_,.05,z-.12*i-.1,z-.12*i+.06)
    e=z+sh
    for i in range(5):u=i/5;s_=1-u*.62;q.box('tile',-w/2*s_-.16*(1-u),w/2*s_+.16*(1-u),-d*(1-u)-.16*(1-u),.05,e+i*.15,e+i*.15+.17)
    p.merge(q,(x,y,0))
def balcony(p,x0,x1,y,z,near):
    d=1.0;p.box('timber',x0,x1,y-d,y,z-.14,z)
    for x in np.arange(x0+.12,x1,1.15):p.add('timber',[(x-.07,y,z-.95),(x+.07,y,z-.95),(x+.07,y-d*.9,z-.12),(x-.07,y-d*.9,z-.12),(x+.07,y,z-.55),(x-.07,y,z-.55)],[[0,1,2,3],[0,3,5,5],[1,4,2,2]])
    def run(q0,q1,ax):
        L=q1-q0
        for u in np.arange(q0+.12,q1,.17 if near else .4):
            for r_,a_,b_ in((.028,.08,.82),(.052,.25,.5),(.04,.62,.7)):
                if ax=='x':p.box('timber',u-r_,u+r_,y-d+.05-r_,y-d+.05+r_,z+a_,z+b_)
                else:p.box('timber',ax-r_,ax+r_,u-r_,u+r_,z+a_,z+b_)
    run(x0,x1,'x');run(y-d,y,x0+.05);run(y-d,y,x1-.05);p.box('timber',x0-.04,x1+.04,y-d-.03,y-d+.13,z+.82,z+.93)
    for x in(x0+.05,x1-.05):p.box('timber',x-.08,x+.08,y-d,y,z+.82,z+.93);p.box('timber',x-.08,x+.08,y-d-.03,y-d+.13,z-.1,z+1.08)
def cone(p,x,y,z,r,h,n=16):
    m=int(h/.24);t=np.linspace(0,2*math.pi,n+1)[:-1]
    for i in range(m):
        u0,u1=i/m,(i+1.15)/m;R0,R1=[max(r*((1-u)*.86+.14*(1-u)**4)+(.35 if False else 0)+.34*r*max(0,.16-u),.03) for u in(u0,min(u1,1))];R0+=.05
        v=[(x+R0*math.cos(q),y+R0*math.sin(q),z+h*u0) for q in t]+[(x+R1*math.cos(q),y+R1*math.sin(q),z+h*min(u1,1)) for q in t]+[(x+(R0-.07)*math.cos(q),y+(R0-.07)*math.sin(q),z+h*u0-.02) for q in t]
        p.add('tile',v,[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)]+[[2*n+j,2*n+(j+1)%n,(j+1)%n,j] for j in range(n)])
    p.box('timber',x-.035,x+.035,y-.035,y+.035,z+h-.1,z+h+.8);p.box('timber',x-.09,x+.09,y-.09,y+.09,z+h+.12,z+h+.3)
def turret(p,x,y,z0,z1,r,rng,near,ground=False,stone=False):
    n=8;t=np.arange(n)*math.pi/4+math.pi/8;ring=lambda R,z:[(x+R*math.cos(q),y+R*math.sin(q),z) for q in t];m='stone' if stone else 'plaster';F_=[[j,(j+1)%n,n+(j+1)%n,n+j] for j in range(n)]
    p.add(m,ring(r,z0)+ring(r,z1),F_);w=2*r*math.sin(math.pi/8)
    if not ground:
        for i in range(6):R0=r*(1-.17*i)+.06;p.add('timber' if not stone else 'stone',ring(R0,z0-.2*i-.2)+ring(R0,z0-.2*i+.02),F_);p.add('stone',[(x,y,z0-.2*i-.2)]+ring(R0,z0-.2*i-.2),[[0,j+1,(j+1)%n+1,(j+1)%n+1] for j in range(n)])
    for j in range(n):
        A=np.array([math.cos(t[j]),math.sin(t[j])])*r;B_=np.array([math.cos(t[(j+1)%n]),math.sin(t[(j+1)%n])])*r;e=(B_-A)/w;q=Part();z=z0
        while z<z1-1.2:
            sh=min(2.4,z1-z);sh=z1-z if z1-z-sh<1.2 else sh
            if not stone:
                for zz in(z+.1,z+.95,z+sh-.09):q.beam('timber',(0,zz),(w,zz),.16,-.06,.05)
                for xx in(0,w):q.beam('timber',(xx,z),(xx,z+sh),.17,-.07,.05)
                q.beam('timber',(.1,z+.18),(w-.1,z+.9),.09,-.05,.05);q.beam('timber',(w-.1,z+.18),(.1,z+.9),.09,-.05,.05)
            if (j+int(z))%2==0 or not stone:band(q,w*.5-min(.34,w*.33),w*.5+min(.34,w*.33),z+1.06,min(1.0,sh-1.3),1 if w<1 else 2)
            z+=sh
        p.merge(q,(x+A[0],y+A[1],0),((e[0],-e[1]*-1*-1),(e[1],e[0])))
    cone(p,x,y,z1-.05,r*1.42,r*3.9)
def chimney(p,x,y,z0,z1,near):
    p.box('stone',x-.45,x+.45,y-.4,y+.4,z0,z1);p.box('stone',x-.56,x+.56,y-.51,y+.51,z1-.4,z1-.22);p.box('stone',x-.52,x+.52,y-.47,y+.47,z1-.02,z1+.1)
    for dx in(-.22,.22):p.box('tile',x+dx-.13,x+dx+.13,y-.13,y+.13,z1+.1,z1+.55);p.box('tile',x+dx-.16,x+dx+.16,y-.16,y+.16,z1+.42,z1+.5)
def dormer(p,x,y,z,rng,near,w=1.6):q,_,_,_=volume(w,3.0,z,[(1.25,'t')],rng,near,pitch=.75,gst='close',sides=(0,0),styles=('band',),over=.3);p.merge(q,(x-w/2,y,0))
ROT=((0,1),(-1,0))
def grown(w,dp,h,near,rng,kind,sides=(1,1)):
    """a building assembled from additions, so the silhouette is never one box"""
    p=Part();st=[('cross','close','band'),('close','band','cross'),('band','cross','close')][rng.integers(3)];G=(3.0,'s')
    if kind=='low':
        q,e,r,y=volume(w,dp,0,[(2.6,'s'),(2.1,'t')],rng,near,.35,.62,'close',sides,('cross',));p.merge(q);door(p,w*.3,0,near);band(p,w*.58,w*.86,1.0,1.0,2,room=.35);chimney(p,w*.75,dp*.5,e,e+r+.7,near);return p
    if kind=='wing': # long body along the street with a tall cross-gable
        gw=min(max(w*.5,3.7),4.6);left=rng.random()<.5;D=min(dp,7.2);q,e,r,_=volume(D,w,0,[G,(2.5,'t')]+([(2.4,'t')] if h>8 else []),rng,near,0,.68,'close',sides[::-1],('close','cross'),True,.3);p.merge(q,(0,D,0),ROT)
        # street-side storeys of the long body
        z=3.0
        for i in range(2 if h>8 else 1):p.merge(face(w,z,2.5 if i==0 else 2.4,st[i],rng,near),(0,-.02,0));z+=2.5
        gx=0 if left else w-gw;q,e2,r2,y2=volume(gw,D*.8,0,[G,(2.5,'t'),(2.5,'t')]+([(2.3,'t')] if h>8 else []),rng,near,.38,.98,'arch',(1,1),st);p.merge(q,(gx,-.55,0));door(p,gx+gw*.5,-.55,near)
        bx0,bx1=(gw+.25,w-.2) if left else (.2,w-gw-.25)
        if bx1-bx0>1.4:
            shop(p,bx0+.2,bx1-.2,0);
            if rng.random()<.55:balcony(p,bx0,bx1,0,3.05,near)
            else:pent(p,bx0-.1,bx1+.1,0,2.55,rng,near)
            for k in range(max(1,int((bx1-bx0)/2.2))):dormer(p,bx0+(bx1-bx0)*(k+.5)/max(1,int((bx1-bx0)/2.2)),.75,e+.45,rng,near)
        chimney(p,gx+(gw+.7 if left else -.7),D*.55,e,e+r+2.2,near)
    else: # tall gable, bay window, side dormers, maybe a corner turret
        fl=[G,(2.5,'t'),(2.4,'t')]+([(2.3,'t')] if h>8.4 else []);q,e,r,y=volume(w,dp,0,fl,rng,near,.4,.86 if w<7 else .74,'arch',sides,st);p.merge(q)
        dx=w*(.28 if rng.random()<.5 else .72);door(p,dx,0,near);sx=(dx+1.2,w-.35) if dx<w/2 else (.35,dx-1.2)
        if sx[1]-sx[0]>1.3:shop(p,sx[0],sx[1],0)
        if near and rng.random()<.6:pent(p,min(sx),max(sx),0,2.5,rng,near,.8)
        ox=w*.5 if w<6 else sum(sx)/2;oriel(p,ox,-.4,3.05,2.5,min(2.2,w*.36),rng,near)
        for f in(-1,1):
            q,_,_,_=volume(1.6,2.6,e+.7,[(1.25,'t')],rng,near,pitch=.75,gst='close',sides=(0,0),styles=('band',),over=.3);p.merge(q,(w+.0 if f>0 else 0,dp*.5+(-.8 if f>0 else .8),0),((0,-1),(1,0)) if f>0 else ((0,1),(-1,0)))
        chimney(p,w*.5+w*.24*(1 if dx<w/2 else -1),dp*.62,e+r*.2,e+r+1.5,near)
    if kind=='turret':
        f=1 if sides[1] and not sides[0] else 0;tx=w-.15 if f else .15;turret(p,tx,-.75,3.7,(8.6 if h>8 else 7.9),1.3,rng,near)
    return p
