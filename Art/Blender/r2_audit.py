"""Read the shipped FBXs and maps, independently of source geometry."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from r2_kit import *
def audit():
    fk.init();count=0;names=[]
    for k,(dx,dy,dz,*_) in spec.items():
        shop=k in ('Chemist','Welder','Pawn')
        name=('FK_' if shop else 'R2_')+k
        for suffix in ('','_deck','_ground')+(('_reverse',) if shop else ()):
            assert (Path(w.RENDERS)/(name+suffix+'.jpg')).stat().st_size>2000
        for suffix in (('','_Lens') if shop else ('',)):
            asset=name+suffix;names.append(asset)
            bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/asset/('SM_'+asset+'.fbx')),use_image_search=False)
            a,=bpy.context.selected_objects
            me=a.data;count+=len(me.polygons)
            assert len(me.uv_layers)==len(me.materials)==1 and a.location.length<.0001
            assert min(p.area for p in me.polygons)>1e-13 and all(abs(v-1)<1e-5 for v in a.scale)
            assert len(me.loops)==3*len(me.polygons)
            uv=np.array([v.uv[:] for v in me.uv_layers.active.data])
            assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
            pts=np.array([(v.x,-v.y,v.z) for v in (a.matrix_world@p.co for p in me.vertices)])*100
            assert np.isfinite(pts).all()
            if not suffix:
                assert np.allclose(pts.min(0),[-dx,-dy,0],atol=.002)
                assert np.allclose(pts.max(0),[dx,dy,dz],atol=.002)
            print(asset,len(me.polygons),pts.min(0).round(3),pts.max(0).round(3),flush=True)
    print('AUDITED',len(names),'meshes',count,'tris',flush=True)
    subprocess.run(['python','-B',str(here/'scenery_audit.py'),'--png',*names],check=True)
if __name__=='__main__':audit()
