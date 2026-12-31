exec((__import__('pathlib').Path(__file__).parent/'clearance.py').read_text().split('results=[]')[0])
import subprocess,shutil
testdir=tmp/'elbow';testdir.mkdir(exist_ok=True)
shutil.copyfile(tmp/'tris.dat',testdir/'tris.dat')
N=json.loads((tmp/'probe.json').read_text())
base=np.fromfile(tmp/'p0.dat','f').reshape(-1,3)
q=base[40037:40235];z=q[:,2]
m=np.clip((z-1080)/156,0,1);m=(m*m*(3-2*m))[:,None]
src=np.c_[q,np.ones(len(q))]
A=np.c_[src*m,src*(1-m)]
mt=np.linalg.pinv(A)
trials=[(.08,1),(.18,1),(.27,1),(.4,1),(.6,1),(1.,1),(.35,1.16),(.13,1.1),(.37,.93),(-.1,1.)]
for i,(bias,scale) in enumerate(trials):
 pose=np.fromfile(tmp/'p36.dat','f').reshape(-1,3)
 c=mt@pose[40037:40235]
 S=src.copy();S[:,:3]=q.mean(0)+(q-q.mean(0))*scale
 w=m*(1-bias)+bias
 pose[40037:40235]=np.c_[S*w,S*(1-w)]@c
 pose.tofile(testdir/f'p{i}.dat')
subprocess.run([str(tmp/'probe.exe')]+list(map(str,N[:3]+[len(trials)])),cwd=testdir,check=True)
for i,(bias,scale) in enumerate(trials):
 print(bias,scale,(np.fromfile(testdir/f'view{i}.dat','u1')>=2).sum())
