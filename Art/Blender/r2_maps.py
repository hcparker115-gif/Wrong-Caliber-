"""Boulevard trade enamels. Same UV bleed and four channels as Finders."""
import sys
sys.dont_write_bytecode=True
import fk_maps as fk
from fk_maps import wm,Image,ImageFont,ImageDraw,np,sm
old=fk.artwork
ivory='#f3dfb5'; gold='#dfb865'; ox='#802f26'; blue='#192e3a'; black='#24211e'; green='#245340'
boards={
'district':('D I S T R I C T   2',blue,ivory,'GILB____'),
'limit':('11 m',ivory,black,'impact'),
'stop':('STOP',ox,ivory,'impact'),
'hotel':('G R A N D    H O T E L',ox,gold,'BOD_B'),
'sale':('S A L E',ox,ivory,'ROCKB'),
'store':('M A R L O W   &   S O N S',blue,gold,'BOD_B'),
'tram':('09   MUNICIPAL  BATHS',black,ivory,'GILC____'),
'fleet':('317',ox,gold,'ROCKB'),
'bank':('B O U L E V A R D    B A N K',blue,gold,'BOD_B'),
'lunch':('CLOSED FOR LUNCH',ivory,ox,'GILC____'),
'title':('THE   LAST   PICTU  E   SH W',ivory,black,'impact'),
'cinema':('R I A L T O',ox,ivory,'GILB____'),
'chemist':('C H E M I S T',green,ivory,'ROCKB'),
'refill':('NO REFILLS',ivory,green,'GILB____'),
'welder':('W E L D I N G',blue,ivory,'impact'),
'job':('JOB TOO SMALL',gold,black,'GILC____'),
'pawn':('P A W N B R O K E R',ox,gold,'BOD_B'),
'gold':('WE BUY GOLD',blue,gold,'GILB____'),
'tooth':('ZOMBIE',ivory,black,'impact')}
wm.palette.update({'emerald':'4adc75 60 1','jade':'255846 143 18','gilt':'d7a34e 96 185','bone':'e3cfa7 157 1','velvet':'59232a 226 0','verdigris':'477471 174 78','frost':'81908a 82 50'})
def paint(k,n):
    if k in ('showA','showB'):
        bg,fg=('#223746','#db944f') if k=='showA' else ('#842919','#e0c285')
        im=Image.new('RGB',(600,950),bg);d=ImageDraw.Draw(im)
        d.rectangle((32,52,568,898),outline=fg,width=11)
        for j in range(8):
            d.polygon([(260,700),(60+j*61,150),(93+j*61,150)],fg)
        d.ellipse((129,221,476,574),ivory)
        for j in range(10):
            x=53+j*50;top=365+(j*71)%248
            d.rectangle((x,top,x+50,711),black)
            for z in range(top+9,700,26):d.rectangle((x+13,z,x+25,z+12),fg)
        d.polygon([(187,712),(243,501),(216,401),(385,380),(348,507),(441,712)],bg)
        d.ellipse((222,293,385,468),black)
        d.polygon([(132,369),(220,323),(232,245),(354,226),(397,314),(468,330)],black)
        fo=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',91)
        d.text((300,790),'MIDNIGHT' if k=='showA' else 'LAST CALL',font=fo,fill=ivory,anchor='mm')
        return np.asarray(im.resize((n,n)),np.float32)
    if k=='casings':
        rng=np.random.default_rng(91)
        im=Image.new('RGB',(n,n),'#422914')
        for j in range(2550):
            x,y=rng.uniform(0,n,2);angle=rng.uniform(0,6.28)
            h=int(rng.uniform(.021,.067)*n);a,b=h*np.cos(angle),h*np.sin(angle)
            col=rng.choice(['#9c6026','#cf903a','#e0ad5e','#d9b073','#874526','#ac7c3d'])
            d=ImageDraw.Draw(im)
            for v,w in [('#321c12',.33),(col,.22)]:
                d.line((x,y,x+a,y+b),v,max(2,int(w*h)))
            d.line((x,y,x+.72*a,y+.72*b),'#f3cd87',1)
            d.line((x+.15*b,y-.15*a,x-.15*b,y+.15*a),'#e0b66a',2)
        return np.array(im,np.float32)
    if k in ('sash','sash2','factory','blindwall'):
        im=Image.new('RGB',(600,600),'#312d28')
        d=ImageDraw.Draw(im)
        for j in range(4 if k=='factory' else 2):
            ncol=4 if k=='factory' else 2
            for i,(l,h) in enumerate([(24,168),(179,581)]):
                x=14+j*572/ncol;w=572/ncol-10
                d.rectangle((x,l,x+w,h),['#22343a','#29393d','#303c3d','#202725'][(j+2*i)%4])
                d.line((x,l,x+w,l),'#8b8069',5)
                if k=='sash2' and j==1:d.polygon([(x,l),(x+w,l),(x+w,h),(x+w*.68,h-33),(x+w*.52,h-10),(x+w*.5,h-150),(x+5,h-131)],'#161818')
                if k=='blindwall':
                    for z in range(l+2,h,13):d.rectangle((x,z,x+w,z+9),'#88755c')
        return np.asarray(im.resize((n,n)),np.float32)
    if k not in boards:return old(k,n)
    txt,bg,fg,font=boards[k]
    N=1000
    im=Image.new('RGB',(N,N),bg);d=ImageDraw.Draw(im)
    def line(t,c,x,y,w,h,f):
        fo=ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',232)
        a,b,r,s=fo.getbbox(t)
        mask=Image.new('L',(r-a+6,s-b+6))
        ImageDraw.Draw(mask).text((3-a,3-b),t,255,font=fo)
        im.paste(c,(x,y,x+w,y+h),mask.resize((w,h),Image.Resampling.LANCZOS))
    if k=='limit':
        d.ellipse((34,34,966,966),fill=ivory,outline=ox,width=84)
        for s in (-1,1):
            d.polygon([(500,500+s*157),(407,500+s*308),(593,500+s*308)],black)
        line(txt,fg,206,389,588,222,font)
    else:
        d.rectangle((53,69,947,931),outline=fg,width=7)
        d.rectangle((64,108,936,892),outline=fg,width=3)
        if k=='job':
            line('NO',ox,93,154,297,690,'impact')
            line(txt,fg,416,342,487,315,font)
        elif k=='title':
            for y in range(160,881,113):d.line((64,y,936,y),'#bba986',4)
            line(txt,fg,96,242,808,516,font)
        else:line(txt,fg,96,208,808,584,font)
    return np.asarray(im.resize((n,n),Image.Resampling.LANCZOS),np.float32)
fk.artwork=paint
wm.swatch=lambda k,n,seed: (fk.street if k=='brick' else fk.swatch)(k,n,seed)
if __name__=='__main__':
    name,*ks=sys.argv[1:]
    wm.keys[name]=ks
    wm.bake(name)
    if name=='R2_Gate':
        from g12_gate import sign_maps
        sign_maps(wm,name)
    import scenery_audit
    scenery_audit.maps(name)
