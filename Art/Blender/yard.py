"""Depot scenery. Blender 5.3 -b -P yard.py -- <asset names> [--final].
All pivots are ground mounts. Lens, glass and screen share the parent mount exactly.
The service faces look along +X except where the belt interfaces dictate otherwise.
"""
import sys,os,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wckit as w
from scenery_io import *
from math import sin,cos,pi
from mathutils import Euler
models={}
def asset(name,limit,angle,focus,rad):
    def register(fn):
        models[name]=(fn,limit,angle,focus,rad)
        return fn
    return register
def start():
    global parts,paint,frame,steel,black,rust,ochre,white,rubber,wood,olive,light,red,con,rnd
    w.reset();parts=[];rnd=random.Random(45)
    def mat(n,c,r=.56,m=.19,scale=2.6,edge=.005,amount=.78,oxide=.56,**kw):
        return w.mat(n,c,r,m,scale=scale,edge=edge,wear_amt=amount,rust=oxide,patina=.47,streaks=.86,dirt_amt=.75,scratch=.54,**kw)
    paint=mat('dove','#787b79',.6,.12,1.7,.009)
    frame=mat('mill grey','#393e41',.54,.48)
    steel=mat('galvanised','#92958f',.41,.86,4,.002,.43,.14,brushed=.32)
    black=mat('carbon','#191b1b',.63,.28,4,.002,.36,.12)
    rust=mat('oxide','#603922',.81,.12,3,.005,.55,.62,wear='#8a4a2c',bump=.48)
    ochre=mat('safety','#ce8e1a',.57,.08,3,.004,.82,.65)
    white=mat('ivory','#e0d7bc',.66,0,4,.002,.29,.06,wear_metal=0.)
    rubber=w.lib('rubber',.003,4)
    wood=mat('boards','#866444',.79,0,2,.004,.66,0,wear='#a98861',wear_metal=0.,brushed=.65,bump=.53,var=.29)
    olive=mat('army','#52573c',.61,.13)
    light=w.mat('lamp','#ffdf95',.21,.03,wear_amt=.04,dirt_amt=.21,patina=.1,edge=.002,scale=2)
    red=mat('red lead','#8c3825',.65,.1)
    con=w.lib('concrete',.013,2)
def add(o):parts.append(o);return o
def B(size,loc,m=None,b=0,rot=(0,0,0),seg=1,taper=None):return add(w.box(size,loc,m or frame,b,seg,rot,taper))
def C(r,h,loc,m=None,axis='Z',seg=12,b=0,r2=None):return add(w.cyl(r,h,loc,m or steel,axis,seg,b,r2))
def P(pts,d,loc,m=None,plane='XZ',b=0):return add(w.poly(pts,d,m or frame,plane,loc,b,1))
def rod(a,b,r,m=None,n=8,top=None):
    a,b=Vector(a),Vector(b);o=C(r,(a-b).length,(a+b)/2,m,'Z',n,0,top)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y');return o
def beam(a,b,width,m=None,depth=None,bev=0):
    a,b=Vector(a),Vector(b);o=B((width,depth or width,(b-a).length),(a+b)/2,m,bev)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y');return o
def line(pts,r,m=None,n=8):
    for a,b in zip(pts,pts[1:]):rod(a,b,r,m,n)
def bolt(loc,r=.014,axis='X',m=None):return C(r,r*.73,loc,m or steel,axis,6)
def label(text,size,loc,m=None,rot=(pi/2,0,pi/2)):
    c=bpy.data.curves.new('stencil','FONT');c.body=text;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.offset=.016*size;c.resolution_u=2
    o=bpy.data.objects.new('ink',c);bpy.context.collection.objects.link(o)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o)
    o=w._obj('stencil',me,m or white);o.location=loc;o.rotation_euler=rot;return add(o)
def split(name):
    import bmesh
    obj=w.finish(name,parts);parts.clear()
    if any(len(p.vertices)>4 for p in obj.data.polygons):
        bm=bmesh.new(); bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
        bm.to_mesh(obj.data); bm.free(); obj.data.update()
    return obj
def normalize_bark(a):
    # Bark relief varies rapidly within a texel. Renormalise Cycles' averaged
    # vectors, falling back to the unperturbed surface where directions cancel.
    import numpy as np
    nt=a.data.materials[0].node_tree
    img=next(t.image for t in nt.nodes if t.type=='TEX_IMAGE' and t.image.name.endswith('_Normal'))
    values=np.empty(len(img.pixels),np.float32)
    img.pixels.foreach_get(values)
    rgb=values.reshape(-1,4)[:,:3]
    v=rgb*2-1
    size=np.linalg.norm(v,axis=1)
    v[size<.18]=(0,0,1)
    v/=np.linalg.norm(v,axis=1)[:,None]
    rgb[:]=v*.5+.5
    img.pixels.foreach_set(values);img.update();img.save()
def run():
    selection=[k for k in models if k in sys.argv] or models
    for name in selection:
        start();fn,limit,angle,focus,rad=models[name]
        extra=fn() or [];a=split(name)
        objs=[a]+extra; total=sum(stats(o,limit) for o in objs)
        print('GROUP',name,total,limit,flush=True)
        if '--count' in sys.argv:continue
        assert total<=limit
        if FINAL:
            for o in objs:
                w.bake(o,2048,4)
                if name.startswith('DeadTree_'):normalize_bark(o)
                if o is not a:
                    nt=o.data.materials[0].node_tree
                    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
                    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
                    bs.inputs['Emission Strength'].default_value=1.45
                w.export(o);check(o,limit)
        show(objs,name,angle,focus,rad)
        for o in extra:
            a.hide_render=True
            show(o,o.name,angle,tuple(sum((Vector(p) for p in o.bound_box),Vector())/8),max(o.dimensions)*.27)
            a.hide_render=False



