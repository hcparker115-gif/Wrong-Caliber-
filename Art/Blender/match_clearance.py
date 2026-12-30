"""Additional coverage checks, system Python. Sample 10 mm cell centres on the original deck and guard runs."""
import sys,json
sys.dont_write_bytecode=True
import numpy as np
from bw_kit_metrics import arrays,art
def tris(root,name):
    a=arrays(art/root/name/('SM_'+name+'.fbx'))
    ids=a['PolygonVertexIndex'].copy().reshape(-1,3)
    ids[:,2]=-1-ids[:,2]
    return a['Vertices'].reshape(-1,3)[ids]*100
def height(root,n,x0,y0,width,depth,z):
    h=np.full((depth,width),-1000,dtype='f')
    faces=tris(root,n)
    for f in faces[faces[:,:,2].max(1)>=z]:
        a,b,c=f-[x0+.5,y0+.5,0]
        t=b-a;u=c-a
        det=t[0]*u[1]-t[1]*u[0]
        if det<=1.e-7:continue
        x,y,_=np.maximum(0,np.ceil(np.minimum(np.minimum(a,b),c))).astype(int)
        x1,y1,_=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)+1
        x1=min(x1,width);y1=min(y1,depth)
        if x>=x1 or y>=y1:continue
        px=np.arange(x,x1)-a[0];py=np.arange(y,y1)[:,None]-a[1]
        s=(px*u[1]-py*u[0])/det;q=(py*t[0]-px*t[1])/det
        mask=(s>=-1e-7)&(q>=-1e-7)&(s+q<=1.0000001)
        target=h[y:y1,x:x1]
        np.maximum(target,a[2]+s*t[2]+q*u[2],out=target,where=mask)
    return h
report={}
for name,params in [('BW_Hull',(-1200,-800,2400,1600,416)),('BW_Tub',(-160,-160,320,320,112)),('BW_Station',(-49,-49,98,98,154))]:
    a,b=[height(root,name,*params) for root in ('Export','ExportMatch')]
    z=params[-1];both=(a>=z)&(b>=z)
    report[name]=dict(commonSamples=int(both.sum()),within1cmPct=round(float((abs(a[both]-b[both])<=1).mean()*100),4),
         lost=int(((a>=z)&(b<z)).sum()),gained=int(((b>=z)&(a<z)).sum()))
    if name!='BW_Hull':
        assert np.array_equal(a>=z,b>=z),(name,report[name])
    if name=='BW_Hull':
        # The change from 12 to 3 mm edge breaks closes tiny voids at four-way plate corners.
        import cv2
        assert not ((a>=z)&(b<z)).any()
        extra=((b>=z)&(a<z)).astype('uint8')
        _,_,stats,_=cv2.connectedComponentsWithStats(extra)
        report[name]['largestFilledPatchCm2']=int(stats[1:,4].max(initial=0))
        assert report[name]['largestFilledPatchCm2']<=4
        assert not extra[747:853,107:213].any()
        assert abs(a[both]-b[both]).max()<=3
def spans(root):
    f=tris(root,'BW_Rails_1')
    # Intersect the top rail/shield, remove the perpendicular returns and measure intentional openings.
    rows=[]
    for axis,offset in ((0,-788.4),(0,788.4),(1,-1189),(1,1189)):
        side=f[np.abs(f[:,:,1-axis]-offset).max(1)<14]
        runs=sorted((t[:,axis].min(),t[:,axis].max()) for t in side if t[:,2].max()>528 and np.ptp(t[:,axis])>15)
        spans=[]
        for lo,hi in runs:
            if not spans or lo>spans[-1][1]+.01:spans.append([lo,hi])
            else:spans[-1][1]=max(hi,spans[-1][1])
        rows.append(np.round(spans,2).tolist())
    return rows
a,b=[spans(root) for root in ('Export','ExportMatch')]
assert a==b,(a,b)
report['BW_Rails_1']=dict(runExtentsCm=b)
print(report)
(art/'Concepts/MatchGuns/clearance.json').write_text(json.dumps(report,indent=2))
