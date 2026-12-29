"""Stock bay fills, open issue boxes, shotgun finish and wall saddles.
Run Blender -b -noaudio --factory-startup -P Art/Blender/parts5.py -- <names> [--final].
The raster stage uses the project Python with numpy and OpenCV, as in pile.py.
"""
import math, os, random, sys, subprocess
from math import sin, cos, pi, tau, sqrt
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ART = HERE.parent
CAL = ('556','9mm','12ga','762','50','40mm','Rail')
HEAPS = ['Heap_'+k for k in CAL]
ISSUES = ['Issue_'+k for k in CAL[:3]]
STRIPE = 'Turret_Clamp_Stripe'
CLAMPS = ['Turret_Clamp_T'+str(i) for i in (1,2,3)]
BARE = 'Bare_12ga'
S = (-1,1)

def raster(k,path):
    """Composite projected Ammo meshes by height. Last 176 columns are swatches
    for the visible low-poly rounds. No lighting is stamped into the normal map."""
    import cv2
    import scenery_maps as sm
    rng=random.Random(384+CAL.index(k))
    sm.setseed(264+CAL.index(k))
    data=np.load(path)
    pigment=data['pigment']
    def read(tag):
        base=ART/'Export'/('Ammo_'+k)
        im=cv2.imread(str(base/('T_Ammo_'+k+'_'+tag+'.png')))
        return im[:,:,::-1] if tag=='BaseColor' else im[:,:,0]
    maps=[read(t) for t in ('BaseColor','Roughness','Metallic')]
    W,H=1872,2048
    bed=np.zeros((H,W,6),np.float32)
    bed[:,:,:5]=[32,26,22,217,8]
    density=1.096  # pixels/mm on the mound
    stamps=[]
    for q in range(3):
        # U,V, signed elevation, axis station and hit mask from the source.
        u,v,z,t,hit=data['p'+str(q)].transpose(2,0,1)
        u=u*(maps[0].shape[1]-1)
        v=(1-v)*(maps[0].shape[0]-1)
        bc,r,m=[cv2.remap(a,u,v,cv2.INTER_LINEAR).astype(np.float32) for a in maps]
        if k=='Rail':
            bc[:]=bc*[.37,.45,.54]+[13,17,21]
            band=(abs(t-94)<2.4)
            bc[band]=[72,158,168]
            m[band]=88
            r[band]=101
        else:
            bc*=1.025
        img=np.dstack((bc,r,m,z,hit))
        img[:,:,:6]*=hit[:,:,None]
        h,w=hit.shape
        for j in range(52):
            a=(j+rng.random())*360/52
            rot=cv2.getRotationMatrix2D((w/2,h/2),a,density/2)
            wi,hi=(np.abs(rot[:,:2])@[w,h]).astype(int)+3
            rot[:,2]+=[(wi-w)/2,(hi-h)/2]
            layer=np.concatenate([cv2.warpAffine(f,rot,(int(wi),int(hi))) for f in (img[:,:,:4],img[:,:,4:])],axis=2)
            y,x=np.where(layer[:,:,6]>.43)
            val=layer[y,x,:6]/layer[y,x,6:]
            stamps.append((x-wi//2,y-hi//2,val))
    area=np.mean([len(s[0]) for s in stamps])
    n=int(W*H*4.45/area)
    radius=float(data['radius'])
    for j in range(n):
        x,y,px=rng.choice(stamps)
        x=(x+rng.randrange(W))%W
        y=(y+rng.randrange(H))%H
        f=j/n
        z=px[:,5]*.59+(f*5.1+rng.uniform(-.24,.24)+.5)*radius
        keep=z>bed[y,x,5]
        yy,xx=y[keep],x[keep]
        c=px[keep,:5].copy()
        c[:,:3]*=rng.uniform(.87,1.14)*(.39+.63*f)
        bed[yy,xx,:5]=c
        bed[yy,xx,5]=z[keep]
    h=bed[:,:,5]*density
    ao=np.clip((sm.blur(h,5.4)-h)/max(5,radius*1.2),0,.9)
    grit=sm.fractal(2048,74)[:,:W]
    bed[:,:,:3]*=(1-.6*ao+.04*grit)[:,:,None]
    bed[:,:,3]+=16+58*ao+grit*7
    bed[:,:,4]*=1-.56*ao
    canvas=np.zeros((H,H,6),np.float32)
    canvas[:,:W]=bed
    normal=np.zeros((H,H,3),np.float32)
    normal[:,:W]=sm.normal(sm.blur(h,.72)*.62+grit*.085)
    grain=sm.fractal(2048,115)[:,W:]
    canvas[:,W:,:5]=pigment[np.arange(H)//146,None,:]
    canvas[:,W:,:3]*=(1+.084*grain)[:,:,None]
    canvas[:,W:,3]+=grain*12
    normal[:,W:]=sm.normal(grain*.105)
    print('Projected',n,'copies of Ammo_'+k,flush=True)
    sm.save('Heap_'+k,sm.channels(canvas,normal))

if '--raster' in sys.argv:
    raster(sys.argv[-2],sys.argv[-1])
    sys.exit()

import bpy, bmesh
import wckit as w
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
from parts2 import loadmesh, bounds, count, audit
from scenery_io import mesh, apply_maps
args = sys.argv[sys.argv.index('--')+1:]
FINAL = '--final' in args

def measure():
    for name in ['Bay','Auto_Base','Wall_T1','Wall_T2','Wall_T3','Bare_556','Bare_9mm',BARE,'H12_1','H12_1_Slide']:
        w.reset()
        a=loadmesh(name,False)
        print('BOUNDS',name,bounds(a),count(a),flush=True)
        tree=BVHTree.FromObject(a,bpy.context.evaluated_depsgraph_get())
        def ray(p,d,i):
            q=tree.ray_cast(V(p)*.01,V(d))[0]
            return round(q[i]*100,2) if q else None
        def top(x,y): return ray((x,y,350),(0,0,-1),2)
        if name=='Bay':
            for y in (0,31,40,75,90,95,98,100):
                print('BAY',y,[top(x,y) for x in (-87,-82,-77,-60,0,50,75,78,81,85,95)])
        if name.startswith('Wall'):
            for y in (-120,-110,-100,-90,-80,80,90,100,110,120):
                print('WALL',name,y,[top(x,y) for x in (-15,-10,-5,0,5,10,12,13,14,15,16,17,20,25,28,28.5,29,30)])
                if y in (-100,100):
                    print('XSECTION',name,y,[(z,ray((-50,y,z),(1,0,0),0),ray((60,y,z),(-1,0,0),0)) for z in (251,255,258,260,262,263,264,265,267,270,272,274)])
            for y in (-100,100):
                heights=[top(x*.5,y+dy) for x in range(-14,79) for dy in range(-22,23)]
                print('PEAK',name,y,max(h for h in heights if h))
        if name==BARE and '--before' in args:
            apply_maps(a,name)
            w.render(a,name+'_before.jpg',yaw=-12,pitch=18,res=(850,440),samples=4)
if '--measure' in args: measure()


def tri(a):
    bm=bmesh.new()
    bm.from_mesh(a.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(a.data)
    bm.free()
    a.data.update()
    return a

def deliver(a, raster=False):
    name=a.name
    if name in HEAPS: assert count(a)<9000
    if FINAL:
        if not raster: w.bake(a,2048,4)
        w.export(a)
        b=loadmesh(name,False)
        assert count(a)==count(b) and len(b.data.materials)==len(b.data.uv_layers)==1
        assert b.location.length<1.e-5 and max(abs(x-y) for r,s in zip(bounds(a),bounds(b)) for x,y in zip(r,s))<.00003
        print('REIMPORT',name,count(b),bounds(b),flush=True)
        bpy.data.objects.remove(b,do_unlink=True)
    return a

def view(objs,name,yaw,pitch,focus=None,r=None,fill=1.05):
    w.render(objs,name+'.jpg',yaw=yaw,pitch=pitch,focus=focus,focus_radius=r,fill=fill,
             res=(1440,900) if FINAL else (768,480),samples=14 if FINAL else 4)

def shotgun():
    import hand2 as h
    w.reset()
    old=loadmesh(BARE,False)
    # Compare the triangle soup independent of FBX vertex splits and ordering.
    def shape(a):
        v=np.array([tuple(p.co) for p in a.data.vertices])
        return np.sort_complex(np.array([(v[list(f.vertices)].sum(0) @ [1.,1.73,2.09]) for f in a.data.polygons]))
    before=shape(old)
    w.reset()
    def join(objs,*unused):
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active=objs[0]
        bpy.ops.object.join()
        a=bpy.context.object
        a.name=a.data.name=BARE
        for layer in list(a.data.uv_layers): a.data.uv_layers.remove(layer)
        # The original three separate UV sheets collided when joined in bare.py.
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.003)
        bpy.ops.object.mode_set(mode='OBJECT')
        assert np.max(np.abs(before-shape(a)))<.000005
        deliver(a)
        view(a,BARE,-12,18)
        view(a,BARE+'_close',155,25,(.046,0,-.02),.154)
        objs[:]=[a]
    orig=h.glove,h.proof,h.deliver,h.materials
    def surfaces():
        orig[3]()
        # Keep hand2's grain and darken only the oil finish.
        nt=h.wood.node_tree
        mul=nt.nodes.new('ShaderNodeMixRGB')
        mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1
        mul.inputs[2].default_value=(.48,.64,.72,1)
        nt.links.new(nt.nodes['BC'].inputs[0].links[0].from_socket,mul.inputs[1])
        for t in (nt.nodes['BC'].inputs[0],next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color']):
            nt.links.new(mul.outputs[0],t)
    try:
        h.glove=lambda o,*a,**kw:bpy.data.objects.remove(o,do_unlink=True)
        h.proof=lambda *a,**kw:None
        h.deliver=join
        h.materials=surfaces
        h.build('H12_1')
    finally:
        h.glove,h.proof,h.deliver,h.materials=orig
if BARE in args and '--audit' not in args: shotgun()


# Blender metres. Roll the weapon onto its left face and point the muzzle down -Y.
SEAT={'556':(-.094,.175,.173),'9mm':(-.052,.13,.1629),'12ga':(-.052,.154,.1734)}
SEAT_ROT=Matrix.Rotation(-pi/2,4,'Z') @ Matrix.Rotation(pi/2,4,'X')
# Use the outside rings of the actual Ammo_* mesh. Entries select stations in mm,
# and the material starting at the station. Reduced radial counts for piles/boxes.
STATIONS={
 '556':[(.35,0),(36.5,0),(40,0),(44.7,1),(51,3),(57.4,3)],
 '762':[(.35,0),(39.6,0),(43.9,0),(51.2,1),(61,1),(71,1)],
 '50':[(.35,0),(76.5,0),(83.9,0),(99,1),(118,4),(138,4)],
 '9mm':[(.35,0),(19.15,1),(23,1),(27,1),(29.7,1)],
 '12ga':[(.4,0),(1.4,0),(16.2,5),(63.4,5),(66.8,9)],
 '40mm':[(.6,7),(2.2,7),(5.6,7),(46,1),(54,8),(65,8),(76,8),(83.6,7),(88,7),(93,7)]}
def ammo_profile(k):
    a=loadmesh('Ammo_'+k,False)
    pts=np.array([tuple(v.co) for v in a.data.vertices])*1000
    bpy.data.objects.remove(a,do_unlink=True)
    if k=='Rail': return pts
    z=pts[:,2]
    radii=np.linalg.norm(pts[:,:2],axis=1)
    p=[]
    for t,mat in STATIONS[k]:
        j=np.argmin(abs(z-t))
        rad=radii[abs(z-z[j])<.015].max()
        p.append((float(z[j]),float(rad),mat))
    p[0]=(0,p[0][1],p[0][2])
    if k=='9mm': p[-1]=(29.7,0,1)
    print('SOURCE',k,p,flush=True)
    return p

def recess(gun,k):
    # Project every triangle, grow by the cutting allowance, and include two
    # thumb scoops in the outline before simplifying to an extrudable loop.
    import json
    v=[tuple((gun.matrix_world@p.co).xy) for p in gun.data.vertices]
    f=[list(p.vertices) for p in gun.data.polygons]
    thumb={'556':[(-.093,-.112),(-.071,.239)],'12ga':[(-.029,-.078),(-.011,.365)],
           '9mm':[(-.052,.04),(.019,.151)]}[k]
    code="""import cv2,sys,json,numpy as np
v,f,t=json.load(sys.stdin)
a=np.zeros((2300,1300),np.uint8)
def px(x): return np.rint(np.array(x)*2000+[650,1150]).astype(np.int32)
for face in px(v)[f]: cv2.fillConvexPoly(a,face,255)
a=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33)))
for c in px(t): cv2.circle(a,tuple(c),92,255,-1)
contours,_=cv2.findContours(a,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
assert len(contours)==1
q=cv2.approxPolyDP(contours[0],3,True)[:,0,:]
print(json.dumps(((q-[650,1150])/2000).tolist()))"""
    loop=json.loads(subprocess.check_output(['python.exe','-c',code],input=json.dumps((v,f,thumb)),text=True))
    assert all(abs(x)<.265 and abs(y)<.518 for x,y in loop)
    return loop

def woodgrain():
    m=w.mat('Split fir','#886540',.73,wear='#c19b62',wear_metal=0,wear_rough=.79,
            wear_amt=.81,dirt_amt=.8,edge=.003,scale=3,var=.29,bump=.35,patina=.5)
    nt=m.node_tree
    n=nt.nodes
    tex=n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=5
    tex.inputs['Distortion'].default_value=1.7
    vec=n.new('ShaderNodeVectorMath')
    vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(4,2,64)
    nt.links.new(n.new('ShaderNodeTexCoord').outputs['Object'],vec.inputs[0])
    nt.links.new(vec.outputs[0],tex.inputs[0])
    ramp=n.new('ShaderNodeValToRGB')
    lo,hi=ramp.color_ramp.elements
    lo.position=.32
    lo.color=(.22,.15,.1,1)
    hi.position=.66
    nt.links.new(tex.outputs[0],ramp.inputs[0])
    mix=n.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.76
    nt.links.new(n['BC'].inputs[0].links[0].from_socket,mix.inputs[1])
    nt.links.new(ramp.outputs[0],mix.inputs[2])
    for t in (n['BC'].inputs[0],next(x for x in n if x.type=='BSDF_PRINCIPLED').inputs['Base Color']):
        nt.links.new(mix.outputs[0],t)
    return m

def stamped(label,loc,size,m,rot):
    c=bpy.data.curves.new('stamp','FONT')
    c.body=label
    c.size=size
    c.align_x=c.align_y='CENTER'
    c.resolution_u=2
    o=bpy.data.objects.new('stamp',c)
    bpy.context.collection.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o,do_unlink=True)
    o=w._obj('mark',me,m)
    o.location=loc
    o.rotation_euler=rot
    return o

def issue(k):
    w.reset()
    name='Issue_'+k
    gun=loadmesh('Bare_'+k)
    gun.matrix_world=Matrix.Translation(SEAT[k]) @ SEAT_ROT
    bpy.context.view_layer.update()
    outline=recess(gun,k)
    profile=ammo_profile(k)
    parts=[]
    def B(size,p,m,b=.002,rot=(0,0,0),seg=2):
        o=w.box(size,p,m,b,seg,rot)
        parts.append(o)
        return o
    def C(r,d,p,m,axis='Z',n=12):
        parts.append(w.cyl(r,d,p,m,axis,n,.00045))
    wood=woodgrain()
    rim=w.mat('Army enamel','#555942',.61,.35,wear='#a49a82',wear_amt=.85,dirt_amt=.72,
              edge=.002,scale=4,rust=.51,patina=.47,brushed=.13)
    steel=w.lib('steel',.00075,8)
    iron=w.lib('gunmetal',.001,6)
    black=w.lib('rubber',.0008,8)
    foam=w.mat('Cut charcoal','#373838',.93,wear='#575654',wear_metal=0,wear_amt=.32,
               edge=.0018,dirt='#211f1b',scale=6,bump=.8,var=.125,patina=.18,scratch=.04)
    tag=w.mat('Linen','#d1c7a7',.76,wear='#877554',wear_metal=0,edge=.001,scale=6)
    ink=w.mat('Print','#211e16',.83,wear_metal=0,wear_amt=0,edge=.0002)
    band=w.mat('Rack code',{'556':'#b3d599','9mm':'#e4ce84','12ga':'#da6552'}[k],
               .6,wear_amt=.35,edge=.0008,scale=4)
    B((.576,1.088,.022),(0,0,.013),wood,.003)
    for s in S:
        for z in (.062,.143):
            B((.022,1.091,.079),(.28*s,0,z),wood,.0026)
            B((.539,.022,.079),(0,.534*s,z),wood,.0026)
        for z,h in ((.015,.026),(.185,.022)):
            B((.036,1.106,h),(.281*s,0,z),rim,.003)
            B((.527,.034,h),(0,.537*s,z),rim,.003)
        # Folded corner angles, nailed end straps, scuffed skids.
        for t in S:
            B((.009,.092,.189),(.296*s,.501*t,.097),rim)
            B((.088,.01,.189),(.255*s,.548*t,.097),rim)
            for z in (.041,.151):
                C(.006,.005,(.302*s,.475*t,z),steel,'X',10)
                C(.006,.005,(.234*s,.554*t,z),steel,'Y',10)
            B((.047,.091,.012),(.276*s,.503*t,.194),iron)
            C(.005,.002,(.276*s,.486*t,.199),steel)
        B((.59,.054,.012),(0,.35*s,.006),iron)
        for side in S:
            B((.009,.045,.178),(.294*side,.35*s,.094),rim)
            for z in (.045,.143): C(.005,.005,(.299*side,.35*s,z),steel,'X')
        # Hinge knuckles and open hasps along the two long edges.
        B((.012,.079,.076),(-.297,.35*s,.147),iron)
        for j in (-1,0,1): C(.01,.026,(-.308,.35*s+j*.028,.187),steel if j else rim,'Y')
        B((.009,.067,.087),(.302,.35*s,.129),iron)
        B((.009,.049,.064),(.308,.35*s,.116),steel)
        for y in (-.022,.022): B((.012,.008,.079),(.311,.35*s+y,.131),rim,.001,(0,-.09,0))
        C(.008,.063,(.311,.35*s,.156),steel,'Y')
        B((.018,.059,.012),(.31,.35*s,.09),iron)
        for t in S:
            B((.036,.015,.063),(.087*t,.549*s,.109),iron)
            C(.006,.005,(.087*t,.558*s,.128),steel,'Y')
        C(.007,.187,(0,.556*s,.097),steel,'X')
        C(.011,.123,(0,.556*s,.097),black,'X')
    # A separate resilient backing is visible inside all eleven actual through cuts.
    B((.533,1.041,.121),(0,0,.0845),black,.003)
    insert=B((.529,1.038,.029),(0,0,.1595),foam,.0016)
    w.cut(insert,w.poly(outline,.05,plane='XY',loc=(0,0,.163),bevel=0))
    socket={'556':(.172,-.299,.022,.0061,.139),'9mm':(.005,-.122,.022,.0062,.158),
            '12ga':(.169,-.303,.034,.0123,.134)}[k]
    x0,y0,step,rad,z0=socket
    # A relieved, contrasting carrier strip holds the rounds without crossing the recess.
    B((step*2.85,step*5.85,.003),(x0,y0,.175),iron,.001)
    carrier=parts[-1]
    mats={j:w.lib(lib,.0003,22) for j,lib in [(0,'brass'),(1,'copper'),(3,'tipgreen'),(5,'shellred'),(9,'shellred')]}
    if k=='12ga': profile.append((63.6,0,9))
    for s in S:
        for j in range(-2,3):
            x,y=x0+s*step*.5,y0+j*step
            cutter=w.cyl(rad,.094,(x,y,.16),seg=16,bevel=0)
            for obj in (insert,carrier,parts[parts.index(insert)-1]): w.cut(obj,cutter)
            support=min(z0-.004,.144)
            C(rad*.97,z0-support,(x,y,(z0+support)*.5),black)
            for n,((z,r,m),(zz,rr,_)) in enumerate(zip(profile,profile[1:])):
                rings=([(0,z)] if n==0 else [])+[(r,z),(rr,zz)]
                if n==len(profile)-2 and rr: rings.append((0,zz))
                parts.append(w.lathe([(a*.001,b*.001) for a,b in rings],mats[m],16,loc=(x,y,z0)))
    if k=='9mm':
        # Two spare spacer blocks in the long-gun box. Thumb reliefs let them lift out.
        for s in S:
            y=.376*s
            w.cut(insert,w.box((.54,.006,.044),(0,.238*s,.163),bevel=0))
            w.cut(insert,w.cyl(.031,.05,(.136,.238*s,.16),seg=20,bevel=0))
            for t in S:
                B((.006,.211,.002),(-.166+.022*t,y,.174),black,.0006)
    for s in S:
        for j in (-1,1):
            C(.0028,.0018,(x0+step*1.18*s,y0+step*2.57*j,.177),steel)
    # Foil inventory card, retaining clips, small cloth lift tabs.
    label={'556':'5.56','9mm':'9 MM','12ga':'12 GA'}[k]
    B((.011,.204,.065),(.295,0,.112),iron)
    B((.003,.184,.047),(.302,0,.112),tag,.0007)
    parts.append(stamped(label,(.304,0,.112),.04,ink,(pi/2,0,pi/2)))
    for s in S:
        C(.004,.003,(.304,.08*s,.112),steel,'X')
        B((.024,.094,.006),(-.235,s*.396,.175),black,.001)
        B((.015,.081,.004),(-.235,s*.396,.179),rim,.001)
    B((.061,.182,.006),(.185,.318,.176),iron)
    B((.047,.168,.002),(.185,.318,.18),tag,.0006)
    B((.046,.019,.001),(.185,.384,.1815),band,.0003)
    parts.append(stamped(label,(.185,.306,.1813),.034,ink,(0,0,pi/2)))
    for s in S:
        B((.056,.006,.004),(.185,.318+.078*s,.182),steel,.0007)
    # Centre the outer hardware on the footprint.
    a=tri(w.finish(name,parts))
    assert abs(bounds(gun)[0][2]-.145)<.00002
    print('SEATED',k,bounds(gun),flush=True)
    deliver(a)
    view([a,gun],name,-78,53)
    view([a,gun],name+'_close',-104,38,(x0-.06,y0+.05,.17),.17 if k!='9mm' else .141)
    gun.hide_render=True
    view(a,name+'_empty',-90,72)
for item in ISSUES:
    if item in args and '--audit' not in args: issue(item[6:])

def stripe():
    neutral=w.mat('Bare strip','#d8d8d5',.47,.29,wear='#969692',wear_amt=.15,dirt_amt=.12,
                  patina=.07,var=.035,edge=.00085,scale=5,brushed=.3)
    return tri(w.finish(STRIPE,[w.box((.004,.298,.04),(-.332,0,-.065),neutral,.0009,2)]))

def saddle(t):
    name=CLAMPS[t-1]
    metal=w.mat('Field oxide','#51584f',.55,.47,edge=.0028,scale=4,wear_amt=.8,
                wear='#9b9a8e',dirt_amt=.65,patina=.46,rust=.45,brushed=.22)
    black=w.lib('gunmetal',.0014,6)
    shoe=w.lib('rubber',.001,6)
    steel=w.lib('steel',.0012,6)
    brown=w.mat('Mill scale','#584a3d',.69,.59,edge=.0016,scale=5,wear_amt=.83,rust=.64)
    parts=[]
    def B(size,p,m=metal,b=.0025):
        parts.append(w.box(size,p,m,b,1))
    def web(loop,y,d,m=metal):
        parts.append(w.poly(loop,d,m,'XZ',(0,y,0),.002,2))
    def hexhead(x,y,z,axis='X',flip=False,r=.013):
        sign=-1 if flip else 1
        v=V((1,0,0) if axis=='X' else (0,0,1))*sign
        p=V((x,y,z))
        parts.append(w.cyl(r*1.43,.0038,p+v*.0017,brown,axis,12,.0003))
        parts.append(w.cyl(r,.009,p+v*.0076,steel,axis,6,.0007))
    # Flat top bears directly against the octagonal Auto_Base, at local Z zero.
    parts.append(w.poly([(-.32,-.221),(-.27,-.27),(.18,-.27),(.232,-.218),(.232,.218),
                         (.18,.27),(-.27,.27),(-.32,.221)],.023,metal,'XY',(0,0,-.0115),.003,2))
    B((.022,.444,.09),(-.319,0,-.056),black)
    for dz in (-.026,.026):
        B((.005,.314,.005),(-.331,0,-.065+dz),brown,.0007)
    for y in (-.188,.188):
        hexhead(-.33,y,-.065,flip=True)
        B((.014,.041,.084),(-.304,y,-.067),metal)
    for s in S:
        for x in (-.23,.148):
            hexhead(x,.249*s,0,'Z',False,.009)
        B((.432,.016,.025),(-.008,s*.249,-.034),black)
        # Give the projecting plate two box-section ribs, returning into the jaw.
        web([(-.013,-.021),(.202,-.021),(.179,-.05),(.033,-.116),(-.013,-.116)],s*.166,.016)
    if t in (1,2):
        depth=.194 if t==1 else .263
        front=.004 if t==1 else -.012
        # Soft compression crossbar for the bags, rigid shoe at 264 for the concrete.
        if t==1:
            B((.279,.406,.014),(-.156,0,-.029),shoe)
        else:
            B((.247,.395,.073),(-.161,0,-.058),black)
            B((.16,.431,.021),(-.18,0,-.1045),metal)
            B((.15,.417,.006),(-.18,0,-.117),shoe,.001)
        for s in S:
            y=s*.155
            B((.023,.109,depth-.019),(-.312,y,-(depth+.019)/2),metal)
            B((.021 if t==1 else .011,.092,.073),(-.291 if t==1 else -.296,y,-depth+.04),shoe)
            B((.028,.12,depth-.022),(front,y,-(depth+.022)/2),metal)
            B((.016 if t==1 else .008,.103,.07),(front-(.021 if t==1 else .017),y,-depth+.039),shoe)
            for x,side in ((-.3235,-1),(front+.014,1)):
                hexhead(x,y,-depth+.04,flip=side<0,r=.016)
            for dy in (-.043,.043):
                web([(front+.011,-.042),(.137,-.042),(.137,-.063),(front+.011,-depth+.077)],y+dy,.01,black)
    else:
        # Capture the 7 cm square-topped rail and the separate sloping armour lip.
        B((.118,.412,.092),(-.16,0,-.068),black)
        B((.137,.454,.018),(-.16,0,-.121),metal)
        B((.091,.444,.01),(.116,0,-.134),black)
        B((.108,.413,.106),(.112,0,-.076),metal)
        B((.011,.369,.035),(.17,0,-.073),black,.002)
        for y in (-.128,0,.128):
            hexhead(.175,y,-.073,r=.009)
        for s in S:
            y=.16*s
            for x in (-.205,-.115):
                B((.022,.109,.068),(x,y,-.157),metal)
            hexhead(-.216,y,-.16,flip=True)
            web([(-.314,-.023),(-.215,-.023),(-.201,-.143),(-.22,-.143),(-.314,-.085)],y,.018)
            web([(.125,-.124),(.15,-.124),(.16,-.16),(.1,-.251),(.082,-.24),(.139,-.159)],y,.114)
            web([(.124,-.133),(.109,-.12),(.049,-.208),(.064,-.222)],y,.107,black)
            # Boss and pin follow the lip, rather than lying half buried in the bend.
            parts.append(w.cyl(.023,.018,(.149,y,-.169),brown,'X',16,.001,rot=(0,.59,0)))
            parts.append(w.cyl(.014,.014,(.16,y,-.1764),steel,'X',6,.001,rot=(0,.59,0)))
    return tri(w.finish(name,parts))

def clamp(t):
    w.reset()
    a=deliver(saddle(t))
    st=loadmesh(STRIPE) if FINAL else stripe()
    view([a,st],a.name,56,27)
    wall=loadmesh('Wall_T'+str(t))
    base=loadmesh('Auto_Base')
    for o in (a,st,base): o.location=(.16,1,2.76)
    bpy.context.view_layer.update()
    view([a,st,base,wall],a.name+'_close',47,10,(.102,1,2.70),.326)
    view([a,st,base,wall],a.name+'_front',-56,6,(.105,1,2.695),.305)

if '--audit' not in args:
    if STRIPE in args:
        w.reset()
        a=deliver(stripe())
        view(a,STRIPE,86,12)
    for i,n in enumerate(CLAMPS,1):
        if n in args: clamp(i)

def bake_bed(k):
    """Ray-project three attitudes of the original model, including the end cap,
    primer and actual UVs. Height and material IDs travel together to the atlas."""
    import tempfile, pile
    from mathutils.geometry import barycentric_transform
    w.reset()
    a=tri(loadmesh('Ammo_'+k,False))
    me=a.data
    verts=[p.co.copy() for p in me.vertices]
    layer=[V((*l.uv,0)) for l in me.uv_layers.active.data]
    length=max(v.z for v in verts)
    radius=max(math.hypot(v.x,v.y) for v in verts)
    pigment=np.vstack((pile.pigments,np.array([[44,55,66,108,200],[68,82,94,96,207],
                    [75,158,168,104,90],[35,30,24,213,11]],np.float32)))
    data=dict(pigment=pigment,radius=radius*1000)
    for j,angle in enumerate((.02,.205,-.195)):
        transform=Matrix.Rotation(pi/2+angle,3,'Y') @ Matrix.Rotation(.17+j*.89,3,'Z')
        v=[transform@(p-V((0,0,length/2))) for p in verts]
        tree=BVHTree.FromPolygons(v,[f.vertices[:] for f in me.polygons],all_triangles=True)
        width,height=[int(math.ceil(max(abs(p[i]) for p in v)*4000))+4 for i in (0,1)]
        sheet=np.zeros((height,width,5),np.float32)
        down=V((0,0,-1))
        for y in range(height):
            for x in range(width):
                q,_,idx,_=tree.ray_cast(V(((x-width/2)*.0005,(y-height/2)*.0005,.12)),down)
                if q is None: continue
                f=me.polygons[idx]
                uv=barycentric_transform(q,*[v[i] for i in f.vertices],*[layer[i] for i in f.loop_indices])
                station=(transform.transposed()@q).z+length/2
                sheet[y,x]=uv.x,uv.y,q.z*1000,station*1000,1
        data['p'+str(j)]=sheet
    with tempfile.TemporaryDirectory() as tmp:
        path=os.path.join(tmp,'projection.npz')
        np.savez(path,**data)
        subprocess.run(['python.exe',__file__,'--raster',k,path],check=True)

if '--beds' in args:
    for name in HEAPS:
        if name in args: bake_bed(name[5:])


def round_template(k):
    # Return axial coordinates centred at zero, faces and swatch indices.
    if k=='Rail':
        # Rounds_Rail is the Ammo_Rail reduction from pile.py, with the four
        # stabilizers, split sabot, contacts, retaining bands and dart intact.
        a=tri(loadmesh('Rounds_Rail',False))
        v=[p.co.copy() for p in a.data.vertices]
        f=[list(p.vertices) for p in a.data.polygons]
        m=[]
        for p in a.data.polygons:
            x,y,z=p.center
            station=x+.088
            r=math.hypot(y,z)
            m.append(13 if abs(station-.094)<.0024 and r>.007 else
                     12 if r>.014 or station<.032 else 11)
        bpy.data.objects.remove(a,do_unlink=True)
        return v,f,m
    profile=ammo_profile(k)
    if k=='12ga': profile.append((63.6,0,9))
    L=max(p[0] for p in profile)
    n={'40mm':8,'12ga':9,'9mm':7}.get(k,7)
    v,f,m=[],[],[]
    for j,(z,r,mat) in enumerate(profile):
        ids=[]
        for i in range(n if r else 1):
            ids.append(len(v))
            a=tau*i/n
            v.append(V((z-L/2,r*cos(a),r*sin(a)))*.001)
        if not j:
            f.append(ids[::-1])
            m.append(mat)
        else:
            for i in range(n):
                b=(i+1)%n
                f.append([last[i],last[b]]+([ids[b],ids[i]] if r else [ids[0]]))
                m.append(profile[j-1][2])
        last=ids
    if len(last)>1:
        f.append(last)
        m.append(mat)
    return v,f,m

def heap(k):
    name='Heap_'+k
    if '--cached' not in args: bake_bed(k)
    w.reset()
    rng=random.Random(5302+CAL.index(k))
    verts,faces,uv=[],[],[]
    def add(p):
        verts.append(V(p))
        return len(verts)-1
    def face(ids,xy):
        faces.append(ids)
        uv.extend((x/2048,1-y/2048) for x,y in xy)
    def beduv(i):
        x,y,z=verts[i]
        return (934+1120*x,1024-y*1060)
    # Chamfer the four corners around Bay's tie posts and front cheek irons.
    # A closed single-valued height field leaves no undercuts when flattened.
    nx,ny=24,28
    g=[]
    for j in range(ny+1):
        row=[]
        for i in range(nx+1):
            u=2*i/nx-1
            v=2*j/ny-1
            corner=max(0,(abs(u)+abs(v)-1.76)/.24)**2
            x=.785*u*(1-.09*corner)
            y=.937*v*(1-.066*corner)
            if i not in (0,nx) and j not in (0,ny):
                x+=rng.uniform(-.014,.014)
                y+=rng.uniform(-.013,.013)
            t=(x+.785)/1.57
            side=abs(y/.937)
            z=.92-.748*t**1.62-.186*side**2.35
            z+=.06*math.exp(-((x+.48)**2+(y-.092)**2)*8)
            z-=.132*max(0,1-t*8)**1.4+.111*side**9+.113*max(0,t*8-7)
            z+=.032*sin(10*y+2*x)*cos(6*x)+.013*sin(19*x-6*y)+rng.uniform(-.011,.011)
            # Leave space for the projecting rounds so all calibres reach ~95 cm.
            relief={'40mm':.063,'Rail':.055,'50':.051}.get(k,.038)
            row.append(add((x,y,max(.012,z*(1-relief)))))
        g.append(row)
    for j in range(ny):
        for i in range(nx):
            a,b,c,d=g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]
            for q in ([(a,b,c),(a,c,d)] if rng.random()<.5 else [(a,b,d),(b,c,d)]):
                face(q,[beduv(i) for i in q])
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    boundary=g[0][:-1]+[r[-1] for r in g[:-1]]+g[-1][:0:-1]+[r[0] for r in g[:0:-1]]
    base=[add((verts[i].x,verts[i].y,0)) for i in boundary]
    center=add((0,0,0))
    for j,b in enumerate(boundary):
        a=boundary[j-1]
        x,y=base[j-1],base[j]
        # Reuse full-scale swathes of the atlas on vertical sections below the crest.
        h=math.hypot(verts[b].x-verts[a].x,verts[b].y-verts[a].y)*1060
        u=44+((j-1)%(nx+ny))*30
        face([a,x,y,b],[(u,1360-verts[a].z*1060),(u,1360),(u+h,1360),(u+h,1360-verts[b].z*1060)])
        face([center,y,x],[beduv(i) for i in (center,y,x)])
    template,polys,swatches=round_template(k)
    cost=sum(len(f)-2 for f in polys)
    budget=(8970-sum(len(f)-2 for f in faces))//cost
    L=max(p.x for p in template)*2
    R=max(math.hypot(p.y,p.z) for p in template)
    used=[]
    def probe(x,y):
        return tree.ray_cast(V((x,y,2)),V((0,0,-1)))[0]
    # Lay the long axis along the slope. Sink the bottom arc slightly into the
    # sampled bed, including at the crest. Reject intersecting neighbours.
    for attempt in range(budget*40):
        if len(used)==budget: break
        x=rng.uniform(-.71,.638)
        y=rng.uniform(-.813,.813)
        if attempt%4==0: x=rng.uniform(-.683,-.477)
        elif attempt%4==1: y=rng.choice(S)*rng.uniform(.58,.862)
        p=probe(x,y)
        if p is None or p.z<.085: continue
        a=rng.random()*tau
        d=V((cos(a),sin(a),0))*L*.48
        A,B=probe(x-d.x,y-d.y),probe(x+d.x,y+d.y)
        if A is None or B is None: continue
        axis=(B-A).normalized()
        rot=axis.to_track_quat('X','Z').to_matrix() @ Matrix.Rotation(rng.random()*tau,3,'X')
        line=[p+axis*(L*j/8) for j in range(-4,5)]
        if any((p-c).length<L+R*2 and min((q-r).length for q in line for r in chain)<R*1.74
               for c,chain in used): continue
        local=[rot@v for v in template]
        if any(abs(x+v.x)>.781 or abs(y+v.y)>.932 for v in local): continue
        contact=[(probe(x+q.x,y+q.y),q.z) for q in local]
        if any(q is None for q,_ in contact): continue
        z=max(q.z-dz for q,dz in contact)-.29*R
        used.append((p,line))
        ids=[add(V((x,y,z))+q) for q in local]
        for f,m in zip(polys,swatches):
            x0=1961+rng.randrange(-23,24)
            y0=146*m+73
            face([ids[i] for i in f],[(x0+44*cos(tau*j/len(f)),y0+45*sin(tau*j/len(f))) for j in range(len(f))])
    print('SETTLED',name,len(used),budget,flush=True)
    assert len(used)==budget
    a=tri(mesh(name,verts,faces,uv,angle=58))
    apply_maps(a,name)
    deliver(a,True)
    view(a,name,-68,37)
    view(a,name+'_close',-102,48,(-.412,.117,.887),.194 if k not in ('Rail','50') else .247)
    bay_proof(a,k)

def bay_proof(a,k):
    name='Heap_'+k
    bay=loadmesh('Bay')
    # Follow the liner even at ten percent fill. The plate top at X=-3 cm
    # is 103.42 cm high. Recess the flat base by 3.2 mm to avoid daylight.
    a.location=(-.03,0,1.031)
    a.rotation_euler.y=.123
    view([bay,a],name+'_bay',-82,31,(-.01,0,1.395),1.254)
    if k=='556':
        a.scale.z=.1
        view([bay,a],name+'_low',-89,47,(-.01,0,1.395),1.254)

if '--fit' in args:
    for name in HEAPS:
        if name in args or len(args)==1:
            w.reset()
            bay_proof(loadmesh(name),name[5:])
elif '--beds' not in args and '--audit' not in args:
    for name in HEAPS:
        if name in args: heap(name[5:])
if '--audit' in args:
    names=[*HEAPS,*ISSUES,BARE,STRIPE,*CLAMPS]
    selected=[n for n in names if n in args] or names
    audit(selected)
    w.reset()
    for name in selected:
        suffixes=[''] if name==STRIPE else ['', '_close']
        if name in HEAPS: suffixes.append('_bay')
        if name=='Heap_556': suffixes.append('_low')
        if name in ISSUES: suffixes.append('_empty')
        if name in CLAMPS: suffixes.append('_front')
        paths=[(ART/'Renders'/(name+s+'.jpg'),(1440,900)) for s in suffixes]
        for tag in ('BaseColor','Normal','Roughness','Metallic'):
            paths.append((ART/'Export'/name/('T_'+name+'_'+tag+'.png'),(2048,2048)))
        for path,size in paths:
            img=bpy.data.images.load(str(path))
            assert tuple(img.size)==size,(path,tuple(img.size))
            bpy.data.images.remove(img)
        print('IMAGES',name,len(paths),flush=True)


def fit_checks():
    """Fresh import. Prove the seat and bearing planes with mesh intersections."""
    def tree(a,transform=Matrix.Identity(4)):
        return BVHTree.FromPolygons([transform @ p.co for p in a.data.vertices],
                                    [f.vertices[:] for f in a.data.polygons])
    for k,p in SEAT.items():
        w.reset()
        case=tree(loadmesh('Issue_'+k,False))
        gun=loadmesh('Bare_'+k,False)
        hits=[len(case.overlap(tree(gun,Matrix.Translation(V(p)+V((0,0,d))) @ SEAT_ROT)))
              for d in (-.0001,.0001)]
        print('GUN CONTACT',k,hits,flush=True)
        assert hits[0]>0 and hits[1]==0
    for t,name in enumerate(CLAMPS,1):
        w.reset()
        wall=tree(loadmesh('Wall_T'+str(t),False))
        a=loadmesh(name,False)
        base=loadmesh('Auto_Base',False)
        plate=tree(a)
        hits=[len(plate.overlap(tree(base,Matrix.Translation((0,0,d))))) for d in (-.0001,.0001)]
        grip=[len(wall.overlap(tree(a,Matrix.Translation((.16,y,2.76))))) for y in (-1,1)]
        print('SADDLE CONTACT',t,hits,grip,flush=True)
        assert hits[0]>0 and hits[1]==0 and min(grip)>0
    for name in HEAPS:
        w.reset()
        a=loadmesh(name,False)
        lo,hi=bounds(a)
        assert abs(lo[2])<1e-5 and .925<hi[2]<.975 and count(a)<9000
        assert max(abs(lo[i]+hi[i]) for i in (0,1))<.00001
        assert sum(1 for p in a.data.polygons if p.normal.z<-.99999 and abs(p.center.z)<.00001)==104
        print('FLOOR',name,len([p for p in a.data.polygons if p.normal.z<-.99999 and abs(p.center.z)<.00001]),flush=True)

if '--contacts' in args: fit_checks()


if '--hand-check' in args:
    w.reset()
    held=[loadmesh(n) for n in ('H12_1','H12_1_Slide','H12_1_Mag')]
    view(held,'H12_1_parts5_check',-13,16)

