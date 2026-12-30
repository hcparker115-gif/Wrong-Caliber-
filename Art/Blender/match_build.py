"""Build only the selected match assets. Source exports are read-only."""
import sys,os,subprocess,random,bmesh
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
import match_deck as ship,match_gun as sv
baseline=json.loads((proof/'baseline.json').read_text())
w.EXPORT=str(dest)
def parts(n):
    clear();random.seed(79)
    if n in gun:objects=sv.make(n[3:])
    elif n.endswith('_Surface'):return []
    else:
        ship.models[n]()
        objects=list(bpy.context.scene.objects)
    bpy.context.view_layer.update()
    return objects
def budget(n):
    return int(baseline[n]['tris']*(1.25 if n.startswith(('BW_Rails','BW_Belt','BW_Edge')) or n.endswith('Bucket') else 1.5))
selected=[n for n in names if n in args or 'all' in args or ('gun' in args and n in gun) or ('deck' in args and n in deck)]
if __name__=='__main__' and 'count' in args:
    for n in selected:
        obs=parts(n);dg=bpy.context.evaluated_depsgraph_get()
        t=sum(len(f.vertices)-2 for o in obs for f in o.evaluated_get(dg).data.polygons)
        print('COUNT',n,t,budget(n),sorted({o['swatch'] for o in obs}),flush=True)
import shutil
from math import log2,atan2,hypot
def pack(charts,size,hero):
    # Shared trim library per mesh. Fit aspect classes by their largest visible use.
    def arrange(scale):
        result={};x=y=h=0
        for key,(a,b) in sorted(charts.items(),key=lambda e:-e[1][1]):
            dx,dy=[max(16,round(t*scale))+16 for t in (a,b)]
            if dx>size:return
            if x+dx>size:x=0;y+=h;h=0
            if y+dy>size:return
            result[key]=(x+8,y+8,dx-16,dy-16)
            x+=dx;h=max(h,dy)
        return result
    low=0;high=size*3
    for i in range(21):
        mid=(low+high)/2
        if arrange(mid):low=mid
        else:high=mid
    return arrange(low)
labels={'notice','serial','capacity','badge16','name16','dial'}
def project(o,me,coords,fac,charts,hero):
    low=[min(p[j] for p in coords) for j in range(3)]
    dim=[max(max(p[j] for p in coords)-low[j],1e-7) for j in range(3)]
    tag=o['swatch'];roundpart=o.name.split('.')[0] in ('cyl','tube','lathe')
    if roundpart:
        ax=max(range(3),key=lambda j:abs(o.data.polygons[0].normal[j]))
        aa,bb=[j for j in range(3) if j!=ax]
    for f in me.polygons:
        ids=list(f.vertices);normal=f.normal
        axis=max(range(3),key=lambda j:abs(normal[j]))
        i,j=[j for j in range(3) if j!=axis]
        kind='plane';k=tag
        if roundpart and abs(normal[ax])<.68:
            i,j=aa,ax
            # Snap the seam before wrapping. A rotated +/-pi vertex may sit on either side.
            repeat=(8 if len(o.data.vertices) in (66,98) else 9) if dim[aa]*fac>2 else 4 if dim[aa]*fac>.7 else 1
            ang=[round((atan2(coords[t][bb],coords[t][aa])/tau+.5)*repeat,5)%1 for t in ids]
            if max(ang)-min(ang)>.5:ang=[v+1 if v<.5 else v for v in ang]
            pts=[(u,(coords[t][ax]-low[ax])/dim[ax]) for u,t in zip(ang,ids)]
            dx,dy=dim[aa]*pi/repeat,dim[ax];kind='roll'
        else:
            dx,dy=dim[i],dim[j]
            pts=[((coords[t][i]-low[i])/dx,(coords[t][j]-low[j])/dy) for t in ids]
            if (normal[axis]<0)^(axis==1):pts=[(1-x,y) for x,y in pts]
            if roundpart and axis==ax:
                kind='cap'
                if dx*fac>2:
                    pts=[(abs(x*2-1),abs(y*2-1)) for x,y in pts];dx/=2;dy/=2;kind='quarter'
        if k in labels and (kind=='roll' or min(dx,dy)<min(dim)*1.05 and kind!='cap'):k='iron'
        if dx<dy and k not in labels:
            pts=[(y,1-x) for x,y in pts];dx,dy=dy,dx
            if kind=='roll':kind='upright'
        longest=max(dx,dy)*fac
        if k in labels:group=4
        elif longest<(.04 if hero else .14):group=0
        elif longest<(.12 if hero else .55):group=1
        else:group=2
        aspect=max(-3,min(6,round(log2(dx/dy))))
        if k not in labels and group==0:aspect=min(3,aspect)
        key=(k,kind,group,aspect)
        mul=[.23,.47,1,1,1.24][group]
        if k in ('floor','deck','deck2','deck3','guard') and group==2:mul*=1.95
        if k=='teal' and group==2:mul*=1.22
        if kind in ('roll','upright'):mul*=1.25
        if k=='stripe':mul*=1.2
        charts[key]=(mul,mul/2**aspect)
        yield ids,key,pts
