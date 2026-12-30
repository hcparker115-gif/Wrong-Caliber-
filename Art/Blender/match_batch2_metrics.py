"""Offline production-FBX and PNG audit. System Python. Run after publishing batch 2."""
import sys,json,csv,math,os,ctypes
sys.dont_write_bytecode=True
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
if sys.platform=='win32':
    kernel=ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype=ctypes.c_void_p
    kernel.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_uint32]
    assert kernel.SetPriorityClass(kernel.GetCurrentProcess(),0x40)
import numpy as np,cv2
cv2.setNumThreads(1)
from bw_kit_metrics import arrays,art
from PIL import Image
out=art/'Concepts/MatchGuns'
base=json.loads((out/'batch2_baseline.json').read_text())
def check(n):
    folder=art/'ExportMatch'/n;ref=base[n]
    src=art/'Export'/n/f'SM_{n}.fbx';file=folder/src.name
    if not file.exists():return
    same=file.read_bytes()==src.read_bytes()
    assert same==(n in ('BW_Dock_Lever','BW_Crate_Lid','BW_Feed_Window')),n
    d=arrays(file);v=d['Vertices'].reshape(-1,3);tri=d['PolygonVertexIndex'].copy().reshape(-1,3)
    tri[:,2]=-1-tri[:,2];uv=d['UV'].reshape(-1,2)[d['UVIndex']].reshape(-1,3,2)
    assert len(tri)<=ref['tris']*1.5 and uv.min()>=0 and uv.max()<=1
    assert np.isfinite(uv).all() and np.isfinite(v).all()
    delta=np.abs(np.array([v.min(0),v.max(0)])*100-ref['bounds']).max()
    assert delta<.001,(n,delta)
    pts=v[tri];norm=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    area=np.linalg.norm(norm,axis=1)*.5
    a,b=(uv[:,1]-uv[:,0]),(uv[:,2]-uv[:,0]);uvarea=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5
    assert (area>1e-13).all() and (uvarea>1.e-15).all(),n
    _,idx=np.unique(v.round(6),axis=0,return_inverse=True)
    duplicates=len(tri)-len(np.unique(np.sort(idx.reshape(-1)[tri],axis=1),axis=0))
    assert not duplicates,(n,duplicates)
    tags=['BaseColor','Roughness','Metallic','Normal']
    courier=n.startswith('Courier')
    if not courier:tags+=['Paint']
    assert {p.name for p in folder.iterdir()}=={file.name,*[f'T_{n}_{key}.png' for key in tags]}
    s=None
    for tag in tags:
        path=folder/f'T_{n}_{tag}.png'
        with Image.open(path) as im:
            if not s:s=im.width
            assert im.size==(s,s) and s in (1024,2048,4096) and (s!=4096 or n.endswith('_Hull'))
            assert im.mode==('L' if tag in ('Roughness','Metallic') else 'RGB'),(n,tag,im.mode)
            if tag=='Paint':assert not im.info
            im.verify()
    channels='none';face=''
    if not courier:
        mask=cv2.imread(str(path),-1)[:,:,::-1];assert mask.dtype==np.uint8
        active=[]
        for off in range(0,s,128):
            m=mask[off:off+128];summed=m.sum(2,dtype=np.uint16)
            assert not (summed>255).any() and not ((m>0).sum(2)>1).any()
            active.append(m.max((0,1)))
        channels=''.join(c for c,v in zip('RGB',np.max(active,axis=0)) if v>0) or 'zero'
        metal=cv2.imread(str(folder/f'T_{n}_Metallic.png'),-1)
        assert not ((mask.max(2)==255)&(metal>36)).any(),n
        if n.endswith('Hull') or 'Flank' in n:
            cen=pts.mean(1);outer={'BW_Hull':7.97,'BW2_Hull':9.97,'BW3_Hull':15.96}.get(n,15.61)
            use=(np.abs(cen[:,1])>outer)&(np.abs(norm[:,1])>area*1.95)&(area>.12)
            u,t=uv[use].mean(1).T;rgb=mask[((1-t)*s).astype(int),(u*s).astype(int)]
            fractions=np.average(rgb,axis=0,weights=area[use])/255
            face='/'.join(str(round(v*100,1)) for v in fractions)
            assert fractions[0]>fractions[2]>.02,(n,face)
    density=s*np.sqrt(uvarea/area);j=np.argsort(density)
    median=round(density[j[np.searchsorted(area[j].cumsum(),area.sum()*.5)]])
    row=dict(name=n,before=ref['tris'],after=len(tri),boundDeltaCM=round(delta,6),px=s,medianPxM=median,
             paint=channels,broadsideRGBPct=face,unchangedFBX=same,duplicateTriangles=duplicates)
    print(row,flush=True);return row
rows=[r for n in base if (r:=check(n))]
assert len(rows)==59,len(rows)
with (out/'batch2_inventory.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
print('PASS',len(rows),sum(r['before'] for r in rows),sum(r['after'] for r in rows))
