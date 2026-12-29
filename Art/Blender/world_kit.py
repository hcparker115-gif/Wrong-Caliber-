"""Ground-mounted Section B scenery. Model in cm, export in metres, Unreal Y = -Blender Y."""
from pathlib import Path
import sys, math, random, bpy, bmesh
from math import pi,tau,sin,cos,radians as rd
from mathutils import Vector as V, Matrix, Euler
sys.path.insert(0,str(Path(__file__).resolve().parent))
import wckit as w, scenery_io as io, dress as d
from world_maps import keys
from dress import B,C,L,P,R,curve,group,bolt,mesh,hose,O,S
models={}
def model(yaw,pitch,focus,rad):
    def reg(fn):
        models[fn.__name__]=(fn,(yaw,pitch),focus,rad)
        return fn
    return reg
def beam(k,p,q,a,b=None,bevel=0):
    return R(k,p,q,bevel,rect=(a,b or a))
def ring(k,p,r,ri,h,axis='Z',n=32,b=0):
    return d.put(w.tube(r,ri,h,p,None,axis,n,b),k)
def batch():return len(d.bits)
def turn(i,p=O,r=O):
    mat=Matrix.Translation(p)@Euler(tuple(map(rd,r))).to_matrix().to_4x4()
    for o,k in d.bits[i:]:o.matrix_world=mat@Matrix.LocRotScale(o.location,o.rotation_euler,o.scale)
def tag(k,p,width,height,side=0,depth=.32):
    return B(k,p,(depth,width,height),0,(0,0,side))
def assemble(name):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    vs=[];fs=[];uv=[];g=math.ceil(math.sqrt(len(keys[name])))
    rng=random.Random(39)
    for o,k in d.bits:
        tile=keys[name].index(k);col=tile%g;row=tile//g
        e=o.evaluated_get(dg);me=e.to_mesh();idx=len(vs)
        pts=[v.co.copy() for v in me.vertices]
        vs.extend([o.matrix_world@p*.01 for p in pts])
        lo=[min(p[j] for p in pts) for j in range(3)]
        width=[max(p[j] for p in pts)-lo[j] for j in range(3)]
        flip=rng.random()<.5 and k in ('con','spall','ash','iron','cream','teal','rust','brick','buff','plaster','soot','dark','wood')
        for poly in me.polygons:
            f=list(poly.vertices);fs.append(tuple(idx+i for i in f))
            axis=max(range(3),key=lambda j:abs(poly.normal[j]))
            a,b=[j for j in range(3) if j!=axis]
            for i in f:
                p=pts[i];u=(p[a]-lo[a])/max(width[a],1.e-7);v=(p[b]-lo[b])/max(width[b],1.e-7)
                if (poly.normal[axis]<0) ^ (axis==1) ^ flip:u=1-u
                uv.append(((col+.04+.92*u)/g,1-(row+.04+.92*(1-v))/g))
        e.to_mesh_clear()
    for o,k in d.bits:bpy.data.objects.remove(o,do_unlink=True)
    d.bits.clear()
    a=io.mesh(name,vs,fs,uv,39)
    bm=bmesh.new();bm.from_mesh(a.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
    bmesh.ops.dissolve_degenerate(bm,dist=1.e-6,edges=list(bm.edges))
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bad=[f for f in bm.faces if f.calc_area()<=1.e-13]
    if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
    bm.to_mesh(a.data);bm.free();a.data.update()
    bpy.context.view_layer.update()
    io.apply_maps(a,name)
    if name.endswith('_Lens'):
        nt=a.data.materials[0].node_tree
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1.4
    return a
def audit(a):
    name=a.name
    limit=150000 if name in ('Baths','Ruin_A','Ruin_B','Ruin_C') else 40000
    print('RESULT',name,len(a.data.polygons),[round(x,5) for x in a.dimensions],flush=True)
    io.stats(a,limit)
    assert min(p.area for p in a.data.polygons)>1.e-13,name
    if not io.FINAL:return
    w.export(a);io.check(a,limit)
    if name in ('Courier_Skiff','Baths'):
        bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/name/('SM_'+name+'.fbx')),use_image_search=False)
        b,=bpy.context.selected_objects
        ue=[(p.x,-p.y,p.z) for p in (b.matrix_world@v.co for v in b.data.vertices)]
        if name=='Courier_Skiff':
            top=[p for p in ue if p[2]>1.595]
            assert top and all(x < -1.5 and y>.20 for x,y,z in top)
            print('CHECK Unreal asymmetric aerial',top[:3],flush=True)
        else:
            for side in (-1,1):
                count=sum(1 for x,y,z in ue if abs(x)<11.5 and y*side>8 and 3.6<z<7.8)
                print('CHECK Baths UE side, mid-height central facade vertices',side,count,flush=True)
                assert count==0 if side==-1 else count>60
        bpy.data.objects.remove(b,do_unlink=True)
