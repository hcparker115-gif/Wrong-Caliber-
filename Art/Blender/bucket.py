"""First-person 12-litre pail. Handle rotates about Y at (0,0,.222).
Its mesh is exported pivot-local. Rest pose leans 24 degrees toward -X.
Run -- --final for 4K pail and 2K bail with grip.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hopper import *
from math import exp,hypot
init()
from hopper import steel,dark,iron,oxide,rubber
galv=mat('Hot dipped','#a3a6a4',.45,.86,wear='#d9d8cd',wear_amt=.39,dirt='#493929',dirt_amt=.79,edge=.0022,streaks=.79,scale=5.7,brushed=.17,patina=.53,scratch=.55,var=.22,bump=.26)
rim=mat('Burnished zinc','#a9aaac',.32,.94,wear='#dedbd5',wear_amt=.53,dirt='#4c3320',dirt_amt=.55,scale=9,edge=.0012,brushed=.23,var=.18)
wire=mat('Cold drawn','#777875',.42,.94,wear='#c7c5bb',wear_amt=.49,dirt_amt=.72,edge=.0008,scale=7,patina=.52)
weather(galv,.586)
weather(rim,.556)
# Overlapping angular crystals in the hot-dip coating
nt=galv.node_tree;N=nt.nodes;L=nt.links
p=next(n for n in N if n.type=='BSDF_PRINCIPLED')
def spangle(sc,fac):
    cell=N.new('ShaderNodeTexVoronoi');cell.inputs['Scale'].default_value=sc;cell.distance='EUCLIDEAN'
    L.new(N.new('ShaderNodeTexCoord').outputs['Object'],cell.inputs[0])
    bw=N.new('ShaderNodeRGBToBW');L.new(cell.outputs['Color'],bw.inputs[0])
    q=N.new('ShaderNodeMixRGB');q.blend_type='OVERLAY';q.inputs[0].default_value=fac
    bc=N['BC'];L.new(bc.inputs[0].links[0].from_socket,q.inputs[1]);L.new(bw.outputs[0],q.inputs[2])
    L.new(q.outputs[0],bc.inputs[0]);L.new(q.outputs[0],p.inputs['Base Color'])
spangle(164,.38);spangle(449,.54)
NSEG=160
def radius(z):return .111+.149*z
def wall(a,z,r):
    dr=.00047*sin(5*a+z*9)+.00039*cos(9*a-z*13)+.00023*sin(18*a+z*22)
    for ang,h,depth,sx,sz,k in [(-.99,.135,.011,.046,.018,.57),(-1.126,.147,.006,.023,.011,-.38),(-1.98,.089,.007,.028,.043,-.55),(-.374,.204,.009,.037,.021,-.3),(.58,.114,.015,.055,.024,.43),(2.18,.144,.01,.022,.046,-.2),(3.03,.074,.008,.042,.032,.37)]:
        x=2*sin((a-ang)*.5)*r;y=z-h
        d=((x+k*y)/sx)**2+((y-k*x)/sz)**2
        dr+=depth*(.23*exp(-1.18*(d-1.42)**2)-exp(-1.99*d))
    dr+=.00029*sin(31*a+z*6)*exp(-((z-.263)/.012)**2)
    dr*=min(1,max(.08,z/.033))
    dr-=.006*exp(-((2*sin((a+.784)*.5)/.157)**2+((z-.258)/.035)**2))
    R=r+dr
    return (R*cos(a),R*sin(a),z+(.0021*sin(3*a+.7)-.0025*exp(-(2*sin((a+.723)/2)/.11)**2))*(z/.268)**3)
def ring(r,z):return [wall(2*pi*i/NSEG,z,r) for i in range(NSEG)]
# Continuous inside and outside skins, swaged ribs and locked bottom seam
levels=[.008+i*.004 for i in range(65)]
levels=sorted(set([round(t,6) for t in levels]+[round(z+j*.0011,6) for z in [.048,.184,.198] for j in range(-6,7)]))
def swage(z):
    return sum(.0029*exp(-((z-h)/.0034)**2) for h in [.048,.184,.198])
skin=[(radius(z)+swage(z),z) for z in levels]
wallmesh=shell([ring(r,z) for r,z in skin]+[ring(r-.00132,z) for r,z in reversed(skin)],galv,0)
# Offset rolled rim and bottom double seam
def bead(R,z,r,m,n):
    shell([ring(R+cos(i*2*pi/n)*r,z+sin(i*2*pi/n)*r) for i in range(n)],m,0)
bead(.152,.265,.00465,rim,18)
bead(.1511,.2595,.00103,wire,8)
shell([ring(r,z) for r,z in [(.109,.011),(.11,.0014),(.111,0),(.1133,0),(.1147,.0012),(.1147,.0086),(.1141,.011),(.113,.0118)]],rim,.00025)
lathe([(0,.006),(.079,.006),(.083,.0048),(.104,.0048),(.112,.006),(.112,.009),(.104,.009),(.082,.008),(.078,.0095),(0,.0095)],galv,128)
# Folded vertical lap seam follows both embosses and dents
a0=-.608
shell([[wall(a0+t,z,r+d) for t,d in [(-.027,-.00045),(.032,-.00044),(.032,.00125),(.022,.00165),(0,.00192),(-.024,.00171),(-.027,.0012)]] for r,z in skin],rim,0,False)
# Formed ears with rolled eye, pressed fasteners and a steel bush
for s in S:
    ear=poly([(-.021,.204),(-.021,.224),(-.011,.241),(.011,.241),(.021,.224),(.021,.204),(.014,.199),(-.014,.199)],.0043,wire,loc=(0,s*.143,.0003),bevel=.0018,seg=2)
    for v in ear.data.vertices:
        v.co.y+=s*(.00326+.15*(v.co.z-.222)-v.co.x*v.co.x/.29)
    for x in [-.012,.012]:
        C(.0041,.006,(x,s*.145,.209),rim,'Y',24,.0012)
        C(.0047,.003,(x,s*.139,.209),rim,'Y',16,.0006)
    C(.012,.012,(0,s*.151,.222),iron,'Y',32,.0015)
    C(.009,.007,(0,s*.158,.222),rim,'Y',32,.001)
    C(.0054,.012,(0,s*.163,.222),dark,'Y',24,.001)
for s in S:
    C(.0084,.0016,(0,s*.142,.222),rim,'Y',24,.0004)
    C(.0048,.0023,(0,s*.141,.222),wire,'Y',24,.0007)
# Scuffs from dragging on concrete and the wire striking the upper roll
rng=random.Random(627)
for i in range(215):
    a=rng.uniform(-pi,pi)
    z=rng.choice([.2616,.266,.268,.006,.002])+rng.uniform(-.00063,.00063)
    r=.152+sqrt(max(0,.00465**2-(z-.265)**2)) if z>.2 else .1147
    length=rng.uniform(.009,.143)
    w=rng.uniform(.00004,.00034)
    strip=[]
    for j in range(7):
        aa=a+length*j/6
        zz=z+.00031*sin(j*.5)
        rr=.152+sqrt(max(0,.00465**2-(zz-.265)**2)) if z>.2 else r
        strip.extend([wall(aa,zz+k*w*(.14+sin(pi*j/6)),rr+.00007) for k in [-1,1]])
    mesh(strip,[(j,j+1,j+3,j+2) for j in range(0,12,2)],rng.choice([wire,rim,oxide,steel]))
body=pack('Bucket')
# Bail ends curl around the pintles. Full-size sleeve slips over the straight grip.
pivot=(0,0,.222)
for s in S:
    pts=[(.009,s*.164,.217),(.003,s*.165,.212),(-.007,s*.164,.215),(-.009,s*.164,.224),(-.003,s*.164,.231),(0,s*.169,.254),(0,s*.163,.292),(0,s*.138,.333),(0,s*.098,.37),(0,s*.061,.391),(0,s*.042,.392)]
    pipe(pts,.00315,wire,16)
    C(.0073,.0016,(0,s*.1696,.222),rim,'Y',36,.0003)
    C(.0045,.002,(0,s*.1708,.222),iron,'Y',24,.0005)
C(.00315,.091,(0,0,.392),wire,'Y',24)
grip=mat('Bakelite','#382e24',.54,.07,wear='#73604b',wear_metal=.22,wear_amt=.64,scale=13,edge=.0009,patina=.42,brushed=.5)
lathe([(0,-.054),(.009,-.054),(.012,-.052),(.012,-.048),(.01,-.046),(.011,-.039),(.012,0),(.011,.039),(.01,.046),(.012,.048),(.012,.052),(.009,.054),(0,.054)],grip,48,'Y',(0,0,.392))
for s in S:
    C(.0075,.004,(0,s*.0555,.392),wire,'Y',32,.0004)
    for j in range(4):C(.01138-j*.00013,.0013,(0,s*(.031+j*.0035),.392),dark,'Y',28,.00035)
handle=pack('Bucket_Handle',pivot=pivot)
handle.data.transform(Matrix.Rotation(radians(-24),4,'Y'))
output([body,handle],'bucket',dict(yaw=-29,pitch=29,fill=.98),dict(yaw=-31,pitch=24,focus=(.059,-.104,.218),focus_radius=.111),['Bucket'],res=(1800,1380))
if final:
    render([body,handle],'bucket_baked_close.jpg',yaw=-31,pitch=24,focus=(.059,-.104,.218),focus_radius=.111,res=(1800,1380),samples=32)




# Render reviews (full view and detail)
# 1. Bracket penetrated shell, seam was hidden and lip looked pristine. Tapered ears, turned seam and weathered rim.
# 2. Round dent, clean handle and regular lip. Reshaped impacts, ribbed the sleeve and scuffed rolled edges.
# 3. Thin seam, tiny inner rivets and smooth top silhouette. Deepened lap, broadened fasteners and crimped the edge.
