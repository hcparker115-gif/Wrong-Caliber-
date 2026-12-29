"""Origin below incoming center at z=0. UV0 U runs from 0 to 1 in the
travel direction on each 2 m Surface. Subtract speed(m/s)*time/2, wrap.
Straight outlet (2,0,.75), Incline (sqrt(2),0,.75+sqrt(2)), Corner
(4/pi,4/pi,.75) pointing +Y. Fixed idlers. Run -- --final for all three.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import hopper as h
from hopper import *
def tread():
    # Periodic cylindrical map. No baked-in shadows from fixed frame.
    m=bpy.data.materials.new('Friction lagging');m.use_nodes=True
    nt=m.node_tree;N=nt.nodes;L=nt.links
    p=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    next(n for n in N if n.type=='OUTPUT_MATERIAL').name='OUT'
    def put(v,s):
        if isinstance(v,bpy.types.NodeSocket):L.new(v,s)
        else:s.default_value=v
    def op(k,a,b=0):
        q=N.new('ShaderNodeMath');q.operation=k;put(a,q.inputs[0]);put(b,q.inputs[1]);return q.outputs[0]
    sep=N.new('ShaderNodeSeparateXYZ');L.new(N.new('ShaderNodeTexCoord').outputs['UV'],sep.inputs[0])
    u,v=sep.outputs[:2];a=op('MULTIPLY',u,2*pi)
    xyz=N.new('ShaderNodeCombineXYZ')
    for i,t in enumerate([op('COSINE',a),op('SINE',a),op('MULTIPLY',v,2.2)]):put(t,xyz.inputs[i])
    def noise(sc):
        n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=6
        L.new(xyz.outputs[0],n.inputs['Vector']);return n.outputs[0]
    fringe=op('GREATER_THAN',op('ABSOLUTE',op('SUBTRACT',v,.5)),.455)
    value=op('ADD',op('MULTIPLY',noise(6),.68),op('MULTIPLY',noise(150),.32))
    value=op('ADD',value,op('MULTIPLY',fringe,.095))
    # Shallow moulded chevrons and two longitudinal polish lines
    dist=op('ABSOLUTE',op('SUBTRACT',v,.5))
    phase=op('SUBTRACT',op('MULTIPLY',a,32),op('MULTIPLY',dist,10))
    groove=op('GREATER_THAN',op('COSINE',phase),.94)
    value=op('SUBTRACT',value,op('MULTIPLY',groove,.095))
    value=op('ADD',value,op('MULTIPLY',op('LESS_THAN',op('ABSOLUTE',op('SUBTRACT',dist,.28)),.017),.044))
    ramp=N.new('ShaderNodeValToRGB');lo,hi=ramp.color_ramp.elements
    lo.position=.25;lo.color=kit._hex('#141517');hi.position=.77;hi.color=kit._hex('#5a534c')
    L.new(value,ramp.inputs[0]);bump=N.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0007
    L.new(value,bump.inputs['Height']);L.new(bump.outputs[0],p.inputs['Normal'])
    for tag,key,t in [('BC','Base Color',ramp.outputs[0]),('R','Roughness',op('ADD',value,.29)),('M','Metallic',op('MULTIPLY',value,0))]:
        q=N.new('NodeReroute');q.name=tag;put(t,q.inputs[0]);put(t,p.inputs[key])
    return m
def build(kind):
    init()
    from hopper import iron,yellow,dark,zinc,paint,rubber,steel
    marker=mat('Reflector','#e5a228',.53,edge=.0015,wear_amt=.91,dirt_amt=.36)
    weather(marker,.565)
    curve=kind=='Corner';slope=kind=='Incline';R=4/pi
    def P(t,w=0,z=0):
        if curve:return Vector(((R-w)*sin(t/R),R-(R-w)*cos(t/R),.75+z))
        if slope:return Vector((t/sqrt(2),w,.75+t/sqrt(2)+z))
        return Vector((t,w,.75+z))
    def at(t,side,z):return (0,-pi/4 if slope else 0,t/R if curve else 0)
    def rail(w,d,z,height,m,b=.002,start=0,end=2):
        count=48 if curve else 1
        rings=[[P(start+(end-start)*i/count,w+sx*d/2,z+sy*height/2) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]] for i in range(count+1)]
        q=shell(rings,m,b,False)
        bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=4)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(q.data);bm.free()
    def rod(t,w,z,r,length,m,n=16):
        o=C(r,length,P(t,w,z),m,'Y',n,.001);o.rotation_euler.z=t/R if curve else 0
        return o
    def screw(t,w,z,s,r=.012):
        rod(t,w+s*.002,z,r*1.34,.004,dark,12)
        rod(t,w+s*.008,z,r,.012,steel,6)
    for s in S:
        rail(s*.362,.022,-.008,.18,iron)
        rail(s*.368,.046,.083,.017,zinc)
        rail(s*.37,.047,-.096,.02,iron)
        rail(s*.381,.017,.042,.037,marker,start=.14,end=.48)
        rail(s*.381,.017,.042,.037,marker,start=1.52,end=1.86)
        for t in [.046,.335,.667,1,1.333,1.665,1.954]:screw(t,s*(.39 if .14<t<.48 or 1.52<t<1.86 else .374),.046,s,.009)
    rail(0,.7,-.009,.017,rubber,.0008)
    rail(0,.68,-.158,.014,rubber,.001,.103,1.897)
    # Return idlers, drums, pillow blocks and retainers
    for t in [.112,.5,1,1.5,1.888]:
        r=.066 if t<.12 or t>1.88 else .037
        z=-.017-r*(sqrt(2) if slope else 1)
        rod(t,0,z,r,.696,zinc,24)
        rod(t,0,z,.021,.802,steel)
        for s in S:
            rod(t,s*.381,z,.048,.022,paint)
            rod(t,s*.397,z,.03,.012,dark)
            rod(t,s*.407,z,.015,.016,steel,6)
    for t in [.69,1.31]:
        z=-.165-.035*(sqrt(2) if slope else 1)
        rod(t,0,z,.035,.696,steel)
        for s in S:
            B((.066,.026,.151),P(t,s*.367,z+.059),zinc,.005,(0,0,t/R if curve else 0))
            screw(t,s*.381,z,s,.016)
            screw(t,s*.381,z+.124,s)
    for t in [.235,1.765]:
        H=P(t).z-.087
        rod(t,0,-H+.107,.027,.744,iron)
        rod(t,0,-.254,.022,.734,zinc)
        for s in S:
            anchor=P(t,s*.363,-H-.087);spin=(0,0,t/R if curve else 0)
            def leg(size,z,m,b=.003):B(size,anchor+Vector((0,0,z)),m,b,spin)
            leg((.077,.064,H-.054),H/2+.027,iron)
            leg((.142,.115,.025),.0125,dark)
            for dt in [-.055,.055]:
                pin(anchor+Vector((dt*cos(spin[2]),dt*sin(spin[2]),.025)),r=.008)
            leg((.096,.086,.079),.062,yellow)
            leg((.094,.081,.164),H-.044,zinc)
            for z in [H+.006,H-.088,.18]:screw(t,s*.404,z-H-.087,s)
            beam(anchor+Vector((0,0,H-.293)),P(t,s*.108,-.254),.039,iron)
            if slope:beam(anchor+Vector((0,0,H-.23 if t>1 else H-.04)),P(2-t,s*.363,-P(2-t).z+.14),.04,iron)
    if slope:
        for s in S:beam(P(.235,s*.36,-P(.235).z+.17),P(1.765,s*.36,-P(1.765).z+.17),.058,iron)
    for s in S:
        for t in [.112,1.888]:
            z=-.017-.066*(sqrt(2) if slope else 1)
            spin=at(t,s,z)
            B((.126,.018,.072),P(t,s*.384,z),zinc,.01,spin,2)
            B((.104,.005,.046),P(t,s*.395,z),dark,.006,spin,2)
            for dt in [-.043,.043]:
                screw(t+dt,s*.394,z+.023*(sqrt(2) if slope else 1),s,.007)
                screw(t+dt,s*.394,z-.023*(sqrt(2) if slope else 1),s,.007)
    body=pack('Belt'+kind)
    count=48 if curve else 1
    top=mesh([P(i*2/count,w,0) for i in range(count+1) for w in [-.35,.35]],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(count)],tread())
    top=pack('Belt'+kind+'_Surface',[top])
    uv=top.data.uv_layers.active.data
    for loop in top.data.loops:
        p=top.data.vertices[loop.vertex_index].co
        t=R*atan2(p.x,R-p.y) if curve else p.x*(sqrt(2) if slope else 1)
        w=R-sqrt(p.x**2+(R-p.y)**2) if curve else p.y
        uv[loop.index].uv=(round(t/2,7),round(.5+w/.7,6))
    top.data.update()
    assert min(v.co.x for v in body.data.vertices)>-.00001
    if not curve: assert max(v.co.x for v in body.data.vertices)<P(2).x+.00001
    else: assert max(v.co.y for v in body.data.vertices)<R+.00001
    assert all(0<=k<=1 for l in uv for k in l.uv)
    output([body,top],'belt'+('_'+kind.lower() if kind else ''),dict(yaw=-48 if curve else (32 if slope else -29),pitch=29 if not slope else 22,fill=1.035),dict(yaw=23 if slope else (-33 if not curve else -61),pitch=21,focus=P(.47,-.31,-.074),focus_radius=.348))
if __name__=='__main__':
    for k in ['','Incline','Corner']:build(k)




# Render reviews (full view and detail)
# 1. Raised feet, unsupported diagonal ends and long drum overhang. Grounded the feet, joined braces to crossbars and inset drums.
# 2. Weak reflectors, plain rubber and bare end hubs. Changed marker enamel, moulded chevrons and added take-up plates.
# 3. End plates crossed joints, shoes lacked anchors and the rubber floated above its backing. Trimmed plates, anchored shoes and closed the gap.
