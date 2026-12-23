"""Entry point for the complete heavy scenery set."""
from ironworks import atlasBuild,dockrun
import refinery,crane,signals,quarry,service,skiff
DOCK={}
for group in [refinery,crane,signals,quarry,service,skiff]:
    assert not set(group.MODELS).intersection(DOCK)
    DOCK.update(group.MODELS)
if __name__=='__main__':dockrun(DOCK)
