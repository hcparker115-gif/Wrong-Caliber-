"""Serial background jobs only. Usage from project root: python -B Art/Blender/bw2_run.py build E_export E"""
import os,sys,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
exe=Path(os.environ['ProgramFiles'])/'Blender Foundation'/'Blender 5.3'/'blender.exe'
job,log,*args=sys.argv[1:]
with (here.parent/'Renders'/('BW2_'+log+'.log')).open('w',encoding='utf8') as f:
    p=subprocess.run([str(exe),'-b','--factory-startup','-t','5','--python-exit-code','1','-P',str(here/('bw2_'+job+'.py')),'--',*args],creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS|subprocess.CREATE_NO_WINDOW,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'3','OPENBLAS_NUM_THREADS':'1','OPENCV_FOR_THREADS_NUM':'3'})
sys.exit(p.returncode)