@asset('Container',25000,(-50,17),(3,-.34,1.13),.75)
def container():
    B((5.85,2.265,2.4),(-.02,0,1.305),paint,.012)
    for i in range(27):
        x=(i-13)*.206
        for s in (-1,1):
            P([(-.082,0),(-.048,s*.055),(.048,s*.055),(.082,0)],2.36,(x,1.13*s,1.32),paint,'XY',.004)
        B((.122,2.22,.042),(x,0,2.52),paint,.013)
    for s in (-1,1):
        for t in (-1,1):
            B((.158,.14,2.56),(s*2.91,t*1.135,1.295),paint,.013)
            for z in (.068,2.52):
                B((.19,.175,.136),(s*2.905,t*1.126,z),frame,.016)
                C(.042,.008,(s*2.999,t*1.126,z),black,'X')
                C(.042,.008,(s*2.905,t*1.214,z),black,'Y')
        for z in (.103,2.515):
            B((5.72,.129,.139),(0,s*1.14,z),frame,.006)
            B((.138,2.25,.139),(s*2.91,0,z),frame,.006)
        B((.05,1.045,2.26),(2.94,s*.531,1.303),black,.004)
        B((.044,1.014,2.221),(2.969,s*.531,1.303),paint,.007)
        for i in range(5):
            B((.036,.934,.218),(2.992,s*.531,.407+i*.442),paint,.012)
        for y in (.205,.865):
            C(.022,2.415,(3.046,y*s,1.296),steel,'Z',16,.002)
            for z in (.168,.59,1.49,2.066,2.438):
                B((.093,.086,.076),(3.025,y*s,z),frame,.007)
                C(.031,.087,(3.046,y*s,z),steel)
            B((.04,.31,.045),(3.089,(y+(.132 if y<.5 else -.132))*s,.94),steel,.007)
        for z in (.34,.98,1.65,2.26):
            B((.04,.21,.075),(3.019,s*1.04,z),frame,.006)
            C(.029,.12,(3.037,s*1.075,z),steel)
    for i in range(10):
        B((.042,.115,2.26),(-2.96,(i-4.5)*.208,1.29),paint,.013)
    for s in (-1,1):
        for x in (-2.49,2.49):
            B((.33,.047,.146),(x,s*1.194,2.26),frame,.008)
            for j in range(4):B((.26,.036,.016),(x,s*1.224,2.215+.029*j),steel,.002,(-s*.4,0,0))
        for x in (-1.025,1.025):
            B((.38,.016,.119),(x,s*1.21,.1),steel,.004)
            B((.32,.014,.092),(x,s*1.221,.1),black)
        for y in (.436,.627):
            B((.07,.073,.177),(3.05,y*s,.942),frame,.004)
            for z in (.884,1.):bolt((3.091,y*s,z),.016)
        for z in (.34,.98,1.65,2.26):
            for y in (.956,1.125):bolt((3.044,y*s,z),.018)
        B((.148,.018,.3),(-2.91,s*1.21,2.29),ochre,.004)
    B((.022,.382,.265),(3.021,.525,.409),frame,.004)
    label('GROSS',.076,(3.034,.525,.471))
    label('24 000',.079,(3.034,.525,.369))
    for s in (-1,1):
        B((.075,.037,2.22),(2.982,s*.035,1.305),frame,.003)
        for t in (-1,1):
            for z in (.16,2.43):B((.17,.03,.054),(2.87*t,1.2*s,z),rust,.004)
    label('WC  0317',.114,(3.014,-.533,2.17))







@asset('Shed',40000,(-61,16),(1.72,.12,2.068),1.46)
def shed():
    B((.028,2.25,1.13),(1.598,.84,2.08),light,.006)
    glass=split('Shed_Glass')
    B((3,5.6,2.99),(0,0,1.96),paint,.014)
    for s in (-1,1):
        for y in (-2.78,2.78):
            B((.17,.18,3.14),(1.48*s,y,1.95),frame,.012)
            B((.39,.36,.43),(1.29*s,y*.94,.215),con,.012)
        for i in range(33):
            y=(i-16)*.164
            P([(0,-.048),(.036*s,-.03),(.036*s,.03),(0,.048)],2.93,(s*1.499,y,1.96),paint,'XY',.003)
        for i in range(17):
            B((.073,.063,2.93),((i-8)*.165,s*2.801,1.96),paint,.012)
        for z in (.473,3.43):
            B((.16,5.68,.183),(s*1.484,0,z),frame,.006)
            B((2.95,.16,.183),(0,2.784*s,z),frame,.006)
    B((3.57,6,.156),(0,0,3.565),frame,.017,(0,-.036,0))
    for i in range(30): B((3.5,.044,.05),(0,(i-14.5)*.195,3.65),steel,.006,(0,-.036,0))
    for y in (-.32,.26,.84,1.42,2):B((.127,.062,1.27),(1.615,y,2.08),frame,.005)
    for z in (1.49,2.26,2.67):B((.132,2.38,.066),(1.615,.84,z),frame,.005)
    B((.33,2.54,.062),(1.653,.84,1.425),steel,.005)
    B((.16,1.188,2.253),(1.565,-1.64,1.64),frame,.012)
    B((.057,1.02,2.144),(1.658,-1.64,1.626),olive,.011)
    for z in (.89,1.48,2.25):B((.04,.82,.449),(1.691,-1.64,z),olive,.01)
    B((.082,.252,.037),(1.758,-1.37,1.54),steel,.006)
    for i in range(3):C(.026,.143,(1.722,-2.126,.832+i*.819),steel)
    B((.135,2.45,.569),(1.636,.825,3.071),frame,.014)
    label('DEPOT 9',.462,(1.709,.825,3.076))
    B((.97,1.52,.09),(2.027,-1.64,.467),frame,.009)
    for i in range(3):
        x=2.68+i*.304;z=.338-i*.136
        B((.307,1.362,.065),(x,-1.64,z),frame,.006)
        B((.03,1.36,.064),(x+.146,-1.64,z),ochre,.003)
    for s in (-1,1):
        y=-1.64+.691*s
        beam((2.26,y,.4),(3.41,y,.05),.075,frame,.133)
        for x,z in ((2.39,.45),(3.32,.072)):
            C(.036,z+1,(x,y,(z+1)/2),ochre)
        line([(1.53,y,1.45),(2.39,y,1.45),(3.32,y,1.072)],.037,ochre,12)
    # Lean-to door canopy, meter box and clipped conduit.
    B((.91,1.61,.074),(1.958,-1.646,2.91),frame,.012,(0,.119,0))
    for y in (-2.321,-.964):
        beam((1.56,y,2.42),(2.28,y,2.84),.048,steel)
        B((.87,.07,.084),(1.984,y,2.838),frame,.004,(0,.119,0))
    B((.224,.394,.547),(1.637,2.418,1.63),frame,.018)
    B((.038,.334,.487),(1.76,2.418,1.63),olive,.008)
    for i in range(6):B((.034,.242,.016),(1.785,2.418,1.464+i*.036),black)
    for y in (2.348,2.483):
        line([(1.667,y,1.39),(1.667,y,1.242),(1.578,y,1.121),(1.578,y,.36)],.022,steel)
    B((.997,.356,.661),(-.469,-2.915,2.181),frame,.028)
    for i in range(10):B((.844,.026,.047),(-.469,-3.101,1.944+i*.053),steel,.004)
    for i in range(9):B((.02,.24,.034),(.032,-2.913,1.94+i*.061),steel,.004)
    for x in (-1.324,1.328):
        line([(x,-2.954,3.532),(x,-2.954,.62),(x,-3.133,.391)],.046,steel,12)
        for z in (.75,2.75):B((.165,.176,.055),(x,-2.892,z),frame,.006)
    for y in (-.299,1.95):
        for z in (2.854,3.294):bolt((1.714,y,z),.023)
    for i in range(4):
        B((.036,2.222,.018),(1.619,.84,2.307+i*.087),olive,.002,(0,.31,0))
    for x in (-1.324,1.328):
        B((.18,.198,.124),(x,-2.941,3.437),frame,.012)
        B((.213,.412,.091),(x,-2.949,.174),con,.012)
    for y in (-2.331,-.949):
        C(.064,.025,(2.39,y,.015),steel)
        B((.125,.081,.229),(2.396,y,.27),frame,.009)
    label('09',.184,(1.715,-1.64,2.256))
    return [glass]






