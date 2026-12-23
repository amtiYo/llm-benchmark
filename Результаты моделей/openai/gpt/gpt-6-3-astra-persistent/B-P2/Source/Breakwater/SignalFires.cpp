#include "Effects.h"
#include "Raid.h"

using namespace BW;
void FCombatVisuals::Perimeter(float Dt)
{
    auto& Z=R->Zone;
    for(const auto& Shot:Z.Incoming)
    {
        if(Shot.LeftGun>Time || Shot.Contact<=Time) continue;
        FVector P=Shot.At(Time);
        const float RangeCm=FVector::Distance(Eye,P);
        const float Size=FMath::Clamp(RangeCm*.00236f,14.f,343.f);
        if(Shot.Patrol && Time-Shot.LeftGun<.29f)
        {
            float Alpha=1-Ramp(.05f,.29f,Time-Shot.LeftGun);
            Sprite(ESheet::Sparks,Shot.Start,2460,2050,0,9,FColor(255,178,65),Alpha,12);
        }
        auto Last=Shot.At(Time-.069f);
        float Glow=1.f-Ramp(.14f,.46f,FMath::Min(Time-Shot.LeftGun,Shot.Contact-Time));
        Glow=.29f+Glow*.71f;
        Ribbon(Last,P,Size*1.38f,0,FColor(255,166,67),Glow,5.9f);
        Sprite(ESheet::Sparks,P,Size*1.66f,Size*1.66f,0,1,FColor(255,233,163),Glow,4.7f);
        if(RangeCm<94700)
        {
            // Trace the shell's curved gas trail at a few instants in the past.
            FVector Tail=P;
            for(int K=0;K<3;++K)
            {
                float Age=.092f*(K+1);
                FVector T=Shot.At(Time-Age);
                Ribbon(Tail,T,Size*1.7f+73*K,2,FColor(167,173,187),.3f-.089f*K,.68f,false);
                Tail=T;
            }
        }
    }
    if(Time<71 || Z.Radius<=98) return;
    if(FMath::Abs(FVector::Dist2D(Eye,Z.Center)-Z.Radius)>86900) return;
    // The limit is marked by red smoke on the ground, fading into windblown
    // haze beyond it. Keep the angular lattice stable as the line closes.
    float Spacing=FMath::Lerp(1090.f,3430.f,Ramp(1440,9400,Z.Radius));
    const float Target=2.f*PI*Z.Radius/Spacing;
    int32 N=8;
    while(N<Target && N<256) N*=2;
    const float NewMarkers=Ramp(.5f,.91f,Target/N);
    const float Dim=R->Sky.SkyIndex==0 || R->Sky.SkyIndex==3?1.f:1.55f;
    const float Scale=.55f+.45f*Ramp(950,9200,Z.Radius);
    for(int I=0;I<N;++I)
    {
        float Alpha=N==8 || (I%2==0)?1.f:NewMarkers;
        if(Alpha<.02f) continue;
        float Degrees=360.f*I/N;
        const FVector Axis=East(Degrees);
        float Phase=Degrees*7.3834f+float(R->Seed%523);
        float W=FMath::Sin(Phase*1.1f)*.5f+.5f;
        float Travel=FMath::Max(.01f,Z.End-Z.HoldUntil);
        float Retreat=Z.Closing?float((Z.From-Z.NextRadius)-((Z.Next-Z.Start)|Axis))/Travel:0;
        float Period=FMath::Clamp(647.f/FMath::Max(Retreat,1.f),.89f,3.8f);
        float SinceStart=FMath::Max(Time-Z.HoldUntil,0.f);
        float Last=FMath::Frac(Time/Period+W)*Period;
        auto Flare=[&](float Age,float Opacity)
        {
            if(Opacity<.01f) return;
            float Fraction=Sat((SinceStart-Age)/Travel);
            FVector T=Z.Closing?FMath::Lerp(Z.Start,Z.Next,double(Fraction)):Z.Center;
            float Radius=Z.Closing?FMath::Lerp(Z.From,Z.NextRadius,Fraction):Z.Radius;
            FVector Locus=T+Axis*(Radius+96+W*74);
            const float Dist=FVector::Distance(Eye,Locus);
            if(Dist>85500) return;
            float Fog=Opacity*Alpha*(1-Ramp(42400,85500,Dist));
            if(Fog<.012f) return;
            Locus.Z=FMath::Max(0.f,R->Island.Ground(Locus))+27;
            float Frame=FMath::Fmod(Time*15+W*32,32.f);
            float Grow=Z.Closing?Ramp(0,.34f,Age):1.f;
            float Signal=Scale*(1+.35f*W)*(.43f+.57f*Grow);
            const FVector Drift=FVector(121,-54,0)*Signal;
            const FVector Skew=(Up(-1370)-Drift)*Signal;
            Quad(ESheet::Signal,Locus,Across*(1210*Signal),Skew,Frame,FColor(255,46,16),
                Fog*.93f*Grow,1.43f*Dim,1.8f,.5f,.9f);
            float Core=FMath::Max(96.f*Scale,Dist*.0123f);
            float Heat=.82f+.18f*FMath::Sin(Time*36+Phase);
            Sprite(ESheet::Sparks,Locus,Core,Core,0,3,FColor(255,89,9),Fog*Heat,7*Dim);
            Sprite(ESheet::Sparks,Locus,Core*.78,Core*.78,0,1,FColor(255,176,81),Fog*Heat,4.3f*Dim);
            if(Dist>53700) return;
            float Offset=FMath::Fmod(Time*.168f+W,1.f);
            for(int32 K=0;K<3;++K)
            {
                float U=FMath::Fmod(Offset+K*.333f,1.f);
                FVector PlumePosition=Locus+Axis*(Scale*(94+481*U))+Drift*(U*3.1)+Up(Scale*(637+1010*U));
                float Extent=Scale*(820+U*2070);
                float Film=Grow*.43f*Fog*Ramp(0,.29f,U)*Ramp(1,.53f,U);
                Sprite(ESheet::Fleck,PlumePosition,Extent,Extent*(.73f+.22f*W),Phase+U*.52f,4+(I+K)%4,
                    FColor(191,61,23),Film,.82f*Dim,.99);
            }
        };
        // Red smoke shells arrive in a staggered sequence. Sample the line
        // at their landing times and keep the burning charges fixed there.
        if(Z.Closing)
        {
            float Blend=Ramp(.03f,Period*.67f,Last);
            Flare(Last,Ramp(0,.112f,Last));
            Flare(Last+Period,1-Blend);
        }
        else Flare(30,1);
    }
}
