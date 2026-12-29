"""Wrong Caliber | Defenders. Run -- build [0/1/2], -- verify or -- review <tag>.
Keep the 55 human joints in the worker bind pose. weapon_socket_r (+X bore, +Z up)
is on hand_r. ik_hand_l follows the support wrist and releases during reload/watch.
Actions are weapon specific. Attach the matching separate base and moving pieces
at socket identity. No gun is included in the SK files. Units are metres.
"""
import bpy, os, sys, json
from math import *
from mathutils import Vector as V, Matrix, Quaternion
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import zombie as z
from zombie import C,cord,oval,loft,surface,kit,step,g,side,sp,tint
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['build']
ROOT=kit.EXPORT
OUT=os.path.join(ROOT,'Guard');os.makedirs(OUT,exist_ok=True)
z.living=True;z.OUT=OUT
weapons=('Rifle','SMG','Shotgun')
pieces=(('Rifle','Rifle_Mag'),('SMG','SMG_Bolt','SMG_Mag'),('Shotgun','Shotgun_Pump'))
B='spine_04'
def pad(name,pos,size,col,b=B,m=None,tilt=0,bevel=3):
    x,y,h=pos;dx,dy,dz=[v*.5 for v in size];r=min(bevel,dx*.7,dy*.7,dz*.7)
    def roll(x1,y1,h1,t,j):return (x1,y+(y1-y)*cos(tilt)-(h1-h)*sin(tilt),h+(y1-y)*sin(tilt)+(h1-h)*cos(tilt))
    return loft(name,[(h+q,x,y,dx-k,dy-k) for q,k in [(-dz,r),(-dz+r,0),(dz-r,0),(dz,r)]],12,m or z.cloth,C(col),b,roll,.32)
