#pragma once
#include "CoreMinimal.h"
#include "../../Art/People/ManPose.inl"
#include "../../Art/Arms/ArmPose.inl"
#include "../../Art/Arms/Fittings.inl"
#include "../../Art/Arms/ArmNight.inl"
#include "../../Art/Arms/ArmMotion.inl"
#include "../../Art/Arms/GearPose.inl"
#include "../../Art/Arms/FireSupport.inl"
#include "../../Art/Motor/MotorPose.inl"
#include "../../Art/Motor/Airlift.inl"
#include "../../Art/Motor/Tactical.inl"

class UPointLightComponent;
class UStaticMeshComponent;
class USceneComponent;
class UMaterialInterface;

namespace BW
{
inline float Sat(float V){return FMath::Clamp(V,0.f,1.f);}
inline float Ease(float V){V=Sat(V);return V*V*(3.f-2.f*V);}
inline float Ramp(float A,float B,float V){return Ease((V-A)/(B-A));}
inline float EaseOut(float V){return 1.f-FMath::Square(1.f-Sat(V));}
inline float Approach(float Current,float Target,float Rate,float Dt){return FMath::Lerp(Current,Target,1.f-FMath::Exp(-Rate*Dt));}
inline float Dec(float Current,float Dt){return FMath::Max(0.f,Current-Dt);}
inline FVector Right(const FVector& V){return FVector(-V.Y,V.X,0);}
inline FVector East(float Yaw){return FRotator(0,Yaw,0).Vector();}
inline FVector Up(float H){return FVector(0,0,H);}
inline float Angle(float A,float B){return FRotator::NormalizeAxis(B-A);}
inline float Turn(float A,float B,float Limit){return A+FMath::Clamp(Angle(A,B),-Limit,Limit);}
}

// Compact identifiers shared by the animation rigs, inventory, simulation and telemetry.
namespace BWGun
{
    enum : int32
    {
        Carbine, DMR, SMG, Sidearm, Launcher, LMG, Shotgun, Bolt,
        HandheldCount, MG=HandheldCount, Cannon, Pod, Coax, Frag, Tank, Count
    };
    constexpr int32 AmmoCount=6;
    inline bool Scoped(int K){return K==DMR || K==Launcher || K==Bolt;}
    inline bool Telescopic(int K){return K==DMR || K==Bolt;}
    inline float EyeRelief(int K){return K==Bolt?.728f:K==DMR?.792f:.854f;}
    inline bool SelectFire(int K){return K==Carbine || K==SMG || K==LMG;}
    inline bool Shell(int K){return K==Cannon || K==Tank;}
    inline bool Rocket(int K){return K==Launcher || K==Pod;}
    inline bool Heavy(int K){return Shell(K) || Rocket(K);}
}

enum class EDescent : uint8 { Cabin, Free, Chute, Ground };
enum class EManipulation : uint8 { None, Switch, Reload, Heal, Plate, Throw, Revive, Melee, Inspect, Vault, Radio, Fitting, Pack };
enum class EDeath : uint8 { Round, Head, Grenade, Cannon, Rocket, Blast, Melee, RunOver, Fall, Zone, Crash };
enum class EBotOrder : uint8 { Insert, Search, Collect, Move, Hunt, Engage, Flank, Shelter, Evade, Board, Pilot, Defend, Down };
enum class EItem : uint8 { Crate, Weapon, Ammo, Grenade, Med, Plate, Radio, Trauma, Glasses, Rucksack, Pallet };
enum class EEnding : uint8 { Fighting, Win, Out, Observe };
enum class EPanel : uint8 { Play, Map, Inventory, Pause, Settings, Guide };

