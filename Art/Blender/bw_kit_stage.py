"""Run sequential export then re-import and shoot in the same background Blender process."""
import os,sys,importlib
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bw_kit import *
arg=sys.argv.index('--')+1
batch=sys.argv[arg]
table=importlib.import_module('bw_kit_'+batch.lower()).table
review=sys.argv.index('review')
original=sys.argv[:];sys.argv=original[:review]
run_batch(table)
sys.argv=original[:arg+1]+original[review+1:]
if 'all-phases' in sys.argv:sys.argv[arg]='D'
import bw_kit_review
bw_kit_review.main()