def kit_parts(i):
    fabric=['#454c39','#605944','#50483c'][i];edge='#2c2c24';olive='#78735a';snap='#776c54'
    if i==0:
        loft('Helmet',[(1662,40,0,103,95),(1667,41,0,114,101),(1674,42,0,114,102),(1694,43,0,110,99),(1726,44,0,105,95),(1754,44,0,94,85),(1778,44,0,74,72),(1795,44,0,52,47),(1804,44,0,7,7)],48,z.hide,C(fabric),'head',lambda x,y,h,t,j:(x+18*max(cos(t),0)**5*g(h-1670,10),y,h+(30*cos(t)+5)*step(h,1735,1670)),caps=False,thick=5)
        loft('Helmet webbing',[(1705,44,0,111,100),(1721,44,0,109,99)],44,z.cloth,C(edge),'head',caps=False,thick=3)
        for s in (-1,1):
            cord('Chin webbing',[(76,s*93,1696),(79,s*72,1639),(94,s*57,1577),(103,s*36,1545),(104,0,1538)],9,z.cloth,C(edge),'head',7,(0,1,0),.29)
            oval('Strap rivet',(77,s*93,1709),(6,5,6),z.metal,C(snap),'head')
    else:
        capcol=C('#3d4146' if i==1 else '#756042')
        loft('Cap',[(1688,48,0,102,87),(1698,48,0,104,88),(1739,48,0,96,84),(1764,48,0,81,71),(1784,48,0,54,49),(1791,48,0,7,7)],40,z.cloth,capcol,'head',caps=False,thick=4)
        surface('Peak',[[(134+u*75*sqrt(1-(k/12)**2)-30*(k/11)**2,7*k,1699-16*(k/11)**2-11*u) for k in range(-11,12)] for u in (0,.35,.8,1)],z.cloth,capcol,'head',False,flip=True,thick=5)
        oval('Cap button',(48,0,1791),(9,9,4),z.hide,capcol,'head')
        for s in (-1,1):
            cord('Cap seam',[(48,0,1794),(88,s*34,1785),(113,s*51,1760),(126,s*54,1733),(130,s*54,1692)],1.8,z.cloth,tint(capcol,.55),'head',5)
        pad('Faded cap patch',(150,0,1732),(5,55,26),'#938365','head')
    # Stubble and brow follow the living face rather than the corpse's sunken sockets.
    if i==1:
        for s in (-1,1):
            cord('Moustache',[(153,0,1605),(154,9*s,1603),(151,17*s,1601),(147,23*s,1595)],[3,5,4,1],z.cloth,C('#30211b'),'head',8)
    # Broken-in knit neck guard covers the open workshirt.
    loft('Neck gaiter',[(1340,13,0,127,139),(1408,18,0,115,120),(1475,27,0,88,84),(1500,33,0,78,74),(1512,35,0,75,72)],32,z.cloth,C(edge),z.torso_bind,
         lambda x,y,h,t,j:(x+3*sin(6*t+j),y,h+6*sin(t*3+.4*j)),caps=False,thick=4)
    # Padded wrap, front and back plates, shoulder webbing, waist belt.
    loft('Cummerbund',[(1075,-6,0,129,169),(1083,-6,0,138,182),(1188,-4,0,141,183),(1244,-4,0,146,190)],32,z.cloth,C(fabric),z.torso_bind,powr=.82,caps=False,thick=4)
    for s in (-1,1):
        loft('Plate carrier',[(1084,139*s,0,13,125),(1100,139*s,0,24,142),(1300,142*s,0,25,146),(1390,131*s,0,26,119),(1418,124*s,0,20,98)],24,z.cloth,C(fabric),B,powr=.34)
        cord('Load strap',[(-122,103*s,1345),(-98,108*s,1435),(-50,113*s,1475),(9,118*s,1492),(84,108*s,1482),(121,99*s,1439),(147,96*s,1383),(155,90*s,1323)],34,z.cloth,C(fabric),'spine_05',10,(1,0,0),.26)
        pad('Web buckle',(158,s*95,1373),(17,62,33),edge,'spine_05',z.hide)
        pad('Keeper',(169,s*95,1373),(9,45,21),olive,'spine_05')
        pad('Belt pack',(-18,s*165,1014),(109,69,117),fabric,'pelvis',bevel=10)
        pad('Belt flap',(-18,s*196,1044),(115,17,60),olive,'pelvis')
        pad('Belt clip',(-18,s*205,1027),(26,9,34),edge,'pelvis',z.hide)
        # Separate articulated knee cup, inset panel and securing bands.
        for h in (417,512):
            loft('Knee elastic',[(h-14,19,s*114,80,72),(h+14,19,s*114,80,72)],24,z.cloth,C(edge),('thigh' if h>450 else 'calf')+side(s),caps=False,thick=3)
        bind=lambda q,j:z.blends('calf'+side(s),'thigh'+side(s),step(q[2],398,541))
        pad('Kneepad',(87,s*114,467),(43,118,155),fabric,bind,bevel=15)
        oval('Kneecap',(105,s*114,467),(24,52,64),z.hide,C('#373730'),bind,14,9)
        for k in (-1,0,1):pad('Knee ridge',(126,s*114,466+k*21),(9,73,8),'#4c4b40',bind,z.hide)
    for s in (-1,1):
        # Sewn edge binding follows the curve of the rear armour panel.
        cord('Seam',[(-164,s*126,1103),(-166,s*130,1200),(-166,s*128,1294),(-150,s*108,1380)],3,z.cloth,C(olive),B,5)
    for j in range(4):
        pad('PALS row',(168,0,1200+j*39),(9,242,22),olive)
        for k in range(-2,3):pad('Bartack',(174,k*42,1200+j*39),(4,4,22),edge)
    loft('Duty belt',[(972,-5,0,133,181),(1027,-5,0,129,176)],32,z.hide,C(edge),'pelvis',powr=.82,caps=False,thick=4)
    pad('Belt clasp',(131,0,998),(18,75,43),snap,'pelvis',z.metal)
    if i<2:
        rifle=i==0
        for j in range(3 if rifle else 5):
            y=(j-(1 if rifle else 2))*(83 if rifle else 51);w=76 if rifle else 46
            pad('556 pouch' if rifle else '9mm pouch',(183,y,1144),(65,w,146 if rifle else 161),fabric,bevel=7)
            pad('Magazine spine',(182,y,1224 if rifle else 1235),(33,w-10,43),edge,B,z.hide)
            pad('Flap',(206,y,1204),(35,w-3,73),olive,bevel=6)
            pad('Tab',(226,y,1175),(7,24,57),edge)
            oval('Press stud',(231,y,1165),(3,6,6),z.metal,C(snap),B,8,4)
    else:
        # Twelve-gauge carrier. The entire visible load is red hull / brass head.
        pad('Bandolier',(185,0,1230),(17,412,77),edge,B,tilt=.76)
        for k in range(-6,7):
            y=k*20;h=1230+k*19
            for n,d,r,l,col,m in [('12ga hull',0,9.4,62,'#b52118',z.hide),('Head',-29,10,12,'#ba8d44',z.metal),('Loop',2,11,24,'#504738',z.cloth)]:
                loft(n,[(v,201,0,r,r) for v in (d-l*.5,d+l*.5)],12,m,C(col),B,lambda x,u,v,t,j:(x,y+u*.724-v*.69,h+u*.69+v*.724))
    # Quilted padding between the ballistic plates and the underlayer.
    for s in (-1,1):
        pad('Carrier liner',(-105,s*69,1244),(48,132,281),edge,B,bevel=15)
        pad('Side strap',(0,s*179,1195),(135,14,35),fabric,'spine_03')
        pad('Side buckle',(24,s*187,1195),(39,13,42),edge,'spine_03',z.hide)
        pad('Web return',(24,s*195,1195),(23,8,30),olive,'spine_03')
    for s in (-1,1):
        # Dark gusset behind the rolled sleeve end.
        loft('Inner cuff',[(880,67,s*305,34,27),(901,65,s*304,41,38),(931,60,s*303,43,39)],20,z.hide,C('#262521'),z.arm_bind(s))
    if i==1:
        # Patched left elbow, reused duck canvas.
        pad('Elbow repair',(-45,275,1162),(11,67,108),'#5b5b4b',z.arm_bind(1))
    # Fabric cuff and analogue watch.
    for s in (-1,1):
        loft('Glove cuff',[(874,67,s*305,35,28),(887,67,s*305,39,32),(937,58,s*302,42,37),(951,54,s*301,37,32)],20,z.hide,C('#292823'),z.arm_bind(s))
    pad('Watch case',(61,342,942),(48,20,48),'#302f29','lowerarm_l',z.hide)
    oval('Watch dial',(61,354,942),(19,3,19),z.metal,C('#a09b81'),'lowerarm_l',18,8)
    cord('Hands',[(49,358,942),(61,358,942),(66,358,955)],1.6,z.hide,C(edge),'lowerarm_l',5,(0,1,0))
