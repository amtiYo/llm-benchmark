import sys, os, unreal; sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0] if os.path.exists(sys.argv[0]) else __file__)))
import importlib, matlib; importlib.reload(matlib); from matlib import *
only = sys.argv[1:]
def want(n): return not only or n in only
SM_S = ['ExplBig', 'ExplDirt', 'SmokeLoop', 'Puff', 'ExplAir', 'DustWall', 'Splash', 'Spray']; ADD = ['Fire', 'Muzzle', 'Glow', 'Spark']; TC = unreal.TextureCompressionSettings
if want('arrays'):
    for nm, L, sfx in (('TA_fx_L1', SM_S, '_L1'), ('TA_fx_L2', SM_S, '_L2'), ('TA_fx_add', ADD, '')):
        src = [tex(f'TA_fx_{x}{sfx}') for x in L]; print(nm, [bool(s) for s in src]); path = f'/Game/Art/Textures/{nm}'; a = unreal.load_asset(path) if EAL.does_asset_exist(path) else AT.create_asset(nm, '/Game/Art/Textures', unreal.Texture2DArray, unreal.Texture2DArrayFactory())
        a.set_editor_property('srgb', False); a.set_editor_property('compression_settings', TC.TC_BC7); a.set_editor_property('source_textures', []); a.set_editor_property('source_textures', src); a.set_editor_property('never_stream', True); a.set_editor_property('srgb', False); EAL.save_loaded_asset(a)
def common(M): return dict(Q=M.uv(0), FS=M.uv(1), AE=M.uv(2), SS=M.uv(3), VC=M.e(unreal.MaterialExpressionVertexColor), SD=M.e(unreal.MaterialExpressionSceneDepth), PD=M.e(unreal.MaterialExpressionPixelDepth))
FR = '''#define TS View.MaterialTextureBilinearClampedSampler
float fr = max(0.0, FS.x); float f0 = floor(fr), f1 = min(f0 + 1.0, CNT - 1.0); float b = frac(fr); float2 c0 = float2(fmod(f0, GR), floor(f0 / GR)), c1 = float2(fmod(f1, GR), floor(f1 / GR)); float2 q = clamp(Q, 0.004, 0.996); float2 dx = ddx(Q) / GR, dy = ddy(Q) / GR; float2 u0 = (q + c0) / GR, u1 = (q + c1) / GR; float sl = floor(FS.y + 0.5);'''
if want('smoke'):
    M = Mat('M_fx_smoke', shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, two_sided=True)
    c = M.custom('#define GR 8.0\n#define CNT 64.0\n' + FR + '''
float4 a = lerp(Texture2DArraySampleGrad(A1, TS, float3(u0, sl), dx, dy), Texture2DArraySampleGrad(A1, TS, float3(u1, sl), dx, dy), b); float4 e = lerp(Texture2DArraySampleGrad(A2, TS, float3(u0, sl), dx, dy), Texture2DArraySampleGrad(A2, TS, float3(u1, sl), dx, dy), b);
float3 R = Parameters.TangentToWorld[0], Z = Parameters.TangentToWorld[2]; float3 U = normalize(cross(Z, R)); if (U.z < 0 && abs(R.z) < 0.7) { } float3 L = normalize(SunDir.xyz); float lx = dot(L, R), ly = dot(L, U), lz = dot(L, Z);
float sun = lx * lx * (lx > 0 ? a.r : e.r) + ly * ly * (ly > 0 ? a.g : e.g) + lz * lz * (lz > 0 ? e.b : a.b); float amb = a.g * 0.42 + (a.r + e.r) * 0.16 + e.b * 0.16 + e.g * 0.10; float back = pow(saturate(-lz), 6.0) * (1 - a.a) * a.a * 1.6;
float3 vc = VC.rgb * VC.rgb; float3 col = vc * (SunCol.rgb * 0.3183 * (sun + back) * SS.x * 0.8 + SkyCol.rgb * amb * 1.05); float h = saturate((e.a - 0.09) * 1.25); float3 bb = float3(1.0, 0.33 * h + 0.16, 0.10 * h * h + 0.02) * h * h * (0.4 + 2.6 * h); float3 fi = bb * AE.y * lerp(4.5, 9.0, Nt) * View.PreExposure; float fm = max(fi.r, 1e-5); fi.gb *= lerp(float2(0.80, 0.6), float2(0.76, 0.5), Nt); col += fi / (1.0 + fm / lerp(4.0, 2.4, Nt)) / max(View.PreExposure, 1e-6);
float soft = saturate((SD - PD) / max(6.0, SS.y * 0.35)) * saturate((PD - 12.0) / max(12.0, min(SS.y * 0.4, 260.0))); OA = saturate(a.a * AE.x) * soft; return col;''',
        dict(A1=M.texobj('A1', unreal.load_asset('/Game/Art/Textures/TA_fx_L1'), ST.SAMPLERTYPE_LINEAR_COLOR), A2=M.texobj('A2', unreal.load_asset('/Game/Art/Textures/TA_fx_L2'), ST.SAMPLERTYPE_LINEAR_COLOR), SunDir=M.mpc('SunDir'), SunCol=M.mpc('SunCol'), SkyCol=M.mpc('SkyCol'), Nt=M.mpc('Night'), **common(M)), T3, [('OA', T1)], desc='sixway smoke')
    M.out(e=c, o=(c, 'OA')); M.done()
if want('add'):
    M = Mat('M_fx_add', shading_model=unreal.MaterialShadingModel.MSM_UNLIT, blend_mode=unreal.BlendMode.BLEND_ADDITIVE, two_sided=True)
    c = M.custom('''float sl0 = floor(FS.y + 0.5);
float GR = sl0 < 0.5 ? 8.0 : (sl0 < 1.5 ? 4.0 : 1.0); float CNT = GR * GR;
''' + FR + '''
float4 a = lerp(Texture2DArraySampleGrad(A1, TS, float3(u0, sl), dx, dy), Texture2DArraySampleGrad(A1, TS, float3(u1, sl), dx, dy), sl0 < 0.5 ? b : 0.0); float3 k = a.rgb * a.rgb * a.a; float soft = saturate((SD - PD) / max(3.0, SS.y * 0.25)); float3 o = k * VC.rgb * VC.rgb * AE.x * AE.y * soft; if (sl0 < 0.5) o *= saturate(a.a * 1.6) * float3(1.35, 2.3, 0.7); return o;''',
        dict(A1=M.texobj('A1', unreal.load_asset('/Game/Art/Textures/TA_fx_add'), ST.SAMPLERTYPE_LINEAR_COLOR), **common(M)), T3, desc='additive')
    M.out(e=c); M.done()
print('FX DONE')
