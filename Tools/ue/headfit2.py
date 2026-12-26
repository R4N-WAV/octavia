import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from oct import *
def head(m):
    q=unreal.SkeletonModifier();q.set_skeletal_mesh(m);t=q.get_bone_transform('head',True);b=m.get_bounds();return [round(x,2) for x in(t.translation.x,t.translation.y,t.translation.z)],'crown',round(b.origin.z+b.box_extent.z,2)
B='/MetaHumanCharacter/Optional/Grooms/Bindings/'
for n in('Hair/Hair_L_Straight_Binding','Eyebrows/Eyebrows_M_SlightArch_Binding','Hair/Hair_M_BobCurly_Binding','Hair/Hair_S_BobLayered_Binding'):
    a=need(B+n)
    for k in('source_skeletal_mesh','target_skeletal_mesh'):
        s=a.get_editor_property(k);log(n.split('/')[-1],k,(s.get_path_name(),*head(s)) if s else None)
g=need(G+'/Hair/Maren/Hair_L_Straight')
w=unreal.EditorLevelLibrary.get_editor_world() if hasattr(unreal,'EditorLevelLibrary') else None
a=unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.Actor,unreal.Vector(0,0,0));S=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem);h=S.k2_gather_subobject_data_for_instance(a);r,f=S.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h[0],new_class=unreal.GroomComponent));L=unreal.SubobjectDataBlueprintFunctionLibrary;c=L.get_object(L.get_data(r))
for p in('Hair/Maren/Hair_L_Straight','Hair/Maren/Eyebrows_M_SlightArch','Hair/Weaver/Hair_M_BobCurly','Hair/Elder/Hair_S_BobLayered'):
    c.set_groom_asset(need(G+'/'+p));o,e,_=unreal.SystemLibrary.get_component_bounds(c);log(p,'z',round(o.z-e.z,1),round(o.z+e.z,1),'y',round(o.y-e.y,1),round(o.y+e.y,1),'x',round(e.x,1))
log('FIT2 OK')
