import sys, os, unreal; sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0] if os.path.exists(sys.argv[0]) else __file__)))
import importlib, matlib; importlib.reload(matlib); from matlib import *
only = sys.argv[1:]
def want(n): return not only or n in only
WHITE = unreal.load_asset('/Engine/EngineResources/WhiteSquareTexture'); FLAT = unreal.load_asset('/Engine/EngineMaterials/DefaultNormal')
BM, SM = unreal.BlendMode, unreal.MaterialShadingModel
def tint3(M, i, d=1.0): return M.e(unreal.MaterialExpressionPerInstanceCustomData, const_default_value=float(d), data_index=i)
UNPACK = 'float3 unpk(float f) { return 0; }'
# ---- standard opaque surfaces (props, buildings, vehicles, weapons) share one graph
def surface(name, inst=True, weapon=False, vehicle=False, two=False, building=False, mask=False, rock=False):
    M = Mat(name, two_sided=two, blend_mode=BM.BLEND_MASKED, opacity_mask_clip_value=0.4) if mask else Mat(name, two_sided=two); uv = M.custom('return UV * S + float2(Scroll, 0);', dict(UV=M.uv(0), S=M.scalar('UVScale', 1), Scroll=M.scalar('Scroll', 0, 2) if vehicle else 0.0), T2)
    BC = M.sample('BC', WHITE, uv=uv); N = M.sample('N', FLAT, ST.SAMPLERTYPE_NORMAL, uv=uv); O = M.sample('ORM', 'T_ter_detailnoise', ST.SAMPLERTYPE_MASKS, uv=uv)
    I = dict(BC=(BC, 'RGB'), N=(N, 'RGB'), O=(O, 'RGB'), Tint=M.vector('Tint', (1, 1, 1)), WP=M.wpos(), VN=M.e(unreal.MaterialExpressionVertexNormalWS), Wet=M.mpc('Wet'), WetScale=M.scalar('WetScale', 1), RScale=M.scalar('RoughScale', 1), Mac=M.texobj('MacroTex', 'T_ter_macro'), Grime=M.scalar('Grime', 0.0 if weapon else 0.5))
    if building: I.update(C0=tint3(M, 0, -1), C1=tint3(M, 1, -1), C2=tint3(M, 2, 0), Slot=M.scalar('TintSlot', 0))
    elif vehicle: I.update(C2=M.scalar('Burn', 0, 0), C1=M.scalar('Dirt', 0.35, 1), C0=-1.0, Slot=0.0)
    elif inst: I.update(C0=tint3(M, 0, -1), C1=-1.0, C2=tint3(M, 1, 0), Slot=M.scalar('TintSlot', 1))
    else: I.update(C0=-1.0, C1=-1.0, C2=0.0, Slot=0.0)
    col = M.custom('''
#define TS View.MaterialTextureBilinearWrapedSampler
float3 c = BC * Tint.rgb; float ao = O.r, r = O.g * RScale, m = O.b;
float pk = Slot < 0.5 ? -1.0 : (Slot < 1.5 ? C0 : C1); if (pk >= 0) { float3 t = float3(floor(pk / 65536.0), floor(fmod(pk, 65536.0) / 256.0), fmod(pk, 256.0)) / 255.0; c = BC * t * t; }
float2 u = abs(VN.x) > abs(VN.y) ? WP.yz : WP.xz; if (abs(VN.z) > 0.8) u = WP.xy;
if (Grime > 0.01) { float3 g1 = Texture2DSample(Mac, TS, u / float2(520, 1400)).rgb; float3 g2 = Texture2DSample(Mac, TS, u / 1700.0 + 0.4).rgb; float st = saturate((g1.r * 0.6 + g2.g * 0.7 - 0.52) * 2.2); c *= lerp(1.0, float3(0.62, 0.57, 0.50), st * Grime); r = saturate(r + st * 0.12 * Grime); c *= lerp(1.0, 0.8 + 0.4 * g2.b, Grime); }
#if VEH
float up = saturate(VN.z * 0.6 + 0.5); float3 g3 = Texture2DSample(Mac, TS, u / 310.0).rgb; float dm = saturate(C1 * (1.45 - up * 0.7) * (0.55 + g3.r * 0.9) + (1 - ao) * C1 * 1.2 - 0.12); c = lerp(c, float3(0.21, 0.165, 0.11), dm * 0.8); r = lerp(r, 0.92, dm * 0.85); m *= 1 - dm * 0.85;
#endif
float3 g4 = C2 > 0.01 ? Texture2DSample(Mac, TS, u / 260.0).rgb : 0.5; float b = saturate(C2 * 1.6 - (1 - C2) * g4.r * 0.9); c = lerp(c, float3(0.022, 0.019, 0.017) + float3(0.10, 0.045, 0.02) * saturate(g4.g * 2.4 - 1.15), b); r = lerp(r, 0.88, b); m *= 1 - b * 0.8;
float w = saturate(Wet * WetScale) * saturate(VN.z * 0.7 + 0.65); float por = saturate(r * 1.4 - 0.2) * (1 - m); c *= lerp(1.0, 0.6, w * por); r = lerp(r, r * 0.42 + 0.03, w);
OR = clamp(r, 0.04, 1); OM = m; OAO = ao; return saturate(c);'''.replace('#if VEH', '#if %d' % (1 if vehicle else 0)), I, T3, [('OR', T1), ('OM', T1), ('OAO', T1)], desc='surface')
    kw = dict(bc=col, n=(N, 'RGB'), r=(col, 'OR'), m=(col, 'OM'), ao=(col, 'OAO'))
    if mask: kw['om'] = (BC, 'A'); kw['n'] = M.custom('return N * float3(1, 1, S);', dict(N=(N, 'RGB'), S=M.e(unreal.MaterialExpressionTwoSidedSign)))
    if rock: # tiling close-up detail, projected along the dominant axis
        det = M.custom('''
#define TS View.MaterialTextureBilinearWrapedSampler
float fd = 1 - smoothstep(1500, 6000, PD); float2 u = abs(VN.x) > abs(VN.y) ? WP.yz : WP.xz; if (abs(VN.z) > 0.72) u = WP.xy; u /= Tile; float3 d = Texture2DSample(DB, TS, u).rgb; float4 q = Texture2DSample(DN, TS, u); float l = dot(d, float3(0.3, 0.6, 0.1)); float k = Str * lerp(0.35, 1.0, fd); ONR = normalize(N + float3((q.rg * 2 - 1) * k * 0.9, 0)); return saturate(C * lerp(1.0, clamp(l / 0.16, 0.35, 1.9), k));''', dict(C=col, N=(N, 'RGB'), VN=M.e(unreal.MaterialExpressionVertexNormalWS), WP=M.wpos(), PD=M.e(unreal.MaterialExpressionPixelDepth), Tile=M.scalar('DetailTileCm', 300), Str=M.scalar('DetailStrength', 0.6), DB=M.texobj('DetailBCH', 'T_ter_detailnoise'), DN=M.texobj('DetailNRA', 'T_ter_detailnoise', ST.SAMPLERTYPE_LINEAR_COLOR)), T3, [('ONR', T3)], desc='detail'); kw['bc'] = det; kw['n'] = (det, 'ONR')
    if vehicle: # headlights / instrument glow by mask in params
        em = M.custom('return Glow.rgb * GlowI * lerp(0.25, 1.0, Night);', dict(Glow=M.vector('Glow', (0, 0, 0)), GlowI=M.scalar('GlowI', 1), Night=M.mpc('Night'))); kw['e'] = em
    M.out(**kw)
    if inst: M.usage('MATUSAGE_INSTANCED_STATIC_MESHES')
    M.done()
