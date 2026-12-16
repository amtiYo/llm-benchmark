"""Cross-check every source mesh with the final Unreal render sections."""
from pathlib import Path
import sys,struct,re
source=Path(__file__).resolve().parents[1]/'Content'/'Forge'
record=re.compile(r'FORGED (\w+) level=(\d+) faces=(\d+)/(\d+) section=(-?\d+)')
actual={}
for log in sys.argv[1:]:
    for k,i,t,a,m in record.findall(Path(log).read_text(errors="replace")):
        actual[k+('_lod'+i if i!='0' else '')]=(int(t),int(a),int(m))
count=faces=rendered=diff=cards=0
issues=[]
for f in sorted(source.glob('*.rip')):
    name=f.stem
    with f.open('rb') as binary:
        key,n,ct=struct.unpack('<4sII',binary.read(12))
    count+=1
    faces+=ct
    card=int(name.startswith('leaf_') and '_lod' in name and n==4 and ct==2)
    cards+=card
    if key!=b'RIP1' or f.stat().st_size!=12+52*n+12*ct:
        issues.append((name,'source size'))
    if name not in actual:
        issues.append((name,'missing'))
        continue
    rt,raw,slot=actual[name]
    if min(rt,raw)<1 or rt>raw or raw>ct or rt<ct*.995 or slot!=card:
        issues.append((name,ct,rt,raw,slot))
    rendered+=rt
    diff+=int(rt!=ct)
print(f"{count} levels | {cards} distant tree cards | {rendered:,} of {faces:,} triangles | {diff} levels with degenerate faces removed | {len(issues)} issues")
for issue in issues[:20]:print(*issue)
if issues:raise SystemExit(1)