@asset('FencePanel',12000,(-66,14),(.009,-1.43,1.96),.59)
def fence():
    for s in (-1,1):
        y=s*1.924
        C(.055,2.44,(0,y,1.22),steel,'Z',16,.002)
        C(.073,.055,(0,y,2.424),frame,'Z',16,.004)
        B((.269,.151,.188),(0,y,.094),con,.009)
        for z in (.245,1.18,2.169):
            C(.068,.063,(0,y,z),frame)
            bolt((.073,y,z),.019)
        C(.021,2.003,(.066,y*.966,1.19),frame)
    for z in (.205,2.186):C(.035,3.845,(.041,0,z),frame,'Y',16)
    # Two slightly offset families of real wire, clipped against the tension bars
    for s in (-1,1):
        for i in range(-42,43):
            b=1.19+i*.106
            lo=max(-1.86,.214-b); hi=min(1.86,2.182-b)
            if hi-lo>.01: rod((.063+s*.004,s*lo,b+lo),(.063+s*.004,s*hi,b+hi),.0042,steel,5)
    for z in (2.276,2.381):
        C(.0055,3.843,(0,0,z),steel,'Y',6)
        for j in range(14):
            y=(j-6.5)*.257
            for s in (-1,1):
                rod((-.014,y-.028,z-s*.025),(.014,y+.028,z+s*.025),.004,frame,5)
    for s in (-1,1):
        for z in (.245,1.18,2.169):
            B((.037,.169,.037),(.06,s*1.865,z),steel,.003)
        for j in range(14):
            y=(j-6.5)*.269
            B((.085,.018,.072),(.045,y,1.195+s*.991),steel,.003)
    for s in (-1,1):
        B((.213,.143,.025),(0,s*1.924,.192),frame,.003)
        for x in (-.084,.084):bolt((x,s*1.924,.211),.016,'Z')
    B((.089,.181,.089),(-.014,-.994,2.18),frame,.006)
    for z in (.62,1.74):
        C(.018,3.79,(.043,0,z),frame,'Y',8)
    beam((-.042,-1.921,.241),(-.042,-.994,2.182),.056,frame)






@asset('LightMast',12000,(-63,12),(.05,0,8.43),.96)
def mast():
    def lamp(y):
        rot=Euler((0,.49,y*.21));o=Vector((.12,y,8.617))
        def panel(size,loc,m,b=.005):
            return B(size,o+rot.to_matrix()@Vector(loc),m,b,rot)
        return panel
    for y in (-.651,0,.651): lamp(y)((.028,.512,.329),(.127,0,0),light)
    lens=split('LightMast_Lens')
    B((.82,.82,.343),(0,0,.1715),con,.035,taper=(.83,.83))
    B((.52,.52,.052),(0,0,.369),frame,.009)
    C(.144,1.61,(0,0,1.173),frame,'Z',20,.003,.126)
    C(.123,6.54,(0,0,5.128),steel,'Z',20,.003,.069)
    for z,r in ((.477,.157),(1.893,.139),(4.444,.115),(8.115,.089)):C(r,.104,(0,0,z),frame,'Z',16,.003)
    for s in (-1,1):
        for t in (-1,1):bolt((.203*s,.203*t,.408),.033,'Z')
        beam((0,0,7.583),(0,s*.805,8.228),.061,steel)
    B((.139,2.054,.11),(0,0,8.248),frame,.01)
    for y in (-.651,0,.651):
        p=lamp(y)
        p((.25,.584,.412),(0,0,0),frame,.031)
        for s in (-1,1):
            beam((0,y+s*.296,8.245),(.098,y+s*.296,8.613),.041,steel)
            C(.043,.052,(.105,y+s*.307,8.617),steel,'Y')
            p((.072,.028,.402),(.134,s*.276,0),steel)
            p((.072,.549,.025),(.134,0,s*.188),steel)
        p((.216,.591,.03),(.184,0,.207),frame)
        for d in range(6):
            p((.059,.019,.301),(-.138,(d-2.5)*.081,0),black)
        for d in range(3):
            p((.012,.015,.367),(.169,(d-1)*.152,0),frame,.002)
        line([(-.037,y,8.61),(-.162,y,8.57),(-.224,y,8.305),(-.138,y,8.155),(-.08,0,8.192)],.015,rubber)
    B((.228,.32,.527),(.18,0,1.34),frame,.021)
    B((.026,.291,.489),(.311,0,1.34),olive,.008)
    B((.016,.17,.12),(.329,0,1.41),ochre)
    line([(.192,0,1.086),(.192,0,.83),(.074,0,.702)],.02,rubber)
    for z in (.626,.83): C(.149,.084,(0,0,z),ochre,'Z',16)
    line([(-.075,0,8.2),(-.083,0,4.45),(-.13,0,1.92),(-.142,0,1.45)],.014,black)
    for z in (2.2,3.91,5.6,7.3):
        C(.144-.008*z,.045,(0,0,z),frame,'Z',14)
    rod((-.11,.973,8.23),(-.11,.973,9),.016,steel,8,.005)
    B((.232,.057,.065),(-.038,.973,8.244),steel,.003)
    for y in (-.932,-.373,.373,.932):
        bolt((.077,y,8.257),.023)
    return [lens]






