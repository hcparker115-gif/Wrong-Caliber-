import os,sys,time,subprocess as sp
from pathlib import Path
h=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
for job in sys.argv[1:]:
 if job.startswith(('maps','count','diagnose','clearance','presswork','surface','control','mounts','archive','paintcheck','yardmap','forgemap','watchmap','oxidemap','loadermap','decktest','plates')):
  cmd=[sys.executable,'-B',str(h/(job.split('_')[0]+'.py')),job]
 else:
  while b'blender.exe' in sp.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV'],creationflags=sp.CREATE_NO_WINDOW).lower():time.sleep(5)
  cmd=[str(exe),'-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1','-P',str(h/('importcheck.py' if job in ('importcheck','importfp') else 'reopen.py' if job in ('modulescan','moduleupdate') else 'worker.py')),'--',job]
 with open(Path(os.environ['TEMP'])/('h3_'+job+'.log'),'w') as log:sp.run(cmd,check=True,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW,stdout=log,stderr=sp.STDOUT)
