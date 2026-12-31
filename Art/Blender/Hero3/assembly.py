import tailor
if job=='press':tailor.press()
else:
 respirator.build();tailor.build()
 if job!='body1':
  import fittings
  fittings.build()
 count()
 if job.startswith('body'):
  light(1.28)
  motion.pose(arm,'Idle' if job=='body1' else 'Portrait',.2 if job=='body1' else 0)
  shot(job,(0,8,901),-35,1.8,644,1560,1847,6)
 else:exec(compile((h/'deliver.py').read_text(encoding='utf8'),'deliver.py','exec'))
