"""Wrong Caliber | Yardsmen. Model dimensions in mm, exported metres. +X forward.
Root pivot at floor, pelvis at the hip joint. Run from factory startup.
-- build              Export all variants, texture sets and actions, then render the group.
-- build 0            Rebuild just the hard-hat worker and shared actions (1, 2, 3 for B, C, D).
-- refresh [indices]  Rebuild using the existing .blend actions. Leave the three animation FBXs intact.
-- verify             Reimport fifteen FBXs and compare the loop endpoints.
-- motion             Render sample frames from the saved A actions.
-- study 1            Isolated face and hand study. -- check v6 0 for a dressed draft.

Each character has one skinned mesh per distance and one 2048 material shared across its LODs.
The transient displaced sculpt is regenerated at bake time. Cavity is supplied separately
and already blended into BaseColor at 62% strength. Do not multiply it twice.
The shirt, vest and pants are separate pattern surfaces with turned edges. Hidden anatomy is
omitted under clothing. The 'CullFar' face attribute marks details discarded before reduction.
The rig follows mannequin naming for the driven joints. It has its own bind pose, no helper
or twist hierarchy. Import LOD0 as a new skeleton, then LOD1 and LOD2 on the matching worker.
The normal bake uses Blender +Y tangent space. Flip green when targeting a -Y normal sampler.
Shamble and reach are in place. Fall collapses once and stays down.
Use the skeletal exporter below because kit.export selects only one static mesh.
"""
import bpy, bmesh, sys, os, random, json
from math import *
from mathutils import Vector as V, Matrix, Quaternion
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import wckit as kit
living=False
extras=None
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['build']
if __name__!='__main__':args=['library']
OUT=os.path.join(kit.EXPORT,'Zombie')
os.makedirs(OUT,exist_ok=True)
def sat(a): return max(0.,min(1.,a))
def step(x,a,b):
    t=sat((x-a)/(b-a)); return t*t*(3-2*t)
def g(x,w): return exp(-(x/w)**2)
def sp(x,p): return copysign(abs(x)**p,x)
def interp(table,x):
    for a,b in zip(table,table[1:]):
        if x<=b[0]:
            t=sat((x-a[0])/(b[0]-a[0])); return [v+(w-v)*t for v,w in zip(a[1:],b[1:])]
    return table[-1][1:]
