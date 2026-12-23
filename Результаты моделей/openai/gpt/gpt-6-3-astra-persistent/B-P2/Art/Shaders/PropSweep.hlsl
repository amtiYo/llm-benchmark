//% surface unlit trans two nofog
//% attributes UV0 EyeDir
//% scalar Energy 6600
//% scalar Seat 0
//% output Glow Fade
// The tip stripe of each blade describes a cone during one shutter
// exposure. Integrate the moving disc with only a weak five-fold ripple.
float2 q=UV0*2.-1.;
float d=length(q);
float angle=atan2(q.x,q.y);
float sweep=.5+.5*cos(5.*angle+.4*d+1.94*d*d);
float feather=max(.004,.56*fwidth(d));
float rim=smoothstep(.934-feather,.941+feather,d)*(1.-smoothstep(.988-feather,.996+feather,d));
float ring=exp2(-6900.*(d-.968)*(d-.968));
float hole=smoothstep(.151,.257,d);
float tail=1.-smoothstep(.96-feather,1.,d);
float opacity=.25*(1.-smoothstep(.19,1.,d))+.105+rim*.055;
float pattern=lerp(.81,1.08,sweep);
OutFade=saturate(opacity*hole*tail*pattern*lerp(1.,.51,Seat));
float3 fin=float3(.054,.064,.073)+float3(.165,.173,.19)*rim;
fin+=float3(.15,.128,.071)*ring*(.28+sweep);
return fin*Energy;