@asset('ReadyRack',12000,(-54,29),(.299,-.481,.671),.443)
def rack():
    B((.856,1.278,.051),(0,0,.429),frame,.008)
    for s in (-1,1):
        y=.648*s
        B((.93,.044,.524),(0,y,.692),olive,.012,(-.099*s,0,0))
        B((.985,.054,.046),(0,s*.673,.954),ochre,.009)
        B((.048,.306,.528),(-.445,s*.501,.692),olive,.004)
        B((.066,.344,.048),(-.445,s*.512,.951),frame,.005)
        for t in (-1,1):
            B((.077,.084,.878),(.414*t,.618*s,.465),frame,.007)
            B((.155,.148,.038),(.413*t,.618*s,.019),steel,.005)
            B((.112,.102,.089),(.414*t,.618*s,.097),ochre,.003)
        B((.81,.054,.065),(0,.613*s,.173),frame,.005)
        beam((-.374,.61*s,.181),(.367,.61*s,.406),.042,steel)
    B((.05,1.278,.544),(.442,0,.686),olive,.008)
    B((.071,1.353,.048),(.446,0,.953),frame,.007)
    B((.032,.863,.3),(.477,0,.716),frame,.006)
    B((.009,.815,.249),(.496,0,.716),paint,.004)
    B((.04,.717,.31),(-.444,0,.582),olive,.003)
    B((.247,.704,.035),(-.543,0,.7325),steel,.005)
    for s in (-1,1):
        P([(-.667,.717),(-.667,.818),(-.45,.946),(-.442,.708)],.026,(0,.35*s,0),frame,'XZ',.004)
        line([(-.176,s*.663,.821),(-.142,s*.695,.809),(.142,s*.695,.809),(.176,s*.663,.821)],.013,steel)
        for x in (-.184,.184):
            B((.065,.034,.103),(x,.671*s,.807),frame,.004)
            for z in (.775,.84):bolt((x,s*.692,z),.012,'Y')
        for x in (-.33,.33):
            B((.046,.043,.473),(x,s*.668,.69),frame,.004,(-.097*s,0,0))
        B((.066,1.277,.05),(.434*s,0,.421),frame,.004)
        for t in (-1,1):
            P([(-.079*t,.406),(.071*t,.406),(.071*t,.303)],.054,(.341*t,s*.623,0),frame)
            for z in (.493,.87):
                bolt((t*.33,s*(.691+.095*(z-.69)),z),.016,'Y')
            bolt((t*.471,s*.618,.045),.014,'Z')
        B((.044,.092,.391),(.468,s*.572,.684),frame,.005)
        for z in (.533,.842):bolt((.493,s*.572,z),.018)
        B((.777,.175,.023),(0,.534*s,.512),steel,.004,(s*.714,0,0))
        for z in (.621,.811): bolt((.503,s*.382,z),.014)






@asset('Lift',15000,(34,23),(1.26,-.278,1.422),.529)
def lift():
    A=math.atan2(.85,1.27); L=math.hypot(1.27,.85)
    def along(t,y,h):return (.212+t*cos(A)-h*sin(A),y,.631+t*sin(A)+h*cos(A))
    def tray(t,y,h,size,m,b=.003):B(size,along(t,y,h),m,b,(0,-A,0))
    for t in (0,L):
        C(.113,.648,along(t,0,0),rubber,'Y',24,.004)
        C(.036,.835,along(t,0,0),steel,'Y',16)
    for s in (-1,1):
        tray(L/2,0,s*.109,(L,.592,.022),rubber)
        tray(L/2,s*.344,.025,(L+.186,.063,.326),frame,.009)
        tray(L/2,s*.344,.187,(L+.205,.072,.046),ochre)
        for t in (0,L):
            C(.148,.072,along(t,s*.343,0),frame,'Y',20,.005)
            C(.078,.04,along(t,s*.393,0),steel,'Y',16,.003)
            bolt(along(t,s*.43,0),.04,'Y',frame)
        for x,h in ((.275,.585),(1.355,1.363)):
            B((.086,.085,h),(x,.317*s,h/2),frame,.005)
            B((.211,.146,.038),(x,.317*s,.019),steel,.004)
        beam((.276,.317*s,.134),(1.348,.317*s,1.269),.063,steel)
        B((1.264,.069,.068),(.805,.317*s,.138),frame,.004)
    for i in range(6):
        t=.125+i*.252
        tray(t,0,.141,(.182,.543,.031),steel)
        tray(t-.086,0,.201,(.024,.547,.143),olive)
        for s in (-1,1):tray(t,s*.264,.19,(.18,.021,.119),olive)
    for x,z in ((.1265,.75),(1.615,1.6)):B((.253,.628,.034),(x,0,z-.017),steel,.004)
    for t in (.284,.656,1.028,1.4):
        C(.052,.62,along(t,0,-.044),steel,'Y')
        for s in (-1,1):
            bolt(along(t,.395*s,-.042),.022,'Y')
            tray(t,.382*s,.022,(.055,.015,.285),steel)
        tray(t,0,-.191,(.032,.53,.151),olive)
    for x in (.275,1.355):
        B((.064,.672,.064),(x,0,.14),frame,.004)
        for s in (-1,1):
            for d in (-.078,.078):bolt((x+d,.317*s,.044),.016,'Z')
            B((.111,.103,.089),(x,.317*s,.241),ochre,.005)
    for t in (.125,.377,.629,.881,1.133,1.385):
        for y in (-.195,.195):bolt(along(t,y,.161),.014)
    for i in range(12):
        t=i*pi/6
        B((.019,.177,.042),(1.477+.131*sin(t),-.539,1.48+.131*cos(t)),olive,.003,(0,t,0))
    C(.142,.045,(1.477,-.677,1.48),frame,'Y',24,.004)
    C(.114,.016,(1.477,-.703,1.48),black,'Y',24)
    for i in range(7):
        B((2*math.sqrt(.108**2-((i-3)*.031)**2),.011,.013),(1.477,-.714,1.48+(i-3)*.031),steel)
    B((.146,.135,.143),(1.304,-.517,1.476),frame,.011)
    line([(1.293,-.513,1.435),(1.251,-.495,1.261),(1.35,-.381,1.166),(1.35,-.376,.207)],.018,rubber)
    C(.129,.273,(1.477,-.536,1.48),olive,'Y',20,.012)






