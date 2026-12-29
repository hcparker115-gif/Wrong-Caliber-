"""1 m modules, ground-centred. Blender -Y becomes Unreal +Y. UV U 0..1
in travel direction. Gate reuses BeltTile_Surface. Arm Z hinge at (-.30,.38,.48),
lamp at tile origin. Split disk rotates about (0,0,.45). Run -- --all --final.
"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hopper import *
import hopper as h
from hopper2 import deliver
from belt import tread

def build(kind):
    h.init()
    from hopper import dark,iron,paint,steel,zinc,cream,yellow,rubber,oxide
    turn=kind=='Turn'
    gate=kind=='Gate'
    split=kind=='Split'
    name='Belt'+kind
    amber=lib('hazard',.002,2)
    def angle(t):return -pi*t/2 if turn else 0
    def point(t,w,z):
        a=angle(t)
        if turn:return Vector((-.5-(.5+w)*sin(a),-.5+(.5+w)*cos(a),z))
        return Vector((t-.5,w,z))
    def rail(w,d,z,H,m,i=0,j=1,b=.001):
        n=max(2,round(20*(j-i))) if turn else 1
        rings=[[point(i+(j-i)*k/n,w+x*d/2,z+y*H/2) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in range(n+1)]
        faces=[(4*k+l,4*k+(l+1)%4,4*k+4+(l+1)%4,4*k+4+l) for k in range(n) for l in range(4)]
        mesh(sum(rings,[]),faces+[(0,1,2,3),tuple(range(4*n,4*n+4))],m,b)
    def rod(t,w,z,r,d,m,n=12):
        o=C(r,d,point(t,w,z),m,'Y',n,0)
        o.rotation_euler.z=angle(t)
    def slab(t,w,z,l,d,H,m,b=.002):
        B((l,d,H),point(t,w,z),m,b,(0,0,angle(t)))
    def hub(t,s,z,w=.399):
        rod(t,w*s,z,.025,.014,dark)
        rod(t,(w+.011)*s,z,.016,.014,steel,6)
    for s in S:
        rail(s*.369,.035,.341,.168,iron)
        rail(s*.373,.049,.269,.019,zinc)
        # Leave the side exit clear at the turntable and diverter.
        spans=[(0,.11),(.89,1)] if split or gate else [(0,1)]
        for i,j in spans:
            rail(s*.369,.035,.453,.061,iron,i,j)
            rail(s*.375,.054,.49,.016,zinc,i,j)
        if gate:
            C(.039,.046,(-.30,s*.38,.436),zinc,'Z',16,0)
        for i in [.08,.70]:
            rail(s*.391,.009,.401,.034,amber,i,i+.22)
        for t in ([.5] if turn and s<0 else [.13,.5,.87]):
            rod(t,s*.388,.337,.044,.021,paint,16)
            hub(t,s,.337)
        for t in ([.5] if turn and s<0 else [.22,.78]):
            slab(t,s*.36,.151,.075,.074,.26,iron)
            slab(t,s*.36,.014,.132,.12,.028,dark)
            slab(t,s*.36,.062,.089,.088,.069,amber)
            slab(t,s*.375,.255,.098,.049,.121,zinc)
            hub(t,s,.26)
            for u in S:
                p=point(t,s*.36,.029)+Vector((cos(angle(t)),sin(angle(t)),0))*.052*u
                pin(p,r=.008,washer=False)
    for t in [.22,.78]:
        rod(t,0,.182,.023,.741,zinc)
        rod(t,0,.38,.045,.709,steel,16)
    rail(0,.703,.428,.024 if split else .023,rubber,b=0)
    rail(0,.68,.242,.014,rubber,.1,.9,0)
    if gate:
        for s in S:
            B((.131,.068,.357),(-.412,s*.38,.627),iron,.008)
            B((.15,.077,.105),(-.412,s*.38,.427),zinc)
            B((.147,.075,.076),(-.412,s*.38,.766),amber)
            for z in [.393,.457,.772]:pin((-.412,s*.410,z),'Y',s,.01,washer=False)
        B((.151,.836,.065),(-.412,0,.783),iron,.008)
        B((.171,.308,.123),(-.412,0,.867),paint,.012,seg=2)
        B((.175,.333,.021),(-.412,0,.932),zinc,.004)
        B((.101,.217,.034),(-.412,0,.739),rubber)
        for s in S:
            for y in [-.124,.124]:pin((-.412+.067*s,y,.942),r=.008,washer=False)
        C(.062,.057,(-.313,-.066,.865),dark,'X',20,0)
        C(.052,.021,(-.289,-.066,.865),amber,'X',20,0)
    if split:
        C(.31,.092,(0,0,.379),iron,'Z',32,0)
        C(.335,.016,(0,0,.444),dark,'Z',40,0)
    # Review 1. Diagonals under the drum, fixings on reflectors, instrument
    # detail on the arch. One bearing fits the tight inside of the bend.
    for s in S:
        for t in ([.5] if turn and s<0 else [.22,.78]):
            beam(point(t,s*.36,.108),point(t,s*.185,.18),.029,iron,e=.001)
        for t in [.19,.81]:
            rod(t,s*.401,.402,.009,.012,steel,6)
        if not (turn and s<0):
            for t in [.13,.87]:
                slab(t,s*.39,.337,.132,.008,.066,zinc)
                for dt in [-.052,.052]:rod(t+dt,s*.399,.338,.008,.012,dark,6)
    if gate:
        for i in range(5):
            B((.012,.114,.009),(-.461+.025*i,.068,.943),iron,.001)
        for s in S:
            B((.052,.067,.129),(-.332,s*.377,.718),zinc,.006,(0,-.45,0))
            B((.126,.06,.046),(-.41,s*.38,.499),amber)
            C(.028,.015,(-.335,s*.379,.654),steel,'X',12,0)
            C(.018,.018,(-.329,s*.379,.654),rubber,'X',12,0)
        for z in [.839,.861,.883]:
            B((.009,.097,.009),(-.323,.072,z),dark,.001)
    if split:
        for s in S:
            for t in S:
                B((.095,.068,.011),(.439*s,.312*t,.443),zinc)
                for x in [.411,.467]:pin((x*s,.312*t,.45),r=.009,washer=False)
    # Review 2. Tie the bend's inner stanchion to both return crossbars.
    # Mark rail joints at full 84 cm and carry the scanner wiring to the head.
    if turn:
        for t in [.22,.78]:beam(point(.5,-.36,.12),point(t,-.35,.183),.034,zinc)
    for s in S:
        for i in [0,.94]:
            rail(s*.402,.036,.292,.06,zinc,i,i+.06,b=.001)
        if not (turn and s<0):
            for t in [.034,.966]:rod(t,s*.415,.29,.012,.010,dark,6)
    if gate:
        pipe([(-.402,-.136,.831),(-.397,-.2,.886),(-.385,-.293,.877),
              (-.389,-.339,.801)],.009,rubber,8)
        for y in [-.32,-.232]:
            B((.025,.025,.022),(-.385,y,.806),steel)
        for s in S:pin((-.305,s*.377,.721),'X',1,.011,washer=False)
    # Review 3. Add proper glands, separate the reader from the arch,
    # and take the joint shoes all the way out to the 84 cm gauge.
    if gate:
        C(.022,.032,(-.401,-.161,.835),dark,'Y',8,0)
        C(.022,.025,(-.39,-.337,.822),dark,'Z',8,0)
        B((.126,.236,.012),(-.412,0,.75),amber)
        B((.068,.188,.012),(-.412,0,.719),lib('tipblue',.001))
    body=pack(name)
    objs=[body]
    if not split:
        n=28 if turn else 1
        top=mesh([point(i/n,w,.44) for i in range(n+1) for w in [-.35,.35]],
                 [(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],tread())
        top=pack(('BeltTile' if gate else name)+'_Surface',[top])
        uv=top.data.uv_layers.active.data
        for loop in top.data.loops:
            p=top.data.vertices[loop.vertex_index].co
            t=atan2(p.x+.5,p.y+.5)*2/pi if turn else p.x+.5
            w=sqrt((p.x+.5)**2+(p.y+.5)**2)-.5 if turn else p.y
            uv[loop.index].uv=(round(t,6),round(.5+w/.7,6))
        top.data.update()
        assert all(0<=k<=1 for l in uv for k in l.uv)
        assert all(p.normal.z>.999 for p in top.data.polygons)
        objs.append(top)
    if gate:
        pivot=(-.30,.38,.48)
        C(.039,.122,(-.30,.38,.514),dark,'Z',16,0)
        C(.029,.017,(-.30,.38,.579),steel,'Z',12,0)
        poly([(-.30,.46),(.236,.46),(.25,.483),(.25,.547),(-.30,.567)],.033,amber,'XZ',(0,.38,0),.006,1)
        B((.49,.013,.043),(-.01,.362,.49),rubber)
        for x in [-.225,.192]:pin((x,.35,.502),'Y',-1,.009,washer=False)
        objs.append(pack('BeltGate_Arm',pivot=pivot))
        white=mat('Tint substrate','#ffffff',.23,wear='#ffffff',wear_amt=0,dirt_amt=0,
                  patina=0,var=0,scratch=0,wear_metal=0,bump=0)
        lathe([(0,-.283),(.042,-.283),(.042,-.276),(.038,-.268),(.028,-.262),(0,-.260)],
              white,20,'X',(0,-.066,.865))
        objs.append(pack('BeltGate_Lens'))
    if split:
        C(.32,.019,(0,0,.46),zinc,'Z',48,0)
        C(.297,.007,(0,0,.47),rubber,'Z',48,0)
        for s in S:
            B((.413,.031,.021),(0,s*.212,.483),amber)
            for t in S:pin((t*.18,s*.212,.493),r=.0065,washer=False)
        for x in [-.14,0,.14]:
            poly([(-.062,-.121),(.012,0),(-.062,.121),(-.027,.121),(.049,0),(-.027,-.121)],
                 .003,cream,'XY',(x,0,.475),0)
        objs.append(pack('BeltSplit_Plate',pivot=(0,0,.45)))
    bpy.context.view_layer.update()
    for o in objs:
        for v in o.bound_box:
            p=Vector(v)+o.location
            assert -.50001<=p.x<=.50001 and -.50001<=p.y<=.50001 and -.00001<=p.z<=(.95001 if gate else .50001),(o.name,p)
            if not turn:assert abs(p.y)<=.42001,(o.name,p)
    deliver(objs,name,dict(yaw=-36 if not turn else -122,pitch=35,fill=1.01),
            dict(yaw=-39 if not turn else -140,pitch=20,
            focus=(-.27,.025,.723) if gate else point(.52,.31 if turn else -.28,.367),
            focus_radius=.303 if gate else .31),9000,
            [o.name for o in objs if not gate or not o.name.endswith('_Surface')])

if __name__=='__main__':
    for k in ['Tile','Turn','Gate','Split']:
        if '--all' in sys.argv or k in sys.argv:build(k)
