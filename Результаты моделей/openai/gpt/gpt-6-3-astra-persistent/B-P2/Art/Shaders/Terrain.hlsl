//% surface
//% attributes Pos UV0 UV1 UV2 UV3 VC VA Depth Seconds
//% texture Soil Earth
//% texture SoilN Earth_P
//% texture Prairie Meadow
//% texture PrairieN Meadow_P
//% texture Fault Karst
//% texture Shale Bluff
//% texture ShaleN Bluff_P
//% texture Strand Coast
//% texture StrandN Coast_P
//% texture Pave Paving
//% texture PaveN Paving_P
//% texture Weather Noise_P
//% texture Veg Marsh
//% texture TownMap Noise_P
//% texture BaseMask Runway_P
//% texture ApronMap Aprons_P
//% texture Taxi Floor
//% vector Shower 0 0 0
//% vector Front 1 0 -12
//% vector StripAxis 1 0 36
//% vector StripOrigin 0 0 0
//% output Color Normal Rough AO
// Most of the island is covered by coastal scrub and exposed karst. Vary color and roughness
// at three scales, using vertex paint for the major boundaries and continuous grunge to soften them.
float2 p=Pos.xy;
float farView=smoothstep(8000.,53000.,Depth);
float3 macro=Texture2DSample(Weather,WeatherSampler,(p+851.)/15220.).rgb;
float3 wave=Texture2DSample(Weather,WeatherSampler,(p+float2(1360.,781.))/2760.).rgb;
float2 uv=p/336.+macro.rg*.017;
float4 grade=Texture2DSample(TownMap,TownMapSampler,clamp(p/230550.+.5,.001,.999));
float3 fineMacro=Texture2DSample(Weather,WeatherSampler,(p.yx*float2(.33,-.33)+p)/39941.).rgb;
float3 grass=Texture2DSample(Prairie,PrairieSampler,uv*1.1).rgb;
float2 grassN=Texture2DSample(PrairieN,PrairieNSampler,uv*1.1).xy;
float3 shrub=Texture2DSample(Veg,PrairieSampler,(p.yx+p.xy*float2(.33,-.33))/1260.).rgb;
float3 dirt=Texture2DSample(Soil,SoilSampler,uv.yx*float2(.69,-.69)).rgb;
float2 dirtN=Texture2DSample(SoilN,SoilNSampler,uv.yx*float2(.69,-.69)).xy;
dirtN=float2(1.-dirtN.y,dirtN.x);
float2 su=(p+Pos.z*float2(.45,.36))/830.+macro.gr*.021;
float3 axis=normalize(abs(Parameters.TangentToWorld[2].xyz));
float3 steep=abs(normalize(cross(ddx(Pos),ddy(Pos))));
float3 sides=lerp(axis,steep,.62);
float3 rock=Texture2DSample(Shale,ShaleSampler,su).rgb;
rock=lerp(rock,Texture2DSample(Shale,ShaleSampler,su.yx*.37+wave.gr*.017).rgb,.55*farView);
float3 u=Pos*.00056;
float2 slabUV=(u.xy+float2(.35,-.65)*u.z);
float3 q=Texture2DSample(Weather,WeatherSampler,slabUV*.77).rgb;
float3 large=Texture2DSample(Weather,WeatherSampler,slabUV*.29).rgb;
float3 uvw=float3(u.x,u.y,-u.z-.062*u.x+.084*u.y);
uvw.z+=.066*(large.r-.5)+.028*(q.b-.5);
float3 vertical=lerp(Texture2DSample(Fault,ShaleSampler,uvw.zx).rgb,
    Texture2DSample(Fault,ShaleSampler,uvw.zy).rgb,sides.x/(sides.x+sides.y+.001));
