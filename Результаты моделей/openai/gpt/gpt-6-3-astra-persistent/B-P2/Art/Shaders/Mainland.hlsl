//% surface unlit
//% attributes Pos EyeDir Depth UV0
//% texture Rock Bluff
//% texture Cloud Noise_P
//% vector SunDir 0.79 0 0.62
//% vector SunHue 1 .93 .82
//% scalar Radiance 8900
//% output Glow
// Fold-shaded limestone ridges on the far side of the open water.
float3 n=normalize(Parameters.TangentToWorld[2].xyz);
float2 p=Pos.xy;
float2 strata=float2(.78*p.x+.641*p.y,p.x*.19-.62*p.y+Pos.z);
float3 detail=Texture2DSample(Rock,RockSampler,strata/14836.).rgb;
float3 forest=Texture2DSample(Cloud,CloudSampler,p/44388.).rgb;
float3 haze=Texture2DSample(Cloud,CloudSampler,strata/54587.).rgb;
float ridge=1.-smoothstep(.41,.89,n.z+(.5-forest.g)*.55);
float peak=UV0.x;
float snow=smoothstep(80800.,116430.,Pos.z+forest.b*17100.+haze.g*14045.-17740.*ridge);
float3 mass=lerp(float3(.041,.064,.053),float3(.129,.138,.151),ridge);
mass*=.54+.81*forest.r+.39*detail.rgb;
mass=lerp(mass,float3(.53,.607,.65),snow);
float direct=saturate(dot(n,SunDir)+.31*(haze.b-.5));
float shade=lerp(.44,1.,smoothstep(.31,.67,forest.g*.68+haze.r*.32));
float3 face=mass*(SunHue*direct*shade*1.52+float3(.38,.47,.59)*(.45+.44*n.z));
float forward=pow(saturate(-dot(SunDir,EyeDir)),5.);
float dispersion=lerp(.38,.7,peak)+.091*haze.r+.041*forest.g;
float mist=lerp(dispersion,.194+.125*peak,smoothstep(3260.,38900.+peak*37200.,Pos.z));
float3 aerosol=lerp(float3(.314,.435,.558),SunHue*float3(.63,.67,.734),forward);
return (face*(1.-mist*.68)+aerosol*mist)*Radiance;
