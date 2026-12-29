"""Intake. +X discharge. Gate translates -X from zero. MotorWeight rotates
on X at (0.235,-1.09,1.754). Run with -- --final to bake and export.
Common factory helpers live here so the other machines use the same hardware.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wckit import *
from math import pi, sin, cos, sqrt, atan2, radians
import wckit as kit
S=(-1,1)
final='--final' in sys.argv
def init():
    reset()
    global iron,steel,dark,paint,yellow,rubber,oxide,zinc,red,cream
    iron=mat('Cast iron','#414347',.55,.57,wear='#ae9b81',wear_amt=.65,dirt_amt=.72,edge=.008,patina=.48)
    steel=lib('steel',.002)
    dark=lib('gunmetal',.003)
    paint=mat('Mill primer','#747675',.59,.35,wear='#784527',wear_rough=.76,wear_metal=.24,wear_amt=.92,dirt_amt=.74,var=.19,patina=.53,streaks=.81,edge=.012,bump=.26)
    yellow=mat('Ochre','#d99724',.58,.12,wear='#594334',wear_amt=1,dirt_amt=.6,edge=.008,patina=.4,streaks=.5)
    rubber=lib('rubber')
    oxide=lib('rust')
    zinc=lib('grey',.006)
    red=lib('shellred')
    cream=mat('Bone','#dbd1a9',wear_amt=.8,edge=.002)
    for m,strength in [(paint,.58),(iron,.615),(yellow,.56),(zinc,.625)]:
        weather(m,strength)
def weather(m,threshold):
    """Coarse paint loss with an iron-oxide perimeter, also sent to BC bake."""
    nt=m.node_tree
    def node(n):return nt.nodes.new('ShaderNode'+n)
    noise=node('TexNoise');noise.inputs['Scale'].default_value=9;noise.inputs['Detail'].default_value=9
    noise.inputs['Roughness'].default_value=.74
    nt.links.new(node('TexCoord').outputs['Object'],noise.inputs['Vector'])
    q=node('ValToRGB');nt.links.new(noise.outputs[0],q.inputs[0])
    a,b=q.color_ramp.elements;a.position=threshold;b.position=threshold+.036
    x=node('MixRGB');nt.links.new(q.outputs[0],x.inputs[0])
    bc=nt.nodes['BC'];nt.links.new(bc.inputs[0].links[0].from_socket,x.inputs[1])
    c=node('ValToRGB');nt.links.new(noise.outputs[0],c.inputs[0])
    l,r=c.color_ramp.elements;l.color=kit._hex('#955029');r.color=kit._hex('#382f29')
    l.position=threshold+.01;r.position=threshold+.088
    nt.links.new(c.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],bc.inputs[0])
    nt.links.new(x.outputs[0],next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'])
def B(size,loc,m,b=.003,rot=(0,0,0),seg=1):
    return box(size,loc,m,b,seg,rot)
def C(r,h,p,m,ax='Z',n=16,b=.001):
    return cyl(r,h,p,m,ax,n,b)
def beam(a,b,w,m,d=None,e=.003):
    a,b=Vector(a),Vector(b)
    o=B((w,d or w,(b-a).length),(a+b)/2,m,e)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return o
def pin(p,ax='Z',s=1,r=.016,m=None,washer=True):
    v=Vector({'X':(s,0,0),'Y':(0,s,0),'Z':(0,0,s)}[ax])
    if washer:C(r*1.42,r*.24,Vector(p)+v*r*.11,dark,ax,12,0)
    return C(r,r*.78,Vector(p)+v*r*.52,m or steel,ax,6,0)
def mesh(v,f,m,b=0):
    me=bpy.data.meshes.new('sheet');me.from_pydata(v,[],f);me.update()
    bm=bmesh.new();bm.from_mesh(me);bpy.data.meshes.remove(me)
    o=kit._obj('fold',kit._mesh(bm,'fold'),m);kit._bevel(o,b,1)
    return o
def shell(rings,m,b=.002,closed=True):
    n=len(rings[0])
    f=[(k*n+i,k*n+(i+1)%n,j*n+(i+1)%n,j*n+i) for k in range(len(rings)-int(not closed)) for j in [(k+1)%len(rings)] for i in range(n)]
    return mesh(sum(rings,[]),f,m,b)
def rect(x,y,z,dx=0,dy=0):
    return [(dx+a*x,dy+b*y,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def collar(x,y,z,h,t,m,dx=0,dy=0):
    return shell([rect(x-i,y-i,z+j,dx,dy) for i,j in [(0,0),(0,h),(t,h),(t,0)]],m)
def parts():
    return [o for o in bpy.context.scene.objects if o.type=='MESH' and not o.get('cutter') and not o.get('done') and not o.get('studio')]
def pack(name,group=None,pivot=(0,0,0)):
    o=finish(name,group or parts());o['done']=1
    o.data.transform(Matrix.Translation(-Vector(pivot)));o.location=pivot
    # Bake and FBX use the same triangulation for tangent-space normals.
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bm.to_mesh(o.data);bm.free();o.data.update()
    return o
def output(objs,name,full,close,hero=(),res=(1500,1150)):
    def shoot(baked=False):
        for suffix,kwargs in [('_baked',full)] if baked else [('',full),('_close',close)]:
            render(objs,name+suffix+'.jpg',res=res if final else (760,584),samples=32 if final else 5,**kwargs)
    shoot()
    if final:
        for a in objs:
            p=a.location.copy()
            bake(a,4096 if a.name in hero else 2048,4)
            a.location=(0,0,0);export(a);a.location=p
            print('BAKED',a.name,flush=True)
        shoot(True)
    print('DONE',name,flush=True)
def hopper():
    init()
    # The top liner folds over a four-sided rolled angle. Hollow down to the slide.
    shell([rect(x,y,z) for x,y,z in [(.38,.34,1.32),(1.46,1.32,2.48),(1.46,1.32,2.86),(1.43,1.29,2.86),(1.43,1.29,2.494),(.35,.31,1.32)]],paint,.006)
    collar(1.51,1.37,2.81,.09,.09,iron)
    collar(1.49,1.35,2.45,.075,.056,iron)
    collar(1.48,1.34,2.773,.034,.032,oxide)
    collar(.45,.41,1.303,.06,.1,iron)
    for s in S:
        for x in [-1.39,-.91,-.46,0,.46,.91,1.39]:
            for z,y in [(2.489,1.35),(2.851,1.37)]:pin((x,s*y,z),'Y',s,.019)
        for y in [-1.24,-.8,-.4,0,.4,.8,1.24]:
            for z,x in [(2.489,1.49),(2.851,1.51)]:pin((s*x,y,z),'X',s,.019)
        for t in S:
            beam((s*.4,t*.367,1.34),(s*1.483,t*1.347,2.49),.064,iron)
            beam((s*.214,t*.39,1.34),(s*.81,t*1.361,2.49),.061,zinc,.08)
            beam((s*.431,t*.21,1.34),(s*1.505,t*.78,2.49),.061,zinc,.08)
            x,y=.975*s,.904*t
            B((.16,.16,1.79),(x,y,.975),iron,.009)
            B((.32,.32,.052),(x,y,.026),iron,.006)
            B((.2,.2,.205),(x,y,.146),paint,.006)
            B((.204,.204,.066),(x,y,.155),yellow)
            for u in S:
                for v in S:pin((x+u*.117,y+v*.117,.052),r=.018)
            B((.21,.21,.19),(x,y,1.828),paint)
            for z in [1.8,1.89,.43]:
                pin((x,t*(1.009 if z>1 else .984),z),'Y',t,.023)
                pin((s*(1.08 if z>1 else 1.055),y,z),'X',s,.023)
            beam((x,y,1.7),(1.466*s,1.326*t,2.48),.087,iron)
            beam((x,y,.41),(.06*-s,y,1.58),.074,zinc)
            if s<0: beam((x,t*.88,.34),(x,-t*.88,1.56),.071,iron)
        for z in [.385,1.62]:
            B((1.96,.105,.12),(0,s*.904,z),iron)
        B((.1,1.81,.12),(s*.975,0,1.62),iron)
        B((.105,.13,.26),(s*.98,-.97,1.63),zinc)
        # Cheek plates on the open delivery trough
        poly([(-.39,1.27),(.39,1.27),(1.46,.982),(1.46,.782),(.23,1.033),(-.39,1.04)],.035,paint,loc=(0,s*.32,0))
        beam((.39,s*.32,1.27),(1.46,s*.32,.982),.04,iron)
        beam((.22,s*.32,1.054),(1.46,s*.32,.803),.053,iron)
        for x in [.42,.72,1.02,1.36]:pin((x,s*.338,1.12-.208*(x-.42)),'Y',s)
        B((1.53,.085,.09),(-.315,s*.368,1.268),dark)
    B((.65,.64,.043),(-.072,0,1.06),iron)
    B((.035,.64,.245),(-.362,0,1.15),iron)
    B((1.261,.64,.032),(.85,0,.931),zinc,.003,(0,.202,0))
    gate=[B((.8,.696,.032),(0,0,1.277),steel),B((.06,.74,.085),(.398,0,1.274),yellow)]
    for y in [-.26,0,.26]:gate.append(pin((.428,y,1.274),'X',1,.018,washer=False))
    gate=pack('Hopper_Gate',gate)
    for s in S:

        for y in [-.94,-.5,0,.5,.94]:
            pin((s*1.43,y,2.632),'X',-s,.019,iron)
        for x in [-1.17,-.76,-.36,0,.36,.76,1.17]:
            pin((x,s*1.29,2.632),'Y',-s,.019,iron)
        for t in S:
            # Triangular stiffener takes load at the column cap
            x=s*.975
            poly([(x,1.015),(x,1.476),(x-s*.34,1.476)],.026,iron,loc=(0,t*.95,.1),bevel=.004,seg=1)
            for i in range(2):pin((x-s*(.064+i*.1),t*.963,1.44+i*.07),'Y',t,.019)
    # Ladder on the rear column, welded standoffs.
    for y in [-.69,-.245]:
        B((.054,.042,2.53),(-1.578,y,1.64),iron)
        for z in [.43,1.6,2.69]:beam((-1.58,y,z),(-.98 if z<2 else -1.46,y,z),.046,iron)
    for y in [-.69,-.245]:
        pipe([(-1.578,y,2.786),(-1.578,y,3.03),(-1.54,y,3.086),(-1.472,y,3.07),(-1.472,y,2.87)],.022,yellow)
    B((.1,1.82,.102),(-.975,0,.414),iron)
    for i in range(9):C(.022,.5,(-1.58,-.468,.432+i*.288),yellow,'Y')
    # Inspection door and twin over-centre latches
    B((.826,.04,.318),(-.44,-1.34,2.652),dark,.014,seg=2)
    B((.78,.035,.282),(-.44,-1.371,2.652),zinc,.013,seg=2)
    for x in [-.73,-.15]:
        C(.025,.118,(x,-1.39,2.777),steel,'X')
        B((.067,.045,.11),(x,-1.401,2.559),iron)
        pin((x,-1.424,2.57),'Y',-1)
    pipe([(-.54,-1.383,2.65),(-.52,-1.46,2.65),(-.36,-1.46,2.65),(-.34,-1.383,2.65)],.014,steel)
    for i in range(10):
        y=-1.2+i*.24
        poly([(y,2.53),(y+.122,2.53),(y+.221,2.77),(y+.099,2.77)],.005,yellow,'YZ',(1.463,0,0),.001,1)
    rng=random.Random(47)
    for i in range(220):
        z=rng.choice([2.525,2.77])+rng.gauss(0,.024)
        y=rng.uniform(-1.22,1.245)
        if 2.531<z<2.77:
            w=rng.uniform(.002,.018)
            poly([(-w,0),(-w*.3,w*.25),(0,w),(.32*w,w*.46),(w,0),(0,-w*.6)],.001,rng.choice([oxide,iron,paint]),'YZ',(1.466,y,z),0)
    # Foot-mounted vibrator, finned stator, bearing caps and eccentric.
    B((.74,.36,.07),(0,-1.023,1.584),iron)
    for x in [-.185,.185]:
        B((.087,.275,.09),(x,-1.09,1.648),paint)
        for y in [-1.18,-1.01]:pin((x,y,1.692))
    C(.128,.39,(0,-1.09,1.754),iron,'X',40)
    for i in range(18):
        a=i*pi/9
        B((.34,.014,.036),(0,-1.09-.137*sin(a),1.754+.137*cos(a)),zinc,.002,(a,0,0))
    for s in S:
        C(.149,.034,(s*.195,-1.09,1.754),yellow,'X',36)
        C(.115,.041,(s*.23,-1.09,1.754),iron,'X',32)
        for i in range(6):pin((s*.251,-1.09+.09*cos(i*pi/3),1.754+.09*sin(i*pi/3)),'X',s,.011)
    C(.119,.102,(-.29,-1.09,1.754),yellow,'X',36,.009)
    for x in [-.304,.302]:
        B((.082,.292,.027),(x,-1.044,1.61),iron)
        for y in [-1.18,-.945]:pin((x,y,1.623),r=.015)
    B((.094,.002,.06),(-.08,-1.316,1.757),dark,.0005)
    for i in range(5):
        B((.072 if i%2 else .049,.001,.006 if i==0 else .002),(-.083,-1.318,1.776-i*.009),cream,0)
    for i in range(11):
        a=i*2*pi/11
        C(.009,.003,(-.342,-1.09+.084*cos(a),1.754+.084*sin(a)),dark,'X',10,0)
    weight=pack('Hopper_MotorWeight',[C(.048,.104,(.281,-1.09,1.754),steel,'X',24),C(.082,.057,(.289,-1.09,1.717),yellow,'X',32),C(.027,.024,(.344,-1.09,1.754),dark,'X',6)],(.235,-1.09,1.754))
    B((.145,.105,.118),(-.08,-1.251,1.757),iron,.009)
    B((.16,.016,.128),(-.08,-1.306,1.757),zinc,.004)
    for x in [-.14,-.02]:
        for z in [1.712,1.802]:pin((x,-1.314,z),'Y',-1,.006)
    for r,z,m in [(.031,1.695,steel),(.024,1.677,dark),(.029,1.659,steel),(.022,1.64,rubber)]:
        C(r,.02,(-.112,-1.26,z),m,'Z',8)

    pipe([(-.11,-1.26,1.724),(-.2,-1.26,1.45),(-.75,-1.06,1.305),(-.97,-1.022,1.11),(-.97,-1.022,.298)],.019,rubber)
    for z in [.56,1.02]:B((.085,.066,.033),(-.97,-1.012,z),steel)
    body=pack('Hopper')
    output([body,gate,weight],'hopper',dict(yaw=-34,pitch=22,fill=1.014),dict(yaw=-30,pitch=8,focus=(.13,-1,1.73),focus_radius=.54),['Hopper'])
if __name__=='__main__':hopper()




# Render reviews (full view and detail)
# 1. Posts breached liner, stripe edges looked fresh, and conduit lacked glands. Shortened columns, chipped bands and fitted the motor cable.
# 2. Ribs printed through, motor looked generic, and the gussets were missing. Moved ribs, added a plate and vent details, and braced the columns.
# 3. Flat finish, hidden ladder and limited eccentric clearance. Added oxide breakup and handholds, and moved mounting bolts.
