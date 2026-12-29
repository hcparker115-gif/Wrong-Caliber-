"""prof.py <run.out> [min ms]: the GPU cost tree of a -wcprofile run (last frame captured)."""
import re, sys
rows = []
for l in open(sys.argv[1], encoding='utf8', errors='ignore'):
    if 'LogRHI' in l and '┃' in l and ' ms' in l:
        c = [x.strip() for x in l.split('┃')]; rows.append((float(re.findall(r'([\d.]+) ms', l)[-1]), c[-1] or c[-2]))
for ms, n in rows:
    if ms >= float(sys.argv[2] if len(sys.argv) > 2 else .3): print(f'{ms:7.2f}  {n[:110]}')
