//% surface unlit light
//% attributes Pos Seconds
//% texture Grain Noise_P
//% vector Front 1 0 -12
//% scalar Cover .42
//% vector SunDir .65 .45 .52
//% output Glow
// Project onto a high sheet along the light vector, so the deck, vertical
// faces, treetops and the arms in front of the camera receive the same light.
float2 p=Pos.xy-Pos.z*SunDir.xy/max(.14,SunDir.z)-Seconds*float2(412.,-161.);
float3 pressure=Texture2DSample(Grain,GrainSampler,p/130000.).rgb;
float2 curl=Texture2DSample(Grain,GrainSampler,p.yx*float2(.7,-.7)/46765.+pressure.r*.19).rg;
float cover=smoothstep(.502,.806,.57*pressure.r+.24*pressure.g+.13*curl.g+.06*curl.r);
float cell=abs(dot(Pos.xy*.00001,Front.xy)-Front.z+.13*(pressure.g-.5));
float peak=1.-smoothstep(.32,1.05,cell);
return ((1.-cover*Cover)*(1.-.73*peak)).xxx;
