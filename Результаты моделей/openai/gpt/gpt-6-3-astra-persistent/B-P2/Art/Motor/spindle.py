"""Propeller hub with clean geometry for translucent swept blades."""
from wing_prop import spinner,start,finish
if __name__=="__main__":
    hub=start("Hub")
    spinner(False)
    finish(hub,0)
