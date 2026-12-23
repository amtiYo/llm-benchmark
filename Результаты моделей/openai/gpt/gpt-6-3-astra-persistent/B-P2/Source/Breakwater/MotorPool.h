#pragma once
#include "Contest.h"
#include "../../Art/Motor/Wreckage.inl"
#include "../../Art/Motor/TankPose.inl"
#include "../../Art/Motor/Aviation.inl"
#include "../../Art/Motor/Interceptor.inl"
#include "../../Art/Motor/Quad.inl"
#include "../../Art/Motor/QuadRider.inl"

constexpr int32 MotorTank=MotorKinds;
constexpr int32 MotorWing=MotorTank+1;
constexpr int32 MotorJet=MotorWing+1;
constexpr int32 MotorQuad=MotorJet+1;
constexpr int32 FleetKinds=MotorQuad+1;
inline const FMotorSpec& FleetSpec(int32 Kind)
{
    if(Kind==MotorQuad) return BWQuad::Spec();
    if(Kind==MotorJet) return BWInterceptor::Spec();
    if(Kind==MotorWing) return BWAviation::Spec();
    if(Kind==MotorTank) return BWTank::Spec();
    return MotorSpec(Kind);
}
inline const BWWreck::FSpec& FleetWreck(int32 Kind)
{
    if(Kind==MotorQuad) return BWQuad::Wreck();
    if(Kind==MotorJet) return BWInterceptor::Wreck();
    if(Kind==MotorWing) return BWAviation::Wreck();
    if(Kind==MotorTank) return BWTank::Wreck();
    return BWWreck::Spec(Kind);
}
inline const TCHAR* FleetAtlas(int32 Kind)
{
    if(Kind==MotorQuad) return BWQuad::Atlas;
    if(Kind==MotorJet) return BWInterceptor::Atlas;
    if(Kind==MotorWing) return BWAviation::Atlas;
    if(Kind==MotorTank) return BWTank::Atlas;
    return TEXT("Mot");
}
inline FMotorPose FleetPose(const FMotorState& State,bool Damaged=false)
{
    if(State.Kind==MotorQuad) return BWQuad::Pose(State,{},Damaged);
    if(State.Kind==MotorJet) return BWInterceptor::Pose(State,Damaged);
    if(State.Kind==MotorWing) return BWAviation::Pose(State,1,0,0,Damaged);
    if(State.Kind==MotorTank) return BWTank::Pose(State,Damaged);
    return MotorPose(State);
}

struct FDriveProfile
{
    const TCHAR* Name;
    const TCHAR* Role;
    int32 Main,Second;
    float Integrity;
    float Resist;      // damage multiplier from a light bullet
    float Max,Reverse,Power,Brakes;
    float Length,Width;  // half extents for movement
    float Weight;
};
inline const FDriveProfile& DriveFor(int32 Kind)
{
    static const FDriveProfile Profiles[]={
        {TEXT("LANCER 8×8"), TEXT("INFANTRY FIGHTING VEHICLE"),BWGun::Cannon,BWGun::Coax,875,.088f,1980,780,536,1340,373,148,5.6},
        {TEXT("R-14"),TEXT("PATROL BOAT"),BWGun::MG,-1,415,.58f,2700,698,779,840,427,149,1.37},
        {TEXT("A-38 SHRIKE"),TEXT("ATTACK HELICOPTER"),BWGun::MG,BWGun::Pod,508,.52f,4320,1370,980,810,392,121,2.1},
        {TEXT("JACKAL"),TEXT("RECON VEHICLE"),BWGun::MG,-1,483,.56f,2910,749,899,1680,233,108,1},
        {TEXT("CAIRN 74"),TEXT("MAIN BATTLE TANK"),BWGun::Tank,BWGun::Coax,1280,.024f,1670,660,411,1167,381,179,11.4},
        {TEXT("SKUA T.9"),TEXT("STRIKE AIRCRAFT"),BWGun::MG,BWGun::Pod,594,.426f,11760,0,523,702,493,91,2.4},
        {TEXT("LUCERNA 13"),TEXT("ARMORED INTERCEPTOR"),BWGun::Cannon,BWGun::Coax,848,.164f,2420,718,598,855,643,198,5.9},
        {TEXT("TRAMONTANA Q7"),TEXT("ALL-TERRAIN QUAD"),-1,-1,261,.78f,3150,891,1067,1720,112,65,.51}
    };
    static_assert(UE_ARRAY_COUNT(Profiles)==FleetKinds);
    return Profiles[FMath::Clamp(Kind,0,FleetKinds-1)];
}

