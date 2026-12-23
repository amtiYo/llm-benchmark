#include "Effects.h"
#include "Raid.h"

using namespace BW;

// Trails are sampled by the projectile integrator. A round crossing several
// metres in one video frame cannot leave gaps or travel past its first impact.
void FCombatVisuals::Travel(const FTracer& Round)
{
    const FVector P=Round.Pos;
    const FVector V=P-Round.Last;
    const float Distance=FVector::Dist(P,R->Eye);
    if(Distance>78600 || V.IsNearlyZero()) return;
    if(BWGun::Rocket(Round.Kind))
    {
        if(Round.Length<146 && Round.From==R->Watching) return;
        const int N=FMath::Clamp(FMath::CeilToInt(V.Size()/(Distance>26000?284:97)),1,9);
        for(int I=0;I<N;++I)
        {
            FVector Q=Round.Last+V*((I+Dice.FRand())/N);
            if(FVector::DistSquared(Q,R->Eye)<138*138) continue;
            auto& Fog=Puff(ESheet::Fleck,Q+Toss()*8,Range(43,74),Range(.61f,1.26f),Range(.22f,.53f));
            Fog.Expand=Range(96,218);
            Fog.Motion=FVector(64,-18,36)+Toss()*38;
            Fog.Damping=.63f;
            Fog.Light=.91f;
            Fog.Hue=FColor(237,226,207);
            Fog.Spin*=.52f;
        }
    }
    else if(Lines.Num()<594 && Distance<56200)
    {
        // Fade in away from the firer. A tracer crossing the lens has a
        // physical origin and a short exposure. It never joins the reticle.
        const bool Mine=Round.From==R->Watching;
        const float Skip=Mine?(Round.Kind>=BWGun::HandheldCount?306.f:678.f):95.f;
        const float Line=FMath::Min(float(V.Size()),Round.Length-Skip);
        if(Line<35) return;
        FVector From=P-V.GetSafeNormal()*Line;
        float Size=(BWGun::Shell(Round.Kind)?9.8f:(Round.Kind>=BWGun::HandheldCount?5.4f:3.17f))+Distance*.0021f;
        Lines.Add({From,P,FVector::ZeroVector,FColor(255,154,61),R->Time,Mine?.024f:.031f,
            Size,Round.Kind>=BWGun::HandheldCount?8.6f:5.8f,false});
    }
}
void FCombatVisuals::DrawTrails(float Dt)
{
    for(int I=Lines.Num()-1;I>=0;--I)
    {
        auto& L=Lines[I];
        float Age=Time-L.Born;
        if(Age>=L.Life)
        {
            Lines.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        float T=Sat(Age/L.Life);
        if(L.Spark)
        {
            float Step=FMath::Min(Dt,Age);
            L.Velocity*=1-2.26*Step;
            L.Velocity.Z-=860*Step;
            L.End+=L.Velocity*Step;
            L.Start=L.End-L.Velocity*FMath::Min(Age+.01f,.041f);
        }
        float Bright=1-Ramp(.17,1,T);
        Ribbon(L.Start,L.End,L.Width,0,L.Tint,Bright,L.Power);
        if(L.Spark && L.Width>3.1)
            Sprite(ESheet::Sparks,L.End,L.Width*2.7f,L.Width*2.7f,0,1,L.Tint,.87f*Bright,L.Power*.62f);
    }
}
void FCombatVisuals::Plumes(float Dt)
{
    for(int I=Damage.Num()-1;I>=0;--I)
    {
        const auto& Mark=Damage[I];
        if(Time>=Mark.Until || !R->Field.Sound(Mark.Piece))
        {
            Damage.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        if(FVector::DistSquared(Eye,Mark.Point)<10600.*10600.)
            Quad(ESheet::Scar,Mark.Point,Mark.Axis,Mark.Down,Mark.Pattern,FColor::White,Ramp(0,3,Mark.Until-Time),Mark.Grey);
    }
    for(int I=Particles.Num()-1;I>=0;--I)
    {
        auto& P=Particles[I];
        const float Age=Time-P.Born;
        if(Age<0) continue;
        if(Age>=P.Life)
        {
            Particles.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        const float Step=FMath::Min(Age,Dt);
        P.Motion.Z-=P.Gravity*Step;
        P.Motion*=FMath::Exp(-P.Damping*Step);
        P.Pos+=P.Motion*Step;
        P.Angle+=Step*P.Spin;
        const float K=Age/P.Life;
        float Size=P.Expand*EaseOut(K);
        float W=P.Width+Size;
        float H=P.Height+Size;
        float Frame=P.First+Age*P.Pace;
        float Alpha=P.Opacity;
        float Pivot=.5f;
        if(P.Type==ESheet::Fleck || P.Type==ESheet::Sparks)
        {
            Alpha*=1-Ramp(P.Type==ESheet::Fleck?.12f:0.f,1,K);
            if(P.Type==ESheet::Fleck && P.First==8)
            {
                Quad(P.Type,P.Pos,FVector(W,0,0),FVector(0,H,0),Frame,P.Hue,Alpha,P.Light,P.Soft);
                continue;
            }
        }
        else if(P.Type==ESheet::Smoke || P.Type==ESheet::Signal || P.Type==ESheet::Flame)
        {
            Pivot=.9f;
            Alpha*=Ramp(0,.17,K)*(1-Ramp(.53,1,K));
            Frame=FMath::Fmod(Frame,32.f);
        }
        else
        {
            Pivot=P.Type==ESheet::Blast?.835f:(P.Type==ESheet::Dust?.749f:.74f);
            Alpha*=1-Ramp(.82,1,K);
        }
        Sprite(P.Type,P.Pos,P.Reflect?-W:W,H,P.Angle,Frame,P.Hue,Alpha,P.Light,P.Soft,.5f,Pivot);
    }
}
