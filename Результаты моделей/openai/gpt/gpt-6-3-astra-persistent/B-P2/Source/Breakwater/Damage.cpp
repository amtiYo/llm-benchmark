#include "Raid.h"

using namespace BW;

void FRaid::Wound(FTrooper& S,int32 From,float Amount,EDeath Cause,FVector Source,int32 Gun)
{
    if(S.Dead || S.Drop==EDescent::Cabin || S.SpawnShield>0 || Amount<=0 || Champion>=0) return;
    if(Cause==EDeath::Zone && S.Flying()) return;
    const bool Enemy=Troops.IsValidIndex(From) && From!=S.Id;
    bool Head=Cause==EDeath::Head;
    const bool Direct=Cause==EDeath::Zone || Cause==EDeath::Fall || Cause==EDeath::Crash || Cause==EDeath::RunOver;
    float Taken=Amount;
    if(S.Shield>0 && !Direct && !S.Downed)
    {
        float Absorb=FMath::Min(S.Shield,Amount*(Head?.31f:.737f));
        S.Shield-=Absorb;
        Taken-=Absorb;
    }
    float Applied=FMath::Min(Taken,S.HP);
    S.HP=FMath::Max(0.f,S.HP-Taken);
    S.LastWound=Time;
    S.Suppress=1;
    if(Enemy)
    {
        S.Aggressor=From;
        S.LastThreat=Time;
        S.Brain.Noise=Source;
        S.Brain.LastNoise=Time;
        S.Brain.Source=From;
        S.Brain.AlertUntil=Time+7.5f;
        S.Brain.Perception=0;
        Troops[From].DamageGiven+=Applied+Amount-Taken;
        ++Troops[From].Hits;
        if(!From)
        {
            Lens.Hit=.198f;
            Lens.Damage=Amount;
            if(Head) Lens.HitHead=.198f;
            Cue(EBeat::Hit,S.Center(),FVector::UpVector,From,Head?2:(S.Shield>0?1:0));
        }
    }
    if(!S.Id)
    {
        Lens.Wound=FMath::Min(1.f,.26f+Amount*.011f);
        Lens.LastBearing=(Source-S.Feet).Rotation().Yaw;
        Lens.Shake=FMath::Clamp(.14f+Amount*.0029f,.14f,.5f);
        Lens.ShakePower=1.6f;
        Lens.Roll=Dice.FRandRange(-1,1)*FMath::Min(4.f,.145f*Amount);
        if(Amount>6) Cue(EBeat::Hurt,S.Center(),FVector::UpVector,From,int(Cause));
    }
    if(S.HP>0) return;
    if(S.Bag.Revive && !S.Downed && !Direct && !Head && S.Ready() && Amount<168)
    {
        S.Downed=true;
        S.Posture=FPosture();
        S.UntilRevive=Time+4.4f;
        S.HP=41;
        S.Shield=0;
        S.Bag.Revive=false;
        S.Handling.Reset();
        return;
    }
    Kill(S,From,Cause,Gun);
}

void FRaid::Kill(FTrooper& S,int32 From,EDeath Cause,int32 Gun)
{
    if(S.Dead || Champion>=0) return;
    if(From==-1 && S.Aggressor>=0 && Time-S.LastThreat<7) From=S.Aggressor;
    if(S.Vehicle>=0) Leave(S,true);
    S.Dead=true;
    S.Died=Time;
    S.Cause=Cause;
    S.HP=0;
    S.Place=Living--;
    S.Slayer=From;
    S.Handling.Reset();
    S.Motion=FVector::ZeroVector;
    const bool Credited=Troops.IsValidIndex(From) && From!=S.Id;
    float Range=Credited?FVector::Dist(Troops[From].Feet,S.Feet)*.01f:0;
    if(Credited)
    {
        ++Troops[From].KillCount;
        if(Cause==EDeath::Head) ++Troops[From].Headshots;
        if(!From)
        {
            Lens.HitKill=.46f;
            Combat.KillTimer=2.57f;
            Combat.KillDistance=Range;
            Combat.Victim=S.Id;
            Combat.LastWeapon=Gun;
            Combat.Vital=Cause==EDeath::Head;
            Cue(EBeat::Death,S.Center(),FVector::UpVector,From,int(Cause));
        }
    }
    Scatter(S);
    Combat.Feed.Add({From,S.Id,Gun,Cause,Time,Range});
    UE_LOG(LogTemp,Display,TEXT("Breakwater | %.1fs %s [%d] eliminated by %s [%d] at %.0fm, cause %d. %d remain"),
        Time,*S.Tag,S.Id,Credited?*Troops[From].Tag:TEXT("-"),From,Range,int32(Cause),Living);
    if(!S.Id)
    {
        EndTime=Time;
        Outcome=EEnding::Out;
        Panel=EPanel::Play;
        Cue(EBeat::Lost,S.Eye(),FVector::UpVector,0);
    }
    if(Living==1)
    {
        for(auto& Alive:Troops)
        {
            if(Alive.Dead) continue;
            Champion=Alive.Id;
            Alive.Place=1;
            Alive.Downed=false;
            EndTime=Time;
            if(Champion==0)
            {
                Outcome=EEnding::Win;
                Cue(EBeat::Won,Alive.Eye(),FVector::UpVector,0);
            }
            else
            {
                Outcome=EEnding::Out;
                Watching=Alive.Id;
            }
            Panel=EPanel::Play;
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Winner %s, %d eliminations, %.1f seconds elapsed"),*Alive.Tag,Alive.KillCount,Time);
            break;
        }
    }
}

