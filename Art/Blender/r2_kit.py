"""Blender -b --factory-startup -noaudio -t 5 --python-exit-code 1 -P Art/Blender/r2_kit.py -- Gate --final"""
import sys, math, subprocess
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import fk_kit as fk
from fk_common import *
import numpy as np
import r2_street as street
spec={
# half footprint, top, shot bearing, street focus (m), vertical half-framing
'Gate':(400,3280,1600,-84,(1,-30.3,2.6),3.25),
'Hotel':(800,1600,2600,-108,(6,0,3.35),3.7),
'Store':(900,1500,1700,-72,(7,-4,2.9),3.35),
'Lamp':(30,30,720,-65,(0,0,3.58),4.1),
'Tram':(725,130,330,-29,(4.8,-1.05,1.61),2.1),
'Bank':(750,1100,1500,-73,(5,1.25,3.5),4.2),
'Cinema':(750,1000,1300,-70,(6,0,3.62),5.85),
'Chemist':(150,200,283,-67,(1,-.31,1.36),1.45),
'Welder':(150,200,283,-67,(1,0,1.43),1.54),
'Pawn':(150,200,283,-66,(1,-.09,1.45),1.49)}
def shot(objs,file,yaw,target,dist,eye,half,aspect,final):
    # w.render's focus radius is half the image height at focus distance.
    h=eye-target[2]; distance=math.hypot(h,dist)
    width=(620 if final else 350) if 'Lamp' in file else (1280 if final else 800)
    size=(width,round(width/aspect))
    w.render(objs,file+'.jpg',yaw=yaw,pitch=math.degrees(math.atan2(h,dist)),
        focus=target,focus_radius=half/min(1,size[0]/size[1]),lens=18*distance/half/max(1,size[0]/size[1]),
        res=size,samples=5 if final else 2)
def build(k):
    fk.init();rng.seed(912+sum(map(ord,k)))
    small=k in ('Chemist','Welder','Pawn')
    if small:import r2_shops as models
    else:models=street
    name=('FK_' if small else 'R2_')+k
    dx,dy,dz,yaw,focus,half=spec[k]
    final='--final' in sys.argv
    getattr(models,k.lower())()
    budget=14000 if small else 1499 if k=='Lamp' else 25000
    parts=d.bits;objs=[];total=0
    for lit in ([False,True] if small else [False]):
        asset=name+('_Lens' if lit else '')
        d.bits=[(o,s) for o,s in parts if (small and s in ('bulb','amber','blind','emerald'))==lit]
        keys[asset]=sorted(set(s for o,s in d.bits))
        if '--cached' not in sys.argv:
            subprocess.run(['python','-B',str(here/'r2_maps.py'),asset,*keys[asset]],check=True,creationflags=subprocess.CREATE_NO_WINDOW)
        o=assemble(asset);objs.append(o);total+=len(o.data.polygons)
        if k=='Gate':
            from g12_gate import sign_uv
            sign_uv(o,keys[asset])
        if k=='Store':
            # Cloth follows the catenary. Projecting a rectangle clips the painted border.
            g=math.ceil(math.sqrt(len(keys[asset])));idx=keys[asset].index('sale')
            for loop in o.data.loops:
                uv=o.data.uv_layers.active.data[loop.index].uv
                if int(uv.x*g)+g*int((1-uv.y)*g)!=idx:continue
                v=o.data.vertices[loop.vertex_index].co*100
                u=(v.y+1290)/1280
                top=1274-176*u-126*sin(pi*u)
                uv.y=1-(idx//g+.04+.92*(top-v.z)/275)/g
        pts=np.array([(v.co.x,-v.co.y,v.co.z) for v in o.data.vertices])*100
        print('SOURCE',asset,len(o.data.polygons),pts.min(0).round(3),pts.max(0).round(3),flush=True)
        if final:
            if small:
                fk.verify(o,budget,(dx,dy,dz))
                continue
            w.export(o);io.check(o,budget)
            bpy.ops.import_scene.fbx(filepath=str(Path(w.EXPORT)/asset/('SM_'+asset+'.fbx')),use_image_search=False)
            a,=bpy.context.selected_objects
            assert all(abs(v-1)<1e-5 for v in a.scale)
            assert min(f.area for f in a.data.polygons)>1e-13
            assert len(a.data.loops)==3*len(a.data.polygons)
            uv=np.array([v.uv[:] for v in a.data.uv_layers.active.data])
            assert uv.min()>=0 and uv.max()<=1
            pts=np.asarray([(p.x,-p.y,p.z) for p in (a.matrix_world@v.co for v in a.data.vertices)])*100
            assert np.isfinite(pts).all()
            assert np.allclose(pts.min(0),[-dx,-dy,0],atol=.002) and np.allclose(pts.max(0),[dx,dy,dz],atol=.002)
            if k=='Gate':
                for p in a.data.polygons:
                    vs=pts[list(p.vertices)]
                    assert vs[:,2].min()>=1099.99 or vs[:,1].max()<=-2799.99 or vs[:,1].min()>=2799.99,vs
            a.hide_render=True
    if final:
        assert total<=budget
        if k in ('Hotel','Store','Bank','Cinema','Gate'):assert total>=12000
    if '--check' in sys.argv:return
    ratio=2.95 if k=='Gate' else 2.32 if k=='Tram' else .73 if k=='Lamp' else 1.52
    extent={'Gate':14.7,'Hotel':18.7,'Store':13.9,'Lamp':4.35,'Tram':3.54,'Bank':10.9,'Cinema':9.95}.get(k,1.88)
    shot(objs,name+'_deck',yaw,(0,0,dz/200),40,6,extent,ratio,final)
    shot(objs,name+'_ground',-78 if k!='Tram' else -36,focus,5 if small else 11 if k=='Lamp' else 13,1.65,half,1.45 if k!='Lamp' else .7,final)
    if small or final:
        for angle,suffix in ([(yaw,''),(yaw+180,'_reverse')] if small else [(yaw+5,'')]):
            w.render(objs,name+suffix+'.jpg',yaw=angle,pitch=17 if not suffix else 28,fill=1.06,
                res=(1120,784) if final else (760,532),samples=5 if final else 2)
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:]:
        if k in spec:build(k)
