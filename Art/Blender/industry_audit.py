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
    else:
        hall=parts[p+'ServiceBay']
        for b in parts[p+'StoreOpen']['boxes']:
            if b['label']=='floor':continue
            r=dict(size=np.array(b['half'])*2,center=np.array(b['center'])+[-101,0,0])
            for ob in hall['boxes']:
                if ob['label']=='floor':continue
                if intersects(ob,r):bad.append(('room',b['label'],ob['label'],ob['center']))
    print(p,len(parts),'parts',sum(len(j['tris']) for j in parts.values()),'files',sum(len(j['boxes']) for j in parts.values()),'boxes',total,'probes',bad)
    assert not bad
if __name__=='__main__':
    for i in sys.argv[1:]:audit(int(i),stage if '--staged' in sys.argv else art/'ExportCities') if i.isdigit() else None

def assembled(root):
    def read(i):
        obj=json.loads((root/f'C{i}.json').read_text(encoding='utf8'))
        return {n[3:]:b for n,b in obj.items()}
    from math import cos,sin,radians
    def sweep(parts,assembly,center,size):
        lane=dict(center=center,size=size)
        for n,x,y,angle in assembly:
            c,s=cos(radians(angle)),sin(radians(angle))
            for b in parts[n]['boxes']:
                dx,dy,z=b['center']
                placed=dict(b,center=[x+c*dx-s*dy,y+s*dx+c*dy,z],yaw=b['yaw']+angle)
                assert not intersects(placed,lane),(n,b)
    rail,port,mall=[read(i) for i in [1,2,3]]
    for lane,kit in [('EngineShed',rail),('Warehouse',port)]:
        for door in ['StoreOpen','StoreClosed']:
            sweep(kit,[(lane,0,0,0),(door,0,440,0)],(0,0,200),(2700,406,392))
    sweep(rail,[('Underpass10',x,0,0) for x in (-1000,0,1000)]+[('Portal',x,0,0) for x in (-1567.5,1567.5)],(0,0,214),(3600,476,423))
    sweep(port,[('Freighter'+k,(j-1)*2400,0,0) for j,k in enumerate(['Stern','Mid','Bow'])],(0,0,228),(555,2400,450))
    corridor=[('Entrance',2000,0,0),('Entrance',-2000,0,180)]
    for j in (-1,0,1):
        corridor.extend([('Atrium',1200*j,0,0),('Shop'+'ABC'[1+j],1200*j,1400,-90),('ServiceBay',1200*j,-1400,90),('StoreClosed',1200*j,-1501,90)])
    sweep(mall,corridor,(0,0,198),(5000,490,392))
    for z,h in [(180,360),(585,368)]:sweep(mall,[('ParkingDeck',x,0,0) for x in (-1200,0,1200)],(0,0,z),(4000,576,h))
    print('Assembly proxy checks passed')
if __name__=='__main__' and 'assembled' in sys.argv:assembled(stage if '--staged' in sys.argv else art/'ExportCities')
