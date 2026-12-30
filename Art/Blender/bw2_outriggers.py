"""Serial FBX review. Run bw2_run.py outriggers L_review L audit draft bow cheek stern walk."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bw_kit_review as r
from bw_kit import *
from bw_kit_review import sc,section,get,track,cams,args,proof
from bw_kit_l import SPAN,ROAD,RETURN,path
batch=args[0]
sc.frame_start=9;sc.frame_end=11
# Import once per unique file before linking the instances. This keeps the
# FBX importer's selection updates independent of the number of track links.
pending=[]
blank=bpy.data.meshes.new('Staging')
def link_all():
    for k in dict.fromkeys(k for k,o,c in pending):
        get(k)
    for k,o,c in pending:
        o.data=r.db[k];c.objects.link(o)
    print('MOUNTED',len(pending),'instances',len(r.db),'meshes',flush=True)
def put(k,p=(0,0,0),a=0,b=0,f=11):
    o=bpy.data.objects.new(k,blank);pending.append((k,o,r.coll));o.location=p;o.rotation_euler=(0,b,a)
    r.inst.append((o,f,f))
    return o

def build(old=False):
    f=10 if old else 11;ex=0 if old else 6;ew=0 if old else 6
    k='BW2_' if old else 'BW3_'
    def add(key,p=(0,0,0),a=0,b=0):return put(key,p,a,b,f)
    section(('10   /   Before' if old else '11   /   New shell')+'  •  deck and fittings')
    for key in ['Hull','Rails','Nose','SidePlough_R','SidePlough_L']:add(k+key)
    add('BW_PadArm',(-6-ex,0,0));add('BW2_Pad',(-21.2-ex,0,4.2))
    add('City_House',(11.56+ex,0,4.2));add('City_Depot',(4.83+ex,0,4.2))
    add('BW_Stair_Gate',(-18-ex,-3.56,4.2))
    for key in ['Top','Mid','Low']:add('BW_Ladder_'+key,(-18-ex,-4.46,4.2),pi)
    add('BW_Ramp_4',(-18-ex,0,.92),0,-asin(.92/5.8))
    for key in ('','_Surface'):add('BW2_Intake_M'+key,(ex,0,0))
    add('City_Shoe',(18+ex,0,1.6))
    for s in S:
        hand='R' if s<0 else 'L'
        section(str(f)+'   /   '+hand+'  •  fittings')
        if not old:add('BW3_Flank_'+hand)
        for key in ('','_Surface'):add('BW_Intake_'+hand+key,(6+ex,0,0))
        add('City_Shoe',(18+ex,s*4.4,1.6))
        add('BW_Plough_'+hand,(-6-ex,0,0))
        for key in ('','_Lens'):add('BW_Reverse_Lamp'+key,(-15.48-ex,s*(9.32+ew),4.2))
        add('BW_Station',(0,s*(9.23+ew),4.2),s*pi/2)
        for i,key in enumerate(['Base','Yoke','50','Kit2','Kit3']):add('Auto_'+key,(0,s*(9.23+ew),5.75+(.3 if i>=2 else 0)),s*pi/2)
        for t in S:
            p=V((t*(17.59+ex),s*(9.59+ew),4.2));a=atan2(s,t)
            add('BW_Tub',p,a)
            for i,key in enumerate(['Mount','Yoke','Gun','Belt','Barrel']):add('EmpWater_'+key,p+Z*(1.16 if i<2 else 2.11),a)
        for x in ((-13,0,13) if old else (-19,-6.5,6.5,19)):
            for key,y,z in [('Base',10,4.2),('Yoke',11.02,3.47),('Gun',11.02,2.95)]:add('BW_Down_'+key,(x,s*(y+ew),z),s*pi/2)
        section(str(f)+'   /   '+hand+'  •  original running gear')
        for t in (-1,0,1):
            p=V(((12.35+ex)*t,7.75*s,.003));add('BW_Bogie',p)
            for u in S:
                add('BW_BigWheel',p+V((1.5*u,0,1.5)));add('BW_SmallWheel',p+V((0,0,1.5+u*.78)))
            for i in range(28):
                q,a=track(i*(6+tau*1.3)/28);add('BW_Link',p+q,0,a)
        if not old:
            section('11   /   '+hand+'  •  crawler')
            p=V((0,s*13.3,0));add('BW3_Crawler',p)
            for t in S:add('BW_BigWheel',p+V((SPAN*t,0,1.503)))
            for xs,z in [(ROAD,.723),(RETURN,2.283)]:
                for x in xs:add('BW_SmallWheel',p+V((x,0,z)))
            for i in range(146):
                q,a=path(i*.506);add('BW_Link',p+q,0,a)
    section(str(f)+'   /   Player ring  •  removable')
    for x,y,n,a in [(-14-ex,7+ew,28+2*ex,0),(14.5+ex,6.5+ew,13+2*ew,-pi/2),(14+ex,-7-ew,28+2*ex,-pi),(-14.5-ex,-6.5-ew,13+2*ew,pi/2)]:
        for j in range(n+1):
            t=j+.5 if j<n else n;p=(x+t*cos(a),y+t*sin(a),4.2);kind='100' if j<n else 'Turn'
            for suf in ('','_Surface_A','_Surface_B'):add('BW2_Edge2_'+kind+suf,p,a)
    section(str(f)+'   /   Stores and freight')
    for s in S:
        p=V((4.5+ex,s*5,4.2));a=0 if s<0 else pi
        add('BW2_Silo',p,a);add('BW2_Silo_Fill',p+V((0,s*1.296,2.26)),a).scale.z=171 if s<0 else 83
    p=V((-20.2-ex,-2.475,4.28));add('BW_Dock',p);add('BW_Dock_Lever',p+V((0,-.55,.96)),0,.37)
    for i in (-1,0):
        q=p+V((i,0,.08));add('BW_Crate',q);add('BW_Crate_Lid',q+V((0,.43,.7)))
    add('BW_Board',(-23.74-ex,2.47,4.28));add('BW_PartBox',(-19.34-ex,3.24,4.28))
    if old:
        section('10   /   Salvage crane')
        for key in ('Stands','Jacks','Rods'):add('BW2_Crane_'+key)
        for s in S:
            for i in range(16):add('BW2_Crane_Rail',(-13.5+i,7*s,8.4))
        for key in ('Bridge2','Boom','Head','Hook'):add('BW2_Crane_'+key,(-6,0,9.02 if key=='Hook' else 8.77))

def studio():
    r.studio()
    for o in sc.objects:
        if o.type=='LIGHT' and o.data.type=='AREA':o.location.x=-21
    views={'bow':((51,-77,39),(-1,0,3),47),'stern':((-59,-61,29),(-2,0,2.94),44),
        'walk':((-16.8,-14.05,5.84),(1,-13.77,5.04),23),'cheek':((-2,-24,3.21),(2.57,-15.08,2.13),41),
        'side':((1,-82,15),(-1,0,4.7),43),'garage':((-36,-4.25,3.04),(-22,0,2.32),34),
        'strip':((-11,-22,10.5),(-8.55,-10,5.25),40),'yard':((30,-52,29),(0,0,2.5),40),
        'plot':((4.4,-15.9,11.8),(4,-10,4.23),36),'tip':((-14,-29,16.9),(-6,-21,12.53),35),
        'joint':((-14,-7,10),(-12,-10.1,4.2),30),'gate':((-29,-8,7.5),(-23,-3.42,4.17),36),
        'beam':((-34,-31,23),(-6,-7,8.8),31)}
    for k,(p,q,lens) in views.items():
        if k not in cams:
            cam=bpy.data.cameras.new(k);cam.display_size=.32;cams[k]=bpy.data.objects.new(k,cam);r.coll.objects.link(cams[k])
        o=cams[k];o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();o.data.lens=lens

def render(view):
    sc.frame_set(10 if view=='before' else 9 if view=='yard' else 11)
    sc.camera=cams['bow' if view=='before' else view]
    sc.render.resolution_x,sc.render.resolution_y=(960,540) if 'draft' in args else (1600,900)
    sc.render.filepath=str(proof/('BW3_'+batch+'-'+view+'.jpg'))
    bpy.ops.render.render(write_still=True)

def main():
    if 'rig' in args:
        from bw3_mount import crane,check_crane
        crane(put);link_all();studio();sc.frame_set(11);bpy.context.view_layer.update()
        check_crane(r)
        for view in args[1:]:
            if view in cams:render(view)
        return
    build()
    if 'before' in args or 'save' in args:build(True)
    if batch!='L':
        from bw3_mount import mount
        mount(put,batch)
    link_all()
    # Defer visibility curves until import is complete. FBX selection updates
    # otherwise reevaluate thousands of animated objects for each new mesh.
    for o,f,_ in r.inst:
        if f==11 and not any(v in args for v in ('yard','before','save')):continue
        for t in (9,10,11):
            for prop in ('hide_render','hide_viewport'):
                setattr(o,prop,t!=f);o.keyframe_insert(data_path=prop,frame=t)
    studio();sc.frame_set(11);bpy.context.view_layer.update()
    if 'audit' in args:
        from bw3_audit import audit
        audit(r,batch,path)
    if 'save' in args:
        from bw3_mount import save
        save(sc,cams)
    for v in args[1:]:
        if v in cams or v=='before':render(v)
if __name__=='__main__':main()
