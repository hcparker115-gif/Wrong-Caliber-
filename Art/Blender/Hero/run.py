import os, subprocess as sp,sys
from pathlib import Path
here=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
jobs=sys.argv[1:] or ['maps','build','check','floor','proof','gripproof','scenecheck','manifest']
for job in jobs:
 cmd=[sys.executable,'-B',str(here/(job+'.py'))] if job in ('maps','manifest','maps_check') else [str(exe),'-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1','-P',str(here/'build.py'),'--',job]
 with open(os.path.join(os.environ['TEMP'],'wc_hero_'+job.split('=')[0]+'_job.txt'),'w') as log:
  sp.run(cmd,check=True,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW,stdout=log,stderr=sp.STDOUT)
