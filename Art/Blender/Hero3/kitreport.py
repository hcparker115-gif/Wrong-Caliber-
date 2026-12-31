from exchange import *
from collections import Counter
def review(path):
 r=json.loads(path.read_text())
 print(path.stem, {k:v for k,v in r.items() if k!='frames'})
 for mode in ('mounts','crossings','contacts'):
  bad=Counter(k for fr in r['frames'] for k,v in fr.get(mode,{}).items() if (not v if mode=='mounts' else v))
  if bad:print(mode,bad)
 return r
if __name__=='__main__':
 for p in sorted(deck.glob('*/Checks_*.json')):review(p)
 for src in sorted(deck.glob('0?/Geometry.json')):
  report=json.loads(src.read_text())
  errs=[(n,j,r) for n,levels in report.items() for j,r in enumerate(levels) if not r['tris'] or r['weights']>4 or any(r[k] for k in ('boundary','flipped','nonmanifold','badverts','inconsistent','zero','unnormalized'))]
  print(src.parent.name,len(report)*4,'files','errors',errs)
