"""Checks in UE coordinates against the published simple boxes. No editor dependency."""
from industry_spec import *
import json,sys,numpy as np
def projected(b):
    a,y=np.radians([b['pitch'],b['yaw']]);u,v=np.cos(a),np.sin(a);c,s=np.cos(y),np.sin(y)
    return np.array([[u*c,u*s,v],[-s,c,0],[-v*c,-v*s,u]])
def intersects(b,r):
    M=projected(b);xyz=np.eye(3);delta=np.array(b['center'])-r['center']
    for v in [*M,*xyz,*[np.cross(a,c) for a in M for c in xyz]]:
        if np.linalg.norm(v)<.00001:continue
        if abs(delta@v)>=np.abs(M@v)@b['half']+np.abs(v)@r['size']*.5-.012:return False
    return True
def audit(city,root):
    p=f'C{city}_';parts=json.loads((root/(p[:-1]+'.json')).read_text(encoding='utf8'))
    bad=[];total=0
    for n,j in parts.items():
        assert len(list((root/n).glob('*.fbx')))==len(j['tris'])
        assert len(j['tris'])==(3 if j['tris'][0]>5000 else 1)
        assert j['tris'][0]<=j['limit']
        for b in j['boxes']:assert min(b['half'])>0 and abs(b['height']-2*b['half'][2])<.004
        for r in j['routes']:
            total+=1
            for b in j['boxes']:
                if intersects(b,r):bad.append((n,r['name'],b['label'],b['center']))
    if city<3:
        room=parts[p+'StoreOpen']
        hall=parts[p+('EngineShed' if city==1 else 'Warehouse')]
        for b in room['boxes']:
            if b['label']=='floor':continue
            r=dict(size=np.array(b['half'])*2,center=np.array(b['center'])+[0,440,0])
            for ob in hall['boxes']:
                if ob['label']=='floor':continue
                if intersects(ob,r):bad.append(('room',b['label'],ob['label'],ob['center']))
    print(p,len(parts),'parts',sum(len(j['tris']) for j in parts.values()),'files',sum(len(j['boxes']) for j in parts.values()),'boxes',total,'probes',bad)
    assert not bad
if __name__=='__main__':
    for i in sys.argv[1:]:audit(int(i),stage if '--staged' in sys.argv else art/'ExportCities') if i.isdigit() else None
