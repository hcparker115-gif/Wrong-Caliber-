"""Readback envelope and ramp analysis. Outward distance starts at the sill.
Use both the game path and a wheel-supported path on the documented driving planes."""
from haul_fit import *
import numpy as np, json
from math import sin,cos,radians,atan2
from match_common import load,old,bpy
def measure(reg,stage,folder):
    vertices={}
    for n in [*reg,*guns]:
        o=load(n,old) if n in guns else load(reg[n].name,stage)
        vertices[n]=np.array([tuple(o.matrix_world@v.co*100) for v in o.data.vertices])
        bpy.data.objects.remove(o,do_unlink=True)
    def cloud(n,x=0,s=1,ang=0):
        p,r=pose(reg,n,x,s,angle=ang)
        return vertices[n]@np.array(r).T+np.array(p)
    def bounds(a):return np.round([a.min(0),a.max(0),np.ptp(a,0)],3).tolist()
    info={}
    # Include every cab, motor, blade and every option together in the envelope.
    fixed=[n for n in [*reg,*guns] if n not in frames+shoes+guards]
    for i,f in enumerate(frames):
        body=np.vstack([cloud(n,ang=62 if n.startswith('Blade') else 0) for n in [f,*fixed]])
        guards_at_axles=[cloud('WheelShield',x,s) for x in axles[i] for s in (-1,1)] if 'WheelShield' in reg else []
        body=np.vstack([body]+guards_at_axles)
        tyres=np.vstack([cloud(n,x,s) for n in shoes for x in axles[i] for s in (-1,1)])
        allpoints=np.vstack([body,tyres])
        home=np.vstack([cloud(n) for n in [f,*fixed]]+[tyres]+guards_at_axles)
        info[f]={'work':bounds(home),'stowed':bounds(allpoints)}
        # Evaluate every exported vertex below 90 cm, plus overhead vertices.
        bottom=body[body[:,2]<90][:,(0,2)]
        roof=body[body[:,2]>160][:,(0,2)]
        assert home[:,0].min()>-260 and home[:,0].max()<340 and abs(home[:,1]).max()<290 and home[:,2].max()<285
        if i==0:
            for n in [f,*fixed]:
                v=cloud(n,ang=62 if n.startswith('Blade') else 0)
                worst=(1000,0,None)
                for j in range(201,476):
                    t=j/500;d=-70+510*(t-.4)/.6;z=92*(1-(t-.4)/.6)
                    p=radians((-9 if t<.55 else -17) if .42<t<.95 else 0)
                    x,_,y=v.T;clear=z+sin(p)*x+cos(p)*y-np.clip(92-92*(d+cos(p)*x-sin(p)*y)/260,0,92)
                    if clear.min()<worst[0]:worst=(clear.min(),t,v[clear.argmin()])
                if worst[0]<5:print('LOW',n,worst,flush=True)
        for run in (260,580):
            def floor(x):return np.clip(92-92*x/run,0,92)
            def probe(d,p,z):
                c,s=cos(p),sin(p)
                x,y=bottom.T
                clearance=z+s*x+c*y-floor(d+c*x-s*y)
                x,y=roof.T;station=d+c*x-s*y
                # Worst case underside in the whole first 440 cm beyond the sill.
                ceiling=np.where(station<=0,377,np.where(station<=440,345,10000))
                return (float(clearance.min()),float((ceiling-(z+s*x+c*y)).min()))
            rear,front=axles[i][-1],axles[i][0]
            # Rest on the highest of the intermediate axle supports too.
            def supported(d):
                pitch=0
                for k in range(5):
                    p0=floor(d+rear*cos(pitch));p1=floor(d+front*cos(pitch))
                    pitch=atan2(p1-p0,(front-rear)*cos(pitch))
                z=max(floor(d+x*cos(pitch))-x*sin(pitch) for x in axles[i])
                return probe(d,pitch,z)
            def old_path(t):
                out=180+run
                d=-340+270*t/.4 if t<.4 else -70+(out+70)*(t-.4)/.6
                z=92 if t<.4 else 92*(1-(t-.4)/.6)
                p=radians((-9 if t<.55 else -17) if .42<t<.95 else 0)
                return probe(d,p,z)
            for label,samples in [('supported',[supported(d) for d in range(-340,run+261,2)]),
                                  ('legacy',[old_path(t/500) for t in range(501)])]:
                info[f][str(run)+'_'+label]=np.round(np.min(samples,0),3).tolist()
        print('RAMP',f,info[f],flush=True)
    (folder/'ramp.json').write_text(json.dumps(info,indent=2))

