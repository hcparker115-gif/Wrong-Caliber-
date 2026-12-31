from pathlib import Path
here=Path(__file__).resolve().parent
art=here.parents[1];dest=art/'ExportCrowd2';renders=art/'Concepts/Crowd2';scenes=art/'Blender/Scenes'
# role, district, walk, proportions, coat, trouser, accent, hair, skin
cast={
'Rail':('Industry','shuffle',1.06,'384049 252834 C96116 42352A 898779'),
'Docker':('Industry','drag',1.18,'394244 4C453A 955126 574738 878576'),
'Postman':('Town','lean',.89,'273B52 2A303E 953626 4E3C30 8A8982'),
'Baker':('Town','shuffle',1.23,'BCAB8C 494544 D9C8A0 4C4845 97938C'),
'Gown':('Town','drag',.92,'623641 39333B 936665 777263 9B9691'),
'Shop':('Industry','lean',.91,'33675F 303439 95382B 321F22 817C73'),
'Guard':('Industry','shuffle',1.14,'25313D 24272F 667689 241F1B 646468'),
'Ground':('Military','lean',1.01,'544E39 474334 D89419 48372A 8A8579'),
'Clerk':('Military','drag',.86,'939888 4D5040 492B31 342E2A 9C9690'),
'Soldier':('Military','lean',1.09,'464F38 3D4133 6B6945 3E3726 777777'),
'Hazmat':('Glow','shuffle',1.16,'AF861D 968024 C7B757 514A37 8D897C'),
'Bloom':('Glow','drag',.87,'67675E 464746 957352 716752 B1B399')}
speed={'shuffle':95,'lean':150,'drag':70}
clips=[('Shamble',24,True),('ReachOverWall',30,True),('Fall',28,False)]
def name(k):return 'Z2_'+k
def maps(k):return dest/(name(k)+'_LOD0')
def texture(k,c):return maps(k)/('T_'+name(k)+'_LOD0_'+c+'.png')
def fbx(k,l):return dest/('SM_'+name(k)+'_LOD'+str(l)+'.fbx')
def tex(k,l,t):return dest/('T_'+name(k)+'_LOD'+str(l)+'_'+t+'.exr')
