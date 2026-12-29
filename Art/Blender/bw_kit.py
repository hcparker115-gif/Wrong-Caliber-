"""Breakwater production kit. Blender metres, Blender -Y = Unreal +Y.
Run blender -b --factory-startup -P Art/Blender/bw_kit.py -- A [names] [--cached].
Each model is built in its mounting frame. See BREAKWATER-KIT.md for placement.
"""
import sys,os
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from city_kit import *
from math import tau,hypot,asin
from pathlib import Path
here=Path(__file__).parent
art=here.parent
out=art/'Concepts'/'Breakwater20'
Z=V((0,0,1))
def box(d,p,k='iron',b=0,a=0):return B(d,p,k,b,(0,0,a))
def plate(x,y,z,l,d,k='slate',h=.06,b=.006):box((l,d,h),(x,y,z-h/2),k,b)
def drum(p,r,h,k='iron',n=16,ax='Y'):C(r,h,p,k,ax,n)
def steps(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def path_rows(pts):
    dist=0;rows=[]
    for i,p in enumerate(pts):
        if i:dist+=(p-pts[i-1]).length
        vec=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]);vec.z=0
        rows.append((p,Z.cross(vec).normalized(),dist))
    return rows
def sweep(rows,lo,hi,base,top,k):
    vv=[];ff=[]
    for p,n,u in rows:
        i=len(vv)
        vv.extend(p+n*t+Z*z for t,z in [(lo,base),(hi,base),(hi,top),(lo,top)])
        if i:
            for j in range(4):
                m=(j+1)%4;ff.append((i-4+j,i-4+m,i+m,i+j))
    ff.extend([(3,2,1,0),tuple(range(len(vv)-4,len(vv)))])
    me=bpy.data.meshes.new('fold');me.from_pydata(vv,[],ff);me.update()
    add(w._obj('fold',me,None),k)
def surface(rows,width):
    vv=[];ff=[];uv=[]
    for i,(p,n,u) in enumerate(rows):
        vv.extend([p-n*width/2,p+n*width/2])
        if i:
            j=2*i;ff.append((j-2,j,j+1,j-1));a=rows[i-1][2];uv.extend([(a,0),(u,0),(u,1),(a,1)])
    return vv,ff,uv
def intake_rows(s):
    pts=[]
    for t in steps(0,1,24):
        pts.append(V((12-4*t,s*(4.4-1.23*t*t*(3-2*t)),1.84+1.98*t)))
    for x,z in [(7.8,3.92),(7.6,4.04),(7.4,4.22),(6.4,5.12),(6.2,5.26),(6,5.34),(5.8,5.38),(5.6,5.4),(3.75,5.4)]:
        pts.append(V((x,s*3.17,z)))
    for t in steps(0,pi/2,16)[1:]:pts.append(V((3.75-1.4*sin(t),s*(1.77+1.4*cos(t)),5.4)))
    pts.append(V((2.35,s*1.6,5.4)))
    for t in steps(0,pi/2,16)[1:]:pts.append(V((1.5+.85*cos(t),s*(1.6-.85*sin(t)),5.4)))
    rows=path_rows(pts)
    for i in [0,24,32,33,-1]:rows[i]=(pts[i],V((0,-1,0)),rows[i][2])
    for i in range(1,17):
        t=i*pi/32
        rows[33+i]=(pts[33+i],V((s*sin(t),-cos(t),0)),rows[33+i][2])
        rows[50+i]=(pts[50+i],V((s*cos(t),-sin(t),0)),rows[50+i][2])
    rows[50]=(pts[50],V((s,0,0)),rows[50][2])
    return rows