if want('building'): surface('M_building', building=True)
if want('prop'): surface('M_prop')
if want('propmask'): surface('M_propmask', two=True, mask=True)
if want('rock'): surface('M_rock', building=True, rock=True)
if want('vehicle'): surface('M_vehicle', inst=False, vehicle=True)
if want('weapon'): surface('M_weapon', weapon=True)
WIND = '''
float3 wd = normalize(float3(WindDir.xy, 0) + 1e-4); float t = T; float ph = Rnd * 6.283; float g = 0.65 + 0.35 * sin(t * 0.55 - dot(WP.xy, wd.xy) * 0.00055) + 0.22 * sin(t * 1.25 + ph);
float bd = VC.r * VC.r; float3 o = wd * bd * Sway * WS * Wind * g * (0.75 + 0.35 * sin(t * 1.6 + ph)); o += cross(wd, float3(0, 0, 1)) * bd * Sway * WS * Wind * 0.25 * sin(t * 1.1 + ph * 2.0);
o += float3(sin(t * 5.1 + VC.g * 40.0 + WP.y * 0.021), cos(t * 4.3 + VC.g * 31.0 + WP.x * 0.02), sin(t * 6.0 + VC.g * 23.0)) * VC.r * Flut * WS * Wind; o.z -= dot(o.xy, o.xy) * 0.0016;
if (Sink > 1.0) { float d = distance(WP.xy, Cam.xy); o.z -= 90.0 * smoothstep(Sink * 0.72, Sink, d + (Rnd - 0.5) * Sink * 0.25); } return o;'''
def wind(M, sway=34, flut=2.2): return M.custom(WIND, dict(WindDir=M.mpc('WindDir'), Wind=M.mpc('Wind'), T=M.e(unreal.MaterialExpressionTime), Rnd=M.e(unreal.MaterialExpressionPerInstanceRandom), WP=M.wpos(True), VC=(M.e(unreal.MaterialExpressionVertexColor), ''), WS=M.scalar('WindStrength', 1), Sway=M.scalar('Sway', sway), Flut=M.scalar('Flutter', flut), Sink=M.scalar('SinkDist', 0), Cam=M.e(unreal.MaterialExpressionCameraPositionWS)), desc='wind')
if want('foliage'):
    M = Mat('M_foliage', two_sided=True, blend_mode=BM.BLEND_MASKED, shading_model=SM.MSM_TWO_SIDED_FOLIAGE, opacity_mask_clip_value=0.36)
    uv = M.uv(0); BC = M.sample('BC', WHITE, uv=uv); N = M.sample('N', FLAT, ST.SAMPLERTYPE_NORMAL, uv=uv); O = M.sample('ORM', 'T_ter_detailnoise', ST.SAMPLERTYPE_MASKS, uv=uv)
    c = M.custom('''float3 c = BC * lerp(0.35, 1.0, VC.b); float3 mac = Texture2DSample(Mac, View.MaterialTextureBilinearWrapedSampler, WP.xy / 9000.0).rgb;
c *= 0.78 + 0.44 * Rnd; c = lerp(c, c * float3(1.28, 1.05, 0.55), saturate((frac(Rnd * 7.31) - 0.62) * 1.5) * Hue); c = lerp(c, c * float3(0.72, 0.95, 0.80), saturate((mac.g - 0.45) * 3.0) * Hue); c *= Tint.rgb; c *= 1 - 0.25 * Wet;
OSS = c * TT.rgb * O.b * TS2 * 1.35; OR = lerp(clamp(O.g, 0.35, 1), 0.42, Wet); return c;''', dict(BC=(BC, 'RGB'), O=(O, 'RGB'), VC=M.e(unreal.MaterialExpressionVertexColor), Rnd=M.e(unreal.MaterialExpressionPerInstanceRandom), WP=M.wpos(), Mac=M.texobj('MacroTex', 'T_ter_macro'), TT=M.vector('TransmissionTint', (1.3, 1.2, 0.6)), TS2=M.scalar('TransmissionStrength', 0.7), Tint=M.vector('Tint', (1, 1, 1)), Hue=M.scalar('HueVar', 0.8), Wet=M.mpc('Wet')), T3, [('OSS', T3), ('OR', T1)], desc='foliage')
    n = M.custom('float3 n = N; n.z *= 1.0; return normalize(n) * float3(1, 1, S);', dict(N=(N, 'RGB'), S=M.e(unreal.MaterialExpressionTwoSidedSign)))
    a = M.custom('return A + (0.36 - Clip);', dict(A=(BC, 'A'), Clip=M.scalar('AlphaClip', 0.38)), T1)
    M.out(bc=c, n=n, r=(c, 'OR'), ss=(c, 'OSS'), om=a, s=0.25, wpo=wind(M)); M.usage('MATUSAGE_INSTANCED_STATIC_MESHES'); M.done()
