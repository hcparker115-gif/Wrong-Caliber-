"""Resolve a seven-digit player choice into skinned FBX paths without loading an editor."""
import argparse,json
from exchange import labels,slots,base,deck,assemble,pool
def resolve(selection,level=0):
 if len(selection)!=7 or any(c not in '12345' for c in selection):raise ValueError('Use seven digits, each 1 to 5')
 if level not in range(4):raise ValueError('LOD must be 0, 1, 2 or 3')
 codes=['0'+c for c in selection]
 geometry,models=pool()
 files={};sockets=json.loads((base/'Sockets.json').read_text())
 for code in labels:
  manifest=json.loads((deck/code/'Kit.json').read_text())
  files.update(manifest['files']);sockets.update(manifest.get('sockets',{}))
 overrides=json.loads((deck/'Budget.json').read_text())['lod1_overrides'].get(selection,[])
 def describe(key):
  j=max(level,int(key in overrides));name=files[key]
  if j:name=name[:-4]+'_LOD'+str(j)+'.fbx'
  if not (base/name).is_file():raise FileNotFoundError(name)
  return dict(piece=key,file=name,lod=j,tris=geometry[key][j]['tris'],**sockets[key])
 fp=['FP_Boiler','FP_Hide']
 if codes[2]=='03':fp.append('03_FP_Garter')
 fp+=dict(zip(labels,[[],['02_FP_Gauntlet'],['03_FP_Wrist'],['04_FP_Gauntlet'],['05_FP_KnuckleStay']]))[codes[3]]
 body=[describe(k) for k in assemble(codes,models)]
 drivers=['ImportGearCurves.py']
 if codes[4]=='02':drivers.append('Modules/02/ImportApronCurves.py')
 if codes[0]==codes[6]=='04':drivers.append('Modules/04/ImportHoseCurves.py')
 return dict(curve_installers=drivers,choice=dict(zip(slots,codes)),triangles=sum(k['tris'] for k in body),dressed=body,viewmodel=[describe(k) for k in fp])
if __name__=='__main__':
 arg=argparse.ArgumentParser(description=__doc__)
 arg.add_argument('selection',help='Head, torso, arms, hands, legs, feet, belt')
 arg.add_argument('--lod',type=int,default=0,choices=range(4))
 opt=arg.parse_args()
 print(json.dumps(resolve(opt.selection,opt.lod),indent=2))
