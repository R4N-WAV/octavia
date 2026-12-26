"""Animations keep each MetaHuman's own bone lengths."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
for p in eal.list_assets('/Game/MetaHumans',True):
    a=unreal.load_asset(p)
    if isinstance(a,unreal.Skeleton):log(p.split('.')[0],'was',unreal.OctTools.keep_proportions(a),'saved',eal.save_loaded_asset(a,False))
log('PROP OK')
