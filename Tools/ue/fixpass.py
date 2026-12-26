import os;d=os.path.dirname(os.path.abspath(__file__))
for f in('rootfix.py','living.py'):exec(compile(open(d+'/'+f,encoding='utf8').read(),d+'/'+f,'exec'),{'__file__':d+'/'+f,'__name__':f})
