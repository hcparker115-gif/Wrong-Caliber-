"""Cross-module alignment checks in shipped Unreal centimetres, no engine dependency."""
from belt_spec import *
from industry_audit import intersects
from math import sin,cos,radians,pi
from PIL import Image
import json,sys
root=stage if '--stage' in sys.argv else art/'ExportCities'
total=[0]*5
for p in sets:
    path=root/(p+'.json')
    if '--stage' in sys.argv and not path.exists():continue
    obj=json.loads(path.read_text(encoding='utf8'))
    for name,m in obj.items():
        assert name.startswith(p+'_')
        assert m['tris']==sorted(set(m['tris']),reverse=True) and m['tris'][0]<=m['limit']
        assert (len(m['tris'])==3 if m['tris'][0]>5000 else len(m['tris'])==1)
        for lod in range(len(m['tris'])):
            f=root/name/('SM_'+name+(f'_LOD{lod}' if lod else '')+'.fbx')
            with f.open('rb') as fp:assert fp.read(18).startswith(b'Kaydara FBX Binary')
        for q in m['routes']:
            for b in m['boxes']:assert not intersects(b,q),(name,b,q)
    maps=list((root/(p+'_Trim')).glob('*.png'));assert len(maps)==5
    for f in maps:
        with Image.open(f) as im:assert im.size==(4096,4096);im.verify()
    row=[len(obj),sum(len(m['tris']) for m in obj.values()),sum(len(m['boxes']) for m in obj.values()),sum(len(m['routes']) for m in obj.values()),sum(len(m['tris'])==3 for m in obj.values())]
    print(p,*row)
    total=[x+y for x,y in zip(total,row)]
    def check(inst,c,d):
        for n,x,y,z,yaw in inst:
            for b in obj[p+'_'+n]['boxes']:
                u,v,w=b['center'];a=radians(yaw)
                q=dict(b,center=[x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a),z+w],yaw=yaw+b['yaw'])
                assert not intersects(q,dict(center=c,size=d)),(p,n,b,c)
    if p=='C4':
        check([('Airliner'+n,x,0,0,0) for x,n in [(-1200,'Tail'),(0,'Cabin'),(1200,'Nose')]],(0,0,249),(2734,92,210))
        check([('Hangar',0,0,0,0),('StoreClosed',0,1180,0,0)],(0,0,331),(3050,968,650))
        check([('Terminal',x,0,0,0) for x in [-1200,0,1200]],(0,0,251),(3600,699,488))
    if p=='C5':
        check([('Tunnel10',1715,0,0,0),('BlastEntrance',2365,0,0,0),('Bunker',0,0,0,0),('StoreClosed',0,444,0,0)]+[('Rack',x,y,0,0) for x in (-600,0,600) for y in (-791,791)],(650,0,197),(4200,377,388))
    if p=='C6':
        check([(n,x,y,0,0) for x in (-1600,0,1600) for n,y in [('TurbineHall',0),('Turbine',500)]]+[('HallEnd',x,0,0,0) for x in (-2400,2400)],(0,-590,220),(5090,529,430))
        check([(n,0,0,z,0) for n,z in [('Spillway',0),('Crest20',4000)]],(0,0,4195),(2000,635,381))
        for j in range(3):
            x=10000*sin(j*.2);y=10000*(cos(j*.2)-1);a=-j*.2
            q=(10000*sin(.1),10000*(cos(.1)-1))
            end=(x+q[0]*cos(a)-q[1]*sin(a),y+q[0]*sin(a)+q[1]*cos(a))
            assert abs(end[0]-10000*sin(j*.2+.1))<.001 and abs(end[1]-10000*(cos(j*.2+.1)-1))<.001
    if p=='OP':
        lo,hi=obj['OP_Vanes']['bounds']
        assert lo[0]+147>68 and max(abs(v) for r in (lo,hi) for v in r[1:])<255
print('totals',*total)
