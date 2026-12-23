//% surface instanced
//% attributes UV0 UV1 UV2 VC LocalP Depth
//% vector Shower 0 0 0
//% texture Markings TWhite
//% texture Grain Noise_P
//% vector Paint 1 1 1
//% scalar GlowPower 12000
//% scalar DirtScale 1
//% scalar Cinder 0
//% output Color Rough Metal Normal Glow AO
// Packed channels carry finish and applied wear independently of texture markings.
float3 albedo = pow(max(VC.rgb,0.001),2.2)*Texture2DSample(Markings,MarkingsSampler,UV0).rgb*Paint;
float3 lp = LocalP * DirtScale;
float2 uv = lp.xy + float2(lp.z*0.6718,-lp.z*0.8112);
float4 dust = Texture2DSample(Grain,GrainSampler,uv*0.017);
float4 grain = Texture2DSample(Grain,GrainSampler,uv*0.087+0.07);
float gloss = saturate(1.0-UV1.x);
float wear = saturate(UV2.y);
float chips = saturate((dust.g*.55+grain.r*.28+grain.b*.17-.723)*9.4)*wear;
float matte = (dust.r-.5)*.24+(grain.a-.5)*.13+(grain.b-.5)*.37;
float3 base = albedo*(1.0+wear*matte)+chips*float3(.085,.075,.062);
float2 micro=(float2(grain.b,dust.b)+float2(dust.g,grain.a)-1.)*wear*(.19-.11*gloss);
OutNormal=normalize(float3(micro,1));
OutRough=clamp(UV1.x+matte*.65*wear-.13*chips,.075,.99);
// Beading on parkerised steel and bare paint, broad dampening on
// fabric. Local coordinates keep droplets attached through reloads.
float sky=saturate(Parameters.TangentToWorld[2].z*.66+.48);
float damp=Shower.x*lerp(.37,.88,sky);
float closeUp=1.-smoothstep(167.,670.,Depth);
float water=damp*Shower.y*closeUp;
float2 cell=floor(uv*1.34);
float3 rnd=frac(float3(cell.xyx)*float3(.0973,.1031,.1271));
rnd+=dot(rnd,rnd.yzx+13.3);
rnd=frac((rnd.xxy+rnd.yzz)*rnd.zyx);
float2 bead=frac(uv*1.34)-.5+.65*(rnd.xy-.5);
float rad=length(bead);
float cap=1.-smoothstep(.048,.107,rad+rnd.z*.064);
float pearls=water*cap;
OutNormal=normalize(float3(micro+bead*pearls*9.1,1.));
OutRough=clamp(OutRough*(1.-.41*damp)-.31*pearls,.051,.99);
base*=1.-.25*damp-.21*pearls;
OutMetal=saturate(UV1.y+chips*.12);
OutGlow=albedo*UV2.x*GlowPower;
OutAO=saturate(.91+wear*matte*.5);
if(Cinder>.01)
{
    float soot = saturate(dust.r*1.17+.54*grain.g-.49);
    float rust = saturate((grain.r+dust.b*.64-.71)*6.7);
    float3 scar = lerp(float3(.018,.017,.016),float3(.118,.054,.025),rust*soot);
    base=lerp(base,scar*(.45+.84*grain.g)+base*.114,Cinder);
    OutRough=.93-.34*soot;
    OutMetal=.16+.55*soot;
    OutNormal=normalize(float3(micro*2.7+float2(dust.r,grain.g)*.42-.21,1));
}
return base;
