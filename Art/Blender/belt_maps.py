"""Bake one shared city-specific 4K material. Linear scalar masks, +Y tangent normals."""
from belt_spec import *
import sys,cv2,numpy as np
from PIL import Image,ImageFont,ImageDraw
from match_maps import tile,palette
from scenery_maps import normal
cv2.setNumThreads(1)
city=sys.argv[1];name=city+'_Trim';assert city in sets;signs=words
directory=stage/name;directory.mkdir(exist_ok=True,parents=True)
palette.update(dict(brick='805242 210 0',slab='898175 198 0',tin='636761 148 48',tile='ada08a 141 4',
    glass='34434a 57 76',wood='655342 187 3',timber='48382e 185 5',grate='474a47 135 141',blue='364853 155 32',
    wall='a79e86 188 5',coral='9a5747 158 16',turquoise='386c68 152 26',tread='434745 129 144',stone='9f947e 206 0',
    plank='786349 176 3',shade='343331 190 2',rust='73402f 183 69',clock='cec2a8 175 5',panel='505950 151 44'))
rng=np.random.default_rng(7401+list(sets).index(city))
base=np.zeros((4096,4096,3),np.uint8);norm=base.copy();rough=base[:,:,0].copy();metal=rough.copy();emit=rough.copy()
def noise(width,height,grid):
    return cv2.resize(rng.normal(0,1,(max(3,height//grid),max(3,width//grid))).astype('f'),(width,height),interpolation=cv2.INTER_CUBIC)
def make(k,w,h):
    sign=k.startswith('sign')
    key='teal' if sign else k
    a,_=tile(rng,key,'plane',2,0,w,h,True)
    x,y=np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'))
    u=x/w;v=y/h; edge=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    col=a[:,:,:3].astype('f');z=noise(w,h,7)*.085+noise(w,h,2)*.036
    def dark(mask,amount=.4):
        col[:]*=(1-amount*np.asarray(mask)[:,:,None])
    if sign:
        i=int(k[4:]);s=signs[city][i]
        bg=[[63,79,68],[61,67,65],[110,58,43],[137,82,41],[47,63,67],[148,96,31],[131,60,34],[38,48,46]][i]
        if not i and city=='OP':bg=[47,94,91]
        canvas=Image.new('L',(w,h));d=ImageDraw.Draw(canvas)
        f=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',138)
        bb=d.textbbox((0,0),s,font=f);mk=Image.new('L',(bb[2]-bb[0]+2,bb[3]-bb[1]+2))
        ImageDraw.Draw(mk).text((1-bb[0],1-bb[1]),s,font=f,fill=255)
        canvas.paste(mk.resize((w-106,h-178),Image.Resampling.LANCZOS),(53,89))
        d.rectangle([14,30,w-15,h-31],outline=210,width=7)
        t=(np.array(canvas).astype('f')/255)*np.clip(1.27+noise(w,h,9)*.19+noise(w,h,2)*.16,0,1)
        col=col*.18+.82*(np.array(bg)+(np.array((223,210,172))-bg)*t[:,:,None]);z+=t*.22
        if city=='CX' and i<5:
            # Chipped freehand paint, irregular cap lines and a dry brush on split timber.
            warp=(noise(w,h,116)*8+noise(w,h,22)*2+noise(w,h,3)*.65).astype('f')
            t=cv2.remap(t,x+warp*.62,y+warp,cv2.INTER_CUBIC)
            t*=np.clip(.95+noise(w,h,2)*.24,0,1)*np.where(y%157<5,.1,1)
            grain=cv2.resize(rng.normal(0,13,(h,14)).astype('f'),(w,h))
            col=np.array(bg)*.68+grain[:,:,None]+noise(w,h,29)[:,:,None]*12
            col=col*(1-t[:,:,None])+np.array((235,203,137))*t[:,:,None]
            z+=grain*.009-(y%157<6)*1.3
    elif k=='clock':
        weave=np.sin(x*1.61)*np.sin(y*1.61)
        col=np.array([131,113,77] if city!='C5' else [87,81,46])+noise(w,h,15)[:,:,None]*14+weave[:,:,None]*12
        col*=np.clip(.6+edge[:,:,None]*.016,.6,1)
        z+=.15*weave+noise(w,h,9)*.15
    elif k=='brick':
        row=np.floor(y/32);x2=(x+row%2*47)%94
        mask=np.minimum(np.minimum(x2,94-x2),np.minimum(y%32,32-y%32))
        t=np.clip(2.9-mask+noise(w,h,3)*.39,0,1)
        col*=rng.uniform(.74,1.19,(33,13))[row.astype(int),((x+row%2*47)//94).astype(int)][:,:,None]
        col=col*(1-.79*t[:,:,None])+np.array((146,135,119))*.79*t[:,:,None];z-=t*1.16
    elif k in ('wood','timber','plank'):
        col+=(cv2.resize(rng.normal(0,7,(h,15)).astype('f'),(w,h)))[:,:,None]
        t=(y%82<3).astype('f');dark(t,.7);z-=t*.95
    elif k in ('tin','grate','tread'):
        t=np.clip(1.55*np.sin(x*np.pi/26),-.9,.9) if k=='tin' else ((x%19>3)&(y%19>3)).astype('f')
        if k=='tread':t=((abs((x+y)%30-15)<3)&(abs((x-y)%48-24)<14)).astype('f')
        dark(t,.14 if k=='tin' else .57 if k=='grate' else -.28);z+=t*(2 if k=='tin' else -.96)
    elif k in ('tile','slab','panel','stone','wall'):
        pitch=125.5 if k=='tile' else w/2
        if k=='tile':dark((np.floor(x/pitch)+np.floor(y/pitch))%2,.43)
        t=(np.minimum(x%pitch,y%pitch)<3).astype('f')
        if k!='wall':dark(t,.43);z-=t*.92
        if k=='slab':
            for i in (46,w//2-46,w//2+46,w-46):
                for j in (46,h//2-46,h//2+46,h-46):
                    q=np.clip((8-np.hypot(x-i,y-j))*.6,0,1);dark(q,.53);z-=q*.94
    elif k=='glass':
        col+=np.clip(1.3-abs((u+v*1.4)-.8)*2,0,1)[:,:,None]*np.array((33,34,32))
        a[:,:,3]=65;z*=.09
    elif k=='unused':
        for j in range(12):
            dx=x-w/2;dy=y-h/2;r=dx*np.cos(j*np.pi/6)+dy*np.sin(j*np.pi/6)
            t=(r>176)&(r<224)&(abs(dx*np.sin(j*np.pi/6)-dy*np.cos(j*np.pi/6))<6)
            dark(t,.91)
    if k in ('brick','tin','slab','wall','stone','panel','glass','tile','rust','blue') or sign:
        t=np.maximum(0,noise(w,h,16)+.6*noise(w,h,6)-.36)*.14
        s=cv2.resize(rng.uniform(0,1,(6,w//9)).astype('f'),(w,h))
        dark(np.clip((.4*t+s*.40)*(np.exp(-v*3)+np.exp((v-1)*7)),0,.7),.72)
        z+=noise(w,h,3)*(.07 if k!='glass' else .015)
    # Downward wash and rust collars at trim ends. Keep mid-panels quiet.
    if k in ('teal','slate','iron','steel','cream','blue','yellow','slab','red','oxide','grate','wall','tin','shade','turquoise','panel','rust','coral'):
        q=cv2.resize(rng.uniform(0,1,(6,67)).astype('f'),(w,h))
        wear=np.clip((12-edge+noise(w,h,5)*8+noise(w,h,3)*3)/17,0,1)
        q=np.clip(q-.51,0,1)*(np.exp(-v*5)+np.exp((v-1)*5))*.63
        col=col*(1-q[:,:,None])+(np.array([109,64,40])-col)*wear[:,:,None]*.48
        col+=np.maximum(0,wear-.76)[:,:,None]*152
        z-=wear*.43
    a[:,:,:3]=np.clip(col,0,255)
    if k in ('brick','tile','tin','tread','slab','panel','grate','glass','stone','plank','wall','wood','timber','clock') or sign:a[:,:,5:]=normal(z)
    for j,step in enumerate((4,4,4,4,4,4,4,2)):
        a[:,:,j]=np.minimum(255,((a[:,:,j].astype(np.int16)+step//2)//step)*step)
    return a
for k,(x,y,w,h) in atlas.items():
    a=make(k,w,h)
    for dst,v in [(base,a[:,:,:3]),(norm,a[:,:,5:]),(rough,a[:,:,3]),(metal,a[:,:,4])]:
        dst[y-10:y+h+10,x-10:x+w+10]=cv2.copyMakeBorder(v,10,10,10,10,cv2.BORDER_REPLICATE)
    if k=='lamp':emit[y-10:y+h+10,x-10:x+w+10]=255
for key,img in [('BaseColor',base),('Normal',norm),('Roughness',rough),('Metallic',metal),('Emissive',emit)]:
    if img.ndim==3:img=cv2.cvtColor(img,cv2.COLOR_RGB2BGR)
    assert cv2.imwrite(str(directory/f'T_{name}_{key}.png'),img,[cv2.IMWRITE_PNG_COMPRESSION,4])
    print(name,key,flush=True)



