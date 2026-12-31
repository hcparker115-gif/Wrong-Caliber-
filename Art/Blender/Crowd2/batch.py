"""One Blender at a time. Prefetch only the next texture on one idle-priority CPU."""
import subprocess as sp,sys
from spec import *
def start(tag):
 return sp.Popen([sys.executable,'-B','run.py',tag],creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW)
keys=sys.argv[1:]
assert keys and all(q in cast for q in keys)
proc=start('dye_'+keys[0])
for idx,k in enumerate(keys):
 assert proc.wait()==0,k
 blender=start('cut_'+k)
 if idx+1<len(keys):proc=start('dye_'+keys[idx+1])
 assert blender.wait()==0,k
 print('Done',k,flush=True)