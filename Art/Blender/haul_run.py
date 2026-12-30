"""Run from the project root. One idle, silent, background Blender process."""
import os, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
exe = Path(os.environ['ProgramFiles'])/'Blender Foundation/Blender 5.3/blender.exe'
os.environ.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='2', MKL_NUM_THREADS='1')
cmd = [str(exe),'-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1','-P',str(here/'haul_build.py'),'--',*sys.argv[1:]]
sys.exit(subprocess.call(cmd,stdout=sys.stdout,stderr=sys.stderr,creationflags=subprocess.IDLE_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW))

