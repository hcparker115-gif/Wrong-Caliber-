"""Run from the project root. One idle, silent, background Blender process."""
import os, subprocess, sys, time
from pathlib import Path
here = Path(__file__).resolve().parent
exe = Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='2', MKL_NUM_THREADS='1')
cmd = [str(exe),'-b','--factory-startup','-noaudio','-t','4','--python-exit-code','1','-P',str(here/'industry_build.py'),'--',*sys.argv[1:]]
quiet=0
while quiet<3:
    busy=b'blender.exe' in subprocess.check_output(['tasklist','/FI','IMAGENAME eq blender.exe','/FO','CSV'],creationflags=subprocess.CREATE_NO_WINDOW).lower()
    quiet=0 if busy else quiet+1
    if quiet<3:time.sleep(2)
sys.exit(subprocess.call(cmd,stdout=sys.stdout,stderr=sys.stderr,creationflags=subprocess.IDLE_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW))

