"""Builds the in-game credits text from ArtSrc/CREDITS.md"""
import re, os, collections
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in open(f'{R}/ArtSrc/CREDITS.md') if l.startswith('| ') and not l.startswith('| Pack')]
O = ['# Salient', 'Game code, models, animation systems, effects and world generator made for this game.', 'Built with Unreal Engine. Unreal is a trademark or registered trademark of Epic Games, Inc.', 'Soldier animations: Unreal Engine mannequin animation set, included with Unreal Engine.', '', '# Fonts', 'Barlow Condensed by Jeremy Tribby, SIL Open Font License 1.1', 'B612 Mono by the B612 Project Authors, SIL Open Font License 1.1', '']
by = collections.OrderedDict()
for r in rows:
    if len(r) < 5: continue
    pack, a, au, lic, url = r[0], r[1], r[2], r[3], r[4]; free = 'CC0' in lic or 'ublic' in lic; by.setdefault('Sounds' if pack == 'audio' else 'Textures', []).append((free, a, au, lic, url))
for k, L in by.items():
    O.append('# ' + k); need = [x for x in L if not x[0]]; cc0 = [x for x in L if x[0]]
    for _, a, au, lic, url in need: O += [f'{a} by {au}, {lic}', '   ' + url]
    g = collections.OrderedDict()
    for _, a, au, lic, url in cc0: g.setdefault(au, []).append(re.sub(r'\s*\(.*?\)', '', a))
    for au, xs in g.items():
        line = f'{au} (CC0): '
        for i, x in enumerate(xs):
            t = x + (', ' if i < len(xs) - 1 else '')
            if len(line) + len(t) > 105: O.append(line); line = '   '
            line += t
        O.append(line)
    O.append('')
os.makedirs(f'{R}/Salient/Content/Data', exist_ok=True); open(f'{R}/Salient/Content/Data/credits.txt', 'w').write('\n'.join(O)); print(len(O), 'lines')
