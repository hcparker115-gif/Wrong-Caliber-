"""One silent, idle Blender. Do not interfere with another artist's background job."""
import os,sys,subprocess,time
from pathlib import Path
here=Path(__file__).resolve().parent
os.environ.update(OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
while b'blender.exe' in subprocess.check_output(['tasklist','/fi','imagename eq blender.exe','/fo','csv'],creationflags=subprocess.CREATE_NO_WINDOW).lower():
    print('Waiting for Blender to exit on its own',flush=True);time.sleep(10)
sys.exit(subprocess.call([str(exe),'-b','--factory-startup','-noaudio','-t','3','--python-exit-code','1','-P',str(here/'gn18_build.py'),'--',*sys.argv[1:]],stdout=sys.stdout,stderr=sys.stderr,creationflags=subprocess.IDLE_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW))
