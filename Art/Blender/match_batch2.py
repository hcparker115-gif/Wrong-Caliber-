"""Batch 2. Build production kits at their original pivots, validate staged files, publish by directory."""
import os,sys,random,struct,tempfile,subprocess,traceback
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
import bmesh,numpy as np,shutil
from mathutils.bvhtree import BVHTree
line="""BW_Belt50 BW_BeltLeft BW_BeltRight BW_BeltUp BW_BeltEnd BW_EdgeTurn BW_Feed BW_Picker BW_Picker_Head BW_Rails_3 BW_Rails_4 City_Depot City_House City_Bench BW_Board BW_Dock BW_Intake_L BW_Intake_R BW_Chute_A BW_Chute_B BW_PartBox BW_Crate City_Pad City_Shoe Courier_Bin Courier_Skiff Courier_Fan Dress_Bench Dress_Bin Dress_Board Dress_Chair Dress_Chest Dress_Cone Dress_Crates Dress_Generator Dress_Jack""".split()
sides="BW_Hull BW2_Hull BW2_Section BW3_Hull BW3_Flank_L BW3_Flank_R BW2_Nose BW3_Nose BW2_Rails BW3_Rails".split()
access=[p+'_Ladder_'+s for p in ['BW','UP','BT'] for s in ['Low','Mid','Top']]+['BW_PadArm']
review="BW_Belt50_Surface BW_BeltLeft_Surface BW_BeltRight_Surface BW_BeltUp_Surface BW_Crate_Lid BW_Dock_Lever BW_EdgeTurn_Surface BW_Feed_Window BW_Intake_L_Surface BW_Intake_R_Surface BW_Picker_Lens Courier_Skiff_Lens Dress_Brass Dress_Broken Dress_Cans Dress_Coil Dress_Drain Dress_Paint Dress_Sign Dress_Spill Dress_Sweep Dress_Tarp Dress_Tea".split()
maps_only=['BW_Crate_Lid','BW_Dock_Lever','BW_Feed_Window']
allparts=line+sides+access
selected=[n for n in allparts+review if n in args or ('all' in args and n in allparts) or (('maps' in args or 'all' in args) and n in maps_only) or ('line' in args and n in line) or ('sides' in args and n in sides) or ('access' in args and n in access)]
basefile=proof/'batch2_baseline.json'
if 'baseline' in args:
    data={}
    for n in allparts+review:
        clear();a=load(n,old)
        size=struct.unpack('>I',(old/n/f'T_{n}_BaseColor.png').read_bytes()[16:20])[0]
        data[n]=dict(shape(a),size=size)
        print('SOURCE',n,data[n],flush=True)
    basefile.write_text(json.dumps(data,indent=2))
baseline=json.loads(basefile.read_text())
import match_build as core,match_line as linekit
from math import log2
def sweep_uv(o,me,points,fac,charts):
    """Map each extruded strip by arc length. Never project a quarter turn onto world X/Y."""
    k=o['swatch']
    for j in range(4):
        # Each side has a different radius. Share the accumulated distance at its two edges.
        pairs=[(i+j,i+(j+1)%4) for i in range(0,len(points),4)]
        d=[0.]
        for a,b in zip(pairs,pairs[1:]):
            d.append(d[-1]+sum((points[i]-points[l]).length*.5 for i,l in zip(a,b)))
        width=(points[pairs[0][0]]-points[pairs[0][1]]).length
        repeat=max(1,round(d[-1]/1.6))
        for block in range(repeat):
            lo=round(block*(len(d)-1)/repeat);hi=round((block+1)*(len(d)-1)/repeat)
            span=d[hi]-d[lo]
            aspect=max(-1,min(6,round(log2(span/width))))
            key=(k,'roll',2,aspect);charts[key]=(1.36,1.36/2**aspect)
            for i in range(lo,hi):
                a,b=pairs[i];c,e=pairs[i+1]
                u,v=(d[i]-d[lo])/span,(d[i+1]-d[lo])/span
                yield (a,b,e,c),key,[(u,0),(u,1),(v,1),(v,0)]
    key=(k,'plane',0,0);charts[key]=(.22,.22)
    for f in list(me.polygons)[-2:]:yield f.vertices[:],key,[(0,0),(1,0),(1,1),(0,1)]
def art_uv(o,me,points,fac,charts):
    k=o['swatch']
    low=[min(p[j] for p in points) for j in range(3)]
    dim=[max(p[j] for p in points)-low[j] for j in range(3)]
    for f in me.polygons:
        ids=f.vertices[:];axis=max(range(3),key=lambda j:abs(f.normal[j]))
        i,j=[j for j in range(3) if j!=axis]
        pts=[((points[t][i]-low[i])/max(1e-8,dim[i]),(points[t][j]-low[j])/max(1e-8,dim[j])) for t in ids]
        if (f.normal[axis]<0)^(axis==1):pts=[(1-x,y) for x,y in pts]
        face=dim[axis]==min(dim)
        key=(k if face else 'iron','plane',4 if face else 0,0)
        charts[key]=(1.65,1.65) if face else (.16,.16)
        yield ids,key,pts