z.extras=kit_parts

# Model each work glove curled around its contact in weapon space, then transform
# the vertices back into the common hand bind frame. Retain all phalanx names.
def basis(s):
    return Matrix.Rotation(-pi/2,3,'X' if s==1 else 'Y')
def wrist(s):
    return V((67,305*s,898))
def offset(i,s):
    if s<0:return V((-85 if i!=2 else -107,-30,-78 if i!=2 else -59))
    return V(([205,151,202][i],82,-41 if i!=2 else -64))
def glove(s):
    i=z.variant;S=side(s);H='hand'+S
    dark=C('#292620');tan=C('#675840');rib=C('#433c31')
    def p(x,y,h):return wrist(s)+basis(s).transposed()@V((x,y,h))
    def line(name,path,r,c,b=H,n=8):
        return cord(name,[p(*q) for q in path],r,z.hide,c,b,n,(1,0,0) if s<0 else (0,0,1),.63 if name=='Palm' else 1.)
    if s<0:
        line('Palm',[(0,0,0),(28,-1,0),(54,-2,0),(78,-1,-1)],[24,33,37,36],tan,H,12)
    else:
        line('Palm',[(0,0,0),(22,-19,3),(31,-43,1),(37,-83,1)],[26,34,39,37],tan,H,12)
    for j,name in enumerate(('index','middle','ring','pinky','thumb')):
        if s<0:
            h=31-j*20;u=78-6*j
            pts=[(u-7,0,h),(u+17,0,h),(u+31,19,h),(u+26,43,h),(u+9,53,h)]
            if j==0:pts=[(63,0,27),(88,-1,31),(110,3,32),(122,17,31),(118,29,30)]
            if j==4:pts=[(27,5,20),(46,30,28),(58,48,28),(72,57,23),(90,55,16)]
        else:
            h=66-j*20
            pts=[(h,-65,1),(h,-90,5),(h,-105,21),(h,-102,42),(h,-88,53)]
            if j==4:pts=[(15,-28,9),(24,-46,22),(43,-50,39),(62,-52,49),(80,-55,48)]
        names=[name+'_0'+str(k)+S for k in (1,2,3)]
        for k in range(3):z.bones[names[k]]=(p(*pts[k+1]),p(*pts[k+2]),names[k-1] if k else H)
        line('Glove finger',pts,[11.6,11.2,10.2,9.4,7.1],rib,lambda q,a:names[max(0,min(2,a//8-1))])
        if j<4:
            q=p(*pts[1]);oval('Knuckle',q,(11,12,12),z.hide,dark,names[0],8,5)
    if s<0:
        line('Thumb pad',[(10,3,1),(32,6,12),(53,19,19)],[19,23,16],rib)
    else:
        line('Thumb pad',[(5,-8,2),(18,-35,13),(27,-45,21)],[19,22,16],rib)
    for j in range(3):
        if s<0:line('Finger welt',[(16,-18,j*13-13),(47,-24,j*16-16),(66,-22,j*16-16)],2.3,dark)
        else:line('Finger welt',[(j*14,-16,-17),(j*17,-40,-29),(j*18,-69,-26)],2.3,dark)
z.hand=glove
def make(i):
    a=z.build_body(i);z.reduce(a,44750/z.tris(a));a.name='Guard_'+weapons[i]+'_LOD0'
    root=wrist(-1)-basis(-1).transposed()@offset(i,-1)
    z.bones['weapon_socket_r']=(root,root+V((0,90,0)),'hand_r')
    q=root+basis(-1).transposed()@offset(i,1)
    z.bones['ik_hand_l']=(q,q+V((0,70,0)),'weapon_socket_r')
    for v in a.data.vertices:
        x,y,h=v.co*1000
        if h>1530 and x>93:
            v.co.x+=.001*step(x,93,144)*(-8*g(h-1593,17)+5*g(h-1557,23)-3*g(h-1628,8))
    # Shared finger bind pose, including the thumb's oblique opposition axis.
    for s in (-1,1):
        for j,(finger,base,length,curl) in enumerate(zip(('index','middle','ring','pinky','thumb'),(96,75,54,34,99),(94,105,96,78,71),(21,30,36,39,0))):
            def knuckle(t):
                if j==4:return V((base+39*t-11*t*t,s*(295-44*t),860-48*t))
                return V((base+(1.5-j)*8*t+7*t*t,s*(300+2*j-curl*t**2.06),817-2*j-length*(t-.15*t**3)))
            for k,(lo,hi) in enumerate(zip((0,.43,.73),(.43,.73,1)),1):
                n=finger+'_0'+str(k)+side(s)
                z.bones[n]=(knuckle(lo),knuckle(hi),z.bones[n][2])
    arm=z.rig(a)
    return a,arm
def pose(arm,i,mode,t):
    P=arm.pose.bones
    for b in P:b.matrix_basis=Matrix.Identity(4)
    def turn(n,x=0,y=0,w=0):
        b=P[n];q=b.bone.matrix_local.to_quaternion()
        b.rotation_quaternion=q.inverted()@Quaternion((0,0,1),radians(w))@Quaternion((0,1,0),radians(y))@Quaternion((1,0,0),radians(x))@q
    wave=sin(t*tau);breath=wave if 'Idle' in mode else 0
    bored=sin(pi*t)**2 if mode=='BoredIdle' else 0
    reload=sin(pi*t)**2 if mode=='Reload' else 0
    kick=(step(t,0,.19)-step(t,.19,.95))*[1,.68,1.6][i] if mode=='Fire' else 0
    for s in (-1,1):
        S=side(s);turn('thigh'+S,s*3,-6-9*s,0);turn('calf'+S,0,14);turn('foot'+S,0,-8+9*s)
    P['pelvis'].location=P['pelvis'].bone.matrix_local.to_quaternion().inverted()@V((0,0,-.023))
    for j in range(1,6):turn('spine_0'+str(j),1.04,2.3-.45*kick+.18*breath,1.9)
    turn('neck_01',13,14+7*reload+5*bored,-7)
    turn('head',2-12*bored,-21+19*reload+31*bored-.9*breath,4+17*bored)
    turn('clavicle_l',0,-6,-45 if i==2 else -27);turn('clavicle_r',0,-5,4)
    bpy.context.view_layer.update()
    origin=V(([.375,.413,.461][i]-.036*kick-.076*reload-.023*bored,-.117+.024*reload,1.515+.005*breath-.219*reload-.297*bored+.008*kick))
    rot=Matrix.Rotation(radians(-7*reload+9*bored),3,'Z')@Matrix.Rotation(radians(-3.3*kick-14*reload+22*bored+.45*breath),3,'Y')@Matrix.Rotation(radians(-28*reload),3,'X')
    def orient(b,R):
        parent=b.parent.matrix.to_3x3()@b.parent.bone.matrix_local.to_3x3().inverted()
        rest=b.bone.matrix_local.to_3x3()
        b.rotation_quaternion=(rest.inverted()@parent.inverted()@R@rest).to_quaternion()
        bpy.context.view_layer.update()
    for s in (-1,1):
        S=side(s);upper=P['upperarm'+S];fore=P['lowerarm'+S];hand=P['hand'+S]
        goal=origin+rot@(offset(i,s)*.001)
        R=rot@basis(s)
        if s>0:
            pocket=step(t,.14,.37)-step(t,.40,.64) if mode=='Reload' else 0
            insert=step(t,.38,.64)-step(t,.76,.94) if mode=='Reload' else 0
            goal=goal.lerp(V((.245,.14,1.15)) if i!=2 else V((.29,.135,1.244)),pocket)
            goal=goal.lerp(origin+rot@V((.07,.08,(-.16 if i!=2 else -.084)-.074*max(0,.74-t)*6)),insert)
            goal=goal.lerp(V((.40,.075,1.32)),bored)
            R=Matrix.Rotation(-1.9*bored,3,'X')@R
        A=upper.head.copy();dr=goal-A;D=dr.normalized()
        l1,l2=upper.length,fore.length;d=min(dr.length,l1+l2-.0001)
        length=(l1*l1-l2*l2+d*d)/(2*d)
        pole=V((-.18,.49*s,-1));pole=(pole-D*pole.dot(D)).normalized()
        E=A+D*length+pole*sqrt(max(0,l1*l1-length*length))
        def aim(b,vec):orient(b,(b.bone.tail_local-b.bone.head_local).rotation_difference(vec).to_matrix())
        aim(upper,E-A);aim(fore,A+D*d-E)
        if s>0 and bored:
            # Turn the watch face toward the eyes without moving the wrist.
            axis=(fore.tail-fore.head).normalized()
            foreR=fore.matrix.to_3x3()@fore.bone.matrix_local.to_3x3().inverted()
            old=foreR@V((0,1,0));new=P['head'].tail-goal
            old=(old-axis*old.dot(axis)).normalized();new=(new-axis*new.dot(axis)).normalized()
            angle=atan2(axis.dot(old.cross(new)),old.dot(new))
            orient(fore,Quaternion(axis,angle*bored).to_matrix()@foreR)
        orient(hand,R)
    if mode=='Fire':
        turn('index_02_r',-14*kick,0,0);turn('index_03_r',-9*kick,0,0)
    # Child socket local axes follow the bore.
    orient(P['weapon_socket_r'],rot)
    target=P['ik_hand_l']
    target.location=target.matrix.to_3x3().inverted()@(P['hand_l'].head-target.head)
    bpy.context.view_layer.update()
def import_gun(i,arm):
    result=[]
    for name in pieces[i]:
        d=os.path.join(ROOT,name)
        bpy.ops.import_scene.fbx(filepath=os.path.join(d,'SM_'+name+'.fbx'),use_anim=False)
        ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
        m=bpy.data.materials.new(name+'_game');m.use_nodes=True
        nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        for k in ('BaseColor','Roughness','Metallic','Normal'):
            tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.join(d,'T_'+name+'_'+k+'.png'),check_existing=True)
            if k!='BaseColor':tex.image.colorspace_settings.name='Non-Color'
            source=tex.outputs[0]
            if k=='Normal':
                norm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(source,norm.inputs['Color']);source=norm.outputs[0]
            nt.links.new(source,p.inputs['Base Color' if k=='BaseColor' else k])
        ob.data.materials.clear();ob.data.materials.append(m)
        ob.parent=arm;ob.parent_type='BONE';ob.parent_bone='weapon_socket_r'
        ob.matrix_parent_inverse=Matrix.Identity(4);ob.matrix_basis=Matrix.Translation((0,-arm.data.bones['weapon_socket_r'].length,0))
        result.append(ob)
    return result

def review(tag,baked=False,subset=None):
    kit.reset();allobs=[];guards=[]
    for i in (range(3) if subset==None else subset):
        if baked:
            nm='Guard_'+weapons[i]
            with bpy.data.libraries.load(os.path.join(OUT,nm+'.blend')) as (_,dst):dst.objects=[nm+'_LOD0','Armature']
            a,arm=dst.objects
            for o in dst.objects:bpy.context.collection.objects.link(o)
            z.rest(arm)
        else:a,arm=make(i)
        pose(arm,i,'AimIdle',.14)
        guns=import_gun(i,arm);bpy.context.view_layer.update()
        print('Aim',i,'support reach error',(arm.pose.bones['hand_l'].head-arm.pose.bones['weapon_socket_r'].matrix@(offset(i,1)*.001)).length,'socket',list(arm.pose.bones['weapon_socket_r'].head),'weapon',list(guns[0].matrix_world.translation),'target err',(arm.pose.bones['hand_l'].head-arm.pose.bones['ik_hand_l'].head).length,flush=True)
        arm.location=(0,(i-1)*1.19,-min(q.z for q in z.posed(a)));arm.rotation_euler.z=radians([-2,3,-10][i])
        bpy.context.view_layer.update()
        guards.append((a,arm,guns,i));allobs.extend([a]+guns)
    kit.render(allobs,tag+'_group.jpg',-54,7,res=(2160,1220) if baked else (1216,700),samples=24 if baked else 5,lens=90,focus=(.24,0,.91),focus_radius=1.135)
    for a,arm,guns,i in guards:
        for o in allobs:o.hide_render=o not in [a]+guns
        kit.render([a]+guns,tag+'_'+weapons[i]+'.jpg',-31 if i!=1 else -134,7,res=(1440,1050) if baked else (730,530),samples=22 if baked else 5,lens=76,focus=arm.location+V((.41 if i==2 else .35,0,1.393)),focus_radius=.55 if i==2 else .514)
        if baked:
            kit.render([a]+guns,'guard_'+weapons[i]+'_full.jpg',-42,6,res=(1060,1340),samples=20,lens=76,focus=arm.location+V((.28,0,.905)),focus_radius=1.351)
        if i==0:
            kit.render([a]+guns,tag+'_close.jpg',-66,4,res=(1000,920) if baked else (600,550),samples=20 if baked else 5,lens=88,focus=arm.location+V((.266,-.08,1.535)),focus_radius=.22)
        if i in (1,2):
            mode='BoredIdle' if i==1 else 'Reload'
            pose(arm,i,mode,.5 if i==1 else .69)
            kit.render([a]+guns,tag+'_'+mode+'.jpg',-113 if i==1 else -34,10,res=(1152,940) if baked else (620,520),samples=16 if baked else 5,lens=76,focus=arm.location+V((.32,0,1.32)),focus_radius=.63)
            pose(arm,i,'AimIdle',.14)
    for o in allobs:o.hide_render=False
    if baked:
        import shutil
        shutil.copyfile(os.path.join(kit.RENDERS,'guard_Rifle_full.jpg'),os.path.join(kit.RENDERS,'guard.jpg'))
if args[0]=='review':review(args[1])
if args[0]=='final':review('guard',True)

clips=(('AimIdle',73),('Fire',11),('Reload',85),('BoredIdle',139))
def animate(arm,a,i):
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=1
    actions=[]
    pose(arm,i,'AimIdle',0)
    floor=-min(v.z for v in z.posed(a))
    lift=arm.data.bones['root'].matrix_local.to_quaternion().inverted()@V((0,0,floor))
    for mode,end in clips:
        act=bpy.data.actions.new('A_Guard_'+weapons[i]+'_'+mode);act.use_fake_user=True
        arm.animation_data_create().action=act;actions.append(act)
        previous={}
        for f in range(1,end+1,2):
            scene.frame_set(f);pose(arm,i,mode,(f-1)/(end-1));arm.pose.bones['root'].location=lift
            for b in arm.pose.bones:
                if b.name in previous and b.rotation_quaternion.dot(previous[b.name])<0:b.rotation_quaternion.negate()
                previous[b.name]=b.rotation_quaternion.copy()
                b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=b.name)
                if b.name in ('root','pelvis','ik_hand_l'):b.keyframe_insert(data_path='location',frame=f,group=b.name)
        z.rest(arm)
    return actions
def process(i):
    kit.reset();bpy.context.preferences.filepaths.save_version=0;kit.EXPORT=OUT
    scene=bpy.context.scene;scene.render.image_settings.file_format='PNG'
    a,arm=make(i);name='Guard_'+weapons[i]
    z.unwrap(a);actions=animate(arm,a,i)
    for act in actions:z.fbx(act.name,arm,action=act)
    scene.frame_end=73;scene.frame_set(1);z.rest(arm)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,name+'_Source.blend'))
    z.detail_bake(a);z.fbx('SK_'+a.name,arm,a)
    counts=[z.tris(a)]
    for j,target in enumerate((9000,2200),1):
        lod=a.copy();lod.data=a.data.copy();bpy.context.collection.objects.link(lod)
        lod.modifiers.clear();lod.name=name+'_LOD'+str(j)
        z.reduce(lod,target/z.tris(lod));z.attach(lod,arm);counts.append(z.tris(lod))
        z.fbx('SK_'+lod.name,arm,lod);lod.hide_render=True;lod.hide_set(True)
    print(name,counts,flush=True)
    with open(os.path.join(OUT,name+'_QA.json'),'w') as f:
        json.dump(dict(triangles=counts,bones=len(arm.data.bones),weapon_parts=pieces[i],socket='weapon_socket_r',support='ik_hand_l'),f,indent=2)
    arm.animation_data.action=actions[0];scene.frame_set(1);z.activate(a)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,name+'.blend'))
