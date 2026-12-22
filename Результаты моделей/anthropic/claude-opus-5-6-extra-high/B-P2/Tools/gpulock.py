#!/usr/bin/env python3
"""Run a heavy command while holding a machine-wide slot lock (RAM/GPU is limited: 16 GB M1 Pro).
usage: gpulock.py [--slots N] cmd args...   (3 slots; only 1 while Unreal is running). First come, first served."""
import fcntl, os, sys, time, subprocess
a = sys.argv[1:]; slots = 3
if a and a[0] == '--slots': a = a[2:]
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Logs', 'locks'); q = os.path.join(d, 'q'); os.makedirs(q, exist_ok=True)
def alive(p):
    try: os.kill(int(p), 0); return True
    except Exception: return False
def ue_busy():
    try: return alive(open(os.path.join(d, 'ue.pid')).read())
    except Exception: return False
me = '%016d_%d' % (time.time() * 1000, os.getpid()); open(os.path.join(q, me), 'w').close(); fh = None
try:
    while fh is None:
        n = 1 if ue_busy() else slots; first = []
        for t in sorted(os.listdir(q)):
            if alive(t.split('_')[1]): first.append(t)
            else:
                try: os.remove(os.path.join(q, t))
                except OSError: pass
        if me in first[:1]:
            for i in range(n):
                f = open(os.path.join(d, f'gpu{i}.lock'), 'w')
                try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); fh = f; break
                except OSError: f.close()
        if fh is None: time.sleep(0.5)
finally:
    try: os.remove(os.path.join(q, me))
    except OSError: pass
os.nice(15)
sys.exit(subprocess.call(a))
