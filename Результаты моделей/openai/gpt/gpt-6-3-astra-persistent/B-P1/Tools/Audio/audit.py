"""Measure the 32 kHz stereo signal rendered by -TideAudioAudit."""
from pathlib import Path
import numpy as np
from scipy import signal
import wave
root=Path(__file__).resolve().parents[2]/'Saved'/'Tests'
a=np.fromfile(root/'audit.f32',dtype='<f4').reshape(-1,2)
assert np.isfinite(a).all()
assert len(a)==3170*512
def db(a):return 20*np.log10(np.maximum(1e-10,a))
rms=lambda a:float(np.mean(a**2)**.5)
print('Peak, RMS, DC, stereo difference RMS in dBFS',np.round(db([np.max(abs(a)),rms(a),np.abs(a.mean()),rms(a[:,0]-a[:,1])]),2))
tp=np.max(np.abs(signal.resample_poly(a,4,1,axis=0)))
print('4x intersample peak in dBTP',round(db(tp),3))
for name,start,end in [('crossing',0,1.9),('launch',2.,3.),('canopy',4.,5.),('surge',5.65,6.45),('breaker',8.63,9.1),('prism',10.04,10.56),('vortex',12.38,12.85),('blast',13,13.55),('loop',14.61,15.1),('skip',15.,15.4),('catch',15.59,15.9),('steam',16.,16.8),('geyser',17.07,18.64),('victory',20.79,23.33),('squall',25.01,27.29),('thermal',27.84,29.03),('transfer',31.75,33.23),('adjust',33.57,33.82),('surge-view',34.26,34.53),('breaker-view',35.26,35.55),('prism-view',36.24,36.57),('vortex-view',37.24,37.57),('loop-view',38.23,38.52),('settle',39.22,39.46),('survey',40.75,41.27),('horn',41.58,43.68),('bow_spray',45.36,46.94),('grip',48.1,48.33),('pull',48.38,48.77),('aid',49.54,50.43)]:
 s=a[int(start*32000):int(end*32000)]
 print('%-10s %5.2f RMS  %5.2f peak'%(name,db(rms(s)),db(np.max(np.abs(s)))))
 assert .011<rms(s)<.6
assert abs(a.mean())<.005 and .02<rms(a)<.43 and np.max(np.abs(a))<.988
assert tp<=1.02 and rms(a[:,0]-a[:,1])>.015
with wave.open(str(root/'mix-preview.wav'),'wb') as out:
 out.setnchannels(2);out.setsampwidth(2);out.setframerate(32000)
 out.writeframes(np.int16(np.clip(a,-1.,1.)*32767).tobytes())