def panel_uv(n,vs,ids,k,charts,seed):
    # Split long, flat extrusions into stock-length panels. Keep corners and
    # openings on their source planes. Never split glass, labels or walk marks.
    a,b,c,d=[vs[i] for i in ids]
    u,v=b-a,d-a
    if min(u.length,v.length)<.024 or max(u.length,v.length)<1.21:return
    if (a+c-b-d).length>1.e-5 or abs(u.normalized().dot(v.normalized()))>.0001:return
    if n=='BW2_Section':
        if k=='guard':
            if min(u.length,v.length)<.4:return
        elif k!='deck2' or min(p.z for p in (a,b,c,d))<.77:return
    nx,ny=[max(1,math.ceil(t/(1.01 if n=='BW2_Section' else .985))) for t in (u.length,v.length)]
    if nx*ny>128:return
    grid={(0,0):ids[0],(nx,0):ids[1],(nx,ny):ids[2],(0,ny):ids[3]}
    for i in range(nx+1):
        for j in range(ny+1):
            if (i,j) not in grid:
                grid[i,j]=len(vs);vs.append(a+u*(i/nx)+v*(j/ny))
    out=[];w,h=u.length/nx,v.length/ny
    aspect=min(6,round(abs(log2(w/h))))
    for i in range(nx):
        for j in range(ny):
            corners=[grid[i,j],grid[i+1,j],grid[i+1,j+1],grid[i,j+1]]
            variant=seed+i*7+j*11
            uv=[(0,0),(1,0),(1,1),(0,1)] if w>=h else [(0,1),(0,0),(1,0),(1,1)]
            uv=[(1-x if variant&1 else x,1-y if variant&2 else y) for x,y in uv]
            tag=k+'#'+str(variant%3) if k in ('teal','secondary','slate','deck2','deck3','deck') else k
            key=(tag,'plane',2,aspect)
            mul=1.95 if k.startswith('deck') else 1.22 if k=='teal' else 1
            charts[key]=(mul,mul/2**aspect)
            out.append((corners,key,uv))
    return out
