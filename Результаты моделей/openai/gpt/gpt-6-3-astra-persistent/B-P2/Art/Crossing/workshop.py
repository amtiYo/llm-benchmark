"""Access the original offline tools shared with the Breakwater motor pool."""
import os,sys
from pathlib import Path
ROOT=Path(__file__).parent.resolve()
TOOLS=ROOT.parent/'Motor'
CACHE=ROOT/'.cache'
CACHE.mkdir(exist_ok=True)
sys.path.insert(0,str(TOOLS))
import forge,look,atlas
forge.WORK=look.WORK=CACHE
atlas.HERE=ROOT
os.environ['TMPDIR']=str(CACHE)
from forge import *
from fleet import disk,handle
from validate import check
import numpy as np
DTYPE=np.dtype([('p','3f4'),('n','3f4'),('uv','2f4'),('c','4u1'),('m','4f4')])
TEMP='--temp' in sys.argv or 'CROSS_STAGE' in os.environ
OUTPUT=CACHE if TEMP else DEST