if want('bark'):
    M = Mat('M_bark'); uv = M.uv(0); BC = M.sample('BC', WHITE, uv=uv); N = M.sample('N', FLAT, ST.SAMPLERTYPE_NORMAL, uv=uv); O = M.sample('ORM', 'T_ter_detailnoise', ST.SAMPLERTYPE_MASKS, uv=uv)
    c = M.custom('OR = lerp(O.g, O.g * 0.55, Wet); return BC * lerp(0.35, 1.0, VC.b) * (0.8 + 0.4 * Rnd) * (1 - 0.4 * Wet);', dict(BC=(BC, 'RGB'), O=(O, 'RGB'), VC=M.e(unreal.MaterialExpressionVertexColor), Rnd=M.e(unreal.MaterialExpressionPerInstanceRandom), Wet=M.mpc('Wet')), T3, [('OR', T1)])
    M.out(bc=c, n=(N, 'RGB'), r=(c, 'OR'), ao=(O, 'R'), wpo=wind(M)); M.usage('MATUSAGE_INSTANCED_STATIC_MESHES'); M.done()
SKY = '''float3 skyrefl(float3 R, float3 SkyCol, float3 SunDir, float3 SunCol, float sh) { return 0; }'''
if want('glass'):
    M = Mat('M_glass', blend_mode=BM.BLEND_TRANSLUCENT, shading_model=SM.MSM_UNLIT, two_sided=True)
    c = M.custom('''float3 N = normalize(VN); float3 V = normalize(CV); if (dot(N, V) < 0) N = -N; float3 mac = Texture2DSample(Mac, View.MaterialTextureBilinearWrapedSampler, (abs(N.x) > abs(N.y) ? WP.yz : WP.xz) / 380.0).rgb; N = normalize(N + (mac - 0.5) * 0.035);
float3 R = reflect(-V, N); float nd = lerp(0.28, 1.0, saturate((PD - 60.0) / 260.0)); float f = (0.045 + 0.955 * pow(1 - saturate(dot(N, V)), 5.0)) * nd; Op *= nd; Dirt *= nd; float h = saturate(R.z); float3 sky = SkyCol.rgb * lerp(float3(1.15, 1.08, 1.0), float3(0.42, 0.55, 0.8), pow(h, 0.55)) * 0.75; float3 gnd = (SkyCol.rgb * 0.35 + SunCol.rgb * 0.06) * float3(0.22, 0.2, 0.15); float3 e = lerp(gnd, sky, smoothstep(-0.06, 0.10, R.z + (mac.g - 0.5) * 0.12));
float sd = saturate(dot(R, normalize(SunDir.xyz))); float3 sun = SunCol.rgb * (pow(sd, 900.0) * 22.0 + pow(sd, 60.0) * 0.25); float dirt = Dirt * saturate(mac.b * 1.5 - 0.3); float3 dc = (SkyCol.rgb * 0.4 + SunCol.rgb * 0.12) * float3(0.32, 0.29, 0.24);
OA = saturate(Op + f + dirt * 0.55); float3 o = (e + sun) * f + dc * dirt * 0.55 + Tint.rgb * SkyCol.rgb * 0.06 * Op; return o / max(OA, 0.02);''', dict(VN=M.e(unreal.MaterialExpressionVertexNormalWS), CV=M.e(unreal.MaterialExpressionCameraVectorWS), WP=M.wpos(), Mac=M.texobj('MacroTex', 'T_ter_macro'), SkyCol=M.mpc('SkyCol'), SunDir=M.mpc('SunDir'), SunCol=M.mpc('SunCol'), Tint=M.vector('Tint', (0.5, 0.6, 0.6)), PD=M.e(unreal.MaterialExpressionPixelDepth), Op=M.scalar('Opacity', 0.12), Dirt=M.scalar('Dirt', 0.35)), T3, [('OA', T1)], desc='glass')
    M.out(e=c, o=(c, 'OA')); M.usage('MATUSAGE_INSTANCED_STATIC_MESHES'); M.done()
