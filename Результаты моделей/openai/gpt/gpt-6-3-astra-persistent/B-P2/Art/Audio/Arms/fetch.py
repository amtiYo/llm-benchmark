"""Re-download missing CC0 source files if needed.
All donor recordings used by the authoring scripts are included in Raw.
The game only uses Ready/*.wav.
"""
from pathlib import Path
import argparse, hashlib, json, time
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'Raw'
INDEX=RAW/'sources.json'
LICENSE='https://creativecommons.org/publicdomain/zero/1.0/'

def existing():
    return json.loads(INDEX.read_text()) if INDEX.is_file() else {}

def file_hash(data):
    return hashlib.sha256(data).hexdigest()

def acquire(name,data):
    import requests
    assert data['license']==LICENSE and data['file'].startswith('https://cdn.freesound.org/previews/')
    path=RAW/(name+'.mp3')
    if path.exists() and ('sha256' not in data or data['sha256']==file_hash(path.read_bytes())):
        data['sha256']=file_hash(path.read_bytes())
        return data
    r=requests.get(data['file'],timeout=30)
    r.raise_for_status()
    audio=r.content
    if r.headers.get('Content-Type','').split(';')[0]!='audio/mpeg' or len(audio)<1024:
        raise ValueError(f'Unexpected audio for {name}')
    checksum=file_hash(audio)
    if 'sha256' in data and checksum!=data['sha256']:
        raise ValueError(f'New source data for {name}, review before using')
    data['sha256']=checksum
    path.write_bytes(audio)
    print(f"{name:14s} {data['author']:18s} {data['title']} ({len(audio)} bytes)",flush=True)
    return data

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('assets',nargs='*',help='Source stems from Raw/sources.json')
    args=parser.parse_args()
    data=existing()
    for name in (args.assets or list(data)):
        path=RAW/(name+'.mp3')
        if path.is_file() and data[name]['sha256']==file_hash(path.read_bytes()):continue
        acquire(name,data[name])
        time.sleep(8.)

if __name__=='__main__':main()