struct FActions
{
    float Along=0,Across=0,Lean=0,Raise=0;
    float Turn=0,Tilt=0;
    bool Jump=false,Use=false,Switch=false,Reload=false,Sprint=false,Crouch=false,Toss=false,Prone=false;
    bool Fire=false,Trigger=false,Alt=false,Aim=false,Brake=false,Cut=false,Apply=false,Heal=false,HoldFrag=false;
    bool Inspect=false,Bash=false,Auto=false,Camera=false,Radio=false,Glasses=false,NV=false,Steady=false,Pan=false;
    bool Fit=false,Lamp=false,Smoke=false,HoldSmoke=false,Charge=false;
    int32 Slot=-1;
    void Consume();
};
struct FMagazine
{
    int32 Key=-1;
    int32 Rounds=0;
    bool Single=false,Illuminated=false,Zoomed=false;
    int32 Parts=0;
    float Flip=0;
    bool Quiet() const { return (Parts&BWFit::Suppressor)!=0; }
    bool Telescopic() const { return BWGun::Telescopic(Key) || Flip>.88f; }
    bool Valid() const { return Key>=0; }
    void Issue(int32 WeaponKey,int32 Count=-1)
    {
        Key=WeaponKey; Parts=0; Illuminated=Zoomed=false; Flip=0;
        Rounds=Count>=0?Count:ArmSpec(Key).Capacity;
        Single=!BWGun::SelectFire(Key);
    }
};
struct FPockets
{
    FMagazine Slots[2];
    int32 Current=1;
    int32 Ammo[BWGun::AmmoCount]={28};
    int32 Kits=1, Armor=0, Frags=0, Radio=0, Smokes=1, Charges=0;
    int32 Loose=0,Spare=0; // one bit per fitting, up to two spares of each
    void Stash(int32 Mask) { Spare|=Loose&Mask; Loose|=Mask; }
    int32 NextPart(int32 Wanted=7) const
    {
        const int32 Valid=Loose & BWFit::Compatible(Key()) & ~Hand().Parts & Wanted;
        return Valid & -Valid;
    }
    void Fit(int32 Part)
    {
        auto& Held=Hand();
        if(Part<0)
        {
            Stash(-Part);
            Held.Parts&=~(-Part);
            if(-Part==BWFit::Light) Held.Illuminated=false;
            if(-Part==BWFit::Magnifier) { Held.Flip=0;Held.Zoomed=false; }
        }
        else
        {
            if(Spare&Part) Spare&=~Part; else Loose&=~Part;
            Held.Parts|=Part;
        }
    }
    bool Revive=false, Glasses=false, Tern=false;
    FMagazine& Hand(){ return Slots[Current]; }
    const FMagazine& Hand() const { return Slots[Current]; }
    int32 Key() const { return Hand().Key; }
    FPockets() { Slots[1].Issue(3); }
};
struct FHandlingState
{
    EManipulation Action=EManipulation::None;
    float Elapsed=0,Duration=1,ThrowHold=0;
    float Delay=0,Spread=0,LastShot=20,Bloom=0,Shoulder=0,Raise=0,Buffered=0;
    int32 Target=-1,Consecutive=0;
    bool Done=false,PendingReload=false,Roll=false,Contact=false;
    bool Free() const {return Action==EManipulation::None;}
    float Phase() const {return FMath::Clamp(Elapsed/Duration,0.f,1.f);}
    void Start(EManipulation Mode,float Length,int32 Next=-1)
    {
        Action=Mode; Elapsed=0; ThrowHold=0; Duration=Length; Done=false; Target=Next;
    }
    void Reset() { Start(EManipulation::None,1); }
};