def tint(c,k): return tuple(v*k for v in c[:3])+(1.,)
def pigment(a,b,w): return tuple(x+(y-x)*sat(w) for x,y in zip(a,b))
C=kit._hex
def material(name,rough,kind='cloth',metal=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True
    n=m.node_tree.nodes; link=m.node_tree.links.new
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    next(x for x in n if x.type=='OUTPUT_MATERIAL').name='OUT'
    def feed(a,b):
        if isinstance(a,bpy.types.NodeSocket): link(a,b)
        else: b.default_value=a
    def mix(f,a,b,op='MIX'):
        x=n.new('ShaderNodeMixRGB'); x.blend_type=op
        for i,v in enumerate((f,a,b)): feed(v,x.inputs[i])
        return x.outputs[0]
    def remap(a,l,h,lo=0.,hi=1.):
        x=n.new('ShaderNodeMapRange')
        for i,v in enumerate((a,l,h,lo,hi)): feed(v,x.inputs[i])
        return x.outputs[0]
    co=n.new('ShaderNodeTexCoord').outputs['Object']
    def noise(freq,depth=5):
        x=n.new('ShaderNodeTexNoise'); link(co,x.inputs[0]); x.inputs['Scale'].default_value=freq; x.inputs['Detail'].default_value=depth
        x.inputs['Roughness'].default_value=.67; return x.outputs
    vert=n.new('ShaderNodeVertexColor'); vert.layer_name='Patina'; bc=vert.outputs[0]
    flesh=kind=='skin'; eye=kind=='eye'
    large=noise(13 if flesh else 6); med=noise(73 if flesh else 32); fine=noise(580,3)
    if kind=='tape':bc=C('#b7b7a8' if living else '#938b74')
    if name=='Drill' and variant==1 and not living:
        # Woven checks on the mill worker's overshirt.
        split=n.new('ShaderNodeSeparateXYZ');link(co,split.inputs[0])
        def band(axis,off,width):
            def op(code,u,v):
                z=n.new('ShaderNodeMath');z.operation=code;feed(u,z.inputs[0]);feed(v,z.inputs[1]);return z.outputs[0]
            uv=op('ADD',op('MULTIPLY',split.outputs[axis],16),off)
            return remap(op('FRACT',uv,0),width-.025,width+.025,1.,0.)
        for axis in (1,2):
            bc=mix(band(axis,0,.30),bc,(.48,.52,.57,1),'MULTIPLY')
            bc=mix(band(axis,.13,.045),bc,(1.8,1.9,1.7,1),'MULTIPLY')
    if not eye:
        bc=mix(1.,bc,remap(large[0],.26,.74,.74 if living else .55,1.32),'MULTIPLY')
        bc=mix(1.,bc,remap(med[0],.29,.71,.75 if living else .56,1.43),'MULTIPLY')
        if flesh:
            warp=n.new('ShaderNodeVectorMath'); warp.operation='SCALE'; link(med[1],warp.inputs[0]); warp.inputs['Scale'].default_value=.011
            add=n.new('ShaderNodeVectorMath'); add.operation='ADD'; link(warp.outputs[0],add.inputs[0]); link(co,add.inputs[1])
            veins=n.new('ShaderNodeTexVoronoi'); veins.feature='DISTANCE_TO_EDGE'; veins.inputs['Scale'].default_value=46; link(add.outputs[0],veins.inputs[0])
            bc=mix(remap(veins.outputs[0],.004,.037,.075 if not living else .08,0),bc,C('#494357'))
            bc=mix(remap(med[0],.52,.69,0,.33 if not living else .12),bc,C('#633e40'))
            bc=mix(remap(fine[0],.62,.7,0,.42),bc,C('#43362c'))
        else:
            bc=mix(remap(med[0],.53,.655,0,.87),bc,C('#33281d'))
            bc=mix(remap(large[0],.29,.49,.84,0.),bc,C('#2e2721'))
            bc=mix(remap(fine[0],.575,.74,0,.39),bc,C('#ac9472'))
    def op(code,u,v):
        a=n.new('ShaderNodeMath');a.operation=code
        feed(u,a.inputs[0]);feed(v,a.inputs[1]);return a.outputs[0]
    def mul(a,b):return op('MULTIPLY',a,b)
    def add2(a,b):return op('ADD',a,b)
    def dist(a,b):return op('ABSOLUTE',op('SUBTRACT',a,b),0)
    sep=n.new('ShaderNodeSeparateXYZ');link(co,sep.inputs[0])
    X,Y,Z=sep.outputs
    def blot(y,z,w,h,slope=0):
        # Distorted elliptical distance in the YZ plane. Used on the front of the body.
        u=mul(op('SUBTRACT',Y,y),1/w)
        v=mul(op('SUBTRACT',Z,add2(z,mul(u,slope))),1/h)
        return add2(add2(mul(u,u),mul(v,v)),add2(remap(med[0],.29,.71,-.85,.85),remap(fine[0],.33,.67,-.38,.38)))
    height=mix(.57,med[0],fine[0])
    if not living and kind=='hair':
        # Flow.x is distance across a lock, Flow.y follows its curve. Noise in
        # these coordinates combs both the colour and tangent relief along it.
        flow=n.new('ShaderNodeAttribute');flow.attribute_name='Flow'
        def fiber(freq):
            t=n.new('ShaderNodeTexNoise');link(flow.outputs['Vector'],t.inputs[0])
            t.inputs['Scale'].default_value=freq;t.inputs['Detail'].default_value=2.
            t.inputs['Roughness'].default_value=.54;return t.outputs[0]
        ropes,strands=fiber(.19),fiber(.58)
        height=mix(.49,ropes,strands)
        bc=mix(1.,vert.outputs[0],remap(ropes,.34,.65,.14,2.05),'MULTIPLY')
        bc=mix(1.,bc,remap(strands,.31,.71,.36,1.65),'MULTIPLY')
        bc=mix(remap(large[0],.4,.69,.0,.35),bc,C('#221b15'))
        med=[height]
    elif not living and flesh:
        # Cold marbling and broken capillaries, with a few areas of intact skin.
        bc=mix(remap(large[0],.46,.67,.0,.39),bc,C('#586347'))
        bc=mix(mul(remap(veins.outputs[0],.004,.046,.6,0.),remap(large[0],.43,.59)),
               bc,C('#392b38'))
        bc=mix(remap(fine[0],.575,.675,.0,.51),bc,C('#332421'))
        front=remap(X,.066,.109)
        for cy,cz,w,h,tilt in [([-.039,.035,.032,-.037][variant],[1.635,1.627,1.694,1.631][variant],
                                .012,.006,[.010,-.014,-.005,-.011][variant]),
                               ([.031,-.032,-.039,.024][variant],[1.691,1.681,1.616,1.597][variant],.008,.004,.007)]:
            d=blot(cy,cz,w,h,tilt)
            bc=mix(mul(front,remap(d,.52,3.9,.81,0)),bc,C('#54262a'))
            bc=mix(mul(front,remap(d,.35,1.18,.98,0)),bc,C('#290e0d'))
            edge=mul(front,remap(dist(d,.96),.0,.41,.62,0.))
            bc=mix(edge,bc,C('#85372b'))
            height=mix(edge,height,(1.,1.,1.,1.))
            height=mix(mul(front,remap(d,.72,.1)),height,(.06,.06,.06,1.))
            drip=blot(cy+.003,cz-.016,.0024,.022,.001)
            bc=mix(mul(front,remap(drip,.05,1.51,.83,0)),bc,C('#481917'))
        # Dark irregular dried runs start at the mouth and continue under the chin.
        drips=blot([.014,-.012,.011,-.009][variant],1.566,.008,.033,.004)
        bc=mix(mul(front,remap(drips,.15,1.84,.86,0)),bc,C('#3b1212'))
    elif not living and kind in ('cloth','tape','leather'):
        mud=remap(add2(Z,add2(remap(large[0],.28,.72,-.16,.16),remap(med[0],.3,.7,-.093,.093))),.24,.57,.98,0)
        bc=mix(mud,bc,mix(remap(med[0],.36,.63),C('#251e17'),C('#58412b')))
        if kind!='leather':
            sweat=mul(remap(Z,1.25,1.5),remap(dist(Y,0),.07,.26,.87,.26))
            bc=mix(sweat,bc,(.37,.32,.23,1),'MULTIPLY')
            front=remap(X,.0,.083)
            side=[-.082,.107,-.065,.067][variant]
            for cy,cz,w,h,tilt in [(side,1.37,.048,.084,.042),(side*.87,1.271,.011,.118,.02),
                                    (-side*.57,1.446,.051,.051,-.026),(-side*2.6,1.19,.051,.063,.036)]:
                d=blot(cy,cz,w,h,tilt)
                soak=mul(front,remap(d,.25,1.85,.92,0))
                bc=mix(soak,bc,mix(remap(med[0],.36,.64),C('#26130f'),C('#57231c')))
                fleck=mul(remap(fine[0],.55,.62),remap(d,1.,4.,.91,0))
                bc=mix(mul(front,fleck),bc,C('#4a211b'))
            bc=mix(1.,bc,(.44,.43,.40,1),'DARKEN')
    bump=n.new('ShaderNodeBump'); bump.inputs['Distance'].default_value=.00055 if flesh else .001
    bump.inputs['Strength'].default_value=.035 if eye else .44
    if kind=='hair':bump.inputs['Distance'].default_value=.0012;bump.inputs['Strength'].default_value=.81
    link(height,bump.inputs['Height']); link(bump.outputs[0],p.inputs['Normal'])
    mtl=n.new('ShaderNodeValue'); mtl.outputs[0].default_value=metal
    for tag,sock,inp in [('BC',bc,'Base Color'),('R',remap(med[0],.28,.72,rough-.1,rough+.1),'Roughness'),('M',mtl.outputs[0],'Metallic')]:
        x=n.new('NodeReroute'); x.name=tag; link(sock,x.inputs[0]); link(sock,p.inputs[inp])
    return m

def begin(i):
    global variant,skin,cloth,workwear,eye,hide,metal,parts,swatch,shirt,pants,vest,wide,bones,cap,reflect,boot
    variant=i; random.seed(184+i)
    parts=[]; bones={}
    skin=material('Sallow',.63,'skin'); cloth=material('Drill',.82); eye=material('Cornea',.13,'eye')
    workwear=material('Canvas',.84) if i==1 else cloth
    hide=material('Leather',.55,'leather'); metal=material('Oxide',.43,'metal',.74)
    swatch=C((['#b48669','#815740','#bd9173'] if living else ['#878270','#706962','#8d8b73','#92907c'])[i])
    shirt=C(['#435465','#704840','#505650','#8f8776'][i])
    pants=C(['#4a453b','#353e48','#584d40','#363238'][i]); vest=C(['#c56226','#c3962b','#ad8e38','#443631'][i])
    cap=C('#bd8e32'); reflect=C('#b1b1a0'); boot=C('#483425')
    wide=[1.,1.16,.91,.885][i]
    if living:
        wide=[1.02,.96,1.07][i];shirt=C(['#5c604b','#46535a','#786346'][i])
        pants=C(['#464539','#4d493d','#414746'][i]);boot=C('#352b23')
def blends(a,b,t):
    t=sat(t); return {k:v for k,v in ((a,1-t),(b,t)) if v>1e-6}
def chain(z,rows):
    for (za,a),(zb,b) in zip(rows,rows[1:]):
        if z<=zb:return blends(a,b,step(z,za,zb))
    return rows[-1][1]
def obj(name,points,faces,m,col,bind,sharp=False):
    me=bpy.data.meshes.new(name)
    me.from_pydata([V(q)*.001 for q in points],[],faces); me.update()
    o=kit._obj(name,me,m); parts.append(o)
    attr=me.color_attributes.new(name='Patina',type='FLOAT_COLOR',domain='POINT')
    groups={}
    for i,q in enumerate(points):
        attr.data[i].color=col(q,i) if callable(col) else col
        weights=bind(q,i) if callable(bind) else bind
        for b,w in ({weights:1} if isinstance(weights,str) else weights).items():
            if b not in groups: groups[b]=o.vertex_groups.new(name=b)
            groups[b].add([i],w,'REPLACE')
    if not living and name in ('Cranium','Tarsal rim','Globe','Iris','Naris','Oral vault','Vermilion','Enamel','Whiskers'):
        me.attributes.new('Portrait','BOOLEAN','POINT').data.foreach_set('value',[True]*len(me.vertices))
    for f in me.polygons:f.use_smooth=not sharp
    return o
def surface(name,rows,m,col,bind,closed=True,caps=False,flip=False,skip=None,thick=0,sharp=False):
    n=len(rows[0]); faces=[]
    for j in range(len(rows)-1):
        for i in range(n-int(not closed)):
            if skip and skip(j,i): continue
            a=j*n+i; b=j*n+(i+1)%n; faces.append((a,b,b+n,a+n))
    if caps:faces.extend([tuple(reversed(range(n))),tuple(range(len(rows)*n-n,len(rows)*n))])
    if flip:faces=[f[::-1] for f in faces]
    o=obj(name,[v for row in rows for v in row],faces,m,col,bind,sharp)
    if thick:
        md=o.modifiers.new('Hem','SOLIDIFY'); md.thickness=thick*.001; md.offset=-1; md.use_rim_only=True
    return o
def loft(name,table,n,m,c,b,fn=None,powr=1.,caps=True,thick=0):
    rows=[]
    for j,(z,x,y,rx,ry) in enumerate(table):
        row=[]
        for i in range(n):
            t=tau*i/n
            q=(x+rx*sp(cos(t),powr),y+ry*sp(sin(t),powr),z)
            row.append(fn(*q,t,j) if fn else q)
        rows.append(row)
    return surface(name,rows,m,c,b,caps=caps,thick=thick)
def oval(name,center,r,m,c,b,n=12,h=7,rot=None):
    rows=[]
    for j in range(h+1):
        a=pi*(j/h-.5)*.985
        row=[]
        for i in range(n):
            t=tau*i/n; v=V((r[0]*cos(t)*cos(a),r[1]*sin(t)*cos(a),r[2]*sin(a)))
            row.append(V(center)+(rot@v if rot else v))
        rows.append(row)
    return surface(name,rows,m,c,b,caps=True)
def cord(name,path,r,m,c,b,n=6,axis=(1,0,0),flat=1):
    rows=[]; path=list(map(V,path))
    for j,q in enumerate(path):
        d=(path[min(j+1,len(path)-1)]-path[max(j-1,0)]).normalized()
        u=d.cross(V(axis)).normalized()
        if u.length<.01:u=d.orthogonal().normalized()
        v=d.cross(u)
        rad=r[j] if isinstance(r,list) else r
        rows.append([q+rad*(u*cos(tau*i/n)+v*flat*sin(tau*i/n)) for i in range(n)])
    return surface(name,rows,m,c,b,caps=True)
def head():
    # Skull axial profile, front facial plane and sampled expression muscles.
    profile=[(1538,111,75,15),(1541,125,60,24),(1546,133,43,32),(1553,136,26,40),(1564,134,13,46),(1576,143,3,54),(1595,150,-7,57),(1615,148,-20,61),(1631,144,-29,68),(1647,142,-34,72),(1663,140,-36,71),(1684,145,-35,72),(1702,141,-32,74),(1724,134,-27,73),(1742,124,-19,68),(1756,110,-7,59),(1768,96,7,45),(1776,78,24,28),(1780,55,47,5)]
    def form(y,z):
        u=abs(y); sg=1 if y>0 else -1
        x,b,w=interp(profile,z)
        def f(a,h,s,t):return g(u-a,s)*g(z-h,t)
        x-= (x-b)*.5*(1-sqrt(max(0.,1-(u/w)**2.55)))
        x+= 8*f(41,1642,17,11)-(2 if living else [15,11,18,13][variant])*f(45,1608,15,25)-5*f(58,1673,11,16)
        x+= (5 if living or variant==3 else 9)*f(25,1683+sg-0.15*(u-25),23,7)+5*f(7,1680,8,13)-12*f(31,1664,20,12)
        x+= 3*f(31,1651+.011*(u-32)**2,17,3)-2.5*f(31,1648,16,3)+1.7*f(30,1657,13,1.7)
        x+= 1.7*f(17,1628,3,6)-2.7*f(18,1623,2,5)+4*f(0,1654,10,28)+16*f(0,1641,9,22)+20*f(0,1629,10,8)+13*f(12,1625,5,5)
        x-= 3*f(8,1622,4,2.2)+1.8*f(0,1612,3,7)
        fold=17+.42*(1624-z); x+= (3*g(u-fold+3,4)-4*g(u-fold,2.7))*g(z-1604,23)
        x-=2.4*f(27,1585,3,10)+2.7*f(27+.25*(1580-z),1570,3,11)
        x+= 4*f(0,1604,21,11)+4*f(0,1551,23,8)-5*f(25,1587,7,12)
        # Individual cheek volume, alar width, brow wrinkles and asymmetry.
        x+=([1,7,-2,4][variant] + (4 if living else 0))*f(37,1600,21,32)
        x+=[-2,3,4,-4][variant]*f(0,1633,[9,16,7,8][variant],18)
        x+=.8*sin(z*.79+cos(y*.1))*f(0,1701,38,12)*[.7,1.7,1,.22][variant]
        if not living:
            x-=5*f(31,1664,24,17)+3.8*f(24,1653,20,6)
            x+=3.1*f(40,1640,14,6)-3.3*f(38,1615,14,15)
            x+=2.3*f(26,1681+.24*(u-25),19,4)-2*f(10,1688,3,10)
            x-=2.4*f(20,1590,5,10)*step(y,-4,15)
        return x
    def color(q,i):
        x,y,z=q; u=abs(y); front=step(x,72,117)
        a=g(u-31,24)*g(z-1662,18); h=g(u-44,17)*g(z-1609,20)
        k=pigment(swatch,C('#45333c'),front*(a*(.44 if living else .97)+(.19 if living else .58)*h))
        k=pigment(k,C('#825247'),front*.54*g(u,16)*g(z-1624,10))
        if not living:
            stain=.97*g(u,33)*g(z-1587,19)+.72*g(y+18+4*sin(z*.12),11)*g(z-1567,23)
            k=pigment(k,C('#3a1617'),front*stain*(.96+.22*sin(y*.35+z*.36)))
            k=pigment(k,C('#422b38'),front*.76*g(y-34,16)*g(z-1645,10))
            k=pigment(k,C('#1c1418'),front*1.14*g(u-31,23)*g(z-1663,14))
            k=pigment(k,C('#36352a'),front*.76*g(u-42,14)*g(z-1611,21))
            k=pigment(k,C('#38231e'),front*.60*g(u-(17+.42*(1624-z)),4)*g(z-1604,20))
            k=pigment(k,C('#3b1616'),front*.78*g(y-17,10)*g(z-1593,19))
            if variant==1:
                k=pigment(k,C('#352a23'),front*.95*g(u-10,14)*g(z-1606+.31*u,6))
        line=[1728,1762,1710,1716][variant]
        hair=step(z,1665+(line-1665)*front+6*sin(.08*y),1675+(line-1665)*front+6*sin(.08*y))
        k=pigment(k,C(['#393027','#59514b','#292424','#473127'][variant]),hair*.97)
        k=pigment(k,C('#362d28'),front*g(u-30,22)*g(z-(1684-.18*(u-24)),3.7))
        if variant!=3:
            k=pigment(k,C('#403731'),front*([.31,.66,.44][variant])*step(z,1606,1550)*(.90+.09*sin(y)*cos(z*4)))
        return k
    # Eye and mouth rows pulled onto anatomically curved borders.
    zs=[1538,1541,1546,1549,1553,1560,1565,1570,1574,1577,1582,1588,1595,1601,1605,1608,1612,1617,1620,1623,1626,1629,1633,1638,1643,1648,1651,1654,1657,1660,1664,1669,1672,1676,1680,1684,1688,1694,1702,1714,1724,1734,1742,1750,1756,1762,1768,1773,1776,1780]
    ys=[0,3,6,9,12,15,17,19,21,24,27,30,33,36,39,42,44,46,49,52,55,58,61,64,67,69,71]
    rows=[]
    for z in zs:
        x,back,w=interp(profile,z); row=[]
        for a in range(-26,27):
            u=ys[abs(a)]; y=copysign(u,a)*min(1,w/71) if z<1561 or z>1694 else copysign(u,a)*min(1,w/71) if u>46 else copysign(u,a)
            if z<=1694:
                mapped=u if u<=46 else 46+(u-46)*(w-46)/25
                factor=step(z,1550,1575)
                y=copysign((1-factor)*u*w/71+factor*mapped,a)
            v=abs(y); zz=z
            if 17<=u<=46 and 1648<=z<=1680:
                t=(u-17)/29; arc=sin(pi*t)**.69
                e=1663+1.4*t+(.65 if a>0 else -.65)
                low=e-5*arc; high=e+(5.6 if a>0 else 3.4)*arc
                zz=interp([(1648,1648),(1657,low-2),(1660,low),(1664,(low+high)*.5),(1669,high),(1672,high+2),(1680,1680)],z)[0]
            if u<=24 and 1560<=z<=1617:
                t=u/24; k=sqrt(max(0,1-t*t)); e=(1593 if living else 1588)+1.9*y/24+1.1*g(u-6,4)
                gap=.052 if living else [1,.62,.85,.57][variant]
                low=e-16*k*gap; high=e+(12+1.5*g(u-6,5))*k*gap
                if not living:
                    high+=k*(6.2*g(y-15,4)+2.1*sin(.53*y+variant))
                    low-=k*(3.8*g(y+11,3)+1.7*sin(y*.61))
                zz=interp([(1560,1560),(1574,low-3),(1577,low),(1588,e),(1601,high),(1605,high+3),(1617,1617)],z)[0]
            xx=form(y,zz)
            if 17<=u<=46 and 1654<=z<=1676:
                ball=(119 if living else 113.8)+sqrt(max(0,14.7**2-(u-31.5)**2-(zz-1664)**2))
                xx=max(xx,ball+1.4)+1.5*g(z-1669,2)
            if u<=24 and 1574<=z<=1605:xx+=(2.8+1.8*(z in [1574,1605]))*(1-(u/24)**3)
            xx+=1.8*g(v-5,2)*g(zz-1689,9)-1.1*g(v-10,2)*g(zz-1689,9)
            if u==71:xx=(x+back)*.5
            row.append((xx,y,zz))
        for i in range(1,18):
            t=pi*i/18; row.append(((x+back)*.5-(x-back)*.5*sin(t),w*cos(t),z))
        rows.append(row)
    def skip(j,i):
        u=abs(i+.5-26)
        return (6<u<17 and 1660<=zs[j]<1669) or (u<9 and 1577<=zs[j]<1601)
    skull=surface('Cranium',rows,skin,color,'head',caps=True,skip=skip)
    for s in [-1,1]:
        for up,idx in [(1,31),(-1,29)]:
            path=[V(rows[idx][26+s*i])+V((.45,0,0)) for i in range(6,18)]
            cord('Tarsal rim',path,[.4]+[1.85 if up>0 else 1.56]*10+[.4],skin,(tint(swatch,.67) if living else C('#503333')) if up<0 else C('#392525'),'head',6)
        oval('Globe',(119 if living else 113.8,s*31.5,1664),(14.7,14.7,14.7),eye,C('#b8aea1') if living else C('#a6a297'),'head',24,14,Matrix.Rotation(pi*.5,3,'Y'))
        irisrows=[]; colors=[]
        for rad,shade in zip((6.2,5.4,4.6,3.1,2.3,1.8,.05),
              (['#362a24','#584734','#866948','#51422f','#271f18','#120f0d','#100e0c'] if living else
               ['#4a4742','#585e57','#8f9082','#81847b','#676e69','#525651','#707972'])):
            ring=[]
            for k in range(20):
                y=rad*sin(tau*k/20)+(.2 if living else s*1.1)
                z=rad*cos(tau*k/20)+(0 if living else (.7+s*.65))
                ring.append(((119.35 if living else 114.15)+sqrt(14.7**2-y*y-z*z),31.5*s+y,1664+z))
                colors.append(tint(C(shade),1+.12*sin(17*k)))
            irisrows.append(ring)
        surface('Iris',irisrows,eye,lambda q,i:colors[i],'head')
        cord('Antihelix',[(56,s*80,1626),(50,s*78,1634),(49,s*78,1646),(54,s*80,1655)],[1,2.5,2.3,.6],skin,tint(swatch,.84),'head',6,(0,1,0))
        oval('Naris',(form(8,1622)+1,s*8,1622),(2.5,3.7,1.8),skin,C('#221e1a'),'head',10,5)
        oval('Auricle',(54,s*66,1639),(15,12,28),skin,tint(swatch,.83),'head',14,9)
        oval('Concha',(54,s*76,1639),(8,2.4,15),skin,C('#544737'),'head',10,6)
        cord('Helix',[(55,s*76,1617),(44,s*78,1627),(41,s*77,1647),(45,s*77,1659),(54,s*77,1662),(61,s*76,1654),(61,s*78,1641)],[2,3,3.5,3.5,3,3,1],skin,swatch,'head',7,(0,1,0))
    # Recessed oral cavity and worn incisors
    ring=[rows[zs.index(1577)][i] for i in range(17,36)]+[rows[zs.index(1601)][i] for i in range(34,17,-1)]
    surface('Oral vault',[ring,[(x-7,y*.95,z) for x,y,z in ring],[(113,y*.8,1587+(z-1587)*.81) for x,y,z in ring],[(106,y*.01,1587+(z-1587)*.01) for x,y,z in ring]],skin,C('#201817'),'head',flip=True)
    for z in (1577,1601):
        lip=[V(q)+V((.35,0,1.2 if z==1601 else -1.2)) for q in rows[zs.index(z)][17:36]]
        cord('Vermilion',lip,[(.6+2.6*sin(pi*j/18)**.72)*(1 if living else 1-.94*g(j-(14 if z==1601 else 5),1.55)+.19*sin(j*3.5)) for j in range(19)],skin,C('#895744') if living else C('#511f1e'),'head',8,flat=.78)
    if living:return
    gap=[1,.62,.85,.57][variant]
    for top in (True,False):
        for j in range(-3,3):
            y=7*(j+.5)
            if (j==1 and not top) or (j==-3 and top):continue
            z=(1588+(10 if top else -13)*gap)+1.8*y/24+random.uniform(-1,1)
            x=form(y,1600 if top else 1574)-4-.007*y*y
            z+=1.8*sin(j*7.9+variant)
            loft('Enamel',[(z+h*(.57 if j==0 and top else 1),x+.21*h*sin(j*3.2),y+.14*h*cos(j),3.4*r,3.25*r) for h,r in [(-4,.77),(-3,1),(3,1),(5,.7)]],7,hide,C('#c5b48c' if j%3 else '#90764c'),'head',powr=.56)


def side(s): return '_l' if s>0 else '_r'
def hand(s):
    start=len(parts)
    S=side(s); B='hand'+S
    def bind(q,i):return blends(B,'lowerarm'+S,step(q[2],872,921))
    palm=[(799,59,300,30,10),(804,63,300,39,15),(813,65,300,44,18),(831,66,300,43,21),(847,66,301,41,23),(865,67,304,35,21),(887,68,305,29,19),(903,66,305,28,20),(915,63,304,27,20)]
    def palmfn(x,y,z,t,j):
        ridges=sum(g(x-(base+(67-base)*step(z,810,905)*.71),5) for base in (96,75,54,34))
        y+=(ridges*(6.8*g(z-849,37)+8*g(z-813,9))-2*g(z-829,6))*max(0,sin(t))
        return x,s*y,z+(.11*(x-65) if j<3 else 0)
    loft('Palm',palm,40,skin,swatch,bind,palmfn,.81)
    oval('Thenar',(89,290*s,848),(22,19,33),skin,swatch,B,12,7,Matrix.Rotation(-.36,3,'Y'))
    for j,(name,base,length,rad) in enumerate(zip(('index','middle','ring','pinky','thumb'),(96,75,54,34,99),(94,105,96,78,71),(10.6,11,10,8.9,12))):
        thumb=j==4; curl=[21,30,36,39,0][j]
        def pos(t):
            if thumb:return V((base+39*t-11*t*t,s*(295-44*t),860-48*t))
            return V((base+(1.5-j)*8*t+7*t*t,s*(300+2*j-curl*t**2.06),817-2*j-length*(t-.15*t**3)))
        names=[name+'_0'+str(k)+S for k in (1,2,3)]
        for k,(a,b) in enumerate(zip((0,.43,.73),(.43,.73,1))):
            bones[names[k]]=(pos(a),pos(b),names[k-1] if k else B)
        ts=[0,.14,.31,.405,.455,.56,.695,.75,.82,.93,.98,1]
        def weights(q,i):
            t=ts[i//9]
            if t<.23:return blends(B,names[0],step(t,0,.23))
            return blends(names[0],names[1],step(t,.32,.54)) if t<.59 else blends(names[1],names[2],step(t,.61,.84))
        cord(name,[pos(t) for t in ts],[rad*v for v in [1.15,1,.86,.94,.93,.8,.81,.84,.78,.73,.61,.31]],skin,lambda q,i:tint(swatch,.71+.29*abs(sin(ts[i//9]*7))),weights,9,(0,s,0),.94)
        tang=(pos(.99)-pos(.8)).normalized()
        normal=(V((1,0,0)) if thumb else V((0,s,0)))
        normal=(normal-tang*tang.dot(normal)).normalized()
        rot=Matrix((tang.cross(normal),tang,normal)).transposed()
        oval('Nail',pos(.866)+normal*rad*.677,(rad*.52,6.4,.97),hide,C('#776548'),names[2],8,4,rot)
        
    union_hand(parts[start:],s)
def activate(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def join(obs,name):
    activate(obs[0])
    for o in obs:o.select_set(True)
    if len(obs)>1:bpy.ops.object.join()
    ob=bpy.context.object; ob.name=ob.data.name=name; return ob
def apply(o,mod):
    activate(o); bpy.ops.object.modifier_apply(modifier=mod.name)
def reduce(o,amount):
    if amount<.997:
        mod=o.modifiers.new('Budget','DECIMATE');mod.ratio=amount;mod.use_collapse_triangulate=True;apply(o,mod)
def tris(o):return sum(len(f.vertices)-2 for f in o.data.polygons)
def union_hand(obs,s):
    # Fuse webbing into palm. Transfer authored joint envelopes from the articulated cage.
    src=[o for o in obs if not o.name.startswith('Nail')]+[o for o in parts if o.name.startswith('Forearm')]
    for o in src:parts.remove(o)
    cage=join(src,'HandCage')
    result=cage.copy();result.data=cage.data.copy();bpy.context.collection.objects.link(result)
    activate(result); result.data.remesh_voxel_size=.00155;result.data.use_remesh_preserve_volume=True
    bpy.ops.object.voxel_remesh()
    md=result.modifiers.new('Web','SMOOTH');md.factor=.68;md.iterations=5;apply(result,md)
    reduce(result,2650/tris(result))
    md=result.modifiers.new('Weights','DATA_TRANSFER');md.object=cage;md.use_vert_data=True;md.data_types_verts={'VGROUP_WEIGHTS'};md.vert_mapping='POLYINTERP_NEAREST'
    apply(result,md)
    result.data.materials.clear();result.data.materials.append(skin)
    attr=result.data.color_attributes.get('Patina') or result.data.color_attributes.new(name='Patina',type='FLOAT_COLOR',domain='POINT')
    for v in result.data.vertices:
        x,y,z=v.co*1000
        k=.77+.23*step(z,756,856)-.19*g(z-812,8)-.19*g(z-777,6)-.29*g(z-1134,57)
        attr.data[v.index].color=pigment(tint(swatch,k),C('#492623'),.43*g(z-812,9)+.26*g(z-777,7)+.75*step(z,812,744)*(.8+.2*sin(x*.3+y*.2)))
    for f in result.data.polygons:f.use_smooth=True
    result.name='Hand'+side(s); parts.append(result);bpy.data.objects.remove(cage,do_unlink=True)
def torso_bind(q,i):
    return chain(q[2],[(990,'pelvis'),(1070,'spine_01'),(1160,'spine_02'),(1250,'spine_03'),(1340,'spine_04'),(1430,'spine_05'),(1510,'neck_01'),(1570,'head')])
def neck():
    profile=[(1293,4,0,104,126),(1352,8,0,117,150),(1380,10,0,114,140),(1432,16,0,98,125),(1468,20,0,76,94),(1507,32,0,65,62),(1530,37,0,63,57),(1550,39,0,61,54),(1580,40,0,60,54),(1610,44,0,54,52)]
    def contour(x,y,z,t,j):
        ridge=g(abs(y)-(9+.28*(z-1410)),10)*g(z-1505,92)
        f=(5*ridge+3*g(y,13)*g(z-1506,22)-2*g(y,24)*g(z-1454,27))*max(0,cos(t))
        return x+f,y+f*sin(t),z
    loft('Neck',[(z,*interp(profile,z)) for z in range(1293,1612,10)],40,skin,swatch,torso_bind,contour)
def study(num):
    kit.reset();begin(0);head();neck();hand(-1)
    for i,(focus,r,yaw,pitch) in enumerate([((.098,0,1.654),.158,-72,-4),((.069,-.297,.817),.124,-8,6)]):
        kit.render(parts,'zombie_study%s_%s.jpg'%(num,['face','hand'][i]),yaw,pitch,res=(660,660),samples=7,lens=78,focus=focus,focus_radius=r)



# Workwear. Pattern pieces share a sampled profile so tape follows the fabric.
def folds(t,z,seed,amount):
    # Bias compression folds diagonally across the joint, fading around the back.
    wave=z*.094+1.94*sin(2*t+z*.009+seed)+.6*sin(t*3+seed)
    return amount*(.35*sin(5*t+z*.012+seed)+.15*sin(9*t-z*.014+2*seed)+
                   .59*sin(wave)+.19*sin(wave*2+.9))
def clothcolor(c,level=1):
    return lambda q,i:tint(c,level*(.83+.17*sin(q[2]*.041+q[1]*.022)+.08*sin(q[0]*.07)))
def arm_bind(s):
    S=side(s)
    def bind(q,i):
        x,y,z=q
        if z<1260:return chain(z,[(873,'hand'+S),(923,'lowerarm'+S),(1100,'lowerarm'+S),(1212,'upperarm'+S)])
        return blends('upperarm'+S,'clavicle'+S,step(z-.65*(abs(y)-190),1350,1500))
    return bind
def arms(s):
    B=arm_bind(s); S=side(s)
    arm=[(890,67,305,27,19),(912,63,304,30,23),(935,57,302,30,24),(978,45,298,33,29),(1030,32,292,41,36),(1086,16,283,49,41),(1129,7,277,46,41),(1157,0,274,42,39),(1195,2,264,43,41),(1278,6,242,51,49),(1353,10,219,57,57),(1416,13,197,64,61),(1453,12,192,45,41)]
    hem=917 if living else [1108,953,1230,1050][variant]+s*13
    arm=[row for row in arm if row[0]<hem]+[(hem+24,*interp(arm,hem+24))]
    if not living:loft('Forearm',[(z,x,s*y,a*(1-.38*step(z,hem-14,hem+24)),b*(1-.38*step(z,hem-14,hem+24))) for z,x,y,a,b in arm],16,skin,lambda q,i:tint(swatch,.98-.34*g(q[2]-1154,42)),B,
         lambda x,y,z,t,j:(x+g(z-1071,70)*4*sin(t*4+.014*z),y,z))
    prof=[(926,62,303,46,43),(1050,24,289,55,50),(1144,3,275,63,55),(1190,3,265,65,61),(1320,9,232,71,68),(1383,9,215,70,64),(1429,8,190,69,64),(1450,9,181,58,53),(1469,10,164,33,33),(1478,10,149,4,4)]
    zs=[hem,hem+11,hem+24,hem+32,hem+41]+list(range(hem+56,1419,12))+[1429,1440,1450,1460,1469,1478]
    def wrink(x,y,z,t,j):
        f=folds(t,z,s,3+6*g(z-1158,90)+3*g(z-hem-42,37))*step(z,1475,1414)
        d=4*cos(3*t)+3*sin(2*t+s)
        if not living and variant in (2,3) and j<2 and s<0:d-=g(t-4.5,.26)*(28 if j==0 else 9)
        f-= (7 if variant==3 else 3)*step(z,1450,1354)*step(z,hem+8,hem+60)
        return x+f*cos(t),y+f*sin(t)-s*(16+12*(variant==3))*step(z,1260,1445),z+d-6*step(z,1455,1491)
    tab=[]
    for j,z in enumerate(zs):
        x,y,a,b=interp(prof,z);r=(3 if j in (1,2) else 0)-4*step(z,1380,1190);tab.append((z,x,s*y,a+r,b+r))
    loft('Sleeve',tab,28,cloth,clothcolor(shirt),B,wrink,caps=False,thick=2.6)
    if variant!=2 or living:
        edge=[]
        for j,(z,x,y,a,b) in enumerate(tab[:4]):
            edge.append((z,x,y,a+2,b+2))
        loft('Turned cuff',edge,24,cloth,clothcolor(shirt,.83),B,wrink,caps=False,thick=3)
    hand(s)
def torso():
    prof=[(887,0,129,185),(931,0,128,181),(985,0,119,174),(1040,-6,106,152),(1125,-9,106,152),(1200,-6,112,161),(1280,-4,123,179),(1345,-1,131,199),(1402,3,126,210),(1443,7,109,206),(1469,11,91,177),(1486,14,83,125),(1500,18,75,74)]
    def point(t,z,add=0):
        x,rx,ry=interp(prof,z)
        f=folds(t,z,variant,3.2+4.3*g(z-1040,105))+2.1*sin(t*16+z*.007)
        belly=(26*g(z-1110,151) if variant==1 and not living else 0)+ (24*g(z-1310,71)*g(abs(sin(t))-.38,.36) if variant==3 else 0)
        return V((x+(rx*wide**.75+f+add+belly*max(0,cos(t)))*sp(cos(t),.87),(ry*wide+f+add)*sp(sin(t),.87),z))
    def anchor(q,i):
        x,y,z=q; s=1 if y>0 else -1
        if z>1340:
            c=step(abs(y),95,213)*step(z,1340,1435)
            t=step(z,1340,1430)
            return {k:v for k,v in [('spine_04',(1-t)*(1-c)),('spine_05',t*(1-c)),('clavicle'+side(s),c)] if v>1e-6}
        return torso_bind(q,i)
    loft('Yoke',[(1444,10,0,104,159),(1474,15,0,89,140),(1493,14,0,78,103),(1504,17,0,72,79)],28,cloth,tint(shirt,.71),anchor,
         lambda x,y,z,t,j:(x-20*max(0,cos(t)),y,z-42*max(0,cos(t))**4),caps=False,thick=3)
    def pattern(name,zs,coat=False):
        rows=[]; nt=48
        for j,z in enumerate(zs):
            row=[]
            for i in range(nt+1):
                v=i/nt; a=(.19+.24*step(z,1230,1495) if coat else .015+.42*step(z,1334,1495))
                a+=.024*sin(z*.044+variant) if coat else 0
                t=a+(tau-2*a)*v
                dz=0
                if j==0:
                    dz=7*sin(t*3+variant)+4*cos(t*6)
                    if not living:dz-=(41 if variant==3 else 24)*g(i-(37 if coat else 6+variant*2),.81)
                q=point(t,z,15 if coat else 0); q.z+=dz+2*sin(5*t+z*.012)
                if coat and z>1250:
                    q.y*=1-.04*step(z,1250,1440)
                    q.z+=8*step(z,1410,1490)
                if z==zs[-1]:
                    q.x=25+.60*(q.x-25);q.y*=.64;q.z-=4
                row.append(q)
            rows.append(row)
        def armhole(j,i):return coat and zs[j]>=1260 and zs[j]<1460 and (6<=i<16 or 32<=i<42)
        def shade(q,i):
            a=i%(nt+1);j=i//(nt+1)
            base=vest if coat else shirt
            if coat and a in (2,6,42,46,17,21,27,31):base=tint(vest,.68)
            if a in (0,nt) or j==0:base=tint(base,.41)
            return tint(base,.76+.19*sin(q.z*.02+q.y*.029)+.18*cos(q.y*.057+q.x*.043))
        piece=surface(name,rows,cloth,shade,anchor,False,skip=armhole,thick=2.8)
        if coat:
            # Reflective fabric is sewn to the vest with square edges.
            tape=material('Glass bead tape',.44,'tape',.12)
            piece.data.materials.append(tape)
            for f in piece.data.polygons:
                i=f.vertices[0]%(nt+1); j=f.vertices[0]//(nt+1)
                if i in (3,4,18,19,28,29,43,44) or 1085<=zs[j]<1130 or 1170<=zs[j]<1215:f.material_index=1
        for ii in (0,-1):
            cord(name+' piping',[q[ii]+V((2,0,0)) for q in rows],2.9 if coat else 2,cloth,tint(boot,.65) if coat else tint(shirt,1.2),anchor,5)
        return rows
    shirtrows=pattern('Shirt',[914,937,960,980,1002,1016,1031,1048,1062,1084,1100,1122,1147,1173,1200,1231,1256,1280,1310,1340,1370,1402,1430,1452,1469,1486,1500])
    # Placket, throat opening, pressed collar and top-stitched breast pockets
    placket=[]
    for j,row in enumerate(shirtrows[:20]):
        q=row[0]; placket.append([q+V((1,-22,0)),q+V((4,6,0))])
        if j in [2,6,10,13,16,19]:oval('Snap',q+V((5,-8,0)),(2.5,6,6),metal,C('#807968'),anchor,8,4)
    surface('Placket',placket,cloth,tint(shirt,.8),anchor,False,thick=2)
    for s in (-1,1):
        rows=[[(140,s*22,1340),(147,s*58,1364),(144,s*91,1371)],[(137,s*49,1410),(145,s*77,1414),(130,s*103,1433)],[(98,s*57,1473),(90,s*79,1474),(82,s*99,1463)],[(47,s*72,1509),(27,s*80,1507),(9,s*87,1493)]]
        surface('Collar',rows,cloth,clothcolor(shirt,1.27),anchor,False,flip=s<0,thick=4)
        if variant==1:
            for j in (0,1):
                zs=([1210,1226,1300,1320],[1284,1319,1325])[j]
                rows=[[point(s*(.26+i*.092),z,5+4*j)+V((0,0,9*abs(i-3) if k==0 else 0)) for i in range(7)] for k,z in enumerate(zs)]
                surface('Pocket',rows,cloth,tint(shirt,1.14+.19*j),anchor,False,flip=s<0,thick=3)
    if not living and variant in (0,2):pattern('Vest',[966,985,1013,1038,1060,1080,1085,1107,1130,1135,1151,1165,1170,1192,1215,1220,1240,1260,1295,1320,1350,1380,1410,1440,1460,1477,1490,1499],True)
def hardhat():
    def shape(x,y,z,t,j):
        return x+max(cos(t),0)**5*(36 if j in (1,2) else 0),y,z-.06*(x-51)
    loft('Hardhat',[(1690,51,0,100,87),(1693,51,0,117,102),(1698,51,0,117,102),(1700,51,0,104,91),(1712,51,0,104,90),(1715,51,0,101,88),(1746,51,0,95,85),(1774,51,0,82,74),(1793,51,0,62,54),(1803,51,0,35,30),(1805,51,0,5,5)],64,hide,cap,'head',shape,caps=False,thick=3)
    for y in (-34,0,34):
        path=[]
        for i in range(25):
            t=pi*(.09+.82*i/24);x=51+102*sp(cos(t),.87)*sqrt(1-(y/92)**2); z=1710+97*sp(sin(t),.87)*sqrt(1-(y/92)**2)-.06*(x-51)
            path.append((x,y,z))
        cord('Crown rib',path,[1]+[4]*23+[1],hide,cap,'head',9,(0,1,0),1.45)


def legs(s):
    S=side(s)
    def bind(q,i):
        x,y,z=q
        if z<99:return blends('foot'+S,'ball'+S,step(x,77,151)*step(z,99,42))
        return chain(z,[(99,'foot'+S),(223,'calf'+S),(398,'calf'+S),(541,'thigh'+S),(822,'thigh'+S),(1003,'pelvis')])
    prof=[(125,-6,136,62,58),(155,-6,134,72,65),(195,-6,131,66,59),(240,-6,129,63,60),(338,0,122,73,65),(407,11,117,68,60),(461,22,114,67,63),(502,21,113,73,68),(563,14,110,77,70),(660,2,105,82,74),(777,-3,98,93,83),(855,-6,88,104,91),(903,-8,83,100,85),(958,-9,81,99,81),(1012,-8,82,94,78)]
    tab=[]
    for z in [137,148,160,176,185,195,212,229,246,264,306,350,382,398,414,432,451,467,486,506,522,538,565,589,622,669,719,764,804,833,849,868,894,921,955,982,1012]:
        x,y,a,b=interp(prof,z);adj=1+(wide-1)*step(z,190,870)
        tab.append((z,x,s*y*adj,a*adj,b*adj))
    def wr(x,y,z,t,j):
        amp=3.1+7*g(z-195,70)+7.4*g(z-460,95)+3*g(z-824,74)
        f=folds(t,z,s*2.4,amp)
        return x+cos(t)*f,y+sin(t)*f,z+5*sin(t*3+z*.011)+2*sin(t*6+s)
    for j in range(len(tab)-1,0,-1):
        if 151<tab[j][0]<244 or 391<tab[j][0]<535:
            tab.insert(j,tuple((a+b)*.5 for a,b in zip(tab[j-1],tab[j])))
    loft('Pants',tab,32,workwear,lambda q,i:tint(pants,.83+.18*sin(q[2]*.04+s)-.27*g(q[2]-160,82)),bind,wr,.91,False,3)
    pocket=[]
    for j,z in enumerate([550,562,590,651,665,681]):
        x,y,a,b=interp(prof,z)
        row=[]
        for u,t in enumerate([.92,1.11,1.33,1.57,1.81,2.03,2.22]):
            adj=1+(wide-1)*step(z,190,870)
            q=V(wr(x+a*adj*sp(cos(t),.91),s*adj*(y+b*sp(sin(t),.91)),z,t*s,3))
            q.y+=s*([-11,9,11,9,16,-10][j] if u not in (0,6) else -11)
            row.append(q)
        pocket.append(row)
    if variant!=3:surface('Cargo flap',pocket,workwear,tint(pants,1.16),bind,False,flip=s<0,thick=3)
    y=136*s
    def shoe(x,Y,z,t,j):
        crease=2.8*sin(z*.24+.09*Y)*g(z-126,33)+2.3*sin(x*.21+.03*Y)*g(x-106,37)*g(z-90,18)
        return x+crease*cos(t),Y+crease*sin(t)+(x*.084+.03*z)*s,z+5*step(x,133,196)+2.6*sin(x*.25+Y*.04)*g(x-117,37)*g(z-88,15)
    for name,tab,c in [('Welt',[(0,49,143,61),(11,49,144,62),(27,49,145,63),(31,49,142,62),(36,49,143,62)],C('#211e19')),
                       ('Boot',[(30,49,141,60),(49,49,141,60),(70,47,138,59),(81,43,131,58),(89,33,120,57),(102,14,94,55),(126,0,74,55),(155,-4,54,47),(191,-7,47,42),(201,-7,44,39)],boot)]:
        if name=='Boot':
            tab=[(z,*interp(tab,z)) for z in [30,46,57,70,77,81,85,89,94,99,103,108,113,118,123,129,136,144,155,191,201]]
        loft(name,[(z,x,y,a,b) for z,x,a,b in tab],28,hide,c,bind,shoe,.68)
        if name=='Welt':
            loft('Welt stitching',[(z,49,y,145,64) for z in (29,32)],32,hide,tint(boot,1.4),bind,shoe,.68,False,1.5)
    anchors=[]
    for j,(x,z) in enumerate([(125,91),(108,101),(93,111),(81,122),(72,134),(66,146)]):
        pair=[]
        for d in [-1,1]:
            q=V((x-7,y+(.084*x+.03*z)*s+d*27,z));pair.append(q)
            oval('Eyelet',q,(4.8,5.6,4.5),metal,C('#6e563b'),bind,8,4)
        if anchors:
            for k in range(2):
                a,b=anchors[-1][k],pair[1-k]
                cord('Lacing',[a,(a+b)*.5+V((10,0,3*k+2)),b],2.35,workwear,C('#877252'),bind,6)
        anchors.append(pair)
    for k in (0,1):
        cord('Leather facing',[p[k]+V((-3,0,-2)) for p in anchors],7,hide,tint(boot,.72),bind,6,flat=.54)
    cord('Toecap welt',[(117,y+s*k,zz) for k,zz in [(-46,41),(-42,69),(-28,83),(11,89),(52,83),(63,69),(67,41)]],2.3,hide,tint(boot,1.6),bind,5)
def matted_hair():
    rng=random.Random(817+variant)
    hair=material('Matted hair',.64,'hair')
    brown=C(['#372b20','#51483e','#322621','#4b2b20'][variant])
    # Section through the underlying skull and the loose hair at the nape.
    sections=[(1440,33,77,100),(1500,35,81,94),(1560,41,86,86),
              (1620,46,91,80),(1660,52,90,74),(1684,55,91,75),
              (1702,54.5,88,76),(1724,53.5,82,75),(1742,52.5,73,70),
              (1756,51.5,60,61),(1768,51.5,47,47),(1776,51,29,30),
              (1781,51,5,5)]
    def line(t):
        c=cos(t)
        if variant==0:return 1650+56*step(c,.08,.77)
        if variant==1:return 1656+112*step(c,-.22,.78)+11*sin(3*t)
        return (1651 if variant==2 else 1644)+(63 if variant==2 else 80)*step(c,.13,.87)+6*sin(6*t+variant)+3*sin(t*13)+4*cos(t*9)
    def scalp(t,z,lift=0):
        x,rx,ry=interp(sections,z)
        f=step(z,1745,1781)
        d=lift+(.9 if variant<2 else 3.4)+1.25*sin(t*15+z*.017)+.83*cos(t*23-z*.024)
        # A squarer forehead than the back of the skull.
        cx=sp(cos(t),.80 if cos(t)>0 else 1.)
        return V((x+(rx+d*(1-f))*cx,(ry+d*(1-f))*sin(t),z+d*f))
    def flow(o,coords):
        a=o.data.attributes.new('Flow','FLOAT_VECTOR','POINT')
        a.data.foreach_set('vector',[v for q in coords for v in q])
    def lock(path,width,shade,depth=.52,facets=5,name='Lock'):
        rows=[];uv=[];length=0;offset=rng.uniform(0,193)
        prev=None
        for j,q in enumerate(path):
            if j:length+=(q-path[j-1]).length
            d=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
            normal=V((q.x-51,q.y,max(0,q.z-1688))).normalized()
            across=d.cross(normal).normalized()
            if prev is not None and across.dot(prev)<0:across=-across
            prev=across
            outside=across.cross(d).normalized()
            row=[]
            for k in range(facets):
                a=tau*k/facets
                row.append(q+width[j]*(cos(a)*across+sin(a)*outside*depth))
                uv.append((offset+width[j]*cos(a),length*.044,offset*.3))
            rows.append(row)
        def gloss(q,i):
            j,k=divmod(i,facets)
            return tint(brown,shade*(.60+.46*sin(pi*j/len(path))+.24*cos(k*3.4+offset)))
        flow(surface(name,rows,hair,gloss,'head',caps=True),uv)
    if variant>=2:
        # Bury the bottom edge in the scalp. Outer locks cross this edge.
        rows=[];uv=[];N=72
        for j,u in enumerate([0,.085,.26,.45,.63,.79,.90,.96,1.]):
            row=[]
            for k in range(N):
                t=k*tau/N
                start=line(t)+5+2.7*sin(27*t)
                z=start+(1781-start)*u
                row.append(scalp(t+.12*u,z,(-6 if j==0 else 0)))
                uv.append((t*81,u*6.,0))
            rows.append(row)
        flow(surface('Hair',rows,hair,lambda q,i:tint(brown,.53+.17*sin(i%N*2.13)),'head',caps=True),uv)
    count=[20,30,43,46][variant]
    for k in range(count):
        t=(k+rng.uniform(-.26,.26))*tau/count
        if variant==0 and cos(t)>.43:continue
        if variant==1 and cos(t)>.49:continue
        start=[1710,1756,1780,1780][variant]+rng.uniform(-4,1)
        end=line(t)-rng.uniform(1,14)
        if variant==1:end=min(end,start-18)
        w=rng.uniform(3.2,6.5) if variant<2 else rng.uniform(7,13)
        trail=rng.uniform(.14,.45)*(1 if sin(t+.36)>0 else -1)
        path=[]
        for j,u in enumerate((0,.18,.39,.63,.85,1)):
            z=start+(end-start)*u
            sweep=t+trail*(u-1)+.043*sin(6*u+k)
            lift=((-5,-3,-2,-1,-2,-3) if variant<2 else (-2,1,3,3,2,0))[j]
            q=scalp(sweep,z,lift+rng.uniform(-1.4,1.4))
            if variant<2:
                q.x=52+(q.x-52)*.98
                q.y*=.975
            path.append(q)
        lock(path,[w*f for f in (.29,.85,1,.84,.44,.038)],rng.uniform(.56,1.6))
    if variant==3:
        # Overlapping ribbons of solid elliptical sections break at different
        # lengths. Their tips and bends are independent of the underlying cap.
        for j in range(29):
            t=1.15+(tau-2.30)*(j+rng.uniform(-.22,.22))/28
            tip=rng.uniform(1434,1526)+18*cos(5*t)
            path=[];phase=rng.uniform(-pi,pi);w=rng.uniform(10,17)
            for u,z in enumerate((1759,1722,1681,1626,1566,(1566+tip)/2,tip)):
                a=t+.16*(1-u/6)+.069*sin(u*1.35+phase)
                q=scalp(a,z,(0,3,7,5,4,1,-3)[u])
                q.x+=step(z,1620,1465)*(13+19*sin(phase))
                path.append(q)
            lock(path,[w*f for f in (.35,.8,1,1.06,.83,.63,.055)],rng.uniform(.54,1.32),.61,6)
            # Split a couple of finer, kinked fibres away from the broader lock.
            if cos(t)>-.65:
                for layer in (-1,1):
                    fine=[]
                    for k,q in enumerate(path):
                        nrm=V((q.x-51,q.y,max(q.z-1688,0))).normalized()
                        off=V((-sin(t),cos(t),0))*(w*.48*layer+3.3*sin(k*1.62+j))
                        fine.append(q+off+nrm*w*(.24 if k==0 else .56)+V((0,0,layer*k*2.3)))
                    lock(fine,[.6,2.9,3.3,2.6,2.2,1.1,.15],rng.uniform(.72,1.82),.74,4,'Wisp')
        for s in (-1,1):
            for j in range(8):
                t=s*(.81+j*.067);tip=rng.uniform(1480,1634)
                w=rng.uniform(2.3,6.6)
                path=[scalp(t-.28,1753,3),scalp(t-.17,1726,9),scalp(t,1694,9),
                      V((rng.uniform(99,126),s*rng.uniform(62,82),1660)),
                      V((rng.uniform(89,118),s*rng.uniform(71,91),(1660+tip)/2)),
                      V((rng.uniform(91,139),s*rng.uniform(68,102),tip))]
                lock(path,[w*f for f in (.4,1,.93,.68,.47,.042)],rng.uniform(.65,1.65),.64,5,'Wisp')
    if variant in (2,3):
        # Small asymmetrical locks swept over the forehead.
        for j in range(15):
            t=-.93+j*.128+rng.uniform(-.07,.07)
            twist=(-.14 if t<-.31 else .38)+rng.uniform(-.13,.12)
            tip=line(t)-rng.uniform(6,31)
            w=rng.uniform(1.8,5.5)
            path=[scalp(t-twist*(1-u),1759+(tip-1759)*u,lift)
                  for u,lift in [(0,2),(.31,9),(.62,9),(.84,6),(1,3)]]
            lock(path,[w*.36,w,w*.77,w*.43,.24],rng.uniform(.65,1.65),.61,5,'Wisp')

def hair_and_badge():
    if living:return
    matted_hair()
    if variant==1:
        for s in (-1,1):
            for j in range(7):
                y=2.5*j
                cord('Whiskers',[(151,s*y,1609),(157-j*.74,s*(y+3),1605-j*.47),(154-j*1.43,s*(y+8),1596-j%4)],
                     [1.2,3.6,.26],cloth,tint(C('#48382b'),.68+.11*j),'head',5,flat=.73)
    if variant!=3:return
    for s in (-1,1):
        path=[(15,77*s,1501),(121,73*s,1464),(151,65*s,1406),(156,59*s,1345),(162,42*s,1300),(144,24*s,1250),(134,0,1206)]
        cord('Lanyard',path,8,cloth,C('#254851'),torso_bind,7,flat=.24)
    oval('Clip',(135,0,1201),(5,7,14),metal,C('#b1aa94'),'spine_03',10,6)
    corners=[];labels=[]
    def card(x,y,z,w,h,col):
        corners.extend([(x,y+u*w,z+v*h) for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
        labels.extend([C(col)]*4)
    card(134,0,1162,94,61,'#272723');card(135,0,1162,90,57,'#ded6bd');card(136,0,1179,90,22,'#943820')
    card(136,-26,1149,22,26,'#66594f')
    for j in range(11):card(136,4+2.8*j,1145,1+j%2,10,'#37342f')
    # Hand-drawn five-by-seven lettering. Local +Y is screen right.
    glyph={'V':[17,17,17,17,17,10,4],'I':[31,4,4,4,4,4,31],'S':[15,16,16,14,1,1,30],'T':[31,4,4,4,4,4,4],'O':[14,17,17,17,17,17,14],'R':[30,17,17,30,20,18,17]}
    for i,ch in enumerate('VISITOR'):
        for j,bits in enumerate(glyph[ch]):
            for k in range(5):
                if bits&(16>>k):card(137,(i*6+k-20)*1.96,1179+(3-j)*2.2,2.09,2.3,'#f9f3de')
    obj('Badge',corners,[(i,i+1,i+2,i+3) for i in range(0,len(corners),4)],eye,lambda q,i:labels[i],'spine_03',True)
def build_body(i):
    begin(i);head();neck();torso()
    if i==0 and not living:hardhat()
    hair_and_badge()
    loft('Seat',[(809,-7,0,61,79),(847,-8,0,97,138),(911,-8,0,103,155),(987,-5,0,99,149),(1013,-4,0,101,147)],24,workwear,pants,'pelvis',lambda x,y,z,t,j:(x*wide,y*wide,z))
    for s in [-1,1]:arms(s);legs(s)
    if extras:extras(i)
    for o in parts:
        if o.name.split('.')[0] in ('Hair','Cranium','Sleeve','Pants','Hardhat','Shirt','Vest'):
            md=o.modifiers.new('Ease','SMOOTH');md.factor=.40 if o.name.startswith('Cranium') else .32;md.iterations=2
        for md in list(o.modifiers):apply(o,md)
        if o.name.split('.')[0] in ('Crown rib','Toecap welt','Lacing','Snap','Shirt piping','Vest piping','Nail','Antihelix','Helix','Tarsal rim','Naris','Enamel','Concha','Globe','Wisp','Cargo flap','Sternomastoid','Clavicle'):
            o.data.attributes.new('CullFar','BOOLEAN','FACE').data.foreach_set('value',[True]*len(o.data.polygons))
    a=join(parts,'Yardsman')
    bm=bmesh.new();bm.from_mesh(a.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000008)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(a.data);bm.free()
    # Morph in bind space, including eyes, teeth, accessories.
    for v in a.data.vertices:
        x,y,z=v.co*1000;f=step(z,1505,1590)
        v.co.y*=1+f*([0,.054,-.015][i] if living else [0,.13,-.068,-.055][i])
        v.co.x+=.001*f*([0,7,-5,-6][i]*g(z-1550,41)+[0,-5,4,-4][i]*g(z-1628,18)*step(x,140,168))
        v.co.z+=.001*f*[0,6,-4,8][i]*g(z-1553,54)
        v.co.y*=1+f*([0,.066,-.045,-.10][i]*g(z-1577,41)+[0,.028,.095,.045][i]*g(z-1731,41))
        if i==3:v.co.y*=1+.12*g(z-912,137)-.065*g(z-1110,106)
        v.co.z+=.018*g(z-1455,75)*step(abs(y),195,78)
    print('Raw',tris(a),flush=True)
    return a
def shots(a,n):
    for suffix,yaw,pitch,r,res,c in [('',-69,5,1.055,(768,960),(.03,0,.91)),('_face',-65,-4,.194,(690,690),(.082,0,1.642)),('_hand',-20,8,.155,(580,580),(.065,-.3,.84)),('_back',111,7,1.055,(640,800),(.03,0,.91))]:
        kit.render(a,'zombie_'+n+suffix+'.jpg',yaw,pitch,res=res,samples=8,lens=80,focus=c,focus_radius=r*res[1]/res[0])
if args[0]=='study':study(args[1])
if args[0]=='check':
    kit.reset();a=build_body(int(args[2]))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Zombie_stage.blend'))
    shots(a,args[1])


def rig(a):
    def bone(name,head,tail,parent=None):bones[name]=(V(head),V(tail),parent)
    bone('root',(0,0,0),(0,0,150))
    bone('pelvis',(0,0,915),(0,0,990),'root')
    spine=[(0,0,990),(-8,0,1080),(-14,0,1175),(-15,0,1275),(-12,0,1360),(0,0,1442)]
    for j in range(5):bone('spine_0'+str(j+1),spine[j],spine[j+1],'spine_0'+str(j) if j else 'pelvis')
    bone('neck_01',spine[-1],(45,0,1565),'spine_05'); bone('head',(45,0,1565),(58,0,1759),'neck_01')
    for s in [-1,1]:
        S=side(s)
        arm=[(0,s*24,1435),(9,s*191,1422),(1,s*274,1157),(67,s*305,898),(65,s*300,812)]
        leg=[(-6,s*90,911),(20,s*114,466),(-6,s*136,102),(118,s*146,38),(188,s*151,38)]
        for names,chain,parent in [(('clavicle','upperarm','lowerarm','hand'),arm,'spine_05'),(('thigh','calf','foot','ball'),leg,'pelvis')]:
            for j,name in enumerate(names):
                bone(name+S,chain[j],chain[j+1],parent);parent=name+S
    data=bpy.data.armatures.new('WC_Skeleton'); arm=bpy.data.objects.new('Armature',data);bpy.context.collection.objects.link(arm)
    activate(arm);bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t,p) in bones.items():
        b=data.edit_bones.new(n);b.head=h*.001;b.tail=t*.001
    for n,(_,_,p) in bones.items():
        if p:data.edit_bones[n].parent=data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT');arm.show_in_front=True;data.display_type='STICK'
    attach(a,arm)
    return arm
def attach(a,arm):
    a.parent=arm
    md=a.modifiers.new('Skin','ARMATURE');md.object=arm
    activate(a);bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=4);bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    unbound=[v.index for v in a.data.vertices if not v.groups or abs(sum(w.weight for w in v.groups)-1)>.0002]
    wrong=[group.name for group in a.vertex_groups if group.name not in arm.data.bones]
    print(a.name,'weights missing',len(unbound),'unknown',wrong,'maximum',max(len(v.groups) for v in a.data.vertices),flush=True)
    assert not (unbound or wrong)

# At impact, fit a prone pose to measured skin contacts instead of balancing
# the whole body on whichever single vertex happened to hit the ground first.
settle_axes=('root','spine_02','neck_01','thigh_r','calf_r','thigh_l','calf_l',
             'upperarm_r','lowerarm_r','upperarm_l','lowerarm_l')
settled=None
def settle(arm,angles,weight):
    for name,angle in zip(settle_axes,angles):
        b=arm.pose.bones[name];basis=b.bone.matrix_local.to_quaternion()
        b.rotation_quaternion = b.rotation_quaternion @ basis.inverted()@Quaternion((0,1,0),weight*float(angle))@basis

def fit_contacts(arm,a):
    import numpy as np
    global settled
    settled=None
    rest(arm);setpose(arm,'Fall',1.)
    base={n:arm.pose.bones[n].rotation_quaternion.copy() for n in settle_axes}
    xyz=np.empty(len(a.data.vertices)*3,np.float32)
    a.data.vertices.foreach_get('co',xyz);x,y,z=xyz.reshape(-1,3).T.copy()
    contacts=[(z>1.52), (z>1.22)&(z<1.44)&(abs(y)<.148),
              (z>.80)&(z<1.04)&(abs(y)<.16)]
    for s in (-1,1):
        contacts.extend([(s*y>0)&(z>.365)&(z<.56),(s*y>0)&(z<.2)])
    for s in (-1,1):
        contacts.extend([(s*y>.209)&(z>1.04)&(z<1.24),(s*y>.23)&(z<.93)&(z>.68)])
    def samples(angles):
        for n,q in base.items():arm.pose.bones[n].rotation_quaternion=q
        settle(arm,angles,1);bpy.context.view_layer.update()
        mesh=a.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        mesh.vertices.foreach_get('co',xyz);h=xyz[2::3]
        return np.array([h[m].min() for m in contacts],float)
    x0=np.zeros(len(settle_axes));h0=samples(x0)
    print('Contact heights before',h0-h0.min(),flush=True)
    goal=np.array([.003,0,.003,.002,.005,.002,.006,.009,.004,.006,.004])
    def residual(x):
        h=samples(x)-goal
        return np.concatenate((h-h.mean(),x*.018))
    for iteration in range(6):
        e=residual(x0)
        J=np.stack([(residual(x0+d)-e)/.003 for d in np.eye(len(x0))*.003],axis=1)
        delta=np.linalg.lstsq(J,-e,rcond=None)[0]
        x0+=np.clip(delta,-.20,.20)
        x0=np.clip(x0,-.48,.48)
    h=samples(x0)
    print('Settled angles',x0.tolist(),'heights',h-h.min(),flush=True)
    settled=x0.tolist();rest(arm)

def setpose(arm,mode,t):
    # Joint rotations expressed in the character frame, converted through each bone's rest basis.
    for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    def turn(n,x=0,y=0,z=0):
        b=arm.pose.bones[n]; q=b.bone.matrix_local.to_quaternion()
        b.rotation_quaternion=q.inverted()@Quaternion((0,0,1),radians(z))@Quaternion((0,1,0),radians(y))@Quaternion((1,0,0),radians(x))@q
    def shift(n,x,y,z):
        b=arm.pose.bones[n];b.location=b.bone.matrix_local.to_quaternion().inverted()@V((x,y,z))
    p=t*tau; w=sin(p); h=cos(p)
    fall=mode=='Fall';reach=mode=='ReachOverWall'; stress=mode.startswith('Test')
    if fall:
        t=min(t,.83);p=t*tau;w=sin(p);h=cos(p)
    down=step(t,.07,.79) if fall else 0
    buckle=sin(pi*down)
    lean=(21+9*w if reach else 14+3*h) if not fall else 15-12.5*down+18*buckle
    if stress:lean=[29,-10,17,40][int(mode[-1])]
    shift('pelvis',0,.027*h,-.034+.012*cos(p*2))
    if fall:
        turn('root',0,89*down,0);shift('root',0,0,.155*down)
    turn('pelvis',2*w*(1-down),0,3*h*(1-down))
    for j in range(1,6):turn('spine_0'+str(j),(.6*h+.8)*(1-down),lean*.2,-1.65*h*(1-down))
    turn('neck_01',(-6+3*w)*(1-down),9+5*h-4*down,5*w+27*down)
    turn('head',(-7+5*h)*(1-down),-17-7*w+22*down if not reach else -35-7*w,8*h+42*down)
    for s in (-1,1):
        S=side(s); cyc=s*w; lift=max(0,s*h)
        thigh=-19*cyc-6-11*lift;knee=11+26*lift
        swing=24-15*cyc+6*s; elbow=17+10*s*h; spread=5+3*s
        if reach:
            swing=82+19*w+7*s;elbow=24-13*w+6*s;thigh=-8-13*s;knee=17+7*s
        if fall:
            swing=32+(29+12*s)*buckle-20*down;elbow=20-15*down+(18+12*s)*buckle;spread=(62+7*s)*down
            thigh=-7+(3.5+s*2)*down-(27+14*s)*buckle;knee=12+(7+s*6)*down+(49+17*s)*buckle
        if stress:
            swing,elbow,spread,thigh,knee=[(125,22,12,-74,104),(13,128,32,-40,116),(57,47,82,26,38),(97,79,5,-99,136)][int(mode[-1])]
            if s<0:thigh*=.4;knee*=.5
        turn('clavicle'+S,s*.1*swing,-swing*.16,-s*swing*.11)
        turn('upperarm'+S,s*spread,-swing*.84,s*5)
        turn('lowerarm'+S,-s*5,-elbow,-s*7)
        turn('hand'+S,-s*9,17+9*cyc,-s*(53 if reach else 24))
        turn('thigh'+S,-s*2,thigh,-3*h);turn('calf'+S,0,knee)
        turn('foot'+S,0,-thigh-knee+lift*12*(1-down)+51*down);turn('ball'+S,0,-lift*9)
        for j,n in enumerate(('index','middle','ring','pinky','thumb')):
            grip=(4+3*j)*(1-w)*.65 if reach else (1+cyc)*3
            for k in (1,2,3):turn(n+'_0'+str(k)+S,-s*grip,0,0)
    if fall and settled is not None:settle(arm,settled,step(t,.43,.79))
    bpy.context.view_layer.update()
def rest(arm):
    if arm.animation_data:arm.animation_data.action=None
    for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
def animate(arm,a):
    if settled is None:fit_contacts(arm,a)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=1
    actions=[]
    for name,end in [('Shamble',49),('ReachOverWall',61),('Fall',55)]:
        act=bpy.data.actions.new('A_Zombie_'+name);act.use_fake_user=True
        arm.animation_data_create().action=act;actions.append(act)
        for frame in range(1,end+1,2):
            scene.frame_set(frame);setpose(arm,name,(frame-1)/(end-1))
            foot_z=min(q.z for q in posed(a))
            arm.pose.bones['root'].location+=arm.data.bones['root'].matrix_local.to_quaternion().inverted()@V((0,0,-foot_z))
            for b in arm.pose.bones:
                b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=b.name)
                if b.name in ('root','pelvis'):b.keyframe_insert(data_path='location',frame=frame,group=b.name)
        rest(arm)
    scene.frame_end=49;scene.frame_set(1);return actions
def posed(a):
    ev=a.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [v.co.copy() for v in ev.data.vertices]
def check_weights(a,arm,render=False):
    report={};base=posed(a)
    edges=[(e.vertices[0],e.vertices[1]) for e in a.data.edges]
    for k in range(4):
        setpose(arm,'Test'+str(k),.17); pts=posed(a)
        ratios=sorted(((pts[i]-pts[j]).length/(base[i]-base[j]).length,i,j) for i,j in edges if (base[i]-base[j]).length>.004)
        peak,i,j=ratios[-1]
        report[str(k)]=dict(peak=round(peak,3),p99=round(ratios[int(len(ratios)*.99)][0],3),worst_position=list(base[i]),longest_edge=max((pts[i]-pts[j]).length for i,j in edges))
        if render:kit.render(a,'zombie_test%d.jpg'%k,-55 if k%2==0 else -119,8,res=(548,640),samples=6,lens=72,focus=(.18,0,1.03),focus_radius=1.31)
    rest(arm);print('Stress results',report,flush=True);return report
if args[0]=='rig':
    kit.reset();a=build_body(0);reduce(a,44800/tris(a));arm=rig(a);check_weights(a,arm,True)
    actions=animate(arm,a)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Zombie_rig.blend'))
    setpose(arm,'Shamble',.22);shots(a,'v7')


# wckit.export is static-only. Keep rest bones, animation stacks and mesh LODs explicit.
def fbx(name,arm,a=None,action=None):
    scene=bpy.context.scene;rest(arm);activate(arm)
    if a:a.select_set(True)
    if action:
        arm.animation_data_create().action=action
        scene.frame_start,scene.frame_end=map(int,action.frame_range);scene.frame_set(1)
    path=os.path.join(OUT,name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={'ARMATURE','MESH'},
        use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,apply_scale_options='FBX_SCALE_ALL',
        add_leaf_bones=False,use_armature_deform_only=True,axis_forward='-Y',axis_up='Z',path_mode='RELATIVE',
        bake_anim=bool(action),bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
        bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=0)
    rest(arm)
def unwrap(a):
    # Give the visitor's lettering sufficient pixels for the 2K atlas.
    saved={}
    if variant==3:
        for f in a.data.polygons:
            if a.data.materials[f.material_index]==eye and f.center.z<1.3:
                for idx in f.vertices:
                    if idx not in saved:
                        v=a.data.vertices[idx];saved[idx]=v.co.copy()
                        v.co=(v.co-V((.135,0,1.16)))*5+V((2,0,1.16))
    # Enlarge the head during UV packing only. This preserves fine colour
    # detail in the same 2K atlas used by every distance.
    if not living:
        head_group=a.vertex_groups['head'].index
        locks={v for f in a.data.polygons if a.data.materials[f.material_index].name.startswith('Matted hair')
               for v in f.vertices} if variant==3 else set()
        for v in a.data.vertices:
            if any(w.group==head_group and w.weight>.5 for w in v.groups):
                saved[v.index]=v.co.copy()
                # Reserve density for cheeks and clothing below the long locks.
                scale=(.90 if v.index in locks else 2.45) if variant==3 else 1.92
                v.co=(v.co-V((.05,0,1.65)))*scale+V((.05,0,1.65))
    activate(a)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.quads_convert_to_tris(quad_method='BEAUTY',ngon_method='BEAUTY')
    bpy.ops.uv.smart_project(angle_limit=radians(64),island_margin=.0013 if variant==3 and not living else .0025,area_weight=.25)
    bpy.ops.object.mode_set(mode='OBJECT')
    for idx,co in saved.items():a.data.vertices[idx].co=co
    a.data.update()
def detail_bake(a):
    """A subdivided relief sculpt. Keep atlas borders fixed for the cavity transfer.
    Project tangent normals in a shallow cage, rejecting backfaces in tight seams.
    The procedural shaders add finer pore and thread breakup below vertex spacing.
    """
    import numpy as np
    scene=bpy.context.scene
    hi=a.copy();hi.data=a.data.copy();bpy.context.collection.objects.link(hi)
    hi.name=a.name+'_Sculpt';hi.modifiers.clear();hi.parent=None
    md=hi.modifiers.new('Sculpt grid','SUBSURF');md.subdivision_type='SIMPLE';md.levels=3;md.render_levels=3;md.uv_smooth='NONE'
    apply(hi,md)
    me=hi.data;nv=len(me.vertices)
    def vec(field):
        v=np.empty(nv*3,np.float32);me.vertices.foreach_get(field,v);return v.reshape(-1,3)
    co=vec('co');normal=vec('normal');x,y,z=co.T*1000
    idx=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',idx)
    vs=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vs)
    kinds=np.zeros(nv,np.int32)
    kinds[vs]=np.repeat(idx,4)
    names=[m.name.split('.')[0] for m in me.materials]
    def mask(*nameset):return np.isin(kinds,[i for i,n in enumerate(names) if n in nameset])
    flesh=mask('Sallow');clothmask=mask('Drill','Canvas','Glass bead tape');leather=mask('Leather')
    # Displacement in millimetres, with grain aligned to the garment panels.
    sin,cos=np.sin,np.cos
    pore=sin(2.53*x+1.13*y)*cos(2.76*z+1.35*x)*sin(2.4*y-.3*z)
    wrinkle=sin(.99*z+sin(.15*y)+.02*x)*np.exp(-((z-1700)/18)**2)+.6*sin(.62*z+.09*y)*np.exp(-((z-1506)/25)**2)
    weave=sin((x+y)*1.54+.12*z)*cos(z*1.73+.14*x)
    bunch=sum(np.exp(-((z-h)/w)**2) for h,w in [(179,63),(457,68),(1074,75),(1170,52)])
    fold=sin(z*.196+.032*x+.045*y+sin(y*.09)+.7*cos(.066*x-.013*z))
    disp=flesh*(.095*pore+.14*wrinkle+.04*sin(x*.72+y*.97+z*.52))
    disp+=clothmask*(.11*weave+.045*pore+(.19+.48*bunch)*fold)
    disp+=leather*(.054*pore+.25*sin(z*.38+.1*y)*np.exp(-((z-117)/43)**2))
    co+=normal*disp[:,None]*.001
    me.vertices.foreach_set('co',co.ravel());me.update()
    # One-ring concavity on the displaced high mesh. Scale by local edge length.
    edges=np.empty(2*len(me.edges),np.int32);me.edges.foreach_get('vertices',edges)
    u,v=edges.reshape(-1,2).T;delta=co[v]-co[u];delta/=np.maximum(1e-8,np.linalg.norm(delta,axis=1))[:,None]
    n=vec('normal')
    curve=np.bincount(u,np.einsum('ij,ij->i',delta,n[u]),minlength=nv)-np.bincount(v,np.einsum('ij,ij->i',delta,n[v]),minlength=nv)
    curve/=np.maximum(1,np.bincount(edges,minlength=nv))
    attr=me.attributes.new('Cavity','FLOAT','POINT')
    attr.data.foreach_set('value',np.clip(1-2.8*np.maximum(0,curve),.37,1).astype(np.float32))
    print('Sculpt',a.name,len(me.polygons)*2,'triangles',flush=True)
    hi.hide_render=True;kit.bake(a,2048,3)
    mat=a.data.materials[0];nt=mat.node_tree
    maps={t.image.name.rsplit('_',1)[-1]:t for t in nt.nodes if t.type=='TEX_IMAGE'}
    nm=maps['Normal'].image;bc=maps['BaseColor'].image
    connection=maps['Normal'].outputs[0].links[0];dest=connection.to_socket
    nt.links.remove(connection)
    def pixels(im):
        data=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(data);return data.reshape(-1,4)
    fallback=pixels(nm);hi.hide_render=False;activate(a);hi.select_set(True)
    nt.nodes.active=maps['Normal'];scene.cycles.samples=2;scene.cycles.use_denoising=False
    bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,cage_extrusion=.00115,max_ray_distance=.0024,margin=8)
    normals=pixels(nm);bad=normals[:,2]<.78
    normals[bad]=fallback[bad]
    # Retain the smooth low cage's broad shading under the projected relief.
    normals[:,:3]=.42*normals[:,:3]+.58*fallback[:,:3]
    nm.pixels.foreach_set(normals.ravel());nm.save()
    nt.links.new(maps['Normal'].outputs[0],dest)
    cm=bpy.data.images.new('T_'+a.name+'_Cavity',2048,2048)
    cm.colorspace_settings.name='Non-Color';cm.filepath_raw=os.path.join(OUT,a.name,cm.name+'.png');cm.file_format='PNG'
    m=bpy.data.materials.new('Sculpt cavity');m.use_nodes=True
    me.materials.clear();me.materials.append(m)
    nt=m.node_tree;n=nt.nodes;attr=n.new('ShaderNodeAttribute');attr.attribute_name='Cavity'
    emi=n.new('ShaderNodeEmission');nt.links.new(attr.outputs['Fac'],emi.inputs[0]);nt.links.new(emi.outputs[0],next(k for k in n if k.type=='OUTPUT_MATERIAL').inputs[0])
    target=n.new('ShaderNodeTexImage');target.image=cm;n.active=target
    activate(hi);bpy.ops.object.bake(type='EMIT',margin=8,use_selected_to_active=False)
    cm.save();color=pixels(bc);factor=pixels(cm)[:,0]
    color[:,:3]*=np.where(factor>.1,.38+.62*factor,1)[:,None]
    bc.pixels.foreach_set(color.ravel());bc.save()
    bpy.data.objects.remove(hi,do_unlink=True);bpy.data.meshes.remove(me)
    scene.cycles.use_denoising=True;activate(a)

def bakedshots(a,arm):
    setpose(arm,'Shamble',.78)
    kit.render(a,'zombie.jpg',-73,5,res=(1120,1480),samples=32,lens=76,focus=(.09,0,.896),focus_radius=1.37)
    kit.render(a,'zombie_back.jpg',112,6,res=(1000,1320),samples=24,lens=72,focus=(.09,0,.896),focus_radius=1.37)
    h=arm.pose.bones['head'];c=h.matrix@h.bone.matrix_local.inverted()@V((.084,0,1.647))
    kit.render(a,'zombie_face.jpg',-70,0,res=(1120,1120),samples=40,lens=84,focus=c,focus_radius=.204)
    setpose(arm,'ReachOverWall',.33)
    h=arm.pose.bones['hand_r'];c=h.matrix@h.bone.matrix_local.inverted()@V((.066,-.30,.82))
    kit.render(a,'zombie_close.jpg',-37,22,res=(900,900),samples=24,lens=84,focus=c,focus_radius=.156)
    rest(arm)
def process(i):
    kit.reset();bpy.context.preferences.filepaths.save_version=0;kit.EXPORT=OUT; scene=bpy.context.scene; scene.render.image_settings.file_format='PNG'
    code='ABCD'[i];name='Zombie_'+code
    a=build_body(i);reduce(a,53500/tris(a));a.name=name+'_LOD0';unwrap(a)
    arm=rig(a);test=check_weights(a,arm)
    if args[0]=='refresh':
        # Retain every existing key, including the original fitted ground contacts.
        scene.render.fps=30
        with bpy.data.libraries.load(os.path.join(OUT,name+'.blend')) as (_,dst):
            dst.actions=['A_Zombie_'+key for key in ('Shamble','ReachOverWall','Fall')]
        actions=dst.actions
        assert all(act and not act.library for act in actions)
        for act in actions:act.use_fake_user=True
        # Appended actions are local. Drop the unused source library before resaving it.
        bpy.data.batch_remove(ids=list(bpy.data.libraries))
        arm.animation_data_create()
    else:actions=animate(arm,a)
    if i==0 and args[0]!='refresh':
        for act in actions:fbx(act.name,arm,action=act)
    scene.frame_end=49;scene.frame_set(1);rest(arm)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,name+'_Source.blend'))
    detail_bake(a)
    fbx('SK_'+a.name,arm,a)
    counts=[tris(a)]
    if i==0 and args[0]!='refresh':bakedshots(a,arm)
    for j,target in enumerate((7100,1370),1):
        lod=a.copy();lod.data=a.data.copy();bpy.context.collection.objects.link(lod)
        lod.modifiers.clear(); lod.name=name+'_LOD'+str(j)
        if j==2 and 'CullFar' in lod.data.attributes:
            bm=bmesh.new();bm.from_mesh(lod.data);layer=bm.faces.layers.bool.get('CullFar')
            if layer:bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[layer]],context='FACES')
            bm.to_mesh(lod.data);bm.free()
        # Temporarily enlarge only the disconnected facial components. This
        # concentrates the collapse error budget on the sockets, mouth and skin.
        if j==1:
            face=lod.data.attributes['Portrait'].data
            for v in lod.data.vertices:
                if face[v.index].value:v.co*=4.4
            lod.data.update()
        reduce(lod,target/tris(lod))
        if j==1:
            for v in lod.data.vertices:
                if v.co.z>3:v.co/=4.4
            lod.data.update()
        attach(lod,arm)
        counts.append(tris(lod));fbx('SK_'+lod.name,arm,lod)
        a.hide_render=True;setpose(arm,'Shamble',.78)
        # LOD files are round-tripped separately.
        rest(arm);lod.hide_render=True;lod.hide_set(True);a.hide_render=False
    print(name,counts,flush=True)
    with open(os.path.join(OUT,name+'_QA.json'),'w') as f:json.dump(dict(triangles=counts,stress=test,bones=len(arm.data.bones)),f,indent=2)
    arm.animation_data.action=actions[0];scene.frame_set(1);activate(a)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,name+'.blend'))
