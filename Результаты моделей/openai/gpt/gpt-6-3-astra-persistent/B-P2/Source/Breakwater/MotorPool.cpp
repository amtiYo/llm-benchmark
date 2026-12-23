#include "MotorPool.h"
#include "Raid.h"

using namespace BW;

float FFieldVehicle::Distance(FVector P,FVector* Closest) const
{
    const auto& Spec=FleetSpec(Kind());
    FVector Q=Local(P),Offset=Q;
    double Best=MAX_dbl;
    for(int I=0;I<Spec.NumBoxes;++I)
    {
        const auto& Box=Spec.Box[I];
        FVector Delta=Q-Box.Center;
        FVector Gap=Delta-Delta.BoundToBox(-Box.Extent,Box.Extent);
        if(Gap.SizeSquared()<Best)
        {
            Offset=Gap;
            Best=Gap.SizeSquared();
        }
    }
    if(Closest) *Closest=World(Q-Offset);
    return FMath::Sqrt(Best);
}
bool FFieldVehicle::HitTest(FVector A,FVector D,float Radius,double& Time,FVector& N) const
{
    const auto& Spec=FleetSpec(Kind());
    FTransform T=Pose();
    A=T.InverseTransformPosition(A);
    D=T.InverseTransformVectorNoScale(D);
    FBarrier Shape;
    bool Hit=false;
    for(int I=0;I<Spec.NumBoxes;++I)
    {
        Shape.Center=Spec.Box[I].Center;
        Shape.Half=Spec.Box[I].Extent;
        FVector Normal;
        if(Shape.Intersect(A,D,Radius,Time,Normal))
        {
            N=T.TransformVectorNoScale(Normal);
            Hit=true;
        }
    }
    return Hit;
}

bool FFieldVehicle::Deflect(FVector& P,float Radius,float Stature,FVector& Push) const
{
    if(FVector::DistSquared2D(P,Pos)>1030*1030) return false;
    const auto& Footprint=Data();
    const auto X=Axis(),Y=Right(X);
    FVector D=P-Pos;
    double U=D|X,W=D|Y;
    double Deck=Pos.Z+FMath::Tan(FMath::DegreesToRadians(Rotation.Pitch))*U-FMath::Tan(FMath::DegreesToRadians(Rotation.Roll))*W;
    if(P.Z>Deck+(Quad()?125:Flying()?309:Jet()?336:Boat()?111:Armored()?226:214) || P.Z+Stature<Deck+(Jet()?-74:Boat()?-41:27)) return false;
    double Half=Footprint.Length-Footprint.Width;
    if(Wing() && FMath::Abs(W)>Footprint.Width && FMath::Abs(W)<568+Radius &&
       FMath::Abs(U)<94+Radius && P.Z+Stature>Deck+96+.071*FMath::Abs(W) && P.Z<Deck+166)
    {
        FVector Fix=X*(FMath::Sign(U+.001)*(94.2+Radius)-U);
        P+=Fix;
        Push+=Fix;
        return true;
    }
    if(Flying() && !Wing() && U< -225)
    {
        if(U<-868 || P.Z+Stature<Deck+144) return false;
        Half=768;
    }
    FVector Off(U-FMath::Clamp(U,-Half,Half),W,0.);
    double Gap=Off.SizeSquared();
    double Span=(Flying() && U< -225?54:Footprint.Width)+Radius;
    if(Gap>=Span*Span) return false;
    double L=FMath::Sqrt(Gap);
    FVector Delta=L>.01?(X*Off.X+Y*Off.Y)*((Span+.15)/L-1.):Y*Span;
    Push+=Delta;
    P+=Delta;
    return true;
}

