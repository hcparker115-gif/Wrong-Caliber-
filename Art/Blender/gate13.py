"""Opening checkpoint. All construction in Blender cm. Reuse the R2 kit, leave v2 untouched."""
import sys, subprocess
from pathlib import Path
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from bt13_kit import *
import r2_gate

PIVOT=2960
ZPIN=1100
PIERS='R2_Gate_Piers'
LEAVES={1:'R2_Gate_Leaf_L',-1:'R2_Gate_Leaf_R'} # Blender Y is the opposite of UE Y
def original():
    init();rng.seed(912+sum(map(ord,'Gate')))
    r2_gate.gate()
    bpy.context.view_layer.update()
    tiles=sorted({k for o,k in d.bits})
    assert len(tiles)==21 and tiles[8]=='district'
    cut=next(i for i,(o,k) in enumerate(d.bits) if k=='rust' and o.dimensions.y>5959)
    return tiles,d.bits[:cut],d.bits[cut:]

def head(s):
    y=PIVOT*s
    # Spread the journal reactions over the old concrete capital. Clear the rotating heel.
    B('con',(-52,3038*s,1015),(606,446,58),4)
    B('iron',(-55,3038*s,1043),(590,432,8),1)
    for x in (-202,90):
        B('rust',(x,3046*s,1060),(67,65,26),2)
        B('rubber',(x,3046*s,1076),(62,60,8),0)
    for t in S:
        x=-56+t*230
        B('rust',(x,3040*s,1055),(78,395,21),2)
        # Cast side cheek, stepped reduction case and removable inspection cover.
        profile=[(-111,0),(-102,68),(-56,132),(36,143),(188,78),(230,0)]
        P('teal',[(s*u,z) for u,z in profile],64,(x,y,1057),'YZ',2)
        C('iron',(x,y,1100),91,78,'X',24)
        C('rust',(x+44*t,y,1100),77,15,'X',24)
        C('yellow',(x+54*t,y,1100),62,9,'X',24)
        C('iron',(x+61*t,y,1100),40,11,'X',16)
        C('teal',(x+69*t,y,1100),29,10,'X',12)
        for j in range(10):
            a=tau*(j+.5)/10
            C('silver',(x+60*t,y+50*cos(a),1100+50*sin(a)),5.5,7,'X',6)
        # Ribbed drive barrel behind the pin, a terminal box, and the old red-topped beacons.
        cy=3107*s
        C('iron',(x,cy,1121),55,82,'X',16)
        for j in range(5):
            B('teal',(x+45*t,cy,1091+15*j),(12,82,8),0)
        B('rust',(x,cy,1180),(58,64,25),2)
        B('yellow',(x,cy,1195),(62,70,7),0)
        C('iron',(x,3180*s,1224),12,199,'Z',10)
        C('cream',(x,3180*s,1346),27,51,'Z',10)
        C('rust',(x,3180*s,1379),37,16,'Z',10,end=17)

def piers():
    tiles,lower,_=original()
    d.bits=[(o,k) for o,k in lower if o.location.z<1060]
    for s in S:head(s)
    keys[PIERS]=tiles
    return assemble(PIERS)

def heel(s):
    y=PIVOT*s
    C('iron',(-56,y,ZPIN),32,381,'X',28)
    for x in (-202,90):
        C('rust',(x,y,ZPIN),45,71,'X',24)
        B('iron',(x,2925*s,1147),(50,100,84),2)
        for t in S:
            C('silver',(x+t*30,2911*s,1148),9,14,'X',6)
    # A pair of meeting plates, hidden face to face at the joint. The enamel is on the end only.
    B('rust',(-56,7*s,1350),(256,12,286),1.5)
    B('iron',(-56,1.1*s,1350),(238,1.6,258),0)
    front=[(-56+s*x,.21*s,1350+z) for x,z in ((-114,-122),(114,-122),(114,122),(-114,122))]
    mesh('district',front,[(0,1,2,3)])
    for x in (-169,57):
        for z in (1229,1471):C('silver',(x,.17*s,z),3.4,.26,'Y',6)

def split(a,s,tiles):
    # Cut the finished triangulated truss. UV interpolation at the saw line keeps
    # the original 1606-pixel sign continuous even on the reverse face.
    me=a.data;layer=me.uv_layers.active.data
    for loop in me.loops:
        uv=layer[loop.index].uv
        if .6<uv.x<.8 and .6<uv.y<.8:
            p=me.vertices[loop.vertex_index].co
            if abs(p.y)<.003 and -1.71<p.x<.59:
                uv.x=(3+.04+.92*(.5+(p.x+.56)*s/2.28))/5
            else:
                uv.x=(426+1606*(uv.x*5-3.04)/.92)/2048;uv.y-=.6
    bm=bmesh.new();bm.from_mesh(me)
    res=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
        plane_co=O,plane_no=(0,s,0),dist=.000002,clear_inner=True)
    edges=[e for e in res['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
    caps=bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']
    tile=tiles.index('iron');lu=bm.loops.layers.uv.active
    for face in caps:
        for l in face.loops:
            p=l.vert.co
            l[lu].uv=((tile%5+.5+s*(p.x+.56)*.14)/5,1-(tile//5+.5-(p.z-13.5)*.17)/5)
    bmesh.ops.dissolve_degenerate(bm,dist=.000001,edges=list(bm.edges))
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],ngon_method='EAR_CLIP')
    for v in bm.verts:v.co-=V((0,s*PIVOT,ZPIN))*.01
    bm.to_mesh(me);bm.free();me.update()
    return a

def leaf(s):
    n=LEAVES[s]
    tiles,_,truss=original()
    # Each pitched crown chord projects a small wedge past the centre.
    # Keep its own half only, so the two cut ends cannot produce coincident caps.
    d.bits=[(o,k) for o,k in truss if not (k=='rust' and o.location.z>1550
            and -125<s*o.location.y<-120)]
    heel(s);keys[n]=tiles
    return split(assemble(n),s,tiles)

def build():
    total=0
    for s in (0,1,-1):
        a=leaf(s) if s else piers()
        v=h.points(a);total+=len(a.data.polygons)
        print('MODEL',a.name,len(a.data.polygons),v.min(0),v.max(0),'min area',min(p.area for p in a.data.polygons),flush=True)
        assert total<=30000
        w.export(a);io.check(a,30000)
    print('TRIS',total,flush=True)

if __name__=='__main__':
    if 'maps' in args:
        subprocess.run(['python','-B',str(here/'gate13_maps.py')],check=True,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    if 'build' in args:build()
    if 'audit' in args:
        from gate13_audit import audit
        audit()

