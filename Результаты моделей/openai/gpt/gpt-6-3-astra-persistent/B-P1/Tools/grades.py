"""Report road generation metrics from -TideCheck=roadstats logs."""
import sys
import statistics
def report(name):
    with open(name,encoding="utf-8-sig",errors="replace") as f:
        rows=[list(map(float,line.split("ROADSTATS ")[1].split())) for line in f if "ROADSTATS " in line]
    if not rows:return
    data=list(zip(*rows))
    print(name,len(rows),"seeds. Mean %.1f routes %.2f km in %d probes"%(
        statistics.mean(data[1]),statistics.mean(data[3])*.001,sum(data[2])))
    print("Portion of length")
    print("   ".join("%s %.2f%%"%(k,sum(values)*100/sum(data[3])) for k,values in
         zip(("steep","bank","ledge","hairpin","parallel","blocked","low"),data[4:11])))
    for label,idx in [("grade",11),("bank",12),("shoulder",13)]:
        print("  %-9s peak %.2f (seed %d) median peak %.2f"%(label,max(data[idx]),int(max(rows,key=lambda a:a[idx])[0]),statistics.median(data[idx])))
for arg in sys.argv[1:]:report(arg)