void FRaid::MakeFleet()
{
    Fleet.List.Reserve(Field.Parking.Num()+4);
    int Numbers[FleetKinds]={};
    for(const auto& Stand:Field.Parking)
    {
        if(Stand.Type<0 || Stand.Type>=FleetKinds) continue;
        int Id=Fleet.List.Num();
        auto& V=Fleet.List.AddDefaulted_GetRef();
        V.Id=Id;
        V.Site=Stand.Site;
        V.State.Kind=Stand.Type;
        V.Pos=Stand.Position;
        V.Rotation.Yaw=Stand.Yaw;
        V.Hull=V.Data().Integrity;
        if(V.Boat())
        {
            V.Pos.Z=FIsland::Swell(V.Pos,0);
            V.Sleep=false;
            V.Grounded=false;
        }
        else
        {
            V.Pos.Z=Field.Floor(V.Pos,50,V.Pos.Z+45)+1;
            V.Ground=V.Pos.Z;
            V.Grounded=true;
            V.State.Rotor=Id*1.14;
        }
        V.State.Course=V.Rotation.Yaw;
        if(V.Tank())
        {
            V.Belts[0].Issue(BWGun::Tank,1,13,RoundsFor(BWGun::Tank).Cadence);
            V.Belts[1].Issue(BWGun::Coax,150,450,4.7f);
        }
        else if(V.Armored() || V.Jet())
        {
            V.Belts[0].Issue(BWGun::Cannon,V.Jet()?11:9,V.Jet()?33:27,3.8f);
            V.Belts[1].Issue(BWGun::Coax,120,360,4.2f);
        }
        else if(V.Wing())
        {
            V.WingState.Course=V.Rotation.Yaw;
            V.Belts[0].Issue(BWGun::MG,182,364,4.6f);
            V.Belts[1].Issue(BWGun::Pod,12,12,6.91f);
        }
        else if(V.Flying())
        {
            V.Belts[0].Issue(BWGun::MG,84,252,4.1f);
            V.Belts[1].Issue(BWGun::Pod,8,16,6.1f);
        }
        else if(!V.Quad()) V.Belts[0].Issue(BWGun::MG,90,270,4.28f);
        ++Numbers[Stand.Type];
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Fleet Lancer %d, RHIB %d, Shrike %d, Jackal %d, Cairn %d, Skua %d, Lucerna %d, Q7 %d"),Numbers[0],Numbers[1],Numbers[2],Numbers[3],Numbers[4],Numbers[5],Numbers[6],Numbers[7]);
}

int32 FRaid::ChooseMotor(const FTrooper& S) const
{
    if(S.Vehicle>=0 || S.Drop!=EDescent::Ground || S.Dead || S.Downed) return -1;
    const FVector EyePoint=S.Eye();
    const FVector Facing=S.Facing.Vector();
    float Best=MAX_flt;
    int32 Found=-1;
    for(const auto& V:Fleet.List)
    {
        if(!V.Vacant() || FVector::DistSquared(V.Pos,S.Feet)>1234*1234 || V.Velocity.SizeSquared()>840*840) continue;
        if(S.Id && S.Brain.Motor!=V.Id) continue;
        FVector Closest;
        float Range=V.Distance(S.Center(),&Closest);
        if(Range>(S.Water || V.Boat()?271.f:205.f)) continue;
        FVector Axis=V.Center()-EyePoint;
        double Dot=Facing|Axis.GetSafeNormal();
        if(!S.Id && Dot<-.22f && Range>85) continue;
        if(!Field.Sight(EyePoint,Closest+Up(6)) && !Field.Sight(EyePoint,V.Sight())) continue;
        float Cost=Range-Dot*151;
        if(Cost<Best){Best=Cost;Found=V.Id;}
    }
    return Found;
}

bool FRaid::Board(FTrooper& S,int32 Id)
{
    if(!Fleet.Valid(Id) || S.Dead || S.Downed || S.Vehicle>=0 || S.Flying()) return false;
    auto& V=Fleet[Id];
    if(!V.Vacant()) return false;
    V.Driver=V.LastDriver=S.Id;
    V.Pilot=FDriveBrain();
    V.Pilot.Previous=V.Pilot.Departure=V.Pos;
    V.Pilot.FirstShot=V.Shots;
    V.Pilot.Check=Time+2.35f;
    V.Pilot.LastDrive=Time;
    V.Pilot.Height=Dice.FRandRange(4470.f,7340.f);
    V.Pilot.Duration=V.Boat()?Dice.FRandRange(27.f,42.f):Dice.FRandRange(53.f,108.f);
    V.Pilot.Heading=V.Rotation.Yaw;
    V.LastUsed=V.LastLook=Time;
    V.Sleep=false;
    V.Weapon=0;
    V.RemoteSight=false;
    V.SeatAt=Time;
    V.Wait=.41f;
    V.State.Gunner=false;
    V.Traverse=V.Zoom=V.State.Yaw=V.State.Pitch=0;
    S.Vehicle=Id;
    S.Motion=V.Velocity;
    if(V.Wing())
    {
        auto& A=V.WingState;
        A.Nose=A.Path=A.Bank=A.TrimYaw=A.TrimPitch=A.ScanYaw=A.ScanPitch=0;
        A.Course=V.Rotation.Yaw;
        A.HasFlown=A.DeadStick=A.Return=false;
        A.AutoGear=true;
        A.Pass=A.NextRun=A.FollowUntil=A.Extension=0;
        A.Mark=-1;
        V.Pilot.Duration=Dice.FRandRange(55.f,95.f);
        V.Pilot.Height=Dice.FRandRange(7650.f,12350.f);
    }
    S.Facing=FRotator(V.Wing()?0.:V.Flying()?-6.:V.Rotation.Pitch-(V.Quad()?7:0),V.Rotation.Yaw,0);
    S.Feet=V.Quad()?V.Sight()-Up(163):V.Center()-Up(97);
    S.Posture=FPosture();
    S.Water=S.Grounded=S.Duck=false;
    S.Crouch=S.Lean=S.Run=S.Speed=S.Swimming=S.VerticalBob=S.JumpBuffer=0;
    S.Handling=FHandlingState();
    S.SpawnShield=0;
    auto& B=S.Brain;
    B.Job=EBotOrder::Pilot;
    B.Motor=Id;
    B.Route.Reset();
    B.Path.Reset();
    B.RouteNode=B.Node=0;
    B.Decision=B.MoveUntil=B.RepathAt=B.NoProgress=B.Stuck=B.Still=0;
    B.Travel=false;
    B.LastPos=S.Feet;
    B.MoveCheck=Time+2.69f;
    if(!S.Id && !League)
    {
        Lens.ToggledAim=Lens.ToggledDuck=Lens.ToggledSprint=false;
        Lens.Glass=Lens.Pitch=Lens.Yaw=Lens.Roll=0;
        V.Chase=false;
    }
    ++Fleet.Rides[V.Kind()];
    Cue(EBeat::Board,V.Pos,V.Axis(),S.Id,V.Kind());
    Report(V.Pos,S.Id,10400);
    if(Testing) UE_LOG(LogTemp,Display,TEXT("Breakwater | %.1fs unit %d entered %s [%d] at %s"),Time,S.Id,V.Data().Name,V.Id,*V.Pos.ToCompactString());
    return true;
}

bool FRaid::Leave(FTrooper& S,bool Force)
{
    if(!Fleet.Valid(S.Vehicle)) return false;
    auto& V=Fleet[S.Vehicle];
    auto& Hull=V.Data();
    FVector X=V.Axis(),Y=Right(X);
    FVector Exit=V.Pos;
    bool Bail=V.Flying() && V.Height>=689.f && !Force;
    bool Released=false;
    if(Bail)
    {
        Exit+=V.Wing()?Y*367-X*148+Up(435):Y*328+X*185+Up(26);
        Released=true;
    }
    else
    {
        double Edge=Hull.Width+(V.Quad()?55:V.Wing()?173:V.Flying()?170:76);
        double Face=Hull.Length+86;
        double Preferred=(S.Facing.Vector()|Y)>.2?1:-1;
        double Best=MAX_dbl;
        for(int I=0;I<14;++I)
        {
            double Side=(I%2?-1:1)*Preferred;
            double Along=I<2?(V.Quad()?-18.:V.Wing()?224.:32.):(I<4?-149.:(I<6?151.:(I<8?-Face:Face)));
            double Across=I<6?Edge*Side:(I<10?0:(Edge+91)*Side);
            if(I>=10) Along=I<12?-133:97;
            FVector Q=V.Pos+X*Along+Y*Across;
            Q.Z=FMath::Max(-113.,Field.Floor(Q,29,Q.Z+201));
            if(!Force && !Field.Room(Q+Up(1),32,174)) continue;
            if(!Force && !Field.Sight(V.Center(),Q+Up(134))) continue;
            if(!Force && V.Distance(Q+Up(91))<32) continue;
            double Penalty=I*47+FMath::Abs(Q.Z-V.Pos.Z)*.47+(Q.Z< -58?119:0);
            if(Penalty<Best)
            {
                Best=Penalty;
                Exit=Q;
                Released=true;
                if(Penalty<43) break;
            }
        }
    }
    if(!Released && !Force)
    {
        if(!S.Id) Fleet.Blocked=Time;
        return false;
    }
    if(Testing) UE_LOG(LogTemp,Display,TEXT("Breakwater | %.1fs unit %d left %s [%d] at %s%s"),Time,S.Id,V.Data().Name,V.Id,*Exit.ToCompactString(),Bail?TEXT(" under canopy"):TEXT(""));
    if(League)
    {
        const auto& N=V.Pilot;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Ride %d %d %d age %.2f moved %.1f net %.1f road %.2f idle %.2f backed %.2f blocks %d gun %.2f fight %.2f shots %d end %s"),
             V.Kind(),V.Site,V.Id,Time-V.LastUsed,N.Odometer*.01f,FVector::Dist2D(V.Pos,N.Departure)*.01,
             N.OnRoad,N.IdleSeconds,N.ReverseSeconds,N.BlockTries,N.TurretSeconds,N.EngagedSeconds,V.Shots-N.FirstShot,
             Force?TEXT("lost"):V.Sinking?TEXT("sank"):N.Blocked>=3?TEXT("stuck"):TEXT("ok"));
    }
    V.Driver=-1;
    V.LastUsed=Time;
    V.State.Gunner=false;
    V.Chase=false;
    V.Zoom=0;
    S.Vehicle=-1;
    S.Feet=Exit;
    S.Motion=Force?FVector::ZeroVector:V.Velocity*(Bail?.83:.51);
    if(V.Wing() && Bail) S.Motion=S.Motion.GetClampedToMaxSize(2720.)+Up(346.);
    S.Grounded=!Bail;
    S.Standing=-1;
    S.Water=!Bail && Exit.Z<-85;
    S.LastGround=Time;
    S.Recover=.31f;
    S.Handling=FHandlingState();
    S.Handling.Raise=1;
    S.Handling.Delay=.47f;
    S.Facing.Roll=0;
    S.Brain.Motor=-1;
    S.Brain.ModeUntil=Time+17.2f;
    S.Brain.Decision=0;
    S.Brain.Travel=false;
    S.Brain.Job=EBotOrder::Search;
    S.Brain.RepathAt=S.Brain.Replan=S.Brain.MoveUntil=S.Brain.Stuck=0;
    S.Brain.Path.Reset();
    S.Brain.Route.Reset();
    S.Brain.LastPos=Exit;
    if(!S.Id) Lens.ToggledAim=false;
    if(Bail)
    {
        S.LandingZone=Island.Snap(V.Pos+X*2520);
        S.AirTime=0;
        S.AutoRig=true;
        S.Landing=V.Height;
        S.Motion.Z=FMath::Max(-754.,S.Motion.Z);
        if(!S.Id) Ship.Orient=false;
        OpenChute(S);
    }
    if(!Force)
    {
        Cue(EBeat::Door,Exit,X,S.Id,V.Kind());
        float Velocity=V.Velocity.Size();
        if(!Bail && Velocity>1440 && !S.Water) Wound(S,-1,(Velocity-1440)*.05f,EDeath::Fall,V.Pos);
    }
    return true;
}
