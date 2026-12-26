"""Measures every finished window and front door against the finished ground mesh. Independent of Tools/art/windows.py: it reads glass and ground triangles, not marks or the generator's plan.
Needs numpy. usage: python Tools/check/windows_built.py [--csv file] [--art folder]      exit code 1 if anything is wrong"""
import sys,os,json,numpy as np
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,R+'/Tools/check');import town_geometry as tg
NEED=.55   # least clearance, metres, from the glass edge to the highest ground in front. A ground-floor sill in these houses is .95-1.1 m; half of that still reads as a window and not a cellar light
AHEAD=.8   # how far out from the wall the ground counts, metres
ART=os.path.abspath(sys.argv[sys.argv.index('--art')+1]) if '--art' in sys.argv else None
def ground(G):
    """height of the real ground triangles, 'path' sheet of SM_Ground, looked up in its own grid cells"""
    V=G.parts['SM_Ground'].v['path'][0];T=np.load(R+'/SourceArt/World/town.npz');ny,nx=T['ground'].shape;Z=V[:,2].reshape(ny,nx);C=T['csdf']
    def f(e,n):
        x=np.clip((np.asarray(e)+8)*2,0,nx-1.001);y=np.clip((np.asarray(n)+8)*2,0,ny-1.001);i,j=y.astype(int),x.astype(int);fy,fx=y-i,x-j;hole=C[i,j]*(1-fy)*(1-fx)+C[i+1,j]*fy*(1-fx)+C[i,j+1]*(1-fy)*fx+C[i+1,j+1]*fy*fx<-.05 # the sheet is cut open over the canal
        a,b,c,d=Z[i,j],Z[i,j+1],Z[i+1,j+1],Z[i+1,j];return np.where(hole,-1.5,np.maximum(np.where(fx>fy,a+(b-a)*fx+(c-b)*fy,a+(c-d)*fx+(d-a)*fy),np.where(fx+fy<1,a+(b-a)*fx+(d-a)*fy,c+(d-c)*(1-fx)+(b-c)*(1-fy)))) # either diagonal: the exporter or engine picks one
    return f
def panes(G):
    """each band's glass is one eight-cornered box: returns centre line ends, bottom, top"""
    out=[]
    for n,p in G.parts.items():
        if n.startswith('SM_Town') or n=='SM_Landmarks':
            q=np.concatenate(p.v['glass']);assert len(q)%8==0;out.append(q.reshape(-1,8,3))
    Q=np.concatenate(out);a=Q[:,[0,3]].mean(1);b=Q[:,[1,2]].mean(1);return a[:,:2],b[:,:2],Q[:,0,2],Q[:,4,2],(Q[:,0]-Q[:,3])[:,:2]
def measure(G):
    g=ground(G);a,b,lo,hi,o=panes(G);W=np.hypot(*(b-a).T);o=o/np.hypot(*o.T)[:,None];u=np.linspace(-.12,1.12,25)[:,None,None];s=np.linspace(.05,AHEAD,7)[None,:,None];k=np.empty(len(a));at=np.empty((len(a),2))
    for i in range(len(a)):P=a[i]+(b[i]-a[i])*u+o[i]*s;z=g(P[...,0],P[...,1]);j=np.unravel_index(z.argmax(),z.shape);k[i]=lo[i]-z[j];at[i]=P[j]
    return dict(c=(a+b)/2,w=W,lo=lo,h=hi-lo,clear=k,at=at,out=o)
if __name__=='__main__':
    G=tg.load(ART,ART and os.path.join(R,'.cache','other'));D=measure(G);H=np.load(R+'/SourceArt/World/town.npz')['houses'];bad=D['clear']<NEED-1e-6;L=[v for v in json.load(open(R+'/SourceArt/World/town.json'))['landmarks'].values()]
    ce=H[:,:2]+H[:,2:4]*H[:,6:7]/2+H[:,4:6]*H[:,7:8]/2;lc=np.array([v['box'][:2] for v in L])
    def owner(c):
        d=np.hypot(*(ce-c).T);l=np.hypot(*(lc-c).T);x=((c-H[:,:2])*H[:,2:4]).sum(1);y=((c-H[:,:2])*H[:,4:6]).sum(1);ex=np.maximum(np.maximum(-x,x-H[:,6]),np.maximum(-y,y-np.maximum(H[:,7],4.2)));i=int(ex.argmin());j=int(l.argmin());return L[j]['name'] if l[j]<max(L[j]['box'][2:4])*.72 and ex[i]>.9 else f'house {i}'
    print('WINDOWS measured on the finished mesh');print(f'  {len(bad)} windows, clearance percentiles 0/1/5/50: '+' '.join('%.2f'%v for v in np.percentile(D['clear'],[0,1,5,50])),f'| height least {D["h"].min():.2f} m')
    for i in sorted(np.where(bad)[0],key=lambda i:D['clear'][i])[:25]:print(f'  LOW {owner(D["c"][i])}: at {D["c"][i].round(1)}, {D["clear"][i]:+.2f} m at {D["at"][i].round(1)}, {D["w"][i]:.1f} x {D["h"][i]:.1f} m, needs {NEED}')
    print(f'  {bad.sum()} under {NEED} m, {(D["clear"]<0).sum()} of them touching or under the ground')
    # doors: foot of the plank is .1 above the door's own floor; how deep its steps go is read from the stone near it
    g=ground(G);worst=[];ST=np.concatenate([p.v['stone'][0] for n,p in G.parts.items() if n.startswith('SM_Town')])
    for m in G.marks:
        if m[0]!='door' or m[8]>=900:continue
        d=np.array(m[4:6]);t=np.array([-d[1],d[0]]);u=np.linspace(-.56,.56,9)[:,None,None];s=np.linspace(.05,1.05,6)[None,:,None];P=np.array(m[1:3])+t*u+d*s;z=g(P[...,0],P[...,1]);f=m[3]-1.0;r=ST[:,:2]-np.array(m[1:3]);k=ST[(np.abs(r@t)<1.15)&(r@d>.3)&(r@d<1.1)&(ST[:,2]>f-3)&(ST[:,2]<f+.2)];foot=float(k[:,2].min());worst.append((float(z.max()-f-.1),float(foot-z.min()),int(m[8])))
    bur=sorted([w for w in worst if w[0]>.25],reverse=True);flo=sorted([w for w in worst if w[1]>0],key=lambda w:-w[1])
    print(f'DOORS: {len(worst)} front doors, {len(bur)} with ground more than .25 m up the plank',[(w[2],round(w[0],2)) for w in bur[:12]],f'| {len(flo)} whose steps hang in the air',[(w[2],round(w[1],2)) for w in flo[:12]])
    if '--csv' in sys.argv:
        with open(sys.argv[sys.argv.index('--csv')+1],'w') as f:
            f.write('owner,east,north,outward_e,outward_n,width,height,glass_bottom,clearance,worst_e,worst_n,needed,ok\n')
            for i in range(len(bad)):f.write(f'{owner(D["c"][i])},'+','.join('%.2f'%v for v in(*D['c'][i],*D['out'][i],D['w'][i],D['h'][i],D['lo'][i],D['clear'][i],*D['at'][i],NEED))+f',{int(not bad[i])}\n')
    sys.exit(bool(bad.any() or bur or flo))