def render(objs,name,angle,focus,radius):
    final=io.FINAL or '--large' in sys.argv
    for close in [False,True]:
        w.render(objs,name+('_close' if close else '')+'.jpg',yaw=angle[0]+(10 if close else 0),
            pitch=angle[1]+(6 if close else 0),res=(1200,840) if final else (590,413),samples=10 if final else 3,
            focus=focus if close else None,focus_radius=radius if close else None,fill=1.065)
def run():
    for name in sys.argv[sys.argv.index('--')+1:]:
        if name not in models:continue
        w.reset();d.bits=[];random.seed(718)
        fn,ang,f,r=models[name];fn();a=assemble(name)
        audit(a)
        if '--count' not in sys.argv:
            objs=[a]
            if name+'_Lens' in models:
                models[name+'_Lens'][0]()
                objs.append(assemble(name+'_Lens'))
            render(objs,name,ang,f,r)
            if '--reverse' in sys.argv:
                w.render(objs,name+'_reverse.jpg',yaw=ang[0]+180,pitch=17,res=(900,630),samples=5,fill=1.06)


def inspect_exports():
    """Read only. Blender -b -P world_kit.py -- --audit"""
    import struct,numpy as np
    from mathutils.bvhtree import BVHTree
    from world_maps import size
    w.reset()
    target={'Courier_Skiff':(6,3.6,1.6),'Courier_Bin':(1.3,1.3,.9),'City_Pad':(6.6,4.4,.08),
            'Parts_Crate':(.9,.6,.6),'Fuel_Drum':(.6,.6,.9),'Baths':(36,18,11),
            'Ruin_A':(24,14,15),'Ruin_B':(18,16,9),'Ruin_C':(30,14,20),
            'Overpass':(30,9,None),'Beacon':(None,1.6,2.6),'Fuel_Pump':(None,None,1.9),
            'Bus_Wreck':(11,None,None),'Water_Tower':(None,None,24)}
    total=0
    for name in keys:
        path=Path(w.EXPORT)/name
        for key in ('BaseColor','Normal','Roughness','Metallic'):
            with (path/f'T_{name}_{key}.png').open('rb') as f:
                header=f.read(26)
                assert header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',header[16:24])==(size(name),)*2
                assert header[24:26]==bytes([8,2 if key in ('BaseColor','Normal') else 0])
        for suffix in ('','_close'):
            assert (Path(w.RENDERS)/(name+suffix+'.jpg')).stat().st_size>2000
        bpy.ops.import_scene.fbx(filepath=str(path/f'SM_{name}.fbx'),use_image_search=False)
        a,=bpy.context.selected_objects;me=a.data
        assert len(me.materials)==len(me.uv_layers)==1 and a.location.length<1e-5
        assert len(me.loops)==len(me.polygons)*3
        points=[a.matrix_world@v.co for v in me.vertices]
        lo=np.min(points,axis=0);hi=np.max(points,axis=0)
        uv=np.empty(len(me.loops)*2,dtype='f');me.uv_layers.active.data.foreach_get('uv',uv)
        assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
        if name in target:
            assert abs(lo[2])<.0001,(name,lo)
            for got,required in zip(hi-lo,target[name]):
                if required!=None:assert abs(got-required)<.0001,(name,got,required)
        if name in ('Courier_Bin','Baths','Overpass','Courier_Skiff'):
            tree=BVHTree.FromPolygons(points,[p.vertices[:] for p in me.polygons],all_triangles=True)
            def ray(p,v):
                hit=tree.ray_cast(p,v)[0]
                assert hit!=None,(name,p)
                return hit
            if name=='Courier_Bin':
                for x,h in ((0,.15),(.62,.85)):assert abs(ray((x,0,2),(0,0,-1)).z-h)<.0001
            elif name=='Overpass':
                assert abs(ray((0,0,1),(0,0,1)).z-9)<.0001
            elif name=='Baths':
                y=[ray((x,12,3.85),(0,-1,0)).y for x in (-4,0,4)]
                assert max(y)<-8
                print('CHECK Baths first hits Unreal Y',[-u for u in y],flush=True)
            else:
                for x in (-.68,.68):assert abs(ray((x,0,2),(0,0,-1)).z-.56)<.0001
                for s in S:
                    for t in S:assert abs(ray((2.2*s,t,2),(0,0,-1)).z-1.045)<.0001
        total+=len(me.polygons)
        print('AUDIT',name,len(me.polygons),[round(u,5) for u in hi-lo],flush=True)
        bpy.data.objects.remove(a,do_unlink=True)
    print('AUDIT total',len(keys),total,flush=True)
if __name__=='__main__' and '--audit' in sys.argv:inspect_exports()

