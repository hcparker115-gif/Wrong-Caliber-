"""Conservative station occupancy and firing lanes, driven from imported ship triangles."""
import math,itertools
import numpy as np
from mathutils import Vector as V
from sv16_spec import *
def sites(parts,prism,rot,separate):
    rail=parts['BW3_Rails']
    # Union of moving groups over arbitrary pitch within 20 and yaw within the local cap.
    # Rotation never adds more than r*sin(theta) to height or lateral reach.
    def hull(upper):
        alpha=math.radians(28 if upper else 44)
        half=max(33,math.hypot(33,17)*math.sin(alpha)+21,math.hypot(82,8)*math.sin(alpha)+8)
        return prism('occupied',(-half,-45,185-37),(half,84,232))
    for upper in (False,True):
        g=hull(upper)
        assert g.hi[0]*2+.5 < (137.5 if upper else 440)
        print('SIDE REACH',upper,g.hi[0],flush=True)
    for k in options['Mount']:
        m=parts[k]
        assert np.hypot(*m.v[:,:2].T).max()<33
        assert parts['BW_Station'].hi[2]<=155.001 and m.lo[2]>-.001
    # The bottom of the barrel sweep is 185-82*sin(20)-8 > 148.
    assert 185-82*math.sin(math.radians(20))-8>148
    assert rail.hi[2]<420+147.5
    assert 185-33*math.sin(math.radians(20))-10>155.5
    shots=0;blocked={};rejected={}
    rays=[]
    for a in range(-44,45):
        for pitch in range(-20,21):
            R=rot('Y',-pitch)@rot('Z',90+a)
            for start,dz in ((52,0),(56,-4.4),(54,-3)):
                rays.append((abs(a),dz,V(np.array((start,0,dz))@R),V(R[0])))
    for s in (-1,1):
        for cx in (-1350,-450,450,1350):
            side=rail.move((-s*cx,-1500,-420),0) if s==1 else rail.move((-s*cx,-1500,-420),180)
            gallery=parts['UP_Gallery']
            hardware=[parts['UP_Gallery_Rail'],parts['UP_Trough'],side]
            for end in (-450,450):hardware.append(parts['UP_Gallery_End'].move((end,0,0)))
            for j,t in enumerate(['Top','Mid','Low']):
                for dz in (0,-102*j):hardware.append(parts['UP_Ladder_'+t].move((0,-18,dz),90))
            for x in (-200,200):hardware.append(parts['UP_Lift'].move((x,-200,0)))
            for upper in (True,False):
                seats=(-337.5,-200,200,337.5) if upper else (-220,220)
                for y in ((25,) if upper else (15,20,25,35)):
                    prev=None
                    for x in seats:
                        z=331 if upper else 0
                        post=parts['BW_Station'].move((x,y,z),90)
                        gun=hull(upper).move((x,y,z))
                        for b in hardware:
                            if post.tree.overlap(b.tree):
                                assert not upper and b.k=='BW3_Rails',('post',s,cx,x,y,z,b.k)
                                rejected[y]=rejected.get(y,0)+1
                                print('UNSUITABLE LEGACY FOOT',s,cx,x,y,flush=True)
                            separate(gun,b)
                        separate(gun,gallery)
                        # Proxy for a standing player on the marked 90 cm walk or in the 48 cm strip upstairs.
                        walk=prism('walk',(-450,-83,331),(450,-35,521)) if upper else prism('walk',(-450,-145,0),(450,-55,190))
                        separate(post,walk);separate(gun,walk)
                        if upper:
                            for _,j in post.tree.overlap(gallery.tree):
                                assert gallery.v[gallery.f[j],2].max()<331.001
                        else:assert not post.tree.overlap(gallery.tree)
                        if prev:
                            separate(post,prev[0]);separate(gun,prev[1])
                        prev=(post,gun)
                        # Worst depressed C2 port and central single, from real muzzle X positions.
                        # A blocked ray clips firing permissions only. No geometry is omitted.
                        if not upper:
                            pin=V((x,y,z+185))
                            for a,dz,delta,direction in rays:
                                q=side.tree.ray_cast(pin+delta,direction,160)[0]
                                shots+=1
                                if q:
                                    key=(y,dz)
                                    blocked[key]=min(blocked.get(key,90),a)
    print('POST CONFLICT COUNTS',rejected,flush=True)
    assert 15 not in rejected and 20 not in rejected
    # At any roll angle the port offset in the plane orthogonal to the ray
    # has radius <=4.4. Project its worst contribution to height at the rail plane.
    for degrees,r in ((31,4.4),(41,0)):
        a=math.radians(degrees);p=math.radians(20)
        slope=math.tan(p)/math.cos(a)
        margin=185-(max(abs(rail.lo[1]),abs(rail.hi[1]))-1520)*slope-r*math.hypot(1,slope)-(rail.hi[2]-420)
        assert margin>.5,margin
        print('PASS continuous yaw',degrees,'minimum free ray height',margin,flush=True)
    print('PASS seats and hardware, rays',shots,'first blocked absolute yaw by (y,dz)',blocked,flush=True)
    # The parked Works arm and the display, set level at the centre of the real square.
    deck=parts['WK_Assembly'];arm=parts['WK_Assembly_Arm'].move((-79,-94,260),10)
    fore=parts['WK_Assembly_Fore'].move(np.array((-79,-94,260))+np.array((126,0,0))@rot('Z',10),10)
    for i in range(-60,61,5):
        for j in range(-60,61,5):
            p=deck.tree.ray_cast((i,j,230),(0,0,-1),136)[0]
            assert p and abs(p.z-95)<.01
    for b in (arm,fore,deck):
        separate(prism('bench',(-33,-23,95.6),(82,23,143)),b)
    for s in (-1,1):
        for k in ('BW_Belt100','BW_Belt100_Surface'):
            belt=parts[k].move((114*s,0,0))
            assert not belt.tree.overlap(parts['HandJig'].tree) or all(abs(belt.v[belt.f[j],0]).min()>63.999 for j,_ in belt.tree.overlap(parts['HandJig'].tree))
            for yaw in (0,90,180,270):
                p=np.array((109,0,0))@rot('Z',yaw)
                separate(parts[k].move(p,yaw),parts['ReturnBin'])
    for k in ('Angle','Spool','PacketFlag'):
        for x in range(-64,65):
            body=parts[k].move((x,0,44.1))
            assert not body.tree.overlap(parts['HandJig'].tree)
            separate(body,parts['DieHead'].move((0,0,89.5)))
    print('PASS Works, die up, belt ports, four bin approaches',flush=True)
    return str(blocked)
