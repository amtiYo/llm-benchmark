#include "Raid.h"
using namespace BW;

// A query-only prediction against the physical world. The incoming arc
// cannot anticipate a soldier or a vehicle changing course after release.
FVector FRaid::FragPath(FVector Point,FVector Speed,TArray<FVector>* Path,int* FirstBounce,bool Soft) const
{
    constexpr float Tick=FragPhysics::Tick;
    int32 Bumps=0;
    if(FirstBounce) *FirstBounce=999;
    for(int K=0;(K+1)*Tick<=(Soft?7.5f:FragPhysics::Fuse);++K)
    {
        Speed=FragPhysics::Step(Speed,Tick);
        FVector Q=Point+Speed*Tick;
        FSurfaceHit Barrier;
        const bool Contact=Field.Sweep(Point,Q,Barrier,4.7f);
        Point=Contact?Barrier.Point:Q;
        if(Contact || Point.Z<=0)
        {
            if(FirstBounce && !Bumps) *FirstBounce=Path?Path->Num():K;
            if(Path) Path->Add(Point);
            if(Point.Z<=0 || (Soft && FragPhysics::Blooms((K+1)*Tick,Bumps,true))) break;
            Point+=Barrier.Normal*1.6;
            Speed=FragPhysics::Rebound(Speed,Barrier.Normal);
            if(++Bumps==6 || FragPhysics::Rest(Speed)) break;
        }
        else if(Path && K%4==0) Path->Add(Point);
    }
    return Point;
}

bool FRaid::PickThrow(FTrooper& S)
{
    auto& B=S.Brain;
    ++Combat.FragAttempts;
    // Use observed motion sparingly. A defender who broke contact may
    // be crouched at a jamb or may already have left by the back door.
    const FVector Origin=S.Eye()+S.Motion*.102;
    auto Target=B.LastKnown+B.SeenVelocity.GetClampedToMaxSize2D(285.f)*(B.Sees?.89:.39);
    Target.Z=B.LastKnown.Z+23;
    const auto Bearing=(Target-Origin).Rotation();
    if(FMath::Abs(Angle(S.Facing.Yaw,Bearing.Yaw))>66.f) return false;
    bool Low=false;
    const float Distance=FVector::Dist2D(Target,Origin);
    if(Distance<812 || Distance>4220) return false;
    float Best=MAX_flt;
    float Aim=0;
    auto Try=[&](float Pitch,bool Short)
    {
        auto Rotation=FRotator(Pitch,Bearing.Yaw,0);
        auto Speed=FragPhysics::Velocity(Rotation.Vector(),S.Motion*.27,Short);
        const auto End=FragPath(Origin,Speed);
        float Off=FVector::Dist(End,Target);
        if(Off>Best || FVector::Dist2D(End,S.Feet)<668) return;
        if(!Field.Sight(End+Up(23),Target+Up(94))) Off+=273;
        if(Off>=Best) return;
        Best=Off;
        Aim=Pitch;
        Low=Short;
    };
    float Center=FMath::Clamp(float(Bearing.Pitch)+FMath::Lerp(-9.f,12.f,Ramp(1000,3810,Distance)),-42.f,31.f);
    if(Distance<1620) for(float H:{1.f,12.f,25.f,37.f})
        Try(FMath::Min(47.,Bearing.Pitch+H),true);
    for(float H:{0.f,7.f,-7.f,15.f,-15.f,25.f,36.f})
        Try(FMath::Clamp(Center+H,-43.f,48.f),false);
    if(Best>486) return false;
    const float Adjust=Aim;
    const bool Soft=Low;
    for(float Delta:{-3.5f,-1.7f,1.7f,3.5f}) Try(Adjust+Delta,Soft);
    if(Best>327) return false;
    float Error=2.09f-1.42f*B.Skill;
    B.ThrowAngle=FRotator(Aim+Dice.FRandRange(-Error,Error),Bearing.Yaw+Dice.FRandRange(-Error,Error),0);
    B.ThrowShort=Low;
    return true;
}
