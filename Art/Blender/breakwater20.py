"""Wrong Caliber | Breakwater
py breakwater20.py maps     # local FBX map cache, Pillow
blender -b -t 16 --factory-startup -P breakwater20.py -- build
blender -b -t 16 --factory-startup -P breakwater20.py -- render [phase-01 hero-20 ...] [draft]
py breakwater20.py plates
Deck dimensions exclude deployed ramps, blades, gun overhang and external gear.
All variants use metres. +X bow, -Y starboard. No handlers, external libraries or add-ons.
"""
import sys,os,math,random,json,tempfile
from math import tau
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
art=here.parent
out=art/'Concepts'/'Breakwater20'
tmp=Path(tempfile.gettempdir())/'WC-BW20'
maps=tmp/'maps'
for p in (out,tmp,maps):p.mkdir(exist_ok=True,parents=True)
names=['Seaworthy, technically','The first line','Full circle','Back in business','Corner office',
       'The splice','Bigger mouth','Second lane','Savings account','Finders, keepers',
       'Outriggers','Gun stations','A room with a view','Manufactory','Upstairs',
       'Something from the middle','No moving parts','The argument','Lighter than it looks','Breakwater']
acts=['Salvage','The works','The town','The centre']
sizes=[(24,16),(36,20),(48,33),(60,40)]
file=out/'breakwater-20-phases.blend'
def cache_maps():
    from PIL import Image
    keys='Cart_Body Cart_Steer Cart_Wheel City_Shoe City_House City_Panel City_Depot City_Pad City_Stand City_Bench City_Trunk City_Trunk_Surface Auto_Base Auto_Yoke Auto_50 Auto_Kit2 Auto_Kit3 Courier_Bin Dress_Generator Dress_Crates Dress_Coil Dress_Tarp Container BeltTile BeltTile_Surface BeltTurn BeltTurn_Surface BeltGate BeltGate_Arm BeltGate_Lens Ground_Yard PileGround_L2 Pile_L2 Pile_L1 Ruin_A Ruin_B Ruin_C Water_Tower'.split()
    keys+=['EmpWater_'+k for k in ('Mount','Gun','Yoke','Barrel','Belt')]
    for k in keys:
        for src in (art/'Export'/k).glob('T_*.png'):
            dst=maps/src.name
            if dst.exists() and dst.stat().st_mtime>=src.stat().st_mtime:continue
            lim=1024 if k in ('City_House','City_Shoe','City_Depot','Cart_Body','Ground_Yard','PileGround_L2','BeltTile') else 512
            if 'Metallic' in src.name or 'Roughness' in src.name:lim//=2
            with Image.open(src) as im:
                im.thumbnail((lim,lim),Image.Resampling.LANCZOS);im.save(dst,compress_level=3)
if __name__=='__main__' and 'maps' in sys.argv:
    cache_maps();sys.exit()


if 'plates' not in sys.argv:
    import bpy
    from mathutils import Matrix as M, Vector as V
    from math import cos,sin,pi,tau,atan2,ceil,radians
    from bpy_extras.object_utils import world_to_camera_view
    sys.path.insert(0,str(here))
    import types
    # landship is also a command-line entry point. Load the kit without executing its batch.
    src=(here/'landship.py').read_text(encoding='utf-8-sig')
    kit=types.ModuleType('landship');kit.__file__=str(here/'landship.py')
    src=src.split('\nallviews=')[0].replace('for path in (dest,work):path.mkdir(parents=True,exist_ok=True)','')
    exec(compile(src,kit.__file__,'exec'),kit.__dict__)
    ls=kit
    B,C,rod,beam,rail,sign,at,place,lamp,floor,Z,S,R=map(vars(ls).get,'B C rod beam rail sign at place lamp floor Z S R'.split())
    cmd=ls.args
    ls.studio=False
    def local_maps(o,k):
        m=bpy.data.materials.new('Steelworks / '+k);m.use_nodes=True;t=m.node_tree
        bs=t.nodes.get('Principled BSDF')
        for key,sock in [('BaseColor','Base Color'),('Roughness','Roughness'),('Metallic','Metallic'),('Normal','Normal')]:
            name='T_'+k+'_'+key+'.png';path=maps/name
            n=t.nodes.new('ShaderNodeTexImage')
            n.image=bpy.data.images.load(str(path if path.exists() else art/'Export'/k/name),check_existing=True)
            if key!='BaseColor':n.image.colorspace_settings.name='Non-Color'
            if key=='Normal':
                q=t.nodes.new('ShaderNodeNormalMap');t.links.new(n.outputs[0],q.inputs[1]);n=q
            t.links.new(n.outputs[0],bs.inputs[sock])
        o.data.materials.clear();o.data.materials.append(m)
    ls.io.apply_maps=local_maps
    # Same articulated pitch line and hub moulds, with variable gauge and bogie count.
    tracks_src=src[src.index('def tracks('):src.index('def gun(')]
    tracks_src=tracks_src.replace('def tracks(D):','def running(n,cx,gauge):').replace('n={1:31,2:19,3:72}[D];','').replace('cx={1:[-8.9,8.9],2:[-11,0,11],3:[0]}[D]','').replace('11.26*s','gauge*s').replace('s*9.57','s*(gauge-1.69)')
    tracks_src=tracks_src.replace('if studio:\n                    pad.name','pad["run"] = (x,y,i,pitch,L)\n                if studio:\n                    pad.name')
    exec(tracks_src,ls.__dict__)
def finish(name,start,end,kind='Hull'):
    # Each switch controls a collection instance. Source geometry remains shared between phases.
    global seq
    ls.flush('unit')
    obs=ls.parts.pop('unit',[])
    if not obs:return
    seq+=1
    key='%02d.%03d  %s'%(start,seq,name)
    c=bpy.data.collections.new(key)
    if any(o.type=='FONT' for o in obs):
        bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for o in obs:
        if o.type=='FONT':
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
            a=bpy.data.objects.new('Stamp '+o.name,me);a.matrix_world=o.matrix_world.copy()
            if not me.materials:me.materials.append(o.data.materials[0])
            bpy.data.objects.remove(o,do_unlink=True);o=a
        else:sc.collection.objects.unlink(o)
        c.objects.link(o)
    for f in range(start,end+1):
        o=bpy.data.objects.new(name,None);o.instance_type='COLLECTION';o.instance_collection=c
        o.empty_display_size=.26;o['system']=kind;o['phase']=f
        if f>=19 and kind=='Pads':o.location.z=.34
        if f>=19 and kind not in ('Ground','Reference','Ramp','Intake','Pads','Lift'):o.location.z=2.4
        phases[f].objects.link(o)
        for t in (f-1,f,f+1):
            for k in ('hide_viewport','hide_render'):
                setattr(o,k,t!=f);o.keyframe_insert(data_path=k,frame=t)
    print('Block',key,len(obs),flush=True)
def axis(p,a):
    return lambda x,y,z:at(p,a,(x,y,z))
def hoop(p,r,d,k='iron',a=0,steps=32,start=0,end=tau):
    q=axis(p,a)
    for i in range(steps):
        u=start+(end-start)*i/steps;v=u+(end-start)/steps
        beam(q(r*cos(u),r*sin(u),0),q(r*cos(v),r*sin(v),0),d,k)
def gear(p,r,k='orange',axis='Y'):
    x,y,z=p
    for a,h,m in [(1,.24,'iron'),(.94,.277,k),(.76,.31,'shadow'),(.35,.37,'steel'),(.22,.44,'rust')]:C(p,r*a,r*h,m,axis,32)
    for j in range(16):
        t=j*tau/16
        B((x+sin(t)*r,y,z+cos(t)*r),(.21*r,.21*r,.22*r),'steel',(0,t,0))
        if j%2==0:B((x+sin(t)*r*.58,y,z+cos(t)*r*.58),(.12*r,.35*r,.58*r),k,(0,t,0))
def steelwork():
    # A clear slot down the stern centre, with the old side opening plated over.
    g=[5.75,7.12,12.55,15.9][act]
    n=[13,19,40,52][act];centres=[[-6.35,6.35],[-11.3,0,11.3],[-10.8,10.8],[-13.9,13.9]][act]
    ls.running(n,centres,g)
    finish('Drive • linked shoes',lo,hi,'Pads')
    floor(-2.06,0,4.2,2*A-4.12,2*W,'slate')
    floor(A-2.06,0,4.2,4.12,6.74,'slate')
    for s in S:
        floor(A-2.06,s*(W+5.43)*.5,4.2,4.12,W-5.43,'slate')
        for t in S:
            B((A-2.06,s*4.4+t*1.019,4.208),(4.12,.12,.016),'yellow')
    
    for s in S:
        B((-1.8,s*g,3.46),(2*A-4.6,3.18,.73),'iron',None,.075)
        B((-1.8,s*(g-1.74),2.42),(2*A-5.2,.48,1.96),'patina',None,.06)
        for j in range(3):C((0,(g-2.04)*s,1.8+j*.38),.134,2*A-2,'rust','X')
        for j in range(0,2*A,2):
            x=j+1-A
            B((x,s*(W-.15),3.62),(1.98,.38,.95),'con',None,.064)
            for t in S:
                B((x+t*.826,s*(W+.04),3.62),(.099,.113,.94),'iron')
                for z in (3.3,3.94):C((x+t*.826,s*(W+.102),z),.044,.062,'steel','Y',6)
            B((x,s*(W-.1),4.063),(1.99,.28,.143),'shadow')
            if j%6==0:ls.stripes((x,s*(W+.062),4.044),1.81,.17,0 if s<0 else pi)
            else:lamp((x,s*(W+.098),3.64),0 if s<0 else pi)
        for j in range(0,2*A,4):
            x=j+2-A
            beam((x,s*g,3.32),(x,s*(W-.16),3.78),.28,'iron')
        # Diesel louvres on the original nose block.
        for j in range(2):
            y=s*(.75+j*1.5)
            B((A-.25,y,2.52),(.51,1.48,2.48),'iron',None,.03)
            B((A+.013,y,2.52),(.055,1.28,1.78),'shadow')
            for i in range(9):B((A+.062,y,1.78+i*.18),(.13,1.22,.079),'slate',(0,.34,0))
        for x in (-A,A):
            for j in range(ceil((W-3.1)/2)):
                y=s*(3.1+(j+.5)*(W-3.1)/ceil((W-3.1)/2))
                if x>0 and abs(y)<6.1:continue
                B((x*.989,y,3.55),(.41,(W-3.1)/ceil((W-3.1)/2)-.036,1.08),'con',None,.04)
                lamp((x+math.copysign(.17,x),y,3.57),math.copysign(pi/2,x),x<0)
    B((2.8,0,2.55),(2*A-7,6.12,2.5),'iron',None,.09)
    # Number board bolted to the same two radiator castings in each refit.
    sign('01   /   BREAKWATER',(A+.18,0,3.635),5.73,.855,pi/2,'shadow')
    for t in S:
        ls.stripes((A+.18,t*2.2,3.025),1.46,.238,pi/2)
        lamp((A+.21,t*2.47,2.62),pi/2)
    floor(-A+3,0,.92,6,6.45,'slate')
    B((-A+5.94,0,2.37),(.2,6.24,2.91),'teal')
    for s in S:
        B((-A+3,s*3.14,2.38),(6,.26,2.98),'iron')
        B((-A+.02,s*3.14,2.38),(.32,.39,2.98),'yellow')
        for j in range(5):B((-A-.15,s*3.14,1.19+j*.529),(.044,.396,.243),'shadow')
        for j in range(3):
            x=-A+1+2*j
            B((x,s*2.99,2.44),(1.93,.075,2.53),'patina')
            B((x,s*2.91,3.3),(1.57,.123,.07),'white')
            B((x,s*2.32,.926),(1.76,.097,.012),'yellow')
    sign('01   /   KEEP CLEAR',(-A-.15,0,3.93),5.87,.5,-pi/2)
    ls.light((-A+2,0,3.67),(-A+2,0,1.0),230,2.6)
    for side in S:
        ls.light((0,side*(W+4.62),3.02),(0,side*g,1.6),163,5.1,(.69,.83,1))
    finish('Breakwater • concrete, plate and dry bay',lo,hi)
