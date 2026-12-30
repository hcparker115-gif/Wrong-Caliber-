"""Clothing tints and riot equipment swatches for two existing rig UV sets."""
from sv16_maps import *
wm.palette.update(shell16='252f34 167 48',pad16='475958 173 55',visor16='1c3039 59 168',tape16='e8c369 152 22',
                  rim16='939d99 150 175',scuff16='91b9c2 82 154')
for src,dst in [('C','E'),('B','F')]:
    root=wm.ROOT/'Export'/'Zombie'
    folder=root/f'Zombie_{dst}_LOD0';folder.mkdir(exist_ok=True)
    for j,c in enumerate(('BaseColor','Roughness','Metallic','Normal')):
        orig=f'Zombie_{src}_LOD0'
        a=cv2.imread(str(root/orig/f'T_{orig}_{c}.png'),-1)
        assert a.shape[:2]==(2048,2048)
        if c=='BaseColor':
            b=a.astype('f')
            if dst=='E':
                b=b*[.81,.75,.61]+np.mean(b,axis=2)[:,:,None]*.086
            else:
                b=b*[.85,1.1,.89]
            a=np.clip(b,0,255).astype('uint8')
        if dst=='E':
            a[256:]=cv2.resize(a,(2048,1792),interpolation=cv2.INTER_AREA)
            for i,key in enumerate(('shell16','pad16','visor16','tape16','rim16','scuff16','blued','iron')):
                tile=np.clip(wm.swatch(key,256,1600+i)[j],0,255).astype('uint8')
                a[:256,256*i:256*i+256]=tile[:,:,::-1] if tile.ndim==3 else tile[:,:,None] if a.ndim==3 else tile
        assert cv2.imwrite(str(folder/f'T_Zombie_{dst}_LOD0_{c}.png'),a,[cv2.IMWRITE_PNG_COMPRESSION,2])
        assert cv2.imread(str(folder/f'T_Zombie_{dst}_LOD0_{c}.png'),-1).shape==a.shape
    print('ATLAS',dst,flush=True)
