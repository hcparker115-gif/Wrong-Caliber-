"""Yard tug, depot hopper and later deck hardware."""
from bw_kit import *
from match_line import refine
import cart
def hopper():
    # Use the production unfused shell with its four real padeye bores. Stop before bake.
    import hopper2 as kit
    class PartsReady(Exception):pass
    def stop(*a):raise PartsReady
    old=kit.pack,kit.h.reset,kit.lib
    kit.pack=stop;kit.h.reset=w.MATS.clear
    try:
        try:kit.hopper_bin()
        except PartsReady:pass
    finally:kit.pack,kit.h.reset,kit.lib=old
    tags={getattr(kit,k):v for k,v in dict(green='teal',iron='iron',steel='steel',dark='blued',paint='secondary',
          yellow='safety',rubber='rubber',oxide='oxide',zinc='patina',red='red',cream='cream').items()}
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    for o in kit.h.parts():
        o['swatch']=tags.get(o.data.materials[0],'safety')
        if any(m.type=='BOOLEAN' for m in o.modifiers):
            me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear();o.data=me
        elif o.name.startswith('box'):refine([o],.002)
    for o in list(bpy.context.scene.objects):
        if o.get('cutter'):bpy.data.objects.remove(o,do_unlink=True)
def models(n):
    if n=='AmmoHopper':
        hopper();return 1
    if not n.startswith('Cart'):return later(n)
    cart.TABLE[n][0]()
    for o in list(bpy.context.scene.objects):
        p=o.location;k=o['swatch']
        if k=='orange':
            o['swatch']='yellow' if n=='Cart_Steer' else 'secondary' if o.name.startswith('cyl') else 'teal'
            if abs(p.x-.366)<.001:o['swatch']='safety'
        if k=='yellow':o['swatch']='safety' if n!='Cart_Body' or o.name.startswith('tube') else 'yellow'
        if k=='teal':o['swatch']='lens16'
        if k=='cloth':o['swatch']='vinyl'
        if k=='oxide':o['swatch']='iron'
        if n=='Cart_Body' and o.name.startswith('box') and k not in ('cloth','black','lamp','red'):refine([o],.002)
    if n=='Cart_Body':
        for t in S:
            for x in (-.51,.478):
                box((.082,.01,.104),(x,t*.649,.557),'secondary',.002)
                for z in (.525,.592):drum((x,t*.656,z),.008,.008,'steel',6)
            box((.238,.008,.073),(.033,t*.65,.528),'serial')
            for x in (-.112,.178):drum((x,t*.657,.529),.008,.01,'patina',6)
            for x in (-.646,.612):
                drum((x,t*.571,.845),.069,.014,'yellow',16,'Z')
            for y in (.282,.555):drum((1.699,t*y,.427),.012,.002,'steel',6,'X')
    if n=='Cart_Wheel':
        for s in S:
            for j in range(8):
                a=j*pi/4
                drum((.096*sin(a),s*.102,.096*cos(a)),.019,.006,'iron',10)
    return 1


def later(n):
    import bt13_kit as bt,bt13_house,bt13_gear,wk14_models,up15_models
    prefix,key=n.split('_',1)
    bt.d.bits=[]
    bt.rng.seed({'BT':1311,'WK':1400,'UP':1500}[prefix]+sum(map(ord,key)))
    module={'BT':bt13_house if hasattr(bt13_house,key) else bt13_gear,'WK':wk14_models,'UP':up15_models}[prefix]
    getattr(module,key)()
    lit={'BT':bt.lit,'WK':wk14_models.lit,'UP':set()}[prefix]
    bits=[(o,k) for o,k in bt.d.bits if k not in lit]
    keep={o for o,k in bits}
    for o in list(bpy.context.scene.objects):
        if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
    keys=bt.layout(sorted({k for o,k in bits}))
    g=ceil(sqrt(len(keys)))
    artkeys='brname view nautical charts cable deckno watch one two three feedin out load line up upbay post times railco tare salvor loadup bell caution keep intake'.split()
    for o,k in bits:
        p=o.location
        tag={'armour':'secondary','ocean':'teal','peacock':'teal','sea':'teal','carriage':'teal','bands':'stripe','rust':'oxide',
             'glass':'lens16','twilight':'lens16','haze':'lens16','claret':'company','denim':'blue','honey':'wood',
             'oilskin':'safety','sailcloth':'ivory','ink':'black','tread':'rubber','bulb':'lamp','port':'red','loam':'walnut'}.get(k,k)
        if k=='yellow':
            tag='safety' if n in ('UP_Gallery','UP_Gallery_Rail','UP_Gallery_End','UP_Lift','BT_Tower','WK_Press','WK_Assembly') else 'yellow'
            if n in ('WK_Press_Ram','WK_Assembly_Arm','WK_Assembly_Fore') and o.name.startswith('box'):tag='guard'
        if k=='cream' and o.name.startswith('box') and max(o.dimensions)>110 and prefix=='BT':tag='secondary'
        if k in artkeys:
            tag=f'@3:{g}:{keys.index(k)}:{k}'
        if k in ('teal','peacock','ocean','armour','carriage','iron','yellow','slate') and o.name.startswith('box') and not any(o.rotation_euler) and not n.startswith(('UP_Gallery','BT_Tower','WK_Press_Wheel','UP_Train','UP_Lift')):
            refine([o],.0025,.01)
        o['swatch']=tag
    return .01
