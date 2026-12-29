"""Parapet automatics. Base and Z-yaw fork share the mounting plane origin.
Heads and both kits are local to the Y pitch pin at (0,0,.30). +X bore.
Run in background with -- --all --final or select e.g. -- Base Yoke 9mm.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hopper import *
import hopper as h
from hopper2 import deliver

# length, muzzle X, identification enamel
SPEC={'9mm':(.48,.32,'#F9E7A0'),'556':(.76,.48,'#B3E7A0'),
      '12ga':(.62,.42,'#F37C61'),'762':(.95,.62,'#95CBF9'),
      '50':(1.35,.92,'#FFB359'),'40mm':(.70,.44,'#E1DACB')}
def init_rig():
    h.init()
    global black,park,steel,drab,ochre,tyre,bone,glass,lamp,br,cu
    black=lib('gunmetal',.0012,6)
    park=mat('Parkerized','#404449',.48,.78,wear='#aba89c',edge=.0012,
             scale=6,patina=.53,scratch=.44,wear_amt=.78,rust=.25)
    steel=lib('steel',.0007,8)
    drab=mat('Socket enamel','#646653',.57,.19,wear='#977555',wear_amt=.77,
             edge=.002,scale=4,rust=.42,dirt_amt=.64,streaks=.4)
    ochre=lib('hazard',.001,6)
    tyre=lib('rubber',.001,5)
    bone=mat('Ceramic','#c3b9a0',.59,wear_amt=.69,edge=.0018,scale=4)
    glass=mat('Lens','#153741',.095,.59,wear_amt=0,patina=.12,dirt_amt=.09,
              var=.07,edge=.0003,bump=.01,scale=12)
    lamp=mat('Pilot','#ed8b29',.22,wear_amt=.09,dirt_amt=.05,edge=.0004,scale=8)
    br=lib('brass',.00035,20)
    cu=lib('copper',.0003,25)

def hexcap(p,a='Z',s=1,r=.006):
    pin(p,a,s,r,steel)
def base():
    poly([(-.23,-.174),(-.174,-.23),(.174,-.23),(.23,-.174),(.23,.174),
          (.174,.23),(-.174,.23),(-.23,.174)],.031,park,'XY',(0,0,.0155),.005,2)
    for s in S:
        for t in S:
            x,y=.154*s,.154*t
            B((.095,.087,.028),(x,y,.042),drab,.006)
            C(.024,.017,(x,y,.061),black,'Z',12,0)
            hexcap((x,y,.069),r=.014)
        B((.115,.05,.047),(0,s*.201,.051),black,.005)
        C(.016,.181,(0,s*.199,.067),steel,'X',12,0)
        B((.084,.055,.024),(.056,s*.201,.084),ochre,.004,(0,.17,0))
        B((.062,.075,.055),(s*.198,0,.056),drab,.005)
    lathe([(0,.03),(.157,.03),(.157,.05),(.135,.055),(.107,.087),
           (.107,.121),(.124,.125),(.124,.14),(0,.14)],black,32)
    C(.112,.015,(0,0,.105),ochre,'Z',32,0)
    for j in range(10):
        a=j*pi/5
        hexcap((.143*cos(a),.143*sin(a),.051),r=.008)
    # Pass 1: trim overhanging jaws, add the sliding shoes and tension screws.
    for s in S:
        B((.041,.104,.016),(s*.201,0,.084),park,.002)
        for t in S:
            hexcap((s*.206,t*.031,.092),r=.007)
            hexcap((t*.074,.199*s,.079),r=.006)
        for i in range(4):
            B((.009,.039,.005),(.031+i*.016,.201*s,.099-i*.0027),black,.001,(0,.17,0))
    for i in range(12):
        a=i*pi/6
        B((.009,.014,.025),(.111*cos(a),.111*sin(a),.104),park,.001,(0,0,a))
    # Pass 3. Close the unsupported shaft ends and mark the yaw datum.
    for s in S:
        B((.035,.047,.049),(-.071,s*.198,.056),drab,.003)
    poly([(.165,-.012),(.192,0),(.165,.012)],.002,bone,'XY',(0,0,.032),0)
    return pack('Auto_Base')
def fork():
    C(.12,.028,(0,0,.153),park,'Z',32,.002)
    B((.125,.284,.031),(0,0,.178),black,.004)
    for s in S:
        poly([(-.077,.167),(.077,.167),(.071,.204),(.047,.315),(.022,.343),
              (-.022,.343),(-.047,.315),(-.071,.204)],.025,drab,'XZ',(0,s*.121,0),.005,2)
        for y,r,d,m,n in [(.109,.026,.068,black,20),(.139,.041,.018,park,24),
                          (.151,.031,.013,ochre,20),(.16,.021,.012,black,16),
                          (.168,.013,.009,steel,6)]:
            C(r,d,(0,y*s,.30),m,'Y',n,0)
        for x in [-.044,.044]:
            hexcap((x,s*.134,.199),'Y',s,.008)
        B((.064,.015,.038),(0,s*.135,.232),park,.003)
    # Worm drive, armature cover and oil ports.
    for s in S:
        for i in range(3):
            B((.047,.008,.004),(0,s*.144,.223+i*.009),black,.0007)
        C(.021,.065,(-.066,s*.105,.21),black,'Y',16,.001)
        hexcap((-.066,s*.138,.21),'Y',s,.009)
        beam((-.061,s*.093,.184),(-.027,s*.115,.274),.017,park,e=.001)
    # Seat the worm shaft in one casting. Armour the open rear of the fork.
    C(.016,.234,(-.066,0,.21),steel,'Y',16,0)
    B((.044,.183,.047),(-.065,0,.201),park,.006)
    for s in S:hexcap((-.087,s*.066,.205),'X',-1,.006)
    return pack('Auto_Yoke')

def at_pin(name):
    a=pack('Auto_'+name)
    a.location.z=.3
    return a

def kits():
    for s in S:
        poly([(-.145,-.025),(-.112,-.051),(-.043,-.043),(-.034,.012),
              (.046,.027),(.079,.021),(.087,.064),(.058,.088),(-.103,.088),
              (-.145,.053)],.014,drab,'XZ',(0,s*.092,0),.004,2)
        for x in [-.113,.05]:
            B((.036,.036,.047),(x,s*.074,.038),park,.003)
            hexcap((x,s*.099,.049),'Y',s,.008)
        B((.102,.006,.016),(-.037,s*.101,.058),ochre,.001)
        for i in range(4):
            B((.008,.006,.027),(-.119+i*.016,s*.1,-.011),black,.001,(0,.26,0))
        B((.15,.019,.011),(-.026,s*.092,.088),park,.002)
    cheek=at_pin('Kit2')
    for s in S:
        B((.052,.022,.087),(-.039,s*.093,.111),black,.006)
        for i in range(7):
            B((.008,.023,.052),(-.114+i*.018,s*.108,.05),park,.002,(0,.26,0))
        hexcap((-.039,s*.104,.13),'Y',s,.007)
    B((.074,.211,.019),(-.039,0,.159),drab,.004)
    B((.066,.088,.037),(-.036,0,.184),black,.006)
    for y in [-.021,.021]:
        C(.015,.08,(-.026,y,.185),park,'X',16,0)
        C(.012,.004,(.015,y,.185),glass,'X',16,0)
    # Tie the sight to both uprights and leave room for the top-fed magazine.
    for s in S:
        hexcap((-.04,s*.085,.169),r=.006)
        B((.042,.01,.014),(-.039,s*.046,.184),ochre,.002)
        B((.046,.009,.035),(-.039,s*.105,.114),drab,.003)
    B((.03,.058,.007),(-.057,0,.204),park,.001)
    return cheek,at_pin('Kit3')

def camera(band):
    # Pass 2. Give the optics a swivel and a signal lead, deepen the hood.
    C(.04,.019,(.059,0,.071),park,'Z',20,0)
    pipe([(.029,.033,.103),(-.009,.044,.098),(-.036,.043,.066)],.0045,tyre,8)
    C(.008,.014,(-.036,.043,.069),steel,'Z',8,0)
    for s in S:
        B((.038,.009,.017),(.112,s*.06,.129),drab,.002,(0,.087,0))
        hexcap((.084,s*.051,.144),r=.0035)
    # Eccentric pair of objectives under a stamped brow.
    B((.091,.109,.023),(.063,0,.066),black,.004)
    B((.086,.125,.072),(.066,0,.104),bone,.011,seg=3)
    B((.013,.113,.057),(.108,0,.103),tyre,.007,seg=2)
    B((.102,.135,.009),(.073,0,.14),drab,.003,(0,.05,0))
    for y,r,z in [(-.024,.023,.102),(.028,.015,.098)]:
        C(r,.017,(.119,y,z),park,'X',20,0)
        C(r*.81,.006,(.13,y,z),glass,'X',20,0)
        C(r*.46,.003,(.134,y,z),black,'X',16,0)
        C(.003,.002,(.136,y-.003,z+.005),bone,'X',10,0)
    C(.004,.005,(.116,.04,.12),lamp,'X',10,0)
    B((.014,.126,.056),(.038,0,.105),band,.001)
    for s in S:
        C(.016,.008,(.057,.064*s,.102),park,'Y',16,0)
        hexcap((.057,.068*s,.102),'Y',s,.006)


def receiver(k,rear,band):
    poly([(rear,-.027),(rear+.032,-.054),(.088,-.054),(.134,-.034),
          (.134,.031),(.102,.059),(rear+.026,.059),(rear,.031)],
          .124,park,'XZ',bevel=.006,seg=2)
    B((.028,.133,.084),(rear+.014,0,0),tyre,.005)
    B((.112-rear,.113,.014),((.112+rear)/2,0,.056),drab,.003)
    for s in S:
        C(.027,.02,(0,s*.068,0),black,'Y',20,0)
        B((.096,.008,.056),(-.092,s*.065,0),drab,.004)
        for x in [-.126,-.06]:
            hexcap((x,s*.069,.014),'Y',s,.005)
        for i in range(4):
            B((.008,.006,.037),(.048+i*.017,s*.064,0),black,.001,(0,.24,0))
        if rear<-.21:
            B((-.16-rear,.009,.055),((rear-.13)/2,s*.065,.002),black,.004)
            for i in range(int((-.17-rear)/.024)):
                B((.009,.005,.041),(rear+.041+i*.024,s*.071,.002),park,.001,(0,.28,0))
    B((.021,.135,.101),(rear+.042,0,0),band,.004)
    # Large single slab tops and unsupported feed windows needed hardware.
    for s in S:
        B((.051,.027,.025),(rear+.062,s*.047,.068),black,.002)
        hexcap((rear+.062,s*.047,.081),r=.005)
        for j in range(3):
            B((.014,.007,.006),(rear+.039,s*.068,-.02+j*.019),steel,.001)
        for x in [-.104,.097]:
            hexcap((x,s*.043,.063),r=.005)
    if rear<-.21:
        pipe([(rear+.043,.041,.071),(rear+.084,.037,.093),
              (-.135,.042,.09),(-.102,.04,.06)],.005,tyre,8)
        B((.026,.096,.019),(-.097,0,.065),black,.003)
    B((.047,.095,.024),(-.021,0,-.056),black,.003)
    camera(band)

def cartridge(k,p,rot=0):
    # Visible reduced-segment versions of the project's individual round profiles.
    def part(m,profile):
        lathe([(r*.001,z*.001) for r,z in profile],m,12,'X',p,(0,rot,0))
    if k=='40mm':
        part(steel,[(0,0),(22,0),(22,2),(20,4),(20.7,46),(0,46)])
        part(cu,[(19,45),(20,50),(20,54),(19,60)])
        part(lib('orange',.0005,14),[(19,59),(19,65),(16,77),(11,84),(0,84)])
        part(steel,[(12,83),(12,89),(6,93),(0,93.6)])
    elif k=='12ga':
        part(br,[(0,0),(11.2,0),(11.2,1.5),(10.5,2),(10.5,16),(0,16)])
        part(lib('shellred',.0004,18),[(10.1,15),(10.1,63),(9,66),(0,65)])
    else:
        r,L,n,o={'9mm':(4.95,19,4.5,29.7),'556':(4.8,44.7,3.2,57.4),
                 '762':(6,51.2,4.35,71),'50':(10.2,99,7.1,138)}[k]
        part(br,[(0,0),(r,0),(r,1),(r*.84,2),(r,3),(r*.94,L*.8),(n,L*.9),(n,L),(0,L)])
        tip=lib('tipgreen',.0003,20) if k=='556' else lib('tipblue',.0003,20) if k=='50' else cu
        part(cu,[(n*.94,L-.5),(n*.94,L+1),(n*.8,(L+o)/2)])
        part(tip,[(n*.8,(L+o)/2),(n*(.57 if k=='9mm' else .37),L*.2+o*.8),(0,o)])

def feed(k,band):
    if k=='12ga':
        B((.169,.104,.09),(.181,0,-.011),black,.007)
        B((.155,.014,.077),(.178,-.058,-.003),band,.003)
        for j in range(6):
            x=.116+j*.025
            cartridge(k,(x,-.075,-.036),-pi/2)
            tube(.012,.0098,.013,(x,-.075,-.01),park,'Z',12,0)
        B((.151,.006,.011),(.178,-.086,-.008),black,.001)
        return
    if k=='556':
        poly([(.106,.002),(.189,.002),(.204,-.067),(.227,-.11),(.260,-.145),
              (.199,-.181),(.16,-.145),(.125,-.085)],.055,black,'XZ',bevel=.004,seg=2)
        B((.081,.065,.012),(.231,0,-.163),drab,.002,(0,-.4,0))
        B((.079,.007,.079),(.174,-.029,-.086),band,.002,(0,-.34,0))
        B((.073,.009,.07),(.174,-.033,-.086),tyre,.002,(0,-.34,0))
        for j in range(6):cartridge(k,(.136+j*.0039,-.038,-.05-j*.0105),-.34)
        return
    if k=='9mm':
        B((.052,.044,.202),(-.117,0,.134),black,.004)
        B((.061,.057,.015),(-.117,0,.236),drab,.003)
        B((.042,.047,.09),(-.117,0,.163),band,.002)
        B((.037,.051,.084),(-.117,0,.163),tyre,.002)
        for j in range(7):cartridge(k,(-.132,-.026,.132+j*.0105))
        return
    w,n,d,L={'762':(.136,6,.013,.071),'50':(.195,4,.022,.138),'40mm':(.145,3,.044,.094)}[k]
    x=.119+w/2
    if k=='40mm':
        C(.122,w,(x,0,-.044),drab,'X',32,.003)
        for t in S:
            C(.127,.014,(x+t*(w/2-.005),0,-.044),black,'X',32,.001)
            C(.102,.016,(x+t*(w/2+.002),0,-.044),park,'X',24,0)
            C(.043,.019,(x+t*(w/2+.008),0,-.044),ochre,'X',24,0)
        y=-.117
    else:
        B((w,.125,.156),(x,-.051,-.04),drab,.009,seg=2)
        for z in [-.113,.035]:B((w+.009,.134,.019),(x,-.051,z),black,.003)
        B((w-.02,.094,.097),(x,0,0),park,.005)
        y=-.115
    B((L+.022,.021,n*d+.016),(x,y,-.033),band,.004)
    B((L+.012,.022,n*d+.005),(x,y-.004,-.033),tyre,.003)
    for i in range(n):
        cartridge(k,(x-L/2,y-.016,-.033+d*(i-(n-1)/2)))
    for t in S:B((.007,.016,n*d+.009),(x+t*(L/2+.006),y-.019,-.033),park,.001)


def front(k,x,band):
    def sleeve(a,b,r,m,seg=24,z=0):
        C(r,b-a,((a+b)/2,0,z),m,'X',seg,0)
    def muzzle(a,r,bore):
        lathe([(0,a),(r*.92,a),(r,a+.003),(r,x-.003),(r-.002,x),
               (bore,x),(bore,x-.026),(0,x-.026)],black,28,'X')
        sleeve(x-.028,x-.0265,bore,tyre)
    if k=='9mm':
        B((.176,.114,.093),(.196,0,0),black,.008,seg=2)
        B((.133,.12,.068),(.206,0,.006),drab,.005)
        for i in range(6):
            B((.009,.124,.046),(.159+i*.018,0,.004),park,.001,(0,.24,0))
        B((.023,.107,.087),(.276,0,0),park,.003)
        muzzle(.282,.024,.006)
    if k=='556':
        sleeve(.113,.452,.013,park)
        B((.243,.059,.062),(.26,0,0),black,.01,seg=2)
        B((.227,.026,.012),(.26,0,.031),steel,.001)
        for i in range(12):
            B((.01,.034,.009),(.158+i*.019,0,.039),park,.001)
        for s in S:
            for i in range(7):
                B((.023,.005,.014),(.171+i*.032,s*.029,.002),tyre,.002)
        sleeve(.37,.385,.036,park,8)
        muzzle(.439,.017,.005)
    if k=='12ga':
        sleeve(.13,.396,.024,park)
        sleeve(.12,.389,.021,black,z=-.05)
        sleeve(.273,.348,.031,drab,z=-.05)
        for i in range(6):sleeve(.28+i*.011,.284+i*.011,.033,black,16,-.05)
        B((.024,.041,.081),(.371,0,-.026),black,.003)
        sleeve(.382,.399,.022,steel,16,-.05)
        muzzle(.392,.028,.011)
    if k=='762':
        sleeve(.104,.599,.017,park)
        shroud=tube(.038,.034,.271,(.41,0,0),black,'X',24,0)
        # Pierce the jacket with two staggered rows of real bores.
        for i in range(8):
            for a in ['Y','Z']:
                cut(shroud,C(.010,.12,(.294+i*.032+(.013 if a=='Z' else 0),0,0),None,a,10,0))
        for a in [.267,.539]:sleeve(a,a+.015,.041,park)
        muzzle(.572,.023,.007)
    if k=='50':
        sleeve(.108,.822,.024,black,32)
        sleeve(.137,.373,.044,park,24)
        for i in range(9):sleeve(.319+i*.012,.325+i*.012,.047,black)
        sleeve(.395,.478,.033,park)
        sleeve(.77,.808,.03,park,8)
        brake=B((.118,.086,.074),(.861,0,0),park,.008,seg=2)
        cut(brake,C(.014,.144,(.87,0,0),None,'X',20,0))
        for i in range(3):cut(brake,B((.018,.13,.039),(.83+i*.032,0,0),None,0))
    if k=='40mm':
        sleeve(.245,.405,.061,park,32)
        sleeve(.277,.323,.073,black,12)
        for i in range(5):sleeve(.329+i*.012,.334+i*.012,.067,drab)
        muzzle(.391,.069,.031)
    for a in [x-.031,x-.023] if k not in ['50','40mm'] else []:
        sleeve(a,a+.003,{'9mm':.0245,'556':.0174,'12ga':.0285,'762':.0235}[k],park)
    if k=='40mm':sleeve(.402,.412,.07,band)

def head(k):
    L,x,col=SPEC[k]
    band=mat('ID '+k,col,.54,edge=.0007,scale=6,wear_amt=.41,dirt_amt=.29,patina=.18)
    receiver(k,x-L,band)
    feed(k,band)
    if k in ('762','50','40mm'):
        for s in S:
            for z in [-.096,.033]:
                hexcap((.195+s*.05,-.117,z),'Y',-1,.005)
        if k=='40mm':
            for i in range(10):
                a=i*pi/5
                y,z=.093*cos(a),-.044+.093*sin(a)
                hexcap((.274,y,z),'X',1,.007)
        else:
            w=.195 if k=='50' else .136
            for i in range(4):
                B((.008,.102,.012),(.144+i*.028,-.057,.047),park,.001)
            for s in S:
                B((.009,.024,.11),(.121+w,-.055+s*.037,-.042),park,.002)
    if k=='9mm':
        B((.074,.065,.024),(-.117,0,.07),drab,.003)
        for i in range(3):B((.057,.047,.005),(-.117,0,.084+i*.009),park,.001)
    if k=='556':
        B((.104,.072,.029),(.152,0,-.027),drab,.004)
        for px in [.191,.211,.23]:
            B((.007,.059,.035),(px,0,-.142),park,.001,(0,-.56,0))
    # Retaining clips on the open side of the indicator, raised strip on
    # the long counterweight. A shorter bezel leaves the 5.56 tips exposed.
    if k in ('50','762','40mm'):
        for t in S:
            if k=='40mm':
                B((.008,.012,.135),(.192+t*.049,-.15,-.033),black,.001)
            else:
                B((.008,.012,.095),(.119+(.0975 if k=='50' else .068)+t*(.07 if k=='50' else .037),-.14,-.033),black,.001)
    if k in ('50','762'):
        B((L-x-.173,.057,.013),((x-L-.115)/2,0,.069),park,.002)
        for t in S:
            B((.035,.144,.017),(x-L+.081,0,.051*t),drab,.002)
    if k=='9mm':
        for t in S:
            B((.008,.056,.091),(-.117+t*.02,0,.163),park,.001)
    front(k,x,band)
    a=at_pin(k)
    assert abs(max(v.co.x for v in a.data.vertices)-x)<1e-5
    assert abs(min(v.co.x for v in a.data.vertices)-(x-L))<1e-5
    return a

def build():
    init_rig()
    b=base()
    assert abs(b.dimensions.x-.46)<1e-5 and abs(b.dimensions.y-.46)<1e-5
    y=fork()
    heads={k:head(k) for k in SPEC}
    c,d=kits()
    all_parts=[b,y,*heads.values(),c,d]
    for k in SPEC:
        count=sum(len(o.data.polygons) for o in [b,y,heads[k],c,d])
        print('TIER3',k,count,flush=True)
        assert count<=35000,(k,count)
    def show(a,group,full,close):
        if '--all' not in sys.argv and a.name[5:] not in sys.argv:return
        for o in all_parts:o.hide_render=o not in group
        deliver(group,a.name,full,close,35000,[a.name])
    show(b,[b],dict(yaw=-39,pitch=31),dict(yaw=-24,pitch=22,focus=(.073,-.135,.061),focus_radius=.114))
    show(y,[b,y],dict(yaw=-39,pitch=24),dict(yaw=-22,pitch=14,focus=(0,-.096,.258),focus_radius=.135))
    for k,a in heads.items():
        close=(.025,-.035,.385) if k=='9mm' else (.165,-.064,.306)
        show(a,[b,y,a],dict(yaw=-27,pitch=17,fill=1.045),
             dict(yaw=-43,pitch=21,focus=close,focus_radius=.209 if k!='50' else .224))
    for a,group in [(c,[b,y,heads['556'],c]),(d,[b,y,heads['556'],c,d])]:
        show(a,group,dict(yaw=-31,pitch=19,fill=.976),
             dict(yaw=-47,pitch=19,focus=(-.006,-.064,.365),focus_radius=.158))

if __name__=='__main__':build()
