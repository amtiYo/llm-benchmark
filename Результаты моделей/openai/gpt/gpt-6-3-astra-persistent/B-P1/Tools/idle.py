"""Inspect movement in generated matches and identify repeat stalls."""
from pathlib import Path
import csv,sys,collections,re,statistics
for arg in sys.argv[1:]:
    rows=list(csv.DictReader(Path(arg).open(encoding='utf-8-sig')))
    if not rows: continue
    offenders=sorted([p for p in rows if float(p["longest"])>8.],key=lambda p:-float(p["longest"]))
    log=Path(arg).with_suffix('.console')
    message=collections.defaultdict(list)
    counts=collections.Counter()
    if log.exists():
        for l in log.open(encoding="utf-8-sig",errors="replace"):
            if not " STALL " in l: continue
            row=l.split(' STALL ')[1].strip()
            key,t,desc=row.split(' ',2)
            who=[n.split('@')[0] for n in desc.split(' ') if '@' in n]
            counts[who[0] if who else 'open']+=1
            message[key].append((float(t),desc))
    print(arg,len(rows),'pilots',len(offenders),'slow',round(100*len(offenders)/len(rows),3),'percent',
          sum(float(r['longest'])>20 for r in rows),'over 20s', 'mean', round(statistics.mean(float(r["slow"]) for r in rows),3))
    print(counts.most_common(9))
    for p in offenders[:10]:
        key=p['seed']+'/'+p['id']
        msg=message[key]
        line=' '.join('%.1f'%n for n,desc in msg)
        desc=next((x for n,x in msg if abs(float(x.split()[1])-float(p['x']))<3.4),msg[0][1] if msg else '')
        print(key,p['longest'],p['site'],line,desc[:154])
