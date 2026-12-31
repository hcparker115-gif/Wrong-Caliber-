"""Preserve full target names in UE Interchange's FBX and ufbx parsers.
Both strip <deformer>_ from matching channels. Blender names the deformer
after the mesh. Change only that container string, retaining FBX record sizes,
object ids, geometry, channel names, node names and references.
"""
from pathlib import Path
import re
import struct

def preserve(folder):
    for mesh, neutral in [('Cup','H3C'),('Chain','H3Chn'),('Pouch','H3Bag'),('Rag','H3R')]:
        for path in (folder/mesh).glob('SK_*.fbx'):
            data=path.read_bytes()
            end=b'\x00\x01DeformerS'+struct.pack('<I',10)+b'BlendShape'
            assert data.count(end)==1, path
            pos=data.index(end)
            matches=list(re.finditer(rb'S(.\x00\x00\x00)([A-Za-z0-9_.]+)$',data[max(0,pos-45):pos],re.S))
            assert len(matches)==1,path
            length,name=matches[0].groups()
            assert struct.unpack('<I',length)[0]==10+len(name)
            if name.startswith(neutral.encode()):continue
            assert name.split(b'.')[0]==mesh.encode(),(path,name)
            marker=name.replace(mesh.encode(),neutral.encode(),1)
            patched=data[:pos-len(name)]+marker+data[pos:]
            assert len(patched)==len(data)
            path.write_bytes(patched)
            print('Interchange',path.name,name,marker,flush=True)

if __name__=='__main__':preserve(Path(__file__).resolve().parents[2]/'ExportHero3')
