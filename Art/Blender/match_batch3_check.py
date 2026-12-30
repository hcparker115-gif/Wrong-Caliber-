"""Clearance from exported triangles. Original interfaces use UE cm, travel tests below use metres."""
import sys,os,runpy,importlib,tempfile
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_batch3 import *
from match_batch3_proof import track
from bw_kit_l import path
from mathutils.bvhtree import BVHTree
import numpy as np
summary={}
def read(n):
    return load(n,dest if (dest/n).exists() else old)
def model(n,root=dest):
    o=load(n,root)
    return np.array([v.co[:] for v in o.data.vertices]),[p.vertices[:] for p in o.data.polygons]
def tree(m,at=(0,0,0),angle=0,axis='Y'):
    v,f=m
    if angle:v=v@np.array(Matrix.Rotation(angle,3,axis)).T
    return BVHTree.FromPolygons((v+at).tolist(),f,all_triangles=True)
def fit():
    import sv16_audit as a
    import bt13_kit as bt
    refs={**json.loads((proof/'baseline.json').read_text()),**baseline}
    bt.limits=a.limits
    a.limits.update({n[3:]:int(refs[n]['tris']*1.5) for n in gun+weapons+tools if n.startswith('SV_')})
    clear()
    for k in a.models+'BW_Station BW3_Rails UP_Gallery UP_Gallery_Rail UP_Gallery_End UP_Trough UP_Lift UP_Ladder_Top UP_Ladder_Mid UP_Ladder_Low WK_Assembly WK_Assembly_Arm WK_Assembly_Fore BW_Belt100 BW_Belt100_Surface'.split():
        n='SV_'+k if k in a.models else k
        o=read(n);me=o.data
        a.parts[k]=a.Solid(k,a.h.points(o),np.array([p.vertices[:] for p in me.polygons]))
        if k in a.models:
            a.verify(o,n);a.masks[k]=a.slide(o)
        bpy.data.objects.remove(o,do_unlink=True)
    lo,hi=a.sweep()
    summary['weapons']=dict(combinations=10206,pitches=41,minTris=lo,maxTris=hi)
    from sv16_site import sites
    summary['seats']=sites(a.parts,a.prism,a.rot,a.separate)
def grab():
    import sv16_audit as a,bt13_kit as bt
    # Production swing solver reads a single tree containing all five bowls and three crane parts.
    save=a.out
    a.out=Path(tempfile.mkdtemp(prefix='wc-match3-grab-'))
    w.EXPORT=str(dest);bt.limits=a.limits
    try:
        result=runpy.run_path(str(here/'grab16_audit.py'))
        summary['grab']=result['report']
    finally:a.out=save;w.EXPORT=str(old)
def drive():
    clear();link=read('BW_Link')
    for n,r in [('BW_BigWheel',1.218),('BW_SmallWheel',.45),('Cart_Wheel',.38)]:
        a,b=[model(n,d)[0] for d in (old,dest)]
        radii=[np.hypot(v[:,0],v[:,2]).max() for v in (a,b)]
        assert abs(radii[0]-radii[1])<.000001 and abs(radii[0]-r)<.0001,(n,radii)
        summary[n]=dict(radiusMM=round(radii[1]*1000,4))
    orig,now=[model('BW_Link',d) for d in (old,dest)]
    assert np.allclose(orig[0],now[0],atol=.000001)
    for total,route,pitch in [(28,track,(6+tau*1.3)/28),(146,path,.506)]:
        err=0;count=0
        for j in range(100):
            for i in range(total):
                p,a=route((i+j/100)*pitch);q,b=route((i+1+j/100)*pitch)
                err=max(err,(p+V((cos(a),0,-sin(a)))*.253-q+V((cos(b),0,-sin(b)))*.253).length)
        assert err<.0415
        for step in range(8):
            inv=[]
            for i in range(total):
                p,a=route((step/8+i)*pitch)
                inv.append((Matrix.Translation(p)@Matrix.Rotation(a,4,'Y')).inverted())
            for i in range(total):
                for j in range(32):
                    p,a=route((step/8+i+j/32)*pitch);u=V((sin(a),0,cos(a)))
                    for y in (-.724,0,.724):
                        pt=p+u*.32+V((0,y,0))
                        assert any(link.ray_cast(m@pt,m.to_3x3()@(-u),distance=.5)[0] for m in (inv[i],inv[(i+1)%total])),(total,i,j,y)
                        count+=1
        summary[str(total)+' links']=dict(maxHingeErrorMM=round(err*1000,3),rayCount=count,pitchMM=round(1000*pitch,4))
    print('TRACK',summary,flush=True)
