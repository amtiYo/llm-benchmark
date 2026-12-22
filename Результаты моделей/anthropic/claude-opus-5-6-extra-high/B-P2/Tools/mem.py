import psutil
r=[]
for p in psutil.process_iter(['pid','name','ppid']):
    try: m=p.memory_info().rss
    except Exception: m=-1
    try: c=' '.join(p.cmdline())[-110:]
    except Exception: c='?'
    r.append((m,p.info['pid'],p.info['name'],c))
r.sort(reverse=True)
for m,pid,n,c in r[:22]: print(f'{m/1e6:8.0f} MB {pid:6} {n[:22]:22} {c}')
v=psutil.virtual_memory(); s=psutil.swap_memory(); print('avail %.1f GB used %.1f  swap used %.1f GB'%(v.available/1e9,v.used/1e9,s.used/1e9))
