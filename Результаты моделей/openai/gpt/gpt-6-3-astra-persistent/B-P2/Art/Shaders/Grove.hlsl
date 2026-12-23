//% surface foliage masked two instanced
//% attributes UV0 UV1 UV2 VC Depth
//% vector Shower 0 0 0
//% texture Detail Branches
//% texture Cards Canopies
//% texture Wood Trunk
//% texture Relief Trunk_P
//% vector Season 1 1 1
//% output Color Normal Mask Rough Back AO Spec
float4 sprig=Texture2DSampleBias(Detail,DetailSampler,UV0,-1.15);
float4 card=Texture2DSampleBias(Cards,CardsSampler,UV0,-.83);
float3 bark=Texture2DSample(Wood,WoodSampler,UV0).rgb;
float2 rough=Texture2DSample(Relief,ReliefSampler,UV0).rg*2.-1.;
float farTree=step(1.5,UV1.x);
float leaves=step(.5,UV1.x);
float4 tex=lerp(sprig,card,farTree);
float3 tint=pow(max(.002,VC.rgb),2.2);
float3 leafColor=tex.rgb*Season*float3(1.13,1.18,1.0);
float3 shade=lerp(bark,leafColor,leaves)*tint;
float holes=saturate(tex.a*lerp(.73,.92,farTree));
OutMask=lerp(1,holes,leaves);
float2 bump=lerp(rough*.73,(tex.rg-tex.gr)*.95,leaves);
OutNormal=normalize(float3(bump,1.))*Parameters.TwoSidedSign;
OutSpec=.14+.095*Shower.x;
OutRough=lerp(.87,.75,leaves);
OutRough-=.23*Shower.x;
OutBack=leafColor*.16*leaves*tint;
OutAO=saturate(.38+VC.r*.55);
return shade*(1.+farTree*.18)*(1.-.235*Shower.x);
//% next
//% attributes Pos UV2 Seconds
//% vector Gust 0 0 0
//% output Offset
float gust=sin(dot(Pos.xy,float2(.0021,-.00238))+Seconds*1.52)+.62*cos(Pos.z*.008+Seconds*3.5);
float rush=1.84+.77*gust+sin(Seconds*2.44-dot(Pos.xy,Gust.xy)*.00213)*.56;
return (float3(1.,.51,.12)*gust+float3(Gust.xy,-.23)*rush*Gust.z*1.73)*UV2.x;
