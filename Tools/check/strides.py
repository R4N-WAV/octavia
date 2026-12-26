"""Measures how fast each animal's walk clip really covers ground: runs the clips in Tools/art/animals.py on their own skeletons and follows the planted feet.
Compares the result with AOctLife's table (Natural, in OctGame.cpp). A foot slides when the two differ. Needs numpy only. People: Tools/ue/stride.py, on the PC."""
import sys,os,re,math,types,numpy as np
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));F=R+'/Tools/art/animals.py'
for m in('bpy','strands'):sys.modules[m]=types.ModuleType(m)
mu=sys.modules['mathutils']=types.ModuleType('mathutils');mu.Vector=mu.Euler=mu.Matrix=lambda *a:a
src=open(F,encoding='utf8').read();cut=src.index('\ndef cat():');top=src[:cut].replace("os.makedirs(OUT,exist_ok=True);","");names=re.findall(r'^def (\w+)\(\):',src[cut:],re.M)
last=[l for l in src.split('\n') if l and not l[0].isspace() and not l.startswith(('def','@'))][-1];end=src.rindex(last);body=src[cut:end]
g={'__file__':F,'__name__':'animals'};exec(compile(top+body,F,'exec'),g);B=g['Beast'];clips=[]
nop=lambda *a,**k:None
for k in('cap','leg','ear','ball','build','coat','exp'):setattr(B,k,nop)
B.anim=lambda s,name,sec,fn,fps=30:clips.append((s,name,sec,fn))
def rot(a):
    x,y,z=[math.radians(v) for v in a[:3]];cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def feet(b,fn,sec,n=240):
    out={}
    for i in range(n):
        P=fn(i/n,i/n*sec);W={};H={}
        for k,(p,h,t) in b.B.items():
            a=P.get(k,(0,0,0));M=rot(a);h=np.array(h,float);d=np.array(a[3],float) if len(a)>3 else 0
            if p is None:W[k]=M;H[k]=h+d
            else:H[k]=H[p]+W[p]@(h-np.array(b.B[p][1],float)+d);W[k]=W[p]@M
            if k[1:].startswith('ft_'):out.setdefault(k,[]).append(H[k]+W[k]@(np.array(t,float)-h))
    return {k:np.array(v) for k,v in out.items()}
def stride(b,fn,sec):
    """ground speed that leaves the least sliding while feet are down, and that sliding as a share of the speed. Down: moving backwards (front is -Y) within 6% of hip height of the lowest point,
    which is where the eye reads a foot as planted. These legs swing like pendulums, so no single speed removes all of it"""
    v=[];hip=max(t[2] for _,(p,h,t) in b.B.items() if p is None)
    for k,q in feet(b,fn,sec).items():
        dt=sec/len(q);s=(np.roll(q[:,1],-1)-np.roll(q[:,1],1))/(2*dt);v.append(s[(q[:,2]<q[:,2].min()+.06*hip)&(s>0)])
    v=np.concatenate(v);m=v.mean();return m*100,float(np.sqrt(((v-m)**2).mean())/m)
if __name__=='__main__':
    for n in names:
        try:g[n]()
        except Exception as e:print('  not measured:',n,type(e).__name__,e)
    t=open(R+'/Source/Octavia/OctGame.cpp',encoding='utf8').read();i=t.index('static float Natural(');tab={k:float(v) for k,v in re.findall(r'TEXT\("(\w+)"\) \? (\d+)',t[i:t.index('void AOctLife::Greet',i)])};bad=0
    for b,name,sec,fn in clips:
        if name!='Walk':continue # a rabbit is in the air for its whole hop, so no foot can slide
        s,left=stride(b,fn,sec);h=tab.get(b.n);off=abs(s/h-1) if h and s else 0;bad+=off>.12;print(f'{b.n:8s}{name:6s}{s:6.0f} cm/s measured, game uses {h}, {left*100:.0f}% unavoidable sliding'+('   <- feet slide %.0f%%'%(off*100) if off>.12 else ''))
    sys.exit(int(bad>0))
