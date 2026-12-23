"""Public CC0 donors for the Breakwater weather profiles."""
from pathlib import Path
import argparse,hashlib,json,time
ROOT=Path(__file__).resolve().parent
RAW=ROOT/'Raw'
READY=ROOT/'Ready'
WORK=ROOT/'work'
INDEX=RAW/'sources.json'
LICENSE='https://creativecommons.org/publicdomain/zero/1.0/'

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def donors():
    return json.loads(INDEX.read_text()) if INDEX.is_file() else {}

def retrieve(name,data):
    import requests
    assert data['license']==LICENSE and data['file'].startswith('https://cdn.freesound.org/previews/')
    path=RAW/(name+'.mp3')
    if path.exists() and ('sha256' not in data or data['sha256']==digest(path)):
        data['sha256']=digest(path)
        return data
    r=requests.get(data['file'],timeout=45)
    r.raise_for_status()
    audio=r.content
    if r.headers.get('Content-Type','').split(';')[0]!='audio/mpeg' or len(audio)<1024:
        raise ValueError(f'Unexpected audio for {name}')
    checksum=hashlib.sha256(audio).hexdigest()
    if 'sha256' in data and checksum!=data['sha256']:
        raise ValueError(f'New source data for {name}, review before using')
    data['sha256']=checksum
    path.write_bytes(audio)
    print(f"{name:14s} {data['author']:18s} {data['title']} ({len(audio)} bytes)",flush=True)
    return data

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('assets',nargs='*')
    args=parser.parse_args()
    data=donors()
    for name in (args.assets or list(data)):
        path=RAW/(name+'.mp3')
        if path.is_file() and data[name]['sha256']==digest(path):continue
        retrieve(name,data[name])
        time.sleep(8.)
