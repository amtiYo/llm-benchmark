"""Check repeated islands in a TideTelemetry capture for a stale rematch state."""
import csv
from collections import defaultdict
from pathlib import Path
import sys

def compare(filename):
    by_seed=defaultdict(list)
    with Path(filename).open(encoding="utf-8-sig",newline="") as src:
        for record in csv.DictReader(src):
            groups=by_seed[record['seed']]
            if record["id"]=="0":
                groups.append([])
            groups[-1].append(tuple(record.values()))
    total=0
    failed=0
    for seed,groups in by_seed.items():
        first=groups[0]
        if len(first)!=36:
            raise ValueError(f'Expected 36 pilots for seed {seed}, found {len(first)}')
        if len(groups)<2:
            continue
        repeats=len(groups)
        same=sum(record==first for record in groups)
        print(f'{filename}   seed {seed}   {same} of {repeats} identical groups of 36 pilots')
        total+=repeats
        failed+=repeats-same
    return failed or total==0

if __name__=="__main__":
    result=[compare(source) for source in sys.argv[1:]]
    if any(result) or not result:
        sys.exit(1)
