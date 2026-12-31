"""Offline contract checks. FBX names come from Blender's reimport, not from Unreal."""
import json
from pathlib import Path
import sys,re
sys.dont_write_bytecode = True
d=Path(__file__).resolve().parents[2]/'ExportHero3'
sys.path.insert(0,str(d))
import ImportGearCurves as importer
def read(name):return json.loads((d/(name+'.json')).read_text())
keys=read('GearCurves')
clips=read('MotionRoundTrip')
fbxs=read('RoundTrip')
morphs={'Cup':{'Cup_Forward','Cup_Back','Pouch_Lift'},
        'Pouch':{'Pouch_Lift'},'Chain':{'Chain_Forward','Chain_Back'},
        'Rag':{'Chain_Forward','Chain_Back','Rag_Half','Rag_Down','Rag_Clear'}}
assert set.union(*morphs.values())==set(keys['channels'])
for mesh,names in morphs.items():
 for level in ('','_LOD1','_LOD2','_LOD3'):
  assert set(fbxs['SK_'+mesh+level]['morphs'])==names,(mesh,level)
  raw=(d/mesh/('SK_'+mesh+level+'.fbx')).read_bytes()
  container=re.findall(rb'([A-Za-z0-9_.]+)\x00\x01DeformerS\x0a\x00\x00\x00BlendShape',raw)
  assert len(container)==1 and all(not n.lower().startswith(container[0].decode().lower()) for n in names)
assert set(clips)==set(keys['clips'])
class AnimSequence:
 def __init__(self,name):
  self.name='A_'+name
  self.skeleton='shared'
  self.duration=(clips[name]['samples']-1)/clips[name]['fps']
 def get_editor_property(self,key):
  assert key=='skeleton'
  return self.skeleton
 def get_name(self):return self.name
class EditorUtilityLibrary:
 @staticmethod
 def get_selected_assets():return selected
class AnimationLibrary:
 @staticmethod
 def get_sequence_length(seq):return seq.duration
selected=[AnimSequence(k) for k in clips]
def attempt():return importer.preflight(sys.modules[__name__],d/'GearCurves.json')
def reject():
 try:attempt()
 except ValueError:return
 raise AssertionError('invalid selection passed')
_,channels,tasks=attempt()
for k in ['skeleton','name','duration']:
 seq=selected[-1];source=getattr(seq,k)
 setattr(seq,k,0 if k=='duration' else 'wrong')
 reject()
 setattr(seq,k,source)
selected.append(selected[0]);reject();selected.clear();reject()
seq=keys['clips']['Fall']
assert seq[-1][-3:]==[0,1,0]
assert all(not any(row[-3:]) for name,rows in keys['clips'].items() if name!='Fall' for row in rows)
report=dict(context='Offline with Blender FBX reimport and Python importer preflight. UE not run.',matched_lods=16,
 channels=channels,sequences=len(tasks),keys=sum(len(t)*len(c) for _,t,c in tasks),invalid_selections_rejected=5,
 endpoints={s.get_name():[len(t),t[-1]] for s,t,c in tasks})
print(report)
(d/'CurveCheck.json').write_text(json.dumps(report,indent=2))