def make(n):
    obs=parts(n);hero=n in gun;fac=.01 if hero else 1
    size=baseline[n]['size'];folder=dest/n;folder.mkdir(exist_ok=True,parents=True)
    charts={};payload=[];vs=[];fs=[];corners=[];mobile=[]
    if n.endswith('_Surface'):
        shutil.copyfile(old/n/('SM_'+n+'.fbx'),folder/('SM_'+n+'.fbx'))
    else:
        dg=bpy.context.evaluated_depsgraph_get()
        for o in obs:
            e=o.evaluated_get(dg);me=e.to_mesh()
            local=[v.co.copy() for v in me.vertices];idx=len(vs)
            vs.extend(o.matrix_world@p*fac for p in local)
            if o.get('slide'):mobile.extend(range(idx,len(vs)))
            for ids,key,uv in project(o,me,local,fac,charts,hero):
                if key[1]=='plane' and o['swatch'] in ('guard','teal','deck','deck2','deck3','slate'):
                    seed=round(o.location.x*301+o.location.y*719+o.location.z*859)
                    uv=[(1-x if seed&1 else x,1-y if seed&2 else y) for x,y in uv]
                fs.append([idx+i for i in ids]);corners.append((key,uv))
            e.to_mesh_clear()
        for o in obs:bpy.data.objects.remove(o,do_unlink=True)
        layout=pack(charts,size,hero)
        payload=[[*key,*rect] for key,rect in layout.items()]
        uv=[]
        for key,points in corners:
            x,y,dx,dy=layout[key]
            uv.extend([((x+min(1,max(0,u))*dx)/size,1-(y+(1-v)*dy)/size) for u,v in points])
        a=io.mesh(n,vs,fs,uv,39)
        if mobile:
            attr=a.data.color_attributes.new(name='SV_Slide',domain='POINT',type='BYTE_COLOR')
            a.data.color_attributes.active_color=attr
            moving=set(mobile)
            for i,point in enumerate(attr.data):point.color=(float(i in moving),0,0,1)
        bm=bmesh.new();bm.from_mesh(a.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),ngon_method='EAR_CLIP')
        bm.to_mesh(a.data);bm.free();a.data.update();bpy.context.view_layer.update()
        data=shape(a);print('MESH',n,data,'limit',budget(n),flush=True)
        assert data['tris']<=budget(n)
        assert all(p.area>1e-13 for p in a.data.polygons),n
        err=max(abs(a-b) for x,y in zip(data['bounds'],baseline[n]['bounds']) for a,b in zip(x,y))
        assert err<.001,(n,err,baseline[n]['bounds'])
        a.data.materials.append(bpy.data.materials.new('M_'+n))
        w.export(a)
    if 'mesh' not in args:
        subprocess.run(['python','-B',str(here/'match_maps.py'),n,str(size)],input=json.dumps(payload).encode(),check=True,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS,stdout=sys.stdout,stderr=sys.stderr)
if __name__=='__main__' and 'count' not in args:
    failed=[]
    for n in selected:
        try:make(n)
        except Exception:
            import traceback
            traceback.print_exc();failed.append(n)
    assert not failed,failed