@asset('Platform',8000,(36,27),(-.989,-.484,.329),.466)
def platform():
    for i in range(5):
        B((1.996,.395,.05),(0,(i-2)*.4,.475),frame,.005)
    for s in (-1,1):
        for t in (-1,1):
            x=.891*t;y=.891*s
            B((.137,.137,.4),(x,y,.231),frame,.009)
            B((.21,.21,.036),(x,y,.018),steel,.004)
            B((.157,.157,.106),(x,y,.108),olive,.003)
        for z in (.318,.435):
            B((1.984,.114,.029),(0,.931*s,z),steel,.004)
            B((.114,1.801,.029),(.931*s,0,z),steel,.004)
        B((1.956,.044,.108),(0,.936*s,.377),frame,.003)
        B((.044,1.803,.108),(.936*s,0,.377),frame,.003)
        B((.347,.073,.07),(-1.14,.459*s,.194),frame,.004)
        beam((-1.263,.457*s,.17),(-.894,.457*s,.068),.057,steel)
        B((.058,.431,.041),(-.976,s*.742,.484),ochre,.004)
        if s>0: B((.062,.981,.068),(-.916,0,.109),frame,.004)
        B((.089,.124,.352),(-.909,s*.457,.253),frame,.004)
        for t in (-1,1):
            B((.066,.324,.01),(.959*s,.771*t,.502),ochre,.003)
            for i in range(3):
                B((.032,.078,.004),(.959*s,t*.768+.1*(i-1),.509),black,0,(0,0,.6))
        for t in (-1,1):
            B((.213,.023,.134),(t*.834,s*.972,.378),frame,.003)
            for d in (-1,1):bolt((t*.834+d*.071,s*.992,.378),.019,'Y')
            for i in range(5):
                B((.024,.088,.005),(i*.089*t+.416*t,s*.884,.501),steel,.001,(0,0,s*t*.77))
    for i in range(7): B((.019,.969,.011),(-1.045-.042*i,0,.254),steel,.003)
    B((.39,1.063,.038),(-1.19,0,.231),frame,.004)
    B((.036,1.061,.041),(-1.376,0,.228),ochre,.003)
    for s in (-1,1):
        for t in (-1,1):
            for i in range(4):
                bolt((.962*s,(i+.45)*.241*t,.497),.016,'Z')






@asset('Barrel',6000,(-61,21),(.146,-.128,.674),.245)
def drum():
    blue=w.mat('faded navy','#354952',.6,.26,edge=.007,scale=4.5,rust=.88,streaks=1,wear_amt=.78,dirt_amt=.75,patina=.55)
    profile=[(0,.018),(.266,.018),(.277,0),(.291,0),(.294,.014),(.287,.024),(.285,.036)]
    for z in (.279,.599):
        profile.extend((.285+r,z+t) for t,r in [(-.027,0),(-.017,.004),(-.009,.011),(0,.014),(.009,.011),(.017,.004),(.027,0)])
    profile.extend([(.285,.683),(.285,.733),(.285,.766),(.285,.803)])
    profile.extend([(.285,.846),(.293,.853),(.294,.874),(.286,.88),(.279,.876),(.275,.852),(.24,.852),(.23,.856),(.221,.856),(.218,.851),(0,.851)])
    body=add(w.lathe(profile,blue,56))
    body.data.materials.append(w.mat("old bone","#c7bca4",.71,.06,rust=.84,wear_amt=.9,dirt_amt=.86,streaks=1,patina=.56,edge=.004,scale=5.7));body.data.materials.append(rust)
    for f in body.data.polygons:
        if .31<f.center.z<.568:f.material_index=1
        if f.center.z<.025 or f.center.z>.86:f.material_index=2
    for v in body.data.vertices:
        a=math.atan2(v.co.y,v.co.x)
        if .633<v.co.z<.846:
            r=.12*math.exp(-((a+.87)/.39)**2-((v.co.z-.752)/.052)**2)
            v.co.x*=1-r; v.co.y*=1-r
    for z,h in ((.139,.222),(.436,.261),(.737,.211)):
        B((.018,.005,h),(0,-.286,z),rust,.001)
    for s in (-1,1):
        B((.09,.014,.005),(0,s*.153,.852),steel,.001)
    def mark(text,size,z):
        o=label(text,size,(0,0,0),black,(0,0,0))
        for v in o.data.vertices:
            a=v.co.x/.287-.42
            v.co=(.288*cos(a),.288*sin(a),v.co.y+z)
    mark('OIL',.107,.473)
    mark('200 L',.05,.396)
    for s,r in [(-1,.026),(1,.047)]:
        C(r,.012,(s*.179,0,.858),frame,'Z',16,.001)
        C(.84*r,.013,(s*.179,0,.867),steel,'Z',8,.001)
        B((.94*r,.011,.012),(s*.179,0,.874),frame,.001)






@asset('Pallet',3000,(-34,19),(.418,-.302,.096),.184)
def pallet():
    nt=wood.node_tree
    src=next(n for n in nt.nodes if n.type=='TEX_COORD').outputs['Object']
    dest=[l.to_socket for l in src.links]
    mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.71,16,18)
    nt.links.new(src,mp.inputs[0])
    for d in dest:nt.links.new(mp.outputs[0],d)
    for i in (-1,0,1):
        y=i*.345
        B((1.194,.11,.023),(0,y,.0115),wood,.003)
        B((.114,.798,.022),(i*.537,0,.112),wood,.003)
        for x in (-.537,0,.537):
            B((.113,.11,.078),(x,y,.062),wood,.005)
    label('09',.065,(.5947,-.345,.06),black)
    label('D 9',.051,(0,-.4005,.06),black,(pi/2,0,0))
    for x in (-.532,.532):
        B((.074,.003,.054),(x,-.401,.065),frame,.001)
        for u in (-.022,.022):bolt((x+u,-.404,.064),.005,'Y')
    for i in range(7):
        y=(i-3)*.116
        if i in (0,4):
            P([(-.595,-.049),(.56,-.049),(.594,-.024),(.593,-.008),(.481,.003),(.581,.002),(.595,.049),(-.593,.049)],.023,(0,y,.134),wood,'XY',.002)
        else:B((1.194+rnd.uniform(-.014,.012),.098,.023),(0,y,.134),wood,.003,(0,0,rnd.uniform(-.004,.004)))
        for x in (-.537,0,.537):
            for t in (-1,1):C(.0053,.002,(x+.016*t+rnd.uniform(-.004,.004),y+.024*t,.1456),rust,'Z',6)







