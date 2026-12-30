"""Through-bore retrofit for the K bridge, Y telescope, deck-centred single jack.
UE positive Y translation is Blender negative Y. No continuous parts are scaled."""
from bw_kit import *

def sleeve():
    # K's solid end gates would sever a translating tip. Retain the K length,
    # replace each crossplate with two separate cheek plates.
    for s in S:
        x=s*.42
        for z in (.522,.969):box((.074,15.4,.052),(x,0,z),'yellow',.005)
        box((.035,15.4,.434),(x,0,.744),'orange',.004)
        for j in range(31):
            y=(j-15)*.5
            box((.063,.04,.438),(s*.425,y,.744),'iron')
            if j%3==0:pin((s*.444,y,.75),'X',.024)
        for t in S:
            box((.059,.25,.477),(s*.425,t*7.565,.743),'teal',.011)
            for z in (.657,.852):pin((s*.444,t*7.572,z),'X',.025)
            for j in range(4):
                box((.015,.162,.122),(s*.451,t*(7.18-j*.235),.782),'black')
            # Captive strips bear on the rails inside the sleeve.
            if t>0:
                for z in (.504,.915):box((.029,15.37,.041),(s*.391,0,z),'steel')
            for j in range(3):box((.008,.035,.289),(s*.455,t*(7.491+j*.074),.733),'cream',0,0)
def tip():
    # Inner runner clear bore 72.6 cm. Head rollers pass between the two flanges.
    for s in S:
        x=s*.368
        box((.01,15.4,.496),(x,0,.695),'teal')
        for z in (.422,.96):box((.065,15.4,.044),(s*.341,0,z),'steel',.004)
        for j in range(15):
            y=(j-7)*.96
            box((.008,.093,.413),(s*.367,y,.69),'iron')
            box((.01,.798,.064),(s*.376,y,.706),'cream' if j%3 else 'yellow')
        # Extension graduations, short transverse witness marks and a no-go band.
        for j in range(-14,15):
            box((.009,.037,.128 if j%2 else .063),(s*.38,j*.5,.806),'yellow')
        for t in S:
            box((.014,1.26,.217),(s*.38,t*6.695,.678),'black')
            strip(s*.3895,t*6.695,.678,1.21,.198,5,'X')
            box((.056,.15,.55),(s*.338,7.61*t,.692),'orange',.006)
            for z in (.604,.824):pin((s*.355,7.63*t,z),'X',.019)
    for t in S:
        box((.716,.116,.568),(0,t*7.63,.693),'yellow',.014)
        box((.651,.03,.241),(0,t*7.694,.697),'black')
        strip(0,t*7.713,.693,.631,.213,5)
        for s in S:
            box((.138,.048,.126),(s*.199,t*7.711,.883),'red',.012)
            box((.132,.087,.083),(s*.179,t*7.58,.55),'rubber',.008)
def leg():
    # Mounted at deck level. Slideway and ram sockets stay within ±14 cm.
    box((.835,.28,.106),(0,0,.053),'iron',.011)
    for t in S:
        for s in S:pin((.34*t,.085*s,.114),'Z',.031)
        x=t*.192
        C(.117,3.907,(x,0,2.076),'teal','Z',14)
        for z in (.235,.811,3.703,4.021):
            C(.132,.126,(x,0,z),'iron' if z<1 else 'orange','Z',14)
        C(.089,.024,(x,0,4.095),'black','Z',14)
        rod((x+t*.14,0,.261),(x+t*.14,0,3.916),.021,'black')
        for z in (.26,1.682,3.838):box((.173,.067,.068),(x+t*.089,0,z),'steel')
    box((.242,.128,3.793),(0,0,2.044),'slate')
    for z in (.68,1.703,3.58):
        box((.686,.23,.128),(0,0,z),'yellow',.009)
        for t in S:pin((t*.267,-.127,z),'Y',.034)
    box((.429,.095,.62),(0,-.086,1.244),'teal',.018)
    box((.311,.023,.403),(0,-.133,1.228),'black')
    for i in range(3):C(.039,.02,((i-1)*.094,-.148,1.309),('lamp','cream','red')[i],'Y',10)
    for s in S:box((.048,.058,.108),(s*.077,-.144,1.146),'steel',.005)
def rod_pair():
    # Descending shafts use recessed wells, retaining bearing engagement at +400.
    for s in S:
        C(.079,4.488,(s*.192,0,1.873),'steel','Z',16)
        C(.102,.111,(s*.192,0,4.091),'orange','Z',14)
    box((.639,.566,.108),(0,.148,4.146),'iron',.011)
    for s in S:box((.093,.418,.149),(s*.219,.136,4.067),'teal',.009)
def buffer():
    box((.149,.371,.397),(0,0,.16),'orange',.011)
    box((.152,.371,.113),(0,0,.331),'iron',.007)
    for s in S:pin((0,s*.189,.149),'Y',.044)
table=dict(Crane_Sleeve=(sleeve,9000,2048),Crane_Boom_Tip=(tip,3000,2048),
           Crane_Leg=(leg,3000,2048),Crane_Rod=(rod_pair,3000,2048),Crane_Stop=(buffer,3000,2048))
