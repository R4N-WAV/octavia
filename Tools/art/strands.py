"""Writes hair curves to Alembic for Unreal grooms. Curves are arrays (n, points, 3) in metres; exported in centimetres."""
import bpy,numpy as np,os
def write(path,groups):
    P=[];S=[];R=[]
    for C,r0,r1 in groups:
        C=np.asarray(C,'f8');n,k,_=C.shape;P.append(C.reshape(-1,3));S+= [k]*n;R.append(np.tile(np.linspace(r0,r1,k),n))
    P=np.concatenate(P);R=np.concatenate(R);h=bpy.data.hair_curves.new('groom');h.add_curves(S);h.attributes['position'].data.foreach_set('vector',(P*100).astype('f4').ravel());a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT');a.data.foreach_set('value',(R*100).astype('f4'));o=bpy.data.objects.new('groom',h);bpy.context.scene.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.wm.alembic_export(filepath=path,selected=True,start=1,end=1,flatten=True,global_scale=1.0,export_hair=True,export_particles=False,curves_as_mesh=False,as_background_job=False);bpy.data.objects.remove(o);print('EXPORT',os.path.basename(path),len(S),'strands',len(P),'points','bounds',P.min(0).round(3),P.max(0).round(3),flush=True)