struct FAmmoBelt
{
    int32 Kind=-1,Loaded=0,Spare=0,Capacity=0;
    float Refit=0,Duration=1;
    void Issue(int32 Type,int32 Count,int32 Reserve,float Swap)
    {
        Kind=Type;
        Loaded=Capacity=Count;
        Spare=Reserve;
        Duration=Swap;
    }
    void Load() { if(Refit<=0 && Loaded<Capacity && Spare>0) Refit=Duration; }
    void Step(float Dt)
    {
        if(Refit<=0) return;
        Refit=BW::Dec(Refit,Dt);
        if(Refit<=0)
        {
            int32 Amount=FMath::Min(Capacity-Loaded,Spare);
            Loaded+=Amount;
            Spare-=Amount;
        }
    }
};

struct FMotorRender
{
    USceneComponent* Parent=nullptr;
    UStaticMeshComponent* Seg[MotorParts]={};
    UStaticMeshComponent* Disc=nullptr;
    float At=0;
    int32 Count=0;
    bool Low=false,Visible=false,Interior=false,Burnt=false,Roof=false,Damaged=false,Turning=false;
};

// The transform is shared by the rendered cockpit, fire control, impacts and
// occupants. Wheels and rotors use integrated travel, irrespective of frame rate.
struct FDriveBrain
{
    FVector Goal=FVector::ZeroVector,Previous=FVector::ZeroVector;
    float NextSteer=0,Heading=0,TargetSpeed=0,Clearance=0;
    float Check=0,Reverse=0,ReverseTurn=0,LastDrive=0,Height=0,Duration=0;
    float Wheel=0,RearLimit=0,Recovery=0,Reconsider=0,LastPivot=0;
    int32 Direction=1;
    float Odometer=0,ReverseSeconds=0,IdleSeconds=0,TurretSeconds=0,EngagedSeconds=0,OnRoad=0;
    int32 Blocked=0,BlockTries=0,FirstShot=0;
    FVector Departure=FVector::ZeroVector;
    bool Halt=false;
};
struct FWingRig
{
    // Commands are a desired flight path, independent of engine thrust
    // and angle of attack. Angles in degrees, speeds in cm/s.
    float Course=0,Nose=0,Bank=0,Rudder=0,Path=0,Incidence=0;
    float Output=0,Gear=1,Flaps=.68f,TireSpeed=0,Drag=0,Stall=0,GForce=1;
    float TrimYaw=0,TrimPitch=0,ScanYaw=0,ScanPitch=0;
    float GearAt=-100,SinceLift=-100,Touch=-100,Opening=0,HandOff=0,Brace=0;
    bool SetDown=true,AutoGear=true,Return=false,DeadStick=false,HasFlown=false;
    // Pilot intents are latched at a slower cadence than the flight model.
    float SweepAt=0,PullUp=-1,AudioAt=-1;
    float Pass=0,NextRun=0,FollowUntil=0,Extension=0;
    FVector Intercept=FVector::ZeroVector,Outbound=FVector::ZeroVector;
    int32 Mark=-1,Sorties=0;
};
struct FFieldVehicle
{
    int32 Id=-1,Site=-1,Driver=-1,LastDriver=-1,Weapon=0;
    FMotorState State;
    FMotorRender Visual;
    FDriveBrain Pilot;
    FWingRig WingState;
    BWQuad::FRide Ride;
    FAmmoBelt Belts[2];
    FVector Pos=FVector::ZeroVector,Velocity=FVector::ZeroVector;
    FRotator Rotation=FRotator::ZeroRotator;
    FVector Isolated=FVector::ZeroVector; // body vibration in vehicle coordinates
    float Hull=0,Engine=0,AC=0,Speed=0,Lateral=0,Steering=0,Throttle=0,Vertical=0;
    float PitchRate=0,BankRate=0,YawRate=0,Bob=0,SpeedUp=0,Zoom=0,Wait=0,Traverse=0;
    float LastShot=-25,LastCrash=-20,LastAlarm=-25,LastHurt=-20,LastLook=-20;
    float LastUsed=-500,LostAt=-500,Climb=0,Height=0,Slip=0,Wake=0,ReportAt=0;
    float TrackFault=0,FaultSide=0;
    float Ground=0,Impact=0,Scald=0,Leash=0,TriggerUntil=0,NextStep=0;
    bool Grounded=true,Wreck=false,Sleep=true,Chase=false,Sinking=false;
    bool Tipped=false,RemoteSight=false;
    float SeatAt=-100;
    int32 Kills=0,Shots=0;
    int32 Kind() const { return State.Kind; }
    const FDriveProfile& Data() const {return DriveFor(State.Kind);}
    FAmmoBelt& Belt(){ return Belts[Weapon]; }
    const FAmmoBelt& Belt() const { return Belts[Weapon]; }
    bool Wing() const {return Kind()==MotorWing;}
    bool Flying() const {return Kind()==MotorHeli || Wing();}
    bool Jet() const {return Kind()==MotorJet;}
    bool Boat() const {return Kind()==MotorBoat || Jet();}
    bool Tank() const {return Kind()==MotorTank;}
    bool Armored() const {return Kind()==MotorAPC || Tank();}
    bool Quad() const {return Kind()==MotorQuad;}
    bool Wheeled() const {return Armored() || Quad() || Kind()==MotorJeep;}
    bool CanFire() const {return !Quad() && (Kind()!=MotorJeep || State.Gunner);}
    bool Exposed() const {return Quad() || Kind()==MotorBoat || (Kind()==MotorJeep && State.Gunner);}
    bool Active() const {return Driver>=0;}
    bool Vacant() const {return !Active() && !Wreck && !Sinking;}
    FTransform Pose() const {return FTransform(Rotation,Pos);}
    FVector World(FVector Local) const {return Pos+Rotation.RotateVector(Local);}
    FVector Local(FVector P) const {return Rotation.UnrotateVector(P-Pos);}
    FVector Axis() const {return BW::East(Rotation.Yaw);}
    FVector Center() const {return World(FVector(0,0,Flying()?152:(Quad()?66:Jet()?135:Boat()?64:122)));}
    FVector Sight() const {return Quad()?World(BWQuad::Seat(State,Ride).Eye):Jet()?World(BWInterceptor::Eye()):Wing()?World(BWAviation::Eye()):World(FVector(Flying()?310:0,0,Flying()?193:(Boat()?150:178)));}
    FVector Forward() const {return Rotation.RotateVector(FRotator(State.Pitch,State.Yaw,0).Vector());}
    float Condition() const {return FMath::Max(0.f,Hull/Data().Integrity);}
    float Distance(FVector P,FVector* Closest=nullptr) const;
    bool HitTest(FVector A,FVector D,float Radius,double& Time,FVector& N) const;
    // Push a vertical pedestrian capsule out of the side of the hull.
    bool Deflect(FVector& P,float Radius,float Height,FVector& Push) const;
};

struct FMotorPool
{
    TArray<FFieldVehicle> List;
    int32 Focus=-1;
    int32 Rides[FleetKinds]={},Lost[FleetKinds]={};
    float Blocked=-4;
    FVector Cursor=FVector::ZeroVector;
    bool Valid(int32 Id) const { return List.IsValidIndex(Id); }
    FFieldVehicle& operator[](int32 Id){return List[Id];}
    const FFieldVehicle& operator[](int32 Id) const {return List[Id];}
};
