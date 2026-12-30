"""Mounting coordinates in metres. Leave tyre, hinge, latch and walking datums untouched."""
from bw_kit import *
from match_line import refine
import importlib,city
def generate(n):
    prefix,key=n.split('_',1)
    for letter in dict(BW='ad',BW2='efghik',BW3='lmn').get(prefix,''):
        table=importlib.import_module('bw_kit_'+letter).table
        if key in table:
            f=table[key]
            (f[0] if isinstance(f,tuple) else f)()
            return
    city.TABLE[n][0]()
repeat_stock={'BW2_Crane_Bridge','BW2_Crane_Bridge2','BW2_Crane_Boom','BW3_Crane_Boom_Tip',
              'BW3_Crane_Sleeve','BW3_Crawler','BW3_SidePlough_L','BW3_SidePlough_R',
              'BT_Wheelhouse','WK_Press','WK_Assembly','BT_Tower','BW_Bogie','BW_Plough_L','BW_Plough_R',
              'BW2_SidePlough_L','BW2_SidePlough_R','BW3_Outrigger','City_Trunk','BT_Base',
              'UP_Cradle','UP_Gallery','UP_Gallery_Rail','UP_Trough','UP_Davit'}
def models(n):
    if n.startswith('SV_'):
        import match_foundry
        return match_foundry.models(n)
    if n.startswith(('Cart','Ammo','BT_','WK_','UP_')):
        import match_shop
        return match_shop.models(n)
    generate(n)
    for o in list(bpy.context.scene.objects):
        k=o['swatch'];p=o.location;boxpart=o.name.startswith('box')
        color={'yellow':'safety','orange':'yellow','rolled':'deck2','glass':'lens16','blue':'secondary'}.get(k,k)
        if 'Wheel' in n:
            if k=='slate':color='teal'
            if k=='patina' and abs(p.y)<.66:color='secondary'
            if k=='oxide':color='iron'
            if boxpart:refine([o],.002)
        elif n=='BW_Link':
            if k=='oxide':color='iron' if abs(p.y)<.1 else 'patina'
        elif 'Plough' in n:
            # Keep the blade and edge beam corner bevels defining the rotated extents.
            if k=='yellow' and len(o.data.vertices)>8:color='guard'
            if k=='patina':color='secondary';refine([o],.0024)
            if k=='oxide':color='iron'
            if k=='orange':color='secondary'
        elif n in ('BW_Bogie','BW3_Crawler'):
            refine([o],.0026)
            if k=='orange':color='teal'
            if k=='oxide':color='iron'
            if k=='yellow':color='yellow'
            if k=='cream':color='secondary'
        elif n=='BW3_Outrigger':
            if p.z>.8 and k in ('slate','steel'):color='deck2' if k=='slate' else 'deck3'
            if k=='yellow' and p.z<1:color='walk'
        elif n in ('BW2_Pad','BW3_Plot','BW2_BlankingPlate'):
            if k=='slate' and n!='BW2_BlankingPlate':color='deck2'
            if k=='orange':color='safety'
            if n=='BW2_BlankingPlate' and k=='slate':color='guard'
        elif 'Scaffold' in n:
            if k=='patina':color='deck3'
            if k=='orange':color='secondary'
            if k=='yellow' and boxpart and p.z<5:color='iron'
        elif n=='City_Trunk':
            if k=='patina' and boxpart:color='teal';refine([o],.002)
            if k=='oxide':color='iron'
        elif 'Crane' in n:
            if k=='orange':color='yellow' if max(o.dimensions)<.36 else 'secondary'
            if k=='yellow' and (boxpart or len(o.data.vertices)>8):color='teal'
            if k=='yellow' and (o.name.startswith('poly') and len(o.data.vertices)==8 or n in ('BW3_Crane_Boom_Tip','BW3_Crane_Sleeve') and max(o.dimensions)<1):color='safety'
            if n=='BW2_Crane_Boom' and o.name.startswith('paint'):color='black'
            if k=='oxide':color='iron'
        else:
            if boxpart:refine([o],.002)
            if n=='City_Stand' and k=='slate':color='guard'
            if n=='BW2_Intake_M' and k=='yellow' and o.name.startswith('fold'):color='yellow'
        if o.name.startswith('paint'):color='black' if n in ('BW2_Crane_Boom','BW2_Crane_Jacks') else 'cream'
        o['swatch']=color
    if 'Crane' in n:
        # The original jack loops repeat the two black handles at both stations.
        seen=set()
        for o in list(bpy.context.scene.objects):
            if o.name.startswith('box') and n not in ('BW3_Crane_Stop','BW2_Crane_Rods'):
                refine([o],.0025)
            if n=='BW2_Crane_Jacks' and o.name.startswith('cyl') and o['swatch']=='black':
                key=tuple(round(v,6) for v in o.location)
                if key in seen:bpy.data.objects.remove(o,do_unlink=True)
                seen.add(key)
        if n in ('BW2_Crane_Bridge','BW2_Crane_Bridge2'):
            for s in S:
                for t in S:
                    for y in (4.87,6.39):
                        for z in (.78,1.12):
                            drum((s*(.773 if n.endswith('2') else .73),t*y,z),.012,.014,'steel',6,'X')
        if n=='BW3_Crane_Leg':
            for s in S:
                for z in (.992,1.495):drum((.166*s,-.136,z),.011,.009,'steel',6)
    detail(n)
    return 1
