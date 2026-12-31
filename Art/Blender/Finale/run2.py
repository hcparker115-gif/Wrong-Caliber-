import os, subprocess as sp, sys, time
from pathlib import Path
here=Path(__file__).resolve().parent
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='3',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
cmd=[str(exe),'-b','--factory-startup','-noaudio','-t','3','--python-exit-code','1','-P',str(here/'build2.py'),'--',*sys.argv[1:]]
while b'blender.exe' in sp.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV'],creationflags=sp.CREATE_NO_WINDOW).lower():time.sleep(5)
with (here/'run2.log').open('w') as f:
 sys.exit(sp.call(cmd,stdout=f,stderr=f,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW))
