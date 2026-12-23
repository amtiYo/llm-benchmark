"""CC0 nature recordings used in Breakwater. No account or full download required."""
from pathlib import Path
import hashlib,json,requests,sys
home=Path(__file__).absolute().parent
raw=home/'Raw'
authors=[
('denia',581283,'Ozigosi',3076666,'CricketssummerDenia.wav'),
('surf',671271,'vkrajcin',14653170,'waves on Janice beach.mp3'),
('bird',628029,'Kimskell',3311539,'Blackbird.wav'),
('gulls',468080,'Kinoton',2247456,'Seagull Swarm at Port'),
('wash',659002,'Tom_Kaszuba',11673893,'Waves Lapping Shore.'),
('oak',523389,'Anya_Media',2010973,'Forest, close up of trees rustling in the wind.wav'),
]
if __name__=='__main__':
    raw.mkdir(exist_ok=True)
    index=raw/'source.json'
    data=json.loads(index.read_text()) if index.exists() else {}
    for stem,sound,name,author,title in authors:
        if len(sys.argv)>1 and stem not in sys.argv[1:]:continue
        url=f'https://cdn.freesound.org/previews/{sound//1000}/{sound}_{author}-hq.mp3'
        dst=raw/(stem+'.mp3')
        if not dst.exists():
            r=requests.get(url,timeout=(9,36))
            print(sound,r.status_code,len(r.content),flush=True)
            if r.status_code==429:break
            if r.status_code!=200 or r.headers.get('Content-Type','').split(';')[0]!='audio/mpeg':continue
            if stem in data:assert data[stem]['sha256']==hashlib.sha256(r.content).hexdigest()
            dst.write_bytes(r.content)
        data[stem]=dict(title=title,author=name,page=f'https://freesound.org/people/{name}/sounds/{sound}/',
                         license='https://creativecommons.org/publicdomain/zero/1.0/',url=url,
                         sha256=hashlib.sha256(dst.read_bytes()).hexdigest())
        index.write_text(json.dumps(data,indent=2)+'\n')
        print(stem,len(dst.read_bytes()),flush=True)
