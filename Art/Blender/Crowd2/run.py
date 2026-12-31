from spec import *
import subprocess as sp,sys,os,time
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
for arg in sys.argv[1:]:
 if arg=='rest':args=list(cast)[2:]
 elif arg=='all':args=list(cast)
 else:args=[arg]
 for job in args:
  log=Path(os.environ['TEMP'])/('z2_'+job+'.log')
  with log.open('w',encoding='utf8') as f:
   def run(cmd):sp.run(cmd,check=True,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW,stdout=f,stderr=sp.STDOUT)
   if job in cast or job.startswith('dye_'):
    for script in ['dye','surface']:run([sys.executable,'-B',str(here/(script+'.py')),job.split('_')[-1]])
    if job.startswith('dye_'):continue
   while b'blender.exe' in sp.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV'],creationflags=sp.CREATE_NO_WINDOW).lower():time.sleep(4)
   run([str(exe),'-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1','-P',str(here/'build.py'),'--',job])