void FRaid::DamageStructure(int32 Index,float Power,FVector Point,FVector Direction,int32 From,bool Blast)
{
    if(!Field.Pieces.IsValidIndex(Index)) return;
    FPiece& P=Field.Pieces[Index];
    if(P.Broken || P.Health<0) return;
    if(!Blast)
    {
        switch(P.Type)
        {
            case EStuff::Stone: case EStuff::Concrete: case EStuff::Metal: Power*=.36f; break;
            case EStuff::Rock: case EStuff::Pavement: return;
            case EStuff::Plaster: case EStuff::Sandbag: Power*=.75f; break;
            case EStuff::Fuel: Power*=1.24f; break;
            default: break;
        }
    }
    P.Health-=Power;
    if(P.Health>0) return;
    if(P.Type==EStuff::Fuel)
    if(auto* Car=Field.RoadFleet.Find(Index))
    {
        Field.Burn(Index,*Car,From);
        return;
    }
    P.Broken=true;
    if(Index>=Field.Viaduct.First && Index<Field.Viaduct.Last) Field.Viaduct.Fracture=true;
    Field.Remove(P.Stamp);
    FVector Center=P.Count?Field.Barriers[P.First].Center:Field.Pose(P.Stamp).GetLocation();
    if(P.Type==EStuff::Fuel)
    {
        Combat.Pending.Add(FExplosion{Center,FVector::UpVector,681,451,114,169,From,EDeath::Blast});
    }
    else
        Cue(EBeat::Debris,Point,Direction,From,int(P.Type),Blast?1.57f:1.f,Index);
    for(auto It=Field.Carried.CreateConstKeyIterator(Index);It;++It)
        if(Field.Sound(It.Value())) DamageStructure(It.Value(),1e6f,Point,Direction,From,true);
    if(P.Structure<0) return;
    FStructure& House=Field.Buildings[P.Structure];
    House.Damaged=true;
    for(FIntPoint Link:House.Links)
        if(Link.X==Index && Field.Sound(Link.Y))
            DamageStructure(Link.Y,1e6f,Point,Direction,From,true);
    if(House.Fallen || !P.Bearing) return;
    ++House.Lost;
    if(House.Lost<FMath::Max(2,FMath::CeilToInt(House.Supports*.47f))) return;
    House.Fallen=true;
    for(int32 PartId:House.Parts)
    {
        auto& Part=Field.Pieces[PartId];
        if(Part.Broken || Part.Health<0) continue;
        if(House.Fabric && Part.Type!=EStuff::Cloth) continue;
        if(FX.Canvas && Part.Stamp.Valid()) FX.Fold(PartId,Point);
        Part.Broken=true;
        Field.Remove(Part.Stamp);
        if(Part.Stamp.Valid() && Dice.FRand()<.24f)
        {
            FVector Origin=Field.Pose(Part.Stamp).GetLocation();
            Cue(EBeat::Debris,Origin,(Origin-House.Center).GetSafeNormal(),From,int(Part.Type),1.26f,PartId);
        }
    }
    Trails.Invalidate(House.Center,House.Half.Size2D()+25);
    Report(House.Center,From,35100);
    Cue(EBeat::Collapse,House.Center,FVector::UpVector,From,P.Structure,House.Half.Size2D());
    for(FTrooper& S:Troops)
    {
        if(S.Dead || S.Vehicle>=0) continue;
        FVector Local=FRotator(0,House.Yaw,0).UnrotateVector(S.Feet-House.Center);
        if(FMath::Abs(Local.X)<House.Half.X && FMath::Abs(Local.Y)<House.Half.Y &&
           FMath::Abs(Local.Z)<House.Half.Z+25)
            Wound(S,From,House.Fabric?9.f:63.f,EDeath::Blast,Point);
    }
    for(FStore& Pickup:Stock.Items)
        if(FVector::DistSquared2D(Pickup.Point,House.Center)<FMath::Square(House.Half.Size2D()+124))
            Pickup.Landing=true;
}

