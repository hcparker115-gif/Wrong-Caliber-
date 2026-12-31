"""Archive simulated cuts and high-frequency displacement sources alongside the FBXs."""
import os,shutil
from pathlib import Path
tmp=Path(os.environ['TEMP'])/'wc3'
folder=Path(__file__).resolve().parents[2]/'ExportHero3'/'Construction';folder.mkdir(parents=True,exist_ok=True)
for n in ('panels','cut','perforated','sculpt0','sculpt9','sculpt10','sculpt12','sculpt13'):
 shutil.copyfile(tmp/(n+'.npz'),folder/(n+'.npz'))
