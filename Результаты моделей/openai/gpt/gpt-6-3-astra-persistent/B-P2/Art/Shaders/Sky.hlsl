//% surface sky unlit two
//% attributes EyeDir Seconds CameraP
//% texture Clouds Sky0
//% texture Nimbus Sky4
//% texture Moon Moon
//% texture Cirrus Sky0
//% texture Grain Noise_P
//% vector FlareDir 0 0 1
//% scalar Flash 0
//% vector Shower 0 0 0
//% vector Front 1 0 -12
//% vector Bearing 0.6 0 0
//% vector SunDir 0.79 0 0.62
//% vector SunHue 1 0.93 0.82
//% scalar Radiance 8900
//% scalar Disc 1
//% output Glow
// Equirectangular upper hemisphere. The bright disc is reconstructed analytically.
float3 ray=-EyeDir;
float2 wind=float2(.00067,-.000262)*Seconds;
float above=smoothstep(.02,.6,ray.z);
float nearSun=smoothstep(.87,.98,dot(SunDir,ray));
float3 drift=normalize(ray-float3(wind,0.)*ray.z*above*(1.-nearSun*.935));
float u = atan2(drift.y,drift.x)*0.15915494309+Bearing.x;
float v = acos(clamp(drift.z,-1.,1.))*0.63661977236;
float3 sky = Texture2DSampleLevel(Clouds,CloudsSampler,float2(u,clamp(v,0.001,0.996)),0).rgb;
sky = max(0,sky*12.3-0.007);
float c = max(0,dot(ray,SunDir));
float core = smoothstep(0.999975,0.999994,c);
float halo = pow(c,650)*.95+pow(c,8100)*1.8;
float3 sun = SunHue*(core*45.+halo)*Disc;
// A moving bank over the island. Intersect the ray with a low curved
// deck, with a shallower layer of rain between it and the sea. Positions
// in km keep the band coherent all the way from cockpit to sea level.
float3 observer=CameraP*.00001;
// Curving the sheet away before the geometric horizon keeps the
// pressure field differentiable, even at shallow viewing angles.
float height=.995-clamp(observer.z,0.,.781);
float path=height/(.5*ray.z+sqrt(.25*ray.z*ray.z+.117*height));
float2 entry=observer.xy+ray.xy*path;
float2 driftP=entry-Front.xy*Front.z;
float3 tissue=Texture2DSampleLevel(Grain,GrainSampler,driftP*.68+float2(.51,.21),.6).rgb;
float2 curl=Texture2DSampleLevel(Grain,GrainSampler,driftP*2.7+tissue.r*.16,1.3).rg;
float2 billow=Texture2DSampleLevel(Grain,GrainSampler,driftP*1.72+tissue.gb*.075-Seconds*.0016,2.4).rg;
float bend=.397*(tissue.r-.43)+.19*(billow.r-.52)+.117*(curl.g-.54);
float shade=smoothstep(.193,.83,tissue.r*.56+curl.g*.16+billow.r*.28);
float pressure=dot(entry,Front.xy)-Front.z;
float edge=abs(pressure+.58*bend);
// A ground observer underneath the front sees a dark ceiling in every direction.
float lid=max(max(Shower.z*.973,Shower.y),1.-smoothstep(.42,1.47,edge+bend*.57));
float sheetV=acos(clamp(ray.z+.074*bend,0.01,.99999))*.63661977236;
float3 storm=Texture2DSampleLevel(Nimbus,NimbusSampler,float2(u-Seconds*.00084+.028*tissue.g,clamp(sheetV,.001,.990)),0).rgb;
storm=pow(max(.006,storm*12.3),1.29)*float3(.48,.559,.68);
storm*=lerp(1.32,.594,shade)*lerp(1.,.572,Shower.z);
storm*=lerp(.83,1.16,billow.g);
float shelf=1.-smoothstep(.0,.48,abs(edge+bend-.8));
storm*=1.-shelf*.38;
// At low angles the last kilometre is filled with air, haze and
// windblown spray. Fade to the same extinction colour as the terrain.
float2 fall=observer.xy+ray.xy*(1.71-.62*ray.z)-Front.xy*Front.z;
float2 veil=Texture2DSampleLevel(Grain,GrainSampler,fall*1.66+ray.z*Front.yx*.93,2.1).rg;
float curtain=(1.-smoothstep(.24,.92,abs(dot(fall,Front.xy))+.36*(veil.x-.5)))*(1.-smoothstep(.073,.61,ray.z));
float3 mist=lerp(float3(.41,.49,.59),float3(.14,.184,.236),Shower.z);
float haze=1.-smoothstep(.045,.396,ray.z-.066*(billow.g-.5));
storm=lerp(storm,mist*(.72+.28*veil.y),max(.48*curtain,.71*haze));
// Moonlight. The stars remain fixed while the clouds pass in front.
// The lunar albedo is projected onto a sphere at its true orientation
// as seen from the northern half of the island.
if(Bearing.y>.5)
{
    float2 starUV=float2(atan2(ray.y,ray.x)*.15915494309+Bearing.x,
        clamp(acos(clamp(ray.z,-1.,1.))*.63661977236,.001,.996));
    sky=Texture2DSampleLevel(Clouds,CloudsSampler,starUV,0.).rgb*12.3;
    float2 cirrusUV=float2(u-Seconds*.000072,clamp(.142+.848*v,.004,.994));
    float3 veils=Texture2DSampleLevel(Cirrus,CirrusSampler,cirrusUV,.36).rgb*12.3;
    float alpha=smoothstep(.71,1.582,veils.r)*.61;
    // Yellow-warm city light at the underside of the lower cloud layer.
    float lit=pow(c,19.);
    float3 diffuse=lerp(float3(.071,.098,.144),float3(.192,.273,.429),lit);
    diffuse*=.67+.372*saturate(veils.r*.587)+.27*tissue.g;
    sky=lerp(sky,diffuse,alpha);
    float3 across=normalize(cross(float3(0,0,1),SunDir));
    float3 high=cross(SunDir,across);
    float2 discUV=float2(dot(ray,across),dot(ray,high))/.0095;
    float rr=dot(discUV,discUV);
    float cover=smoothstep(.82,1.16,rr);
    float rise=sqrt(max(.0000001,1.-rr));
    float2 sphereUV=float2(atan2(discUV.x,rise)*.15915494309+.5,
        .5-asin(clamp(discUV.y,-1.,1.))*.318309886);
    float3 maria=Texture2DSampleLevel(Moon,MoonSampler,sphereUV,1.09).rgb;
    float phase=smoothstep(-.045,.055,rise*.89+discUV.x*.31+discUV.y*.091);
    float3 moon=maria*(.057+phase*(3.92+9.81*rise))*float3(1.,1.09,1.284);
    float3 scatter=float3(.476,.679,1.)*(.187*pow(c,41.)+.274*pow(c,947.)+.51*pow(c,4570.));
    sun=(moon*(1.-cover)*smoothstep(.97,.999,c)+scatter)*(1.-alpha*.58);
    storm*=float3(.166,.231,.346);
}
sky=lerp(sky,storm,saturate(lid));
sun*=1.-smoothstep(.08,.81,lid);
float rays=saturate(dot(ray,FlareDir));
float charge=Flash*(.048+pow(rays,7.)*(.35+shade*.68)+pow(rays,51.)*1.68);
float f=1.-smoothstep(1.,1.36,v);
return Radiance*((sky+float3(.57,.71,1.)*charge)*f+sun+(1.-f)*float3(.14,.16,.17)*(1.-.62*Bearing.y));
