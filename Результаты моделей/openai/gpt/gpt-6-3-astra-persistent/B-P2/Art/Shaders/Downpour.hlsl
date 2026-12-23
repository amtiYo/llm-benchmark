//% surface unlit trans two responsive
//% attributes UV0 UV1 UV2 VC VA Soft
//% scalar Energy 1
//% output Glow Fade
// Long exposure streak, crown, bead on the lens, or a return stroke.
float2 uv=UV0*2.-1.;
float a=1.;
float3 light=VC;
if(UV1.x<.5)
{
    float end=saturate(4.*(1.-abs(uv.x)));
    a=exp2(-4.2*uv.y*uv.y)*end*(1.-UV0.x*.42);
}
else if(UV1.x<1.5)
{
    float dist=length(uv);
    float theta=atan2(uv.x,uv.y);
    float rim=dist-.72-.065*cos(theta*11.);
    a=exp2(-164.*rim*rim)*(.64+.36*sin(theta*17.+UV1.x*6.28));
}
else if(UV1.x<2.5)
{
    uv.x+=.12*uv.y+.042*sin(uv.y*5.7);
    uv.y*=1.-.154*uv.y;
    float dist=length(uv);
    float g=exp2(-55.*(dist-.59)*(dist-.59));
    float spec=exp2(-45.*dot(uv-float2(.21,.39),uv-float2(.21,.39)));
    float bend=max(0.,-.31*uv.x+.74*uv.y);
    light=VC*(.09+bend*1.6)+spec*1.7;
    a=(.081+.53*g+.41*spec)*(1.-smoothstep(.73,.92,dist));
}
else
{
    float g=exp2(-38.*uv.y*uv.y);
    a=(g+.214*exp2(-5.*uv.y*uv.y))*(1.-smoothstep(.84,1.,abs(uv.x)));
}
OutFade=VA*saturate(a)*(UV2.y>0.?saturate(Soft*UV2.y):1.);
return light*(Energy*UV2.x);
