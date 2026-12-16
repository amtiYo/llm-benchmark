"""Report vehicle traversal results from the roadtest simulation."""
from collections import Counter
import sys
import re
for path in sys.argv[1:]:
    rows=[]
    blocks=Counter()
    for line in open(path,encoding="utf-8-sig",errors="replace"):
        if 'TRACKSTATS ' in line:
            rows.append([float(x) for x in line.split('TRACKSTATS ')[1].split()])
        if 'DRIVECHECK ' in line:
            values=line.split('DRIVECHECK ')[1].split()
            if values[4]=='0':
                blocks[values[10]]+=1
    if not rows:continue
    _,count,passed,total,driven,out,wild,seconds,deviation,_=map(sum,zip(*rows))
    print('%s, %d seeds, %d/%d runs complete (%.2f%%)'%(path,len(rows),passed,count,100*passed/count))
    print('  %.2f/%.2f km (%.2f%%), %.1f km/h mean, %.2f m average error, %.2f%% over 2.31 m, %.3f%% over 3.44 m'%(
        driven*.001,total*.001,100*driven/total,3.6*driven/seconds,deviation/driven,100*out/driven,100*wild/driven))
    if blocks:print('  Closest obstructions',dict(blocks.most_common(9)))
