"""Finds broken C++ syntax (missing brackets, stray text) in the game code without Unreal. Needs: pip install tree_sitter tree_sitter_cpp. This is not a compile."""
import glob,os,re,sys
import tree_sitter as ts,tree_sitter_cpp as tc
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));P=ts.Parser(ts.Language(tc.language()));bad=0
for f in sorted(glob.glob(R+'/Source/Octavia/*.h')+glob.glob(R+'/Source/Octavia/*.cpp')):
    s=open(f,encoding='utf8').read()
    # Unreal's marker macros are not C++ to a plain parser: blank them, keep the length and the lines
    s=re.sub(r'\b(UCLASS|USTRUCT|UPROPERTY|UFUNCTION|GENERATED_BODY)\([^()]*\)',lambda m:' '*len(m[0]),s);b=s.encode();st=[P.parse(b).root_node]
    while st:
        n=st.pop()
        if n.type=='ERROR' or n.is_missing:bad+=1;print(f'{os.path.relpath(f,R)}:{n.start_point[0]+1}:{n.start_point[1]+1}',n.type,b[n.start_byte:n.end_byte][:70])
        else:st+=n.children
print('syntax problems:',bad);sys.exit(bad>0)
