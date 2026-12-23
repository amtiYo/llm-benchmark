//% surface instanced
//% attributes Pos VC Depth
//% vector Shower 0 0 0
//% texture Face Karst
//% texture Relief Karst_P
//% texture Fold Lime
//% texture FoldN Lime_P
//% texture Noise Noise_P
//% output Color Normal Rough AO
float3 axis=normalize(Parameters.TangentToWorld[2].xyz);
float3 w=abs(axis);
w=w*w*w*w;
w/=w.x+w.y+w.z+.00001;
float3 u=Pos*.00056;
float2 slab=(u.xy+float2(.35,-.65)*u.z);
float3 q=Texture2DSample(Noise,NoiseSampler,slab*.77).rgb;
float3 large=Texture2DSample(Noise,NoiseSampler,slab*.29).rgb;
float3 uvw=float3(u.x,u.y,-u.z-.062*u.x+.084*u.y);
uvw.z+=.066*(large.r-.5)+.028*(q.b-.5);
float3 xz=Texture2DSample(Face,FaceSampler,uvw.zx).rgb;
float3 yz=Texture2DSample(Face,FaceSampler,uvw.zy).rgb;
float3 xy=Texture2DSample(Fold,FoldSampler,uvw.xy*2.52).rgb;
float3 n1=Texture2DSample(Relief,ReliefSampler,uvw.zx).rgb;
float3 n2=Texture2DSample(Relief,ReliefSampler,uvw.zy).rgb;
float3 n3=Texture2DSample(FoldN,FoldNSampler,uvw.xy*2.52).rgb;
float3 v=Texture2DSample(Fold,FoldSampler,(u.xy+float2(.51,-.86)*u.z)*9.1).rgb;
float3 face=(w.y*xz+w.x*yz)*float3(.447,.567,.65);
float3 c=face+w.z*xy*float3(1.,1.32,1.91);
float3 color=pow(max(.002,VC),2.2)*c*(.82+.42*q.r+.22*(q.b-.5)+.66*(large.g-.5));
color*=lerp(.46+v*float3(2.64,4.,6.87),1.,smoothstep(8600.,18400.,Depth));
float soil=smoothstep(.71,.95,q.g+.29*(large.b-.5)+w.z*.25);
color*=lerp(1.,float3(.622,.731,.446),soil);
float wet=max(1.-smoothstep(8.,113.,Pos.z+q.b*43.),Shower.x*(.47+.41*q.r));
float3 worldDelta=w.y*float3(n1.y-.5,0,.5-n1.x)+w.x*float3(0,n2.y-.5,.5-n2.x)+w.z*float3(n3.rg-.5,0);
float2 detail=float2(dot(worldDelta,Parameters.TangentToWorld[0]),dot(worldDelta,Parameters.TangentToWorld[1]));
OutNormal=normalize(float3(detail*3.1+.31*(v.rg-.15),1.));
OutRough=saturate(.31+.58*(w.y*n1.b+w.x*n2.b+w.z*n3.b)-wet*.41);
OutAO=saturate(.83+.25*(q.g-.5));
return color*lerp(1.,.34,wet);
