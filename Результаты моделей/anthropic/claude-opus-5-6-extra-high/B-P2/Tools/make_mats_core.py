import sys, os, unreal; sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0] if os.path.exists(sys.argv[0]) else __file__)))
import importlib, matlib; importlib.reload(matlib); from matlib import *
only = sys.argv[1:]
def want(n): return not only or n in only
mpc({'Wet': 0, 'Wind': 0.4, 'Night': 0, 'GasRadius': 1e7, 'GasOn': 0, 'Puddle': 0}, {'GasCenter': (0, 0, 0, 0), 'WindDir': (1, 0.3, 0, 0), 'SunDir': (0.5, 0.3, 0.7, 0), 'SunCol': (1, 1, 1, 1), 'SkyCol': (0.3, 0.4, 0.5, 1)})
LAY = ['grass', 'drygrass', 'forest', 'dirt', 'mud', 'rock', 'scree', 'sand', 'wetsand', 'asphalt', 'gravelroad', 'field', 'scorch']
if want('arrays'):
    for sfx, comp, srgb in (('BCH', unreal.TextureCompressionSettings.TC_BC7, True), ('NRA', unreal.TextureCompressionSettings.TC_BC7, False)):
        src = []
        for l in LAY:
            t = unreal.load_asset(f'/Game/Art/Textures/TA_{l}_{sfx}'); src.append(t)
        path = f'/Game/Art/Textures/TA_ter_{sfx}'
        if EAL.does_asset_exist(path): EAL.delete_asset(path)
        a = AT.create_asset(f'TA_ter_{sfx}', '/Game/Art/Textures', unreal.Texture2DArray, unreal.Texture2DArrayFactory()); a.set_editor_property('srgb', srgb); a.set_editor_property('compression_settings', comp); a.set_editor_property('source_textures', src); a.set_editor_property('srgb', srgb)
        EAL.save_loaded_asset(a); print('ARRAY', a.get_name(), a.blueprint_get_size_x() if hasattr(a, 'blueprint_get_size_x') else '')
