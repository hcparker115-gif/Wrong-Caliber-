"""Create a human socket sheet and a companion machine-readable inventory."""
import json,struct,shutil
from pathlib import Path
from haul_fit import *
def report(reg,stage,folder,dest,publish):
    rows=[];data={};total=0;bytecount=0
    for key,p in reg.items():
        n=p.name;path=stage/n;test=json.loads((stage/(n+'.json')).read_text())
        assert len(list(path.iterdir()))==6
        for tag in ('BaseColor','Roughness','Metallic','Normal','Paint'):
            file=path/f'T_{n}_{tag}.png'
            with open(file,'rb') as fd:header=fd.read(33)
            assert struct.unpack('>II',header[16:24])==(p.size,p.size) and header[24]==8
            if tag=='Paint':assert header[25]==2
        dims=[round(hi-lo,2) for lo,hi in zip(*test['bounds'])]
        x,y,z=p.origin;loc=[round(x,2),round(-y,2) or 0,round(z,2)]
        angles=[-28.81,0,0] if key=='Steer' else [0,0,0]
        motion=p.motion
        if key in shoes:loc='Axles';angles='L 0 / R yaw 180'
        total+=test['tris'];bytecount+=sum(t.stat().st_size for t in path.iterdir())
        data[n]=dict(socket=p.socket,ue_cm=loc,pitch_yaw_roll=angles,motion=motion,dimensions_cm=dims,triangles=test['tris'],max_triangles=p.limit,maps=p.size,blender_bounds_cm=test['bounds'])
        fmt=lambda v:', '.join(f'{a:g}' for a in v) if isinstance(v,list) else v
        rows.append(f"| `{n}` | {p.socket} | {fmt(loc)} | {fmt(angles)} | {motion} | {fmt(dims)} | {test['tris']:,} | {p.size//1024}K | {p.desc} |")
    info=json.loads((folder/'ramp.json').read_text())
    hits=json.loads((stage/'contacts.json').read_text())
    data_out=dict(parts=data,hub_x=dict(zip(frames,axles)),hub_abs_y=87,hub_z=36,bytes=bytecount,triangles=total)
    (folder/'inventory.json').write_text(json.dumps(data_out,indent=2))
    (folder/'contacts.json').write_text(json.dumps(hits,indent=2))
    lines=[]
    for frame in frames:
        d=info[frame]
        w=d['work'][2];s=d['stowed'][2]
        lines.append('| TK_'+frame+' | '+' × '.join(f'{x:.1f}' for x in w)+' | '+' × '.join(f'{x:.1f}' for x in s)+' | '+' | '.join(' / '.join(f'{x:.1f}' for x in d[k]) for k in ['260_supported','580_supported','260_legacy','580_legacy'])+' |')
    project=folder.parents[2]
    template=(Path(__file__).parent/'haul_notes.md').read_text(encoding='utf8')
    doc=template.replace('@@ROWS@@','\n'.join(rows)).replace('@@SIZES@@','\n'.join(lines)).replace('@@COUNT@@',str(len(reg))).replace('@@TRIS@@',f'{total:,}').replace('@@MB@@',f'{bytecount/1e6:.1f}').replace('@@CHECKS@@',f"{hits['probes']:,}")
    (project/'Docs'/'TRUCK-KIT.md').write_text(doc,encoding='utf8')
    print('INVENTORY',len(reg),total,bytecount,flush=True)
    if publish:
        assert set(hits['pairs'])<={'Auto_762 / Auto_Yoke','Auto_Base / Auto_Yoke','Auto_Base / GunRing','Cab_Deck / Cab_Deck_Glass','Cab_Plate / Cab_Plate_Glass'}
        assert all(not (dest/p.name).exists() for p in reg.values()),'Already published. No existing folder will be overwritten.'
        for p in reg.values():
            shutil.copytree(stage/p.name,dest/p.name)
            for t in (stage/p.name).iterdir():assert t.read_bytes()==(dest/p.name/t.name).read_bytes()

