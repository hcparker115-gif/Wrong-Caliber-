import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
import numpy as np,struct
def measure(name,root):
    clear();a=load(name,root);m=a.data;data=shape(a)
    with open(root/name/('T_'+name+'_BaseColor.png'),'rb') as f:
        f.seek(16);size=struct.unpack('>I',f.read(4))[0]
    area=total=0
    layer=m.uv_layers.active.data
    for tri in m.loop_triangles:
        x,y,z=[layer[i].uv for i in tri.loops]
        total+=abs((x-z).cross(y-z))/2
        area+=tri.area
    data.update(size=size,density=round(size*(total/area)**.5),minArea=min(t.area for t in m.loop_triangles))
    print(name,data,flush=True)
    return data
refs=['EmpWater_Gun','EmpWater_Mount','EmpWater_Barrel','H9_1','Auto_Base','Auto_762']
if 'baseline' in args:
    (proof/'baseline.json').write_text(json.dumps({n:measure(n,old) for n in names+refs},indent=2))
def check():
    from bw_kit_g import chain
    from sv16_audit import slide
    out={};base=json.loads((proof/'baseline.json').read_text())
    for n in names:
        ref=base[n];data=measure(n,dest);a=bpy.context.selected_objects[0]
        assert np.allclose(a.matrix_world,np.eye(4),atol=1e-5)
        assert all(ref[k]==data[k] for k in ['material','colors','uv','size']),n
        assert np.max(np.abs(np.array(ref['bounds'])-data['bounds']))<.001,n
        assert data['tris']<=ref['tris']*(1.25 if n.startswith(('BW_Rails','BW_Belt','BW_Edge')) or n.endswith('Bucket') else 1.5)
        assert data['minArea']>1e-13 and np.isfinite([p.co[:] for p in a.data.vertices]).all()
        uv=np.array([v.uv[:] for v in a.data.uv_layers.active.data])
        assert np.isfinite(uv).all() and uv.min()>=-1e-5 and uv.max()<=1.00001,n
        for tag in ('BaseColor','Normal','Roughness','Metallic','Paint'):
            path=dest/n/f'T_{n}_{tag}.png'
            im=bpy.data.images.load(str(path))
            assert tuple(im.size)==(data['size'],)*2
            bpy.data.images.remove(im)
        if n.endswith('_Surface'):
            fn=f'SM_{n}.fbx'
            assert (dest/n/fn).read_bytes()==(old/n/fn).read_bytes()
        if ref['colors']:
            mask=slide(a);assert mask.any() and not mask.all()
            p=np.array([v.co[:] for v in a.data.vertices])[mask]*100
            data['moving']=len(p)
            if n=='SV_Feed_Box':assert p[:,2].max()<0
            if n.endswith('Action'):assert p[:,1].max()<-5.99
            if n.endswith('Barrel'):assert p[:,0].min()>9 and abs(p[:,0].max()-40)<.001
        if n=='BW2_Lift_Bucket':
            verts=[v.co for v in a.data.vertices];lo=2;hi=0
            for j in range(384):
                p,b=chain(j*(2.24+tau*.24)/384);m=Matrix.Translation(p)@Matrix.Rotation(b,4,'Y')
                v=[m@q for q in verts];lo=min(lo,min(q.z for q in v));hi=max(hi,max(q.z for q in v))
                assert max(abs(q.x) for q in v)<=.5
            assert 0<lo<hi<2;data['sweep_cm']=[lo*100,hi*100]
        if n=='BW_Hull':
            source=load(n,old)
            # Include the stowed ladder in the comparison, a ray through a rung should hit.
            for x in np.linspace(-10.93,-9.87,25):
                for y in np.linspace(-.53,.53,25):
                    hit,p,*_=a.ray_cast((x,y,5),(0,0,-1))
                    orig,q,*_=source.ray_cast((x,y,5),(0,0,-1))
                    assert hit==orig and (not hit or abs(p.z-q.z)<.001),(x,y,p,q)
            for x,y in ((-11.5,0),(-9,0),(5,6.4),(-8.41,7.39),(11,-6.42)):
                hit,p,*_=a.ray_cast((x,y,5),(0,0,-1));assert hit and abs(p.z-4.2)<.005,(x,y,p)
        data['before']=ref['tris'];out[n]=data
    (proof/'measured.json').write_text(json.dumps(out,indent=2))
    print('MATCH AUDIT PASS',len(out),flush=True)
def combinations():
    import sv16_audit as audit
    source=json.loads((proof/'baseline.json').read_text())
    audit.limits.update({n[3:]:int(source[n]['tris']*1.5) for n in gun})
    clear()
    for k in audit.models:
        n='SV_'+k
        a=load(n,dest if n in gun else old);m=a.data
        audit.verify(a,n)
        v=audit.h.points(a)
        f=np.array([p.vertices[:] for p in m.polygons])
        audit.parts[k]=audit.Solid(k,v,f);audit.masks[k]=audit.slide(a)
        bpy.data.objects.remove(a,do_unlink=True)
    audit.sweep()
if 'check' in args:check()
if 'fit' in args:combinations()