struct FArmature
{
    USceneComponent* Root=nullptr;
    UStaticMeshComponent* Seg[ManParts]={};
    UStaticMeshComponent* Goggles[2]={};
    UStaticMeshComponent* Weapon=nullptr;
    UStaticMeshComponent* Parts[BWFit::Count]={};
    UStaticMeshComponent* Chute=nullptr;
    UStaticMeshComponent* Impostor=nullptr;
    UStaticMeshComponent* Thrown=nullptr;
    int32 LOD=-1, Mesh=-1, Kind=-1, Style=-1;
    float NextFrame=0,Updated=-10;
    FVector Head=FVector::ZeroVector,Chest=FVector::ZeroVector,Hips=FVector::ZeroVector;
    bool Visible=false, Canopy=false;
    int32 Perspective=-1;
};
struct FBrain
{
    EBotOrder Job=EBotOrder::Insert;
    float Nerve=.5,Skill=.5,Range=0,Decision=0,Perception=0,React=0,Lock=0;
    float Burst=0,Rest=0,Prone=0,TryLow=0,Evade=0,Check=0,Strafe=0,Side=1,Aggro=0;
    float AlertUntil=0,LastContact=-50,LastPath=-50,MoveUntil=0,Stuck=0,LastNoise=-50,IgnoreLoot=-50;
    int32 Enemy=-1,Source=-1,Supply=-1,Motor=-1,Node=0;
    bool Sees=false,Shot=false;
    FVector Goal=FVector::ZeroVector,Target=FVector::ZeroVector,LastKnown=FVector::ZeroVector;
    FVector Noise=FVector::ZeroVector,LastPos=FVector::ZeroVector,MoveTo=FVector::ZeroVector;
    TArray<FVector> Path,Route;
    int32 RouteNode=0,Rejected=-1,Retries=0,MissCount=0,Favorite=0;
    float Replan=0,FlankUntil=0,EvadeUntil=0,MoveCheck=0,HealAt=0,WantLoot=0,ShootAt=0;
    float Think=0,FireTill=0,Calm=0,LastChange=0,LastBurst=0,NextThrow=0,ModeUntil=0;
    float BiasPitch=0,BiasYaw=0,Confidence=0,Hold=0,NextLook=0,NextStep=0,LastSignal=0;
    float Delay=0,Focus=0,GoalRad=98,NextSlide=0,LastPeek=0,RepathAt=0,StrafeUntil=0;
    FVector LastGoal=FVector::ZeroVector,LastRoute=FVector::ZeroVector,Cover=FVector::ZeroVector;
    FVector AimPoint=FVector::ZeroVector,StrafeTo=FVector::ZeroVector,SeenVelocity=FVector::ZeroVector;
    FVector Walk=FVector::ZeroVector,LookAt=FVector::ZeroVector;
    bool TakingCover=false,Mature=false,Sprint=false,Travel=false,Raiding=false;
    float Walked=0,Still=0,LongestStop=0,Arrived=0,DangerTime=0;
    float NoProgress=0,DetourUntil=0,LastSwim=-100;
    FVector Origin=FVector::ZeroVector,Alternate=FVector::ZeroVector;
    FVector Beach=FVector::ZeroVector,Stranded=FVector::ZeroVector;
    FVector ClimbPoint=FVector::ZeroVector;
    int32 ClimbGoal=-1;
    FRotator ThrowAngle=FRotator::ZeroRotator;
    bool ThrowShort=false;
    int32 Plans=0,Stalls=0,Breaches=0,Used=0,Escapes=0,Flanks=0,Med=0;
};
struct FClimbing
{
    int32 Id=-1;
    float Grip=0, Rise=0, Speed=0, Dismount=0, Automatic=0, Released=-50, Foot=0;
    FVector Origin=FVector::ZeroVector;
    bool Mounted=false;
};
// Shared by line of sight, the view and the two character rigs. Slide is a
// normalized animation clock. Prone is the eased weight of the stance.
struct FPosture
{
    bool Flat=false;
    float Blend=0,Prone=0,Crawl=0,Stride=0;
    float Slide=0,Skid=0,LastSlide=-10,EntrySpeed=0;
    float Reach=0,Rise=0,Pitch=0,Wall=0;
    FVector Momentum=FVector::ZeroVector;
};
struct FTrooper
{
    FPosture Posture;
    FClimbing Climb;
    bool Vision=false;
    float Visor=0;
    bool FlippingVisor() const { return Visor>0 && Visor<1; }
    float LastRecon=-100;
    int32 Id=0,Skin=0,Vehicle=-1,KillCount=0,Place=0,Slayer=-1;
    FString Tag;
    float HP=100,Shield=0,DamageGiven=0;
    int32 Hits=0,Shots=0,Headshots=0,Crates=0;
    EDeath Cause=EDeath::Round;
    bool Dead=false, Downed=false, Spectator=false;
    float Died=0,SpawnShield=0,UntilRevive=0,LastWound=-100,LastThreat=-100;
    int32 Aggressor=-1;
    FVector Feet=FVector::ZeroVector,Motion=FVector::ZeroVector,TouchPoint=FVector::ZeroVector;
    FRotator Facing=FRotator::ZeroRotator;
    EDescent Drop=EDescent::Cabin;
    float DropAt=0,AirTime=0,Deployment=0,OpenAt=9800,Landing=0;
    FVector LandingZone=FVector::ZeroVector;
    float Crouch=0,Run=0,Step=0,Lean=0,Speed=0,VerticalBob=0,FootClock=0,JumpBuffer=0;
    float LastGround=0,LastJump=-10,LastFoot=0,Swimming=0,Recover=0,Track=0;
    float VaultHeight=0,Stun=0,Suppress=0;
    FVector VaultFrom=FVector::ZeroVector,VaultTo=FVector::ZeroVector;
    bool Grounded=false,Duck=false,Water=false,AutoRig=false;
    int32 Standing=-1;
    FPockets Bag;
    FHandlingState Handling;
    FActions Input;
    FArmature Visual;
    FBrain Brain;
    bool Ready() const { return Drop==EDescent::Ground && !Dead && !Downed && Vehicle<0 && !Water && Climb.Id<0; }
    bool Flying() const {return Drop==EDescent::Free || Drop==EDescent::Chute;}
    float Stature() const
    {
        const auto& P=Posture;
        return FMath::Lerp(FMath::Lerp(178.f-60.f*Crouch,104.f,P.Skid),69.f+FMath::Max(0.f,P.Rise),P.Prone);
    }
    float Height() const
    {
        if(Downed || Water) return Downed?61.f:133.f;
        const auto& P=Posture;
        return FMath::Lerp(FMath::Lerp(163.f-58.f*Crouch,86.f,P.Skid),47.f,P.Prone)+P.Rise;
    }
    FVector Eye() const
    {
        const FVector X=BW::East(Facing.Yaw);
        return Feet+BW::Up(Height())+BW::Right(X)*(Lean*28.f)+X*Posture.Reach;
    }
    FVector Center() const
    {
        if(Downed) return Feet+BW::Up(38);
        const auto& P=Posture;
        const float HeightAtTorso=FMath::Lerp(101.f-31.f*Crouch-11.f*P.Skid,33.f,P.Prone)+P.Rise*.47f;
        FVector P0=Feet+BW::Up(HeightAtTorso);
        return P.Prone>0?P0+BW::East(Facing.Yaw)*(P.Reach-33.f*P.Prone):P0;
    }
};

