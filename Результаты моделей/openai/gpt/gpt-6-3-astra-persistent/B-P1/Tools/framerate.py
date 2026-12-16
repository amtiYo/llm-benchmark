"""Compare frame-time distributions from identical, offscreen camera passes."""
import argparse
from pathlib import Path
import re

def read(path):
    results={}
    for line in path.read_text(errors="replace").splitlines():
        if "COURSE " not in line or " frames=" not in line:
            continue
        name,values=line.split("COURSE ")[-1].split(" ",1)
        results[name]={k:float(v) for k,v in re.findall(r"([A-Za-z0-9]+)=(-?[0-9.]+)",values)}
    return results

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths",type=Path,nargs="+")
    p.add_argument("-m","--metric",default="p95")
    args=p.parse_args()
    cols=[read(path) for path in args.paths]
    keys=list(dict.fromkeys(k for c in cols for k in c))
    if not keys:
        raise SystemExit("No course measurements")
    if len(cols)>1:
        print(f"{args.metric:>16} "+" ".join(f"{f.stem:>12}" for f in args.paths))
        for key in keys:
            print(f"{key:>16} "+" ".join(f"{a.get(key,{}).get(args.metric,float('nan')):12.2f}" for a in cols))
    else:
        metrics=["FPS","p50","p95","p99","max","game","render","gpu"]
        print(" "*16+"".join(f"{m:>9}" for m in metrics))
        for key,row in cols[0].items():
            print(f"{key:>16}"+''.join(f"{row.get(k,float('nan')):9.2f}" for k in metrics))
