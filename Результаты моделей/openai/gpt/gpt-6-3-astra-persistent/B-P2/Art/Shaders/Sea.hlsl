//% surface world
//% attributes Pos EyeDir Seconds Depth
//% texture Weather Noise_P
//% texture Bathymetry Noise_P
//% texture Ripples Ripples_P
//% texture Strand Coast
//% texture Wash Noise_P
//% texture Bubbles Whitecaps_P
//% vector Swirl 0 0 0
//% texture Clouds Sky0Small
//% texture Nimbus Sky4Small
//% vector Shower 0 0 0
//% vector Front 1 0 -12
//% vector Bearing 0.6 0 0
//% vector SunDir 0.79 0 0.62
//% vector SunHue 1 0.93 0.82
//% scalar Radiance 7900
//% output Color Normal Metal Rough Glow Spec
// Long waves move geometry, four shorter wind spectra perturb reflections.
float2 p=Pos.xy;
float t=Seconds;
float4 w=Texture2DSample(Ripples,RipplesSampler,(p-float2(81.,38.)*t)*.00031);
float4 h=Texture2DSample(Ripples,RipplesSampler,(p.yx-float2(-34.,61.)*t)*.00128);
float4 m=Texture2DSample(Ripples,RipplesSampler,(p-float2(177.,-51.)*t)*.000082);
float4 d=Texture2DSample(Ripples,RipplesSampler,(p-float2(17.,8.)*t)*.00714);
float2 slopes=.14*(h.yx-.5)+.18*(w.xy-.5)+.27*(m.xy-.5)+.063*(d.xy-.5);
float2 distortion=(slopes + (w.zw-.5)*.49);
float rain=max(Shower.y,1.-smoothstep(.21,.89,abs(dot(p*.00001,Front.xy)-Front.z)));
slopes*=1.+.64*rain;
slopes+=((d.wz-.5)*.17+(h.wz-.5)*.07)*rain;
float4 column=Texture2DSample(Bathymetry,BathymetrySampler,clamp((p+distortion*55.)/230550.+.5,.001,.999));
float height=column.r*2100.-1670.;
float z=max(0.,-height);
float2 coastNoise=Texture2DSample(Weather,WeatherSampler,p*.000135).xy;
float2 breaking=Texture2DSample(Weather,WeatherSampler,(p+distortion*40.)*.00183+float2(-t*.018,t*.01)).gb;
float beach=saturate(1.-z*.00235);
float shallow=saturate(exp2(-z*.00208));
float foam=saturate(((sin(z*.063+t*1.72+w.z*2.+m.z*3.)-1.)*.7+breaking.x+breaking.y*.33-.47)*3.2);
foam=max(foam*beach,(1.-smoothstep(8.,61.,z))*saturate(breaking.y+.37));
// Curving, slowly dissipating Kelvin wake and local contact darkening.
// Integrate them with the same wave slopes, lighting and foam as the surf.
float4 boiling=0.;
float2 wakeUV=(p-Swirl.xy)*Swirl.z;
[branch] if(Swirl.z>0. && max(abs(wakeUV.x),abs(wakeUV.y))<.5)
{
    float rim=1.-smoothstep(.404,.495,max(abs(wakeUV.x),abs(wakeUV.y)));
    float2 uv=(p+136.*(distortion+.24*(breaking-.5))-t*float2(28.,-7.))*.000571;
    float4 salt=Texture2DSampleLevel(Bubbles,BubblesSampler,uv,min(4.5,max(0.,log2(max(Depth,351.)*.00069))));
    float4 air=Texture2DSampleLevel(Bubbles,BubblesSampler,uv.yx*2.7+float2(t*.026,-t*.032),min(5.,max(0.,log2(max(Depth,351.)*.00164))));
    float2 drift=distortion*187.+(salt.ra-.5)*174.+(breaking-.5)*43.;
    boiling=Texture2DSampleLevel(Wash,WashSampler,wakeUV+.5+drift*Swirl.z,0)*rim;
    float b=boiling.g, a=boiling.r;
    slopes+=(h.zy-.5)*(b*.31+a*.19)+(w.yz-.5)*boiling.a*.42;
    float froth=b*.66+a*.68+boiling.a*.091;
    float veins=salt.g*.64+air.g*.47+salt.b*.25;
    float flecks=max(.024,(salt.r-.5)*1.62+(air.r-.5)*.81+veins+.12);
    float network=saturate(froth*(.37+flecks*.73)+(froth-.48)*.24);
    foam=max(foam,network);
}
float3 norm=normalize(float3(slopes.x,slopes.y,1.));
float3 refl=reflect(-EyeDir,norm);
float u=atan2(refl.y,refl.x)*.15915494309+Bearing.x;
float v=acos(clamp(refl.z,0.,1.))*.63661977236;
float3 sky=Texture2DSampleLevel(Clouds,CloudsSampler,float2(u,clamp(v,.035,.966)),1.6).rgb*12.3;
float fres=.026+.91*pow(1.-saturate(dot(norm,EyeDir)),4.9);
float sun=pow(saturate(dot(refl,SunDir)),1700.)*4.15;
float3 clear=float3(.012,.205,.168);
float3 deep=float3(.0026,.028,.051);
float3 scatter=lerp(deep,clear,shallow)*lerp(.63,1.46,coastNoise.r);
float3 sand=Texture2DSample(Strand,StrandSampler,(p+distortion*clamp(z,.1,152.))/490.).rgb;
scatter=lerp(scatter,sand*float3(.79,1.24,1.07)*(.68+w.z*.6),pow(beach,3.8)*.72);
float2 windSea=Texture2DSample(Weather,WeatherSampler,(p+distortion*262.-t*Front.xy*412.)*.000349).rg;
float chop=smoothstep(.6,.81,windSea.r*.45+windSea.g*.32+m.w*.34+.21*(h.z-.51));
foam=max(foam,chop*rain*.84);
float cover=max(Shower.z,rain);
float3 deck=Texture2DSampleLevel(Nimbus,NimbusSampler,float2(u-t*.00084,clamp(v,.02,.976)),1.6).rgb*12.3;
sky=lerp(sky,deck*float3(.279,.327,.396),cover);
sun*=1.-smoothstep(.15,.83,cover);
scatter*=lerp(float3(1.,1.,1.),float3(.26,.41,.455),cover);
if(Bearing.y>.5)
{
    sky*=lerp(float3(1.,1.,1.),float3(.21,.32,.49),cover);
    scatter*=float3(.086,.185,.294);
    sun*=1.53;
}
float3 light=(scatter*(1.-fres)*.88+sky*fres*.68+sun*SunHue)*Radiance;
float shade=saturate(boiling.b*1.12);
float3 milky=lerp(float3(.35,.43,.48),float3(.301,.424,.448),boiling.r);
light=lerp(light,light*float3(.25,.312,.35),shade);
light=lerp(light,light*.51+float3(.042,.152,.166)*Radiance*(1.-cover*.61),boiling.a*.61*(1.-shade));
OutGlow=lerp(light,milky*Radiance*(1.-cover*.49)*(1.-.65*Bearing.y)*(1.-.548*shade),foam);
OutMetal=0.;
OutNormal=norm;
OutSpec=lerp(.25,.36,foam);
OutRough=lerp(.125+.065*coastNoise.g,.63,saturate(foam+boiling.a*.37));
return lerp(scatter*.13,float3(.28,.29,.30),foam);
//% next
//% attributes Pos Seconds LocalP
//% output Offset
float2 p=Pos.xy;
float z=9.*sin(dot(p,float2(.0043,.0021))-Seconds*1.53)+5.*sin(dot(p,float2(-.008,.0037))+Seconds*2.28)+3.*cos(dot(p,float2(.0105,.013))+Seconds*3.13);
return float3(0.,0.,z*(1.-smoothstep(3920.,7150.,length(LocalP.xy))));
