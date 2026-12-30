"""Shared Salvage manifest. All gameplay data is UE cm about the pitch pin."""
from math import sin,cos,tau
stock='Angle Spool SortGate ReturnBin ToolRoll HandJig DieHead PacketFlag'.split()
fixtures='BenchVise ReturnRack TestStand'.split()
groups=dict(Mount='Steady Brake Snap',Trip='Lever Cam Governor',Sight='Scope Twin Scanner',
            Feed='Stick Drum Box',Cool='Fins Loop Sink',End='Plain Brake Inductor')
options={k:[k+'_'+i for i in v.split()] for k,v in groups.items()}
titles=dict(A1='Survey',A2='Witness',B1='Cistern',B2='Water Works',C1='Handbill',C2='Print Run')
lengths={k:((40,48,56) if k[0]=='A' else (32,40,48) if k[0]=='B' else (36,) if k=='C1' else (38,)) for k in titles}
standard={k:v[len(v)//2] for k,v in lengths.items()}
ports={k:([(0,3),(0,-3)] if k=='C1' else [(4.4*sin(tau*i/5),4.4*cos(tau*i/5)) for i in range(5)] if k=='C2' else [(0,0)]) for k in titles}
tips={'End_Plain':4,'End_Brake':8,'End_Inductor':10}
sockets=dict(Frame=(0,0,0),Mount=(0,0,-30),Action=(0,0,-6),Trip=(-22,0,0),
             Sight=(6,0,6),Feed=(-17,7,0),Cool=(-17,-7,0),Barrel=(16,0,0))
models=stock+['Frame']+sum(options.values(),[])+['762_'+k+'_'+t for k in titles for t in ('Action','Barrel')]+fixtures
assert len(models)==len(set(models))==42
def kind(k):
    return k.split('_')[-1] if k.startswith('762_') else k.split('_')[0]
def cell(k):return k.split('_')[1]
def position(k):return sockets.get(kind(k),(0,0,0))
def items(c,fit):
    return ['Frame','762_'+c+'_Action','762_'+c+'_Barrel']+[a[n] for a,n in zip(options.values(),fit)]
# Same UV addresses for the three relief enamels. Reserve tile zero in two shop materials.
marks={'PacketFlag':'Queue','DieHead':'Punch','HandJig':'Signal'}
def palette(k):
    letter=k[4] if k.startswith('762_') else ''
    livery={'A':'olive16','B':'works16','C':'oxide16'}.get(letter,'works16')
    return [marks.get(k,'bands'),'iron','blued','silver','black','cream','yellow','copper',
            livery,'brass','badge16','red','bands' if k in marks else 'lens16','linen','peacock','name16']
# A second and third coat are selectable on PacketFlag without changing its UVs or geometry.
labels=dict(ReturnBin='RETURNS',ToolRoll='ISSUED',HandJig='RETURN EMPTIES',DieHead='16',SortGate='DIVERT',
    ReturnRack='AWAITING CLAIM',BenchVise='HOLD FAST',TestStand='PROOF ONLY',Frame='16',
    Feed_Stick='12',Feed_Drum='40',Feed_Box='24',Mount_Steady='HOLD',Mount_Brake='LOCK',Mount_Snap='FAST',
    Sight_Scope='LONG',Sight_Twin='NEAR',Sight_Scanner='TRACK')
builds={'A1':(0,0,0,0,0,0),'A2':(2,1,2,0,0,0),'B1':(0,0,0,2,1,1),
        'B2':(1,2,2,1,1,2),'C1':(2,1,1,2,2,1),'C2':(1,2,1,1,2,0)}