def verify():
    report={}
    for name in sorted(os.listdir(OUT)):
        if not name.endswith('.fbx'):continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=os.path.join(OUT,name),use_anim=True,anim_offset=0.)
        arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
        assert len(arm.data.bones)==57 and arm.data.bones['weapon_socket_r'].parent.name=='hand_r'
        assert arm.data.bones['ik_hand_l'].parent.name=='weapon_socket_r'
        if name.startswith('SK_'):
            a=next(o for o in bpy.context.scene.objects if o.type=='MESH')
            assert a.data.uv_layers and a.find_armature()==arm
            w=[sum(vg.weight for vg in v.groups) for v in a.data.vertices]
            assert min(w)>.997 and max(w)<1.003 and max(len(v.groups) for v in a.data.vertices)<=4
            report[name]=dict(triangles=z.tris(a),meters=list(a.dimensions),max_weights=max(len(v.groups) for v in a.data.vertices))
        else:
            act=arm.animation_data.action;start,end=map(int,act.frame_range)
            def sample(frame):
                bpy.context.scene.frame_set(frame)
                return [b.matrix.copy() for b in arm.pose.bones]
            def error(a,b):return max(abs(x-y) for m,n in zip(a,b) for u,v in zip(m,n) for x,y in zip(u,v))
            st=sample(start);diff=error(st,sample(end));motion=error(st,sample(start+(end-start)//4))
            report[name]=dict(frames=[start,end],endpoint_error=diff,excursion=motion)
            assert motion>.003 and diff<.0002,(name,diff,motion)
            if 'AimIdle' in name:
                err=(arm.pose.bones['hand_l'].head-arm.pose.bones['ik_hand_l'].head).length
                report[name]['target_error_m']=err;assert err<.002,err
        print('Verified',name,report[name],flush=True)
    assert len(report)==21
    with open(os.path.join(OUT,'Guard_roundtrip.json'),'w') as f:json.dump(report,f,indent=2)
if args[0]=='build':
    for i in ([int(v) for v in args[1:]] or range(3)):process(i)
    if len(args)==1:review('guard',True);verify()
if args[0]=='verify':verify()
