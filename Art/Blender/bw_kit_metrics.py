"""Offline audit of Blender's binary 7.4 FBX exports. System Python, no engine/importer.
Cross-check actual face streams against the review inventory, and the two intake
splines against the hand-off document including the Blender/Unreal Y conversion.
"""
import sys,re,zlib,struct,csv
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
art=Path(__file__).resolve().parents[1]
doc=(art.parent/'Docs'/'BREAKWATER-KIT.md').read_text(encoding='utf-8-sig')
path=np.array([list(map(float,v.split(','))) for v in re.findall(r'\(([0-9.,]+)\)',doc.split('Right tread centreline below')[1].split('```')[1])])
def arrays(src):
    data=src.read_bytes()
    assert struct.unpack_from('<I',data,23)[0]==7400
    res={}
    def visit(pos,end):
        while pos+13<=end:
            stop,num,plen,ln=struct.unpack_from('<IIIB',data,pos)
            if not stop:break
            key=data[pos+13:pos+13+ln].decode('ascii');off=pos+13+ln
            if key in ('Vertices','PolygonVertexIndex','UV','UVIndex','Normals','Tangents') and num==1:
                kind=data[off:off+1];n,codec,length=struct.unpack_from('<III',data,off+1)
                blob=data[off+13:off+13+length]
                res[key]=np.frombuffer(zlib.decompress(blob) if codec else blob, {b'd':'<f8',b'i':'<i4',b'f':'<f4'}[kind])
                assert res[key].size==n and np.isfinite(res[key]).all()
            if off+plen<stop:visit(off+plen,stop)
            pos=stop
    visit(27,len(data));return res
def check(row):
    k=row['Mesh'];d=arrays(art.parent/row['FBX'])
    v=d['Vertices'].reshape((-1,3));tri=d['PolygonVertexIndex'].copy().reshape((-1,3))
    assert len(tri)==int(row['Triangles'])<=int(row['Budget']) and np.all(tri[:,2]<0)
    tri[:,2]=-1-tri[:,2]
    assert 0<=tri.min() and tri.max()<len(v)
    ue=v*np.array([100,-100,100])
    for fn,prefix in [(np.min,'Min'),(np.max,'Max')]:
        assert np.allclose(fn(ue,axis=0),[float(row[prefix+axis+'_cm']) for axis in 'XYZ'],atol=.002),k
    pts=v[tri];uv=d['UV'].reshape((-1,2))[d['UVIndex']].reshape((-1,3,2))
    assert len(uv)==len(tri)
    lengths=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)
    assert (lengths>0).all(),(k,'zero-area triangles',np.sum(lengths==0))
    if k.endswith('_Surface'):
        coords=uv.reshape((-1,2));indices=tri.reshape(-1)
        assert set(coords[:,1])=={0.,1.}
        assert np.all(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])[:,2]>0),k+' tread facing down'
        centers=[]
        for u in sorted(set(coords[:,0])):
            ids=np.unique(indices[coords[:,0]==u]);assert len(ids)==2
            edge=v[ids]
            width=.72 if 'Intake' in k else .56 if 'Edge' in k else .7
            assert abs(np.linalg.norm(edge[0]-edge[1])-width)<.00001
            centers.append(edge.mean(axis=0))
        centers=np.array(centers)
        lens=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
        assert np.max(abs(lens-np.unique(coords[:,0])))<.00015,k
        if 'Intake' in k:
            assert np.max(abs(centers*np.array([100,-100 if '_R_' in k else 100,100])-path))<.006
        print(k,len(centers),'rows, U length',round(coords[:,0].max(),5))
    else:assert np.all((uv>=0)&(uv<=1))
    return len(tri)
rows=list(csv.DictReader((art/'Concepts'/'Breakwater20'/'BW-kit-inventory.csv').open()))
assert len(rows)==55
print('Verified',sum(map(check,rows)),'triangles in',len(rows),'binary FBXs')