vertical*=float3(.301,.341,.425)*(.82+.42*q.r+.22*(q.b-.5)+.66*(large.g-.5));
float cliffFace=1.-smoothstep(.58,.859,sides.z);
rock=lerp(rock,vertical,cliffFace*.935);
float2 rockN=Texture2DSample(ShaleN,ShaleNSampler,su).xy;
float3 sand=Texture2DSample(Strand,StrandSampler,uv*.86).rgb;
float2 sandN=Texture2DSample(StrandN,StrandNSampler,uv*.86).xy;
float shore=1.-smoothstep(122.,426.,Pos.z+85.*(macro.g-.5)+38.*(wave.r-.5));
float grassTone=saturate(VC.b*1.25+.41*(wave.r-.5)+.47*(macro.r-.5));
float soil=smoothstep(.22,.74,VC.r+.65*(wave.r-.5)+.40*(macro.g-.5));
float cliffs=smoothstep(.27,.75,VC.g+.49*(rock.g-.20)+.49*(wave.g-.5));
cliffs=max(cliffFace,cliffs);
float crater=smoothstep(.12,.77,UV1.x+.29*(wave.b-.52));
grass*=lerp(float3(.65,1.08,.76),float3(1.46,1.26,.91),grassTone);
grass=lerp(grass,shrub*float3(.65,.76,.63),saturate((.27+macro.r*.29)*wave.g));
float3 color=lerp(grass,dirt*float3(1.36,1.49,1.33),soil);
float2 n=lerp(grassN,dirtN,soil);
float wet=saturate(1.-(Pos.z+wave.b*18.)/76.);
color=lerp(color,sand*float3(1.57,1.67,1.72),shore);
n=lerp(n,sandN,shore);
color=lerp(color,rock*float3(1.14,1.2,1.29),cliffs);
n=lerp(n,rockN,cliffs);
color=lerp(color,lerp(float3(.083,.103,.059),float3(.164,.127,.072),saturate(grassTone*.48+soil*.6)),.48*farView*(1.-cliffs)*(1.-shore));
float value=.88+.48*(macro.g-.5)+.19*macro.r+.29*(wave.r-.5)+.39*(fineMacro.r-.5);
color*=lerp(value,value*value,.65*farView);
color*=lerp(1.,.51,wet);
float2 pu=p/480.;
float3 asphalt=Texture2DSample(Pave,PaveSampler,pu).rgb;
float2 roadN=Texture2DSample(PaveN,PaveNSampler,pu).xy;
float edge=(wave.r-.5)*40.+(asphalt.g-.056)*100.;
float r=UV0.x;
float shoulder=(1.-smoothstep(395.,670.,r+edge*2.));
float paving=1.-smoothstep(341.,363.,r+edge);
paving=lerp(paving,grade.g,smoothstep(10300.,20300.,Depth));
float tape=abs(r-307.+(wave.r-.5)*2.1);
float strip=1.-smoothstep(4.,8.,tape);
float center=(1.-smoothstep(5.,10.,abs(UV2.x)))*(1.-smoothstep(78.,159.,r))*smoothstep(.0,.08,sin(UV0.y*.78539));
float tyre=1.-smoothstep(10.,48.,abs(abs(r-171.)-79.));
float paint=UV1.y*(1.-smoothstep(6500.,17800.,Depth));
float grit=Texture2DSample(Weather,WeatherSampler,p/92.).r;
float distress=saturate(1.38-wave.b*.46-wave.r*.65+3.3*(asphalt.g-.056)+.8*(grit-.5));
float stripes=max(center,strip)*distress*paint;
color=lerp(color,dirt*float3(1.14,1.35,1.39),shoulder*.86);
float3 pavingColor=asphalt*float3(1.39,2.01,2.92)*(.67+.39*macro.g+.31*wave.g-.23*tyre*(.31+.69*UV1.y));
pavingColor=lerp(pavingColor,dirt*.78,.31*smoothstep(247.,398.,r+wave.b*49.)*wave.b);
float urban=saturate(UV2.y*1.14+.27*(macro.g-.5)+.23*(wave.r-.5));
float3 filler=lerp(dirt*float3(.92,1.07,1.1),dirt.yyy*float3(.982,1.08,1.16),.18+.23*farView);
float3 service=lerp(pavingColor*float3(2.15,1.99,1.86),filler,saturate(.73*wave.r+.41*macro.g-.37));
service=lerp(service,lerp(service*float3(.67,.79,.96),float3(.092,.083,.073),.47),farView*.49);
color=lerp(color,service,urban);
n=lerp(n,roadN,urban*.69);
color=lerp(color,lerp(pavingColor,float3(.461,.423,.335),stripes),paving);
n=lerp(n,roadN,paving);
// The runway follows the seeded grading. Worn stencils reflect its actual heading.
// Asphalt, landing rub and reinforced concrete are mixed into deformable terrain.
float2 site=p-StripOrigin.xy;
float2 ap=float2(dot(site,StripAxis.xy),dot(site,float2(-StripAxis.y,StripAxis.x)));
float2 stripUV=ap/float2(32768.,16384.)+.5;
float4 lane=Texture2DSample(BaseMask,BaseMaskSampler,clamp(stripUV,float2(.002,.17),float2(.998,.83)));
float serviceY=abs(ap.y);
float surf=saturate(lane.r*1.04-.017+(wave.g-.5)*lane.r*(1.-lane.r)*1.24);
float direction=ap.x<0.?1.:-1.;
float2 end=ap*direction;
float hdg=direction>0.?StripAxis.z:StripAxis.z+(StripAxis.z>18.?-18.:18.);
float numeral=end.y>0.?hdg-10.*floor(hdg/10.):floor(hdg/10.);
float2 loc=float2(end.y-sign(end.y)*222.,-end.x-12182.)/float2(460.,1254.);
float2 atlas=float2(((numeral+.5)+clamp(loc.x,-.49,.49))*1280.,(.5+clamp(loc.y,-.49,.49))*2048.)/float2(32768.,16384.);
float id=Texture2DSample(BaseMask,BaseMaskSampler,atlas).g*(1.-step(.4999,max(abs(loc.x),abs(loc.y))));
float3 deck=Texture2DSample(Taxi,ShaleSampler,ap/571.+macro.rg*.035).rgb;
float shoulderMark=smoothstep(1052.,1087.,serviceY);
float3 concrete=deck*float3(1.05,1.,.945);
float3 runway=lerp(asphalt*float3(1.32,1.66,1.94),concrete,shoulderMark);
float3 lineMix=lerp(float3(.747,.677,.544),float3(.89,.546,.069),lane.b);
float pigment=max(max(lane.g,id),lane.b);
float wear=saturate(1.22-wave.g*.72+(asphalt.g-.063)*2.+.16*shoulderMark);
float3 slab=lerp(runway,lineMix,pigment*wear);
slab*=max(.15,(1.-lane.a*1.13))*(.84+.28*macro.g+.24*(wave.b-.5));
color=lerp(color,slab,surf);
n=lerp(n,lerp(roadN,float2(.5,.5),.44*shoulderMark),surf);
paving=max(paving,surf);
// A single atlas for the seeded port aprons, military pads, industrial
// traffic lanes, shopfront parking and streets. Triangles joining two
// projected patches have a deliberately invalid UV gradient.
float4 dCity=float4(ddx(UV3),ddy(UV3))*4096.;
float4 dWorld=float4(ddx(p),ddy(p));
float planOK=(1.-step(.112*max(.0001,dot(dWorld,dWorld)),dot(dCity,dCity)))
    *(1.-step(.4999,max(abs(UV3.x),abs(UV3.y))));
