"""Run from the project root. One background CPU job, no changes to interactive Blender."""
import os,sys,subprocess as sp
from pathlib import Path
here=Path(__file__).resolve().parent
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1')
job,*args=sys.argv[1:]
assert job in ('build','proof','audit','batch2','batch2_proof','batch2_check','batch3','batch3_proof','batch3_check')
cmd=[str(exe),'-b','--factory-startup','-noaudio','-t','3','--python-exit-code','1','-P',str(here/f'match_{job}.py'),'--',*args]
sys.exit(sp.call(cmd,stdout=sys.stdout,stderr=sys.stderr,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW))