if want('rotor'):
    M = Mat('M_rotor', blend_mode=BM.BLEND_TRANSLUCENT, shading_model=SM.MSM_UNLIT, two_sided=True); LP = M.e(unreal.MaterialExpressionTransformPosition, transform_source_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL); M.link(M.wpos(), LP, '')
    c = M.custom('''float r = length(P.xy); float a = atan2(P.y, P.x) / 6.2831853 * 4.0; float k = frac(a), k2 = frac(-a); float sm = pow(k, 4.0) * smoothstep(0.0, 0.06, k2); float cov = saturate(110.0 / max(r, 110.0)); OA = saturate(smoothstep(40.0, 130.0, r) * (0.05 + 0.10 * cov + sm * 0.16)); return (SkyCol.rgb * 0.45 + SunCol.rgb * 0.10) * float3(0.055, 0.057, 0.05);''', dict(P=LP, SkyCol=M.mpc('SkyCol'), SunCol=M.mpc('SunCol')), T3, [('OA', T1)], desc='rotor disc')
    M.out(e=c, o=(c, 'OA')); M.done()
if want('cloth'):
    M = Mat('M_cloth', two_sided=True); uv = M.custom('return UV * S;', dict(UV=M.uv(0), S=M.scalar('UVScale', 1)), T2); BC = M.sample('BC', WHITE, uv=uv); N = M.sample('N', FLAT, ST.SAMPLERTYPE_NORMAL, uv=uv); O = M.sample('ORM', 'T_ter_detailnoise', ST.SAMPLERTYPE_MASKS, uv=uv)
    cm = M.sample('CamoMask', 'T_ter_detailnoise', ST.SAMPLERTYPE_MASKS, uv=M.uv(0)); ca = M.sample('Camo', WHITE, uv=M.custom('return UV * S;', dict(UV=M.uv(1), S=M.scalar('CamoScale', 1)), T2))
    c = M.custom('''float3 c = BC * Tint.rgb; float k = saturate(CM.r) * CamoOn; c = lerp(c, BC * Camo * CamoGain, k); float d = Dirt * saturate(Texture2DSample(Mac, View.MaterialTextureBilinearWrapedSampler, UV0 * 3.0).r * 2.0 - 0.7 + (1 - O.r) * 0.6); c = lerp(c, float3(0.16, 0.125, 0.085), d * 0.7);
c = lerp(c, c * 0.25, Burn); OR = lerp(max(O.g, 0.25), O.g * 0.6, Wet * 0.6); c *= 1 - 0.35 * Wet * (1 - O.b); return c;''', dict(BC=(BC, 'RGB'), O=(O, 'RGB'), CM=(cm, 'RGB'), Camo=(ca, 'RGB'), Tint=M.vector('Tint', (1, 1, 1)), CamoOn=M.scalar('CamoOn', 0), CamoGain=M.scalar('CamoGain', 2.2), Dirt=M.scalar('Dirt', 0.25), Mac=M.texobj('MacroTex', 'T_ter_macro'), UV0=M.uv(0), Wet=M.mpc('Wet'), Burn=M.scalar('Burn', 0)), T3, [('OR', T1)], desc='cloth')
    n = M.custom('return N * float3(1, 1, S);', dict(N=(N, 'RGB'), S=M.e(unreal.MaterialExpressionTwoSidedSign)))
    M.out(bc=c, n=n, r=(c, 'OR'), m=(O, 'B'), ao=(O, 'R'), s=0.35); M.usage('MATUSAGE_SKELETAL_MESH', 'MATUSAGE_INSTANCED_STATIC_MESHES'); M.done()
if want('skin'):
    M = Mat('M_skin', shading_model=SM.MSM_SUBSURFACE); uv = M.uv(0); BC = M.sample('BC', WHITE, uv=uv); N = M.sample('N', FLAT, ST.SAMPLERTYPE_NORMAL, uv=uv); O = M.sample('ORM', 'T_ter_detailnoise', ST.SAMPLERTYPE_MASKS, uv=uv)
    M.out(bc=M.custom('return BC * Tint.rgb;', dict(BC=(BC, 'RGB'), Tint=M.vector('Tint', (1, 1, 1)))), n=(N, 'RGB'), r=(O, 'G'), ao=(O, 'R'), m=(O, 'B'), ss=M.custom('return BC * float3(0.9, 0.32, 0.2) * (1 - O.b) * 0.5;', dict(BC=(BC, 'RGB'), O=(O, 'RGB'))), o=0.35); M.usage('MATUSAGE_SKELETAL_MESH'); M.done()