def intake(three,f,e,lift=0):
    for y in ([-4.4,0,4.4] if three else [-4.4,4.4]):
        x=A+(.81 if y==0 else .32)
        place('City_Shoe',(x,y,1.6))
        # Trunks rise inside the hull to an open metering throat.
        for t in S:
            rod((x,y+1.72*t,1.59),(A-1.3,y+1.72*t,3.36+lift),.165,'iron')
        if not three or y:
            ls.slope((x,y,1.64),(A-4.13,y,4.65+lift if act else 4.421),1.72,True)
        else:
            B((A+.55,0,1.59),(1.08,3.7,.62),'slate',None,.082)
            if lift:rod((A+.68,0,1.76),(A-.451,0,4.25),.387,'iron')
    if three:
        for s in S:
            u=V((A+4.62,6.54*s,1.29));v=V((A+.37,(W+.3)*s,1.29));a=atan2((v-u).y,(v-u).x)
            for z,d,k in [(-1.07,.26,'steel'),(-.42,1.06,'yellow'),(.56,.89,'yellow'),(1.12,.21,'iron')]:
                B((u+v)/2+Z*z,((u-v).length,.47,d),k,a,.052)
            count=ceil((v-u).length/1.43)
            for j in range(count+1):
                p=u.lerp(v,j/count)
                B(p,(.16,.58,2.41),'iron',a,.024)
                if j%3==0 or j==count:rod(p,(A-.27,p.y*.95,3.6+lift),.16,'patina')
                if j<count:
                    q=u.lerp(v,(j+.5)/count)
                    ls.stripes(q+V((.26*abs(sin(a)),-.26*cos(a)*s,.53)),(v-u).length/count*.69,.42,a+(pi if s<0 else 0))
    finish('Three shoes and swept wings' if three else 'Twin yellow shoes',f,e,'Intake')
def home():
    # Short hinged apron, then full unloading ramp. Stair lands in a rail opening.
    f=max(4,lo)
    if act==0:
        B((-A-.14,0,1.43),(.24,5.97,1.08),'patina')
        ls.stripes((-A-.28,0,1.83),5.62,.23,-pi/2)
        finish('Garage • folding sill',1,3)
    for begin,end,h in ([(f,hi,0)] if act<3 else [(16,18,0),(19,20,2.4)]):
        lng=5.8+h*1.45;drop=.92+h
        rot=M.Rotation(-atan2(drop,lng),3,'Y')
        def q(x,y,z):return V((-A-lng/2,y,drop/2))+rot@V((x,0,z))
        L=math.hypot(lng,drop)
        B(q(0,0,-.104),(L,5.96,.2),'orange',rot,.03)
        for s in S:
            B(q(0,1.43*s,.007),(L,2.72,.032),'slate',rot)
            B(q(0,2.92*s,.052),(L,.153,.18),'yellow',rot)
            for i in range(20):B(q((i-9.5)*L/20,s*1.43,.054),(.073,2.58,.052),'iron',rot)
            hinge=V((-A,3*s,3.3+h));foot=q(-L*.22,s*3,.065)
            rod(hinge,foot,.057,'steel')
            rod(hinge,hinge.lerp(foot,.57),.115,'orange')
            for endpt in (hinge,foot):C(endpt,.148,.27,'iron','Y',16)
        B((-A-lng,0,.052),(.39,5.99,.11),'steel')
        ls.stairs((-A,-4.46,H+h),1.42*(H+h),H+h,ceil((H+h)/.18),1.64)
        for s in S:
            p=V((-A-1.92,s*5.64,1.01));q1=V((-A-.37,s*(W+.11),1.01))
            a=atan2((q1-p).y,(q1-p).x)
            for dz,d,k in [(-.84,.22,'steel'),(.02,1.53,'yellow'),(.87,.19,'iron')]:
                B((p+q1)/2+Z*dz,((q1-p).length,.346,d),k,a,.04)
            for j in range(ceil(W-5)+1):
                pt=p.lerp(q1,j/ceil(W-5));B(pt,(.14,.45,1.92),'iron',a)
                if j%3==0:rod(pt,(-A+.24,pt.y,3.56+h),.143,'iron')
        finish('Ramp • scraper, reverse wings, boarding stair',begin,end,'Ramp')
    for t in S:
        y=-4.46+t*.88
        B((-A+.56,y,H+.58),(1.09,.13,1.16),'teal')
        lamp((-A-.06,y,H+1.14),-pi/2)
    for s in S:
        x=-A+2.34;y=s*(W-.47)
        for z,r,k in [(1.29,.112,'steel'),(2.72,.074,'yellow')]:C((x,y,H+z/2),r,z,k)
        B((x,y,H+2.77),(.72,.93,.43),'iron',None,.05)
        for a in (-pi/2,pi/2):lamp((x+sin(a)*.39,y,H+2.77),a,a>0)
        C((x,y,H+3.14),.159,.3,'stop')
    finish('Gate and reversing floods',f,hi)


def ammos():
    # Open cassettes carry only one cartridge type. Repeated hand-built one metre lengths.
    for i,(r,l,k,count) in enumerate([(.012,.138,'brass',15),(.009,.081,'brass',19),(.021,.212,'steel',11)]):
        def load():
            for j in range(count):
                x=(j-(count-1)*.5)/count
                for h in (-1,0,1):
                    if h==0 and i==2:continue
                    y=h*.192
                    C((x,y,r),r,l*.71,k,'Y',8,r*.88)
                    C((x,y+l*.43,r),r*.71,l*.19,'copper','Y',8,.001)
                    C((x,y-l*.34,r),r*1.09,.007,'red' if i==1 else 'brass','Y',8)
        ls.template('Rack '+str(i),load)
        for mag in (False,True):
            def tray():
                B((0,0,.4),(.998,.64,.13),'iron')
                B((0,0,.526),(1,.592,.078),'shadow')
                for s in S:
                    B((0,s*.324,.54),(.998,.066,.205),'patina')
                    B((0,s*.326,.65),(.998,.068,.027),'arc' if mag else ['yellow','orange','cream'][i])
                    for j in S:
                        B((j*.35,s*.261,.18),(.075,.091,.36),'slate')
                        C((j*.35,s*.36,.518),.047,.039,'steel','Y',8)
                if not mag:
                    for j in range(6):B(((j-2.5)/6,0,.572),(.014,.58,.016),'steel')
                else:
                    for j in S:B((0,j*.195,.58),(.97,.033,.022),'arc')
            ls.template('Mag'+str(i) if mag else 'Chain'+str(i),tray)
def edge(i,f,e,mag=False,short=False):
    # Nested quarter circles share one centre and meet full length straight modules.
    dx=A-3.0;dy=W-3.0;rad=.55+.79*(lanes-1-i)
    cx=dx-.55-.79*(lanes-1);cy=dy-.55-.79*(lanes-1)
    if short:cx=5
    for side,(p,a,dist) in enumerate([((0,-cy-rad,H),0,cx),((cx+rad,0,H),pi/2,cy),((0,cy+rad,H),pi,cx),((-cx-rad,0,H),-pi/2,cy)]):
        if short and side:continue
        q=axis(p,a);N=int(2*dist)
        for j in range(N):
            x=j+.5-N/2
            place(('Mag' if mag else 'Chain')+str(i),q(x,0,0),a)
            place('Rack '+str(i),q(x,0,.794 if mag else .583),a)
            if j%6==2:
                sign(['A   /   .50','B   /   .30','C   /   20 mm'][i],q(x,-.382,.41),.93,.206,a,'shadow','cream')
            if mag and j%4==2:
                for s in S:
                    B(q(x,s*.33,.82),(.128,.098,.532),'orange',a)
                    B(q(x,s*.268,.881),(.103,.029,.269),'arc',a)
                B(q(x,0,1.08),(.123,.77,.087),'iron',a)
        for s in S:
            l=dist-N/2
            if l>.001:B(q(s*(N/2+l*.5),0,.498),(l,.685,.192),'iron',a)
        if short:
            for t in S:C(q(t*dist,0,.445),.149,.76,'steel',R(a)@M.Rotation(pi/2,3,'X'))
        else:
            def pt(u,r,z):return q(dist+r*sin(u),rad-r*cos(u),z)
            for j in range(16):
                b=j*pi/32;c=b+pi/32
                u=pt(b,rad,.474);v=pt(c,rad,.474)
                B((u+v)/2,((v-u).length*1.13,.66,.212),'iron',a+(b+c)/2)
                for t in S:beam(pt(b,rad+.316*t,.614),pt(c,rad+.316*t,.614),.056,'arc' if mag else 'yellow')
    finish(['A • .50','B • .30','C • 20 mm'][i]+(' / induction' if mag else ' / edge conveyor'),f,e,'Belt')
def service(x,y,s,first,last):
    # Receiver under the jacket, armour shoulders well outboard of walking centreline.
    a=0 if s<0 else pi;q=axis((x,y,H),a)
    C(q(0,0,-.15),.676,.313,'iron','Z',24)
    C(q(0,0,.493),.475,.986,'teal','Z',24)
    C(q(0,0,.776),.488,.133,'yellow','Z',24)
    for k in ('Auto_Base','Auto_Yoke','Auto_50','Auto_Kit2','Auto_Kit3'):
        place(k,q(0,0,.987 if k in ('Auto_Base','Auto_Yoke') else 1.287),a-pi/2)
    for u in S:
        B(q(.44*u,-.13,.661),(.122,.793,1.312),'iron',a,.035)
        B(q(.44*u,-.16,1.216),(.14,.76,.138),'yellow',a)
    finish('Hand station • '+str(s),first,last,'Gun')
    f=max(first,2 if s<0 else 3)
    if f<=last:
        feed(q,a,2.61)
        finish('Underfloor pickup '+str(s),f,last,'Gun')
def feed(q,a,d):
    B(q(0,d*.5,-.085),(.419,d,.185),'patina',a)
    for t in S:B(q(.188*t,d*.5,.009),(.038,d,.018),'yellow',a)
    B(q(0,d*.5,.009),(.297,d,.018),'shadow',a)
    for i in range(1,int(5*d)):B(q(0,i*.2,.02),(.3,.029,.022),'steel',a)
    B(q(0,d-.047,.32),(.37,.21,.64),'teal',a)
    B(q(0,d-.047,.657),(.424,.245,.071),'orange',a)
    C(q(0,d-.06,.737),.055,.094,'green')
