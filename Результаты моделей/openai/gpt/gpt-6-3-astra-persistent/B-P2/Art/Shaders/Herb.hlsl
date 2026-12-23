//% surface foliage masked two instanced
//% attributes UV0 VC Depth
//% vector Shower 0 0 0
//% texture Detail Branches
//% output Color Normal Mask Rough Back AO Spec
float4 blade=Texture2DSampleBias(Detail,DetailSampler,UV0,-.8);
float3 tint=pow(max(.002,VC.rgb),2.2);
float3 color=blade.rgb*tint;
OutMask=blade.a*.81*(1.-smoothstep(4950.,7810.,Depth));
OutNormal=float3(0,0,Parameters.TwoSidedSign);
OutSpec=.14+.095*Shower.x;
OutRough=.75;
OutRough-=.23*Shower.x;
OutBack=color*.26;
OutAO=VC.r*.95;
return color*(1.-.265*Shower.x);
//% next
//% attributes Pos UV2 Seconds LocalP
//% vector Gust 0 0 0
//% output Offset
float gust=sin(dot(Pos.xy,float2(.0101,.00238))+Seconds*2.52)+.51*cos(dot(Pos.xy,float2(.0141,-.0138))+Seconds*3.93);
float rush=2.19+.57*gust+sin(Seconds*4.31-dot(Pos.xy,Gust.xy)*.0076)*1.24;
return (float3(1.,.48,-.01)*gust+float3(Gust.xy,-.31)*rush*Gust.z*1.47)*UV2.x*saturate(LocalP.z*.02);
