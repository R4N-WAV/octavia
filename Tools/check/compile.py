"""Compiles the game's C++ against small stand-ins for the Unreal types (Tools/check/ue), without Unreal. Finds typing mistakes, wrong argument types and missing members in our own code.
It proves nothing about the engine itself. Needs clang++. usage: python Tools/check/compile.py [folder with other sources]"""
import os,re,subprocess,sys,glob,shutil
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));U=R+'/Tools/check/ue';S=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else R+'/Source/Octavia';W=R+'/.cache/compile'+('_other' if len(sys.argv)>1 else '');shutil.rmtree(W,ignore_errors=True);os.makedirs(W+'/inc');cc=shutil.which('clang++') or sys.exit('clang++ is needed for this check')
def base(s): # what UHT would generate: Super
    return re.sub(r'(class|struct)\s+(\w+)\s*:\s*public\s+(\w+)(\s*\{\s*)GENERATED_BODY\(\)',lambda m:f'{m[1]} {m[2]} : public {m[3]}{m[4]} public: using Super = {m[3]}; static UClass* StaticClass(); private: ' if m[1]=='class' else f'{m[1]} {m[2]} : public {m[3]}{m[4]} using Super = {m[3]}; ',s)
names=[]
for f in glob.glob(S+'/*.h')+glob.glob(S+'/*.cpp'):
    s=open(f,encoding='utf8').read();n=os.path.basename(f);names.append(n)
    for i in re.findall(r'#include "([^"]+)"',s): # every engine header is the same stand-in
        if not os.path.exists(os.path.join(S,i)):p=W+'/inc/'+i;os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'w').write('#pragma once\n#include "Engine.h"\n')
    s=re.sub(r'(U(?:CLASS|STRUCT)\([^()]*\)|UPROPERTY\([^()]*\)|UFUNCTION\([^()]*\))',lambda m:' '*len(m[0]),s);open(W+'/'+n,'w').write(f'#line 1 "{n}"\n'+base(s))
if len(sys.argv)<2:open(W+'/AllTogether.cpp','w').write(''.join(f'#include "{n}"\n' for n in sorted(names) if n.endswith('.cpp') and n!='Octavia.cpp'));names.append('AllTogether.cpp') # Unreal joins files like this when it builds
def run(n):return n,subprocess.run([cc,'-std=c++20','-fsyntax-only','-ferror-limit=0','-Wall','-Wno-unused','-Wno-mismatched-tags','-Wno-undefined-internal','-Wno-undefined-inline','-Wno-inconsistent-missing-override','-Wno-overloaded-virtual','-Wno-reorder','-Wno-deprecated-declarations','-Wno-null-dereference','-Wno-tautological-undefined-compare','-Wno-dangling-else','-Wno-parentheses','-Wno-misleading-indentation','-Wno-undefined-var-template','-I',W+'/inc','-I',W,'-I',U,W+'/'+n],capture_output=True,text=True).stderr
from concurrent.futures import ThreadPoolExecutor
bad=0
with ThreadPoolExecutor(4) as X:
    for n,e in X.map(run,[n for n in sorted(names) if n.endswith('.cpp') and n!='Octavia.cpp']):
        k=len(re.findall(r'(?:error|warning):',e));bad+=k;print(f'{n}: '+('compiles against the stand-ins' if not k else f'{k} problems'))
        if k:print('\n'.join([l[:230] for l in e.split('\n') if 'error:' in l or 'warning:' in l][:int(os.environ.get('MAXL','40'))]))
sys.exit(bad>0)
