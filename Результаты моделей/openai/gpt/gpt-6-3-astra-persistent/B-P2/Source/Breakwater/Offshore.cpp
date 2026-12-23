#include "Raid.h"
using namespace BW;

// Fire support pushes in from the coast. Every successive perimeter contains
// the last defensible location. Radius and time are public to all contestants.
namespace Perimeter
{
    struct FWave
    {
        float Size,Wait,Travel,Harm;
    };
    constexpr FWave Waves[]={
        {82200,76,83,2.4f}, {55500,47,63,3.55f}, {34800,42,52,4.87f},
        {18600,36,49,6.12f}, {9600,32,41,8.f}, {4500,26,32,10.f},
        {1910,23,26,12.5f}, {580,14,21,15.f}, {0,9,16,19.f}
    };
}
void FRaid::Phase(bool First)
{
    using namespace Perimeter;
    FStrikeZone& Z=Zone;
    if(First)
    {
        Z=FStrikeZone();
        Z.Gunners.Initialize(Seed^0x59de015);
        Field.Escort.Next=16.f;
        Z.Radius=133000;
        FRandomStream Gen(Seed^0x71621);
        FVector Location=FVector::ZeroVector;
        float Best=MAX_flt;
        for(int I=0;I<156;++I)
        {
            const auto& Apt=Island.Sites[Gen.RandRange(0,Island.Sites.Num()-1)];
            FVector Q=Island.Snap(Apt.Center+East(Gen.FRandRange(-180,180))*Gen.FRandRange(1240,14820));
            if(Q.Z<105 || Q.Size2D()>77200 || Island.Normal(Q).Z<.78) continue;
            Q.Z=Field.Floor(Q,42,Q.Z+42);
            if(!Field.Room(Q+Up(1),79,176)) continue;
            const auto& Cell=Island.Sample(Q);
            float Score=Gen.FRandRange(0,20)+(Cell.Road<415?4.f:0.f)+FMath::Abs(float(Q.Size2D())-45100)*.000085f;
            if(Score<Best){ Best=Score; Location=Q; }
        }
        Z.Final=Location;
    }
    else
    {
        ++Z.Phase;
        if(Z.Phase>=UE_ARRAY_COUNT(Waves))
        {
            Z.Radius=Z.NextRadius=0;
            Z.HoldUntil=Time;
            Z.Last=true;
            Z.Damage=28;
            return;
        }
    }
    const auto& Wave=Waves[Z.Phase];
    Z.Damage=Wave.Harm;
    Z.Start=Z.Center;
    Z.From=Z.Radius;
    Z.NextRadius=Wave.Size;
    Z.HoldUntil=Time+Wave.Wait;
    Z.End=Z.HoldUntil+Wave.Travel;
    Z.Closing=false;
    Z.Notified=false;
    Z.WarnAt=Z.HoldUntil-11.f;
    FRandomStream Gen(Seed^0x121e1^(Z.Phase*3257));
    float Shift=FMath::Max(0.f,Z.From-Z.NextRadius);
    auto Toward=Z.Final-Z.Center;
    float Dist=Toward.Size2D();
    FVector Offset=Toward.GetSafeNormal2D()*FMath::Min(Shift*.82f,Dist*Gen.FRandRange(.45f,.77f));
    FVector Jitter=East(Gen.FRandRange(-180,180))*Gen.FRandRange(.047f,.75f)*Shift;
    Z.Next=Z.Center+(Offset+Jitter).GetClampedToMaxSize2D(Shift*.96f);
    if(FVector::Dist2D(Z.Next,Z.Final)>Z.NextRadius*.79f)
        Z.Next=Z.Final+(Z.Next-Z.Final).GetSafeNormal2D()*Z.NextRadius*.79f;
    if(Z.NextRadius<=610) Z.Next=Z.Final;
    Z.Next.Z=0;
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Fire mission %d at %.1fs, %.0fm to %.0fm. %d alive"),
        Z.Phase,Time,Z.From/100,Z.NextRadius/100,Living);
}
void FRaid::Strike(float Dt)
{
    auto& Z=Zone;
    if((StaticRange && Test!=TEXT("Broadside")) || Champion>=0) return;
    if(!Z.Last)
    {
        if(Time>=Z.HoldUntil)
        {
            if(!Z.Closing)
            {
                Z.Closing=true;
                Z.Pulse=Time;
                Cue(EBeat::Warning,Player().Eye(),FVector::UpVector,0,1);
            }
            float Alpha=Sat((Time-Z.HoldUntil)/(Z.End-Z.HoldUntil));
            Z.Radius=FMath::Lerp(Z.From,Z.NextRadius,Alpha);
            Z.Center=FMath::Lerp(Z.Start,Z.Next,double(Alpha));
            if(Alpha>=1) Phase();
        }
        else if(!Z.Notified && Time>Z.WarnAt)
        {
            Z.Notified=true;
            Cue(EBeat::Warning,Player().Eye(),FVector::UpVector,0,0);
        }
    }
    Barrage(Dt);
    if(Time<71.f) return;
    if(Time<Z.Tick) return;
    Z.Tick=Time+.835f;
    for(FTrooper& S:Troops)
    {
        if(S.Dead || S.Flying() || S.Drop==EDescent::Cabin) continue;
        float Distance=FVector::Dist2D(S.Feet,Z.Center);
        if(Distance<Z.Radius) continue;
        float Damage=Z.Damage*(1.f+.42f*Ramp(2200,19100,Distance-Z.Radius));
        if(S.Id==0 && Time-Z.LastEdge>3.7f)
        {
            Z.LastEdge=Time;
            Cue(EBeat::Warning,S.Eye(),FVector::UpVector,0,2);
        }
        S.Brain.DangerTime+=.835f;
        Wound(S,-1,Damage,EDeath::Zone,S.Feet+(S.Feet-Z.Center).GetSafeNormal2D()*759);
    }
}