if want('decal'):
    M = Mat('M_decal', material_domain=unreal.MaterialDomain.MD_DEFERRED_DECAL, blend_mode=BM.BLEND_TRANSLUCENT)
    uv = M.custom('float g = Grid; float h = frac(sin(dot(OP.xyz, float3(0.129, 0.7823, 0.373))) * 437.53); float k = floor(h * g * g * 0.999); return (UV + float2(fmod(k, g), floor(k / g))) / g;', dict(UV=M.uv(0), Grid=M.scalar('Grid', 1), OP=M.e(unreal.MaterialExpressionObjectPositionWS)), T2)
    BC = M.sample('BC', WHITE, uv=uv); N = M.sample('N', FLAT, ST.SAMPLERTYPE_NORMAL, uv=uv); O = M.sample('ORM', 'T_ter_detailnoise', ST.SAMPLERTYPE_MASKS, uv=uv)
    M.out(bc=M.custom('return BC * Tint.rgb;', dict(BC=(BC, 'RGB'), Tint=M.vector('Tint', (1, 1, 1)))), n=(N, 'RGB'), r=(O, 'G'), m=(O, 'B'), o=M.custom('return A * Op;', dict(A=(BC, 'A'), Op=M.scalar('Opacity', 1)), T1)); M.done()
if want('emissive'):
    M = Mat('M_emissive', shading_model=SM.MSM_UNLIT); M.out(e=M.custom('return BC * Tint.rgb * I * lerp(DayScale, 1.0, Night);', dict(BC=(M.sample('BC', WHITE), 'RGB'), Tint=M.vector('Tint', (1, 0.85, 0.6)), I=M.scalar('Intensity', 6), Night=M.mpc('Night'), DayScale=M.scalar('DayScale', 0.25)))); M.usage('MATUSAGE_INSTANCED_STATIC_MESHES'); M.done()
if want('reticle'):
    M = Mat('M_reticle', shading_model=SM.MSM_UNLIT, blend_mode=BM.BLEND_ADDITIVE, two_sided=True)
    M.out(e=M.custom('''float2 p = (UV - 0.5) * Size - Dot.xy; float r = length(p); float px = max(fwidth(p.x), fwidth(p.y)); float a = smoothstep(Rad + px, Rad - px * 0.5, r); if (Kind > 0.5) { float w = 0.012 * Rad * 8; a = max(a, smoothstep(px * 1.2 + w, w, abs(r - Rad * 16.0))); float2 q = abs(p); a = max(a, step(Rad * 13.0, max(q.x, q.y)) * step(max(q.x, q.y), Rad * 20.0) * smoothstep(px * 1.2 + w, w, min(q.x, q.y))); }
float lens = smoothstep(0.5, 0.47, length(UV - 0.5)); return Col.rgb * (a * 1.0 + exp(-r * r / (Rad * Rad * 14.0)) * 0.05) * I * lens;''', dict(UV=M.uv(0), Size=M.scalar('Size', 3), Dot=M.vector('Dot', (0, 0, 0)), Rad=M.scalar('Rad', 0.035), Kind=M.scalar('Kind', 0), Col=M.vector('Col', (1, 0.02, 0.01)), I=M.scalar('Intensity', 14)))); M.done()
if want('water'):
    M = Mat('M_water', shading_model=SM.MSM_SINGLE_LAYER_WATER, tangent_space_normal=False)
    WV = '''const float4 K[6] = { float4(1.0, 0.15, 6100, 30), float4(0.86, -0.5, 3900, 21), float4(0.7, 0.71, 2300, 13), float4(0.98, -0.2, 1450, 8), float4(0.4, 0.92, 900, 5), float4(0.8, 0.6, 560, 3.2) };'''
    HT = M.texobj('HeightTex', 'T_ter_detailnoise')
    w = M.custom(WV + '''
float2 uv = ((WP.xy + 153600.0) / 75.0 + 0.5) / 4096.0; float inb = step(0, uv.x) * step(uv.x, 1) * step(0, uv.y) * step(uv.y, 1); float gz = lerp(-6000.0, Texture2DSampleLevel(HeightTex, HeightTexSampler, uv, 0).r * 40000.0 - 6000.0, inb); float sh = saturate(-gz / 700.0); sh = sh * 0.9 + 0.1;
float d = distance(WP.xy, Cam.xy); float3 o = 0; for (int i = 0; i < 6; i++) { float2 D = normalize(K[i].xy); float k = 6.28318 / K[i].z; float a = K[i].w * Amp * sh * saturate(1.6 - d * 0.049 * 5.0 / K[i].z); float f = k * dot(D, WP.xy) - sqrt(981.0 * k) * T; o.xy += D * (-sin(f)) * a * 0.75; o.z += cos(f) * a; } return o;''',
        dict(WP=M.wpos(True), HeightTex=HT, Cam=M.e(unreal.MaterialExpressionCameraPositionWS), Amp=M.mpc('Wind'), T=M.e(unreal.MaterialExpressionTime)), desc='waves')
    s = M.custom(WV + '''
#define TS View.MaterialTextureBilinearWrapedSampler
float2 P = WP.xy; float2 uv = ((P + 153600.0) / 75.0 + 0.5) / 4096.0; float inb = step(0, uv.x) * step(uv.x, 1) * step(0, uv.y) * step(uv.y, 1); float gz = lerp(-6000.0, Texture2DSampleLevel(HeightTex, HeightTexSampler, uv, 0).r * 40000.0 - 6000.0, inb); float dep = max(0.0, WP.z - gz); float sh = saturate(-gz / 700.0) * 0.9 + 0.1;
float dist = distance(WP, Cam); float3 n = float3(0, 0, 1); float jac = 0; for (int i = 0; i < 6; i++) { float2 D = normalize(K[i].xy); float k = 6.28318 / K[i].z; float a = K[i].w * Amp * sh; float f = k * dot(D, P) - sqrt(981.0 * k) * T; n.xy += D * k * a * sin(f); jac += k * a * cos(f); }
float2 wd = normalize(WindDir.xy + 1e-4); float3 a1 = Texture2DSample(N1, TS, P / 830.0 + wd * T * 0.035).rgb * 2 - 1; float3 a2 = Texture2DSample(N1, TS, float2(P.y, -P.x) / 2900.0 + wd.yx * T * 0.02).rgb * 2 - 1; float3 a3 = Texture2DSample(N1, TS, P / 13000.0 - wd * T * 0.006).rgb * 2 - 1; float far = smoothstep(1500, 40000, dist);
n.xy += (a1.xy * lerp(0.42, 0.05, far) + a2.xy * lerp(0.40, 0.30, far) + a3.xy * 0.25) * (0.25 + 0.55 * Amp); n = normalize(n);
float f1 = Texture2DSample(Foam, TS, P / 420.0 + n.xy * 0.05 + wd * T * 0.012).r; float f2 = Texture2DSample(Foam, TS, P / 1300.0 - wd * T * 0.01).r; float swash = sin(T * 0.55 + (a3.x + a2.x) * 5.0 + P.x * 0.0006) * 0.5 + 0.5; float edge = saturate(1 - dep / lerp(35.0, 130.0, swash)); float brk = exp(-pow((dep - 150.0) / 60.0, 2.0)) * smoothstep(0.45, 0.8, sin(dep * 0.03 + T * 0.9 + a2.x * 3.0) * 0.5 + 0.5);
float cap = saturate((jac - 0.16) * 5.0) * smoothstep(0.35, 1.0, Amp); float fo = saturate(edge * 1.7 * smoothstep(0.75 - edge * 0.75, 1.0, f1 + 0.25) + brk * smoothstep(0.45, 0.8, f1) * 0.55 + cap * smoothstep(0.35, 0.75, f1 * f2 * 2.2)); fo *= inb > 0.5 || cap > 0 ? 1 : 1;
OutN = n; OutF = fo; OutR = lerp(lerp(0.055, 0.16, far), 0.75, fo); OutO = saturate(fo); OutS = lerp(float3(0.00045, 0.00115, 0.00165), float3(0.0010, 0.0023, 0.0024), saturate(1 - dep / 700.0)); return float3(0.62, 0.66, 0.68) * fo;''',
        dict(WP=M.wpos(), HeightTex=HT, Cam=M.e(unreal.MaterialExpressionCameraPositionWS), Amp=M.mpc('Wind'), T=M.e(unreal.MaterialExpressionTime), N1=M.texobj('WaveN', 'T_wat_normal_a', ST.SAMPLERTYPE_NORMAL), Foam=M.texobj('FoamTex', 'T_fx_foam'), WindDir=M.mpc('WindDir')), T3, [('OutN', T3), ('OutF', T1), ('OutR', T1), ('OutO', T1), ('OutS', T3)], desc='water')
    wo = M.e(unreal.MaterialExpressionSingleLayerWaterMaterialOutput); M.link((s, 'OutS'), wo, 'Scattering Coefficients'); M.link(M.const((0.0105, 0.0042, 0.0040)), wo, 'Absorption Coefficients'); M.link(M.const(0.2), wo, 'PhaseG')
    M.out(bc=s, n=(s, 'OutN'), r=(s, 'OutR'), o=(s, 'OutO'), s=0.255, wpo=w); M.done()
