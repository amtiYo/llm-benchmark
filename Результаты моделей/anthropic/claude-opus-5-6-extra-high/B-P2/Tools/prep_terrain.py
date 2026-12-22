import json, os
from PIL import Image
r = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); src = f'{r}/ArtSrc/out/nature'; dst = f'{r}/ArtSrc/out/terarr'; os.makedirs(dst, exist_ok=True)
L = ['grass','drygrass','forest','dirt','mud','rock','scree','sand','wetsand','asphalt','gravelroad','field','scorch']; T = []
for l in L:
    for s in ('BCH','NRA'):
        im = Image.open(f'{src}/T_ter_{l}_{s}.png').convert('RGBA')
        if im.size != (1024,1024):
            ch = im.split(); im = Image.merge('RGBA', [c.resize((1024,1024), Image.LANCZOS) for c in ch])
        im.save(f'{dst}/TA_{l}_{s}.png'); T.append({'name': f'TA_{l}_{s}', 'file': f'TA_{l}_{s}.png', 'kind': 'bc' if s == 'BCH' else 'packed'})
json.dump({'textures': T}, open(f'{dst}/manifest.json', 'w'))
