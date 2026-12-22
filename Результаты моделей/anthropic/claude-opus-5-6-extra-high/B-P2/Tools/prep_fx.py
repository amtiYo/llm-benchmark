"""resizes the vfx flipbooks so that they fit into texture arrays; missing ones get a procedural stand-in"""
import numpy as np, os, json, sys
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ArtSrc', 'out')); S, O = R + '/vfx', R + '/fxarr'
M = {'ExplBig': 'expl_big', 'ExplDirt': 'expl_dirt', 'SmokeLoop': 'smoke_loop', 'Puff': 'smoke_puff', 'ExplAir': 'expl_air', 'DustWall': 'dust_wall', 'Splash': 'water_splash', 'Spray': 'water_spray'}
A = {'Fire': 'fire_loop', 'Muzzle': 'muzzle', 'Glow': 'glow', 'Spark': 'spark'}
def standin(seed):
    rng = np.random.default_rng(seed); n = 256; y, x = np.mgrid[0:n, 0:n] / n * 2 - 1; r1 = np.zeros((2048, 2048, 4), np.float32); r2 = r1.copy()
    def noise(f):
        g = rng.random((f + 2, f + 2)); im = Image.fromarray((g * 255).astype('u1')).resize((n, n), Image.BICUBIC); return np.asarray(im, np.float32) / 255
    base = [noise(f) for f in (4, 8, 16, 32)]
    for k in range(64):
        t = k / 63; nz = sum(np.roll(b, int(k * (i + 1) * 0.6), 0) / 1.7 ** i for i, b in enumerate(base)) / 2.1; r = np.hypot(x, y); d = np.clip((0.78 - r) * 1.6 + (nz - 0.5) * 1.9, 0, 1) * np.clip(1.15 - t, 0, 1) * np.clip((0.96 - r) * 9, 0, 1); d = d ** 0.8
        gx = np.clip(0.5 + x * 0.42 + (nz - .5) * .5, 0, 1); gy = np.clip(0.5 - y * 0.42 + (nz - .5) * .5, 0, 1); a = np.stack([gx, gy, 1 - d * 0.75, d], -1); b = np.stack([1 - gx, 1 - gy, 0.45 + nz * 0.4, 0 * d], -1); c, w = k % 8 * n, k // 8 * n; r1[w:w + n, c:c + n] = a; r2[w:w + n, c:c + n] = b
    return r1, r2
mf = []
def save(a, n):
    p = f'{O}/{n}.png'; im = a if isinstance(a, Image.Image) else Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1'), 'RGBA'); im.save(p, compress_level=1); mf.append({'name': n, 'file': n + '.png', 'kind': 'packed', 'size': im.size[0]})
for i, (k, v) in enumerate(M.items()):
    ok = all(os.path.exists(f'{S}/T_fx_{v}_{l}.png') for l in ('L1', 'L2')); print(k, 'real' if ok else 'STAND-IN')
    if ok:
        for l in ('L1', 'L2'): im = Image.open(f'{S}/T_fx_{v}_{l}.png').convert('RGBA'); save(im if im.size == (2048, 2048) else im.resize((2048, 2048), Image.LANCZOS), f'TA_fx_{k}_{l}')
    else: a, b = standin(i); save(a, f'TA_fx_{k}_L1'); save(b, f'TA_fx_{k}_L2')
for k, v in A.items():
    p = f'{S}/T_fx_{v}.png'; ok = os.path.exists(p); print(k, 'real' if ok else 'STAND-IN')
    if ok: im = Image.open(p).convert('RGBA'); save(im.resize((2048, 2048), Image.LANCZOS) if im.size != (2048, 2048) else im, f'TA_fx_{k}')
    else:
        n = 2048; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n; g = {'Fire': 8, 'Muzzle': 4}.get(k, 1); u, w = (x * g) % 1 * 2 - 1, (y * g) % 1 * 2 - 1; r = np.hypot(u * (4 if k == 'Spark' else 1), w); d = np.clip(1 - r, 0, 1) ** 2; save(np.stack([d * 0 + 1, d * 0.3 + 0.6, d * 0.7 + 0.1, d], -1), f'TA_fx_{k}')
json.dump({'textures': mf}, open(f'{O}/manifest.json', 'w'))
