"""Shared construction and baked FBX checks for Breakwater. Model coordinates in Blender metres."""
import os,sys,subprocess,random,math,bpy,bmesh
from math import sin,cos,pi,sqrt,atan2,radians,ceil
from mathutils import Vector as V,Matrix,Euler
import wckit as w, scenery_io as io
S=(-1,1)
F=(pi/2,0,pi/2);BACK=(pi/2,0,-pi/2);SIDE=(pi/2,0,0)
def B(d,l,k='iron',b=.008,rot=(0,0,0),seg=1,taper=None):
    return add(w.box(d,l,None,b,seg,rot,taper),k)
def C(r,h,l,k='iron',ax='Z',n=16,b=0,rot=(0,0,0),r2=None):
    return add(w.cyl(r,h,l,None,ax,n,b,r2,rot),k)
def T(r,ri,h,l,k='steel',ax='Z',n=20,b=0,rot=(0,0,0)):
    return add(w.tube(r,ri,h,l,None,ax,n,b,rot),k)
def P(pts,d,l,k='iron',plane='XZ',b=.008,rot=(0,0,0)):
    return add(w.poly(pts,d,None,plane,l,b,1,rot),k)
def L(pr,l,k='iron',ax='Z',n=28,rot=(0,0,0)):
    return add(w.lathe(pr,None,n,ax,l,rot),k)
def add(o,k):
    o['swatch']=k
    return o
def rod(a,b,r,k='iron',n=10,r2=None):
    a,b=V(a),V(b);o=C(r,(b-a).length,(a+b)/2,k,'Z',n,r2=r2)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def bar(a,b,d,k='iron',e=None,bev=.005):
    a,b=V(a),V(b);o=B((d,e or d,(b-a).length),(a+b)/2,k,bev)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def line(pts,r,k='black'):
    return add(w.pipe(pts,r,None,8),k)
def pin(l,ax='Z',r=.022,k='steel'):
    return C(r,r*1.15,l,k,ax,6)
def txt(s,h,l,rot=SIDE,k='cream'):
    c=bpy.data.curves.new('paint','FONT');c.body=s;c.size=h;c.align_x='CENTER';c.align_y='CENTER';c.offset=h*.012;c.resolution_u=3
    a=bpy.data.objects.new('paint',c);bpy.context.collection.objects.link(a)
    me=bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(a);o=w._obj('paint',me,None);o.location=l;o.rotation_euler=rot;return add(o,k)
def group():
    return {a.as_pointer() for a in bpy.context.scene.objects}
def move(before,l=(0,0,0),rot=(0,0,0)):
    mat=Matrix.Translation(l)@Euler(rot).to_matrix().to_4x4()
    for a in bpy.context.scene.objects:
        if a.as_pointer() not in before:a.matrix_world=mat@Matrix.LocRotScale(a.location,a.rotation_euler,a.scale)
def strip(x,y,z,width,h,count,ax='Y',k='yellow'):
    p=width/count
    for i in range(count):
        t=(i+.5)*p-width/2
        P([(t-p*.48,-h/2),(t+.01*p,-h/2),(t+.48*p,h/2),(t-.01*p,h/2)],.005,(x,y,z),k,'XZ' if ax=='Y' else 'YZ',0)
def pack(name):
    # Register planar UVs before triangulation, with randomised phase on small hardware.
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    parts=[a for a in bpy.context.scene.objects if 'swatch' in a]
    keys=sorted({a['swatch'] for a in parts});sz=4096 if name=='City_Hull' else 2048
    tiles=ceil(sqrt(len(keys)));step=(sz//tiles)/sz
    if '--cached' not in sys.argv:
        p=subprocess.Popen(['python',os.path.join(os.path.dirname(__file__),'city_maps.py'),name,str(sz),*keys],creationflags=subprocess.CREATE_NO_WINDOW)
    v=[];f=[];uv=[];rng=random.Random(35)
    for o in parts:
        ev=o.evaluated_get(dg);me=ev.to_mesh();idx=len(v);a=o.matrix_world
        local=[q.co.copy() for q in me.vertices];v.extend(a@q for q in local)
        row,col=divmod(keys.index(o['swatch']),tiles)
        for face in me.polygons:
            inds=face.vertices[:];f.append([j+idx for j in inds])
            if name=='City_Trunk_Surface':
                uv.extend([(-local[j].x/5,local[j].y/1.4+.5) for j in inds]);continue
            n=face.normal;axis=max(range(3),key=lambda j:abs(n[j]))
            i,j=((1,2),(0,2),(0,1))[axis]
            u=[local[t][i] for t in inds];z=[local[t][j] for t in inds]
            u0,z0=min(u),min(z);du,dz=max(max(u)-u0,1e-8),max(max(z)-z0,1e-8)
            scale=max(du,dz,.36 if sz==2048 else 1.15)
            su,sv=min(.924,.924*(du/scale)**.75),min(.924,.924*(dz/scale)**.75)
            ou=col+.038+rng.random()*(.924-su);ov=row+.038+rng.random()*(.924-sv)
            if rng.random()<.5:ou+=su;su=-su
            uv.extend([((ou+(x-u0)*su/du)*step,1-(ov+(1-(y-z0)/dz)*sv)*step) for x,y in zip(u,z)])
        ev.to_mesh_clear()
    for o in parts:bpy.data.objects.remove(o,do_unlink=True)
    a=io.mesh(name,v,f,uv,38);bm=bmesh.new();bm.from_mesh(a.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(a.data);bm.free();a.data.update()
    if '--cached' not in sys.argv:assert p.wait()==0
    io.apply_maps(a,name);bpy.context.view_layer.update()
    return a
def bay_test(a):
    for x in (-3.499,-1,1.499):
        for z in (.901,2.32,3.799):
            hit,pt,*_=a.ray_cast((x,-9,z),(0,1,0));assert hit and abs(pt.y+3.50)<.001,(x,z,pt)
            hit,pt,*_=a.ray_cast((x,9,z),(0,-1,0));assert hit and pt.y>3.1,(x,z,pt)
    for x in (-3.501,1.501):
        hit,pt,*_=a.ray_cast((x,-9,2),(0,1,0));assert hit and pt.y< -7.97,pt
    print('RIGHT BAY PASS: 9 through rays, 9 reverse, both jambs',flush=True)
def run(table):
    for name,(make,angle,focus,radius) in table.items():
        if not ('--all' in sys.argv or name in sys.argv):continue
        w.reset();random.seed(79);make();a=pack(name)
        budget=150000 if name in ('City_Hull','City_House','City_Depot','Cart_Body','City_Bench') else 40000
        io.stats(a,budget)
        if '--final' in sys.argv:
            w.export(a);io.check(a,budget)
            if name=='City_Hull':
                bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.fbx(filepath=os.path.join(w.EXPORT,name,'SM_'+name+'.fbx'),use_image_search=False)
                b,=bpy.context.selected_objects;bay_test(b);bpy.data.objects.remove(b,do_unlink=True)
        if '--check' not in sys.argv:
            if '--draft' in sys.argv:io.FINAL=False
            io.show(a,name,angle,focus,radius)