def ring():
    if not act:
        # Removable inspection bridges over the two intake penetrations.
        for s in S:
            y=s*4.4
            for t in S:B((A-1.693,y+t*.957,4.127),(3.386,.128,.142),'iron')
            for j in range(20):
                x=A-.08465-j*.1693
                B((x,y,4.157),(.136,1.849,.086),'slate')
                for t in S:C((x,y+t*.813,4.205),.024,.012,'steel','Z',8)
            B((A-3.343,y,4.194),(.089,1.936,.022),'yellow')
        finish('Flush bow gratings',3,5,'Ring')
        for s in S:
            for x in [-8.2,8.2]:place('City_Panel',(x,s*7.71,H),s*pi/2)
            rail((-6.6,s*7.88,H),(-.87,s*7.88,H))
            rail((.87,s*7.88,H),(6.6,s*7.88,H))
            for x in [-10,10]:ls.stripes((x,s*8.09,3.79),2.87,.335,0 if s<0 else pi)
        finish('Short side walks • original shields',1,2)
    for side,(p,a,dist) in enumerate([((0,-W,H),0,A),((A,0,H),pi/2,W),((0,W,H),pi,A),((-A,0,H),-pi/2,W)]):
        q=axis(p,a)
        if act:
            w=3.5+.79*(lanes-1)
            L=dist*2-(w*2 if side%2==0 else 0)
            d=L/2
            floor(*q(0,w/2,0),*((L,w) if side%2==0 else (w,L)),'deck')
            for j in range(ceil(L/3)):
                x=-d+(j+.5)*L/ceil(L/3)
                B(q(x,w-.19,-1.275),(.24,.242,2.19),'iron',a)
                beam(q(x,w-.18,-2.07),q(x,.29,-.362),.214,'slate')
                B(q(x,w/2,-.42),(.221,w,.18),'patina',a)
                if act>=2:
                    B(q(x,.14,-1.21),(L/ceil(L/3)-.055,.514,1.207),'con',R(a)@M.Rotation(.24,3,'X'),.062)
                    for t in S:B(q(x+t*.38*L/ceil(L/3),-.14,-1.21),(.138,.135,1.32),'iron',R(a)@M.Rotation(.24,3,'X'))
        for j in range(ceil(dist)):
            x=-dist+(j+.5)*dist*2/ceil(dist)
            B(q(x,0,-.294),(dist*2/ceil(dist)-.017,.18,.565),'teal',a,.023)
            B(q(x,-.037,-.071),(dist*2/ceil(dist)-.024,.16,.069),'steel',a)
            if j%4==1:lamp(q(x,-.137,-.33),a,side==3)
            elif j%4==3:ls.stripes(q(x,-.112,-.314),1.6,.255,a)
        for d in (.94,2.32):
            B(q(0,d,.008),(2*dist-2*d,.083,.016),'yellow',a)
        stops=[(-dist+1.926,0),(dist-1.926,0)]
        if side%2==0:stops.append((0,.77))
        if side==3:stops.append((4.46,.928))
        if act>=2:
            pos=dist*(.63 if side%2==0 else .476)
            for t in S:stops.append((pos*t,1.08))
        stops.sort()
        for (x,r),(y,t) in zip(stops,stops[1:]):
            if y-t>x+r:rail(q(x+r,.101,0),q(y-t,.101,0),'yellow')
        if act==0:
            for x in (-dist*.6,dist*.6):
                B(q(x,.132,.42),(2.14,.142,.84),'patina',a,.025)
                ls.stripes(q(x,.044,.61),1.91,.253,a)
    finish('Continuous promenade',max(lo,3),hi,'Ring')
    if not act:
        for s in S:
            for t in S:
                rail((s*(A-.1),t*(W-1.93),H),(s*(A-.1),t*(W-.1),H))
                rail((s*(A-1.93),t*(W-.1),H),(s*(A-.1),t*(W-.1),H))
        rail((-A+.1,-5.39,H),(-A+.1,-3.53,H))
        finish('Hinged corner rails',3,3,'Ring')
        for s in S:
            for t in S:
                rail((s*(A-.1),t*(W-1.93),H),(s*(A-.1),t*(W-.1),H))
                rail((s*(A-1.93),t*(W-.1),H),(s*(A-.1),t*(W-.1),H))
        finish('Open stair landing',4,4,'Ring')
    if act==2:
        for axisn in range(4):
            Y=[-W,A,W,-A][axisn];D=A if axisn%2==0 else W
            q=axis((0,Y,H) if axisn%2==0 else (Y,0,H),axisn*pi/2)
            for u in S:
                x=u*D*(.63 if axisn%2==0 else .476)
                rail(q(x-1.08,.1,0),q(x+1.08,.1,0))
        finish('Socket gates',11,11,'Ring')
    for s in S:service(0,s*(W-.39),s,lo,hi)
    if act==0:edge(0,2,2,short=True)
    for i in range(lanes):
        f=max(lo,[3,8,14][i])
        if f<=min(hi,16):edge(i,f,min(hi,16))
        if act==3:edge(i,17,20,True)
def tubs():
    for s in S:
        for t in S:
            x=t*(A-.41);y=s*(W-.41);a=atan2(s,t)+pi/2
            q=axis((x,y,H),a)
            for r,z,h,k in [(1.62,-.52,1.04,'patina'),(1.67,-.79,.189,'yellow'),(1.694,-.18,.17,'iron'),(1.54,.03,.069,'deck'),(.67,.207,.301,'iron')]:C(q(0,0,z),r,h,k,'Z',32)
            for j in range(-4,5):
                b=j*.304
                B(q(1.49*sin(b),-1.49*cos(b),.478),(.444,.144,.89),'teal',a+b,.036)
                B(q(1.49*sin(b),-1.49*cos(b),.93),(.453,.19,.067),'yellow',a+b)
            for k in ('Mount','Yoke','Gun','Belt','Barrel'):
                place('EmpWater_'+k,q(0,0,.36 if k in ('Mount','Yoke') else 1.31),a-pi/2)
            for j in S:
                B(q(.69*j,-.544,.81),(.508,.226,1.136),'iron',a,.033)
                B(q(.69*j,-.67,1.16),(.383,.06,.209),'cream',a)
        # Cantilevered sentries have a clear vertical shot outside the shoes.
        for x in [-A*.58,A*.58]+([0] if act>0 else []):
            q=axis((x,s*W,H),0 if s<0 else pi)
            B(q(0,-.5,-.38),(.87,1.49,.33),'iron')
            C(q(0,-1.02,-.744),.435,.739,'orange')
            C(q(0,-1.02,-1.09),.461,.196,'shadow')
            for t in S:
                rod(q(.187*t,-1.02,-1.12),q(.187*t,-1.49,-2.04),.093,'iron')
                rod(q(.187*t,-1.46,-1.98),q(.187*t,-1.61,-2.28),.072,'steel')
            B(q(0,-1.316,-1.04),(.26,.291,.14),'stop')
    finish('Corner tubs • M1917 and downfire',max(5,lo),hi,'Gun')
def guts():
    # Keep the dispatch hut on the original bow above the louvres.
    z=H if act==0 else H+1.31
    x=A-6.44 if act==0 else A-7.22
    if act:
        floor(x,0,z,5.18,8.56,'slate')
        for s in S:
            for t in S:B((x+t*2.29,s*3.76,(z+4.2)/2),(.38,.38,z-4.2),'teal')
            rail((x-2.51,s*4.19,z),(x+2.49,s*4.19,z))
    place('City_House',(x,0,z))
    finish('01 • dispatch',lo,hi,'Roof')
    place('City_Depot',(-1.17 if not act else -A+7.43,0,4.2))
    finish('Original sorting tray',lo,hi,'Plant')
    xx=-1.17 if not act else -A+7.43
    if not act:
        for s in S:
            for j in range(2):place('Courier_Bin',(-5.02-j*1.72,s*1.03,4.2))
    else:
        for s in S:
            place('Courier_Bin',(xx-3.45,s*.72,4.2))
            if act==3:
                for j in range(3):place('Courier_Bin',(xx-1.93+j*1.693,s*3.497,4.2))
    finish('Courier bins',lo,hi,'Plant')
    X1=xx+2.48;X2=A-4.04
    if not act:
        # Feed trunk takes the near side of the little pilot house.
        y=-2.94;X1=-1.08
    else:y=0
    ls.slope((X2,y,4.88),(X1,y,4.88),1.41,True)
    for t in S:
        B(((X1+X2)/2,y+t*.895,5.06),(X2-X1,.139,.342),'yellow')
    for i in range(int((X2-X1)*5)):
        u=X1+i*.2
        B((u,y,5.195),(.039,1.79,.056),'steel')
        if i%6==0:
            for t in S:B((u,y+t*.878,4.63),(.132,.128,.86),'teal')
    for s in S:
        if act:ls.slope((X2,s*4.41,4.68),(X2,s*.82,4.85),1.25,True)
    finish('Mixed trunk • inspection grating',max(lo,2),hi,'Plant')
    for i in range(lanes):
        f=max(lo,[2,8,14][i]);x=[2.53,-3.96,7.27][i] if act else 2.31
        s=[-1,1,-1][i];Y=W-3-.79*i
        # Real-width transfer, segregated by picker. No mixed loads on spurs.
        for t in S:
            B((x+t*.832,y+.44*s,5.142),(.177,1.384,1.881),'teal')
            C((x+t*.832,y+.44*s,6.17),.163,.23,'steel')
        B((x,y+s*.44,6.147),(1.946,1.59,.582),'orange',None,.073)
        B((x,y+s*.44,6.5),(2.05,1.717,.137),'shadow',None,.019)
        C((x,y+s*.44,6.7),.119,.28,'green')
        if act:
            L=Y-1.31-.79*(lanes-1-i)
            ls.slope((x,s,4.84),(x,s*L,4.84),.72,False) if i==0 else beam((x,s,4.755),(x,s*L,4.755),.167,'teal',.66)
            for j in range(2,int(L)+1,2):B((x,j*s,4.414),(.45,.325,.428),'iron')
        else:
            L=4.48;B((x,-4.28,4.76),(.99,1.48,.58),'teal')
        finish('Picker '+str(i+1),f,hi,'Plant')
        if act:
            for start,end in ([(f,hi)] if act<3 else [(16,16),(17,20)]):
                mag=start>=17
                yy=s*(L+.22)
                for t in S:
                    B((x+.65*t,yy,5.84),(.191,.91,3.27),'orange')
                    if mag:B((x+.531*t,yy,5.94),(.064,.77,3.12),'arc')
                for j in range(8):
                    zz=4.83+j*.323
                    B((x,yy,zz),(.97,.65,.076),'arc' if mag else 'yellow')
                B((x,s*(Y+L)/2,H+.42),(1.08,Y-L,.224),'slate')
                if i>0:
                    for t in S:B((x+t*.832,yy,H+1.41),(.158,.527,2.82),'yellow')
                    C((x,yy,H+2.71),.53,1.95,'iron','X',24)
                    for t in S:C((x+t,yy,H+2.71),.386,.092,'orange','X',24)
                    B((x,yy,H+1.63),(1.226,.523,1.961),'teal')
                    for j in range(6):B((x,yy-s*.33,H+.846+j*.291),(1.13,.248,.116),'arc' if mag else 'yellow')
                finish('Induction riser' if mag else 'Bucket elevator',start,end,'Plant')
    if not act:return
    for s in S:
        for i in range(3+act):
            x=-A+5.6+i*(2*A-12)/(2+act)
            y=s*(W-2.12)
            B((x,y,4.9),(2.19,1.52,1.38),'patina',None,.057)
            for j in S:
                gear((x+j*.486,y+s*.816,4.936),.431,'orange' if j>0 else 'teal')
                C((x+.541*j,y,5.677),.277,.286,'steel')
            for j in range(4):B((x-.758+j*.479,y,5.618),(.184,1.478,.097),'iron')
        for i in range(2):
            C((0,s*(W-1.47),4.48+i*.37),.094,2*A-2.4,'rust' if i else 'steel','X')
        for x in [-A+5,0,A-5]:
            ls.light((x,s*(W-4.56),5.91),(x,s*(W-2.04),4.35),97,2.6)
    finish('Diesel banks • reduction gears and pipes',lo,hi,'Plant')


