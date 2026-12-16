"""Report bot behaviour in unattended full matches recorded with -TideTelemetry."""
import argparse
import csv
from collections import defaultdict
from statistics import median, mean

def show(pilots, label):
    def group(key):
        return [r[key] for r in pilots]
    def percent(test):
        return 100 * sum(test(r) for r in pilots)/len(pilots)
    avg = lambda name: mean(group(name))
    pickups = [t for t in group('delay') if t>=0]
    print(f"{label:14} {len(pilots):5d} {avg('rank'):4.1f} {avg('kills'):4.2f} {percent(lambda r:r['first']<0 and not r['types']):4.1f} "
          f"{percent(lambda r:r['fired']<0):4.1f} {median(pickups) if pickups else 0:4.1f} {percent(lambda r:r['longest']>8.):4.1f} "
          f"{avg('slow'):5.1f} {percent(lambda r:r['down']==-1):4.1f} {avg('ride'):5.1f} {avg('steps'):5.1f} {avg('quiet'):5.1f} {avg('shots'):5.1f}")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table')
    parser.add_argument('--group',default='site',choices=['site','first','style','types','seed'])
    args=parser.parse_args()
    with open(args.table,encoding="utf-8-sig") as src:
        pilots=[{k:(v if k=='site' else float(v)) for k,v in row.items()} for row in csv.DictReader(src)]
    print("                   n rank    K bare idle loot  >8s  slow zone  ride steps quiet shots")
    show(pilots,'all')
    groups=defaultdict(list)
    for r in pilots:
        groups[r[args.group]].append(r)
    for k,sub in sorted(groups.items(),key=lambda g:-len(g[1]))[:21]:
        show(sub,str(k))
    print("Longest interruptions")
    for p in sorted(pilots,key=lambda r:-r['longest'])[:5]:
        print("{seed:6.0f}/{id:<2.0f} {site:<13} {longest:>5.1f} s at {x:>7.1f} {y:>7.1f} {z:>6.1f} item {item:3.0f}".format(**p))

if __name__=="__main__":
    main()
