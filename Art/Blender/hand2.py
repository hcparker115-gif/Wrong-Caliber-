"""Depot sidearms. All three components use the same grip datum, +X along bore.
Break hinge (120,0,-30) mm. Run -b -noaudio -P hand2.py -- H9_1 [--final].
Dimensions in the profiles below are millimetres, converted to metres at creation.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from math import sin,cos,pi,tau,radians
import bpy,bmesh,hands,wckit as k
from mathutils import Vector as V, Matrix
from parts2 import bounds,loadmesh
from parts2 import count
S=(-1,1)
FINAL='--final' in sys.argv
def v(p):return V(p)*.001
def B(size,p,m,b=1,a=0,n=2):
    return k.box(v(size),v(p),m,b*.001,n,(0,a,0))
def P(points,w,m,b=1,y=0,n=2):
    return k.poly([(x*.001,z*.001) for x,z in points],w*.001,m,'XZ',v((0,y,0)),b*.001,n)
def C(r,h,p,m,axis='X',n=24,b=.35):
    return k.cyl(r*.001,h*.001,v(p),m,axis,n,b*.001)
def T(r,i,h,p,m,axis='X',n=32,b=.28):
    return k.tube(r*.001,i*.001,h*.001,v(p),m,axis,n,b*.001)
def L(prof,m,y=0,z=0,n=32):
    return k.lathe([(r*.001,x*.001) for x,r in prof],m,n,'X',v((0,y,z)))
def line(points,r,m):
    return k.pipe([v(p) for p in points],r*.001,m,8)
def materials():
    global steel,black,blue,poly,wood,brass,copper,red,rubber,ivory,olive,coat
    def metal(name,col,edge,wear):
        return k.mat(name,col,.44,.81,edge=edge,scale=8,wear='#acaaa1',wear_amt=wear,dirt_amt=.46,patina=.48,brushed=.27,scratch=.37,rust=.21)
    black=metal('Phosphate','#25292b',.00055,.51)
    blue=metal('Salt blue','#37404a',.00088,.68)
    steel=k.lib('steel',.00048,10)
    poly=k.mat('Pressed fibre','#302e2a',.68,wear='#635b4c',wear_metal=0,edge=.00085,scale=9,bump=.26)
    wood=k.mat('Oiled walnut','#794327',.5,wear='#c48c55',wear_metal=0,edge=.00125,scale=8,brushed=.6,var=.32,patina=.43)
    nt=wood.node_tree
    tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=6;tex.inputs['Detail'].default_value=6
    coord=nt.nodes.new('ShaderNodeTexCoord');vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(2,38,26)
    nt.links.new(coord.outputs['Object'],vec.inputs[0]);nt.links.new(vec.outputs[0],tex.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB');a,b=ramp.color_ramp.elements;a.position=.32;a.color=(.18,.09,.04,1);b.position=.67
    nt.links.new(tex.outputs[0],ramp.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.67
    nt.links.new(nt.nodes['BC'].inputs[0].links[0].from_socket,mix.inputs[1]);nt.links.new(ramp.outputs[0],mix.inputs[2])
    for target in (nt.nodes['BC'].inputs[0],next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color']):nt.links.new(mix.outputs[0],target)
    brass,copper,red,rubber,olive,coat=[k.lib(a,.00056,12) for a in ('brass','copper','shellred','rubber','olive','hazard')]
    ivory=k.mat('Cream insert','#f3dd94',.41,wear_amt=.04,dirt_amt=.1,edge=.00012,scale=14)
def rawglove():
    # Capture the undeformed, grip-centred glove before hands.py applies turret offsets.
    class Captured(Exception):pass
    def capture(name):raise Captured()
    saved=hands.pack
    try:
        hands.pack=capture
        hands.glove('Hand_Turret_R')
    except Captured:pass
    finally:hands.pack=saved
    bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
    bpy.ops.object.join();o=bpy.context.object
    dec=o.modifiers.new('Reduce hidden seams','DECIMATE');dec.ratio=.57
    bpy.ops.object.modifier_apply(modifier=dec.name)
    return o
def glove(o,x,z,support=False,stub=False,wide=False):
    # Unbend the old turret pose into a wrist, then loft the sleeve below the lens.
    A=V((-1,-.47,.46)).normalized();U=A.cross(-hands.Y).normalized();D=A.cross(U).normalized()
    origin=V((-64,-9,20))
    def orient(q):
        a,b,c=q
        if support and not stub:return V((b,-a,-c))
        return V((a+(b*.16 if not stub else 0),c if stub else -c,b))
    base=V((x,0,z));wrist=base+orient(origin)
    target=V((-462,225 if support else -190,-255))
    for vert in o.data.vertices:
        q=vert.co*1000;offset=q-origin;t=offset.dot(A)
        p=base+orient(q)
        if wide:
            bend=max(0,min(1,(-q.z+4)/20))*max(0,min(1,(q.x+31)/14))
            p.y-=bend*(24-.64*q.x);p.z-=bend*5
        if not support:
            lift=max(0,min(1,(q.y-20)/7))*max(0,min(1,(q.x+17)/34))
            p.x+=lift*11;p.z-=lift*3;p.y-=lift*3
        if t>0:
            f=t/205
            bend=min(1,t/64);bend=bend*bend*(3-2*bend)
            center=wrist+orient(A)*t
            # Leave knitted wrist and snap at natural scale. Extend only drill.
            e=max(0,(t-48)/157)
            center+=(target-wrist-orient(A)*205)*e
            d=(target-wrist-orient(A)*48).normalized()
            R=orient(A).normalized().rotation_difference(d)
            dr=orient(U*offset.dot(U)+D*offset.dot(D))
            dr=dr.lerp(R@dr,bend)
            if 12<t<34:dr*=1+.017*sin(t*1.9)
            p=center+dr*(1-.64*max(0,(f-.86)/.14))
        vert.co=v(p)
    if support:o.data.flip_normals()
    o.data.update();return o
def pack(name,parts):
    o=k.finish(name,parts)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.dissolve_degenerate(bm,dist=.000002,edges=bm.edges[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:])
    bm.to_mesh(o.data);bm.free();o.data.update()
    return o
def pin(x,z,w,r=3):
    for s in S:
        C(r+1,1,(x,s*w,z),black,'Y',18,.18)
        C(r,1.4,(x,s*(w+.5),z),steel,'Y',18,.2)
        B((1.4*r,.36,.68),(x,s*(w+1.21),z),black,.11,.47,1)
def grip(top,m):
    P([(-26,top),(18,top),(20,top-13),(10,top-42),(4,top-85),(7,top-94),(-35,top-94),(-33,top-79),(-24,top-23)],30,m,5,0,4)
    for s in S:
        P([(-18,top-13),(14,top-13),(1,top-86),(-29,top-86)],3,poly,1.3,s*14)
        for i in range(7):B((26,1,2),(-5-i*1.6,s*15.5,top-28-i*8),rubber,.4,.12)
    pin(-12,top-74,16,2.6)
    line([(10,0,top-7),(17,0,top-29),(53,0,top-29),(61,0,top-21),(61,0,top+2)],2.6,black)
    P([(32,top+2),(41,top+2),(33,top-13),(37,top-22),(34,top-23),(28,top-14)],6,steel,.8)
def sights(xr,xf,h,deck,front,hood=False):
    # The front tip and the centre of the rear notch are at h.
    B((17,22,h-deck-2),(xr,0,(deck+h-2)/2),black,.68)
    for s in S:
        B((9,7.8,6),(xr-3,s*7,h-1),black,.6)
        C(1.26,.55,(xr-7.55,s*6.7,h-.36),ivory,'X',14,.1)
    if xf is not None:frontpost(xf,h,front,hood)
def frontpost(xf,h,front,hood=False):
    B((13,8,h-front-5),(xf,0,(front+h-5)/2),black,.55)
    B((7,2.6,6),(xf,0,h-3),steel,.32)
    C(1.15,.65,(xf-3.53,0,h-1.25),coat,'X',16,.1)
    if hood:T(12.5,10.1,15,(xf,0,h),blue)
def pistol(auto):
    grip(-19,poly)
    P([(-36,-8),(137,-8),(131,-19),(58,-20),(44,-17),(19,-20),(-17,-25),(-21,-18),(-36,-15)],28,black,2)
    for s in S:
        B((55,2,5),(99,14*s,-15),poly,.7)
        for i in range(4):B((3,2.6,4),(79+11*i,14*s,-15),black,.4)
        P([(-19,-14),(-14,-10),(6,-10),(5,-14),(-9,-17)],3,black,.8,s*16)
        for i in range(4):B((1,1,3),(-14+2.3*i,s*17.4,-13),steel,.2,.19)
        B((28,3,5),(5,15*s,-13),blue,.7,-.08)
    pin(28,-14,14,2.4);pin(-12,-13,15,2.4)
    L([(16,0),(16,9),(147,8),(150,7.9),(150,4.6),(122,4.6),(122,0)],steel)
    B((36,18,8),(56,3,8),steel,1)
    B((30,2,2),(56,12,6),black,.42)
    C(5.4,20,(132,0,-13),black);C(3.7,3,(142,0,-13),steel)
    if auto:
        B((34,34,13),(116,0,-24),blue,3);pin(119,-26,17,5)
        for s in S:
            B((22,4,7),(106,18*s,-26),black,1)
            for i in range(3):B((1.7,1.5,5),(100+i*3,20*s,-26),steel,.3)
        B((32,29,90),(119,0,-76),poly,6,0,4)
        for i in range(7):B((33,30,3),(119,0,-48-i*10),rubber,1)
        B((37,35,9),(119,0,-121),black,2)
        muzzle9=T(14,5.8,57,(175,0,0),blue)
        k.cut(muzzle9,*[B((6,36,8),(164+j*17,0,3),None,0) for j in range(2)])
        for i in range(3):T(15,13,4,(155+18*i,0,0),black)
def pistol_slide(auto):
    profile=[(-14,-9),(14,-9),(15,-7),(15,6),(10,13),(-10,13),(-15,6),(-15,-7)]
    slide=k.poly([(y*.001,z*.001) for y,z in profile],.179,blue,'YZ',(.0555,0,0),.001,3)
    k.cut(slide,C(8.6,200,(58,0,0),None,'X',32,0),B((39,23,17),(56,5,11),None,2))
    for s in S:
        k.cut(slide,*[B((1.55,2,15),(-27+3.38*i,15*s,-.1),None,0,.23) for i in range(9)])
        k.cut(slide,*[B((1.6,2,10),(118+3.6*i,15*s,-1),None,0,.23) for i in range(5)])
    B((7,22,18),(-35,0,1),black,2.4,0,4)
    T(5.6,3.8,2,(-38.5,0,1),blue);C(3.72,2,(-38.75,0,1),black)
    for z in (-5,-3,6.7):B((1,15,.75),(-38.5,0,z),blue,.2)
    B((120,6,.7),(51,0,13),black,.2)
    sights(-22,133,20,13,13)
def pistol_mag(auto):
    end=-183 if auto else -121
    B((30,21,-end-25),(-14,0,(end-25)/2),blue,2,.15)
    for s in S:
        for j in range(7):C(2.1,.55,(-13-j*1.55,s*10.5,-37-j*10),black,'Y',16,.12)
        B((27,2,3),(-6,10*s,-27),steel,.6)
    L([(-20,0),(-20,4.7),(-1,4.6),(1,4),(7,2),(9,0)],brass,0,-24,20)
    B((43,34,10),(-19 if not auto else -25,0,end),rubber,2.6)
    B((40,30,2),(-19 if not auto else -25,0,end+4),coat,.45)
    if auto:
        B((34,24,5),(-22,0,-158),black,1,.15)
        for i in range(6):
            for s in S:C(2.4,1,(-24-i*1.45,s*10.5,-122-i*9),brass,'Y',14,.2)
def finish_group(stem,fn,*args):
    before=set(bpy.data.objects);fn(*args)
    return pack(stem,[o for o in bpy.data.objects if o not in before and not o.get('cutter')])
def proof(objs,name,close,radius,heavy=False,angle=-18):
    res=(1440,900) if FINAL else (576,360)
    samples=14 if FINAL else 3
    k.render(objs,name+'.jpg',yaw=angle,pitch=14,fill=1.04,res=res,samples=samples)
    k.render(objs,name+'_close.jpg',yaw=148 if not heavy else 31,pitch=21,focus=v(close),focus_radius=radius*.001,res=res,samples=samples)
    if heavy:return
    sc=bpy.context.scene
    for o in bpy.data.objects:
        if o.get('studio') and o.type=='MESH':o.hide_render=True
    cam=sc.camera;cam.location=(-.45,.12,.14);cam.data.angle=radians(80)
    cam.rotation_euler=V((1,-.073,-.082)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=os.path.join(k.RENDERS,name+'_fp.jpg')
    bpy.ops.render.render(write_still=True)
def deliver(objs,name,limit,hero=()):
    tri=sum(count(o) for o in objs);print('TOTAL',name,tri,flush=True)
    if FINAL:
        assert tri<=limit,(name,tri)
        for o in objs:
            k.bake(o,4096 if o.name in hero else 2048,4)
            k.export(o)
            back=loadmesh(o.name,False)
            assert count(o)*.995<=count(back)<=count(o) and len(back.data.materials)==len(back.data.uv_layers)==1
            assert back.location.length<.00001 and max(abs(x-y) for a,b in zip(bounds(o),bounds(back)) for x,y in zip(a,b))<.00004
            assert all(math.isfinite(c) and -.0001<=c<=1.0001 for uv in back.data.uv_layers.active.data for c in uv.uv)
            print('REIMPORT',o.name,count(back),bounds(back),flush=True)
            bpy.data.objects.remove(back,do_unlink=True)
            print('BAKED',o.name,flush=True)
def stock(length,m,drop=0):
    a=-length
    P([(-34,12-drop),(-52,13-drop),(-83,7-drop),(-122,10-drop),(a+11,10-drop),(a,1-drop),(a,-96),(a+17,-98),(-103,-44),(-72,-40),(-40,-28)],37,m,7,0,4)
    B((15,39,107-drop),(a-4,0,-44-drop*.5),rubber,4,.02)
    for j in range(10):B((3,36,3),(a-11,0,-3-drop-9*j),poly,.8)
    pin(a+22,-64,18.5,3)
    T(8,5,6,(a+26,20,-64),black,'Y',20)
def magcurve(x,z,w,h,curve,m,cal):
    def path(t,dx=0):return (x+curve*t*t+dx,z-h*t+2*curve*t*dx/h)
    def strip(a,b,start,end,thick,mat,y=0):
        pts=[path(start+(end-start)*j/9,dx) for dx in (a,b) for j in (range(10) if dx==a else reversed(range(10)))]
        return P(pts,thick,mat,1.2,y)
    strip(-w/2,w/2,0,1,24,m)
    for s in S:
        for dx in (-.35,0,.35):strip(w*dx-2,w*dx+2,.22,.94,2.7,blue,12*s)
        for j in range(4):
            px,pz=path(.41+j*.134,.18*w)
            C(2.6,1,(px,12*s,pz),brass,'Y',12,.18)
    strip(-w*.53,w*.53,.95,1.02,27,black)
    strip(-w*.51,w*.51,.89,.92,25,cal)
    L([(x-w*.44,0),(x-w*.44,4.7),(x+w*.18,4.5),(x+w*.29,3),(x+w*.29,0)],brass,0,z,16)
    L([(x+w*.25,3),(x+w*.34,2.7),(x+w*.46,0)],copper,0,z,16)
def receiver(end=147,m=None):
    m=m or blue
    grip(-34,poly)
    P([(-54,-9),(end,-9),(end,-54),(68,-58),(60,-36),(-34,-36),(-54,-28)],30,m,2)
    upper=P([(-54,-12),(-54,10),(-47,17),(end-7,17),(end,11),(end,-12)],34,m,3)
    k.cut(upper,B((94,16,17),(65,15,1),None,2))
    B((100,2,19),(65,9,1),black,1)
    B((end-61,34,7),((end+64)/2,0,-55),black,1.5)
    for s in S:
        B((end+40,1.8,3),((end-51)/2,s*15,-13),black,.45)
        B((22,3,7),(3,16*s,-21),black,1,-.36)
        B((13,3,11),(62,16*s,-28),steel,1)
    for x,z in [(-36,-22),(10,-23),(end-13,-24)]:pin(x,z,15)
def bolt(x=76):
    B((69,7,15),(x,12,1),steel,1.4)
    C(4,24,(x-17,24,2),blue,'Y')
    C(6,16,(x-17,39,2),black,'Y')
    C(6.6,2,(x-17,46,2),steel,'Y')
    for j in range(4):C(6.3,1.4,(x-17,34+j*3,2),blue,'Y',16,.1)
def muzzle(end,r=10):
    brake=T(r+2,5,51,(end-25.5,0,0),black)
    k.cut(brake,*[B((4,32,8),(end-27-i*7,0,1),None,0) for i in range(3)])
    T(r+3,7,6,(end-49,0,0),steel,'X',8)
    for j in range(3):T(r+2.7,r+1,2,(end-9-j*5,0,0),blue)
def carry(front):
    P([(-46,15),(-46,48),(-39,54),(102,54),(127,18),(108,16),(93,41),(-15,41),(-23,16)],17,blue,2)
    B((35,25,6),(-34,0,51),black,1.4)
    C(9,24,(-33,0,37),black,'Y')
    for s in S:
        C(8,5,(-33,s*13,37),black,'Y',16)
        C(5,2,(-33,s*16,37),steel,'Y',16)
        B((6,1,1.3),(-33,s*17,37),black,.2,-.6)
    B((95,8,2),(35,0,54),black,.6)
    P([(front-35,7),(front-25,7),(front-3,39),(front+4,8),(front+13,8),(front+6,49),(front-5,49)],11,blue,1)
    sights(-36,front,65,54,49)
    for s in S:B((9,2.6,21),(front,s*7,59),black,.7)
def early():
    stock(244,poly);receiver()
    for x,w in [(-66,8),(-55,4)]:B((w,39,45),(x,0,-9),black,1.8)
    B((25,37,6),(-58,0,12),blue,1.5)
    B((119,38,10),(-158,0,6),rubber,4)
    for s in S:
        B((33,2,10),(-76,s*18,-12),blue,1.0,-.1)
    pin(-78,-12,19,3.7)
    L([(138,0),(138,11),(441,11),(447,9),(575,8),(575,0)],blue)
    L([(146,0),(146,24),(160,27),(191,27),(414,19),(424,16),(424,0)],olive,0,0,12)
    for x,r in [(151,28),(163,28),(419,21),(435,15)]:T(r,r-6,9,(x,0,0),black,'X',24)
    for i in range(14):
        x=183+16*i;r=27.6-max(0,x-191)*.036
        T(r,r-2,4,(x,0,0),olive,'X',12,.5)
    for s in S:
        for i in range(7):
            B((17,5,2),(203+i*30,8*s,23-i*1.03),black,.85)
    B((79,3,12),(68,19,-15),black,.8).rotation_euler.x=.45
    C(2,83,(68,17,-9),steel)
    B((9,11,13),(435,0,-17),black,1)
    T(9,6,4,(435,0,-27),steel,'Y',16)
    carry(435);muzzle(606)
def twin():
    stock(322,wood,11)
    for s in S:
        P([(-257,-34),(-215,-20),(-207,-26),(-210,-38),(-247,-50),(-257,-46)],2,brass,.8,s*18.5)
    for x,z in [(-249,-41),(-216,-30)]:pin(x,z,19.7,2.2)
    B((9,40,38),(-54,0,-17),black,3)
    B((72,12,9),(-49,0,-4),black,1.4,.14)
    B((23,10,4),(-65,0,3),blue,1.4,.14)
    grip(-32,wood)
    P([(-52,1),(-14,15),(56,15),(60,5),(60,-16),(123,-18),(133,-26),(120,-40),(43,-36),(-25,-33),(-51,-25)],47,blue,4)
    for s in S:
        P([(-25,-15),(-15,1),(31,8),(51,3),(55,-17),(33,-26),(-8,-24)],3,black,1.4,23*s)
    for x,z in [(4,-12),(44,-10),(120,-30)]:pin(x,z,24,7 if x==120 else 3)
    B((45,11,5),(21,0,15),black,2);C(9,5,(40,0,16),blue,'Z')
    B((46,8,4),(22,9,18),steel,1.5).rotation_euler.z=-.35
    B((23,12,4),(9,14,19),black,1.8).rotation_euler.z=-.35
    for i in range(5):B((1.4,9,1),(3+i*3,16-i,21),blue,.23)
    for s in S:
        P([(-24,-12),(-14,-2),(27,4),(46,0),(33,-6),(-9,-11)],1,blue,.4,s*24.5)
    T(9,6,51,(120,0,-30),brass,'Y')
    sights(8,None,27,15,15)
def doubles():
    frontpost(626,27,15)
    for s in S:
        L([(59,10),(59,15),(128,15),(161,12.6),(608,11.9),(637,12.3),(642,11.9),(642,9.5),(59,9.5),(59,10)],blue,13*s,0,40)
        T(15.4,11,7,(65,13*s,0),black)
        T(12.65,11,5,(638,13*s,0),black)
    B((571,9,3),(345,0,13.6),black,.5)
    for i in range(12):B((14,8,6),(78+i*48,0,10),blue,.6)
    B((556,9,6),(347,0,-10),blue,1)
    P([(109,-13),(115,-30),(133,-35),(298,-35),(329,-25),(340,-11)],45,wood,6,0,4)
    C(11,40,(120,0,-30),blue,'Y')
    B((55,17,4),(178,0,-34),black,1.8)
    for x in (158,199):C(3,2,(x,0,-36),steel,'Z')
    for s in S:
        for j in range(5):B((2,1.5,13),(143+j*6,s*22,-23),wood,.4,.34)
    for i in range(16):B((3,8,1),(72+i*8,0,15.1),blue,.3)
def shellpair():
    for s in S:
        L([(57,0),(57,11.1),(58,11.1),(59,9.9),(73,9.9),(73,0)],brass,s*13,0,24)
        L([(72,0),(72,9.6),(120,9.6),(122,9),(121,0)],red,s*13,0,24)
        C(3,.8,(57,13*s,0),steel)

def perforated(x0,x1,r,rows,cols,hole,m):
    sleeve=T(r,r-3,x1-x0,((x0+x1)/2,0,0),m,'X',36,0)
    bm=bmesh.new()
    for i in range(cols):
        for j in range(rows):
            a=tau*(j+.5*(i%2))/rows
            pos=v((x0+(x1-x0)*(i+.5)/cols,-sin(a)*r,cos(a)*r))
            verts=bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=hole*.001,radius2=hole*.001,depth=.015)['verts']
            bmesh.ops.transform(bm,matrix=Matrix.Translation(pos)@Matrix.Rotation(a,4,'X'),verts=verts)
    k.cut(sleeve,k._obj('vents',k._mesh(bm,'vents'),None))
def compact(mp):
    grip(-36,poly)
    P([(-85,-8),(149,-9),(145,-31),(131,-36),(125,-65),(76,-65),(68,-36),(-52,-36),(-81,-26)],30,black,2.5)
    upper=C(20,235,(32.5,0,0),blue)
    k.cut(upper,B((100,18,18),(58,17,0),None,2))
    B((100,1,17),(58,9,0),black,1)
    for s in S:
        B((185,4,5),(22,s*17,-10),blue,.9)
        B((24,3,6),(-2,s*16,-24),black,1,-.35)
    for x in (-62,8,129):pin(x,-21,15)
    B((54,34,7),(101,0,-64),blue,1.5)
    pin(79,-46,15,3.6)
    B((6,15,19),(73,0,-59),blue,1,.18)
    B((9,22,6),(70,0,-69),black,1)
    for s in S:B((38,2,3),(102,15*s,-39),blue,.5)
    C(9,213,(247,0,0),black)
    if mp:
        stock(286,poly,4)
        B((97,39,13),(-210,0,2),rubber,4)
        for x in (-103,-112):B((3,39,31),(x,0,-12),blue,1)
        B((40,12,5),(295,0,11),blue,1)
        B((32,42,43),(-87,0,-2),black,4);pin(-82,-10,21)
        C(9,213,(180,0,17),blue);T(11,8,14,(278,0,17),black)
        P([(146,6),(306,6),(308,-25),(289,-33),(165,-42),(147,-36)],45,poly,6,0,4)
        for j in range(8):B((4,46,24),(165+18*j,0,-14),poly,1,.14)
        T(17,8,18,(314,0,0),black)
        sights(-47,314,44,19,12,True)
        T(10,6,7,(-56,0,44),black)
        B((38,27,7),(-47,0,21),black,1.3)
        pin(-46,26,11,4)
        T(12,5,32,(357,0,0),blue)
        for i in (335,340,347):T(12.6,8,3,(i,0,0),steel)
    else:
        C(23,26,(-92,0,0),black)
        for s in S:
            line([(-78,s*18,-21),(-117,s*22,-26),(-240,s*22,-29),(-265,s*22,-39)],4,steel)
            C(10,9,(-81,18*s,-22),blue,'Y')
        B((14,46,97),(-264,0,-28),black,5)
        B((9,44,92),(-272,0,-28),rubber,3)
        for j in range(8):B((3,40,3),(-276,0,9-j*10),poly,.7)
        for j in range(3):T(23.6,22,2,(-98+j*6,0,0),blue)
        C(13,4,(-106,0,0),blue);T(7,4,3,(-108,0,0),black)
        B((32,21,4),(-60,0,20),blue,1)
        for s in S:B((12,2,16),(298,s*8,33),black,.6)
        for i in range(5):B((3,40,13),(172+i*18,0,-25),wood,.8)
        perforated(150,301,19,6,6,6,blue)
        for x in (150,298):T(22,10,12,(x,0,0),black)
        P([(158,-14),(277,-15),(266,-33),(250,-38),(175,-40),(157,-30)],38,wood,4)
        sights(-61,298,39,20,18)
        T(11,5,18,(337,0,0),blue)
def compactmag(mp):
    magcurve(101,-47,38,173,52 if mp else 3,black,coat)

def toprail(start,end,z):
    B((end-start,16,6),((start+end)/2,0,z),blue,1)
    for i in range((end-start)//11):B((6,22,5),(start+6+i*11,0,z+4),black,1,0,1)
def slidingstock(length):
    C(15,166,(-123,0,0),blue)
    T(19,12,12,(-60,0,0),black)
    a=-length
    sk=P([(a,14),(-100,14),(-93,-17),(-137,-37),(a+20,-91),(a,-92)],35,poly,4)
    k.cut(sk,P([(a+20,-27),(-150,-27),(a+20,-68)],48,None,2))
    B((14,38,106),(a-5,0,-38),rubber,3)
    B((90,37,8),(-157,0,11),poly,2)
    B((39,15,7),(-132,0,-33),black,1,-.32)
    pin(-126,-9,18)
    for i in range(4):B((3,38,18),(a+9+i*7,0,-9),poly,.75,.23)
def optic():
    B((75,32,11),(32,0,31),black,2)
    B((57,36,14),(32,0,39),blue,3)
    T(21,16,57,(31,0,60),black,'X',40,.7)
    for x in (6,54):T(22,16,6,(x,0,60),blue)
    for s in S:C(6,8,(23,s*20,60),blue,'Y')
    C(8,9,(32,0,82),black,'Z')
    C(8.6,3,(32,0,85),blue,'Z',12)
    B((8,2,1),(32,0,87),steel,.3)
    for s in S:C(4,3,(23,s*24,60),steel,'Y',12,.15)
    for x in (9,54):pin(x,33,16)
    # Open aperture for the game sight. The inner lip is warm anodized metal.
    T(16.3,15,2,(8,0,60),brass)
def supportbox():
    B((102,105,123),(114,20,-117),olive,7)
    B((109,111,12),(114,20,-62),black,2)
    B((104,107,9),(114,20,-175),blue,2)
    for s in S:
        for j in range(4):B((7,4,85),(82+j*21,20+52*s,-116),olive,1)
    B((104,108,6),(114,20,-157),olive,1)
    B((80,22,11),(114,67,-56),blue,2)
    for x in (79,145):B((12,7,26),(x,75,-73),black,1)
    for j in range(9):
        t=j/8;y=18+57*sin(t*pi/2);z=1-54*t*t
        L([(76,0),(76,4.6),(78,4.6),(79,4),(80,4.6),(112,4.5),(116,3),(120,3)],brass,y,z,12)
        L([(119,2.9),(125,2.6),(133,0)],copper,y,z,12)
        C(5.4,11,(92,y,z),black,'X',12,0)
def carbine(t):
    lmg=t==4;modern=t==3
    if lmg:stock(259,olive)
    else:slidingstock(216)
    receiver(167 if lmg else 147)
    end={2:501,3:557,4:712}[t];front={2:352,3:411,4:486}[t]
    C(11 if lmg else 9,end-169,((end+121)/2,0,0),blue)
    if lmg:
        B((204,48,22),(62,0,18),olive,3)
        B((134,39,6),(69,0,29),blue,1)
        for j in range(5):B((6,41,5),(25+j*21,0,32),black,.8)
        B((84,60,9),(108,10,8),black,1);pin(151,18,25,5)
        C(14,364,(347,0,-26),black)
        P([(170,8),(407,8),(414,-29),(382,-48),(179,-48)],54,olive,5)
        for i in range(10):B((7,56,32),(191+i*21,0,-19),poly,1,.2)
        for s in S:
            line([(471,s*14,-6),(459,s*36,-37),(237,s*39,-58)],5,black)
            B((34,18,9),(230,s*39,-59),blue,1)
        for j in range(8):T(17,10,5,(535+j*12,0,0),black,'X',16,0)
    else:
        m=olive if modern else poly
        hg=T(26,17,front-156,((front+144)/2,0,0),m,'X',12,.45)
        k.cut(hg,*[B((25,68,9),(177+i*37,0,4),None,2) for i in range(6 if modern else 5)])
        for x in (150,front-9):T(27,10,10,(x,0,0),black,'X',16)
    if not lmg:
        T(19,12,7,(-75,0,0),steel,'X',12)
        for s in S:
            B((39,3,8),(105,16*s,-34),black,.8)
            B((9,3,10),(97,17*s,-34),blue,.8)
    if not modern:
        B((29,27,6),(-29,0,31 if lmg else 25),black,1)
        pin(-29,40,11,4)
    if lmg:
        B((26,48,9),(-12,0,30),black,1)
        B((121,38,9),(-175,0,8),poly,2)
        for x in (-19,138):pin(x,19,24,4)
    if modern:
        toprail(-49,front-9,26);optic()
    else:
        if not lmg:toprail(-48,144,20)
        sights(-29,front,60,30 if lmg else 25,17,True)
        B((24,23,24),(front,0,9),black,3)
    muzzle(end)
def pump():
    L([(206,13),(207,20),(220,24)]+[(225+j*6,24-2*(j%2)) for j in range(20)]+[(351,23),(360,20),(360,13)],wood,0,-26,28)
    for i in range(3):T(22,18,2,(215+i*6,0,-26),blue,'X',24,0)
    for s in S:B((135,4,8),(162,14*s,-23),steel,1)
def slugmag():
    # Removable twin slug carrier underneath the loading port.
    B((78,38,8),(100,0,-58),blue,2)
    for x in (72,132):B((10,41,14),(x,0,-56),black,2)
    for s in S:
        L([(66,0),(66,11),(68,11),(69,10),(82,10),(82,0)],brass,11*s,-71,16)
        L([(81,9.8),(129,9.8),(132,8),(132,0)],red,11*s,-71,16)
        T(12,9,9,(107,11*s,-71),black,'X',16)
def drum():
    B((81,34,62),(109,0,-77),black,3)
    C(90,88,(110,0,-153),poly,'X',40,2)
    for x in (68,152):
        T(92,84,9,(x,0,-153),blue)
        C(29,13,(x,0,-153),blue)
        C(14,16,(x,0,-153),steel,'X',12)
        for j in range(12):
            a=j*tau/12
            B((6,7,51),(x,55*sin(a),-153+55*cos(a)),black,1).rotation_euler.x=-a
    T(91,88,7,(125,0,-153),red)
    for x in (77,143):T(91,88,3,(x,0,-153),blue,'X',20,0)
def shotgun(t):
    auto=t==4;semi=t==3
    if auto:slidingstock(223)
    else:stock(328,olive if semi else wood,7)
    receiver(156,black if semi else blue)
    if not auto:
        B((25,26,4),(-27,0,18),black,1)
        pin(-26,23,10,2)
        for j in range(4):T(15.6,14,2,(558+5*j,0,-26),black,'X',20,.2)
        B((14,40,38),(-55,0,-12),black,2)
        B((105,39,9),(-191,0,1),poly if semi else wood,3)
        B((85,10,2),(55,0,17),black,1)
        for i in range(10):B((3,9,1),(20+7*i,0,18),blue,.25)
    end={2:650,3:704,4:670}[t]
    L([(148,0),(148,15),(189,15),(215,12.8),(end-10,12.4),(end-9,13),(end,13),(end,9.5),(end-35,9.5),(end-35,0)],black)
    if auto:
        toprail(-48,394,25);optic()
        perforated(160,397,24,6,7,7,blue)
        B((207,47,29),(273,0,-21),poly,5)
        T(21,12,81,(end-44,0,0),blue)
        for i in range(5):T(23,19,5,(end-71+i*14,0,0),black)
    else:
        C(13,417,(359,0,-26),blue);C(15,30,(564,0,-26),black)
        B((15,25,45),(524,0,-12),blue,2)
        sights(-26,end-30,35,17,12)
        if semi:
            P([(155,0),(395,0),(438,-16),(419,-37),(380,-43),(158,-45)],46,poly,5)
            for j in range(14):B((4,47,24),(185+j*15,0,-21),olive,1,.3)
            B((517,9,4),(429,0,15),blue,1)
        else:
            perforated(162,411,17.5,6,8,5,blue)
            B((66,6,14),(75,12,1),steel,1)

def build(name):
    right=rawglove();materials()
    auto=name=='H9_2'
    if name.startswith('H9_') and name[-1] in '12':
        if auto:glove(k.dup(right),120,-84,True,True)
        glove(right,-4,-66);pistol(auto)
        slidefn,magfn=lambda:pistol_slide(auto),lambda:pistol_mag(auto)
        frame=(42,0,-28),88
    elif name.startswith('H9_'):
        mp=name=='H9_4'
        glove(k.dup(right),226,-32 if mp else -36,True);glove(right,-5,-82)
        compact(mp);slidefn,magfn=lambda:bolt(72),lambda:compactmag(mp)
        frame=(60,0,-12),153
    elif name[-1]!='1':
        t=int(name[-1]);slug=name.startswith('H12')
        glove(k.dup(right),286 if slug or t==4 else 242,(-33 if t!=4 else -30) if slug else (-31 if t==4 else -18),True,wide=True)
        glove(right,-5,-80)
        if slug:
            shotgun(t);slidefn=pump if t==2 else bolt;magfn=drum if t==4 else slugmag
        else:
            carbine(t);slidefn=bolt;magfn=supportbox if t==4 else lambda:magcurve(104,-39,63,172,32,blue,olive)
        frame=(65,0,-15),154
    else:
        twinbar=name=='H12_1'
        glove(k.dup(right),239 if twinbar else 287,-32 if twinbar else -9,True)
        glove(right,-5,-80)
        if twinbar:
            twin();slidefn,magfn=doubles,shellpair
        else:
            early();slidefn,magfn=bolt,lambda:magcurve(104,-37,62,145,16,black,olive)
        frame=(68,0,-16),140
    body=pack(name,[o for o in bpy.data.objects if not o.get('cutter')])
    slide=finish_group(name+'_Slide',slidefn)
    mag=finish_group(name+'_Mag',magfn)
    objs=[body,slide,mag]
    from mathutils.bvhtree import BVHTree
    height={'H9_1':20,'H9_2':20,'H9_3':39,'H9_4':44,'H556_1':65,'H12_1':27,'H12_2':35,'H12_3':35}.get(name,60)
    for o in objs:
        tree=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
        print('SIGHT',o.name,tree.ray_cast(v((-450,0,height+.05)),V((1,0,0)))[0],flush=True)
    deliver(objs,name,60000)
    proof(objs,name,*frame)
    print('DONE',name,flush=True)
if __name__=='__main__':
    for name in sys.argv[sys.argv.index('--')+1:]:
        if name.startswith('H'):build(name)

