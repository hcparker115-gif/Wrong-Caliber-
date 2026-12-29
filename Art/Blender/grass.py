"""Wet autumn verge, two glacial erratics and a broken reception sign.
Ground origin throughout. Run -- --final [name] to bake, export and round-trip."""
import os,sys,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts2 import *
from hopper import mesh,pack,shell,B,C,beam
from math import pi,tau,cos,sin,exp,sqrt
import bmesh
from mathutils import noise
Z=V((0,0,1))
def bleached(m,factor=.45):
    # Root stain and sun-bleached tips, evaluated before atlas baking.
    nt=m.node_tree;N=nt.nodes;L=nt.links
    sep=N.new('ShaderNodeSeparateXYZ');L.new(N.new('ShaderNodeTexCoord').outputs['Generated'],sep.inputs[0])
    ramp=N.new('ShaderNodeValToRGB');L.new(sep.outputs[2],ramp.inputs[0])
    a,b=ramp.color_ramp.elements;a.position=.02;b.position=.78
    a.color=(.19,.145,.095,1);b.color=(1.22,1.12,.87,1)
    q=N.new('ShaderNodeMixRGB');q.blend_type='MULTIPLY';q.inputs[0].default_value=factor
    L.new(N['BC'].inputs[0].links[0].from_socket,q.inputs[1]);L.new(ramp.outputs[0],q.inputs[2])
    L.new(q.outputs[0],N['BC'].inputs[0]);L.new(q.outputs[0],next(n for n in N if n.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    return m
def tuft(i):
    R=random.Random(813+i*13);u=R.uniform
    palette=[bleached(k.mat('Reed'+str(j),c,.36,wear='#b4a171',wear_metal=0,wear_amt=.05,edge=.00036,dirt_amt=.32,scale=6,var=.23,bump=.21,brushed=.06),.89)
        for j,c in enumerate(['#777245','#968454','#594f33','#ae9663','#585e38'])]
    # Bent and yawed solid-colour ribbons. No opacity maps.
    h=[.405,.502,.31][i];w=[.708,.844,.65][i]
    def blade(base,d,reach,rise,fall,wide,m,curl):
        side=Z.cross(d)
        vv=[]
        for t in (0,.27,.55,.8,1):
            centre=base+V(((-.045,.148,-.157)[i],(.035,-.036,-.012)[i],0))*t**1.8+d*reach*(t*.24+.76*t*t)+Z*(t*rise-t**3*fall)+side*(curl*t*t)
            lateral=(side*cos(t*1.22)+d*sin(t*1.22))*wide*(1-t**2)*.5
            vv.extend([centre-lateral,centre+lateral] if t<1 else [centre])
        mesh(vv,[(j,j+1,j+3,j+2) for j in range(0,6,2)]+[(6,7,8)],m)
    for j in range((69,62,76)[i]):
        a=j*2.4+u(-.48,.48);d=V((cos(a),sin(a),0));f=u(.1,1)
        base=d*u(.004,(.105,.074,.14)[i])+V((u(-.047,.047),u(-.047,.047),-.012))
        blade(base,d,w*(.08+.36*f),h*u(.8,1.35),h*(.045+f**1.8*.72),u(.005,(.013,.011,.015)[i]),R.choice(palette),u(-.056,.056))
    for j in range((4,6,3)[i]):
        a=tau*j/6+.5;d=V((cos(a),sin(a),0));side=Z.cross(d);p=d*u(.02,.123)-Z*.008
        q=p+d*u(.037,.161)+Z*h*u(.94,1.21)+V(((-.032,.11,-.082)[i],0,0))
        mesh([p-side*.0025,p+side*.0025,q+side*.0019,q-side*.0019],[(0,1,2,3)],palette[2])
        for y in range(6):
            t=.77+.038*y;c=p.lerp(q,t);f=(-1)**y
            v=c+Z*u(.013,.041)+side*f*u(.009,.031)+(q-p)*.018
            mesh([c-d*.003,c+d*.003,v,v+Z*.009],[(0,1,2),(0,2,3)],palette[3])
        for y in range(2):
            blade(p.lerp(q,.34+.26*y),side*(-1)**y,.09,h*.25,h*.19,.012,palette[4],.02)
    # Rain-flattened litter at root level, especially in the short verge patch
    for j in range((11,8,11)[i]):
        a=j*2.37;d=V((cos(a),sin(a),0))
        blade(d*.026-Z*.009,d,u(.147,.344),u(.113,.185),.102,u(.009,.017),palette[j%5],u(-.047,.047))
    # Scale geometry as a group to a measured footprint and height.
    pts=[v for o in bpy.context.scene.objects if o.type=='MESH' for v in o.data.vertices]
    dim=[max(v.co[j] for v in pts)-min(v.co[j] for v in pts) for j in range(3)]
    for v in pts:
        v.co.xy*=w/max(dim[:2]);v.co.z*=h/dim[2]
    return pack('Grass_'+'ABC'[i])
def stone(i):
    R=random.Random(711+i);noise.seed_set(77+i)
    m=bleached(k.mat('Gritstone',['#6e6559','#696a64'][i],.52,wear='#a29b86',wear_metal=0,wear_rough=.57,wear_amt=.25,
        dirt='#373022',dirt_amt=.72,scale=3.7,edge=.004,var=.4,bump=.61,patina=.6,scratch=.08),.72)
    # Thin mineral bedding and granular inclusions.
    nt=m.node_tree;N=nt.nodes;L=nt.links
    co=N.new('ShaderNodeTexCoord').outputs['Object']
    wave=N.new('ShaderNodeTexWave');wave.bands_direction='Z';wave.inputs['Scale'].default_value=1.34+i*1.16
    wave.inputs['Distortion'].default_value=8.2;wave.inputs['Detail Scale'].default_value=2.6
    L.new(co,wave.inputs[0])
    speckle=N.new('ShaderNodeTexNoise');speckle.inputs[2].default_value=141;L.new(co,speckle.inputs[0])
    for out,lo,hi,col in [(wave.outputs[0],.985,.999,'#978978'),(speckle.outputs[0],.598,.704,'#ac9d85')]:
        rr=N.new('ShaderNodeValToRGB');aa,bb=rr.color_ramp.elements;aa.position=lo;bb.position=hi;bb.color=(.31,.31,.31,1)
        L.new(out,rr.inputs[0]);mix=N.new('ShaderNodeMixRGB');mix.inputs[2].default_value=k._hex(col)
        L.new(rr.outputs[0],mix.inputs[0]);L.new(N['BC'].inputs[0].links[0].from_socket,mix.inputs[1])
        L.new(mix.outputs[0],N['BC'].inputs[0]);L.new(mix.outputs[0],next(n for n in N if n.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
    for v in bm.verts:
        p=v.co.copy();off=V((3.12,-7.9,1.44))*i
        p*=1+.127*noise.fractal(p*1.91+off,1,2,4)+.032*noise.noise(11*p+off)
        p.x+=.19*p.z+.13*p.y*p.z;p.y-=.12*p.z*p.z
        for axis,b in [((.52,.41,.76),.84),((-.6,.45,.65),.81),((.06,-.9,.5),.87),((.15,.07,1),.745),((-.8,-.4,.5),.905)]:
            n=V(axis).normalized();p-=n*max(0,p.dot(n)-b)*.91
        if i:
            p.y+=.24*p.x;p.z-=.25*p.x+.16*p.y
            p.x=min(.701+p.z*.28,p.x);p.y=max(-.69+.24*p.x,p.y)
            p.z=min(.515-p.y*.21+.055*noise.noise(8*p),p.z)
            p.x+=.029*noise.noise(9*p+off)
        p.z=max(p.z,-.647+.035*noise.noise(4*p))
        v.co=p
    o=k._obj('stone',k._mesh(bm,'stone'),m)
    dims=[(.924,.653,.496),(.618,.546,.326)][i]
    for j,d in enumerate(dims):
        lo=min(v.co[j] for v in o.data.vertices);hi=max(v.co[j] for v in o.data.vertices)
        for v in o.data.vertices:v.co[j]=d*((v.co[j]-lo)/(hi-lo)-(.5 if j<2 else .09))
    mod=o.modifiers.new('Retain fractures','DECIMATE');mod.ratio=.568
    return pack('Rock_'+'AB'[i])
def sign():
    amber=k.mat('Faded traffic yellow','#c29742',.57,.19,wear='#603c24',wear_metal=.48,wear_amt=.68,rust=.58,dirt_amt=.67,edge=.003,scale=2.3)
    ink=k.mat('Bitumen','#1c201c',.69,wear='#645039',wear_metal=0,wear_amt=.14,dirt_amt=.4,edge=.00045)
    steel=k.lib('steel',.002)
    # The flange, enamel, type and frame share the same warped sheet coordinates.
    def point(x,y,z):
        dent=.056*exp(-((x-.414)**2/.006+(y+.097)**2/.008))+.014*sin(6*x+2*y)+.013*cos(x*12+y*4)
        dent+=max(0,-x-y*.25-.36)*.56
        return (x+.01,y-.252,.03+dent+z)
    def grid(x0,x1,y0,y1,n,m,z,mat):
        v=[point(x0+(x1-x0)*i/n,y0+(y1-y0)*j/m,z) for j in range(m+1) for i in range(n+1)]
        return mesh(v,[(p,p+1,p+n+2,p+n+1) for j in range(m) for i in range(n) for p in [j*(n+1)+i]],mat)
    sheet=grid(-.492,.492,-.155,.155,28,9,0,amber)
    mod=sheet.modifiers.new('Bent tin','SOLIDIFY');mod.thickness=.007
    for s in (-1,1):
        grid(-.466,.466,s*.126-.005,s*.126+.005,29,1,.0027,ink)
        grid(s*.463-.005,s*.463+.005,-.126,.126,1,9,.0027,ink)
        for y in (-.1,.1):C(.009,.009,point(s*.426,y,.006),steel,'Z',10,0)
    # Purpose-drawn condensed road lettering in strokes on the dented panel
    alphabet={'R':'00 06 36 33 03 30','E':'06 00 30|06 36|03 33','C':'36 06 00 30','P':'00 06 36 33 03',
              'T':'06 36|16 10','I':'06 36|16 10|00 30','O':'00 06 36 30 00','N':'00 06 30 36'}

    for j,ch in enumerate('RECEPTION'):
        for section in alphabet[ch].split('|'):
            coords=[((j-4)*.087+({1:1.5}.get(int(x),int(x))-1.5)*.018,(int(y)-3)*.021) for x,y in section.split()]
            for (x,y),(a,b) in zip(coords,coords[1:]):
                dx,dy=a-x,b-y;L=math.hypot(dx,dy);dx/=L;dy/=L
                pts=[point(x+(L*t+.006*(t*2-1))*dx+dy*s*.008,y+(L*t+.006*(t*2-1))*dy-dx*s*.008,.0045+.0001*j) for t in (0,.25,.5,.75,1) for s in (-1,1)]
                mesh(pts,[(u,u+1,u+3,u+2) for u in range(0,8,2)],ink)
def boot():
    leather=k.mat('Boot leather','#513827',.55,wear='#946843',wear_metal=0,wear_amt=.49,dirt_amt=.83,scale=7,edge=.0015,var=.31)
    black=k.lib('rubber',.0017,8);lace=k.lib('wood',.0006,8)
    def pt(x,y,z):return V((x*.916-y*.401+.26,x*.401+y*.916+.202,z))
    def rings(levels,m,n=24):
        def q(x,y,z,w,l,a):
            return pt(x+l*math.copysign(abs(cos(a))**.76,cos(a)),y+w*(1+.118*cos(a))*math.copysign(abs(sin(a))**.81,sin(a)),z)
        shell([[q(*row,tau*i/n) for i in range(n)] for row in levels],m,0)
    rings([(0,0,.012,.058,.15),(0,0,.025,.062,.157),(0,0,.037,.061,.155),(0,0,.037,.047,.13),(0,0,.012,.048,.13)],black)
    rings([(0,0,.03,.057,.151),(0,0,.058,.058,.149),(-.003,0,.077,.056,.14),(-.024,0,.09,.051,.113),(-.055,0,.106,.046,.076),(-.079,0,.127,.047,.059),(-.085,0,.158,.05,.055),(-.088,0,.195,.054,.059),(-.088,0,.192,.044,.048),(-.086,0,.121,.036,.042),(-.076,0,.043,.028,.043)],leather)
    rings([(-.088,0,.174,.053,.058),(-.088,0,.181,.056,.062),(-.088,0,.196,.055,.06),(-.088,0,.201,.047,.053),(-.088,0,.191,.043,.046),(-.088,0,.174,.045,.049)],black)
    # Rolled welt, heel pull and toe reinforcement.
    rings([(0,0,.034,.061,.155),(0,0,.042,.06,.154),(0,0,.043,.058,.151),(0,0,.034,.057,.15)],lace)
    for a,b in [((-.134,0,.174),(-.153,0,.223)),((-.153,0,.223),(-.121,0,.191))]:
        beam(pt(*a),pt(*b),.007,leather,.021,0)
    for s in (-1,1):
        for j in range(3):
            a,b=[((-.125,.042,.051),(-.09,.051,.103)),((-.09,.051,.103),(-.042,.041,.134)),((-.042,.041,.134),(-.039,.042,.172))][j]
            beam(pt(a[0],a[1]*s,a[2]),pt(b[0],b[1]*s,b[2]),.004,lace,.005,0)
    for j in range(9):
        B((.026,.098,.016),pt(-.125+.031*j,0,.009),black,.002,(0,0,.412))
    # Padded tongue under the eyelets, forefoot seam and loose lace ends
    tongue=[(.055,.081),(.018,.095),(-.009,.111),(-.026,.137),(-.028,.172),(-.037,.175),(-.04,.135),(-.021,.104),(.013,.084)]
    shell([[pt(x,y,z) for x,z in tongue] for y in (-.027,.027)],leather,0,False)
    for y in (-.027,.027):
        mesh([pt(x,y,z) for x,z in tongue],[tuple(range(len(tongue)))],leather)
    def cord(points):
        for a,b in zip(points,points[1:]):beam(pt(*a),pt(*b),.0035,lace,.0035,0)
    cord([(.074,-.051,.042),(.082,-.044,.067),(.088,-.023,.078),(.089,0,.081),(.088,.023,.078),(.082,.044,.067),(.074,.051,.042)])
    cord([(-.025,-.025,.157),(-.022,-.049,.136),(-.041,-.062,.104),(-.057,-.064,.09)])
    cord([(-.025,-.025,.157),(-.017,-.054,.153),(-.007,-.069,.117),(.018,-.06,.106)])
    for j in range(5):
        x,z=[(.035,.094),(.012,.107),(-.009,.119),(-.022,.14),(-.025,.159)][j]
        for s in (-1,1):
            a=pt(x,s*.028,z);b=pt(x-.021,-s*.028,z+.011)
            beam(a,b,.004,lace,.004,0)
            C(.005,.007,a,k.lib('brass',.0006,6),'Z',8,0)
    B((.065,.046,.009),pt(-.079,0,.087),black,.002,(0,0,.412))
def debris():
    sign();boot()
    wood=k.mat('Oak','#77573a',.74,wear='#a48155',wear_metal=0,wear_amt=.61,var=.44,edge=.003,scale=2.8,brushed=.95,dirt_amt=.79)
    rust=k.lib('rust',.0018)
    # Collapsed channel beside the sign, splinters skirting the muddy gap
    B((.675,.038,.026),(-.235,-.053,.013),rust,.004,(0,0,.043))
    r=random.Random(193)
    for j in range(11):
        x,y=r.uniform(-.54,.115),r.uniform(-.092,.018)
        k.poly([(-.051,0),(.022,-.009),(.072,0),(-.009,.007)],r.uniform(.004,.012),wood,'XY',(x,y,.004),0,1,(0,0,r.uniform(-.71,.61)))
    for j,(x,y,l,w,angle,z) in enumerate([(-.159,.175,.94,.114,.29,.019),(-.284,.212,.752,.125,-.37,.06),(-.029,.414,.743,.083,.098,.019)]):
        a=l/2;b=w/2
        k.poly([(-a,-b),(a,-b),(a-.051,-.46*b),(a+.074,-.27*b),(a-.044,.15*b),(a+.044,.66*b),(a-.063,b),(-a,b)],.039,wood,'XY',(x,y,z),.003,1,(0,0,angle))
        for q in range(6):
            t=-a+.014+q*.071;v=.039*cos(j*3+q*4)
            k.poly([(0,0),(.041,.0015),(.149+.011*q,0),(.044,-.0012)],.0008,rust,'XY',(x+t*cos(angle)-v*sin(angle),y+t*sin(angle)+v*cos(angle),z+.0195),0,1,(0,0,angle+.027*sin(q)))
        for u in (-.028,.027):
            C(.006,.012,(x+(-a+.058)*cos(angle)-u*sin(angle),y+(-a+.058)*sin(angle)+u*cos(angle),z+.021),rust,'Z',8,0)
    return pack('Debris_A')
def main(n):
    k.reset()
    grass=n.startswith('Grass');rock=n.startswith('Rock')
    i='ABC'.index(n[-1])
    a=tuft(i) if grass else stone(i) if rock else debris()
    deliver(a,700 if grass else 3000 if rock else 6000,1024 if grass else 2048)
    if grass:
        shot(a,n,-15,12,((0,.09,-.106)[i],0,.197 if i!=2 else .15),(.306,.36,.266)[i])
        shot(a,n,28,28,(0,0,.154),.143,True)
    elif rock:
        shot(a,n,-29,22,fill=1.01)
        shot(a,n,12,35,(0,-.099,(.248,.169)[i]),(.258,.184)[i],True)
    else:
        shot(a,n,-9,54,fill=1.057)
        shot(a,n,-32,29,(.228,.154,.088),.217,True)
if __name__=='__main__':
    names='Grass_A Grass_B Grass_C Rock_A Rock_B Debris_A'.split()
    for n in [n for n in names if n in sys.argv] or names:main(n)




