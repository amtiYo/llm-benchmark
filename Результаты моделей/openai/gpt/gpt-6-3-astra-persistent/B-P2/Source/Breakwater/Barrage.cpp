#include "Raid.h"
#include "../../Art/Motor/Frigate.inl"
#include "../../Art/Motor/Shipping.inl"

using namespace BW;

// Both the moored escort and the patrol ship in the strait participate.
// At the start of the operation the escort ranges at sea. As the perimeter
// contracts, the batteries walk salvos over the vacated ground.
void FRaid::FireMission(FVector Start,FVector Impact,bool FromPatrol)
{
    auto& Z=Zone;
    const float Distance=FVector::Dist2D(Start,Impact);
    if(Distance<9400 || FVector::Dist2D(Z.Center,Impact)<Z.Radius+1130) return;
    for(const auto& S:Troops)
        if(!S.Dead && !S.Flying() && FVector::DistSquared2D(Impact,S.Feet)<FMath::Square(1330)) return;
    Impact.Z=FMath::Max(0.,Field.Floor(Impact,18,24600));
    auto& Shell=Z.Incoming.AddDefaulted_GetRef();
    Shell.LeftGun=Time;
    Shell.Start=Start;
    Shell.End=Impact;
    Shell.Patrol=FromPatrol;
    Shell.Strength=Z.Gunners.FRandRange(.88f,1.14f);
    const float Rise=Impact.Z-Start.Z;
    Shell.Loft=FromPatrol?FMath::Max(Distance*.196f,17100.f):
        FMath::Max(0.f,float(Distance*FMath::Tan(FMath::DegreesToRadians(Field.Escort.Pitch))-Rise)*.25f);
    const float Path=Distance+Shell.Loft*1.12f;
    Shell.Contact=Time+FMath::Clamp(Path/62400.f,1.41f,6.74f);
    ++Z.Launches;
    if(!FromPatrol) Field.Escort.Fire=Time;
    if(!League)
    {
        Cue(EBeat::Broadside,Start,(Impact-Start+Up(4*Shell.Loft)).GetSafeNormal(),-1,FromPatrol?1:0,Shell.Strength);
        const float Near=1-Ramp(1140,5420,FVector::Dist(Eye,Start));
        if(Near>0) {Lens.Shake=FMath::Max(Lens.Shake,Near*.45f);Lens.ShakePower=Near*2.7f;}
    }
    if(Test==TEXT("Broadside"))
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Battery %d fired %.2f arrival %.2f at %s. Margin %.0f"),
            int(FromPatrol),Time,Shell.Contact,*Impact.ToCompactString(),FVector::Dist2D(Impact,Z.Center)-Z.Radius);
}

