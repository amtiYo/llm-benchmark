#include "Raid.h"

using namespace BW;

// A climbing orbit with tangent entry and exit. The aircraft always passes
// over the requested station and exposes itself to fire during its orbit.
FTransform FReconFlight::Path(float T) const
{
    const float Clock=T-Approach;
    const float Bend=FMath::Clamp(Clock,0.f,Turn);
    const float Heading=Course+FMath::RadiansToDegrees(Bend*Speed/Orbit);
    const FVector HeadingAxis=East(Heading);
    FVector P=Center-Right(HeadingAxis)*Orbit+HeadingAxis*(Speed*(Clock-Bend));
    P.Z=Altitude+24*T+FMath::Sin(T*.37f)*58;
    const float Bank=36.f*Ramp(-.64f,.53f,Clock)*Ramp(Turn+.76f,Turn-.47f,Clock);
    return FTransform(FRotator(.45f,Heading,Bank),P);
}

FTransform FReconFlight::Pose() const
{
    return FTransform(Rotation,Position-Rotation.RotateVector(BWTactical::Spec(BWTactical::Drone).Center));
}

void FRaid::RequestRecon(FTrooper& S)
{
    if(!S.Ready() || S.Bag.Radio<1 || Time-S.LastRecon<21.f) return;
    --S.Bag.Radio;
    S.LastRecon=Time;
    auto& D=Air.Scouts.AddDefaulted_GetRef();
    D.Requested=S.Id;
    D.Serial=++Air.Serial;
    D.Started=Time;
    D.Next=Time+2.6f;
    const bool Remote=S.Id==0 && HasPin && FVector::DistSquared2D(Pin,S.Feet)<FMath::Square(39200);
    D.Center=Remote?Pin:Island.Snap(S.Feet+East(S.Facing.Yaw)*2370);
    if(S.Id && Time-S.Brain.LastNoise<8 && FVector::Dist2D(S.Feet,S.Brain.Noise)<26100) D.Center=S.Brain.Noise;
    D.Course=S.Facing.Yaw+Air.Weather.FRandRange(82,124);
    if(Test==TEXT("Recon")) D.Course=S.Facing.Yaw+92;
    float High=FMath::Max(0.f,Island.Ground(D.Center))+11400;
    for(float T=0;T<=D.Life;T+=.75f)
    {
        auto Spot=D.Path(T).GetLocation();
        High=FMath::Max(High,Island.Ground(Spot)+5560);
    }
    D.Altitude=High;
    auto Initial=D.Path(0);
    D.Position=Initial.GetLocation();
    D.Rotation=Initial.Rotator();
    D.Velocity=East(D.Rotation.Yaw)*D.Speed;
    Cue(EBeat::Drone,S.Center(),Up(1),S.Id,1);
    Report(S.Center(),S.Id,1650);
    if(!S.Id)
    {
        Stock.Picked=Remote?TEXT("RECON ON WAYPOINT"):TEXT("RECON INBOUND");
        Stock.Flash=1.89f;
    }
}

void FRaid::SweepRecon(FReconFlight& D)
{
    auto& Pilot=Troops[D.Requested];
    D.Next=Time+3.46f;
    D.Last=Time;
    D.Returns.Reset();
    ++D.Sweeps;
    float Best=MAX_flt;
    for(const auto& S:Troops)
    {
        if(S.Id==Pilot.Id || S.Dead || S.Drop==EDescent::Cabin) continue;
        if(FVector::DistSquared2D(S.Feet,D.Center)>D.Radius*D.Radius) continue;
        auto Feature=S.Vehicle>=0?Fleet[S.Vehicle].Center()+Up(147):S.Eye();
        // Enclosed buildings and overhangs defeat the downward-looking optic.
        if(Obscured(D.Position,Feature) || !Field.Sight(D.Position,Feature)) continue;
        if(!S.Id) Air.Spotted=Time;
        ++Air.Reports;
        D.Returns.Add({S.Feet,S.Id,S.Vehicle<0?-1:Fleet[S.Vehicle].Kind(),Time,S.Flying()});
        float Range=FVector::Dist2D(S.Feet,Pilot.Feet);
        if(Pilot.Brain.Sees || Range>=Best || Pilot.Dead || (!Pilot.Id && !League)) continue;
        Best=Range;
        auto& Mind=Pilot.Brain;
        Mind.Noise=S.Feet;
        Mind.Source=S.Id;
        Mind.LastNoise=Time;
        Mind.AlertUntil=FMath::Max(Mind.AlertUntil,Time+5.f);
        Mind.Perception=Time+.18;
        Mind.Decision=Time+.23;
    }
    Cue(EBeat::Scan,D.Position,Up(1),D.Requested,D.Returns.Num());
    if(Test==TEXT("Recon"))
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Scout %d pulse %d from %s at %.2f sec returned %d contacts"),
            D.Serial,D.Sweeps,*D.Position.ToCompactString(),Time,D.Returns.Num());
}