def mesh(n):
    clear();random.seed(79);fac=linekit.models(n)
    bpy.context.view_layer.update()
    obs=list(bpy.context.scene.objects);dg=bpy.context.evaluated_depsgraph_get()
    charts={};vs=[];fs=[];uvs=[];seen=set()
    for oi,o in enumerate(obs):
        e=o.evaluated_get(dg);me=e.to_mesh();local=[v.co.copy() for v in me.vertices]
        if n in ('BW_Dock','City_Depot'):
            # The old side loops emit the same centre crossmember twice.
            key=(o['swatch'],tuple(tuple(round(c,6) for c in o.matrix_world@p) for p in local))
            if key in seen:
                e.to_mesh_clear()
                continue
            seen.add(key)
        idx=len(vs);vs.extend(o.matrix_world@p*fac for p in local)
        k=o['swatch'];artwork=k.startswith('@') or k in ('landing','bin')
        proj=sweep_uv if o.name.startswith('fold') else art_uv if artwork else None
        it=proj(o,me,local,fac,charts) if proj else core.project(o,me,local,fac,charts,False)
        seed=round(o.location.x*301+o.location.y*719+o.location.z*859)+oi*17
        for ids,key,pts in it:
            if n=='BW3_Rails' and o.name.startswith('cyl') and k=='patina' and len(ids)==3:
                # Both end fans are internal at butt joints on the phase-three rail.
                p=o.matrix_world@local[ids[0]]
                if (abs(abs(p.y)-15.884)<.03 and any(abs(abs(p.x)-x)<.0001 for x in (.65,5.32,7.68,17.82,20.18))) or (abs(p.x-23.89)<.03 and abs(p.y)<.0001):
                    continue
            tag,kind,g,aspect=key
            if n in ('City_Depot','City_House','City_Shoe','City_Pad','BW2_Section') and kind=='plane' and len(ids)==4 and g==2 and tag in ('deck','deck2','deck3','teal','slate','secondary','patina','iron','black','steel','guard'):
                panels=panel_uv(n,vs,[idx+i for i in ids],tag,charts,seed)
                if panels:
                    for corners,panelkey,coords in panels:
                        fs.append(corners);uvs.append((panelkey,coords))
                    continue
            if kind=='plane' and not artwork and tag not in core.labels and tag!='stripe':
                if g==2 and tag in ('teal','guard','secondary','slate','deck','deck2','deck3') and aspect<=3:
                    alt=(tag+'#'+str(seed%3),kind,g,aspect)
                    charts[alt]=charts[key];key=alt
                pts=[(1-x if seed&1 else x,1-y if seed&2 else y) for x,y in pts]
            fs.append([idx+i for i in ids]);uvs.append((key,pts))
        e.to_mesh_clear()
    for o in obs:bpy.data.objects.remove(o,do_unlink=True)
    size=4096 if n.endswith('_Hull') else 1024 if 'Ladder' in n or n in ('Courier_Fan','Dress_Chair','Dress_Chest','Dress_Crates') else min(2048,baseline[n]['size'])
    layout=core.pack({k:charts[k] for k in dict.fromkeys(k for k,p in uvs)},size,False)
    uv=[]
    for key,points in uvs:
        x,y,dx,dy=layout[key]
        uv.extend([((x+min(1,max(0,u))*dx)/size,1-(y+(1-min(1,max(0,v)))*dy)/size) for u,v in points])
    a=io.mesh(n,vs,fs,uv,39)
    bm=bmesh.new();bm.from_mesh(a.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
    bad=[f for f in bm.faces if f.calc_area()<=1.e-13]
    if bad:bmesh.ops.delete(bm,geom=bad,context='FACES')
    bm.to_mesh(a.data);bm.free();a.data.update();bpy.context.view_layer.update()
    a.data.materials.append(bpy.data.materials.new('M_'+n))
    # Triangles on a bevel can land on the same atlas edge when a profile folds.
    # Reproject only those triangles into the interior of their own material.
    layer=a.data.uv_layers.active.data;repairs=0
    for f in a.data.polygons:
        loops=[layer[i] for i in f.loop_indices];p,q,r=[l.uv.copy() for l in loops]
        if abs((q-p).cross(r-p))<1e-13:
            center=(p+q+r)/3
            for l,t in zip(loops,((0,0),(1,0),(0,1))):l.uv=center+V(t)*2/size
            repairs+=1
    data=shape(a);ref=baseline[n]
    err=np.abs(np.array(data['bounds'])-ref['bounds']).max()
    print('MESH',n,data['tris'],ref['tris'],round(err,5),data['bounds'],'uv repairs',repairs,'tags',sorted({k[0] for k in layout}),flush=True)
    assert err<.001,(n,err,ref['bounds'])
    assert data['tris']<=ref['tris']*(1.25 if any(s in n for s in ('Rails','Belt','EdgeTurn')) else 1.5),n
    return a,size,[[*k,*v] for k,v in layout.items()]
def validate(n,stage,size):
    clear();a=load(n,stage);data=shape(a);ref=baseline[n]
    assert np.allclose(a.matrix_world,np.eye(4),atol=1e-5)
    assert all(ref[k]==data[k] for k in ['material','colors','uv']),data
    assert len(data['material'])==len(data['uv'])==1
    assert np.max(np.abs(np.array(ref['bounds'])-data['bounds']))<.001,data
    assert data['tris']<=ref['tris']*1.5 and min(t.area for t in a.data.loop_triangles)>1e-13
    uv=np.array([v.uv[:] for v in a.data.uv_layers.active.data])
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1,n
    t=uv[np.array([f.loops[:] for f in a.data.loop_triangles])]
    u,v=t[:,1]-t[:,0],t[:,2]-t[:,0]
    assert np.all(abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])>1e-15),n
    for tag in ['BaseColor','Roughness','Metallic','Normal']+([] if n.startswith('Courier_') else ['Paint']):
        im=bpy.data.images.load(str(stage/n/f'T_{n}_{tag}.png'))
        assert tuple(im.size)==(size,size)
        bpy.data.images.remove(im)
    return dict(data,size=size,before=ref['tris'])
def run(n):
    if n in maps_only:
        size=baseline[n]['size']
        # Source kit projects into sorted, square semantic tiles with a 3.8% inset.
        keys={'BW_Crate_Lid':['cream','iron','patina','slate','steel','teal','yellow'],
              'BW_Dock_Lever':['black','iron','safety','steel'],
              'BW_Feed_Window':['black','oxide','patina','steel']}[n]
        count=math.ceil(math.sqrt(len(keys)));step=size//count;pad=round(step*.038)
        layout=[[k,'plane',2,0,i%count*step+pad,i//count*step+pad,step-2*pad,step-2*pad] for i,k in enumerate(keys)]
    else:a,size,layout=mesh(n)
    if 'test' in args:return
    stage=Path(tempfile.mkdtemp(prefix='wc-match2-'))
    assert stage.drive==dest.drive
    if n in maps_only:
        (stage/n).mkdir();file=f'SM_{n}.fbx';shutil.copyfile(old/n/file,stage/n/file)
        assert (old/n/file).read_bytes()==(stage/n/file).read_bytes()
    else:
        w.EXPORT=str(stage);w.export(a)
    subprocess.run(['python','-B',str(here/'match_maps.py'),n,str(size),str(stage)],input=json.dumps(layout).encode(),check=True,
        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS,stdout=sys.stdout,stderr=sys.stderr)
    data=validate(n,stage,size)
    if (dest/n).exists():(dest/n).rename(stage/(n+'-previous'))
    try:(stage/n).rename(dest/n)
    except Exception:
        if (stage/(n+'-previous')).exists():(stage/(n+'-previous')).rename(dest/n)
        raise
    print('PUBLISHED',n,stage,flush=True)
if __name__=='__main__':
    failed=[]
    for n in selected:
        try:run(n)
        except Exception:
            traceback.print_exc();failed.append(n)
    assert not failed,failed
