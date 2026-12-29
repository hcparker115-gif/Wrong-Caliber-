"""Open 24-sided rubber duct, OD 1 m. Midpoint pivot and +Z length, FBX only.
Use -- --final to export. The rubber shader is for the studio proofs only."""
import os,sys,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts2 import *
from math import tau,cos,sin
N=24
def build():
    levels=[(-.5,.496),(-.493,.5),(-.46,.5),(-.45,.49),(-.435,.454)]
    for j in range(9):
        for t,r in [(.19,.455),(.365,.495),(.5,.5),(.635,.495),(.81,.455),(1,.454)]:
            levels.append((-.435+(.87/9)*(j+t),r))
    levels.extend([(.45,.49),(.46,.5),(.493,.5),(.5,.496)])
    pts=[(r*cos(tau*i/N),r*sin(tau*i/N),z) for z,r in levels for i in range(N)]
    faces=[];uv=[]
    for j in range(len(levels)-1):
        for i in range(N):
            for tri in (((0,0),(1,0),(1,1)),((0,0),(1,1),(0,1))):
                faces.append(tuple((j+y)*N+(i+x)%N for x,y in tri))
                uv.extend([((i+x)/N,.5+levels[j+y][0]) for x,y in tri])
    me=bpy.data.meshes.new('HoseTube');me.from_pydata(pts,[],faces);me.update()
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',[q for v in uv for q in v])
    for p in me.polygons:p.use_smooth=True
    a=k._obj('HoseTube',me,bpy.data.materials.new('M_HoseTube'))
    return a
def verify(a):
    me=a.data;layer=me.uv_layers.active.data
    edges=collections.Counter(key for f in me.polygons for key in f.edge_keys)
    rims=[e for e,c in edges.items() if c==1]
    assert len(rims)==48 and max(edges.values())==2
    assert all(abs(abs(me.vertices[i].co.z)-.5)<1e-5 for e in rims for i in e)
    assert bounds(a)==[[-.5,-.5,-.5],[.5,.5,.5]]
    for f in me.polygons:
        assert f.normal.xy.dot(f.center.xy)>0
        for j in f.loop_indices:
            p=me.vertices[me.loops[j].vertex_index].co;u,v=layer[j].uv
            assert abs((p.z+.5)-v)<.00001
            assert abs(cos(tau*u)-p.x/p.xy.length)<.00001 and abs(sin(tau*u)-p.y/p.xy.length)<.00001
    print('Verified open ends, winding, UV0, diameter and length',flush=True)
if __name__=='__main__':
    k.reset();a=build();deliver(a,3100,0)
    if final:
        a.hide_render=True;a=loadmesh('HoseTube',False)
    verify(a)
    a.data.materials[0]=k.mat('Studio rubber','#2c2c29',.54,wear='#544a3c',wear_metal=0,wear_amt=.37,edge=.004,scale=2.9,var=.19,brushed=.28)
    shot(a,'HoseTube',-22,29,fill=1.01)
    shot(a,'HoseTube',-21,17,(.24,-.383,.362),.262,True)



