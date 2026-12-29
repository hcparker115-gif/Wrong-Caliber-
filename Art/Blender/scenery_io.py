"""Shared scenery output and checks. No changes to the common kit."""
import sys, os, math, json, bpy, wckit as w
from mathutils import Vector,Matrix
FINAL='--final' in sys.argv
def mesh(name,v,f,uv,angle=49):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update()
    a=w._obj(name,me,None); layer=me.uv_layers.new()
    layer.data.foreach_set('uv',[j for t in uv for j in t])
    bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); bpy.context.view_layer.objects.active=a
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return a
def apply_maps(a,name):
    m=bpy.data.materials.new('M_'+name);m.use_nodes=True; nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    for tag,sock in [('BaseColor','Base Color'),('Roughness','Roughness'),('Metallic','Metallic'),('Normal','Normal')]:
        node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(os.path.join(w.EXPORT,name,'T_'+name+'_'+tag+'.png'),check_existing=True)
        if tag!='BaseColor':node.image.colorspace_settings.name='Non-Color'
        if tag=='Normal':
            norm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(node.outputs[0],norm.inputs[1]);node=norm
        nt.links.new(node.outputs[0],bs.inputs[sock])
    a.data.materials.clear(); a.data.materials.append(m)
    for f in a.data.polygons:f.material_index=0
def stats(a,budget):
    t=sum(len(f.vertices)-2 for f in a.data.polygons)
    print(a.name,t,'/',budget,[round(f,5) for f in a.dimensions],flush=True)
    assert 0<t<=budget and len(a.data.uv_layers)==1
    return t
def check(a,budget):
    name=a.name; t=stats(a,budget); path=os.path.join(w.EXPORT,name,'SM_'+name+'.fbx')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.fbx(filepath=path,use_image_search=False)
    b,=bpy.context.selected_objects
    assert stats(b,budget)==t and len(b.data.materials)==1 and b.location.length<1e-5
    def bounds(o):
        pts=[o.matrix_world @ Vector(c) for c in o.bound_box]
        return [[fn(p[i] for p in pts) for i in range(3)] for fn in (min,max)]
    bb=bounds(b)
    assert max(abs(f-g) for x,y in zip(bb,bounds(a)) for f,g in zip(x,y))<1e-4
    assert all(math.isfinite(c) for uv in b.data.uv_layers.active.data for c in uv.uv)
    print('REIMPORT',name,t,bb,flush=True)
    bpy.data.objects.remove(b,do_unlink=True)
def show(objs,name,angle,focus,radius):
    size=(1120,784) if FINAL else (540,378)
    for close in (False,True):
        w.render(objs,name+('_close' if close else '')+'.jpg',yaw=angle[0]+(12 if close else 0),pitch=angle[1]+(6 if close else 0),res=size,samples=12 if FINAL else 3,focus=focus if close else None,focus_radius=radius if close else None,fill=1.06)
def proof(a,budget,angle,focus,radius):
    stats(a,budget)
    if FINAL: w.export(a); check(a,budget)
    show(a,a.name,angle,focus,radius)
def plane_proof(name,span):
    w.reset();r=span*1.5
    a=mesh(name,[(-r,-r,0),(r,-r,0),(r,r,0),(-r,r,0)],[(0,1,2,3)],[(0,0),(3,0),(3,3),(0,3)])
    apply_maps(a,name)
    w.render(a,name+'_tile.jpg',yaw=0,pitch=90,res=(1200,1200) if FINAL else (500,500),samples=8 if FINAL else 2,fill=1.01)
    show(a,name,(-18,52),((-.21*span,0,0) if name=='Ground_Field' else (span*.42,-span*.5,0)),span*(.19 if name=='Ground_Field' else .21))


