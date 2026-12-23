//% surface unlit add two responsive
//% attributes UV0 UV1 UV2 VC VA Soft
//% texture Frames Spall
//% vector Grid 4 4 256
//% scalar Energy 1
//% output Glow Fade
float k=floor(UV1.x);
float2 cell=float2(k-Grid.x*floor(k/Grid.x),floor(k/Grid.x));
float mip=clamp(UV1.y,0.,log2(Grid.z)-3.);
float edge=.67*exp2(ceil(mip))/Grid.z;
float4 spin=Texture2DSampleLevel(Frames,FramesSampler,(clamp(UV0,edge,1.-edge)+cell)/Grid.xy,mip);
OutFade=saturate(spin.a*VA*(UV2.y>0. ? saturate(Soft*UV2.y):1.));
return spin.rgb*VC*(Energy*UV2.x);