if want('clouds'):
    # cheap cumulus / stratus layer: a 2D height map of cloud tops as conservative density, two 3D lookups for billows, deck light as emission
    M = Mat('M_clouds', material_domain=unreal.MaterialDomain.MD_VOLUME, blend_mode=BM.BLEND_ADDITIVE); VT = unreal.load_asset('/Engine/EngineSky/VolumetricClouds/T_VolumeNoiseShape64')
    ca = M.e(unreal.MaterialExpressionCloudSampleAttribute); cov, st = M.scalar('Coverage', 0.45), M.scalar('Storm', 0); Tm = M.e(unreal.MaterialExpressionTime); MT = M.texobj('MacroTex', 'T_ter_macro')
    cd = M.custom('''#define TS View.MaterialTextureBilinearWrapedSampler
float2 p = WP.xy * 1e-5 + T * float2(0.0045, 0.002); float a = Texture2DSampleLevel(Mac, TS, p / 11.0, 5.3).r; float b = Texture2DSampleLevel(Mac, TS, p.yx / 37.0 + 0.37, 4).g; float c = Texture2DSampleLevel(Mac, TS, p / 5.3 + 0.71, 6.2).b;
float k = a * 0.46 + b * 0.36 + c * 0.18; float top = saturate((k - (0.76 - Cov * 0.58)) * 2.9); float v = top > 0.001 ? saturate((top * 1.25 - H * (0.5 + 0.5 * H)) * 2.0) * saturate(H * 14.0 + 0.05) : 0; float deck = saturate(H * 5.0) * saturate((1 - H) * 4.0) * (0.45 + 0.55 * saturate((k - 0.3) * 2.2)); return float3(lerp(v, deck, saturate(Storm * 3.0)), k, top);''', dict(WP=M.wpos(), H=(ca, 'NormAltitudeInLayer'), Mac=MT, T=Tm, Cov=cov, Storm=st), T3, desc='cloud coverage')
    adv = M.e(unreal.MaterialExpressionVolumetricAdvancedMaterialOutput, const_phase_g=0.55, const_phase_g2=-0.15, const_phase_blend=0.42, multi_scattering_approximation_octave_count=1, const_multi_scattering_contribution=0.70, const_multi_scattering_occlusion=0.22, const_multi_scattering_eccentricity=0.40, ground_contribution=False, gray_scale_material=False, ray_march_volume_shadow=True)
    M.link(cd, adv, 'Conservative Density'); inp = M.e(unreal.MaterialExpressionVolumetricAdvancedMaterialInput)
    ex = M.custom('''float d = CD.x; float3 q = WP * 1e-5 + float3(T * 0.004, T * 0.002, 0); float n = Texture3DSampleLevel(Vol, VolSampler, q / 1.9, 0).r; float e = Texture3DSampleLevel(Vol, VolSampler, q / 0.47 + float3(0, 0, -T * 0.004), 0).r; float sm = saturate(Storm * 3.0);
float nn = saturate((n - 0.30) * 1.7) * 0.72 + e * 0.28; float er = (1 - nn) * 1.05; float s = saturate((d - er * (1 - 0.35 * d)) * 2.6); float dk = saturate(d * (0.55 + n * 0.75 + e * 0.2)); s = lerp(s, dk, sm); float x = s * lerp(0.022, 0.0045, sm);
float under = lerp(1.0, 0.52 + 0.62 * saturate((0.80 - CD.y) * 1.9) + (n - 0.5) * 0.35, sm); OE = x * DeckL.rgb * under; OA = lerp(0.98, 0.35, sm); return x;''', dict(CD=(inp, 'ConservativeDensity as Float3'), WP=M.wpos(), T=Tm, Vol=M.texobj('Vol', VT, ST.SAMPLERTYPE_MASKS), H=(ca, 'NormAltitudeInLayer'), Storm=st, DeckL=M.vector('DeckL', (0.22, 0.25, 0.30))), T1, [('OA', T1), ('OE', T3)], desc='cloud density')
    M.out(bc=(ex, 'OA'), ss=ex, e=(ex, 'OE')); M.usage('MATUSAGE_VOLUMETRIC_CLOUD'); M.done()