def detail(n):
    for s in S:
        if n=='BW_Bogie':
            box((2.48,.011,.027),(0,.971*s,1.625),'patina')
            for x in (-1.5,1.5):
                for i in range(6):
                    a=tau*i/6
                    drum((x+.124*cos(a),1.014*s,1.5+.124*sin(a)),.013,.012,'blued',6)
                box((.302,.009,.086),(x,.969*s,2.726),'iron')
            for x in steps(-1.15,1.15,7):drum((x,.969*s,1.5),.052,.012,'iron',10)
        if 'Wheel' in n:
            r=1.218 if 'Big' in n else .45
            for i in range(12 if r>1 else 8):
                a=tau*i/(12 if r>1 else 8)
                drum((.806*r*sin(a),.673*s,.806*r*cos(a)),.043*r,.011,'iron',8 if r>1 else 6)
            drum((0,.76*s,0),.135*r,.012,'secondary',16)
        if n=='BW3_Crawler':
            for x in range(-16,17,2):
                for t in S:drum((x+.812*t,s*1.073,2.948),.014,.012,'steel',6)
                box((1.734,.012,.031),(x,s*1.061,2.789),'iron')
        if n=='BW_Reverse_Lamp':
            for z in (3.415,3.8):
                for x in (-.26,.26):drum((x,.516*s,z),.013,.014,'steel',6)
        if n=='City_Stand' and s==1:
            for z in (.611,.862):
                for t in S:drum((-.271,t*.078,z),.01,.009,'steel',6,'X')
            drum((0,0,1.115),.186,.014,'iron',24,'Z')
        if n=='BW2_Intake_M':
            for x in (6.91,7.36):drum((x,s*.202,5.454),.012,.011,'steel',6)
    if 'Plough' in n:
        s=1 if n.endswith('_L') else -1
        i=0 if n.startswith('BW_') else 1 if n.startswith('BW2') else 2
        p,q,count=[((-13.89,s*5.812,0),(-12.13,s*8.209,0),6),((20.745,s*6.79,0),(18.28,s*10.06,0),8),((26.745,s*6.79,0),(24.33,s*16.081,0),13)][i]
        p,q=V(p),V(q);d=q-p;g=group();out=s if i==0 else -s
        for j in range(count-1):
            x=(j+1-count/2)*d.length/count
            box((d.length/count-.105,.013,.047),(x,.264 if out>0 else -.169,.123),'patina')
            for t in S:drum((x+t*.115,.265 if out>0 else -.171,.213),.016,.014,'iron',6)
        move(g,(p+q)/2,(0,0,atan2(d.y,d.x)))
    if 'Scaffold' in n:
        s=1 if n.endswith('_L') else -1
        for x in steps(-5.88,5.88,4):
            for z in (.41,2.26,4.49,5.54):drum((x,s*1.524,z),.016,.012,'steel',6)

