"""Distinguish hardware and loop contacts from body leather entering the pants."""
exec((__import__('pathlib').Path(__file__).parent/'clearance.py').read_text().split('results=[]')[0])
idx=items['Pouch'][1];bind=np.fromfile(tmp/'p0.dat','f').reshape(-1,3)
results=[]
# Both keepers, both rings, and their closing studs precede the main pouch in construction.
# Two rows on each of six stations, doubled on return. Four-sided circumferential frame.
start=2*(24+4*4*5+3*10)
def rank(q):
 r=q-np.array([54,-238,863])
 x=r[:,0]*np.cos(-1.41)+r[:,1]*np.sin(-1.41)
 return np.where(x>30,'front',np.where(x<0,'back','side'))
for j,e in enumerate(json.loads((out/'Contacts.json').read_text())):
 pos=np.fromfile(tmp/f'p{j}.dat','f').reshape(-1,3).astype('d')
 labels=rank(bind[idx]);labels[:start]='loops'
 checks={k:test(pos[idx[labels==k]],pos[items['Drill'][0]]) for k in ('front','back','side','loops')}
 results.append([e['clip'],e['frame'],checks])
print('max', {k:max(row[2][k] for row in results) for k in checks},flush=True)
(out/'PouchContact.json').write_text(json.dumps(results,indent=1))
