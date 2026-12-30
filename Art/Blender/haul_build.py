import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
if 'measure' in args:
    clear()
    for n in 'Cart_Body Cart_Steer Cart_Wheel Courier_Skiff Courier_Fan Auto_Base Auto_Yoke Auto_762 BW_Ramp_1'.split():
        o=load(n,dest if n.startswith('Cart') else old)
        print(n,shape(o))
import tempfile,subprocess,traceback,shutil,struct
from haul_parts import make_all
from mathutils.bvhtree import BVHTree
import numpy as np
stage=Path(tempfile.gettempdir())/'wc-haul-crew-19'
stage.mkdir(exist_ok=True)
folder=art/'Concepts'/'Truck'
clear()
reg=make_all()
armour='armour' in args
if armour:
    import haul_armour
    haul_armour.make()
    # The previous meshes are read-only references. Mirror them into a clean staging area.
    stage=stage/'armour'
    stage.mkdir(exist_ok=True)
    for key,p in reg.items():
        if key not in haul_armour.names:
            f='SM_'+p.name+'.fbx'
            (stage/p.name).mkdir(exist_ok=True)
            shutil.copyfile(dest/p.name/f,stage/p.name/f)
w.EXPORT=str(stage)
def readback(n,root):
    ob=load(n,root);me=ob.data
    assert len(me.uv_layers)==len(me.materials)==1 and ob.location.length<1e-5,n
    uv=np.array([tuple(p.uv) for p in me.uv_layers[0].data]).reshape(-1,3,2)
    a,b=(uv[:,1]-uv[:,0]).T;c,d=(uv[:,2]-uv[:,0]).T
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1 and np.min(abs(a*d-b*c))>1e-13,(n,np.min(abs(a*d-b*c)))
    return ob
def build():
    failed=[]
    for key,p in reg.items():
        if armour and key not in haul_armour.names:continue
        if not ('all' in args or key in args or 'count' in args):continue
        try:
            n=p.name;ob,layout=p.mesh();data=shape(ob)
            print('MESH',key,data['tris'],p.limit,data['bounds'],flush=True)
            assert data['tris']<=p.limit,(key,data['tris'])
            assert all(f.area>1e-13 for f in ob.data.polygons),key
            if 'count' not in args:
                w.export(ob);bpy.data.objects.remove(ob,do_unlink=True)
                ob=readback(n,stage);test=shape(ob)
                assert test['tris']==data['tris'] and np.max(abs(np.array(test['bounds'])-np.array(data['bounds'])))<.001
                if 'mesh' not in args:
                    subprocess.run(['python','-B',str(here/'haul_maps.py'),n,str(p.size),str(stage)],input=json.dumps(layout).encode(),check=True,
                        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS,stdout=sys.stdout,stderr=sys.stderr)
                (stage/(n+'.json')).write_text(json.dumps(test))
            bpy.data.objects.remove(ob,do_unlink=True)
        except Exception:
            traceback.print_exc();failed.append(key)
    assert not failed,failed