struct FTransport
{
    FTransform Pose=FTransform::Identity;
    FVector CabinPos{196,-12,164}, ExitFrom=FVector::ZeroVector;
    FRotator ExitAngle=FRotator::ZeroRotator;
    UStaticMeshComponent* Hold=nullptr;
    UStaticMeshComponent* Airframe=nullptr;
    UStaticMeshComponent* Bay[BWAirlift::Parts]={};
    UStaticMeshComponent* Hawks[2]={};
    FTransform Escort[2]={FTransform::Identity,FTransform::Identity};
    float Open=0;
    bool Lamp=false,HawkLow[2]{};
    TArray<UPointLightComponent*> Strips;
    FArmature Soldiers[12];
    float Course=0,Speed=6300,Altitude=52800,Clear=5.8f,Limit=36.4f;
    float ExitTime=-1,ExitLength=0,Shake=0;
    int32 Aboard=0;
    bool Green=false,Visible=true,Far=false,Orient=true;
    FVector Origin=FVector::ZeroVector,Heading=FVector::ForwardVector;
    FVector At(float T) const {return Origin+Heading*(Speed*T);}
};
struct FFleetRound
{
    FVector Start, End;
    float LeftGun=0,Contact=0,Loft=0,Strength=1;
    bool Patrol=false,Whistle=false;
    FVector At(float T) const
    {
        double U=BW::Sat((T-LeftGun)/(Contact-LeftGun));
        return FMath::Lerp(Start,End,U)+BW::Up(Loft*4*U*(1-U));
    }
};
struct FStrikeZone
{
    FVector Center=FVector::ZeroVector,Next=FVector::ZeroVector,Start=FVector::ZeroVector;
    float Radius=118500,NextRadius=79500,From=118500,HoldUntil=65,End=124,Tick=0;
    FVector Final=FVector::ZeroVector;
    int32 Phase=0;
    float Pulse=-20,NextShell=71,WarnAt=0,LastEdge=0,Damage=0;
    bool Closing=false,Last=false,Notified=false;
    FRandomStream Gunners;
    int32 Salvo=0,ShoreHits=0,Launches=0;
    FVector Line=FVector::ZeroVector,Spacing=FVector::ZeroVector;
    TArray<FFleetRound> Incoming;
};
struct FPlayerView
{
    float Landing=0,Lift=0,Slide=0,Align=0,Pitch=0,Yaw=0,Roll=0;
    float Recoil=0,RecoilVel=0,Kick=0,KickVel=0;
    float SwayX=0,SwayY=0,Breath=1,Lean=0,Tilt=0,Turn=0;
    float Effort=0,Anchored=0,BreathPhase=0,Power=1;
    bool LowPower[2]={},Holding=false,Spent=false;
    float Wound=0,Fear=0,Shake=0,ShakePower=0,Black=0,Fade=0;
    float Hit=0,HitKill=0,HitHead=0,VehicleHit=0,LastBearing=0;
    float Looted=0,Damage=0,Scope=0,Dust=0,OnScreen=0,Glass=0;
    bool ToggledAim=false,ToggledDuck=false,ToggledSprint=false,TriggerReset=false,ToggledProne=false;
    float DuckStart=-10;
    float Intensifier=0, Adapt=0,ExposureAt=0,ExposureTarget=0;
    FRotator Current=FRotator::ZeroRotator;
    FVector Position=FVector::ZeroVector;
};
struct FUserSettings
{
    float Sensitivity=.105f,FieldOfView=91.f,Volume=.82f;
    bool Invert=false,ToggleADS=false,SprintToggle=false,ShowHints=true,ShowFPS=false;
    int32 Quality=1;
};

enum class EBeat : uint8
{
    Shot, Flyby, Metal, Impact, Explosion, Debris, Collapse, Splash, Trail, Casing, Hit, Death, Hurt,
    Step, Land, Switch, Reload, Med, Plate, Throw, Pin, Dry, Pickup, Supply, Chute, Jump, Green,
    Engine, Select, Start, Warning, Won, Lost, Scan, Ping, Bounce, Glass, Drone, Ramp, Jet, Crash, Board, Door, Belt, VehicleHit, Broadside, Airdrop, Focus, Scatter, Undercarriage, Tool, Bridge, Utility
};
struct FImpulse
{
    EBeat Kind=EBeat::Impact;
    FVector Pos=FVector::ZeroVector, Normal=FVector::UpVector;
    int32 Who=-1,Type=0;
    float Strength=1;
    int32 Surface=-1;
};
