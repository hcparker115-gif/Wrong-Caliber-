"""Area-weighted samples of source and replacement FBXs, excluding empty UV space."""
from pathlib import Path
import sys,cv2,json,numpy as np
sys.dont_write_bytecode=True
from bw_kit_metrics import arrays
cv2.setNumThreads(2)
art=Path(__file__).resolve().parents[1];out=art/'Concepts/MatchGuns'
def read(n,root):
    folder=art/root/n;d=arrays(folder/f'SM_{n}.fbx')
    idx=d['PolygonVertexIndex'].copy()
    tri=idx.reshape(-1,3);tri[:,2]=-1-tri[:,2]
    v=d['Vertices'].reshape(-1,3)[tri];uv=d['UV'].reshape(-1,2)[d['UVIndex']].reshape(-1,3,2)
    area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)*.5
    p,q=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    uvarea=abs(p[:,0]*q[:,1]-p[:,1]*q[:,0])*.5
    if root=='ExportMatch':
        assert (area>0).all(),n
        assert (uvarea>1e-14).all(),(n,'collapsed UVs',sum(uvarea<=1e-14))
        _,index=np.unique((d['Vertices'].reshape(-1,3)*100).round(3),axis=0,return_inverse=True)
        faces=np.sort(index.reshape(-1)[tri],axis=1)
        assert len(np.unique(faces,axis=0))==len(faces),(n,'duplicate faces')
    rng=np.random.default_rng(1917);pick=rng.choice(len(v),40000,p=area/area.sum())
    vals=rng.dirichlet([1,1,1],len(pick))
    u,vv=(uv[pick]*vals[:,:,None]).sum(1).T
    def sample(key):
        im=cv2.imread(str(folder/f'T_{n}_{key}.png'),-1);s=len(im)
        a=im[np.clip(((1-vv)*s).astype(int),0,s-1),np.clip((u*s).astype(int),0,s-1)]
        return a,s
    color,s=sample('BaseColor');rgb=color[:,:3][:,::-1].astype('f')
    mx=rgb.max(1);sat=(mx-rgb.min(1))/np.maximum(mx,1)
    norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    z=v.mean(1)[:,2]
    front=(z>4.19)&(norm[:,2]>area*1.8) if n=='BW_Hull' else (z>1.155) if n=='BW_Tub' else (area>0)
    px=np.sqrt(uvarea[front]/area[front])*s
    j=np.argsort(px)
    mid=np.searchsorted(area[front][j].cumsum(),area[front].sum()*.5)
    return dict(deckOrTubTopMedian=round(float(px[j[mid]])) if n in ('BW_Hull','BW_Tub') else None,
       uvCollapsedPct=round(float(area[uvarea<1e-14].sum()/area.sum()*100),5),
       p10_50_90_px_m=np.percentile(np.sqrt(uvarea[pick]/area[pick])*s,[10,50,90]).round().astype(int).tolist(),
       median_sRGB=np.median(rgb,axis=0).astype(int).tolist(),median_HSV_S=round(float(np.median(sat)),3),
       roughness=round(float(np.median(sample('Roughness')[0])/255),3),metallic=round(float(np.median(sample('Metallic')[0])/255),3))
table={}
for name in json.loads((out/'baseline.json').read_text()):
    table[name]={}
    for root in ['Export','ExportMatch']:
        if (art/root/name).exists():
            table[name][root]=read(name,root)
            print(name,root,table[name][root],flush=True)
(out/'samples.json').write_text(json.dumps(table,indent=2))