def references():
    # Scale reference belongs on the road, outside the sweep of the wings.
    ls.car((A*.56,-W-3.76,.015),.16);ls.person((A*.56+2.7,-W-3.65,.012))
    finish('1.80 m • scout and driver',lo,hi,'Reference')
    for j in range(19):
        x=A+random.uniform(4.54,6.98);y=random.uniform(-W*.79,W*.87)
        for i in range(24):
            a=random.uniform(0,tau);p=(x+random.uniform(-.74,.74),y+random.uniform(-.56,.56),.017)
            q=axis(p,a);red=random.random()>.55
            C(p,.016,.083 if red else .134,'red' if red else 'brass',R(a)@M.Rotation(pi/2,3,'X'),7)
            C(q(0,.048 if red else .078,0),.016,.024,'brass' if red else 'copper',R(a)@M.Rotation(pi/2,3,'X'),7,.015 if red else .002)
    finish('Loose mixed rounds',lo,hi,'Ground')
def setup():
    global phases,sc,seq,sun
    random.seed(2317);ls.init();sc=ls.sc;seq=0;ls.layer='unit'
    sc.name='Breakwater   /   01 to 20'
    sc.frame_start=1;sc.frame_end=20;sc.render.fps=1;sc.render.fps_base=1;sc.sync_mode='NONE'
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
    ls.mats['black']=ls.mats['shadow'];ls.mats['wood']=ls.mats['cream']
    for name,colour,strength in [('arc',(0.023,.86,1,1),3.4),('hot',(1,.27,.045,1),4.2),('burn',(.35,1,1,1),8.3)]:
        m=ls.mats[name]=bpy.data.materials.new(name);m.use_nodes=True
        bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=colour
        bs.inputs['Emission Color'].default_value=colour;bs.inputs['Emission Strength'].default_value=strength
    for k,m in ls.mats.items():m.diffuse_color=m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value
    ls.templates();ammos()
    phases={}
    for i,name in enumerate(names,1):
        c=phases[i]=bpy.data.collections.new('%02d   %s'%(i,name));sc.collection.children.link(c);c.color_tag='COLOR_0'+str([3,2,4,5][(i-1)//5])
        sc.timeline_markers.new('%02d  %s'%(i,name),frame=i)
    ls.layer='static'
    sun=ls.light((38,-48,57),ls.O,4.1,.164,(1,.851,.696),True);sun.name='Late shift'
    ls.light((-42,39,34),ls.O,1.89,.216,(.68,.82,1),True).name='Sky rim'
    # Low contrast neutral sweep keeps the same lighting and shadow scale throughout.
    g=bpy.data.materials.new('Dry clinker');g.use_nodes=True
    n=g.node_tree.nodes;ln=g.node_tree.links.new;bs=n.get('Principled BSDF')
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.55;noise.inputs['Detail'].default_value=5
    ln(n.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0]);r=n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color=(.23,.246,.243,1);r.color_ramp.elements[1].color=(.34,.35,.33,1)
    ln(noise.outputs[0],r.inputs[0]);ln(r.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.94
    ls.mats['sweep']=g
    B((0,0,-.071),(500,500,.129),'sweep');ls.flush('unit');ls.parts['static'][-1].name='Swept apron'
    sc.render.image_settings.compression=18;sc.cycles.samples=5;sc.cycles.max_bounces=2
    sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=1;sc.cycles.use_adaptive_sampling=False
    sc.view_settings.exposure=.43
def build_act(i):
    global act,A,W,lo,hi,lanes,H
    act=i;lo=5*i+1;hi=lo+4;A=sizes[i][0]//2;W=sizes[i][1]/2;lanes=min(i+1,3)
    H=4.2 if not act else 6.4
    random.seed(142+i)
    steelwork();home()
    if not act:intake(False,1,5)
    elif act==1:intake(False,6,6);intake(True,7,10)
    elif act==2:intake(True,11,15)
    else:intake(True,16,18);intake(True,19,20,2.4)
    ring();guts();tubs();references()
    if act:works()
    if act>=2:town()
    if act==3:centre()
def camera(cam,kind,f):
    i=(f-1)//5;A,W=[d/2 for d in sizes[i]];lift=2.4 if f>=19 else 0
    eye=V((57,-91,48));target=V((0,0,6.32));lens=43
    cam.data.type='ORTHO';cam.data.ortho_scale=86
    if kind=='hero':
        cam.data.type='PERSP'
        target=V((1,-.8,[2.61,6.54,8.33,10.65][i]))
        eye=V((A*2.87,-A*2.83,A*1.327+1.3));lens=[38,39,41,43][i]
    if kind=='stern':
        cam.data.type='PERSP';target=V((-A*.35,0,5.91+lift));eye=V((-A*3.18,-A*1.37,A*.87));lens=38
    if kind=='catwalk':
        cam.data.type='PERSP';eye=V((-4.61,-W+1.79,6.4+lift+1.65));target=eye+V((6.89,.716,-1.35));lens=15
    if kind=='cutaway':
        eye=V((16,-69,93));target=V((1,.8,5.47));cam.data.ortho_scale=108
    cam.location=eye;cam.rotation_euler=(target-eye).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def render(k):
    kind,num=k.split('-');f=int(num);sc.frame_set(f);cam=sc.camera
    camera(cam,kind,f)
    sc.render.resolution_percentage=42 if 'draft' in cmd else 100
    sc.cycles.samples=2 if 'draft' in cmd else (5 if kind=='phase' else 8)
    sc.render.filepath=str((tmp if 'draft' in cmd else out)/(k+'.png'))
    print('SHOT',k,flush=True);bpy.ops.render.render(write_still=True)
def test():
    setup();build_act(0)
    for k in ['phase-01','phase-02','phase-03','phase-04','phase-05','hero-05']:render(k)



def works():
    # Twin rails sit inboard of the walk. Machinery remains visible through the open bays.
    y0=[0,5.12,9.87,12.81][act]
    for s in S:
        y=y0*s
        for j in range(ceil((2*A-10)/4)+1):
            x=-A+5+j*(2*A-10)/ceil((2*A-10)/4)
            B((x,y,5.63),(.365,.412,2.88),'iron')
            beam((x,y,5.5),(x+(-1 if j%2 else 1)*1.71,y,7.08),.177,'patina')
        ls.truss((-A+5,y,7.05),(A-5,y,7.05),1.19,.189,'yellow',int((2*A-10)/1.81))
        B((0,y,8.417),(2*A-9.5,.45,.266),'iron')
        if act==1:
            for j in range(-2,3):
                x=5.5*j
                B((x,s*9.83,5.058),(.211,.2,1.777),'red')
                beam((x,s*9.86,4.23),(x+2.62,s*9.86,5.998),.155,'yellow')
    finish('Welded splice • longitudinal girders',lo,hi,'Roof')
    for s in S:
        # Working stacks are replaced by the core, leaving the feed headers.
        x=-.83;y=s*(3.48 if act==1 else 5.86)
        B((x,y,4.82),(3.07,2.036,1.235),'teal',None,.073)
        for t in S:
            C((x+.687*t,y,5.58),.641,.464,'patina','Z',28)
    finish('Pressure headers',lo,hi,'Plant')
    if act<3:
        for s in S:
            y=s*(3.48 if act==1 else 5.86)
            for t in S:ls.stack(-.83+t*.687,y,5.76,4.37 if t>0 else 5.48)
        finish('Twin diesel pairs',lo,hi,'Roof')
    f=max(9,lo);x=-A+8.77;z=7.63
    floor(x-.73,0,z,8.44,y0*2-.42,'patina')
    for s in S:
        y=s*(3.04 if act==1 else 5.97)
        r=1.815 if act==1 else 2.52
        for t in S:
            B((x+2.41*t,y,5.791),(.53,.61,3.19),'iron')
            rod((x+2.41*t,y,5.92),(x+3.53*t,y,7.36),.139,'orange')
        ls.tower(x,y,z,6.72,r,'teal' if s<0 else 'cream')
        for i in range(2):C((x,y,z+2.47+i*.421),r+.074,.28,'orange','Z',40)
        for j in range(16):
            u=tau*j/16
            C((x+r*cos(u),y+r*sin(u),14.84),.042,1.05,'yellow')
        hoop((x,y,15.34),r,.078,'yellow')
        for t in S:C((x+.35*t,y+s*(r+.19),11.43),.048,7.64,'steel')
        for j in range(23):C((x,y+s*(r+.19),7.87+j*.316),.039,.77,'steel','X')
        sign('B 0'+('1' if s<0 else '2'),(x+r+.053,y,12.11),1.79,1.093,pi/2,'shadow')
        C((x+r+.476,y,9.34),.181,9.73,'rust')
        rod((x+r+.476,y,14.18),(x,y,14.18),.181,'rust')
    # Crane landing pad sits entirely behind the silo tangent.
    px=-A+5.34
    floor(px,0,7.75,5.5,5.6,'slate')
    for s in S:
        B((px-2.33,s*2.42,6.09),(.36,.36,3.52),'iron')
        B((px+2.34*s,0,7.77),(.127,4.88,.036),'yellow')
        B((px,s*2.34,7.77),(4.8,.127,.036),'yellow')
    hoop((px,0,7.79),1.96,.124,'cream')
    ls.text('C',(px,0,7.814),3.83,'cream',0,True)
    finish('Bulk silos • courier landing',f,hi,'Roof')
    if act==1:
        # A pair of high chain elevators gives the lane upgrade a distinct profile.
        for s in S:
            X=-4.12*s;Y=s*4.31
            for t in S:
                B((X+.63*t,Y,7.49),(.207,.86,6.48),'orange',None,.033)
                for z in (5.13,10.39):C((X+.64*t,Y,z),.414,.231,'iron','X',24)
            for j in range(12):
                z=5.38+j*.437
                B((X,Y+s*.413,z),(1.19,.425,.122),'yellow')
                B((X,Y+s*.563,z+.118),(1.14,.135,.184),'patina')
            B((X,Y,10.94),(1.68,1.6,.48),'yellow',None,.058)
            lamp((X,Y+s*.844,10.93),0 if s<0 else pi)
        finish('Highline • paired elevator heads',8,10,'Roof')
    crane(y0)
def crane(y0):
    X=6.85 if act==1 else 8.57
    z=16.63 if act==1 else 19.2
    for s in S:
        y=s*y0
        B((X,y,8.93),(7.26,.853,.68),'red',None,.042)
        for t in S:
            x=X+t*3.056
            C((x,y,8.81),.381,1.06,'iron','Y',24)
            C((x,y,8.81),.234,1.11,'yellow','Y',20)
            beam((x,y,9.04),(X+t*.89,y*.951,z),.562,'red',.56,.043)
            beam((x,y,9.34),(X-t*.84,y*.95,z-.08),.153,'orange')
            B((X+t*.89,y*.95,z+.933),(.502,.52,2.26),'red')
    for s in S:
        x=X+.89*s
        ls.truss((x,-y0-3.28,z),(x,y0+3.28,z),1.94,.326,'red',14)
        rail((x,-y0-3.28,z+2.14),(x,y0+3.28,z+2.14))
        for t in S:
            C((x,t*(y0+3.28),z+3.22),.129,.311,'stop')
            if s<0:continue
            B((X,t*(y0+3.28),z+.93),(2.31,.331,2.37),'red',None,.059)
            ls.stripes((X,t*(y0+3.46),z+.74),2.18,.76,0 if t<0 else pi)
    for j in range(9):beam((X-.9,(y0+3)*(.25*j-1),z),(X+.9,(y0+3)*(.25*j-1),z),.211,'iron')
    sign('PORT   AUTHORITY',(X+.996,0,z+1),7.91,1.41,pi/2,'red')
    # Park the block clear of the future gun's central guideway.
    Y=-y0+.66
    B((X,Y,z-.438),(2.76,2.33,.807),'yellow',None,.08)
    for t in S:
        C((X+t*.87,Y,z-.49),.332,2.58,'iron','Y',20)
        rod((X+t*.66,Y,z-.72),(X+t*.66,Y,z-4.44),.059,'shadow')
        beam((X+t*.63,Y,z-4.89),(X+t*1.31,Y,z-6.14),.292,'orange')
        beam((X+t*1.31,Y,z-6.14),(X+t*.28,Y,z-6.75),.277,'iron')
    B((X,Y,z-4.64),(1.92,1.03,.795),'yellow',None,.079)
    ls.stripes((X,Y-.546,z-4.64),1.77,.551)
    finish('Travel crane • four wheel crosshead',max(lo,10),hi,'Roof')
def biggun(p,a,full=True,crown=False):
    # Turntable is outside the rail. Open back and connecting footplate face the promenade.
    q=axis(p,a)
    for r,z,h,k in [(1.91,-.57,1.12,'patina'),(1.956,-.78,.24,'yellow'),(1.97,-.185,.223,'iron'),(1.86,-.03,.065,'deck'),(1.361,.137,.273,'shadow'),(1.253,.376,.232,'steel'),(1.182,.582,.227,'teal')]:
        C(q(0,0,z),r,h,k,'Z',32)
    for j in range(13):
        u=(j-6)*.305
        B(q(1.754*sin(u),-1.754*cos(u),.517),(.522,.253,1.008),'iron' if crown else 'teal',a+u,.039)
        B(q(1.754*sin(u),-1.754*cos(u),1.027),(.533,.263,.095),'yellow',a+u)
        C(q(1.49*sin(u),-1.49*cos(u),.047),.066,.09,'steel','Z',6)
    B(q(0,.081,1.372),(2.33,2.36,1.48),'slate',a,.151)
    B(q(0,.104,2.17),(2.49,2.257,.167),'patina',a,.048)
    for t in S:
        B(q(t*1.23,-.208,1.48),(.48,2.179,1.68),'con' if full else 'teal',a,.119)
        B(q(t*1.23,-.21,1.921),(.501,2.21,.192),'orange',a)
        C(q(t*1.456,-.641,1.63),.381,.243,'iron',R(a)@M.Rotation(pi/2,3,'Y'),24)
        for j in range(4):B(q(t*.69,.24+j*.196,2.284),(.683,.096,.087),'iron',a)
    C(q(.616,.303,2.349),.412,.211,'iron','Z',24)
    B(q(-.638,-.484,2.432),(.628,.48,.39),'shadow',a,.048)
    B(q(-.638,-.742,2.43),(.512,.062,.179),'arc' if crown else 'light',a)
    L=6.79 if crown else 5.36 if full else 3.98
    for t in S:
        x=t*.5
        def pt(d):return q(x,-d,1.579+d*.102)
        for m,n,r,k in [(.72,1.64,.378,'iron'),(1.56,2.53,.294,'patina'),(2.47,L,.154 if full else .109,'shadow'),(L-.7,L,.241,'steel'),(L-.09,L+.038,.211,'shadow')]:
            rod(pt(m),pt(n),r,k,20)
        for j in range(4):rod(pt(1.47+j*.275),pt(1.59+j*.275),.313,'yellow' if j==2 else 'steel',20)
        for j in range(3):rod(pt(L-.58+j*.163),pt(L-.505+j*.163),.252,'iron',16)
        rod(q(x,-.782,1.197),q(x,-2.417,1.41),.112,'steel')
    sign('20 mm' if full else '.50',q(0,1.296,1.582),1.316,.488,a+pi,'shadow')
def stations(crown=False):
    for s in S:
        for t in S:
            x=t*(A*(.63 if not crown else .455))
            a=pi if s>0 else 0
            if not crown:
                y=s*(W+1.42)
                B((x,s*(W+.52),H-.27),(3.17,2.09,.54),'iron')
                biggun((x,y,H),a,t>0)
                feed(axis((x,s*(W-.04),H),a),a,2.78)
                for u in S:beam((x+u*.947,s*(W-.116),H-2.21),(x+u*.947,y,H-.52),.247,'iron')
            else:
                y=s*(W+1.17)
                for u in S:
                    beam((x+1.26*u,s*(W-.06),H-.44),(x+1.26*u,y,H+4.03),.51,'iron')
                    beam((x+1.26*u,s*(W+.06),H-.14),(x+1.26*u,s*(W+2.17),H+3.79),.275,'patina')
                biggun((x,y,H+4.56),a,True,True)
                # Access platform and ladder along the outboard face. No legs in the walk.
                B((x,s*(W+.12),H+4.42),(3.3,2.12,.28),'patina')
                for t in S:
                    C((x+.397*t,s*(W-.234),H+2.72),.052,5.44,'yellow')
                for j in range(15):C((x,s*(W-.234),H+.287+j*.306),.039,.82,'steel','X')
        if not crown:
            for t in S:
                x=s*(A+1.16);y=t*(W*.476)
                B((s*(A+.41),y,H-.27),(2.27,3.05,.54),'iron')
                biggun((x,y,H),s*pi/2,t<0)
                feed(axis((s*(A-.04),y,H),s*pi/2),s*pi/2,2.78)
    finish('Crown battery' if crown else 'Outboard twin stations',20 if crown else max(12,lo),hi,'Roof' if crown else 'Gun')
def town():
    stations()
    # Plot sockets, air receivers and recirculating rolls in the two new wings.
    for s in S:
        for j in range(3):
            x=-A+11.8+3.11*j;y=s*(W-8.06)
            if s>0 and j>0:continue
            if x>-6:continue
            ls.tower(x,y,4.2,2.34,1.156,'teal')
            for z in (4.62,6.18):C((x,y,z),1.194,.144,'orange','Z',24)
        for x in (A-11.32,A-7.83):
            y=s*(W-8.162)
            B((x,y,4.393),(3.25,3.184,.381),'iron',None,.092)
            for t in S:
                C((x,y+t*.811,5.22),.661,2.75,'teal','X',24)
                for u in S:C((x+u*.977,y+t*.811,5.22),.695,.174,'yellow','X',24)
            for j in range(4):
                rod((x-1.419,y-1.33+j*.87,5.3),(x-1.419,y-1.33+j*.87,6.184),.122,'rust')
        for x in (-A+5.12,A-5.12):
            for t in S:
                B((x+2.172*t,s*(W-7.86),4.216),(.076,5.14,.028),'yellow')
                B((x,s*(W-7.86)+2.57*t,4.216),(4.39,.075,.028),'yellow')
    # Belt-side stamping and recirculation beds. Drop-in cassettes leave service aisles.
    if act==3:
        for s in S:
            for j,x in enumerate((-18.31,-14.48,12.48,16.42)):
                y=5.52*s
                B((x,y,4.452),(3.46,2.675,.499),'iron',None,.09)
                for t in S:
                    B((x,y+1.173*t,5.172),(3.31,.23,1.136),'patina',None,.061)
                    for h in range(3):
                        gear((x+(h-1)*.952,y+1.349*t,5.18),.419,'orange' if h==1 else 'teal')
                for h in range(7):
                    u=x+(h-3)*.436
                    C((u,y,5.364),.19,2.24,'steel','Y',16)
                    for t in S:C((u,y+t*.786,5.364),.212,.122,'rust','Y',16)
                for t in S:
                    B((x+1.417*t,y,5.867),(.193,2.61,.23),'yellow')
                    for k in S:B((x+1.417*t,y+k*1.173,5.709),(.189,.21,.479),'orange')
                C((x+1.41,y+1.172*s,6.067),.089,.214,'green')
            for x1,x2 in [(-23.1,-10.8),(9.92,23.124)]:
                for j in range(3):
                    y=s*(7.861+.314*j)
                    rod((x1,y,4.598),(x2,y,4.598),.113,'rust' if j==1 else 'steel')
                    for u in range(5):C((x1+.51+u*2.567,y,4.598),.158,.089,'patina','X',12)
                    for x in (x1,x2):rod((x,y,4.198),(x,y,4.598),.124,'iron')
            for x in (-16.86,14.36):
                B((x,s*3.24,4.217),(10.96,.087,.028),'yellow')
                for j in range(9):
                    B((x-4.45+1.11*j,s*3.57,4.217),(.36,.117,.029),'cream',s*.41)
        # Transfer pockets in the colour of their dedicated lane.
        for x,s,lane in ((-3.96,1,1),(7.27,-1,2)):
            for j in range(12):
                y=s*(1.698+j)
                place('Rack '+str(lane),(x,y,4.852),s*pi/2)
                for t in S:B((x+t*.353,y,4.89),(.064,.994,.127),'orange' if lane==1 else 'cream')
    finish('Outrigger plant / accumulators and plots',lo,hi,'Plant')
    # Survey tower offset to port: the original low house retains its forward view.
    x=-6.89;y=6.19
    B((x,y,10.471),(5.37,5.42,12.54),'patina',None,.248)
    for z in (5.13,8.54,12.37,16.62):
        B((x,y,z),(5.74,5.76,.24),'iron',None,.039)
        for j in range(5):
            B((x+2.715,y,z-1.78+j*.269),(.138,4.21,.132),'shadow',(0,.16,0))
    for t in S:
        C((x+2.77,y+t*2.034,10.727),.142,11.41,'orange')
        for j in range(7):C((x+2.77,y+t*2.034,6.12+j*1.544),.188,.196,'steel')
    # Service face: split ventilation shutters, caged ladder and salvaged number plate.
    for z in (6.83,10.41):
        B((x+.46,y-2.75,z),(3.31,.134,2.324),'shadow',None,.051)
        for j in range(8):
            B((x+.46,y-2.85,z-.914+j*.261),(3.13,.182,.12),'slate',(.23,0,0))
        for t in S:B((x+.46+1.604*t,y-2.869,z),(.121,.15,2.29),'steel')
    for t in S:C((x-1.87+t*.346,y-3.017,10.436),.046,12.49,'yellow')
    for j in range(40):C((x-1.87,y-3.017,4.433+.308*j),.033,.743,'steel','X')
    for j in range(6):
        hoop((x-1.87,y-3.03,7.45+j*1.715),.488,.054,'yellow',0,10,pi,tau)
    sign('01',(x+.498,y-2.785,14.485),3.34,2.691,0,'teal')
    ls.bridge(x,y,16.79,7.62,7.49,3.29)
    C((x,y,22.19),.194,4.06,'iron','Z',16,.073)
    C((x,y,24.31),.128,.237,'stop')
    for t in S:
        rod((x+t*2.99,y,20.22),(x,y,23.84),.035,'steel')
        B((x,y+t*1.49,22.98),(.59,2.88,.42),'cream',None,.07)
    sign('01',(x+2.82,y,14.153),2.37,1.98,pi/2,'teal')
    finish('Survey mast and pilot tower',max(lo,13),hi,'Roof')
    # Sawtooth press shop. Sides are open below the clerestory.
    x=10.51;y=-5.79;z=7.68
    floor(x,y,z,9.33,5.11,'deck')
    for t in S:
        for j in range(4):
            u=x-4.41+j*2.94
            B((u,y+t*2.36,8.13),(.294,.336,7.86),'red')
            B((u,y+t*2.36,10.92),(.426,.41,.68),'yellow')
        B((x,y+t*2.36,11.997),(9.28,.312,.37),'iron')
    for j in range(3):
        u=x-3.08+j*3.08
        B((u,y,12.756),(3.43,5.29,.155),'patina',(0,-.423,0),.021)
        B((u+1.51,y,12.725),(.14,4.997,1.29),'glass')
        for t in S:
            beam((u-1.55,y+t*2.39,12.09),(u+1.55,y+t*2.39,13.429),.151,'orange')
            B((u,y+t*2.34,11.667),(2.42,.104,.099),'light')
        B((u,y,8.002),(2.018,2.25,.581),'iron',None,.085)
        for t in S:C((u+t*.811,y,9.971),.176,3.715,'steel')
        B((u,y,11.26),(2.093,1.91,1.267),'orange',None,.079)
        C((u,y,10.249),.51,1.23,'steel')
        B((u,y,9.714),(1.847,1.68,.36),'iron')
        ls.stripes((u,y-.882,9.721),1.723,.31)
    sign('TOOL   ROOM',(x,y-2.53,12.016),5.33,.723,0,'red')
    place('City_Bench',(x-3.54,y-1.68,z),pi/2)
    finish('Press hall / assembly',max(14,lo),hi,'Roof')
    for s in S:
        x=-6.04;y=s*(W-5.48)
        for t in S:
            yy=y+t*.59
            for j in range(24):
                u=j*pi/12;v=u+pi/12
                def pt(b,r):return (x+r*cos(b),yy,6.73+r*sin(b))
                beam(pt(u,2.38),pt(v,2.38),.173,'orange')
                if j%3==0:beam(pt(u,.36),pt(u,2.39),.147,'yellow')
                if t==1:C((x+2.16*cos(u),y,6.73+2.16*sin(u)),.163,1.17,'patina','Y',10)
            for k in S:beam((x+1.46*k,yy,4.22),(x,yy,6.73),.236,'iron')
        C((x,y,6.73),.366,1.67,'steel','Y',24)
    finish('Press hall • pocket wheels',max(14,lo),hi,'Plant')
    upstairs()


def upstairs():
    # Dockside high street sits above the port works. Three recovered pitched roofs.
    y=6.04
    floor(6.81,y,10.14,16.78,6.32,'con')
    for t in S:
        for x in (-1.21,3.53,9.16,14.79):
            B((x,y+t*2.91,7.029),(.374,.39,5.64),'iron')
            beam((x,y+t*2.91,8.39),(x+1.26,y+t*2.91,9.944),.226,'patina')
        rail((-1.47,y+t*3.06,10.14),(15.1,y+t*3.06,10.14))
    for j in range(3):
        x=1.312+j*5.21;z=10.14;h=[4.92,3.51,5.17][j]
        B((x,y,z+h*.5),(4.64,3.65,h),['brick','cream','patina'][j],None,.057)
        for s in S:
            B((x+s*1.225,y,z+h+.49),(2.692,4.11,.148),'rust' if j!=1 else 'iron',(0,s*.421,0))
            for i in range(4):
                B((x-1.689+i*1.119,y+s*1.852,z+h-1.35),(.894,.096,1.45),'shadow')
                B((x-1.689+i*1.119,y+s*1.913,z+h-1.35),(.72,.047,1.17),'light' if (i+j)%3==1 else 'glass')
                B((x-1.689+i*1.119,y+s*1.957,z+h-1.35),(.067,.046,1.21),'iron')
            B((x,y+s*1.893,z+.6),(4.7,.175,.194),'con')
            B((x+2.331*s,y,z+1.076),(.066,1.31,2.152),'teal')
        C((x-1.599,y+.746,z+h+.817),.245,1.96,'brick','Z',8)
    # Scout cradle at the forward end with shoe guides and a folding nose stop.
    x=A-5.49;y=6.64
    floor(x,y,8.08,6.37,4.132,'slate')
    for s in S:
        B((x-1.375,y+s*1.79,6.04),(.38,.43,3.78),'patina')
        beam((x-1.375,y+s*1.79,5.62),(x+.61,y+s*1.79,7.82),.266,'iron')
        B((x,y+s*1.166,8.21),(6.241,.206,.26),'yellow')
        C((x+2.744,y+s*1.76,9.05),.128,1.98,'iron')
        C((x+2.744,y+s*1.76,10.109),.124,.267,'green')
    ls.stripes((x+3.19,y,8.034),4.06,.343,pi/2)
    # Outboard galleries leave 3 m headroom. Access ladders open onto both levels.
    for s in S:
        y=s*(W-.92)
        floor(-1.1,y,10.62,21,2.81,'patina')
        for x in (-11.16,-4.92,3.09,9.038):
            B((x,s*(W+.56),8.38),(.36,.478,4.61),'teal')
            beam((x,s*(W+.56),8.21),(x,s*(W-2.02),10.351),.21,'iron')
        ls.truss((-11.57,s*(W+.46),9.48),(9.37,s*(W+.46),9.48),.946,.176,'red',14)
        rail((-11.5,s*(W-2.236),10.62),(9.26,s*(W-2.236),10.62))
        for x in [-7.02,-.58,5.94]:
            q=axis((x,s*(W+.13),10.62),0 if s<0 else pi)
            for r,z,d,k in [(.913,.127,.256,'iron'),(.727,.452,.426,'teal'),(.753,.73,.179,'yellow')]:C(q(0,0,z),r,d,k)
            B(q(0,0,1.197),(1.543,1.488,.86),'slate',None,.111)
            for t in S:
                rod(q(t*.34,-.565,1.269),q(t*.34,-3.36,1.668),.126,'iron')
                rod(q(t*.34,-2.73,1.578),q(t*.34,-3.26,1.655),.197,'steel')
                B(q(t*.804,0,1.365),(.19,1.491,.664),'orange')
        for x1,x2 in [(-11.5,-8),(-6.05,-1.6),(.45,4.96),(6.94,9.28)]:rail((x1,s*(W+.402),10.62),(x2,s*(W+.402),10.62))
        for t in S:C((-11.61,s*(W-1.164)+t*.409,8.98),.047,5.194,'yellow')
        for j in range(15):C((-11.61,s*(W-1.164),6.68+.29*j),.037,.898,'steel','Y')
    finish('High street • upper gun walks and scout dock',max(lo,15),hi,'Roof')
def core(full):
    x=-1.18;y=-6.19;z=12.58
    for t in S:
        xx=x+t*3.652
        for s in S:
            beam((xx,y+s*1.94,4.28),(xx,y+s*.942,z+.12),.536,'rust')
            beam((xx,y+s*1.94,5.97),(x,y+s*1.21,8.68),.481,'yellow')
        C((xx,y,z),.93,3.61,'iron','Y',28)
        C((xx,y,z),.68,3.84,'orange','Y',28)
        for j in range(40):
            a=j*tau/40;b=a+tau/40
            def pt(r,u):return (x+r*cos(u),y+t*.98,z+r*sin(u))
            for r,d,k in [(3.87,.48,'iron'),(3.33,.29,'copper'),(3.067,.162,'burn' if full else 'arc')]:
                beam(pt(r,a),pt(r,b),d,k)
            if j%2==0:
                beam(pt(3.17,a),pt(4.12,a),.283,'yellow' if j%4==0 else 'patina')
                C(pt(3.661,a),.115,.791,'steel','Y',8)
            if t==1 and j%2==0:C((x+3.615*cos(a),y,z+3.615*sin(a)),.167,2.12,'rust','Y')
    for j in range(12):
        a=tau*j/12
        rod((x+2.294*sin(a),y-.85,z+2.294*cos(a)),(x+1.718*sin(a+.29),y+.85,z+1.718*cos(a+.29)),.131,'arc' if full else 'copper')
    for j in range(11):
        h=(j-5)*.291;r=math.sqrt(1.91**2-h*h)
        C((x,y,z+h),r,.238,'burn' if full else 'arc' if j%2 else 'shadow','Z',28)
    for j in range(4):
        pts=[(x-3.64,y-.55*j,z),(x-4.51,y-1.52-j*.33,9.4),(-7.68,y-1.64-j*.43,7.62),(-11.24,y-2-j*.41,6.74),(-15.2,-7.21-j*.45,7.58)]
        for a,b in zip(pts,pts[1:]):rod(a,b,.168,'rubber' if j%2 else 'copper')
    ls.light((x,y-1.42,z),(x,y-8,5.8),2400 if full else 850,4,(.07,.94,1))
    finish('Core at full burn' if full else 'Inner ring induction core',20 if full else 16,20 if full else 19,'Roof')
def centre():
    core(False);core(True)
    # Power rails run outside the old gun walk, with ceramic insulators and light gates.
    for s in S:
        for t in S:
            a=(0 if s<0 else pi) if t<0 else s*pi/2
            D=A if t<0 else W;p=(0,s*W,H) if t<0 else (s*A,0,H)
            q=axis(p,a)
            for z in (-.199,-.511):
                B(q(0,-.169,z),(D*2,.11,.105),'arc',a)
            for j in range(int(D*.5)):
                X=4*j-D+2
                B(q(X,-.194,-.36),(.43,.273,.71),'iron',a)
                for k in S:B(q(X+.227*k,-.297,-.362),(.056,.072,.61),'copper',a)
                # The dock and courier pad provide the field head where they bridge a lane.
                if abs(X)>D-4.33 or (t>0 and ((s>0 and 3<X<10) or (s<0 and abs(X)<5))):continue
                # Field coils are mounted above the inboard lane.
                for k in S:B(q(X,3.924+k*1.15,1.31),(.254,.206,2.62),'patina',a)
                B(q(X,3.924,2.654),(.352,2.584,.336),'iron',a)
                B(q(X,3.924,2.434),(.292,2.34,.108),'arc',a)
    finish('Induction bus • field gates',17,20,'Ring')
    z=15.28
    for x in (-23.18,-12.42,3.38,18.84,24.94):
        for s in S:
            bed=7.63 if x==-23.18 else 7.71 if x>24 else 4.2
            beam((x,s*2.19,bed),(x,s*1.29,z-.77),.557,'patina')
            B((x,s*2.19,bed+.14),(.94,.92,.28),'iron',None,.046)
            beam((x,s*2.16,8.68),(x+2.41,s*1.23,z-.64),.312,'yellow')
        B((x,0,z-1.23),(2.06,4.41,.71),'rust',None,.153)
    for s in S:
        B((5.42,s*1.27,z),(62.84,.68,1.59),'iron',None,.12)
        B((5.42,s*.881,z+.313),(62.78,.161,.346),'arc')
        B((5.42,s*1.27,z+.848),(62.78,.659,.18),'steel')
        for j in range(20):
            X=-24.57+j*3.08
            B((X,s*1.65,z),(2.653,.27,1.17),'patina',None,.055)
            B((X,s*1.824,z),(1.994,.134,.286),'arc')
            B((X+1.456,s*1.274,z),(.242,1.061,2.177),'orange',None,.038)
        for x in [-24,-18.1,-13.42,26.17,31.4,35.8]:
            B((x,s*1.26,z),(.764,1.59,2.841),'slate',None,.099)
            ls.stripes((x,s*2.084,z),.66,1.28,0 if s<0 else pi)
    B((-20.714,0,z),(10.25,4.797,3.656),'teal',None,.309)
    for j in range(8):B((-24.56+j*1.134,0,z+1.94),(.49,4.55,.38),'steel')
    for s in S:
        for j in range(4):C((-20.714,s*2.474,z-1.13+j*.749),.218,8,'copper','X')
    # Crane cross-tie and the underslung longitudinal recoil beam.
    B((8.57,-6.35,z-1.27),(1.523,13.16,.521),'red')
    beam((8.57,0,z-1.27),(8.57,12.8,18.11),.52,'red')
    for t in S:beam((8.57,t*12.81,8.44),(8.57,t*11.76,z-1.27),.387,'iron')
    finish('Spinal accelerator • crane cross-tie',18,20,'Roof')
    for s in S:
        for x in (-26.4,0,26.4):
            y=s*18.11
            for r,h,d,k in [(2.18,4.81,2.22,'iron'),(2.35,5.62,.31,'yellow'),(2.31,3.86,.36,'copper'),(2.21,3.517,.257,'arc'),(1.914,3.134,.477,'shadow'),(1.71,2.77,.203,'burn')]:
                C((x,y,h),r,d,k,'Z',32)
            for j in range(10):
                a=tau*j/10;C((x+2.135*cos(a),y+2.135*sin(a),4.81),.126,1.56,'steel')
            for j in range(3):hoop((x,y,2.34-j*.528),1.44-.27*j,.074,'arc')
            ls.light((x,y,2.51),(x,y,0),945,3.64,(.05,.76,1))
        for x in (-21.4,-13.8,-6.16,6.16,13.8,21.4):
            for r,h,d,k in [(.73,5.13,1.13,'patina'),(.76,4.61,.211,'copper'),(.54,4.05,1.243,'arc'),(.87,3.54,.273,'iron')]:
                C((x,15.91*s,h),r,d,k)
    finish('Floating pin suspension and lift pods',19,20,'Lift')
    stations(True)
    # Hinged storm vanes, with a transparent field between the physical E-section ribs.
    m=ls.mats['field']=bpy.data.materials.new('Storm glass');m.use_nodes=True
    nt=m.node_tree;n=nt.nodes;link=nt.links.new
    mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=.136
    tr=n.new('ShaderNodeBsdfTransparent');em=n.new('ShaderNodeEmission');em.inputs[0].default_value=(.015,.71,.94,1)
    link(tr.outputs[0],mix.inputs[1]);link(em.outputs[0],mix.inputs[2]);link(mix.outputs[0],n.get('Material Output').inputs[0])
    m.diffuse_color=(.08,.67,.76,.17)
    for p,a,D in [((0,-W,H),0,A),((0,W,H),pi,A),((A,0,H),pi/2,W),((-A,0,H),-pi/2,W)]:
        q=axis(p,a)
        # Keep the ship's registry legible when the forward hinge covers the old name board.
        if a!=-pi/2:
            broad=D==A
            d,h=(3.39,2.16) if broad else (7.62,1.12)
            for t in S:
                u=t*(d/2-.29)
                beam(q(u,-2.18,-1.24),q(u,-3.19,-.65),.226,'rust')
            B(q(0,-3.11,-.56),(d+.19,.29,h+.17),'iron',a,.059)
            sign('01' if broad else '01   /   BREAKWATER',q(0,-3.31,-.56),d,h,a,'teal' if broad else 'shadow')
        for j in range(int(D/2)):
            if a==-pi/2 and abs(4*j-D+2)<6.6:continue
            x=4*j-D+2
            B(q(x,-1.12,-1.291),(3.934,2.34,.552),'patina',a,.058)
            B(q(x,-2.21,-1.267),(3.91,.329,.342),'arc',a)
            for t in S:beam(q(x+1.47*t,0,-2.21),q(x+1.47*t,-2.04,-1.35),.185,'rust')
            # Leave firing ports through the panel field at the twin stations.
            mount=D*(.63 if D==A else .476)
            if abs(abs(x)-mount)<2.99:
                B(q(x,-2.36,-.764),(3.82,.455,.496),'iron',a)
                B(q(x,-2.46,-.48),(3.78,.26,.072),'arc',a)
                continue
            # The emitters fold outboard under gun muzzles and outside the crawler path.
            for u in [-1.88,1.88]:
                beam(q(x+u,-2.15,-1.22),q(x+u,-3.39,1.26),.209,'iron')
                beam(q(x+u,-3.39,1.26),q(x+u,-3.88,3.48),.098,'arc')
            B(q(x,-3.84,3.44),(3.81,.096,.103),'arc',a)
            ls.geo([q(x+u,v,w) for u,v,w in [(-1.87,-2.22,-1.19),(1.87,-2.22,-1.19),(1.87,-3.851,3.434),(-1.87,-3.851,3.434)]],[(0,1,2,3)],'field',(0,0,0))
    finish('Breakwater • hinged storm fence',20,20,'Wall')


if 'plates' not in sys.argv and 'test' in cmd:test()
if 'plates' not in sys.argv and 'proof' in cmd:
    setup()
    for i in (1,2,3):
        build_act(i)
        for f in range(lo,hi+1):render('phase-%02d'%f)
        if i in (1,3):
            for s in ('hero','stern','catwalk'):render(s+'-%02d'%hi)


def animate():
    # Run one continuous pitch-line test during each act. Rolling hardware is independent
    # of the visibility keys. Subframes around each drum keep the links tangent.
    for act_no in range(4):
        first=act_no*5+1
        c=next(o.instance_collection for o in phases[first].objects if o['system']=='Pads')
        for o in c.objects:
            if 'run' in o:
                x,y,i,pitch,L=o['run'];r=1.4;loop=2*L+tau*r
                assert abs((loop/pitch)-round(loop/pitch))<1e-4
                o.name='Shoe %03d   %s'%(i,'port' if y>0 else 'starboard')
                for j in range(9):
                    dist=pitch*(i+j*.362);d=dist%loop;angle=0
                    if d<L:dx=-L/2+d;zz=r
                    elif d<L+pi*r:
                        angle=(d-L)/r;dx=L/2+r*sin(angle);zz=r*cos(angle)
                    elif d<2*L+pi*r:
                        angle=pi;dx=L/2-(d-L-pi*r);zz=-r
                    else:
                        angle=pi+(d-2*L-pi*r)/r;dx=-L/2+r*sin(angle);zz=r*cos(angle)
                    o.location.x=x+dx;o.location.z=1.536+zz
                    o.rotation_euler.y=angle+tau*math.floor(dist/loop)
                    for prop,idx in [('location',0),('location',2),('rotation_euler',1)]:
                        o.keyframe_insert(data_path=prop,index=idx,frame=first+j*.5)
            elif o.name.startswith(('Road wheel','Return roller','Drive sprocket','Bow idler')):
                rad=.695 if o.name.startswith('Road') else .409 if o.name.startswith('Return') else 1.4
                for j in range(5):
                    o.rotation_euler.y=j*.724*(tau*1.4/24)/rad
                    o.keyframe_insert(data_path='rotation_euler',index=1,frame=first+j)
def named_cameras():
    ls.cam.name=ls.cam.data.name='01   /   Fixed comparison';camera(ls.cam,'phase',1)
    for i,k in enumerate(['hero-01','hero-05','hero-10','hero-15','hero-20','stern-10','stern-20','catwalk-10','catwalk-20','cutaway-20']):
        kind,f=k.split('-')
        c=ls.cam.copy();c.data=ls.cam.data.copy();sc.collection.objects.link(c)
        c.name=c.data.name='%02d   /   %s   %s'%(i+2,kind.title(),f);camera(c,kind,int(f))
        c.data.display_size=.52
def walk_test():
    # Vertical ray samples across a 0.9 m strip at the shoulder, centre and opposite shoulder.
    # Test each module once, including the folded-out geometry, with its actual instance offset.
    seen=set();counts=0
    for f in range(1,21):
        sc.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
        A,W=[s*.5 for s in sizes[(f-1)//5]]
        H=(4.2 if f<=5 else 6.4)+(2.4 if f>=19 else 0)
        pts=[]
        for side in range(4):
            if f<3 and side%2:continue
            d=(W if side%2 else A)-1.66
            for i in range(ceil(d*6)+1):
                u=d*(2*i/ceil(d*6)-1)
                for y in (1.21,1.66,2.11):
                    pts.append(R(side*pi/2)@V((u,y-(A if side%2 else W),H+.099)))
        for inst in sc.objects:
            if inst.get('phase')!=f or inst['system'] in ('Pads','Belt','Ground','Reference'):continue
            key=(inst.instance_collection.name,round(H-inst.location.z,1),f<3)
            if key in seen:continue
            seen.add(key)
            for obj in inst.instance_collection.objects:
                if obj.type!='MESH':continue
                ev=obj.evaluated_get(dg);mat=inst.matrix_world@ev.matrix_world
                corners=[mat@V(p) for p in ev.bound_box]
                a,b=[[op(p[i] for p in corners) for i in range(3)] for op in (min,max)]
                if b[2]<H+.1 or a[2]>H+2.031:continue
                tests=[p for p in pts if a[0]<=p.x<=b[0] and a[1]<=p.y<=b[1]]
                if not tests:continue
                inv=mat.inverted();up=inv.to_3x3()@Z;counts+=len(tests)
                hits=[]
                for p in tests:
                    hit,loc,n,index=ev.ray_cast(inv@p,up,distance=1.93)
                    if hit:hits.append(tuple(round(v,2) for v in mat@loc))
                if hits:print('WALK HIT',f,key[0],obj.name,len(hits),hits[:4],flush=True)
    print('WALK AUDIT',counts,'bounded samples',flush=True)
    sc.frame_set(1)
def verify():
    global sc
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=True,use_scripts=False);sc=bpy.context.scene
    images=[i for i in bpy.data.images if i.source=='FILE' and i.users]
    missing=[im.name for im in images if not im.packed_file or not im.size[0]]
    assert len(images)>=35 and not missing,missing
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=True,packed=False),bpy.utils.blend_paths(absolute=True,packed=False)
    print('Timeline',len(sc.timeline_markers),sc.render.fps,sc.render.fps_base,flush=True)
    assert sc.frame_current==1 and len(sc.timeline_markers)==20 and sc.render.fps==1
    assert len([o for o in sc.objects if o.type=='CAMERA'])==11
    assert all(c.exclude for p in sc.view_layers['Machine floor'].layer_collection.children for c in p.children)
    assert any(a.spaces.active.shading.type=='MATERIAL' for a in bpy.context.screen.areas if a.type=='VIEW_3D')
    for f in range(1,21):
        sc.frame_set(f);bpy.context.view_layer.update()
        visible=[o for o in sc.objects if 'phase' in o and not o.hide_viewport]
        assert {o['phase'] for o in visible}=={f} and len(visible)>8
        assert all(o.hide_render==o.hide_viewport for o in sc.objects if 'phase' in o)
        gear=next(o.instance_collection for o in visible if o['system']=='Pads')
        links=[a for a in gear.objects if 'run' in a]
        assert len({o.data for o in links})==1 and len(links)>160
        if f%5==1:pt=links[0].location.copy()
        elif f%5==0:assert (links[0].location-pt).length>.9
        assert all(abs(v-1)<1e-5 for o in visible if o['system']=='Belt' for a in o.instance_collection.objects for v in a.scale)
        print('Audit',f,len(visible),'modules',len(links),'shoes',flush=True)
    sc.frame_set(1)
    if 'audit' in cmd:walk_test()
    print('REOPEN PASS',len(images),'packed images',round(file.stat().st_size/1e6,2),'MB',flush=True)
def save():
    named_cameras();animate()
    sc.render.fps=1;sc.render.fps_base=1;sc.frame_start=1;sc.frame_end=20
    # A second view layer exposes the machine floor without changing visibility keys.
    for f,phase in phases.items():
        upper=bpy.data.collections.new('%02d  |  Lift-off works'%f);phase.children.link(upper)
        for o in list(phase.objects):
            if o.get('system') in ('Roof','Wall','Reference','Ground'):
                upper.objects.link(o);phase.objects.unlink(o)
    main=sc.view_layers[0];main.name='Complete ship'
    cut=sc.view_layers.new('Machine floor')
    for phase in cut.layer_collection.children:
        for child in phase.children:
            if 'Lift-off works' in child.name:child.exclude=True
    cut.use=False;bpy.context.window.view_layer=main
    sc.frame_set(1);bpy.context.view_layer.update()
    sc.render.filepath='//inspection.png';sc.cycles.texture_limit='1024'
    bpy.context.preferences.filepaths.save_version=0
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type!='VIEW_3D':continue
            sp=a.spaces.active;sp.clip_start=.047;sp.clip_end=1400;sp.lens=48
            sp.overlay.show_overlays=False;sp.shading.type='MATERIAL';sp.shading.studio_light='forest.exr'
            sp.shading.studiolight_background_alpha=.17
            reg=sp.region_3d;reg.view_location=(.63,0,4.1);reg.view_distance=55
            reg.view_rotation=ls.cam.rotation_euler.to_quaternion();reg.view_perspective='PERSP'
    bpy.ops.object.select_all(action='DESELECT')
    note=bpy.data.texts.new('READ ME   /   Breakwater')
    note.write('BREAKWATER    /    WRONG CALIBER\nOne frame per refit. Space to run. Scrub 1 to 20 or use the timeline markers.\n'
        'Home frames everything visible. Scroll out as the town grows. Each phase contains switches for shared collection instances.\n'
        'Inspect source collections in the Blender File outliner. The pin shoes roll a short test on each run.\n'
        'The 01 camera is locked to one scale. Other cameras are named for their intended frame. Select one and press Ctrl + Numpad 0.\n'
        'Select Machine floor in the view layer menu for a cutaway. The street and labels are presentation passes. Guns, crane, sorting and deployment are static design poses.\n')
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    verify()
if 'plates' not in sys.argv:
    if 'build' in cmd:
        setup()
        for i in range(4):build_act(i)
        save()
    elif 'verify' in cmd:verify()


def street():
    # Street dressing shares LandShip's ruins, graded ammunition banks and sky.
    # Save time by keeping it out of the interactive library.
    ls.sc=sc;ls.parts={};ls.layer='street';ls.db={};ls.buf={};ls.cache={}
    ls.mats={m.name:m for m in bpy.data.materials}
    for k,c in [('fog',(.31,.38,.39,1)),('brick',(.25,.087,.046,1)),('chalk',(.63,.57,.48,1))]:
        if k not in ls.mats:
            m=ls.mats[k]=bpy.data.materials.new(k);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=c
    code=src[src.index('def environment('):src.index('def stern(')]
    code=code.replace('18.64','25.64').replace('18.36,19.88','25.36,26.88').replace('18.57','25.57')
    code=code.replace('23.63+i','38.63+i').replace('24.9,34','39.9,49').replace('(x-25)','(x-40)').replace('range(204)','range(80)').replace('range(148)','range(82)')
    code=code.replace('range(-90,19,2)','range(0)').replace('39*s','42*s')
    exec(code,ls.__dict__);random.seed(411);ls.environment();ls.flush('extras')
    for i,g in enumerate((5.75,7.12,12.55,15.9)):
        ls.layer='trail-'+str(i)
        for s in S:
            for x in range(-88,-sizes[i][0]//2+4,2):
                B((x,s*g,.001),(1.997,2.84,.004),'slate')
                for j in range(5):B((x-.8+.4*j,s*g,.005),(.115,2.82,.005),'iron')
        ls.flush('extras')
        for o in ls.parts['trail-'+str(i)]:
            o['track_act']=i;ls.parts['street'].append(o)
    return ls.parts['street']
def run_batch():
    global sc
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=True,use_scripts=False);sc=bpy.context.scene
    batch=['phase-%02d'%i for i in range(1,21)]+['hero-01','hero-05','hero-10','hero-15','hero-20','stern-10','stern-20','catwalk-10','catwalk-20','cutaway-20']
    shots=[k for k in cmd if k in batch] or batch
    # The cutaway modifies visibility in memory. Always make it the final pass.
    shots.sort(key=lambda k:k=='cutaway-20')
    road=[]
    for k in shots:
        f=int(k[-2:]);kind=k.split('-')[0];sc.frame_set(f)
        city=kind in ('hero','catwalk','stern')
        if city and not road:road=street()
        for o in road:o.hide_render=not city or ('track_act' in o and o['track_act']!=(f-1)//5)
        sc.objects['Swept apron'].hide_render=city or kind=='cutaway'
        sun=sc.objects['Late shift'];sun.location=(-46,-28,52) if kind=='stern' else (38,-48,57)
        sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()
        sc.render.film_transparent=kind=='cutaway';sc.render.image_settings.color_mode='RGBA' if kind=='cutaway' else 'RGB'
        if kind=='cutaway':
            # Keyed switches still evaluate at render time. Remove only for this transient pass.
            for o in sc.objects:
                if o.get('phase')==20 and o.get('system') in ('Roof','Wall','Ground','Reference'):
                    o.animation_data_clear();o.hide_render=True
            camera(sc.camera,kind,20);bpy.context.view_layer.update()
            labels=[('Intake',(33,0,1.4)),('Mixed trunk',(14,0,7.61)),('Picker',(2.53,-.44,8.69)),('Light gate',(7.26,-14.94,9.51)),('20 mm lane',(-10.881,-15.42,9.56)),('Gun feed',(-18.9,-18.3,8.82)),('Courier bins',(-22.81,3.5,7.55))]
            marks={key:list(world_to_camera_view(sc,sc.camera,V(p)))[:2] for key,p in labels}
            (tmp/'marks.json').write_text(json.dumps(marks))
        render(k)
if 'plates' not in sys.argv and 'render' in cmd:run_batch()


def plates():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    fontdir=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    navy='#102429';cream='#fff2d3';steel='#9db9bb';orange='#ffb635';sea='#64e1d4'
    def font(size,num=0):
        return ImageFont.truetype(str(fontdir/['ARIALNB.TTF','consolab.ttf','arialbd.ttf'][num]),size)
    def label(x,y,words,size,col=cream,font_id=0,anchor='lm'):
        draw.text((x,y),words,fill=col,font=font(size,font_id),anchor=anchor)
    if 'cut' not in sys.argv:
        width=6400;height=3696;im=Image.new('RGB',(width,height),navy);draw=ImageDraw.Draw(im)
        label(76,91,'BREAKWATER',105)
        label(786,99,'01 – 20   /   REFIT REGISTER',43,orange,1)
        label(width-76,68,'WRONG CALIBER     /     MOBILE WORKS',38,cream,1,'rm')
        label(width-76,122,'FIXED CAMERA    •    1.80 m FIGURE    •    DECK DIMENSIONS',28,steel,1,'rm')
        draw.line((76,178,width-76,178),'#527475',3)
        for row in range(4):
            y=187+row*864;L,W=sizes[row]
            label(76,y+43,'ACT  %02d'%(row+1),33,orange,1)
            label(283,y+41,acts[row].upper(),49)
            label(width-76,y+43,'%02d  —  %02d'%(row*5+1,row*5+5),33,steel,1,'rm')
            for i in range(5):
                f=row*5+i+1;x=76+i*1253
                frame=Image.open(out/('phase-%02d.png'%f))
                assert frame.size==(1920,1080)
                frame=frame.resize((1236,695),Image.Resampling.LANCZOS)
                im.paste(frame,(x,y+83))
                draw.rectangle((x,y+778,x+1235,y+857),'#1d393f')
                draw.rectangle((x,y+778,x+90,y+857),orange if row<3 else sea)
                label(x+45,y+819,'%02d'%f,42,navy,1,'mm')
                label(x+116,y+817,names[f-1].upper(),43)
                label(x+1212,y+821,'%d × %d m'%(L,W),34,'#d4e5df',1,'rm')
        im.save(out/'sheet.png',compress_level=5)
    if 'sheet' in sys.argv:return
    base=out/'cutaway-20.png'
    obj=Image.open(base)
    if obj.mode=='RGBA':obj.save(tmp/'cutout.png')
    else:obj=Image.open(tmp/'cutout.png')
    im=Image.new('RGB',(1920,1080),navy);draw=ImageDraw.Draw(im)
    for x in range(0,1920,48):draw.line((x,0,x,1080),'#163035')
    for y in range(0,1080,48):draw.line((0,y,1920,y),'#163035')
    im.paste((4,13,16),(4,14,1924,1094),obj.getchannel('A').filter(ImageFilter.GaussianBlur(13)))
    im.paste(obj,(0,0),obj.getchannel('A'))
    marks=json.loads((tmp/'marks.json').read_text())
    label(47,45,'20   /   BREAKWATER',32,orange,1)
    label(45,100,'MACHINE DECK',57)
    label(48,157,'UPPER WORKS AND FIELD WALL REMOVED',19,steel,1)
    label(1876,47,'WRONG CALIBER   /   MATERIAL FLOW',20,steel,1,'rm')
    for idx,(key,x,y,elbow) in enumerate([
        ('Intake',1611,843,(1592,852)),('Mixed trunk',1403,111,(1256,198)),
        ('Picker',1001,79,(1035,244)),('Light gate',1132,948,(1115,890)),
        ('20 mm lane',437,922,(634,878)),('Gun feed',69,814,(426,838)),('Courier bins',57,279,(351,303))]):
        color=orange if idx<3 or idx==6 else sea
        u,v=marks[key];p=round(1920*u),round(1080*(1-v))
        w=round(font(29).getlength(key))+81
        tail=(min(max(x+4,elbow[0]),x+w-5),y+24)
        for ink,d in [('#0b1619',8),(color,3)]:draw.line([p,elbow,tail],ink,d,joint='curve')
        a,b=p;draw.ellipse((a-10,b-10,a+10,b+10),navy,color,3)
        draw.ellipse((a-3,b-3,a+3,b+3),color)
        draw.rectangle((x,y,x+w,y+49),navy,color,2)
        draw.rectangle((x,y,x+48,y+49),color)
        label(x+24,y+26,'%02d'%(idx+1),23,navy,1,'mm');label(x+61,y+24,key,29)
    draw.line((47,1020,1875,1020),'#436469',2)
    label(47,1049,'MIXED INTAKE    /    SORT BY CALIBER    /    SELL SURPLUS',20,steel,1)
    label(1875,1049,'60 × 40 m   •   BOW +X',20,steel,1,'rm')
    im.save(base)
if 'plates' in sys.argv:plates()