void FRaid::Detonate(FExplosion Burst)
{
    const FVector P=Burst.Pos;
    const float Radius=Burst.Range;
    const bool Water=P.Z<42 && Island.Ground(P)<-70;
    Cue(Water?EBeat::Splash:EBeat::Explosion,P,Burst.Normal,Burst.Owner,int(Burst.Type),Radius/505.f);
    Report(P,Burst.Owner,69500);
    double D=FVector::Dist(P,Eye);
    if(D<6541)
    {
        float K=1-Ramp(457,6541,D);
        Lens.Shake=FMath::Max(Lens.Shake,K*.47f);
        Lens.ShakePower=K*3.47f;
        Lens.Fear=FMath::Max(Lens.Fear,K);
    }
    for(auto& Op:Troops)
    {
        if(Op.Dead || Op.Drop==EDescent::Cabin) continue;
        float Range=FVector::Dist(P,Op.Center());
        if(Range>=Radius) continue;
        float Scale=1.f-Ramp(.46f,Radius,Range);
        if(!Field.Sight(P+Burst.Normal*11,Op.Center()))
            Scale*=Field.Sight(P+Burst.Normal*11,Op.Eye())?.54f:.18f;
        if(Op.Vehicle>=0) Scale*=Fleet[Op.Vehicle].Exposed()?.68f:Fleet[Op.Vehicle].Armored()?.08f:.23f;
        if(Op.Crouch>.68f) Scale*=.87f-.14f*Op.Posture.Prone;
        if(Scale<.03f) continue;
        if(Burst.Type==EDeath::Grenade && Burst.Owner!=Op.Id) ++Combat.FragHits;
        Wound(Op,Burst.Owner,Burst.Damage*Scale,Burst.Type,P);
        Op.Motion+=(Op.Center()-P).GetSafeNormal2D()*Scale*459.f;
        Op.Stun=FMath::Max(Op.Stun,Scale*.64f);
    }
    BlastHull(Burst);
    for(auto& Pack:Combat.Charges)
    {
        const FVector Point=Pack.Pose.GetLocation();
        if(FVector::DistSquared(P,Point)<FMath::Square(Radius*.64f) && Field.Sight(P+Burst.Normal*9,Point,Pack.Piece))
            Pack.Signal=true;
    }
    TArray<int32> Affected;
    Field.Gather(P,Radius*1.21f,Affected);
    for(int32 Id:Affected)
    {
        const auto& Part=Field.Pieces[Id];
        double Closest=MAX_dbl;
        FVector At=P;
        for(int32 J=0;J<Part.Count;++J)
        {
            const FBarrier& Shape=Field.Barriers[Part.First+J];
            FVector Q=Shape.Local(P);
            auto Nearest=Q.BoundToBox(-Shape.Half,Shape.Half);
            if(Shape.RampZ!=0)
            {
                const double Z=Q.Z-Shape.RampZ*Nearest.X;
                const double Extra=Z-FMath::Clamp(Z,-Shape.Half.Z,Shape.Half.Z);
                if(Extra!=0)
                {
                    const double Slope=Shape.RampZ;
                    Nearest.X=FMath::Clamp((Q.X+Slope*(Q.Z-FMath::Sign(Extra)*Shape.Half.Z))/(1.+Slope*Slope),
                        -Shape.Half.X,Shape.Half.X);
                }
                const double Rise=Shape.RampZ*Nearest.X;
                Nearest.Z=FMath::Clamp(Q.Z,Rise-Shape.Half.Z,Rise+Shape.Half.Z);
            }
            FVector Offset=Q-Nearest;
            if(Offset.SizeSquared()>=Closest) continue;
            Closest=Offset.SizeSquared();
            At=P-Shape.Rotate(Offset);
        }
        float Falloff=1.f-Ramp(60,Radius*1.21f,FMath::Sqrt(Closest));
        float Scale=Part.Type==EStuff::Tree?1.34f:(Part.Type==EStuff::Plaster?1.14f:1.f);
        DamageStructure(Id,Burst.Power*Scale*Falloff,At,(At-P+Up(34)).GetSafeNormal(),Burst.Owner,true);
    }
    float Depth=FMath::Abs(float(P.Z)-Island.Ground(P));
    if(Depth<Radius*.68f && Burst.Carve>0)
    {
        float Scale=1-Ramp(0,Radius*.68f,Depth);
        Island.Carve(P,Radius*.68f*FMath::Max(.62f,Scale),Burst.Carve*Scale);
        Field.Scorch(P,Radius);
        Field.SettleCars(P,Radius);
        Trails.Invalidate(P,Radius);
    }
    for(auto& Item:Stock.Items)
    {
        if(FVector::DistSquared(Item.Point,P)<FMath::Square(Radius*1.21f))
            Item.Landing=true;
    }
    for(auto& Car:Fleet.List)
        if(FVector::DistSquared(Car.Pos,P)<FMath::Square(Radius+910.f)) Car.Sleep=false;
}