@asset('CarWreck',30000,(-40,14),(1.583,-.51,.551),.676)
def wreck():
    soot=w.mat('heat blister','#423934',.82,.32,edge=.018,scale=1.9,rust=.96,var=.46,dirt='#120f0d',wear='#714028',patina=.86,wear_amt=.91,streaks=1,bump=.65)
    ash=w.mat('chalk','#70685d',.89,.21,edge=.016,scale=2.2,rust=.86,var=.51,dirt='#201912',wear='#633621',wear_amt=.87,patina=.79,bump=.64)
    B((3.88,1.346,.239),(0,0,.318),black,.055,seg=2)
    B((2.282,1.551,.148),(-.15,0,.378),soot,.037)
    # A gutted four-door saloon, wheels burned down to rims.
    for s in (-1,1):
        edge=[(-2.079,.736),(-2.05,.363),(-1.729,.261),(-1.663,.47),(-1.57,.565),(-1.438,.621),(-1.222,.625),(-1.082,.558),(-.974,.39),(-.937,.211),(.922,.211),(.962,.414),(1.098,.565),(1.278,.62),(1.449,.606),(1.599,.501),(1.708,.253),(2.076,.312),(2.08,.668),(1.834,.716),(.778,.79),(-.234,.82),(-1.52,.828)]
        P(edge,.127,(0,s*.782,0),soot,'XZ',.021)
        for pts,m in [([(-.208,.283),(.771,.282),(.862,.754),(-.201,.79)],ash),([(-1.11,.733),(-.934,.556),(-.849,.297),(-.242,.281),(-.238,.789),(-1.1,.792)],soot)]:
            P(pts,.046,(0,.855*s,0),m,'XZ',.016)
        for x in (-.854,-.094):B((.158,.037,.028),(x,.881*s,.697),black,.006)
        line([(-1.571,.795*s,.781),(-.949,.635*s,1.315),(.231,.63*s,1.29),(.871,.813*s,.747)],.047,soot,8)
        beam((-.218,.832*s,.77),(-.3,.648*s,1.31),.077,soot,.064,.009)
        P([(-1.512,.79),(-.938,1.293),(-.82,1.29),(-1.194,.807)],.06,(0,.708*s,0),soot,'XZ',.014)
        for x in (-1.323,1.329):
            add(w.tube(.243,.205,.229,(x,s*.771,.243),rust,'Y',28,.005))
            C(.205,.062,(x,s*.797,.243),soot,'Y',28,.005)
            C(.079,.124,(x,s*.831,.243),black,'Y',18,.006)
            for i in range(8):
                a=i*pi/4; C(.033,.008,(x+.144*cos(a),s*.831,.243+.144*sin(a)),black,'Y',10)
    P([(-1.014,1.299),(-.819,1.361),(-.48,1.359),(-.263,1.305),(-.012,1.345),(.278,1.31),(.278,1.268),(-.021,1.292),(-.268,1.25),(-.49,1.305),(-.814,1.31),(-1.014,1.251)],1.282,(0,0,0),soot,'XZ',.017)
    B((.375,1.361,.232),(-.922,0,.561),black,.036)
    B((.159,1.388,.347),(-1.052,0,.773),soot,.027,(0,-.27,0))
    for s in (-1,1):
        for y in (.2,.36,.52):
            rod((-.908,y*s,.624),(-1.054,y*s,1.039),.008,rust)
        B((.065,.276,.197),(1.969,.609*s,.301),soot,.009)
        beam((-1.83,.784*s,.244),(-1.639,.763*s,.579),.045,frame)
    for y in (-.68,-.454):
        line([(2.093,y,.55),(2.146,y+.08,.372),(2.117,y+.061,.186),(2.049,y+.093,.17),(1.925,y+.145,.357)],.009,black)
    B((.033,.425,.124),(2.133,.028,.323),soot,.008,(.13,0,.064))
    for y in (-.14,.196):bolt((2.151,y,.321),.013)
    for i in range(9):
        B((.024,.02,.302),(2.044,(i-4)*.087,.519),rust,.003)
    B((.713,1.544,.184),(-1.71,0,.714),soot,.035,(0,-.09,0),2)
    # Crumpled bonnet folded up off the radiator support
    P([(.825,.787),(1.046,.809),(1.431,.865),(1.543,.844),(1.678,.883),(2.017,.726),(2.003,.696),(1.679,.839),(1.548,.799),(1.428,.818),(.828,.756)],1.466,(0,0,0),ash,'XZ',.009)
    for s in (-1,1):
        B((.163,.339,.264),(2,.566*s,.546),soot,.031)
        for y in (.487,.645):
            add(w.tube(.078,.064,.076,(2.099,y*s,.549),rust,'X',18,.002))
            C(.065,.046,(2.081,y*s,.549),black,'X',16)
        B((.05,.28,.108),(-2.084,s*.569,.599),black,.013)
        for i in range(3):B((.024,.052,.084),(-2.107,(.468+i*.092)*s,.602),rust,.006)
        for x in (-1.323,1.329):
            for i in range(5):
                a=i*2*pi/5; bolt((x+.051*cos(a),s*.898,.243+.051*sin(a)),.013,'Y',rust)
            C(.029,.023,(x,s*.899,.243),steel,'Y',12)
        line([(.734,.766*s,.798),(.612,.924*s,.837),(.543,.985*s,.845)],.017,soot)
        B((.078,.159,.099),(.55,s*.965,.846),soot,.02,(s*.32,.24,0))
    rod((.562,-.413,.676),(.29,-.41,.846),.027,frame)
    add(w.tube(.163,.143,.028,(.294,-.409,.849),soot,'X',24,.001,(0,.39,0)))
    for i in range(3):
        a=2*pi*i/3;rod((.294,-.409,.849),(.294+.061*sin(a),-.409+.149*cos(a),.849+.14*sin(a)),.01,frame)
    for y in (-.36,.36):
        for x in (-.922,-.241):
            line([(x,y-.163,.713),(x-.138,y-.156,1.067),(x-.138,y+.156,1.067),(x,y+.156,.713)],.013,rust)
    B((1.067,1.456,.32),(1.421,0,.485),black,.036)
    B((.124,1.705,.142),(2.069,0,.319),soot,.022,(.114,0,.06))
    B((.132,1.674,.161),(-2.054,0,.331),soot,.029)
    for y in (-.358,.358):
        B((.435,.497,.099),(-.078,y,.499),black,.034)
        B((.102,.511,.52),(-.281,y,.769),black,.035,(0,-.173,0))
    B((.324,1.447,.131),(.608,0,.698),black,.018)
    for i in range(6):
        B((.035,.788,.025),(2.069,0,.401+i*.045),frame,.005)






