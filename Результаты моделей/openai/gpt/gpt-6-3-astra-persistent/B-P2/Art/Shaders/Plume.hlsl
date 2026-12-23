//% surface unlit trans two responsive
//% attributes UV0 UV1 UV2 VC VA Soft
//% texture Frames Spall
//% vector Grid 4 4 256
//% scalar Energy 1
//% scalar Heat 0
//% output Glow Fade
// Two temporally adjacent frames at the same mip. Each tile has an alpha guard
// band and dilation, sampled from the middle of the outermost allowed texel.
float k=floor(UV1.x);
float2 cell=float2(k-Grid.x*floor(k/Grid.x),floor(k/Grid.x));
float nxt=k+1.;
nxt-=step(Grid.x*Grid.y,nxt)*Grid.x*Grid.y;
float2 adjacent=float2(nxt-Grid.x*floor(nxt/Grid.x),floor(nxt/Grid.x));
float mip=clamp(UV1.y,0.,log2(Grid.z)-3.);
float pad=.67*exp2(ceil(mip))/Grid.z;
float2 uv=clamp(UV0,pad,1.-pad);
float4 a=Texture2DSampleLevel(Frames,FramesSampler,(uv+cell)/Grid.xy,mip);
float4 b=Texture2DSampleLevel(Frames,FramesSampler,(uv+adjacent)/Grid.xy,mip);
float4 spin=lerp(a,b,frac(UV1.x));
float mask=UV2.y>0. ? saturate(Soft*UV2.y) : 1.;
OutFade=saturate(spin.a*VA*mask);
float flare=1.+Heat*smoothstep(.35,.91,spin.r);
return spin.rgb*VC*(Energy*UV2.x*flare);