if want('gaswall'):
    M = Mat('M_gaswall', shading_model=SM.MSM_UNLIT, blend_mode=BM.BLEND_TRANSLUCENT, two_sided=True)
    c = M.custom('''#define TS View.MaterialTextureBilinearWrapedSampler
float2 q = WP.xy - GC.xy; float an = atan2(q.y, q.x) * R; float z = WP.z; float n1 = Texture2DSampleLevel(Nz, TS, float2(an / 9000.0 + T * 0.004 + L, z / 7000.0 - T * 0.010), 0).r; float n2 = Texture2DSampleLevel(Nz, TS, float2(an / 3100.0 - T * 0.011, z / 2600.0 - T * 0.022 + L), 0).g; float n3 = Texture2DSampleLevel(Nz, TS, float2(an / 900.0, z / 900.0 - T * 0.05), 0).b;
float d = saturate(n1 * 0.95 + n2 * 0.55 + n3 * 0.2 - 0.42); float top = saturate(1 - (z - 1500.0 - n1 * 9000.0) / 14000.0); float soft = saturate((SD - PD) / 900.0) * saturate((PD - 60.0) / 700.0); OA = saturate(d * 1.8) * top * top * soft * Op;
float3 al = lerp(float3(0.36, 0.36, 0.13), float3(0.62, 0.60, 0.30), d); float3 N = float3(q / max(1.0, length(q)), 0.3); float li = 0.35 + 0.65 * saturate(dot(N, SunDir.xyz) * 0.5 + 0.5) * (0.5 + n2); return al * (SunCol.rgb * 0.22 * li + SkyCol.rgb * 0.5);''',
        dict(WP=M.wpos(), GC=M.mpc('GasCenter'), R=M.mpc('GasRadius'), T=M.e(unreal.MaterialExpressionTime), Nz=M.texobj('MacroTex', 'T_ter_macro'), SD=M.e(unreal.MaterialExpressionSceneDepth), PD=M.e(unreal.MaterialExpressionPixelDepth), L=M.scalar('Layer', 0), Op=M.scalar('Opacity', 0.75), SunDir=M.mpc('SunDir'), SunCol=M.mpc('SunCol'), SkyCol=M.mpc('SkyCol')), T3, [('OA', T1)], desc='gas')
    M.out(e=c, o=(c, 'OA')); M.done()
if want('rain'):
    M = Mat('M_rain', shading_model=SM.MSM_UNLIT, blend_mode=BM.BLEND_TRANSLUCENT, two_sided=True)
    c = M.custom('''#define TS View.MaterialTextureBilinearWrapedSampler
float2 u = float2(UV.x * Rep, UV.y * 1.0 + T * Spd); float cell = floor(u.x * 60.0); float h = frac(sin(cell * 12.9898 + L * 7.0) * 43758.5); float x = abs(frac(u.x * 60.0) - 0.5) * 2.0; float y = frac(u.y * (1.6 + h) + h * 17.0); float s = smoothstep(0.10, 0.0, x) * smoothstep(0.0, 0.06, y) * smoothstep(0.20, 0.10, y) * step(0.45, h);
OA = s * Op * smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.75, UV.y); return SkyCol.rgb * 0.55 + SunCol.rgb * 0.05;''', dict(UV=M.uv(0), T=M.e(unreal.MaterialExpressionTime), Rep=M.scalar('Rep', 3), Spd=M.scalar('Speed', 3), L=M.scalar('Layer', 0), Op=M.scalar('Opacity', 0.2), SkyCol=M.mpc('SkyCol'), SunCol=M.mpc('SunCol')), T3, [('OA', T1)])
    M.out(e=c, o=(c, 'OA')); M.done()