def snag(seed):
    rnd.seed(seed)
    bark=w.mat('burned elm','#534438' if seed==91 else '#625344',.88,0.,wear='#594431',wear_metal=0.,wear_rough=.89,wear_amt=.055,dirt='#1e1713',edge=.012,scale=2.6,bump=.53,patina=.82,streaks=.92,var=.34)
    nt=bark.node_tree;src=next(n for n in nt.nodes if n.type=='TEX_COORD').outputs['Object']
    sockets=[l.to_socket for l in src.links]
    mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(6.6,6.6,.65);nt.links.new(src,mp.inputs[0])
    for d in sockets:nt.links.new(mp.outputs[0],d)
    def limb(points,radii,n=7,split=False):
        pts=list(map(Vector,points)); v=[];f=[];normal=None
        rough=[rnd.uniform(.82,1.18) for _ in range(n)]
        for j,(p,r) in enumerate(zip(pts,radii)):
            d=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
            if normal is None:normal=d.orthogonal().normalized()
            normal=(normal-d*normal.dot(d)).normalized();side=d.cross(normal)
            for i in range(n):
                a=i*2*pi/n; q=p+r*rough[i]*rnd.uniform(.96,1.04)*(cos(a)*normal+sin(a)*side)
                if j==len(pts)-1 and split:q+=d*r*rnd.uniform(-.67,1.44)
                if p.z<.15:q.z=max(-.024,q.z)
                v.append(tuple(q))
                if j:
                    k=j*n+i;l=j*n+(i+1)%n;f.append((k-n,l-n,l,k))
        end=len(v)-n;f.append(tuple(range(end,end+n)))
        me=bpy.data.meshes.new('limb');me.from_pydata(v,[],f);me.update();add(w._obj('limb',me,bark))
        me.materials.append(wood);me.polygons[-1].material_index=1
    def sprig(origin,dir,length,r,level):
        pts=[Vector(origin)];d=Vector(dir).normalized()
        for i in range(4):
            d=(d+Vector((rnd.uniform(-.34,.34),rnd.uniform(-.34,.34),rnd.uniform(-.14,.38)))).normalized()
            pts.append(pts[-1]+d*length*rnd.uniform(.19,.31))
        snap=rnd.random()<.19
        limb(pts,[r,r*.86,r*.68,r*.39,r*(.31 if snap else .066)],10 if level>1 else 6,snap)
        if level:
            for i in (1,2,3):
                a=rnd.random()*2*pi
                sprig(pts[i],d*.58+Vector((cos(a),sin(a),rnd.uniform(-.16,.91))),length*rnd.uniform(.34,.69),r*.383,level-1)
    if seed==91:
        trunk=[(0,0,0),(-.028,.016,.49),(.137,.07,1.36),(.204,.06,1.89),(.081,.12,2.63),(-.17,.19,3.39),(-.194,.24,4.01),(.039,.185,4.82),(.276,.196,5.31),(.18,.296,6.104)]
    else:
        trunk=[(0,0,0),(.137,0,.45),(.274,.035,1.04),(.359,.089,1.62),(.654,-.012,2.13),(.83,-.204,2.649),(.853,-.234,3.26),(.69,-.32,3.672)]
    limb(trunk,[.439,.304,.252,.239,.188,.148,.134,.092,.067,.043],15,True)
    for i in range(8):
        a=i*pi/4+rnd.uniform(-.19,.19);u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
        limb([(0,0,.582),u*.24+Vector((0,0,.214)),u*.458+Vector((0,0,.079)),u*rnd.uniform(.635,1.04)+v*.18],[.131,.168,.104,.021],8)
    for j in range(3,len(trunk)):
        a=j*2.36+seed
        sprig(trunk[j],(cos(a),sin(a),rnd.uniform(.13,1.19)),rnd.uniform(1.96,3.12),.121-(j-3)*.013,2)
    if seed==91:
        sprig(trunk[4],(1.21,-.38,1.38),3.76,.136,2)
        sprig(trunk[6],(-.86,-.24,.65),2.72,.096,2)
    else:
        sprig(trunk[3],(-.67,-.34,.31),2.07,.113,2)
        sprig(trunk[5],(1.2,-.52,.25),2.26,.091,2)
    # Exposed splinters at the sheared leaders, water sprouts and low branch scars.
    for j in (2,3,5):
        a=2.14*j; o=Vector(trunk[j]); d=Vector((sin(a),cos(a),.56))
        limb([o,o+d*.212,o+d*.382],[.102,.081,.047],10,True)
    for j in range(4,len(trunk)):
        a=2.24*j; o=Vector(trunk[j]);d=Vector((sin(a),cos(a),1.07))
        sprig(o,d,.87,.036,1)
    for j in range(6):
        a=math.tau*j/6
        d=Vector((cos(a),sin(a),0))
        limb([Vector(trunk[i])+d*r for i,r in enumerate((.379,.267,.214,.194))],[.076,.059,.047,.009],6)
@asset('DeadTree_A',12000,(-31,11),(.05,.03,2.63),.911)
def tree_a():snag(91)
@asset('DeadTree_B',12000,(-33,11),(.56,-.02,2.11),.831)
def tree_b():snag(38)






