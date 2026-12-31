exec((__import__('pathlib').Path(__file__).parent/'testrag.py').read_text().split('for y in [-196')[0])
idx=items['Pouch'][1];p=bind[idx];origin=np.array([54,-214,863])
n=np.array([.43568,-.9001,0]);u=np.array([.9001,.43568,0])
r=p-origin
x=r@n;y=r@u;z=r[:,2]
v=(x>=0)&(z<105)
for delta in [18,29,39,51]:
 for angle in [-.12,-.29,-.46]:
  rot=np.array([[np.cos(angle),np.sin(angle),0],[-np.sin(angle),np.cos(angle),0],[0,0,1]])
  new=(r@rot+origin+[0,-delta,0]);new+=np.maximum(-x,0)[:,None]*.34*n
  tr=np.clip((z-89)/80,0,1)[:,None];new=new*(1-tr)+p*tr
  old=items['Pouch'][0];lookup=np.zeros((len(bind),3));lookup[idx]=new
  faces=lookup[old]
  selected=[5,7,15,16,18,22];co=np.c_[new[v],np.ones(v.sum())];front=[test(co@Ms[j],poses[j][items['Drill'][0]]) for j in selected]
  hits=[test(poses[j][items['Glove_r'][1]],faces@Ms[j][:3]+Ms[j][3]) for j in (0,1,2,9,11,13,35,37)]
  print(delta,angle,max(front),sum(front),max(hits),sum(hits),flush=True)