float4 yard=Texture2DSample(ApronMap,BaseMaskSampler,UV3+.5);
float coatWeight=saturate(yard.r+yard.g);
float laid=planOK*smoothstep(.07,.485,coatWeight+.051*(grit-.5));
float poured=saturate(.5+(yard.g-yard.r)*1.24);
float3 asphaltCourt=asphalt*float3(1.48,1.98,2.58)*(.67+.39*macro.g+.3*wave.g);
float3 paleSlabs=deck*float3(.992,1.365,2.067)*(.69+.37*macro.r+.28*wave.r);
float3 court=lerp(asphaltCourt,paleSlabs,poured);
court*=lerp(.57,1.05,coatWeight);
float worn=saturate(.99-.4*wave.b-.314*wave.g+2.6*(asphalt.g-.056)+.56*(grit-.36));
float luma=saturate((yard.b+yard.a)*1.26-.056);
float3 tint=lerp(float3(.588,.561,.485),float3(.833,.428,.079),saturate(yard.a*2.36));
court=lerp(court,tint,luma*worn);
color=lerp(color,court,laid);
n=lerp(n,lerp(roadN,float2(.5,.5),poured*.42),laid);
paving=max(paving,laid);
color=lerp(color,dirt*float3(.28,.29,.25),crater);
n=lerp(n,dirtN,crater);
float2 slope=(n*2.-1.)*(.89+cliffs*.33)*(1.-farView*.52);
// Water collects in shallow, hard depressions. Preserve a little of
// the aggregate even in the middle of a puddle, smooth only the normals.
float passage=dot(p*.00001,Front.xy)-Front.z;
float damp=(1.-smoothstep(.13,.695,passage))*smoothstep(-2.87,-.39,passage);
float film=max(wet,damp);
float apron=max(paving,urban*.89);
float poolHeight=.36*macro.r+.49*wave.g+.15*grit+(tyre-.56)*.025;
float planeMask=smoothstep(.952,.999,axis.z);
float pools=smoothstep(.428,.657,poolHeight+crater*.08)*apron*planeMask*damp;
float slick=max(pools,.55*film*apron);
color*=lerp(1.,lerp(.55,.38,saturate(paving+.38*urban)),damp);
slope*=1.-.88*saturate(slick);
// Expanding capillary waves are local to the drops, without a new sampler.
float2 dropUV=(p+float2(1721.,837.))*.027;
float2 cell=floor(dropUV);
float3 rnd=frac(float3(cell.xyx)*float3(.0973,.1031,.1271));
rnd+=dot(rnd,rnd.yzx+33.33);
rnd=frac((rnd.xxy+rnd.yzz)*rnd.zyx);
float phase=frac(rnd.z+Seconds*1.948);
float2 off=frac(dropUV)-.5+(rnd.xy-.5)*.36;
float rad=length(off);
float ring=rad-phase*.314;
float ripple=sin(ring*126.)*saturate(1.-abs(ring)*10.)*(1.-phase)*Shower.y;
slope+=off*(ripple*.569*pools*(1.-smoothstep(480.,2700.,Depth)));
OutNormal=normalize(float3(slope,1.));
float dry=clamp(.838-.14*paving+.11*(wave.b-.5),.45,.98);
float coat=lerp(.502,.333,apron)+.115*(wave.g-.5);
OutRough=clamp(lerp(lerp(dry,coat,film),.114+.093*grit,pools),.069,.98);
float ao=saturate(VA+.07*(wave.b-.5));
float contact=lerp(ao,max(.33,grade.a*grade.b),smoothstep(8600.,14300.,Depth));
OutAO=ao;
return color*contact;