def comparisons():
    for n in ['BW2_Pad','BW3_Plot','BW3_Outrigger','BW2_BlankingPlate','BW2_Scaffold','BW2_Scaffold_L']:
        clear();a,b=[load(n,d) for d in (old,dest)]
        lo,hi=np.array(baseline[n]['bounds'])/100
        samples=0
        for x in np.arange(lo[0]+.021,hi[0],.05):
            for y in np.arange(lo[1]+.024,hi[1],.05):
                for z in ([2.45,4.66] if 'Scaffold' in n else [hi[2]+.1]):
                    hit=[o.ray_cast((x,y,z),(0,0,-1)) for o in (a,b)]
                    assert hit[0][0]==hit[1][0] and (not hit[0][0] or abs(hit[0][1].z-hit[1][1].z)<.0001),(n,x,y,hit)
                    samples+=1
        summary[n]=dict(floorSamples=samples)
    for n in ['BW2_Intake_M','City_Trunk','BW2_Edge2_100','BW2_Edge2_Turn']:
        clear();a,b=[load(n,d) for d in (old,dest)];count=0
        for skin in sorted((d for d in old.glob(n+'_Surface*') if d.is_dir())):
            assert not (dest/skin.name).exists()
            v,f=model(skin.name,old)
            for tri in f:
                u,j,k=v[list(tri)]
                for i in range(1,10):
                    for t in range(1,11-i):
                        p=u+(j-u)*i/11+(k-u)*t/11
                        def depth(o):
                            hit,q,*_=o.ray_cast(p+[0,0,.16],(0,0,-1),distance=.18)
                            return q.z if hit else -999.
                        assert depth(b)<=max(p[2],depth(a))+.0002,(n,p,depth(a),depth(b))
                        count+=1
        assert count
        summary[n]=dict(treadSamples=count)
    print('FLOORS AND RIBBONS PASS',flush=True)

def motion():
    clear()
    def contact(n,m,poses):
        values=[]
        for d in (old,dest):
            a=tree(model(n,d));b=model(m,d)
            values.append([len(a.overlap(tree(b,p,angle,axis))) for p,angle,axis in poses])
        diff=[i for i,(x,y) in enumerate(zip(*values)) if not x and y]
        result=dict(poses=len(poses),sourceContactPoses=sum(bool(x) for x in values[0]),replacementContactPoses=sum(bool(x) for x in values[1]),newContactPoses=diff)
        summary[n+' + '+m]=result
        print('POSES',n,m,result,flush=True)
        assert not diff,(n,m,diff)
    contact('Cart_Body','Cart_Wheel',[((x,y,.38),i*tau/32,'Y') for x in (-1.12,1.12) for y in (-.76,.76) for i in range(32)])
    contact('SV_HandJig','SV_DieHead',[((0,0,.895-.285*i/100),0,'Z') for i in range(101)])
    for n,centres in [('BW_BigWheel',[(1.5,0,1.5),(-1.5,0,1.5)]),('BW_SmallWheel',[(0,0,.72),(0,0,2.28)])]:
        contact('BW_Bogie',n,[(p,i*tau/32,'Y') for p in centres for i in range(32)])
    for n,m,length in [('BW2_Crane_Bridge2','BW3_Crane_Sleeve',11),('BW3_Crane_Sleeve','BW3_Crane_Boom_Tip',6),
            ('BW3_Crane_Boom_Tip','BW2_Crane_Head',7),('BW2_Crane_Bridge2','BW3_Crane_Boom_Tip',17),
            ('BW3_Crane_Sleeve','BW2_Crane_Head',13),('BW2_Crane_Bridge2','BW2_Crane_Boom',11),
            ('BW2_Crane_Boom','BW2_Crane_Head',7),('BW2_Crane_Bridge','BW2_Crane_Trolley',5.41)]:
        contact(n,m,[((0,y,0),0,'Z') for y in np.linspace(-length,length,round(4*length)+1)])
    for n,m in [('BW2_Crane_Jacks','BW2_Crane_Rods'),('BW3_Crane_Leg','BW3_Crane_Rod')]:
        contact(n,m,[((0,0,z),0,'Y') for z in np.linspace(0,4,81)])
    assert abs(model('BW2_Crane_Hook')[0][:,2].min()+12.77+.25)>10.73
    assert np.allclose(np.ptp(model('BW2_Crane_Rail')[0],axis=0)[[0,2]],[1,.37])
def other():
    # Run the original mounting tests on the replacement FBXs. The four-map
    # source manifests remain in Export. Batch 3 validates all five maps separately.
    import bt13_kit as bt
    for module,prefix in [('bt13_audit','BT_'),('wk14_audit','WK_'),('up15_audit','UP_')]:
        audit=importlib.import_module(module)
        if prefix=='BT_':
            audit.limits={n[3:]:0 for n in more if n.startswith('BT_')}
            audit.limits.update({k:0 for k in ['Ladder_Top','Ladder_Mid','Ladder_Low','Lens','Lamp_Lens','Flag']})
        audit.init=clear
        audit.h.load=read
        w.EXPORT=str(old)
        bt.limits={k:int(baseline[prefix+k]['tris']*1.5) if prefix+k in baseline else 5000 for k in audit.limits}
        if prefix=='UP_':
            # The replacement ladders have a separate combined budget. The original
            # gallery/vehicle probes operate directly on the cm triangle dictionaries.
            clear()
            for k in list(audit.limits)+'BW3_Rails BW_Station BW2_Lift_Bucket BW2_Edge2_100 BW2_Pad BW_Tub BW_Ramp_4 BW_Crate'.split():
                o=read(prefix+k if k in audit.limits else k)
                audit.pts[k]=audit.h.points(o)
                audit.faces[k]=np.array([p.vertices[:] for p in o.data.polygons])
            audit.gallery();audit.stern()
        else:audit.audit()
        summary[module]='passed'
        print('PASS',module,flush=True)
if __name__=='__main__':
    failures=[]
    for fn in (drive,comparisons,fit,motion,grab,other):
        if not args or 'all' in args or fn.__name__ in args:
            try:fn()
            except Exception:
                traceback.print_exc();failures.append(fn.__name__)
    print('FAILURES',failures,flush=True)
    assert not failures,failures
    if not args or 'all' in args:(proof/'batch3_clearance.json').write_text(json.dumps(summary,indent=2))
    print('BATCH 3 CLEARANCE PASS',flush=True)