if args[0] in ('build','finish','refresh'):
    for i in ([int(a) for a in args[1:]] or [0,1,2,3]):process(i)
    # Group render is dispatched after review() is defined.



def verify():
    # Round-trip the actual interchange files into empty scenes.
    report={}
    for name in sorted(os.listdir(OUT)):
        if not name.endswith('.fbx'):continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=os.path.join(OUT,name),use_anim=True,anim_offset=0.)
        arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
        assert len(arm.data.bones)==55,(name,len(arm.data.bones))
        if name.startswith('SK_'):
            a=next(o for o in bpy.context.scene.objects if o.type=='MESH')
            assert a.data.uv_layers and a.find_armature()==arm
            w=[sum(vg.weight for vg in v.groups) for v in a.data.vertices]
            assert min(w)>.997 and max(w)<1.003
            report[name]=dict(triangles=tris(a),meters=list(a.dimensions),max_weights=max(len(v.groups) for v in a.data.vertices))
        else:
            act=arm.animation_data.action
            start,end=map(int,act.frame_range)
            def sample(f):
                bpy.context.scene.frame_set(f)
                return [b.matrix.copy() for b in arm.pose.bones]
            def error(a,b):return max(abs(x-y) for m,n in zip(a,b) for u,v in zip(m,n) for x,y in zip(u,v))
            st=sample(start);diff=error(st,sample(end));motion=error(st,sample(start+(end-start)//4))
            report[name]=dict(frames=[start,end],loop_error=diff,excursion=motion)
            assert motion>.01 and (diff>.5 if 'Fall' in name else diff<.0001),(name,diff,motion)
            if 'Fall' in name:
                assert error(sample(end-4),sample(end))<.0001 and arm.pose.bones['head'].head.z<.36
        print('Verified',name,report[name],flush=True)
    # Drive an imported skeletal mesh with the separately imported action.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(OUT,'SK_Zombie_A_LOD0.fbx'),use_anim=False)
    mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    owner=mesh.find_armature()
    bpy.ops.import_scene.fbx(filepath=os.path.join(OUT,'A_Zombie_Fall.fbx'),use_anim=True,anim_offset=0.)
    # Animation-only FBX has no skin bind matrices. Blender derives its rest
    # axes from frame one. Transfer the evaluated joint transforms, since the
    # two importers' local action offsets have different reference poses.
    peer=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE' and o!=owner)
    for b in owner.pose.bones:
        c=b.constraints.new('COPY_TRANSFORMS');c.target=peer;c.subtarget=b.name
        c.owner_space=c.target_space='POSE'
    bpy.context.scene.frame_set(int(peer.animation_data.action.frame_range[1]))
    coords=[(mesh.matrix_world@p).z for p in posed(mesh)]
    limits=min(coords),max(coords)
    print('Reimported ground contact',limits,flush=True)
    assert abs(limits[0])<.003 and limits[1]<.55,limits
    report['A_Zombie_Fall.fbx']['end_z_m']=limits
    assert len(report)==15
    with open(os.path.join(OUT,'Zombie_roundtrip.json'),'w') as f:json.dump(report,f,indent=2)
if args[0]=='verify':verify()


if args[0] in ('motion','trial'):
    kit.reset()
    with bpy.data.libraries.load(os.path.join(OUT,'Zombie_A.blend')) as (src,dst):
        dst.objects=['Zombie_A_LOD0','Armature'];dst.actions=['A_Zombie_Fall','A_Zombie_ReachOverWall','A_Zombie_Shamble']
    a,arm=dst.objects
    for ob in dst.objects:bpy.context.collection.objects.link(ob)
    actions=animate(arm,a) if args[0]=='trial' else None
    for j,(idx,frame) in enumerate([(0,29),(0,50),(1,16),(2,16)]):
        arm.animation_data.action=actions[2-idx] if actions else dst.actions[idx];bpy.context.scene.frame_set(frame)
        pts=posed(a); print('Pose',frame,'lowest',min(q.z for q in pts),'highest',max(q.z for q in pts),flush=True)
        kit.render(a,'zombie_motion%d.jpg'%j,-22,10,res=(780,620),samples=8,lens=72)


if args[0]=='stress':
    kit.reset()
    with bpy.data.libraries.load(os.path.join(OUT,'Zombie_A.blend')) as (src,dst):
        dst.objects=['Zombie_A_LOD0','Armature']
    a,arm=dst.objects
    for ob in dst.objects:bpy.context.collection.objects.link(ob)
    rest(arm);check_weights(a,arm,True)
def review(tag,baked=False):
    kit.reset();obs=[];heads=[]
    for j,i in enumerate([1,0,3,2]):
        if baked:
            name='Zombie_'+'ABCD'[i]
            with bpy.data.libraries.load(os.path.join(OUT,name+'.blend')) as (_,dst):dst.objects=[name+'_LOD0','Armature']
            a,arm=dst.objects
            for ob in dst.objects:bpy.context.collection.objects.link(ob)
            rest(arm)
        else:
            a=build_body(i);reduce(a,44800/tris(a));arm=rig(a)
        setpose(arm,['Shamble','ReachOverWall','Shamble','Shamble'][j],[.24,.19,.32,.81][j])
        arm.location=([-.08,.1,.08,-.16][j],(j-1.5)*.84,0)
        arm.rotation_euler.z=radians([13,-11,7,-20][j]);bpy.context.view_layer.update()
        arm.location.z-=min(q.z for q in posed(a));obs.append(a)
        h=arm.pose.bones['head'];heads.append(arm.matrix_world@h.matrix@h.bone.matrix_local.inverted()@V((.08,0,1.64)))
    kit.render(obs,tag+'_group.jpg',-87,5,res=(2200,1200) if baked else (1312,720),samples=24 if baked else 5,lens=76,focus=(.13,0,.90),focus_radius=1.071)
    for j in range(4):
        kit.render(obs,tag+'_face'+'BADC'[j]+'.jpg',-71 if j!=3 else -106,2,res=(840,840) if baked else (462,462),samples=20 if baked else 4,lens=88,focus=heads[j],focus_radius=.215)
    kit.render(obs,tag+'_boot.jpg',-60,16,res=(640,560),samples=8,lens=80,focus=(.17,.27,.16),focus_radius=.224)
    kit.render(obs,tag+'_visitor.jpg',-86,1,res=(680,680),samples=12,lens=83,focus=(.26,.42,1.12),focus_radius=.245)
if args[0]=='review':review(args[1])
if args[0] in ('final','group','finish') or (args[0]=='build' and len(args)==1):
    review('zombie',True)
    if args[0]!='group':
        kit.reset()
        with bpy.data.libraries.load(os.path.join(OUT,'Zombie_A.blend')) as (_,dst):
            dst.objects=['Zombie_A_LOD0','Armature'];dst.actions=['A_Zombie_Fall']
        a,arm=dst.objects
        for ob in dst.objects:bpy.context.collection.objects.link(ob)
        arm.animation_data.action=dst.actions[0];bpy.context.scene.frame_set(55)
        pts=posed(a);print('Final fall range',min(q.z for q in pts),max(q.z for q in pts),flush=True)
        assert abs(min(q.z for q in pts))<.002 and max(q.z for q in pts)<.55
        kit.render(a,'zombie_fall.jpg',-18,26,res=(1280,780),samples=16,lens=69)
        verify()
