from catalog import *
from PIL import Image
import numpy as np
# Only keep channels used by that pattern. Leave non-paintable materials fully protected.
channels={'Drill':'rgb','Broad':'rgb','Beacon':'rgb','Weld':'','Muffs':'rgb','Filter':'gb','Hide':'','Gauntlet':'','Magnet':'','Guard':'','Rolltop':'rgb','Frame':'','Hopper':'r','Relay':'b','Shift':'','Waders':'gb','Toecap':'','Quiet':'b','Tools':'','Mags':'b','Aid':'b','Scanner':'','Mug':'','Pass':'','Pencil':'g','Whistle':'','Controller':'','Parcel':'b'}
for n in SLOTS['Face']+SLOTS['Grip']:channels[n]=''
for n,ch in channels.items():
 p=OUT/n/f'T_{n}_Paint.png';a=np.array(Image.open(p))
 for i,c in enumerate('rgb'):
  if c not in ch:a[:,:,i]=0
 Image.fromarray(a).save(p,compress_level=2)
