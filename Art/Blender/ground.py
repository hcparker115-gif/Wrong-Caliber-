"""Blender -b -P ground.py -- [names] [--final]. U runs along a duct, V wraps around it."""
import os,sys,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
names={'Ground_Yard':4,'Ground_Field':4,'Metal_Painted':2,'Hose':1}
selected=[k for k in names if k in sys.argv] or names
if '--raster' not in sys.argv:
    from scenery_io import *
    if '--cached' not in sys.argv: subprocess.run(['python.exe',__file__,'--raster',*selected],check=True)
    for k in selected: plane_proof(k,names[k])
else:
    from scenery_maps import *
    import random
    N=2048; y,x=np.indices((N,N),dtype=np.float32); tau=math.tau
    def dist(x,p): return np.abs((x+p/2)%p-p/2)
    def smooth(x):
        t=clip(x); return t*t*(3-2*t)
    def color(c,a):return np.array(c,np.float32)*a[:,:,None]
    def paint(name,c,r,m,h):
        save(name,dict(BaseColor=c,Roughness=r+0*x,Metallic=m+0*x,Normal=normal(h)),True)
    def paths(segments,width,count):
        a=np.zeros_like(x)
        for j in range(count):
            xx,yy=rnd.randrange(N),rnd.randrange(N); ang=rnd.random()*tau
            pts=[(xx,yy)]
            for i in range(segments):
                ang+=rnd.uniform(-.48,.48)
                length=rnd.uniform(6,39)
                xx+=math.cos(ang)*length; yy+=math.sin(ang)*length; pts.append((round(xx),round(yy)))
            strength=rnd.uniform(.42,1)
            for sx in [-N,0,N]:
                for sy in [-N,0,N]:
                    cv2.polylines(a,[np.array(pts,np.int32)+(sx,sy)],False,strength,width)
        return a
    def yard():
        # Worn saw cuts, branching fractures, exposed aggregate and spills
        j=np.minimum(dist(x-334,1024),dist(y-620,1024))
        a=np.zeros_like(x)
        def crack(u,v,angle,steps,width):
            for i in range(steps):
                angle+=rnd.uniform(-.55,.55);l=rnd.uniform(4,25)
                xx,yy=u+l*math.cos(angle),v+l*math.sin(angle)
                for sx in (-N,0,N):
                    for sy in (-N,0,N):
                        cv2.line(a,(round(u)+sx,round(v)+sy),(round(xx)+sx,round(yy)+sy),1.,max(1,round(width*i/steps)))
                if width>=2 and rnd.random()<.09: crack(u,v,angle+rnd.choice([-1,1]),rnd.randrange(4,17),width-1)
                u,v=xx,yy
        for i in range(17):crack(rnd.randrange(N),rnd.randrange(N),rnd.random()*tau,rnd.randrange(13,75),rnd.randrange(1,5))
        seam=clip((3-j+fine*.8)/1.5)
        cr=np.maximum(blur(a,.91),seam)
        edge=clip(blur(cr,5)*2.4+fine*.22+grit*.09-.28)
        pit=clip((fine+.47*grit-2.07)*1.65)
        stain=.65*fractal(N,9)+.46*fractal(N,22)+.15*fine
        wet=smooth((stain-1.28)*2.1); oil=smooth((stain-.64)*1.1)
        rub=clip((noise(N,75,3)-.5)*.85)*smooth(big+.4)
        c=color((121,116,107),1+big*.064+mid*.077+fine*.065+grit*.054-.18*edge-.53*pit-.11*rub)
        c=mix(c,(64,48,31),oil*.49); c=mix(c,(38,34,32),wet*.59)
        c=mix(c,(32,26,20),cr*.94)
        h=big*1.6+mid*.63+fine*.17+grit*.12-pit*.56-cr*2.6-edge*.74
        paint('Ground_Yard',c,211+mid*9-52*oil-wet*104+cr*19,0,h*(1-.68*wet))
    def field():
        a=np.zeros_like(x)
        for i in range(10):
            cx=int(1080+math.sin(i*1.5)*87+44*i);cy=(i*250+73)%N
            ang=rnd.uniform(-.37,.11)
            u,v=np.mgrid[-101:102,-101:102].astype(np.float32)
            X=v*math.cos(ang)-u*math.sin(ang); Y=u*math.cos(ang)+v*math.sin(ang)
            foot=clip((1-(X/31)**2-((Y+26)/53)**2)*7)+clip((1-(X/26)**4-((Y-48)/26)**4)*5)
            tread=clip((dist(Y+.48*abs(X),17)-3)*.96)*clip((abs(X)-2)*.6)
            ix=(cx+v.astype(int))%N;iy=(cy+u.astype(int))%N
            a[iy,ix]=np.maximum(a[iy,ix],foot*(.34+.66*tread))
        feet=blur(a,1.25)
        U=x+37*np.sin(tau*y/N)+mid*1.24
        off=(U-435+N/2)%N-N/2
        rut=clip((89-abs(off))*.047)
        tread=clip((12-dist(y+.52*np.abs(off)+np.sign(off)*20,64))/3)*rut
        tread*=1-.72*clip((7-abs(off))*.4)
        ridge=clip(1-abs(abs(off)-94)/22)
        peb=clip((fine+.28*grit-1.42)*1.5)
        h=big*6+mid*2.2+fine*.52+grit*.2+peb*1.6-rut*5-tread*6.8+ridge*3.3-feet*8.4
        pool=smooth((-h-9)*.28); clod=smooth((mid+.6*fine-.14)*1.2)
        grass=paths(2,2,530)*smooth(big+.35)
        c=color((74,57,42),1+big*.13+mid*.108+grit*.085+clod*.17+peb*.14-.34*tread-.59*feet-.11*rut)
        c=mix(c,(52,43,32),pool*.47); c=mix(c,(161,137,89),grass)
        paint('Ground_Field',c,174-109*pool+grit*8-rut*24-feet*37+grass*37,0,blur(np.maximum(h,-13)+.14*grit+grass*1.3,.52))
    def painted():
        j=np.minimum(dist(x-285,1024),dist(y-97,1024))
        seam=clip(4-j+.45*grit)
        edge=clip(1-j/25)
        d=dist(x-325,512)**2+dist(y-136,512)**2
        bolt=smooth((114-d)/35); ring=smooth((177-d)/40)
        sc=paths(5,2,390)*clip(.5+big)
        rust=mid*.64+fine*.62+edge*1.68+grit*.31
        chip=clip((rust-2.15)*3.2); halo=clip((rust-1.69)*1.7)
        run=clip(noise(N,213,6)-.35)*clip(.5+big)
        c=color((102,104,104),1+big*.074+mid*.062+grit*.038-run*.18)
        c=mix(c,(95,57,34),halo*.79);c=mix(c,(67,63,57),chip)
        c=mix(c,(43,38,31),np.maximum(seam,ring)*.88)
        c=mix(c,(165,159,144),np.maximum(bolt,sc)*.88)
        paint('Metal_Painted',c,140+mid*13+halo*46-chip*40-sc*38,clip(chip+sc+bolt)*230,grit*.085+mid*.28-halo*.56-sc*.64-seam*3-ring*.85+bolt*3)
    def hose():
        u=x+.85*mid; f=np.cos(u*tau/64)
        d=dist(x-218,1024)
        strap=smooth((57-d)*.62);rim=smooth((4-abs(d-47))*.6)
        h=(f*6+.8*np.cos(u*tau/32))*(1-strap)+strap*8+rim*1.8+grit*.16+fine*.22
        c=color((44,42,39),1+big*.14+mid*.066+grit*.066+.28*f)
        c=mix(c,color((135,133,121),1+.11*mid+.096*grit+.29*rim),strap)
        grime=clip((fine*.5+big*.6+mid*.7-1.1)*.8)
        c=mix(c,(73,46,28),grime*.78)
        catch=clip((36-dist(x-218,1024))*.6)*clip((77-dist(y-910,2048))*.6)
        slot=smooth((5-dist(y-910,2048))*.71)*catch
        stud=clip((163-dist(x-218,1024)**2-dist(y-951,2048)**2)*.032)
        h+=catch*6-slot*3+stud*3.5
        c=mix(c,(95,90,81),catch*.82); c=mix(c,(37,34,31),slot); c=mix(c,(181,172,151),stud)
        paint('Hose',c,192+grit*11-strap*76+grime*52,strap*221*(1-.9*grime),h)
    for k in selected:
        seed=222+list(names).index(k); setseed(seed); rnd=random.Random(seed)
        big=fractal(N,5);mid=fractal(N,39);fine=fractal(N,306);grit=noise(N,N)
        [yard,field,painted,hose][list(names).index(k)]()



