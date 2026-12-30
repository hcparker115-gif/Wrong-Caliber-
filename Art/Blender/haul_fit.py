"""Assembly schedule and independent, socket-local articulation for proofs and checks."""
from mathutils import Vector as V,Matrix
from math import radians
def R(ax,a):return Matrix.Rotation(radians(a),3,ax)
frames=['Frame_Tube','Frame_Rail','Frame_Tandem']
axles=[[111,-124],[111,-144],[111,-99,-195]]
cabs=['Cab_Cage','Cab_Deck','Cab_Plate']
motors=['Motor_Open','Motor_Cassette','Motor_Heavy']
shoes=['Wheel_Balloon','Wheel_Road','Wheel_Block','Wheel_Rib','Track']
beds=['Bed_Tray','Bed_Cage','Bed_Hopper','Bed_Skip']
guards=['WheelShield']
guns=['Auto_Base','Auto_Yoke','Auto_762']
extras=['Winch','Bumper','LampBar','LampBar_Lens','RoofRack','CanRack','Skirts','Snorkel']
def pose(reg,n,axle=0,side=1,angle=0,travel=0,elevation=0):
    r=Matrix.Identity(3);p=V((94,0,203)) if n in guns else reg[n].origin.copy()
    if n in shoes+guards:
        p=V((axle,side*87,36))
        r=R('Z',180 if side<0 else 0)@R('Y',angle)
    if n.startswith(('Bed_','Blade_')) or n=='BedFort':r=R('Y',-angle)
    if n.startswith('Door'):r=R('Z',-angle if n.endswith('_L') else angle)
    if n.startswith('Motor'):p.y-=travel
    if n=='Steer':r=R('Y',28.81)@R('X',angle)
    if n in guns+['GunRing']:r=R('Z',angle)
    if n=='Auto_762':p.z+=30;r=r@R('Y',-elevation)
    return p,r
def layout(i,armour=False):
    f,c,e,w,b,l=[(0,0,0,0,0,0),(2,1,1,1,2,0),(1,2,2,2,3,1),(0,1,0,3,1,1),(2,0,2,4,3,0)][i]
    names=[frames[f],cabs[c],motors[e],beds[b],'Steer','GunRing',*guns]
    if c:names+=[cabs[c]+'_Glass']
    if i!=0:names+=['Door_L','Door_R','LampBar','LampBar_Lens','Bumper']
    if i in (1,2,3):names+=['Winch','RoofRack','Snorkel']
    if i in (2,4):names+=['Skirts']
    if i==3:names+=['CanRack']
    kind=('Split' if l else 'Shovel')
    names+=['Lift_'+kind,'Blade_'+kind]
    wheels=[shoes[w]]
    if armour and i==2:
        names+=['CabMantlet','BedFort']
        wheels+=guards
    return [(n,0,1) for n in names]+[(wheel,x,s) for wheel in wheels for x in axles[f] for s in (-1,1)]