@asset('Pylon',6000,(-69,8),(.67,3.567,13.335),2.64)
def pylon():
    def pt(x,y,z):return (x+.053*z,y+.134*z,z)
    def tr(a,b,r=.085,m=None):beam(pt(*a),pt(*b),r,m or frame)
    S=(-1,1)
    levels=[(.39,2.1),(2.463,1.78),(4.73,1.416),(6.86,1.065),(8.93,.81),(10.96,.643),(13.08,.618),(15.35,.56),(17.415,.36),(19.031,.137)]
    for i,(z,wid) in enumerate(levels):
        for s in S:
            tr((s*wid,-wid,z),(s*wid,wid,z))
            tr((-wid,s*wid,z),(wid,s*wid,z))
            for t in S:
                if not i:
                    B((.741,.747,.701),pt(s*wid,t*wid,.35),con,.028,taper=(.764,.764))
                else:
                    h,u=levels[i-1]
                    tr((s*u,t*u,h),(s*wid,t*wid,z),.147 if i<5 else .11)
                    tr((s*u,t*u,h),(s*wid,-t*wid,z),.07,steel)
                    tr((s*u,t*u,h),(-s*wid,t*wid,z),.07,steel)
    for s in S:
        for t in S:
            B((.439,.434,.088),pt(s*2.07,t*2.07,.732),rust)
            for z,wid in levels[1:6]:B((.235,.236,.246),pt(s*wid,t*wid,z),frame)
    line([pt(0,-4.32,12.066),pt(.28,-4.42,11.209),pt(.336,-4.29,10.548),pt(.24,-4.12,10.316)],.036,black,5)
    for s in S:
        tr((0,0,19),(0,s*.59,19.33),.087,steel)
        tr((0,s*.29,18.05),(0,s*.59,19.33),.062)
        for z,wid in levels[2:6]:
            tr((wid,s*wid,z),(wid+.358,s*wid,z),.069,rust)
    for i,z in enumerate((10.96,13.08,15.35)):
        for s in S:
            y=s*(4.32 if i==1 else 3.59)
            for t in S:
                tr((t*.585,0,z),(t*.189,y,z),.132)
                tr((t*.585,s*.577,z+1.246),(t*.189,y,z),.097)
                for k in range(3):
                    f=k/3;g=f+.333
                    tr((t*(.532-.339*f),s*.577+(y-s*.577)*f,z+1.246*(1-f)),(t*(.532-.339*g),s*.577+(y-s*.577)*g,z),.06,steel)
                tr((t*.434,s*.572,z),(t*.434,s*.572,z+1.247),.098,frame)
            tr((-.252,y,z),(.252,y,z),.129)
            rod(pt(0,y,z),pt(0,y,z-1.04),.035,frame,6)
            C(.078,.106,pt(0,y,z-1.04),rust,'Z',8)
            C(.094,.118,pt(0,y,z-.132),steel,'Z',8)
            for j in range(7): C(.131,.064,pt(0,y,z-.23-j*.109),olive,'Z',7)






@asset('Terminal',15000,(-57,16),(.061,-.087,1.311),.388)
def terminal():
    # Bowed phosphor face with a dedicated 0..1 UV frame for a live render target.
    v=[];f=[];uv=[]; cols=20;rows=15
    for j in range(rows+1):
        for i in range(cols+1):
            u=i/cols; t=j/rows; a=2*u-1;b=2*t-1
            v.append((.142+.017*(1-a*a)+.014*(1-b*b),-.049+a*(.212-.008*b**8),1.368+b*(.16-.007*a**8)))
            if i and j:
                k=len(v)-1;f.append((k-cols-2,k-cols-1,k,k-1))
                uv.extend([((i-1)/cols,(j-1)/rows),(u,(j-1)/rows),(u,t),((i-1)/cols,t)])
    screen=mesh('Terminal_Screen',v,f,uv)
    screen.data.materials.append(w.mat('phosphor','#255944',.21,.08,edge=.0005,scale=3,wear_amt=.0,patina=.095,var=.072,dirt_amt=.16,bump=.021))
    B((.49,.486,.074),(0,0,.037),frame,.018)
    B((.29,.284,.127),(0,0,.132),olive,.012)
    line([(0,0,.113),(0,0,.527),(-.169,0,.759),(-.169,0,1.084)],.082,frame,12)
    for z in (.189,.514):C(.098,.066,(0,0,z),steel,'Z',16,.004)
    B((.48,.584,.073),(-.104,0,1.071),frame,.012)
    B((.408,.588,.479),(-.127,0,1.364),olive,.028,seg=3)
    B((.153,.656,.488),(.061,0,1.367),paint,.036,seg=3)
    B((.034,.471,.373),(.123,-.049,1.368),black,.014,seg=2)
    for s in (-1,1):
        B((.049,.032,.37),(.143,-.049+s*.224,1.368),frame,.008)
        B((.049,.457,.035),(.143,-.049,1.368+s*.171),frame,.008)
    for i in range(2):
        C(.035,.024,(.146,.247,1.268+i*.106),frame,'X',18,.003)
        C(.026,.034,(.167,.247,1.268+i*.106),rubber,'X',16,.003)
    B((.381,.642,.067),(.226,0,1.078),olive,.013,(0,.085,0))
    for row in range(4):
        for col in range(11):
            x=.199+.048*row
            B((.039,.041,.026),(x,-.268+col*.047,1.128-(x-.226)*.085),black if row else frame,.005,(0,.085,0))
    for s in (-1,1):
        for t in (-1,1):
            bolt((s*.186,t*.186,.082),.023,'Z')
            bolt((.143,s*.27,1.367+t*.201),.011)
        B((.206,.027,.268),(-.16,s*.298,1.361),frame,.008)
        for i in range(8):
            B((.165,.021,.014),(-.16,s*.316,1.262+.028*i),steel,.003,(-.51*s,0,0))
    for i in range(6):
        B((.007,.083,.009),(.139,.239,1.452+.015*i),black,.002)
    for x,m in ((.211,red),(.285,ochre),(.359,olive)):
        B((.053,.063,.034),(x,.253,1.128-(x-.226)*.085),m,.006,(0,.085,0))
    B((.028,.404,.038),(.395,-.032,1.103),rubber,.008,(0,.085,0))
    for i in range(2):
        B((.009,.008,.023),(.187,.247,1.278+i*.106),white,.001,(.25+i*.84,0,0))
    line([(-.321,-.156,1.237),(-.39,-.156,1.166),(-.402,-.146,.941),(-.329,-.082,.815),(-.205,-.074,.803),(-.05,-.083,.491),(-.054,-.081,.19)],.016,black)
    C(.106,.057,(-.169,0,.771),steel,'Z',16,.004)
    B((.067,.156,.051),(-.353,-.156,1.238),frame,.007)
    C(.096,.091,(-.012,0,.541),frame,'Z',16,.006)
    C(.088,.063,(-.014,0,.543),ochre,'Z',16,.003)
    B((.014,.081,.033),(.144,.237,1.192),black,.003)
    C(.01,.012,(.155,.223,1.19),ochre,'X',12,.001)
    C(.01,.012,(.155,.257,1.19),red,'X',12,.001)
    B((.012,.213,.044),(.14,-.045,1.578),frame,.003)
    label('REQ   09',.036,(.148,-.045,1.578))
    for s in (-1,1):
        B((.37,.024,.046),(.22,s*.318,1.08),steel,.004,(0,.084,0))
        for x in (.084,.366): bolt((x,.331*s,1.08-(x-.226)*.085),.012,'Y')
    B((.063,.012,.043),(.062,-.148,.121),ochre,.002,(0,.46,0))
    return [screen]

if __name__=='__main__':run()



