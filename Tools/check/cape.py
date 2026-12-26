"""Runs the heroine's cape (UOctCape, cut out of Source/Octavia/OctGame.cpp as it stands) on a moving stand-in body and measures steadiness, stretch, sinking into the body and cost.
No Unreal: Tools/check/cape_world.h gives the few maths types it needs. The body is capsules on a simple walk, so this judges the cloth, not the look. usage: python Tools/check/cape.py [other OctGame.cpp]"""
import os,re,shutil,subprocess,sys
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));f=sys.argv[1] if len(sys.argv)>1 else R+'/Source/Octavia/OctGame.cpp';s=open(f,encoding='utf8').read()
a=s.index('void UOctCape::Start(');b=s.index('// ---------------------------------------------------------------- heroine');h=open(os.path.join(os.path.dirname(f),'OctGame.h'),encoding='utf8').read();c=h[h.index('static const int32 NX = 19'):];c=c[:c.index('\n};')]
W=R+'/.cache/cape'+('_other' if len(sys.argv)>1 else '');os.makedirs(W,exist_ok=True);cc=shutil.which('clang++') or shutil.which('g++') or sys.exit('no C++ compiler')
open(W+'/cape.inc','w').write(s[a:b]);open(W+'/cape_members.inc','w').write(c+'\n')
subprocess.run([cc,'-std=c++20','-O2','-w','-I',W,'-o',W+'/cape',R+'/Tools/check/cape_test.cpp'],check=True);sys.exit(subprocess.run([W+'/cape']).returncode)
