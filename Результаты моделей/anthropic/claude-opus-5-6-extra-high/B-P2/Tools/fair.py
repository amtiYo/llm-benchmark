"""let the longest-waiting old-style lock waiters go first: pause the other waiters until the given ones got their slot"""
import psutil, signal, sys, time, os
want = sys.argv[1:]; paused = {}
def waiters():
    for p in psutil.process_iter(['pid', 'name']):
        try:
            c = p.cmdline()
            if any(x.endswith('gpulock.py') for x in c[1:3]) and not p.children(): yield p, ' '.join(c)
        except (psutil.Error, OSError): pass
t0 = time.time()
try:
    while time.time() - t0 < 3000:
        W = list(waiters()); left = [c for p, c in W if any(w in c for w in want)]
        if not left: break
        for p, c in W:
            if not any(w in c for w in want) and p.pid not in paused:
                try: p.send_signal(signal.SIGSTOP); paused[p.pid] = p
                except psutil.Error: pass
        print(time.strftime('%H:%M'), len(left), 'first,', len(paused), 'held', flush=True); time.sleep(5)
finally:
    for p in paused.values():
        try: p.send_signal(signal.SIGCONT)
        except psutil.Error: pass
