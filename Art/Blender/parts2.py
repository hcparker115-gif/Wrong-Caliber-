"""Shared inspection and proof helpers for hands, crane, ground props and duct."""
import os, sys, math, bpy
from mathutils import Vector as V, Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wckit as k
from scenery_io import apply_maps
final='--final' in sys.argv
def loadmesh(name,maps=True):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=os.path.join(k.EXPORT,name,'SM_'+name+'.fbx'),use_image_search=False)
    a,=bpy.context.selected_objects
    if maps:apply_maps(a,name)
    return a
def bounds(a):
    bpy.context.view_layer.update()
    p=[a.matrix_world@v.co for v in a.data.vertices]
    return [[round(f(q[i] for q in p),6) for i in range(3)] for f in (min,max)]
def count(a):return sum(len(p.vertices)-2 for p in a.data.polygons)
def deliver(a,limit,res=2048):
    n=a.name;t=count(a)
    print('BUILT',n,t,bounds(a),flush=True)
    if not final:return
    assert t<=limit,(n,t)
    if res:k.bake(a,res,4)
    k.export(a)
    b=loadmesh(n,False)
    assert count(b)==t and b.location.length<1e-5 and len(b.data.uv_layers)==1
    assert len(b.data.materials)==1
    assert max(abs(x-y) for r,s in zip(bounds(a),bounds(b)) for x,y in zip(r,s))<.00003
    assert all(math.isfinite(x) and -.0001<=x<=1.0001 for v in b.data.uv_layers.active.data for x in v.uv)
    print('ROUNDTRIP',n,t,bounds(b),flush=True)
    bpy.data.objects.remove(b,do_unlink=True)
def shot(objs,name,yaw,pitch,at=None,r=None,close=False,fill=1.05):
    k.render(objs,name+('_close' if close else '')+'.jpg',yaw=yaw,pitch=pitch,focus=at,focus_radius=r,fill=fill,
             res=(1360,960) if final else (560,396),samples=16 if final else 4)
if __name__=='__main__':
    k.reset()
    a=loadmesh('Bucket_Handle',False)
    p=[a.matrix_world@v.co for v in a.data.vertices if abs(v.co.y)<.002]
    print('GRIP',bounds(a),len(p),sum(p,V())/len(p),flush=True)


def audit(names):
    """Fresh-session disk check independent of the source meshes and in-memory bakes."""
    for name in names:
        k.reset()
        b=loadmesh(name,False)
        assert b.location.length<1e-5 and len(b.data.uv_layers)==1 and len(b.data.materials)==1
        assert all(math.isfinite(v) and -.0001<=v<=1.0001 for p in b.data.uv_layers.active.data for v in p.uv)
        assert all(len(p.vertices)==3 for p in b.data.polygons)
        n=0
        if name!='HoseTube':
            for t in ('BaseColor','Normal','Roughness','Metallic'):
                img=bpy.data.images.load(os.path.join(k.EXPORT,name,'T_'+name+'_'+t+'.png'))
                assert img.size[0]==img.size[1] and img.size[0] in (1024,2048,4096)
                assert not n or img.size[0]==n
                n=img.size[0]
        print('DISK',name,count(b),n,bounds(b),flush=True)


if __name__=='__main__':
    names='Hand_Bucket Hand_Turret_L Hand_Turret_R Hand_Turret762_R Crane_Base Crane_Jib Crane_Trolley Crane_GrabTop Crane_ClawL Crane_ClawR Crane_Cable Grass_A Grass_B Grass_C Rock_A Rock_B Debris_A HoseTube'.split()
    audit([n for n in names if n in sys.argv] or names)
    if 'Crane_ClawL' in sys.argv or '--all' in sys.argv:
        k.reset()
        for s,part in [(-1,'Crane_ClawL'),(1,'Crane_ClawR')]:
            a=loadmesh(part,False)
            tip=min(a.data.vertices,key=lambda v:v.co.z).co.copy()
            for angle in (0,12,24,36):
                a.rotation_euler.y=-s*math.radians(angle)
                box=bounds(a)
                print('JAW',part,angle,box,a.matrix_world@tip)
                assert s*(a.matrix_world@tip).x>=-.001
                assert s*(box[0 if s>0 else 1][0])>-.12
            assert s*(a.matrix_world@tip).x>.56
        c=loadmesh('Crane_Cable',False)
        assert [b[2] for b in bounds(c)]==[-1.,0.]

