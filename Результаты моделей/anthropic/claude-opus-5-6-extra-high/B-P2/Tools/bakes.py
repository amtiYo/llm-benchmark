"""bakes.py stop|cont|list|hold <pid>: pause or resume this project's own Blender/python bakes (nothing else on the machine). hold: keep them paused while <pid> lives."""
import psutil, sys, signal, os, time
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); a = sys.argv[1]
def mine():
    for p in psutil.process_iter(['pid', 'name']):
        try:
            n = p.info['name'] or ''
            if n != 'Blender' and not n.lower().startswith('python'): continue
            c = p.cmdline(); fx = any(os.path.basename(x).startswith('fx_') for x in c[1:6])
            if (n == 'Blender' or fx) and (p.cwd().startswith(root) or root in ' '.join(c)): yield p, ' '.join(c)
        except (psutil.Error, OSError): pass
def sig(s):
    for p, c in mine():
        try:
            if s != signal.SIGSTOP or p.status() != 'stopped': p.send_signal(s)
        except psutil.Error: pass
if a == 'stop': sig(signal.SIGSTOP)
if a == 'cont': sig(signal.SIGCONT)
if a == 'list': [print(p.pid, p.status(), c[-70:]) for p, c in mine()]
if a == 'hold':
    try:
        while psutil.pid_exists(int(sys.argv[2])): sig(signal.SIGSTOP); time.sleep(1.5)
    finally: sig(signal.SIGCONT)
