import sys
sys.dont_write_bytecode=True
from bw_kit_maps import tread,build
import city_maps
city_maps.P['rolled']=('697880',124,167)
original=city_maps.patch
def fresh(k,n):
    if k!='rolled':return original(k,n)
    a=original('steel',n)
    a[:,:,:3]=a[:,:,:3]*[.70,.81,.91]
    return a
city_maps.patch=fresh
name,n,*keys=sys.argv[1:]
(tread(name,int(n)) if '_Surface' in name else build(name,int(n),keys))
