"""Bring in Maren's travel clothes and correct the Blender root scale."""
import sys,os;d=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,d)
from oct import *
src=open(d+'/living.py',encoding='utf8').read();exec(src[src.index('def ui('):src.index('def people()')],globals())
p=G+'/People/SK_MarenTravel';imp([SA+'\\People\\SK_MarenTravel.fbx'],G+'/People',ui());m=need(p);dress(m,'MarenTravel',lambda k:next((x for x in(G+'/Mat/'+k,G+'/Mat/MT_'+k) if eal.does_asset_exist(x)),G+'/Mat/MT_coat'))
q=unreal.SkeletonModifier();q.set_skeletal_mesh(m);N=[str(x) for x in q.get_all_bone_names()];t=q.get_bone_transform(N[0],False);log('root',N[0],round(t.scale3d.x,2))
if abs(t.scale3d.x-1)>.01:t.scale3d=unreal.Vector(1,1,1);log('set',q.set_bone_transform(N[0],t,True),q.commit_skeleton_to_skeletal_mesh())
eal.save_loaded_asset(m,False);eal.save_directory(G+'/People',True,True);r=unreal.SkeletonModifier();r.set_skeletal_mesh(need(G+'/MH/Geo/MHC_Maren_FullBody'));q=unreal.SkeletonModifier();q.set_skeletal_mesh(m)
for b in('pelvis','spine_05','thigh_l','hand_l'):
    A,B=q.get_bone_transform(b,True).translation,r.get_bone_transform(b,True).translation;log(b,'clothes',round(A.x,1),round(A.y,1),round(A.z,1),'body',round(B.x,1),round(B.y,1),round(B.z,1))
log('slots',[str(s.get_editor_property('material_interface').get_name()) for s in m.get_editor_property('materials')]);log('TRAVEL OK')
