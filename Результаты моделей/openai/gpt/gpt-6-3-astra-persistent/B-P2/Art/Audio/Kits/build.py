"""Deterministic production of the complete equipment bank."""
import cove, hardware, support

def main():
    for name in cove.STYLE:
        for i in range(4):cove.report(name,i)
    for i in range(2):cove.report('Bolt',i,True)
    for i in range(3):cove.distant(i)
    for i in range(2):hardware.shove(i)
    for k in hardware.MOUNTS:hardware.install(k)
    for up in (False,True):
        hardware.flip(up)
        hardware.lamp(up)
        hardware.night(up)
    support.build()

if __name__=='__main__':main()
