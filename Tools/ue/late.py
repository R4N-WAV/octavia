import os,sys;d=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,d)
def run(f,**e):
    os.environ.update(e);exec(compile(open(d+'/'+f,encoding='utf8').read(),d+'/'+f,'exec'),{'__file__':d+'/'+f,'__name__':f})
if not os.environ.get('NOMAT'):run('materials.py',OCT_STEP='maren')
run('strands.py',WHO=os.environ['HAIRWHO'])
if os.environ.get('DRESSWHO'):run('dress.py',WHO=os.environ['DRESSWHO'])
if os.environ.get('DRESSWHO'):run('link.py')
