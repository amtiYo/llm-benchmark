"""A small selection of CC0 acoustic notes for the original score."""
from pathlib import Path
import urllib.parse,requests,json,hashlib
home=Path(__file__).absolute().parent
pit=home/'Orchestra'
revision='440300901dfe9275fd84e0b7763af1f8443ae62e'
base='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/'+revision+'/'
chosen={
 'cello':'Strings/Cello Section/susvib/susvib_D2_v3_1.wav',
 'cello2':'Strings/Cello Section/susvib/susvib_G1_v3_1.wav',
 'spicc':'Strings/Cello Section/spic/spic_E1_v2_RR1.wav',
 'spicc2':'Strings/Cello Section/spic/spic_G1_v2_RR2.wav',
 'spicc3':'Strings/Cello Section/spic/spic_D2_v2_RR1.wav',
 'viola':'Strings/Viola Section/susvib/ViolaEns_susvib_A3_v2_1.wav',
 'violin':'Strings/Violin Section/susVib/VlnEns_susVib_C4_v2.wav',
 'high':'Strings/Violin Section/Spic/VlnEns_Spic_D3_v2_rr1.wav',
 'vibrato':'Strings/Cello Section/trem/trem_A2_v2_1.wav',
 'horn':'Brass/F Horn/sus/MOHorn_sus_D2_v2_1.wav',
 'bass':'Strings/Solo Contrabass/SusNV/BKCtbss_SusNV_E0_v3_rr1.wav',
 'tenor':'Brass/Tenor Trombone/sus/tenortbn_sus_D2_v3_1.wav',
 'brass':'Brass/F Horn/stac/MOHorn_stac_A2_v2_rr1.wav',
 'drum':'Percussion/BDrumNewhit_v6_rr1_Sum.wav',
 'snare':'Percussion/Snare2-HitSN_v5_rr2_Sum.wav',
 'snare2':'Percussion/Snare2-HitSN_v3_rr1_Sum.wav',
 'log':'Percussion/LogDrumLo_MedM_v3_rr1_Sum.wav',
 'swell':'Percussion/susCymb1-cresc-Short_v1.wav',
 'timpani':'Percussion/Timpani/Timpani2_Hit_v3_rr1_Sum.wav'
}
if __name__=='__main__':
    pit.mkdir(exist_ok=True)
    file=home/'orchestra.json'
    if file.exists():roster=json.loads(file.read_text())
    else:
        entries=home.parents[2]/'.local/VSCO.json'
        data=json.loads(entries.read_text()) if entries.exists() else requests.get('https://api.github.com/repos/sgossner/VSCO-2-CE/git/trees/'+revision+'?recursive=1',timeout=40).json()
        roster={x['path']:x['sha'] for x in data['tree'] if x['path'] in chosen.values()}
        file.write_text(json.dumps(roster,indent=2)+'\n')
    sess=requests.Session()
    for name,p in chosen.items():
        dest=pit/(name+'.wav')
        if p not in roster:
            print('Unknown',name,p,flush=True)
            continue
        if not dest.exists():
            r=sess.get(base+urllib.parse.quote(p),timeout=(12,58))
            if r.status_code!=200:
                print(name,r.status_code,len(r.content),flush=True)
                continue
            b=r.content
        else:b=dest.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==roster[p],name
        print(name,len(b),flush=True)
        if not dest.exists():dest.write_bytes(b)
