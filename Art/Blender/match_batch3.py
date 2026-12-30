"""Batch 3. Keep production mount frames, rigid motion channels and envelope datums."""
import sys,os,struct,traceback,random,tempfile,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(__file__))
from match_common import *
gear="BW_Bogie BW_BigWheel BW_SmallWheel BW_Link BW_Plough_L BW_Plough_R BW2_SidePlough_L BW2_SidePlough_R BW3_SidePlough_L BW3_SidePlough_R BW3_Crawler BW3_Outrigger BW_Reverse_Lamp BW2_BlankingPlate BW2_Intake_M BW2_Scaffold BW2_Scaffold_L BW2_Pad BW3_Plot City_Trunk City_Stand".split()
weapons=['SV_762_'+k+'_'+p for k in 'A1 A2 B2 C1 C2'.split() for p in ['Action','Barrel']]+['SV_'+k for k in 'Mount_Brake Mount_Snap Trip_Cam Trip_Governor Sight_Twin Sight_Scanner Feed_Stick Feed_Drum Cool_Fins Cool_Sink End_Plain End_Inductor Sight_Scope Cool_Loop'.split()]
tools=['SV_'+k for k in 'HandJig DieHead ReturnBin ReturnRack BenchVise TestStand SortGate Grab_Head Grab_Hopper Grab_Jaw Grab_JawL Grab_Rest'.split()]+'AmmoHopper Cart_Body Cart_Steer Cart_Wheel'.split()
crane=sorted(d.name for d in old.glob('BW[23]_Crane_*'))
more='BT_Base BT_Tower BT_Wheelhouse BT_Mast BT_Lamp BT_Dish BW2_Silo BW2_Edge2_100 BW2_Edge2_Turn WK_Press WK_Press_Ram WK_Press_Wheel WK_Assembly WK_Assembly_Arm WK_Assembly_Fore WK_Receiver WK_Drum WK_Barrel_Long WK_Barrel_Short WK_Pocket'.split()+sorted(d.name for d in old.glob('UP_*') if 'Lens' not in d.name and 'Ladder' not in d.name)
groups=dict(gear=gear,weapons=weapons,tools=tools,crane=crane,more=more)
parts=sum(groups.values(),[])
basefile=proof/'batch3_baseline.json'
if __name__=='__main__' and 'baseline' in args:
    data={}
    for n in parts:
        clear();a=load(n,old)
        size=struct.unpack('>I',(old/n/f'T_{n}_BaseColor.png').read_bytes()[16:20])[0]
        data[n]=dict(shape(a),size=size)
        print('SOURCE',n,data[n],flush=True)
    basefile.write_text(json.dumps(data,indent=2))
    sys.exit(0)
baseline=json.loads(basefile.read_text())
selected=[n for k,ns in groups.items() for n in ns if n in args or k in args or 'all' in args]
import match_batch2 as shared,match_running as kit
shared.core.labels.add('number16')
def limit(n):return 1.2 if 'Wheel' in n or n=='BW_Link' else 1.5
def resolution(n):
    return 1024 if n in weapons and not ('Action' in n or 'Barrel' in n or 'Mount' in n or n in ('SV_Sight_Scope','SV_Cool_Loop')) or n in ('Cart_Wheel','Cart_Steer','BW3_Crane_Stop','BW3_Crane_Rod','WK_Pocket','WK_Drum','WK_Barrel_Long','WK_Barrel_Short','BT_Lamp') else min(2048,baseline[n]['size'])
def run(n):
    a,size,layout=shared.mesh(n,kit,baseline,resolution(n),n in weapons,limit(n))
    if 'test' in args:return
    stage=Path(tempfile.mkdtemp(prefix='wc-match3-'))
    assert stage.drive==dest.drive
    w.EXPORT=str(stage);w.export(a)
    subprocess.run(['python','-B',str(here/'match_maps.py'),n,str(size),str(stage)],input=json.dumps(layout).encode(),check=True,
        creationflags=subprocess.CREATE_NO_WINDOW|subprocess.IDLE_PRIORITY_CLASS,stdout=sys.stdout,stderr=sys.stderr)
    data=shared.validate(n,stage,size,baseline,limit(n))
    assert len(list((stage/n).iterdir()))==6
    if (dest/n).exists():(dest/n).rename(stage/(n+'-previous'))
    try:(stage/n).rename(dest/n)
    except Exception:
        if (stage/(n+'-previous')).exists():(stage/(n+'-previous')).rename(dest/n)
        raise
    print('PUBLISHED',n,stage,flush=True)
if __name__=='__main__':
    failed=[]
    for n in selected:
        try:run(n)
        except Exception:
            traceback.print_exc();failed.append(n)
    assert not failed,failed
