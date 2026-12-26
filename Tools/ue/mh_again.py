import os
os.environ['MHSTEP']=os.environ.get('MHSTEP2','body eyes');os.environ['KEEP']='1'
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'mh_sculpt.py')
exec(compile(open(f,encoding='utf8').read(),f,'exec'),{'__file__':f,'__name__':'sculpt'})
