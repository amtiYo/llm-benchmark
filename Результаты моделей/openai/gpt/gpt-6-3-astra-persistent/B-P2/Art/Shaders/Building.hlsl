//% surface instanced
//% attributes Pos UV0 UV1 UV2 VC VA Depth
//% vector Shower 0 0 0
//% texture Paint Estate
//% texture Packed Estate_P
//% texture Grain Noise_P
//% output Color Normal Metal Rough AO
float tex=floor(UV1.x+.5);
float2 cell=float2(tex-4.*floor(tex/4.),floor(tex/4.));
float2 uv=UV0;
float2 world=float2(dot(Pos,Parameters.TangentToWorld[0]),dot(Pos,Parameters.TangentToWorld[1]));
if(tex==1.) uv=world/547.;
if(tex==3.) uv=world/271.;
if(tex==11.) uv=world/418.;
float2 tc=(cell+.03125+.9375*frac(uv))*.25;
float2 dx=ddx(uv)*.234375;
float2 dy=ddy(uv)*.234375;
float3 sheet=Texture2DSampleGrad(Paint,PaintSampler,tc,dx,dy).rgb;
float3 rel=Texture2DSampleGrad(Packed,PackedSampler,tc,dx,dy).rgb;
float3 base=pow(max(.002,VC.rgb),2.2);
float2 p=Pos.xy+float2(-.61,.37)*Pos.z;
float4 noise=Texture2DSample(Grain,GrainSampler,p*.0023);
float2 mortar=float2(Pos.x*1.013+Pos.y*.76,Pos.z+Pos.x*.17-Pos.y*.12);
float3 streak=Texture2DSample(Grain,GrainSampler,mortar*float2(.0046,.00085)).rgb;
float4 micro=Texture2DSample(Grain,GrainSampler,p*.021);
float wear=saturate(UV2.y);
float dirt=saturate(.49*streak.g+.22*streak.r+.3*noise.r+.11*micro.g);
float flake=smoothstep(.72,.86,dirt+.17*(noise.b-.6))*wear;
float variation=.24*(noise.r-.51)+.18*(streak.r-.5)+.28*(micro.r-.5);
float age=saturate(.74*noise.g+.39*streak.g+.35*(noise.b-.6)+.35*(micro.r-.5)-.55);
float3 c=sheet*base*2.83;
if(tex==1.) c=lerp(c,base,.38);
c=lerp(c,c*.63+float3(.029,.022,.012),age*wear);
c=lerp(c,float3(.152,.136,.112)*(.7+.43*micro.b),flake*.65);
c*=1.+wear*(variation-age*.37);
float2 bump=(rel.rg*2.-1.)*(.44+wear*.46)+float2(noise.b-.5,micro.g-.5)*wear*.21;
float run=saturate(.38+streak.r*.52-.31*age+.41*max(0.,Parameters.TangentToWorld[2].z));
float wet=Shower.x*run;
c*=1.-.26*wet;
OutNormal=normalize(float3(bump*(1.-.31*wet),1.));
OutRough=clamp(UV1.y+(rel.b-.74)*.27+(micro.b-.5)*.11+.18*flake-.315*wet,.133,.99);
OutMetal=UV2.x;
OutAO=saturate(VA-.24*age*wear);
return min(.86,c*lerp(1.,VA,.74));