def intake(s):
    rows=intake_rows(s)
    sweep(rows,-.404,.404,-.16,-.014,'black')
    for t in S:
        for mid,d,z,h,k in [(.409,.094,-.22,.115,'teal'),(.414,.103,.114,.155,'yellow'),(.42,.1,-.223,-.18,'iron'),(.46,.024,-.126,-.066,'slate')]:
            sweep(rows,t*mid-d/2,t*mid+d/2,z,h,k)
        for i in [0,5,10,15,20,24,27,28,31,33,37,41,45,49,54,58,62,66]:
            p,n,u=rows[i];v=p+n*t*.475;ang=atan2(-n.x,n.y)
            box((.082,.055,.365),v-Z*.04,'iron',.009,ang)
            rod(v-n*t*.01,v+n*t*.055,.027,'steel',6)
        for x,z in [(6.37,5.1),(5.47,5.4),(3.98,5.4),(3.08,5.4)]:
            y=s*(3.17 if x!=3.08 else 3.0)+t*.36
            plate(x,y,4.26,.38,.245,'iron')
            box((.133,.126,z-4.38),(x,y,(z+4.14)/2),'slate',.014)
            bar((x,y,4.32),(x-.32,y,z-.21),.072,'teal')
            for j in S:pin((x+j*.136,y,4.268))
        rod((12,4.4*s+t*1.8,1.6),(10.43,s*4.05+t*1.2,3.87),.14,'slate',12)
        rod((12,4.4*s+t*1.8,1.6),(11.23,s*4.22+t*1.48,2.72),.173,'yellow',12)
        P([(12,1.84),(12,1.59),(11.48,1.86),(11.48,2.24)],.06,(0,4.4*s+t*.5,0),'oxide')
        bar((12,4.4*s+t*1.55,1.81),(11.53,4.35*s+t*.46,2.09),.087,'yellow')
        box((.76,.05,.119),(1.16,.75*s+t*.36,5.461),'orange',.008)
    for i in [0,10,19,26,30,33,41,49,58,66]:
        p,n,u=rows[i];p=p-Z*.123
        rod(p-n*.49,p+n*.49,.103,'iron',16)
        for t in S:rod(p+n*t*.48,p+n*t*.522,.069,'yellow',12)
    plate(1.15,.75*s,5.398,.74,.72,'steel',.035)
def pack_asset(name,make,limit,size):
    w.reset();random.seed(79);result=make()
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    parts=[a for a in bpy.context.scene.objects if 'swatch' in a]
    keys=sorted({a['swatch'] for a in parts});tiles=ceil(sqrt(len(keys)))
    rebuild='--cached' not in sys.argv or not (art/'Export'/name/('T_'+name+'_Normal.png')).exists()
    if rebuild:
        proc=subprocess.Popen(['python','-B',str(here/'bw_kit_maps.py'),name,str(size),*keys],creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
    if name.endswith('_Surface'):v,f,uv=result
    else:
        v=[];f=[];uv=[];step=(size//tiles)/size;rng=random.Random(47)
        for o in parts:
            ev=o.evaluated_get(dg);me=ev.to_mesh();idx=len(v);a=o.matrix_world
            local=[q.co.copy() for q in me.vertices];v.extend(a@q for q in local)
            row,col=divmod(keys.index(o['swatch']),tiles)
            for face in me.polygons:
                ids=face.vertices[:];f.append([j+idx for j in ids])
                n=face.normal;axis=max(range(3),key=lambda j:abs(n[j]));i,j=((1,2),(0,2),(0,1))[axis]
                u=[local[t][i] for t in ids];z=[local[t][j] for t in ids]
                u0,z0=min(u),min(z);du,dz=max(max(u)-u0,1e-8),max(max(z)-z0,1e-8)
                scale=max(du,dz,.26 if size<4096 else .85)
                su,sv=.924*(du/scale)**.72,.924*(dz/scale)**.72
                ou=col+.038+rng.random()*(.924-su);ov=row+.038+rng.random()*(.924-sv)
                if rng.random()<.5:ou+=su;su=-su
                uv.extend([((ou+(x-u0)*su/du)*step,1-(ov+(1-(y-z0)/dz)*sv)*step) for x,y in zip(u,z)])
            ev.to_mesh_clear()
        for o in parts:bpy.data.objects.remove(o,do_unlink=True)
    a=io.mesh(name,v,f,uv,38);bm=bmesh.new();bm.from_mesh(a.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(a.data);bm.free();a.data.update()
    bpy.context.view_layer.update()
    if rebuild:assert proc.wait()==0
    assert all(p.area>0 for p in a.data.polygons),name+' has a collapsed face'
    io.stats(a,limit);io.apply_maps(a,name);w.export(a);io.check(a,limit)
def run_batch(table):
    args=sys.argv[sys.argv.index('--')+2:];pick=[x for x in args if not x.startswith('--')]
    for k,value in table.items():
        if pick and k not in pick:continue
        make,limit,size=value if isinstance(value,tuple) else (value,12000,2048)
        pack_asset('BW_'+k,make,limit,size)
if __name__=='__main__':
    import importlib
    run_batch(importlib.import_module('bw_kit_'+sys.argv[sys.argv.index('--')+1].lower()).table)