void FRaid::Barrage(float Dt)
{
    auto& Z=Zone;
    auto& Gen=Z.Gunners;
    auto& Escort=Field.Escort;
    for(int32 I=Z.Incoming.Num()-1;I>=0;--I)
    {
        auto& Shot=Z.Incoming[I];
        float Remain=Shot.Contact-Time;
        if(!Shot.Whistle && Remain<=.86f)
        {
            Shot.Whistle=true;
            Cue(EBeat::Trail,Shot.End,(Shot.End-Shot.Start).GetSafeNormal(),-1,0,Shot.Strength);
        }
        if(Remain>0) continue;
        FVector Target=Shot.End;
        // The skyline can change while rounds are in flight.
        Target.Z=FMath::Max(0.,Field.Floor(Target,18,24600))+4;
        if(FVector::DistSquared2D(Target,Z.Center)>FMath::Square(Z.Radius+1030))
        {
            if(Target.Z>11) ++Z.ShoreHits;
            const float Strength=Shot.Strength;
            Detonate({Target,Up(1),711*Strength,546*Strength,169*Strength,42*Strength,-1,EDeath::Zone});
        }
        Z.Incoming.RemoveAtSwap(I,1,EAllowShrinking::No);
    }
    if(Z.Last || Z.Radius<580) return;
    // Rotate the foregun in the local coordinates of the ship. Its firing
    // limits exclude the superstructure, and the gun can be destroyed.
    if(Escort.Barrel>=0 && Field.Sound(Escort.Barrel) && Time>=Escort.Next)
    {
        if(!Escort.Trained)
        {
            const auto Pivot=Escort.Berth.TransformPosition({BWFrigate::TurretX,0,641});
            const int32 Attempts=24;
            float Best=MAX_flt;
            for(int32 I=0;I<Attempts;++I)
            {
                auto T=Z.Center+East(Gen.FRandRange(0,360))*(Z.Radius+Gen.FRandRange(1590,7950));
                float Distance=FVector::Dist2D(T,Pivot);
                if(Distance<22000) continue;
                T.Z=FMath::Max(0.f,Island.Ground(T));
                auto Direction=Escort.Berth.InverseTransformVectorNoScale(T-Pivot);
                float AngleLocal=Direction.Rotation().Yaw;
                if(FMath::Abs(AngleLocal)>BWFrigate::MaxYaw-3) continue;
                float Score=Gen.FRandRange(0,80)+FMath::Abs(AngleLocal-Escort.Yaw)*.47f;
                if(T.Z>64) Score-=58;
                if(Score>=Best) continue;
                Best=Score;
                Escort.AimAt=T;
                Escort.Heading=AngleLocal;
                Escort.Elevation=FMath::Clamp(Gen.FRandRange(23,39)+Direction.Rotation().Pitch,22.f,56.f);
                Escort.Trained=true;
            }
            if(!Escort.Trained) Escort.Next=Time+8;
        }
        else
        {
            Escort.Yaw=FMath::FInterpConstantTo(Escort.Yaw,Escort.Heading,Dt,38.f);
            Escort.Pitch=FMath::FInterpConstantTo(Escort.Pitch,Escort.Elevation,Dt,29.f);
            if(FMath::Abs(Escort.Yaw-Escort.Heading)<.08 && FMath::Abs(Escort.Elevation-Escort.Pitch)<.08)
            {
                const auto Muzzle=BWFrigate::Pose(Escort.Yaw,Escort.Pitch,0).Muzzle;
                FireMission(Escort.Berth.TransformPosition(Muzzle),Escort.AimAt,false);
                Escort.Trained=false;
                Escort.Next=Time+Gen.FRandRange(4.7f,9.1f)*(Z.Closing?.71f:1.04f);
            }
        }
    }
    if(Time<Z.NextShell) return;
    constexpr int32 PatrolId=2;
    const float Course=(Seed%360)+PatrolId*72.f+Time*.27f;
    const auto Patrol=East(Course)*(170000+PatrolId*14900)+East(Course+90.f)*1760+Up(836);
    if(Z.Salvo<=0)
    {
        FVector Radial=East(Gen.FRandRange(-180,180));
        float Strip=Gen.FRandRange(1480,7610);
        // Favour occupied sectors, without locking a shot to a particular
        // player. The next two shells follow the original line of fire.
        if(Gen.FRand()<.83)
        {
            int32 Seen=0;
            for(const auto& S:Troops)
            {
                if(S.Dead || S.Flying()) continue;
                float Radius=FVector::Dist2D(S.Feet,Z.Center);
                if(Radius<Z.Radius-23900 || Radius<150) continue;
                if(Gen.RandRange(0,Seen++)!=0) continue;
                Radial=(S.Feet-Z.Center).GetSafeNormal2D();
                Strip=FMath::Max(Strip,Radius-Z.Radius+Gen.FRandRange(-3900,6100));
            }
        }
        auto Across=Right(Radial);
        float Distribution=FMath::Clamp(Z.Radius*.48f,2350.f,15400.f);
        Z.Line=Z.Center+Radial*(Z.Radius+Strip)+Across*Gen.FRandRange(-Distribution,Distribution);
        Z.Spacing=Across*Gen.FRandRange(1800,3900)*(Gen.FRand()<.5f?-1.f:1.f)-Radial*Gen.FRandRange(300,1400);
        Z.Salvo=Gen.RandRange(2,3);
    }
    Z.NextShell=Time+(--Z.Salvo?Gen.FRandRange(.41f,.84f):Gen.FRandRange(3.43f,6.72f)*(Z.Closing?.7f:1.12f));
    FireMission(Patrol,Z.Line,true);
    Z.Line+=Z.Spacing;
}