if want('screenfx'):
    M = Mat('M_screenfx', material_domain=unreal.MaterialDomain.MD_POST_PROCESS, blendable_location=unreal.BlendableLocation.BL_SCENE_COLOR_AFTER_TONEMAPPING)
    st = M.e(unreal.MaterialExpressionSceneTexture, scene_texture_id=unreal.SceneTextureId.PPI_POST_PROCESS_INPUT0); P_ = {k: M.scalar(k, 0) for k in ('Damage', 'Hurt', 'Suppress', 'NVG', 'Gas', 'Mask', 'Scope', 'Under', 'Flash', 'Dead', 'Thermal')}
    c = M.custom('''float2 uv = GetDefaultSceneTextureUV(Parameters, 14); float2 v = GetViewportUV(Parameters); float2 q = v - 0.5; float asp = View.ViewSizeAndInvSize.x * View.ViewSizeAndInvSize.w; float2 qa = q * float2(asp, 1); float r = length(qa); float2 px = View.ViewSizeAndInvSize.zw * View.ViewSizeAndInvSize.xy; px = GetSceneTextureViewSize(14).zw;
float2 off = 0; if (Under > 0.01) off += float2(sin(v.y * 22.0 + T * 2.1), cos(v.x * 19.0 + T * 1.8)) * 0.0035 * Under; float2 su = uv + off; float3 c = SceneTextureLookup(su, 14, false).rgb;
float bl = saturate(max(Suppress * 0.8, max(Mask * 0.8 * smoothstep(0.42, 0.62, r), max(Hurt * 0.7, Flash * 0.8)))) * smoothstep(0.12, 0.75, r + Hurt * 0.2) + Under * 0.25 + Scope * smoothstep(0.30, 0.5, r); if (bl > 0.02) { float3 s = c; float2 k = px * 6.0 * bl; [unroll] for (int i = 0; i < 8; i++) { float a = i * 0.7854; s += SceneTextureLookup(su + float2(cos(a), sin(a)) * k * (i % 2 == 0 ? 1.0 : 2.1), 14, false).rgb; } c = s / 9.0; }
float hash = frac(sin(dot(floor(v * View.ViewSizeAndInvSize.xy * 0.7) + frac(T * 7.13) * 91.0, float2(12.9898, 78.233))) * 43758.5453);
if (NVG > 0.01) { float l = dot(c, float3(0.42, 0.46, 0.12)); l = pow(saturate(l * 1.35), 0.82); l += (hash - 0.5) * 0.10 * (1.2 - l); float3 g = lerp(float3(0.02, 0.09, 0.06), float3(0.62, 1.0, 0.80), saturate(l)); float2 e1 = qa - float2(0.30, 0), e2 = qa + float2(0.30, 0); float tube = saturate(smoothstep(0.60, 0.50, length(e1)) + smoothstep(0.60, 0.50, length(e2))); c = lerp(c, g * tube, NVG); }
if (Thermal > 0.01) { float l = dot(c, float3(0.33, 0.5, 0.17)); c = lerp(c, saturate(l * 1.1 + (hash - 0.5) * 0.05).xxx * float3(0.95, 1.0, 0.97), Thermal); }
float l0 = dot(c, float3(0.3, 0.59, 0.11)); c = lerp(c, l0.xxx, saturate(Damage * 0.75 + Dead)); c *= 1 - Suppress * 0.55 * smoothstep(0.25, 0.85, r); float vein = smoothstep(0.38, 0.95, r + (sin(atan2(qa.y, qa.x) * 7.0) * 0.02)); c = lerp(c, c * float3(0.42, 0.05, 0.03), saturate((Damage * 0.9 + Hurt * 0.8) * vein));
if (Gas > 0.01) c = lerp(c, c * float3(0.92, 0.93, 0.52) + float3(0.05, 0.052, 0.0), Gas * 0.8); if (Under > 0.01) c = lerp(c, c * float3(0.35, 0.75, 0.82) + float3(0.0, 0.03, 0.045), Under);
if (Mask > 0.01) { float2 m1 = (qa - float2(0.34, 0.04)) * float2(1, 1.12), m2 = (qa + float2(0.34, -0.04)) * float2(1, 1.12); float d = min(length(m1), length(m2)); d = min(d, abs(qa.x) < 0.34 ? abs(qa.y - 0.02) * 1.25 : 9.0); float e = smoothstep(0.50, 0.60, d); c = lerp(c, c * 0.02 + float3(0.006, 0.007, 0.006), e * Mask); c = lerp(c, c * 0.88 + 0.02, Mask * 0.5); }
if (Scope > 0.01) { float s = smoothstep(0.455, 0.475, r); c = lerp(c, c * 0.0, s * Scope); c *= 1 - Scope * 0.55 * smoothstep(0.33, 0.47, r); }
c = lerp(c, float3(1, 0.99, 0.96), saturate(Flash)); return c;''', dict(SC=(st, 'Color'), T=M.e(unreal.MaterialExpressionTime), **P_), desc='screenfx')
    M.out(e=c); M.done()
print('MATS DONE')
