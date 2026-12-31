import os, subprocess as sp,sys,time
from pathlib import Path
here=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
jobs=sys.argv[1:] or ['drape','bake','hero1_maps','export','verify','ground','sweep','grey','profile','round17','scene','crop','gallery','before','hands','motionproof','fp']
for job in jobs:
 if job!='hero1_maps':
  while b'blender.exe' in sp.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV'],creationflags=sp.CREATE_NO_WINDOW).lower():time.sleep(4)
 cmd=[sys.executable,'-B',str(here/(job+'.py'))] if job in ('hero1_maps',) else [str(exe),'-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1','-P',str(here/'hero1.py'),'--',job]
 with open(os.path.join(os.environ['TEMP'],'wc_worker_'+job.split('=')[0]+'_job.txt'),'w') as log:
  sp.run(cmd,check=True,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW,stdout=log,stderr=sp.STDOUT)
