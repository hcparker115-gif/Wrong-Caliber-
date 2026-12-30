from pathlib import Path
HERE=Path(__file__).resolve().parent
ART=HERE.parents[1]
OUT=ART/'ExportHero'
PROOF=ART/'Concepts'/'Hero'
SLOTS=dict(Base=['Drill','Broad'],Face=['Ellis','Kit','Mo','Ren'],Body=['Boiler','Quilt','Crossing','Oilskin'],Head=['Beacon','Weld','Muffs','Filter'],Hands=['Hide','Gauntlet','Magnet','Guard'],Back=['Rolltop','Frame','Hopper','Relay'],Boots=['Shift','Waders','Toecap','Quiet'],Belt=['Tools','Mags','Aid','Scanner'],Trim=['Mug','Pass','Pencil','Whistle'])
SLOTS['BodyWide']=[n+'Wide' for n in SLOTS['Body']]
SLOTS['Sleeve']=['FP_'+n for n in SLOTS['Body']]
SLOTS['Grip']=['FP_'+n for n in SLOTS['Hands']]
SLOTS['Props']=['Controller','Parcel']
SIZES={n:2048 if k in ('Base','Face','Body','BodyWide','Sleeve') else 1024 for k,v in SLOTS.items() for n in v}
CLIPS={'Idle':(90,0),'Walk':(30,130),'Run':(22,330),'Drive':(90,0),'Carry':(36,90),'StrafeL':(24,72),'StrafeR':(24,72),'Crouch':(60,0),'Ladder':(40,60),'Push':(40,65),'Sit':(90,0),'Drone':(75,0),'Pistol':(60,0),'LongGun':(60,0),'Reload':(54,0),'Bitten':(28,0),'Fall':(48,0),'Wave':(60,0),'Point':(48,0)}
# main, trim, secondary. Order in each look is build, face, body, head, hands, pack, boots, belt, keepsake.
LOOKS=[
 ('First Warning','46594F BD8C32 555A57','000000000'),
 ('Half Day','324B63 E1BB63 515762','111211031'),
 ('Right of Way','67584B C8973B 46494B','122132202'),
 ('Mostly Dry','996E32 D2C6A6 49524C','033303113'),
 ('Night Shift','24282B DE7029 454B4C','020223321'),
 ('Lost Property','594455 C4A478 3E3842','101010120'),
 ('Tea Service','D8CEAE 792E28 827965','032121332'),
 ('Last Ferry','536B5C DDAC43 374842','113302213')]
def outfit(code):
 b,f,t,h,g,p,s,l,a=map(int,code)
 return [SLOTS[k][i] for k,i in zip(('Base','Face','BodyWide' if b else 'Body','Head','Hands','Back','Boots','Belt','Trim'),(b,f,t,h,g,p,s,l,a)) if k!='Face' or h!=3]
