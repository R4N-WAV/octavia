"""One command for every check that runs without Unreal, side by side. Prints one line each and, at the end, what is wrong and what could not run.
usage: python Tools/check/all.py          about a minute and a half the first time, faster afterwards
Needs numpy, scipy, pillow and a C++ compiler (clang++ for the compile check). Writes only inside .cache."""
import importlib.util,os,shutil,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));K=R+'/Tools/check/';LOG=R+'/.cache/logs';os.makedirs(LOG,exist_ok=True);E=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONWARNINGS='ignore');E.pop('OCT_ART_ROOT',None);py=[sys.executable]
gxx=shutil.which('g++') or shutil.which('clang++');have=lambda *m:[x for x in m if importlib.util.find_spec(x) is None]
def blend():
    b=R+'/.cache/blend_test'+('.exe' if os.name=='nt' else '');c=subprocess.run([gxx,'-std=c++17','-O2','-o',b,K+'blend_test.cpp'],capture_output=True,text=True,env=E);return c if c.returncode else subprocess.run([b],capture_output=True,text=True)
def stale():
    """data that must be written again after the generator changes"""
    sys.path.insert(0,K);sys.path.insert(0,R+'/Tools/art');import json,town_geometry as tg;G=tg.load();out=[];n=json.load(open(R+'/SourceArt/World/marks.json'))
    if n!=G.marks:out.append('SourceArt/World/marks.json is older than the generator: run world_town.py')
    D=json.load(open(R+'/Content/Data/doors.json'));M={int(m[8]):m for m in G.marks if m[0]=='door' and m[8]<900}
    if len(D)!=len(M) or any(abs(D[i][0]-(M[i][1]+.55*M[i][4]))>.03 or abs(D[i][1]-(M[i][2]+.55*M[i][5]))>.03 for i in range(min(len(D),len(M)))):out.append('Content/Data/doors.json does not match the doors: run Tools/art/doors.py')
    import props_shape as ps,numpy as np;W=np.array([m[1:4] for m in G.marks if m[0]=='win']);F=ps.instances(R)['FlowerBox'][:,:3];d=np.array([np.abs(W-f).sum(1).min() for f in F])
    if (d>.1).any():out.append(f'{int((d>.1).sum())} flower boxes hang where there is no window')
    class P:returncode=int(bool(out));stdout='\n'.join(out) or 'marks, doors and flower boxes fit the houses';stderr=''
    return P
C=[ # name, what it shows, command, needs
 ('compile','game code against stand-in Unreal types',py+[K+'compile.py'],[] if shutil.which('clang++') else ['clang++']),
 ('blend','animation cross-fades',blend,[] if gxx else ['a C++ compiler']),
 ('strides','animal feet keep step with the ground',py+[K+'strides.py'],have('numpy')),
 ('cape','cape steadiness and reach',py+[K+'cape.py'],[] if gxx else ['a C++ compiler']),
 ('lives','townsfolk and animals over simulated days',py+[K+'lives.py','2'],have('numpy','scipy','PIL')+([] if gxx else ['a C++ compiler'])),
 ('stale','generated data fits the generator',stale,have('numpy')),
 ('windows','windows and doors on the finished mesh',py+[K+'windows_built.py'],have('numpy')),
 ('walls','invisible walls, walk-through walls, doors within reach',py+[K+'walls.py'],have('numpy','scipy','PIL')),
 ('planted','the wall check notices a planted fault',py+[K+'walls.py','--plant'],have('numpy','scipy','PIL'))]
def run(c):
    n,what,cmd,miss=c;t=time.time()
    if miss:return n,what,None,'needs '+', '.join(miss),0
    try:p=cmd() if callable(cmd) else subprocess.run(cmd,capture_output=True,text=True,env=E,cwd=R)
    except Exception as e:return n,what,False,repr(e),time.time()-t
    o=(p.stdout or '')+(p.stderr or '');open(f'{LOG}/{n}.txt','w').write(o);ok=p.returncode==0
    if n=='planted':ok='planted block' in o and p.returncode!=0
    return n,what,ok,(o.strip().split('\n') or [''])[-1][:150],time.time()-t
if __name__=='__main__':
    t=time.time();first=[c for c in C if c[0] in('compile','blend','strides','cape')];rest=[c for c in C if c not in first]
    with ThreadPoolExecutor(2) as X: # the town is built once, next to the light checks; the rest share it
        g=X.submit(lambda:subprocess.run(py+[K+'town_geometry.py'],capture_output=True,env=E)) if not have('numpy') else None;S=list(X.map(run,first[:2]));S+=list(X.map(run,first[2:]));g and g.result()
    with ThreadPoolExecutor(2) as X:S+=list(X.map(run,rest))
    for n,what,ok,last,s in S:print(f'{"ok     " if ok else "SKIPPED" if ok is None else "WRONG  "} {n:8s} {what} ({s:.0f} s)'+('' if ok else '\n          '+last))
    bad=[x[0] for x in S if x[2] is False];sk=[x[0] for x in S if x[2] is None];print(f'\n{len(S)-len(bad)-len(sk)} of {len(S)} checks passed in {time.time()-t:.0f} s'+(f'; wrong: {", ".join(bad)}' if bad else '')+(f'; not run: {", ".join(sk)}' if sk else '')+'. Full output in .cache/logs. None of this replaces a build and a look in Unreal.');sys.exit(bool(bad))
