"""Offline audit of Blender's binary 7.4 FBX exports. System Python, no engine/importer.
Cross-check actual face streams against the review inventory, and the centre intake
spline against the hand-off document including the Blender/Unreal Y conversion.
"""
import sys,re,zlib,struct,csv
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np
art=Path(__file__).resolve().parents[1]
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
    if '_Surface' in k:
        coords=uv.reshape((-1,2));indices=tri.reshape(-1)
        assert set(coords[:,1])=={0.,1.}
        assert np.all(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])[:,2]>0),k+' tread facing down'
        centers=[]
        for u in sorted(set(coords[:,0])):
            ids=np.unique(indices[coords[:,0]==u]);assert len(ids)==2
            edge=v[ids]
            width=.32 if 'Intake' in k else .394
            assert abs(np.linalg.norm(edge[0]-edge[1])-width)<.00001
            centers.append(edge.mean(axis=0))
        centers=np.array(centers)
        lens=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
        assert np.max(abs(lens-np.unique(coords[:,0])))<.00022,k
        if 'Intake' in k:
            assert np.max(abs(centers*np.array([100,-100,100])-path))<.006
        print(k,len(centers),'rows, U length',round(coords[:,0].max(),5))
    else:assert np.all((uv>=0)&(uv<=1))
    return len(tri)
import ast
from PIL import Image
doc=(art.parent/'Docs'/'HULL02-KIT.md').read_text(encoding='utf8')
rows={};limits={}
for log in sorted((art/'Renders').glob('BW2_*.log'),key=lambda f:f.stat().st_mtime):
    for line in log.read_text(errors='replace').splitlines():
        m=re.match(r'^(BW2_\w+) (\d+) / (\d+) ',line)
        if m:limits[m[1]]=int(m[3])
        m=re.match(r'^REIMPORT (BW2_\w+) (\d+) (\[.*\])',line)
        if m:
            k=m[1];lo,hi=ast.literal_eval(m[3]);n=int(m[2])
            bb=[round(i*100,4)+0. for i in [lo[0],-hi[1],lo[2],hi[0],-lo[1],hi[2]]]
            sizes=set()
            for key in ('BaseColor','Normal','Roughness','Metallic'):
                with Image.open(art/'Export'/k/('T_'+k+'_'+key+'.png')) as im:
                    assert im.width==im.height and im.width in (1024,2048)
                    sizes.add(im.width);im.verify()
            assert len(sizes)==1
            rows[k]=[log.name[4],k,n,limits[k],sizes.pop(),*bb,f'Art/Export/{k}/SM_{k}.fbx']
file=art/'Concepts'/'Breakwater20'/'Hull02-kit-inventory.csv'
with file.open('w',newline='') as f:
    w=csv.writer(f);w.writerow('Batch Mesh Triangles Budget Map_px MinX_cm MinY_cm MinZ_cm MaxX_cm MaxY_cm MaxZ_cm FBX'.split())
    w.writerows(sorted(rows.values()))
assert len(rows)==len(list((art/'Export').glob('BW2_*')))
if 'BW2_Intake_M_Surface' in rows:
    from bw2_points import points
    path=np.array(points)
    if 'Art F path' in doc:assert np.allclose(path,np.array([list(map(float,v.split(','))) for v in re.findall(r'\(([0-9.,]+)\)',doc.split('Art F path')[1].split('```')[1])]))
print('PASS',sum(check(row) for row in csv.DictReader(file.open())),'triangles across',len(rows),'binary FBXs')