void FRaid::AirWatch(float Dt)
{
    for(int I=Air.Scouts.Num()-1;I>=0;--I)
    {
        auto& D=Air.Scouts[I];
        const float FlyingTime=Time-D.Started;
        if(D.Strength<=0)
        {
            float Loss=Time-D.LostAt;
            D.Velocity.Z-=Dt*978;
            D.Velocity*=1-Dt*.105f;
            FVector Last=D.Position;
            D.Position+=Dt*D.Velocity;
            D.Rotation.Pitch=FMath::Lerp(D.Rotation.Pitch,D.Velocity.Rotation().Pitch,double(Sat(Dt*3.f)));
            D.Rotation.Roll+=Dt*(83+77*Ramp(0,2,Loss));
            D.Rotation.Yaw+=Dt*11;
            FSurfaceHit Barrier;
            if(D.Position.Z<0 || Field.Sweep(Last,D.Position,Barrier,71))
            {
                auto Mark=D.Position.Z<0?D.Position:Barrier.Point;
                Combat.Pending.Add({Mark,Up(1),531,314,99,124,D.Hunter,EDeath::Crash});
                Air.Scouts.RemoveAtSwap(I,1,EAllowShrinking::No);
            }
            continue;
        }
        if(FlyingTime>D.Life)
        {
            Air.Scouts.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        auto Next=D.Path(FlyingTime);
        D.Velocity=(Next.GetLocation()-D.Position)/FMath::Max(Dt,.0001f);
        D.Position=Next.GetLocation();
        D.Rotation=Next.Rotator();
        if(D.Requested!=Watching && !D.Warning && D.Active(Time) &&
            FVector::DistSquared2D(Subject().Feet,D.Center)<FMath::Square(D.Radius+2600))
        {
            Air.HostileUntil=Time+3.32;
            D.Warning=true;
            Cue(EBeat::Drone,D.Position,Up(1),Watching,2);
        }
        if(D.Active(Time) && Time>=D.Next) SweepRecon(D);
    }
}

void FRaid::DamageRecon(int32 Id,int32 From,float Amount,FVector Point)
{
    if(!Air.Scouts.IsValidIndex(Id)) return;
    auto& D=Air.Scouts[Id];
    if(D.Strength<=0 || Amount<=0) return;
    D.Strength-=Amount;
    if(!From)
    {
        Lens.VehicleHit=.21f;
        Cue(EBeat::Hit,Point,Up(1),From,1);
    }
    if(Test==TEXT("Recon")) UE_LOG(LogTemp,Display,TEXT("Breakwater | Scout hit strength %.2f at %.2f"),D.Strength,Time);
    if(D.Strength>0) return;
    D.LostAt=Time;
    D.Hunter=From;
    ++Air.Down;
    Cue(EBeat::Explosion,D.Position,D.Rotation.Vector(),From,int(EDeath::Crash),.77f);
    Cue(EBeat::Drone,D.Position,Up(1),D.Requested,3);
    if(From==0 || D.Requested==0)
    {
        Air.Knockdown=Time;
        Stock.Picked=D.Requested==0?TEXT("RECON LINK LOST"):TEXT("HOSTILE DRONE DOWN");
        Stock.Flash=2.3f;
    }
}
