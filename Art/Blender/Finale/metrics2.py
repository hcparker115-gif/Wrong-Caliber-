from shop import *
def info(*a):print('FIN',*a,flush=True)
def verts(o):return np.array([ue((o.matrix_world@v.co)*100) for v in o.data.vertices])
def bb(v):return [[round(float(x),3) for x in f(v,axis=0)] for f in (np.min,np.max)]
def world(v,r):
 m=rot('Z',-r['yaw'])@rot('Y',-r['pitch'])@rot('X',r['roll'])
 return ((v*[1,-1,1]*r['scale'])@np.array(m).T)*[1,-1,1]+r['position']
def write(path,obj):path.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')
