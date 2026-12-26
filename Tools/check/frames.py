"""Reads a frame-time recording made by Unreal's own CSV profiler and says where the time goes. usage: python Tools/check/frames.py Saved/Profiling/CSV/<file>.csv
The tour records one when started with -OctTour -OctCsv. Columns differ a little between engine versions, so they are looked up by name and anything missing is said."""
import csv,sys
def read(f):
    L=[r for r in csv.reader(open(f,encoding='utf-8-sig',errors='replace')) if r];i=next((k for k,r in enumerate(L) if any(c.strip().lower()=='frametime' for c in r)),None)
    if i is None:sys.exit('no FrameTime column in '+f)
    H=[c.strip() for c in L[i]];D={h:[] for h in H}
    for r in L[i+1:]:
        try:v=[float(x) if x else 0. for x in r[:len(H)]]
        except ValueError:continue # events, repeated headers and the closing notes are not numbers
        for h,x in zip(H,v):D[h].append(x)
    return D
def q(v,p):v=sorted(v);return v[min(len(v)-1,max(0,round(p*(len(v)-1))))]
def report(D,limit=1000/60):
    low={k.lower():k for k in D};out=[];n=len(D[low['frametime']])
    for name,keys in(('whole frame',('frametime',)),('game thread',('gamethreadtime',)),('render thread',('renderthreadtime',)),('graphics card',('gputime','gpu/total'))):
        k=next((low[x] for x in keys if x in low),None)
        if k is None or not any(D[k]):out.append(f'  {name:14s} not in this recording');continue
        v=D[k];out.append(f'  {name:14s} p50 {q(v,.5):5.1f}  p95 {q(v,.95):5.1f}  p99 {q(v,.99):5.1f}  worst {max(v):6.1f} ms')
    v=D[low['frametime']];over=sum(x>limit for x in v);hit=sum(x>2*limit for x in v);out.append(f'  {n} frames, {100*over/n:.0f}% slower than 60 a second, {hit} hitches over {2*limit:.0f} ms')
    p={a:q(D[low[b]],.5) for a,b in(('game thread','gamethreadtime'),('render thread','renderthreadtime'),('graphics card','gputime')) if b in low and any(D[low[b]])}
    if p:out.append(f'  the {max(p,key=p.get)} sets the pace')
    s=next((low[x] for x in low if 'screenpercentage' in x or 'resolutionpercentage' in x),None);out.append(f'  drawn size {min(D[s]):.0f} to {max(D[s]):.0f}%' if s and any(D[s]) else '  drawn size not recorded: compare only runs with the same menu setting');return out
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    print('\n'.join(report(read(sys.argv[1]))))
