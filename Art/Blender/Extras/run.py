"""Serial five-thread, silent Blender batch. Never attach to an open session."""
from pathlib import Path
import subprocess as sp,sys,os,time
home=Path(__file__).resolve().parent
temp=Path(os.environ['TEMP'])/'wc_extras';temp.mkdir(exist_ok=True)
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
for job in sys.argv[1:]:
 if job.startswith(('maps','sheets','report')):
  cmd=[sys.executable,'-B',str(home/((job if job in ('maps_sacking','maps_foil') else job.split('_')[0])+'.py')),job]
 else:
  while b'blender.exe' in sp.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV'],creationflags=sp.CREATE_NO_WINDOW).lower():time.sleep(5)
  cmd=[str(exe),'-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1','-P',str(home/'extras.py'),'--',job]
 with open(temp.parent/('ex_'+job+'.log'),'w',encoding='utf8') as log:sp.run(cmd,check=True,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW,stdout=log,stderr=sp.STDOUT)
