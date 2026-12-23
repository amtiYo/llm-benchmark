//% surface instanced
//% attributes UV0 UV1 UV2 VC LocalP Pos
//% vector Shower 0 0 0
//% texture Face Slab
//% texture Packed Slab_P
//% texture Grain Noise_P
//% vector Tint 1 1 1
//% scalar Bump 1
//% scalar Finish 0.8
//% scalar Metalness 0
//% output Color Rough Metal Normal AO
float2 surf=UV0;
float3 paint=pow(max(VC.rgb,0.001),2.2)*Tint;
float3 c=Texture2DSample(Face,FaceSampler,surf).rgb*paint;
float3 n=Texture2DSample(Packed,PackedSampler,surf).rgb;
float2 p=(Pos.xy+float2(0.47,-0.65)*Pos.z);
float3 m=Texture2DSample(Grain,GrainSampler,p*.0023).rgb;
float d=Texture2DSample(Grain,GrainSampler,float2(p.x-p.y,p.y+p.x)*float2(.004,.0009)).r;
float grime=lerp(1,1.1-.24*m.x-.10*d+.1*m.z,UV2.y);
float2 nr=(n.rg*2.-1.)*Bump;
OutNormal=normalize(float3(nr,sqrt(max(.05,1.-dot(nr,nr)))));
OutMetal=Metalness;
OutRough=clamp(Finish+(n.b-.74)*.73+(m.g-.5)*.23,.15,.98);
float wet=Shower.x*saturate(.31+.37*d+.31*max(0.,Parameters.TangentToWorld[2].z));
OutRough=max(.13,OutRough-.285*wet);
c*=1.-.25*wet;
OutAO=saturate(grime*.98);
return c*grime;
