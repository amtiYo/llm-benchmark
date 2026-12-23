//% surface unlit trans noz
//% attributes Pos EyeDir CameraP Depth SceneZ
//% texture Vapor Vapour_P
//% vector Core 0 0 0
//% vector Radii 500 520 230
//% vector SunDir .6 0 .8
//% vector Pulse 0 1 0
//% vector KeyLight .73 .69 .61
//% vector FillLight .19 .23 .27
//% scalar Energy 1
//% output Glow Fade
// Integrate from the nearest point to the opaque surface or the cloud exit.
// Nonuniform scaling puts distance in ellipsoid space for the quadratic.
OutFade=0.;
float3 view=-normalize(EyeDir);
float3 ray=view/Radii;
float speed=length(ray);
float3 axis=ray/speed;
float3 origin=(CameraP-Core)/Radii;
float delta=-dot(origin,axis);
float3 closest=origin+delta*axis;
float inside=1.-dot(closest,closest);
float extent=sqrt(max(0.,inside));
float beginAt=max(0.,(delta-extent)/speed);
float endAt=min(SceneZ*length(Pos-CameraP)/max(.001,Depth),(delta+extent)/speed);
[branch] if(endAt<beginAt+.05 || inside<=0.) return 0.;
int n=int(clamp((endAt-beginAt)/(Radii.x*.12)+5.,6.,19.));
n=beginAt>18670.?min(n,10):n;
float stepLen=(endAt-beginAt)/float(n);
float2 film=Parameters.SvPosition.xy;
float jitter=frac(52.982*frac(dot(float2(.06711056,.00583715),film)));
float3 p=origin+(beginAt+stepLen*(.189+.622*jitter))*ray;
float3 stepP=ray*stepLen;
float3 flux=0.;
float tau=1.;
float age=Pulse.x;
float3 scale=float3(1.039,1.012,.634);
float3 scroll=float3(.126+Pulse.z-age*.021,.232+Pulse.z*.314+age*.007,-age*.038);
float3 shift=scale*SunDir*float3(.105,.105,.18);
float density=Pulse.y*stepLen;
float forward=pow(saturate(dot(view,SunDir)),6.);
[loop] for(int j=0;j<n;++j)
{
    // One bilinear fetch yields two adjacent slices of both scalar fields.
    float3 q=p*scale+scroll;
    float3 a=frac(q)*64.;
    float2 tile=float2(floor(a.z)-8.*floor(a.z*.125),floor(a.z*.125));
    float4 f=Texture2DSampleLevel(Vapor,VaporSampler,(tile*68.+a.xy+2.5)/544.,0.);
    float2 u=lerp(f.rb,f.ga,frac(a.z));
    float3 h=frac(q*3.273+float3(age*.034,-age*.031,-age*.039)+(u.y-.5)*.177+(u.x-.5)*.164)*64.;
    tile=float2(floor(h.z)-8.*floor(h.z*.125),floor(h.z*.125));
    f=Texture2DSampleLevel(Vapor,VaporSampler,(tile*68.+h.xy+2.5)/544.,0.);
    float2 detail=lerp(f.rb,f.ga,frac(h.z));
    float noise=(u.x-.5)*.858+(u.y-.5)*.33+(detail.x-.5)*.377+(detail.y-.5)*.233;
    float edge=1.-dot(p,p);
    float mass=saturate((edge-.43+noise)*2.61)*smoothstep(0.,.26,edge);
    float transmission=exp2(-mass*density*.0326);
    float3 s=frac(q+shift+(detail.y-.5)*.061)*64.;
    tile=float2(floor(s.z)-8.*floor(s.z*.125),floor(s.z*.125));
    f=Texture2DSampleLevel(Vapor,VaporSampler,(tile*68.+s.xy+2.5)/544.,0.);
    float2 sun=lerp(f.rb,f.ga,frac(s.z));
    float3 lit=p+shift/scale;
    float shadow=saturate((.6-dot(lit,lit)+(sun.x-.5)*.901+(sun.y-.5)*.38)*1.96);
    float rim=saturate(.34+.68*p.z+.31*dot(SunDir,p));
    float bounce=saturate(.42+p.z+.44*noise);
    float edgeLight=exp2(-2.51*shadow)*(.72+.47*rim);
    float scatter=saturate(.49+.52*dot(p,SunDir)+.22*edge+.23*(u.x-sun.x));
    float facing=(scatter+.14)*edgeLight*(1.04+forward*.36);
    float3 tint=FillLight*(.75+.43*bounce+.21*noise)+KeyLight*facing;
    tint*=1.+.31*(detail.x-.5)+.21*(detail.y-.5)+.3*(u.y-sun.y);
    flux+=tint*(tau*(1.-transmission));
    tau*=transmission;
    if(tau<.009) break;
    p+=stepP;
}
OutFade=1.-tau;
return flux*(Energy/max(.002,OutFade));
