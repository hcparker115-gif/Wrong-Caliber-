"""Print the port-side read and counter-view of each imported installation."""
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import json,sys,numpy as np,cv2
from gn2_pose import groups,pose
cv2.setNumThreads(1)
art=Path(__file__).resolve().parents[1]
out=art/'Concepts/Guns18';src=art/'ExportGuns18'
parts=json.loads((out/'gn2-parts.json').read_text())
reports=json.loads((out/'gn2-fit.json').read_text())
assert len(parts)==21 and len(reports)==6
totals={}
for i,g in enumerate(groups):
    totals[g]=sum(parts[k]['tris'] for k,_,_ in pose(i).values())
    assert totals[g]<=(18000 if i>=3 else 14000),(g,totals[g])
    assert not reports[g]['contacts'] and reports[g]['rest'][1][2]<=440
    if i<3:assert reports[g]['rails']>0
for key,data in parts.items():
    n='GN_'+key;f=src/n
    assert len(list(f.iterdir()))==6 and (f/f'SM_{n}.fbx').exists()
    for ch in ('Paint','Normal','Roughness','Metallic','BaseColor'):
        p=f/f'T_{n}_{ch}.png';a=cv2.imread(str(p),-1)
        assert a.dtype==np.uint8 and a.shape[:2]==(data['maps'],)*2
        assert a.ndim==(2 if ch in ['Roughness','Metallic'] else 3)
        if ch=='Paint':
            assert a.shape[2]==3 and a.sum(2).max()<=255 and (a>0).sum(2).max()<=1
            assert all(z not in p.read_bytes() for z in (b'iCCP',b'sRGB'))
            if 'Lens' in key:assert not a.any()
        if ch=='Normal':assert a[:,:,0].min()>=127
print('21 folders, 105 maps',totals)
if 'check' in sys.argv:sys.exit()
cream='#f4ede0';green='#172e2b';amber='#ecac32';grey='#98b4ac';rust='#924732'
img=Image.new('RGB',(3716,2760),cream);draw=ImageDraw.Draw(img)
def txt(p,t,s,c=green,f='impact',a='lt'):
    draw.text(p,t,font=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',s),fill=c,anchor=a)
draw.rectangle((0,0,3716,148),fill=green)
txt((33,25),'02',109,amber)
txt((188,32),'WRONG CALIBER    /    DECK MOUNTS',85,cream)
txt((3672,38),'REIMPORT    /    BATCH 02',40,cream,'consolab','rt')
txt((3672,94),'1.8 m CREW     +     1.1 m RAIL',31,grey,'consola','rt')
codes=['Chalk','Soap','Tape','40 mm','40 mm','40 mm']
titles=['FRESNEL SEARCHLIGHT','TWIN SPRAY RAILS','REEL-TO-REEL CALLER','QUADRANT AND POINTER','COUNTERWEIGHTED SPOON','SUSPENDED CRADLE']
motions=['−106° to +28°','26 jets','360° traverse','42° to 76°','38° to 68° release','±26° swing']
for i,g in enumerate(groups):
    x=36+(i//3)*1840;y=182+(i%3)*834
    draw.rectangle((x,y,x+84,y+77),fill=amber)
    txt((x+42,y+10),'ABC'[i%3],67,green,'impact','mt')
    txt((x+108,y+10),['CHALK LIGHT','SLOW LANE','ROLL CALL','BOOKMARK','FLING','PLUMB LINE'][i],64)
    txt((x+1798,y+22),('G5   /   CROWD SERVICE' if i<3 else 'G3   /   OVER THE ROOFS'),37,green,'consolab','rt')
    a=Image.open(out/f'mounted-{g}.png');b=Image.open(out/f'feed-{g}.png')
    img.paste(a.resize((1071,714),Image.Resampling.LANCZOS),(x,y+95))
    img.paste(b.resize((714,476),Image.Resampling.LANCZOS),(x+1085,y+95))
    draw.rectangle((x+1085,y+575,x+1798,y+626),fill=green)
    txt((x+1107,y+587),'INBOARD    /    FEED SIDE',30,cream,'consolab')
    txt((x+1095,y+651),titles[i],41)
    txt((x+1095,y+710),codes[i]+'    ·    '+motions[i],36,rust,'framd')
    txt((x+1095,y+770),f'{totals[g]:,} TRIANGLES',31,green,'consola')
    draw.line((x,y+815,x+1798,y+815),green,3)
draw.rectangle((0,2714,3716,2760),fill=green)
txt((34,2723),'BREAKWATER   /   GN SERIES',26,cream,'consola')
txt((3674,2723),'DECK DATUM   0 cm      BELT CENTRE   45 cm      OUTBOARD   +X',26,grey,'consola','rt')
img.save(out/'batch2.png',compress_level=4)
