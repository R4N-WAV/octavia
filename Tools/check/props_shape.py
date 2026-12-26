"""Body-height shapes of the solid props, metres, prop space (front -Y): what you see, and what the game makes solid.
LOOK was measured from Tools/art/world_props.py. solid() reads the boxes out of OctGame.cpp so the check follows the game."""
import math,re,struct,numpy as np
def b(x0,y0,z0,x1,y1,z1):return(x0,y0,z0,x1,y1,z1)
LOOK={'Barrels':[b(-.32,-.75,0,.99,.41,.88)],'Crates':[b(-.4,-.4,0,1.15,.42,1.2)],'Sacks':[b(-.27,-.23,0,.8,.33,.8)],'Bench':[b(-.95,-.21,0,.95,.21,.475)],'Table':[b(-.6,-.92,0,.6,.92,1.12)],
 'HandCart':[b(-.75,-1,0,.7,1.24,1.26)],'Well':[b(-1.12,-1.12,0,1.12,1.12,2.8)],'LampPost':[b(-.2,-.2,0,.2,.2,3.3)],
 **{f'Stall_{k}':[b(-1.3,-.87,0,1.3,.22,2.1),b(-1.3,.7,0,-1.1,.87,2.5),b(1.1,.7,0,1.3,.87,2.5)] for k in('Bread','Fruit','Pottery')},**{k:[b(-.2,-.2,0,.2,.2,4)] for k in('Tree_A','Tree_B','Tree_C','Conifer_A','Conifer_B','Conifer_C')},'Nook':[]}
def arc(n,r0,r1,hw,h):
    """the curved back of a seat alcove as turned boxes: (centre angle, box around the middle of the wall)"""
    return[(math.pi*(.09+.82*(k+.5)/n),r0,r1,hw,h) for k in range(n)]
NOOK_LOOK=arc(23,2.48,3.04,.17,1.36) # measured from nook() in world_props.py
FULL={'Barrels':b(-.318,-.748,0,.993,.413,.88),'Crates':b(-.405,-.405,0,1.155,.425,1.215),'Sacks':b(-.27,-.226,0,.799,.329,.803),'Bench':b(-.95,-.21,-.1,.95,.21,.475),'Table':b(-.6,-.925,0,.6,.925,1.122),'HandCart':b(-.751,-2.104,0,.703,1.237,1.26),'Well':b(-1.3,-1.139,-.1,1.285,1.134,2.876),**{f'Stall_{k}':b(-1.55,-1.22,-.1,1.55,1.2,2.75) for k in('Bread','Fruit','Pottery')}}
def solid(R):
    S={k:[v] for k,v in FULL.items()};s=open(R+'/Source/Octavia/OctGame.cpp',encoding='utf8').read()
    for k,q in re.findall(r'\{ TEXT\("(\w+)"\), \{((?: FBox\(FVector\([^()]*\), FVector\([^()]*\)\),?)+) \} \}',s): # engine space is cm with Y mirrored
        S[k]=[b(x0/100,-y1/100,z0/100,x1/100,-y0/100,z1/100) for x0,y0,z0,x1,y1,z1 in[[float(n) for n in re.findall(r'-?[\d.]+',t)] for t in re.findall(r'FBox\((.*?\))\)',q)]]
    for k in('Tree_A','Tree_B','Tree_C','Conifer_A','Conifer_B','Conifer_C'):S[k]=[b(-.2,-.2,0,.2,.2,2.6)]
    m=re.search(r'NookN = (\d+);',s);q=re.search(r'FMath::Cos\(a\) \* (\d+).*?FBox\(FVector\((-?\d+), (-?\d+), (-?\d+)\), FVector\((\d+), (\d+), (\d+)\)\)',s) if m else None
    S['Nook']=[] ;S['nook_arc']=arc(int(m[1]),(int(q[1])+int(q[2]))/100,(int(q[1])+int(q[5]))/100,int(q[6])/100,int(q[7])/100) if m else []
    S['LampPost']=[b(-.13,-.13,0,.13,.13,3)];return S
def corners(q,v):
    a=math.radians(q[3]);c,s=math.cos(a),math.sin(a);return[(q[0]+q[6]*(x*c-y*s),q[1]+q[6]*(x*s+y*c)) for x,y in((v[0],v[1]),(v[3],v[1]),(v[3],v[4]),(v[0],v[4]))]
def arc_corners(q,seg):
    """floor plan of one turned box of a seat alcove standing at instance q"""
    a,r0,r1,hw,_=seg;y=math.radians(q[3]);c,s=math.cos(y+a),math.sin(y+a);return[(q[0]+q[6]*(r*c-t*s),q[1]+q[6]*(r*s+t*c)) for r,t in((r0,-hw),(r1,-hw),(r1,hw),(r0,hw))]
def instances(R):
    B=open(R+'/Content/Data/instances.bin','rb').read();o=4;I={}
    for _ in range(struct.unpack_from('<i',B)[0]):
        l=struct.unpack_from('<i',B,o)[0];n=B[o+4:o+4+l].decode();o+=4+l;c=struct.unpack_from('<i',B,o)[0];o+=4;I[n]=np.frombuffer(B,'<f4',7*c,o).reshape(-1,7);o+=28*c
    return I
