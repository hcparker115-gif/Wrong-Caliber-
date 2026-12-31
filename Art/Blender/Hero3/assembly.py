import tailor
if job=='press':tailor.press()
else:
 respirator.build();tailor.build()
 if job!='body1':
  import fittings
  fittings.build()
 count()
 exec(compile((h/'stage.py').read_text(encoding='utf8'),'stage.py','exec'))
 if job=='portraitfit':exec(compile((h/'portraitfit.py').read_text(),'portraitfit.py','exec'))
 elif job.startswith('body'):
  light(1.28)
  if job=='body1':motion.pose(arm,'Idle',.2)
  else:portrait();floorplane()
  shot(job,(0,8,901),-39,1.8,644,1560,1847,8)
 elif job.startswith('face'):
  light(1.58);shot('head'+job[4:],(32,0,1628),-36,-14,735,920,391,10)
 else:exec(compile((h/'deliver.py').read_text(encoding='utf8'),'deliver.py','exec'))
