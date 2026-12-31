import subprocess as sp,time,sys,os
from pathlib import Path
here=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
stage=sys.argv[1]
if 'rebuild' in sys.argv:sp.run([sys.executable,'-B',str(here/'build.py'),stage],check=True,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW)
while b'blender.exe' in sp.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV'],creationflags=sp.CREATE_NO_WINDOW).lower():time.sleep(4)
sp.run([str(exe),'-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1','-P',str(here/'render.py'),'--',stage]+sys.argv[2:],check=True,creationflags=sp.IDLE_PRIORITY_CLASS|sp.CREATE_NO_WINDOW)