if want('terrain'):
    M = Mat('M_terrain', tangent_space_normal=False)
    W = dict(HeightTex=M.texobj('HeightTex', 'T_ter_detailnoise'))
    vs = M.custom('''
float2 g = round((WP.xy + 153600.0) / Cell); float2 P0 = g * Cell - 153600.0;
float2 uv = ((P0 + 153600.0) / 75.0 + 0.5) / 4096.0; float h0 = Texture2DSampleLevel(HeightTex, HeightTexSampler, uv, 0).r * 40000.0 - 6000.0;
float d = distance(float3(P0, h0), ViewOrg.xyz); float k = saturate((d - Mst) / max(1.0, Rng * 0.96 - Mst));
float2 f = g - 2.0 * floor(g * 0.5); float2 P2 = P0 - f * k * Cell; float2 uv2 = ((P2 + 153600.0) / 75.0 + 0.5) / 4096.0;
float h = Texture2DSampleLevel(HeightTex, HeightTexSampler, uv2, 0).r * 40000.0 - 6000.0; return float3(P2 - WP.xy, h - WP.z);''',
        dict(WP=M.wpos(True), Cell=M.scalar('Cell', 75, 0), Rng=M.scalar('Rng', 10000, 1), Mst=M.scalar('Mst', 6000, 2), ViewOrg=M.vector('ViewOrg', (0, 0, 0)), **W), desc='terrain displacement')
    M.out(wpo=vs)
    ps = M.custom('''
#define TS View.MaterialTextureBilinearWrapedSampler
float2 P = WP.xy; float Zh = WP.z; float dist = distance(WP, ViewOrg.xyz);
float2 uH = ((P + 153600.0) / 75.0 + 0.5) / 4096.0; float2 uS = (P + 153600.0) / 307200.0;
float4 nt = Texture2DSample(NormalTex, NormalTexSampler, uH); float3 N = float3(nt.rg * 2.0 - 1.0, 0); N.z = sqrt(saturate(1.0 - dot(N.xy, N.xy))); float cav = nt.b;
float4 sp = Texture2DSample(SplatTex, SplatTexSampler, uS); float4 rd = Texture2DSample(RoadTex, RoadTexSampler, uS);
float3 mac = Texture2DSample(MacroTex, TS, P / 21000.0).rgb; float3 mac2 = Texture2DSample(MacroTex, TS, P / 4300.0 + 0.37).rgb; float3 mac3 = Texture2DSample(MacroTex, TS, P / 900.0 + 0.11).rgb;
float nz = (mac2.r - 0.5) * 0.7 + (mac3.r - 0.5) * 0.6; float w[13]; for (int i = 0; i < 13; i++) w[i] = 0;
float sl = N.z; float rock = smoothstep(0.80, 0.70, sl + nz * 0.10); float scr = smoothstep(0.90, 0.80, sl + nz * 0.12) * (1 - rock);
float dry = saturate((mac.r - 0.47) * 4.5 + (mac2.g - 0.5) * 1.6 + smoothstep(7000, 13000, Zh) * 0.8 - (cav - 0.5) * 2.0);
float beach = smoothstep(330, 230, Zh + nz * 160.0); float wetb = smoothstep(95, 40, Zh + nz * 40.0);
float fr = saturate(sp.r * 1.25 + nz * 0.5 * step(0.05, sp.r)); float dt = saturate(sp.b * 1.15 + nz * 0.55 * step(0.04, sp.b)); float sc = saturate(sp.a * 1.3 + nz * 0.5 * step(0.04, sp.a)); float fld = step(0.3, sp.g) * smoothstep(0.3, 0.5, sp.g + nz * 0.08);
w[0] = 1 - dry; w[1] = dry; float b = 1 - fr; w[0] *= b; w[1] *= b; w[2] = fr;
#define OVER(i, a) { float _a = saturate(a); for (int j = 0; j < 13; j++) w[j] *= 1 - _a; w[i] += _a; }
OVER(11, fld * step(sp.g, 0.8)) OVER(1, fld * step(0.8, sp.g) * 0.85) OVER(3, dt) OVER(6, scr * 0.85) OVER(7, beach * (1 - rock)) OVER(8, wetb * (1 - rock)) OVER(5, rock)
// roads: signed distance based so edges stay crisp at any distance
float typ = rd.a * 255.0; float rel = (rd.r * 255.0 - 128.0) / 0.32; float en = (mac3.g - 0.5) * 60.0 + (mac3.b - 0.5) * 26.0; float asp = 0, dirtR = 0, rw = 0; float3 mark = 0; float mk = 0; float fw = max(fwidth(rel), 1.0);
if (typ > 40.0)
{
  float inr = smoothstep(14 + fw, -14 - fw, rel + en * 0.55); float shd = smoothstep(150, 0, rel + en * 2.2);
  if (typ > 215.0 || (typ > 135.0 && typ < 215.0)) { rw = step(typ, 215.0); asp = inr; OVER(10, shd * 0.85 * (1 - rw)) OVER(3, shd * 0.4 * rw) OVER(9, asp)
     float s = abs(rd.g * 255.0 - 128.0) / (rw > 0.5 ? 0.07 : 0.25); float fs = max(fwidth(s), 0.8); float wl = rw > 0.5 ? 45.0 : 7.0; float ctr = smoothstep(wl + fs, wl - fs, s) * step(0.5, rd.b); float ed = smoothstep(wl * 0.8 + fs, wl * 0.8 - fs, abs(rel + (rw > 0.5 ? 120.0 : 34.0)));
     float wearm = saturate(0.35 + (mac3.r - 0.35) * 3.2) * smoothstep(0.02, 0.2, 1 - sp.a); mk = saturate(ctr + ed * (rw > 0.5 ? 1.0 : 0.75)) * wearm * step(200.0, 400.0 - fs) * saturate(1.2 - fw / 60.0); }
  else { float s = abs(rd.g * 255.0 - 128.0) / 0.25; float rut = exp(-pow((s - 82.0) / 34.0, 2.0)); float cr = 1 - rut; dirtR = inr; if (typ > 80.0) OVER(10, inr * (0.78 + 0.22 * rut)) else { OVER(3, inr * (0.45 + 0.5 * rut)) } }
}
OVER(12, sc * 0.9 * step(0.45, sc + nz)) OVER(3, sc * (1 - sc) * 1.6)
// top three layers
int a0 = 0, a1 = 0, a2 = 0; float b0 = -1, b1 = -1, b2 = -1; for (int m = 0; m < 13; m++) { float v = w[m]; if (v > b0) { b2 = b1; a2 = a1; b1 = b0; a1 = a0; b0 = v; a0 = m; } else if (v > b1) { b2 = b1; a2 = a1; b1 = v; a1 = m; } else if (v > b2) { b2 = v; a2 = m; } }
const float tile[13] = { 280, 170, 190, 190, 200, 620, 230, 350, 230, 300, 230, 320, 260 }; const float nst[13] = { 1.0, 1.0, 1.0, 1.0, 1.0, 1.6, 1.2, 0.9, 0.9, 0.8, 1.0, 1.5, 1.0 };
int id[3] = { a0, a1, a2 }; float bw[3] = { b0, b1, b2 }; float4 A[3]; float4 B[3]; float2 dx = ddx(P), dy = ddy(P); float dzx = ddx(Zh), dzy = ddy(Zh); float an = max(abs(N.x), abs(N.y));
for (int q = 0; q < 3; q++)
{
  A[q] = 0; B[q] = float4(0.5, 0.5, 0.8, 1); if (bw[q] < 0.012) { bw[q] = 0; continue; } float t = 1.0 / tile[id[q]]; float2 u = P * t; float2 ux = dx * t, uy = dy * t;
  if (id[q] == 5) { if (an > 0.62) { bool xz = abs(N.y) > abs(N.x); u = float2(xz ? P.x : P.y, -Zh) * t; ux = float2(xz ? dx.x : dx.y, -dzx) * t; uy = float2(xz ? dy.x : dy.y, -dzy) * t; } }
  A[q] = Texture2DArraySampleGrad(ArrA, TS, float3(u, id[q]), ux, uy); B[q] = Texture2DArraySampleGrad(ArrB, TS, float3(u, id[q]), ux, uy);
  if (dist > 2500.0 && id[q] != 9) { float ff = smoothstep(2500, 9000, dist); float s2 = 0.17; float4 A2 = Texture2DArraySampleGrad(ArrA, TS, float3(u * s2 + 0.3, id[q]), ux * s2, uy * s2); A[q] = lerp(A[q], A2, ff * 0.65); }
}
float hm = max(max(A[0].a * step(0.001, bw[0]) + bw[0] * 1.4, A[1].a * step(0.001, bw[1]) + bw[1] * 1.4), A[2].a * step(0.001, bw[2]) + bw[2] * 1.4) - 0.22; float tw = 0; float3 col = 0; float4 nr = 0; float ns = 0;
for (int c = 0; c < 3; c++) { float ww = bw[c] > 0 ? max(0, A[c].a + bw[c] * 1.4 - hm) : 0; tw += ww; col += A[c].rgb * ww; nr += B[c] * ww; ns += nst[id[c]] * ww; } tw = max(tw, 1e-4); col /= tw; nr /= tw; ns /= tw;
// colour variation: hue drift over the island, dark hollows, bleached crests
float veg = saturate(w[0] + w[1] + w[2] * 0.6); col *= lerp(1.0, 0.68 + 0.62 * mac.g, 0.75); col = lerp(col, col * float3(1.16, 1.03, 0.72), veg * saturate((mac.b - 0.45) * 2.4)); col = lerp(col, col * float3(0.80, 0.98, 0.80), veg * saturate((mac2.b - 0.5) * 2.0)); col *= 1.0 - saturate((cav - 0.505) * 2.6) * 0.45;
col = lerp(col, col * lerp(float3(0.82, 0.8, 0.76), float3(1.15, 1.12, 1.05), mac2.g) * 1.02, asp); if (rw > 0.5) col = lerp(col, col * 1.7 + 0.018, asp); col = lerp(col, float3(0.46, 0.45, 0.41), mk * asp * 0.85);
float rgh = nr.b; float ao = nr.a; float wl2 = saturate(Wet + wetb * 0.9 + smoothstep(16.0, 0.0, Zh) * step(-50, Zh)); float por = 1 - 0.35 * asp; col *= lerp(1.0, 0.52, wl2 * por); rgh = lerp(rgh, rgh * 0.52, wl2);
float pud = Puddle * smoothstep(0.985, 0.9975, sl) * smoothstep(0.50, 0.60, cav + (mac2.r - 0.5) * 0.35 + asp * 0.05 + dirtR * 0.1) * smoothstep(0.62, 0.35, A[0].a); rgh = lerp(rgh, 0.06, pud); col *= 1 - 0.45 * pud;
if (Zh < 0) col *= lerp(1.0, 0.25, saturate(-Zh / 900.0));
float2 tn = (nr.rg * 2.0 - 1.0) * ns * (1 - pud) * (1 - saturate((dist - 6000) / 30000) * 0.6); float3 T = normalize(cross(float3(0, 1, 0), N)); float3 Bt = cross(N, T); float3 Nw = normalize(N + T * tn.x + Bt * tn.y);
OutN = Nw; OutR = clamp(rgh, 0.05, 1); OutAO = ao; OutS = lerp(0.32, 0.5, saturate(asp + wl2 + rock)); return saturate(col);''',
        dict(WP=M.wpos(), ViewOrg=M.vector('ViewOrg', (0, 0, 0)), NormalTex=M.texobj('NormalTex', 'T_ter_detailnoise'), SplatTex=M.texobj('SplatTex', 'T_ter_detailnoise'), RoadTex=M.texobj('RoadTex', 'T_ter_detailnoise'), MacroTex=M.texobj('MacroTex', 'T_ter_macro'),
             ArrA=M.texobj('ArrA', unreal.load_asset('/Game/Art/Textures/TA_ter_BCH'), ST.SAMPLERTYPE_COLOR), ArrB=M.texobj('ArrB', unreal.load_asset('/Game/Art/Textures/TA_ter_NRA'), ST.SAMPLERTYPE_LINEAR_COLOR), Wet=M.mpc('Wet'), Puddle=M.mpc('Puddle')),
        T3, [('OutN', T3), ('OutR', T1), ('OutAO', T1), ('OutS', T1)], desc='terrain surface')
    M.out(bc=ps, n=(ps, 'OutN'), r=(ps, 'OutR'), ao=(ps, 'OutAO'), s=(ps, 'OutS')); M.done()
