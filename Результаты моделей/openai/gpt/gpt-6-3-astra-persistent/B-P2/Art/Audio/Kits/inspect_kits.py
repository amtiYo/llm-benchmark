"""Reproducible, silent spectral inspection. The optional classifier is separate."""
from kitmix import *
from cove import STYLE
from hardware import MOUNTS
import survey
from support import CUES
survey.WORK=WORK

def cards():
    survey.image([('GQuiet'+name,clip('GQuiet'+name+'0')) for name in STYLE],
                 'reports',1.31,1100,115)
    survey.image([(name,clip(name)) for name in ('GQuietBolt0','GQuietBoltLast0','GFitCan','GFitMX','GFitLamp')],
                 'cycle',1.73,1100,138)
    survey.image([(name,clip(name)) for name in ('GFlipUp','GFlipDown','GLampOn','GLampOff','GShove0','GShove1','GNVDown','GNVUp','GQFar0','GQFar1','GQFar2')],
                 'motion',.849,1040,106)

    survey.image([(name,clip(name)[:count(1.172)]) for name in CUES],
                 'support',1.174,1050,112)

def identify():
    from audit import Classifier
    m=Classifier()
    for name in STYLE:
        cadence=VOICES[name].cadence
        seq=blank(max(1.,5*cadence))
        for i in range(5):play(seq,i*cadence,clip('GQuiet'+name+str(i%4)))
        print(name,m.summary(m.predict(clip('GQuiet'+name+'0')),4),'   burst',m.summary(m.predict(seq),3))
    for i in range(3):print('Distant',i,m.summary(m.predict(clip('GQFar'+str(i))),4))
    for name in CUES:print(name,m.summary(m.predict(clip(name)),4))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--classify',action='store_true')
    args=parser.parse_args()
    cards()
    if args.classify:identify()
