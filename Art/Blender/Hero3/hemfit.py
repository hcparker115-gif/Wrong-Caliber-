"""Alter the trouser below the knee only. No profile changes above 43 cm."""
from dock import *
def tuck(ob):
 for v in ob.data.vertices:
  p=v.co*1000;s=copysign(1,p.y)
  f=sat((p.z-320)/83);f=f*f*(3-2*f)
  w=.511+.489*f+.141*gauss(p.z-389,19)
  c=113*s;p.y=c+(p.y-c)*w;p.x*=w
  p.z+=3.7*sin(p.y*.071)*gauss(p.z-390,25)
  v.co=p*.001
 ob.data.update()
def add(models,geo,arm):
 # Publish boot-specific leg variants for the four non-wader outfits.
 fitted={}
 for c in ['01','02','03','05']:
  ref=models[c]['Legs'][0];src=parts[ref]
  ob=src.copy();ob.data=src.data.copy();k=c+'_Tucked';ob.name=k;ob.data.name=k
  bpy.context.collection.objects.link(ob);parts[k]=ob;ob['kit_slot']='Legs';tuck(ob)
  fitted[k]=ref
  anchors[k]=dict(sockets['Drill'])
 return fitted
