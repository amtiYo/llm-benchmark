"""Opening survival report for CSV files from -TideTelemetry."""
import csv, sys, statistics as stats
from collections import Counter
def summary(pilots,label):
    n=len(pilots)
    if n==0:return
    bare=[p for p in pilots if p['first']<0 and int(p['types'])&31 ==0]
    air=[p for p in pilots if p['land']<0]
    delay=[p['delay'] for p in pilots if p['delay']>=0]
    first=[p['fired'] for p in pilots if p['fired']>=0]
    def elapsed(p):
        return p['end']-p['land']
    late=[p for p in bare if p['land']>=0]
    q=lambda a,p:sorted(a or [0])[int((len(a)-1)*p)]
    sec=[elapsed(p) for p in pilots if p['land']>=0]
    fly=[p['land'] for p in pilots if p['land']>=0]
    contested=[elapsed(p) for p in late]
    def rate(m):return len(m)*100./n
    def loss(s):return rate([p for p in sec if p<s])
    print(f'{label:<15s} {n:4} {rate(air):4.1f} {rate(bare):4.1f} {rate(late):4.1f} {q(contested,.50):4.1f} {q(delay,.5):4.2f} {q(delay,.9):4.1f} {q(first,.5):4.1f} {loss(2):4.1f} {loss(5):4.1f} {loss(9):4.1f} {q(fly,.5):4.1f} {rate([p for p in pilots if p["fired"]<0]):4.1f} {rate([p for p in pilots if p["longest"]>8.]):4.1f}')
def read(src):
    with open(src,encoding="utf-8-sig") as f:
        return [{k:(v if k=='site' else float(v)) for k,v in row.items()} for row in csv.DictReader(f)]

if __name__=='__main__':
    print("                 n    air bare land life gear  p90 fire  <2s  <5s  <9s land  dry slow")
    for src in sys.argv[1:]:
        data=read(src)
        summary(data,src.split('/')[-1][:-4])
    if len(sys.argv)==2:
        for name,_ in Counter(p['site'] for p in data).most_common():
            summary([p for p in data if p['site']==name],name)
        for style in range(4):summary([p for p in data if p['style']==style],f'style {style}')
        summary([p for p in data if p['id']==0],'Player pilot')
