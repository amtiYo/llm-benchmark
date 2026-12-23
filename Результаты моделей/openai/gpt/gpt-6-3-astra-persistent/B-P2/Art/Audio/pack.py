"""Lossless interleaved PCM bank. Playback starts without runtime file seeks."""
from pathlib import Path
import wave,struct,hashlib
audio=Path(__file__).absolute().parent
game=audio.parents[1]
folder=game/'Content'/'Soundbank'
folder.mkdir(parents=True,exist_ok=True)
bank=folder/'Breakwater.bwa'
entry=struct.Struct('<48sIIII')
names=set()
songs=sorted(audio.glob('*/Ready/*.wav'),key=lambda p:p.stem)
songs=[p for p in songs if not p.name.startswith('.')]
tmp=bank.with_suffix('.part')
with tmp.open('wb') as out:
    out.write(struct.pack('<4sIII',b'BWA2',len(songs),entry.size,0))
    offset=16+len(songs)*entry.size
    rows=[]
    for path in songs:
        with wave.open(str(path),'rb') as f:
            assert f.getsampwidth()==2 and f.getnchannels() in (1,2) and f.getframerate() in (24000,32000,44100,48000)
            key=path.stem.encode('ascii')
            assert len(key)<48 and key.lower() not in names and f.getnframes()>1,path
            names.add(key.lower())
            n=f.getnframes()
            rows.append(entry.pack(key,offset,n,f.getnchannels(),f.getframerate()))
            offset+=n*2*f.getnchannels()
    for row in rows:out.write(row)
    for path in songs:
        with wave.open(str(path),'rb') as f:
            out.write(f.readframes(f.getnframes()))
    assert out.tell()==offset
tmp.replace(bank)
print(bank.name,len(songs),'clips',round(bank.stat().st_size/2**20,2),'MiB',hashlib.sha256(bank.read_bytes()).hexdigest()[:14])
