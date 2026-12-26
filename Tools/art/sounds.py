"""All of Octavia's sound, synthesised from scratch, including an original piece of music. 48 kHz WAV."""
import numpy as np,wave,os,sys
from scipy.signal import butter,sosfilt,fftconvolve
from concurrent.futures import ProcessPoolExecutor
O=r'C:\Users\Ran\Desktop\Octavia\SourceArt\Audio';SR=48000;pi=np.pi
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[max(lo,20)/(SR/2),min(hi,SR*.48)/(SR/2)],'band',output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,min(f,SR*.48)/(SR/2),'low',output='sos'),x)
def hp(x,f,o=2):return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
T=lambda s:np.arange(int(s*SR))/SR
def save(n,x,pk=.8):
    x=np.asarray(x,float);x=x-x.mean(0);x=x/(np.abs(x).max()+1e-9)*pk;x=np.atleast_2d(x.T).T if x.ndim==1 else x
    f=min(240,len(x)//8);
    if not n.endswith('_L'):x[:f]*=np.linspace(0,1,f)[:,None]**.5;x[-f*4:]*=np.linspace(1,0,f*4)[:,None]
    w=wave.open(f'{O}\\{n}.wav','wb');w.setnchannels(x.shape[1]);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
def loop(x,fade=2.):
    k=int(fade*SR);a=np.linspace(0,1,k);a=a[:,None] if x.ndim>1 else a;y=x[:-k].copy();y[:k]=x[:k]*np.sqrt(a)+x[-k:]*np.sqrt(1-a);return y
def verb(x,s=1.6,mix=.3,seed=0,dark=4500):
    r=np.random.default_rng(seed);t=T(s);h=np.stack([lp(r.normal(0,1,len(t))*np.exp(-t*6.2/s),dark) for _ in(0,1)],-1);h/=np.sqrt((h**2).sum(0));x=x if x.ndim>1 else np.stack([x,x],-1);y=np.zeros((len(x)+len(t)-1,2));y[:len(x)]=x*(1-mix)
    for c in(0,1):y[:,c]+=fftconvolve(x[:,c],h[:,c])*mix*.55
    return y
def steps():
    for i in range(6):
        r=np.random.default_rng(i);t=T(.32);n=r.normal(0,1,len(t));g=lambda a,d:np.where(t>a,np.exp(-(t-a)*d),0)
        heel=bp(n,90,420)*g(0,55)*1.5+np.sin(2*pi*(78+6*i)*t)*g(0,48)*.6;scr=bp(n,1800,6800)*(g(.004,75)*.5+g(.065+.01*r.random(),42)*.34);grit=hp(n*(r.random(len(t))<.012),2500)*g(.05,20)*1.4;save(f'Step_Stone_{i}',heel+scr+grit,.62)
        cr=sum(bp(r.normal(0,1,len(t)),f,f*2.2)*g(r.uniform(0,.12),r.uniform(28,60))*r.uniform(.3,1) for f in r.uniform(900,4200,9));save(f'Step_Grass_{i}',cr+bp(n,60,220)*g(0,40)*.8,.42)
        w=sum(np.sin(2*pi*f*t+r.random()*6)*g(0,d)*a for f,d,a in((112+7*i,24,1),(231+9*i,32,.55),(418+11*i,46,.3),(690,70,.18)));save(f'Step_Wood_{i}',w+bp(n,500,2600)*g(0,80)*.55,.6)
    for i in range(3):r=np.random.default_rng(40+i);t=T(.55);e=np.sin(pi*t/.55)**2;save(f'Cloth_{i}',bp(r.normal(0,1,len(t)),700,5200)*e*(1+.6*np.sin(2*pi*(9+i)*t)),.2)
def ambience():
    r=np.random.default_rng(1);t=T(34);slow=lambda f,s:1+.55*np.sin(2*pi*f*t+s)+.3*np.sin(2*pi*f*2.7*t+s*2)
    w=np.stack([lp(r.normal(0,1,len(t)),520)*slow(.055,c)+.35*bp(r.normal(0,1,len(t)),500,1500)*slow(.09,c+2)**2 for c in(0,.7)],-1);save('Wind_L',loop(w),.5)
    l=np.stack([bp(r.normal(0,1,len(t)),2200,9000)*np.clip(slow(.07,c),0,3)**2 for c in(0,.5)],-1);save('Leaves_L',loop(l),.35)
    t=T(22);b=bp(r.normal(0,1,len(t)),260,1300)*.55;g=np.zeros(len(t))
    for _ in range(1500):
        a=r.integers(0,len(t)-9000);k=int(r.uniform(900,5200));q=np.arange(k)/SR;f=r.uniform(330,1500);g[a:a+k]+=np.sin(2*pi*(f*q+f*r.uniform(1.,5.)*q*q))*np.exp(-q*r.uniform(40,130))*r.uniform(.1,1.)
    save('Water_L',loop(b*.55+g*.75),.55)
    t=T(16);w=T(16);m=np.zeros(len(t))
    for i in range(16):
        a=int(i*SR);k=int(.75*SR);q=np.arange(k)/SR;m[a:a+k]+=(np.sin(2*pi*(61+3*(i%3))*q)*np.exp(-q*9)+.4*bp(r.normal(0,1,k),180,900)*np.exp(-q*11))*1.2;j=a+int(.35*SR);h=min(k,len(m)-j);m[j:j+h]+=bp(r.normal(0,1,h),420,4200)*np.exp(-q[:h]*6)*.7
    save('Mill_L',loop(m+.35*bp(r.normal(0,1,len(t)),240,2100),1.),.6)
    t=T(18);x=np.zeros((len(t),2)) # evening crickets, soft
    for i in range(7):f=r.uniform(3900,5200);rt=r.uniform(2.1,3.4);ph=r.random();gate=np.clip(np.sin(2*pi*(rt*t+ph)),0,1)**4*(.5+.5*np.sin(2*pi*31*t))**2;p=r.random();x+=np.outer(np.sin(2*pi*f*t)*gate*r.uniform(.2,1),[p,1-p])
    save('Crickets_L',loop(x),.16);t=T(3.2);save('Purr_L',loop(lp(r.normal(0,1,len(t)),380)*(.25+np.clip(np.sin(2*pi*25*t),0,1)**1.5)*(1+.5*np.sin(2*pi*.62*t)),.3),.5)
def voices():
    """a murmuring square: many small synthetic voices speaking no language"""
    r=np.random.default_rng(3);L=26;out=np.zeros((int(L*SR)+SR,2));V=((700,1150,2500),(420,1900,2600),(320,2200,2950),(520,900,2450),(350,800,2300),(600,1650,2450))
    for sp in range(11):
        fem=sp%2;f0=r.uniform(175,225) if fem else r.uniform(98,135);pan=r.random();lv=r.uniform(.25,1);u=r.uniform(0,3)
        while u<L-1:
            for _ in range(int(r.integers(4,13))):
                d=r.uniform(.09,.21);k=int(d*SR);q=np.arange(k)/SR;f=f0*(1+.10*np.sin(2*pi*u*.7)+r.normal(0,.05))*(1-.10*q/d);ph=2*pi*np.cumsum(f)/SR if np.ndim(f) else 2*pi*f*q;s=((ph/(2*pi))%1)*2-1;v=V[r.integers(6)];y=sum(bp(s,c*(1.14 if fem else 1)*.88,c*(1.14 if fem else 1)*1.12)*a for c,a in zip(v,(1,.6,.28)));y*=np.sin(pi*q/d)**.6
                if r.random()<.35:n=int(.035*SR);y[:n]+=hp(r.normal(0,1,n),3000)*.10*np.linspace(1,0,n)
                a=int(u*SR);out[a:a+k]+=np.outer(y,[1-pan,pan])*lv;u+=d*r.uniform(.85,1.2)
                if u>=L:break
            u+=r.uniform(.5,3.4)
    x=verb(lp(out[:,0],2600)[:,None]*[1,0]+lp(out[:,1],2600)[:,None]*[0,1],1.3,.5,5)[:int(L*SR)];save('Murmur_L',loop(x),.32)
    for i in range(6): # one-line greetings, wordless
        r=np.random.default_rng(80+i);fem=i%2;f0=205 if fem else 118;y=[]
        for s in range(int(r.integers(3,6))):d=r.uniform(.11,.24);k=int(d*SR);q=np.arange(k)/SR;f=f0*(1+.16*np.sin(s*1.3+i)+.05*q/d);h=((np.cumsum(np.full(k,1.)*f)/SR)%1)*2-1;v=V[r.integers(6)];y.append(sum(bp(h,c*(1.14 if fem else 1)*.87,c*(1.14 if fem else 1)*1.13)*a for c,a in zip(v,(1,.7,.3)))*np.sin(pi*q/d)**.5)
        save(f'Hello_{i}',verb(np.concatenate(y),.7,.16,i),.4)
def creatures():
    for i in range(8):
        r=np.random.default_rng(100+i);y=[]
        for _ in range(int(r.integers(3,8))):d=r.uniform(.05,.14);k=int(d*SR);q=np.arange(k)/SR;f=r.uniform(2600,4900);sw=r.uniform(-2600,3000);y+= [np.sin(2*pi*(f*q+sw*q*q/(2*d)+r.uniform(40,170)/(2*pi*28)*np.sin(2*pi*28*q)))*np.sin(pi*q/d)**1.3*r.uniform(.4,1),np.zeros(int(r.uniform(.03,.16)*SR))]
        save(f'Bird_{i}',verb(np.concatenate(y),1.4,.28,i),.4)
    for i in range(3):
        r=np.random.default_rng(130+i);y=[]
        for d,f in((.22,410),(.42,470),(.30,395)):k=int(d*SR);q=np.arange(k)/SR;y+=[(np.sin(2*pi*(f+9*i)*q+.8*np.sin(2*pi*24*q))+.25*np.sin(4*pi*(f+9*i)*q))*np.sin(pi*q/d)**.8,np.zeros(int(.07*SR))]
        save(f'Dove_{i}',verb(np.concatenate(y),1.,.25,i),.4);y=[]
        for _ in range(3):d=r.uniform(.24,.4);k=int(d*SR);q=np.arange(k)/SR;f=1050+260*np.sin(pi*q/d)-300*q/d;y+=[(((np.cumsum(f)/SR)%1)*2-1)*np.sin(pi*q/d)**.6,np.zeros(int(.09*SR))]
        save(f'Gull_{i}',verb(bp(np.concatenate(y),800,4600),2.,.42,i),.4);y=[]
        for _ in range(int(r.integers(2,5))):d=.13;k=int(d*SR);q=np.arange(k)/SR;s=((205*q*(1-.5*q))%1)*2-1;y+=[(bp(s,520,980)+.8*bp(s,1250,2300))*np.sin(pi*q/d)**.4,np.zeros(int(.12*SR))]
        save(f'Duck_{i}',verb(np.concatenate(y),.6,.14,i),.45);d=.62+.12*i;k=int(d*SR);q=np.arange(k)/SR;u=q/d;f=(560+30*i)*(1+.32*np.sin(pi*u**.7)-.12*u);s=((np.cumsum(f)/SR)%1)*2-1;s=np.sin(2*pi*np.cumsum(f)/SR)*.5+s*.4;F1=700+650*np.sin(pi*u);y=sum(bp(s,a,b)*np.exp(-((u-c)/.32)**2) for a,b,c in((500,1100,.1),(900,2000,.45),(500,1300,.85)));save(f'Meow_{i}',verb(y*np.sin(pi*u)**.45,.5,.12,i),.45);d=.17;k=int(d*SR);q=np.arange(k)/SR;s=((np.cumsum(330*(1-.42*q/d))/SR)%1)*2-1;y=(bp(s+.5*r.normal(0,1,k),350,1500))*np.exp(-q*17)*np.minimum(q*260,1);save(f'Bark_{i}',verb(np.concatenate([y,np.zeros(int(.16*SR)),y*.8]),.7,.16,i),.6)
        t=T(.75);fl=np.clip(np.sin(2*pi*(11+2*i)*t),0,1)**2;save(f'Wings_{i}',bp(r.normal(0,1,len(t)),260,3200)*fl*np.exp(-t*3),.4)
def objects():
    t=T(9);b=sum(a*np.sin(2*pi*196*m*t+p)*np.exp(-t*d) for m,a,d,p in((.5,.7,.30,0),(1,1,.42,1),(1.183,.55,.55,2),(1.506,.45,.7,.3),(2,.75,.9,1.7),(2.514,.3,1.4,.6),(2.662,.28,1.6,2.2),(3.011,.2,2.1,1),(4.166,.16,3.,.4),(5.43,.1,4.4,2)));save('Bell',verb(b+bp(np.random.default_rng(1).normal(0,1,len(t)),900,5000)*np.exp(-t*60)*.6,4.,.4,3),.75)
    for i in range(3):r=np.random.default_rng(i);t=T(.7);save(f'Hammer_{i}',verb(sum(a*np.sin(2*pi*f*(1+.01*i)*t)*np.exp(-t*d) for f,a,d in((1180,1,9),(2790,.7,13),(4310,.5,19),(6120,.25,28)))+bp(r.normal(0,1,len(t)),1500,8000)*np.exp(-t*90),1.1,.3,i),.35)
    t=T(1.3);r=np.random.default_rng(6);s=bp(r.normal(0,1,len(t)),180,2600)*np.exp(-t*4.5)*(1-np.exp(-t*90));save('Splash',s+sum(np.where(t>a,np.sin(2*pi*(f*(t-a)+900*(t-a)**2))*np.exp(-(t-a)*28),0)*.5 for a,f in((.18,520),(.31,760),(.42,610),(.6,840))),.6)
    t=T(1.25);bt=lambda a,f,g:np.where(t>a,np.sin(2*pi*(f*(t-a)+22/18*(1-np.exp(-(t-a)*18))))*np.exp(-(t-a)*8.5)*(1-np.exp(-(t-a)*160)),0)*g;h=bt(0,44,1)+bt(.27,52,.72);sh=sum(np.sin(2*pi*f*t+.5*np.sin(2*pi*5*t))*np.exp(-t*3.4)*a for f,a in((293.66,.05),(440,.04),(587.3,.028),(880,.014)));save('Heartbeat',verb(h+sh,1.6,.25,8),.85)
    t=T(9.5);e=np.clip(t/3.2,0,1)**2*np.exp(-np.clip(t-4,0,9)*.62);y=sum(a*np.sin(2*pi*f*t*(1+.0009*k)+k+.6*np.sin(2*pi*(.18+.05*k)*t)) for k,(f,a) in enumerate(((73.42,.8),(110,.55),(146.83,.6),(220,.45),(293.66,.42),(369.99,.3),(440,.28),(587.33,.2),(739.99,.13),(880,.1),(1174.7,.06))));y=y*e+bp(np.random.default_rng(4).normal(0,1,len(t)),2500,9500)*e**2*.07;save('HeartAwake',verb(y,3.4,.45,9),.8)
    t=T(.09);save('UI_Move',np.sin(2*pi*1174*t)*np.exp(-t*70)*.5+np.sin(2*pi*587*t)*np.exp(-t*50),.16);t=T(.5);save('UI_Accept',verb(np.sin(2*pi*587.3*t)*np.exp(-t*11)+np.where(t>.075,np.sin(2*pi*880*(t-.075))*np.exp(-(t-.075)*9),0),1.2,.3,1),.24)
    r=np.random.default_rng(9);t=T(8);c=np.zeros(len(t))
    for _ in range(240):a=r.integers(0,len(t)-2400);k=int(r.uniform(60,900));c[a:a+k]+=r.normal(0,1,k)*np.exp(-np.arange(k)/k*6)*r.random()**3
    save('Fire_L',loop(bp(c,700,7000)+.10*lp(r.normal(0,1,len(t)),260),.6),.4)
N=lambda m:440*2**((m-69)/12)
def pluck(f,d,br=.5,seed=0):
    """plucked string, Karplus-Strong in the frequency domain"""
    t=T(d);n=int(min(26,SR*.42/f));r=np.random.default_rng(seed);y=np.zeros(len(t))
    for k in range(1,n+1):fk=f*k*np.sqrt(1+.00011*k*k);y+=np.sin(pi*k*(.17+.05*br))*np.sin(2*pi*fk*t+r.random()*.4)*np.exp(-t*(1.05+.30*k**1.12*(1.15-br*.4))*(f/220)**.32)/k**1.02
    return y*(1-np.exp(-t*900))
def flute(f,d,seed=0):
    t=T(d);r=np.random.default_rng(seed);v=np.clip((t-.28)/.5,0,1)*.0055;ph=2*pi*np.cumsum(f*(1+v*np.sin(2*pi*5.1*t)-.012*np.exp(-t*22)))/SR;e=np.minimum(t/.075,1)*np.clip((d-t)/.16,0,1);e=e*(.86+.14*np.sin(pi*t/d));br=bp(r.normal(0,1,len(t)),f*.9,f*2.4)*.055+hp(r.normal(0,1,len(t)),3500)*.010;return(np.sin(ph)+.26*np.sin(2*ph)+.11*np.sin(3*ph)+.03*np.sin(4*ph)+br)*e
def strings(fs,d,seed=0):
    t=T(d);r=np.random.default_rng(seed);y=np.zeros((len(t),2));e=np.clip(t/2.2,0,1)**1.4*np.clip((d-t)/2.6,0,1)**1.2
    for f in fs:
        for _ in range(5):df=1+r.normal(0,.0021);p=r.random();s=((f*df*t+r.random()+.0008*np.sin(2*pi*(4.6+r.random())*t))%1)*2-1;y+=np.outer(s,[p,1-p])/5
    y=np.stack([lp(y[:,c],720+260*len(fs)%300) for c in(0,1)],-1);return y*e[:,None]
def music():
    """'Hearthlight': an original piece in D dorian. Harp figures, low strings and a wooden flute, 60 bpm, two minutes forty"""
    r=np.random.default_rng(12);bt=60/63;L=160;M=np.zeros((int((L+8)*SR),2))
    def add(y,t0,g,p=.5):
        a=int(t0*SR);y=y if y.ndim>1 else np.outer(y,[np.cos(p*pi/2)*1.2,np.sin(p*pi/2)*1.2]);k=min(len(y),len(M)-a)
        if k>0:M[a:a+k]+=y[:k]*g
    CH=[(50,57,62,65,69),(48,55,60,64,67),(53,57,60,65,69),(45,52,57,60,64),(50,57,62,65,72),(55,59,62,67,71),(48,55,60,64,69),(45,52,57,62,64)];bar=4*bt;nb=int(L/bar)
    for b in range(nb):
        c=CH[b%8];t0=b*bar;lv=.55+.45*min(1,b/6)*(1 if b<nb-4 else (nb-b)/4)
        add(strings([N(c[0]-12),N(c[1]-12)]+([N(c[2]),N(c[3])] if b>=4 else []),bar+2.4,b),max(t0-.5,0),.085*lv);pat=(0,2,3,4,3,2,1,3) if b%2==0 else (0,3,2,4,1,4,3,2)
        for i,k in enumerate(pat):
            if r.random()<.93:add(pluck(N(c[k]+(12 if i in(3,) and b%4==3 else 0)),3.4,.45+.2*r.random(),b*8+i),t0+i*bt/2+r.normal(0,.009),(.19 if i%4==0 else .13)*lv*r.uniform(.8,1.1),.28+.09*k)
    A=[(0,69,1.5),(1.5,72,.5),(2,71,1),(3,67,1),(4,69,2.5),(6.5,65,.5),(7,64,1),(8,65,1.5),(9.5,67,.5),(10,69,1),(11,72,1),(12,71,2),(14,67,1.8)];B=[(0,74,1.5),(1.5,76,.5),(2,72,1),(3,71,1),(4,69,1),(5,71,1),(6,67,2),(8,65,1),(9,69,1),(10,72,1.5),(11.5,71,.5),(12,69,3.4)]
    for s,mel,g in((6,A,.17),(10,B,.18),(18,A,.17),(22,B,.19),(28,A,.18),(32,B,.17)):
        for q,m,d in mel:
            if s*4+q<nb*4-6:add(flute(N(m),d*bt*1.04,int(s*50+q*4)),(s*4+q)*bt+r.normal(0,.012),g,.60)
    for s in(14,26,36): # answering harp line, high and sparse
        for q,m in((0,81),(1.5,79),(3,76),(4,77),(6,74),(8,76),(9.5,72),(11,74)):add(pluck(N(m),4.,.7,int(s+q*3)),(s*4+q)*bt,.10,.74)
    x=verb(M,3.6,.36,21,5200)[:int((L+7)*SR)];save('Music_Hearthlight',x,.72)
F=dict(steps=steps,ambience=ambience,voices=voices,creatures=creatures,objects=objects,music=music)
def go(k):F[k]();return k
if __name__=='__main__':
    with ProcessPoolExecutor(3) as p:print('SOUND',list(p.map(go,sys.argv[1:] or F)))