if 'build' in args or 'count' in args:build()
from haul_fit import *
from itertools import combinations,product
def check():
    meshes={}
    for n in [*reg,*guns]:
        o=load(n,old) if n in guns else readback(reg[n].name,stage)
        me=o.data;me.calc_loop_triangles()
        meshes[n]=([o.matrix_world@v.co*100 for v in me.vertices],[tuple(f.vertices) for f in me.loop_triangles])
        bpy.data.objects.remove(o,do_unlink=True)
    class Instance:
        def __init__(self,n,x=0,s=1,**kw):
            self.n=n;self.x=x;self.s=s
            p,r=pose(reg,n,x,s,**kw);v,fs=meshes[n]
            self.v=[p+r@a for a in v]
            self.xyz=np.array(self.v);self.low=self.xyz.min(0);self.high=self.xyz.max(0)
            self.tree=BVHTree.FromPolygons(self.v,fs,all_triangles=True)
        def overlap(self,b):
            if np.any(np.minimum(self.high,b.high)-np.maximum(self.low,b.low)<.002):return []
            return self.tree.overlap(b.tree)
    def compatible(a,b):
        x,y=a.n,b.n
        for group in [frames,motors,beds,['Lift_Split','Lift_Shovel'],['Blade_Split','Blade_Shovel']]:
            if x in group and y in group:return False
        if x.startswith('Cab_') and y.startswith('Cab_'):return x.split('_')[1]==y.split('_')[1]
        if x.startswith(('Lift_','Blade_')) and y.startswith(('Lift_','Blade_')):return x.split('_')[1]==y.split('_')[1]
        if x in shoes+guards and y in shoes+guards:
            if (x in guards)!=(y in guards) and a.x==b.x and a.s==b.s:return True
            return (a.x!=b.x or a.s!=b.s) and any(a.x in z and b.x in z for z in axles)
        if x in shoes+guards and y in frames:return a.x in axles[frames.index(y)]
        if y in shoes+guards and x in frames:return b.x in axles[frames.index(x)]
        return True
    fixed=[Instance(n) for n in [*reg,*guns] if n not in shoes+guards]
    hubs=[Instance(n,x,s) for n in shoes+(guards if armour else []) for x in set(sum(axles,[])) for s in (-1,1)]
    hits={};probes=0
    def test(a,b,t):
        nonlocal probes
        if not compatible(a,b):return
        probes+=1
        pairs=a.overlap(b)
        if not pairs:return
        key=' / '.join(sorted([a.n,b.n]))
        if key not in hits:hits[key]=[t,t,0,[],[]]
        row=hits[key];row[1]=t
        if len(pairs)>row[2]:
            ids={j for i,_ in pairs for j in meshes[a.n][1][i]}
            coords=a.xyz[list(ids)]
            row[2:]=[len(pairs),coords.min(0).round(1).tolist(),coords.max(0).round(1).tolist()]
    for a,b in combinations(fixed+hubs,2):test(a,b,'home')
    if 'sweep' in args:
        motion={'Door_L':range(2,65,2),'Door_R':range(2,65,2),'Steer':range(-155,156,5),
            **{n:range(1,39) for n in beds+(['BedFort'] if armour else [])},**{n:range(1,63) for n in ['Blade_Shovel','Blade_Split']},
            **{n:range(2,193,2) for n in motors},**{n:range(0,360,5) for n in ['GunRing',*guns]}}
        for n,steps in motion.items():
            for t in steps:
                for el in ([-5,0,25] if n=='Auto_762' else [0]):
                    a=Instance(n,travel=t if n in motors else 0,angle=t,elevation=el)
                    for b in fixed+hubs:
                        if b.n==n or n in guns+['GunRing'] and b.n in guns+['GunRing']:continue
                        if (n=='BedFort' and b.n in beds) or (b.n=='BedFort' and n in beds):continue
                        test(a,b,t)
        for n in shoes[:-1]:
            for x in set(sum(axles,[])):
                for t in range(0,360,10):
                    a=Instance(n,x,1,angle=t)
                    for b in fixed+[h for h in hubs if h.n in guards]:test(a,b,t)
    for k,row in sorted(hits.items()):print('CONTACT',k,row,flush=True)
    print('PROBES',probes,flush=True)
    (stage/'contacts.json').write_text(json.dumps(dict(pairs=hits,probes=probes),indent=2))
if 'check' in args:check()

if 'show' in args:
    from haul_show import show
    show(reg,dest if 'final' in args else stage,folder,args)
if 'ramp' in args:
    from haul_ramp import measure
    measure(reg,stage,stage if armour else folder)
if armour and ('report' in args or 'publish' in args):
    haul_armour.deliver(reg,stage,folder,dest,'publish' in args)
elif 'report' in args or 'publish' in args:
    from haul_report import report
    report(reg,stage,folder,dest,'publish' in args)
