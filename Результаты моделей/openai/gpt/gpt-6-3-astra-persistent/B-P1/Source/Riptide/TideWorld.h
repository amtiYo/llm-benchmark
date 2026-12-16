#pragma once
#include "CoreMinimal.h"
#include "TideMode.h"
#include "ProceduralMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

class UExponentialHeightFogComponent;
class UDirectionalLightComponent;
class USkyLightComponent;
class UPointLightComponent;
class USoundWave;
class UAudioComponent;

namespace Tide
{
using V=FVector;
using V2=FVector2D;
using R=FRotator;
using C=FLinearColor;
using T=FTransform;
using MID=UMaterialInstanceDynamic;
using ISM=UInstancedStaticMeshComponent;
using PMC=UProceduralMeshComponent;
inline double Sat(double X) {return FMath::Clamp(X,0.,1.);}
inline double Smooth(double X){X=Sat(X);return X*X*(3.-2.*X);}
inline double Step(double A,double B,double X){return Smooth((X-A)/(B-A));}
inline double Mix(double A,double B,double X){return A+(B-A)*X;}
inline double Damp(double A,double B,double Rate,double Dt){return Mix(B,A,FMath::Exp(-Rate*Dt));}
inline V Flat(V A){A.Z=0;return A;}
inline V Dir(double Angle){double A=Angle*UE_DOUBLE_PI/180.;return V(FMath::Cos(A),FMath::Sin(A),0);}
inline V Side(V D){return V(-D.Y,D.X,0);}
inline V Rot(V P,V D){return V(P.X*D.X-P.Y*D.Y,P.Y*D.X+P.X*D.Y,P.Z);}
inline V Local(V P,V D){return V(P.X*D.X+P.Y*D.Y,P.Y*D.X-P.X*D.Y,P.Z);}
inline V Z(double Height){return V(0.,0.,Height);}
inline double AngleTo(V D){return FMath::Atan2(D.Y,D.X)*180./UE_DOUBLE_PI;}
inline T Cm(T Pose){Pose.ScaleTranslation(100.);return Pose;}
inline C RGB(uint32 A,double Alpha=1) {C K=C::FromSRGBColor(FColor(A>>16,(A>>8)&255,A&255));K.A=Alpha;return K;}
inline uint32 NoiseBits(uint32 X){X^=X>>16;X*=0x7feb352du;X^=X>>15;X*=0x846ca68bu;return X^(X>>16);}
inline double Hash(uint32 X){return double(NoiseBits(X)&0x00ffffff)/0x1000000;}
constexpr double SeaExtent=1152.;
constexpr int32 Cells=1024, Stride=Cells+1, TileRes=64, Tiles=Cells/TileRes;
constexpr double Cell=SeaExtent*2/Cells;
constexpr double TileWidth=Cell*TileRes;
constexpr int32 Buckets=96;
constexpr double Bucket=SeaExtent*2/Buckets;
constexpr int32 Pilots=36;

struct FMesh
{
    TArray<V> P,N;
    TArray<int32> I;
    TArray<V2> UV,A,B;
    TArray<FColor> Colors;
    TArray<FProcMeshTangent> Tangents;
    void Reserve(int32 Num);
    int32 Add(V Pos,V Normal,V2 Tex=V2::ZeroVector,C Tint=C::White,V2 First=V2::ZeroVector,V2 Second=V2::ZeroVector);
    void Face(int32 A0,int32 B0,int32 C0){I.Add(A0);I.Add(C0);I.Add(B0);}
    void Quad(int32 A0,int32 B0,int32 C0,int32 D0){Face(A0,B0,C0);Face(A0,C0,D0);}
    void Submit(PMC* Out);
};

struct FGround
{
    float H=-55, Rock=0, Sand=0, Soil=0, Road=0, Forest=0, Pad=0, Variation=.75;
    float Burn=0, Shadow=0;
    int32 Detail=-1;
};
struct FRelief
{
    static constexpr int Count=4;
    float H[(Count+1)*(Count+1)]={};
};
struct FTile
{
    PMC* Geo=nullptr;
    int32 Level=-1;
    bool Dirty=false;
    float High=-1.e6f;
};
struct FSite
{
    FString Name,Category;
    int32 Type=0;
    V Pos=V::ZeroVector, Axis=V::ForwardVector;
    double Size=70,Direction=0;
    bool Port=false;
    TArray<V> Entries;
};
struct FRoad
{
    TArray<V> Points;
    double Width=5;
};
struct FCrossing { V Center,Axis; int32 Count; TArray<int32> Sections; int32 Join[2]={-1,-1}; };
struct FLineSpan { int32 Start,End; T Pose; };
struct FStaircase
{
    struct FLanding {V P; int32 Part;};
    V Base,Axis;
    double X=0.,Y=0.;
    TArray<FLanding,TInlineAllocator<10>> Landings;
};
struct FLadder { V Water,Deck; int32 Part; };
struct FRookery { V Center,Flight; double Start=-100.,Next=0.; int32 Size=0; bool Perched=false; };
struct FPrint
{
    FVector2f P,Ext,Axis;
    int32 Part=-1;
    float Value=0;
    uint8 Type=0;
    float Paved=1.f,Turn=0.f;
};
struct FWaterField
{
    // Bounded moving patch. A texture check is enough to disable all
    // presentation work in the gameplay-only simulation.
    struct FImpulse {V At;float Size,Speed,Froth;};
    TArray<FImpulse> Pending;
    TArray<float> Height,Speed,Froth,Buffer;
    UTexture2D *Depth=nullptr,*Motion=nullptr;
    V Corner=V(9000.,9000.,0.);
    double Last=-1.,Remaining=0.,Accum=0.;
    bool Uploaded=false;
};
struct FSpout
{
    bool Scheduled=false,Active=false;
    V At=V::ZeroVector,Shear=V::ZeroVector,Axis=V::ForwardVector;
    V Origin=V::ZeroVector;
    double Strength=.0,Clock=.0,Arrival=.0,Duration=.0,Run=.0;
    double Turn=.0,Haze=.0,Flash=.0;
    int32 Port=-1,FlashId=0,Broken=0;
    double BoltAt=.0,BreakAt=.0;
    bool WeatherCall=false,Scouring=false;
    V Point(double Fraction)const
    {
        return Origin+Axis*(Run*Fraction)+Side(Axis)*(Turn*FMath::Sin(2.*UE_DOUBLE_PI*Fraction)*4.*Fraction*(1.-Fraction));
    }
};
struct FScene
{
    FWaterField Water;
    UDirectionalLightComponent* Sun=nullptr;
    USkyLightComponent* Sky=nullptr;
    UExponentialHeightFogComponent* Fog=nullptr;
    PMC *SkyShell=nullptr,*Sea=nullptr,*Wall=nullptr,*Glints=nullptr,*Mist=nullptr,*Plume=nullptr,*Shadows=nullptr,*Lines=nullptr;
    PMC* Column=nullptr;
    MID* Gale=nullptr;
    MID *FullWater=nullptr,*CalmWater=nullptr;
    bool Refraction=true;
    MID *Heavens=nullptr,*Glass=nullptr,*Ocean=nullptr,*Ring=nullptr,*Land=nullptr,*Rim=nullptr;
    MID *Wind=nullptr,*Vapor=nullptr;
    UTexture2D* Density=nullptr;
    TArray<FPrint> Prints;
    TArray<TArray<int32>> Blocks;
    TSet<int32> Changed;
    V SunDirection=V::UpVector,Vent=V::ZeroVector;
    double Rain=0.,Squall=0.,LightSample=-1.,WaterSample=-1.;
    int32 Weather=0;
    TArray<UPointLightComponent*> Lamps;
    TArray<FTile> Tileset;
    bool Ready=false;
    V GrassOrigin=V(9000.,0.,0.);
    TMap<FName,UStaticMesh*> Models;
    TMap<FName,UMaterialInterface*> Surfaces;
    TMap<FName,ISM*> Permanent;
    TMap<FName,ISM*> Actors;
    TMap<FName,TArray<T>> Frames;
    TMap<FName,TArray<T>> InstanceData;
    TSet<FName> Missing;
    TArray<USceneComponent*> Components;
};
struct FSlot
{
    FName Key=NAME_None;
    int32 Index=-1;
};
struct FBoxShape
{
    V Center=V::ZeroVector, Ext=V::OneVector, Axis=V::ForwardVector;
    int32 Part=-1;
};
// Rigid, metre-space platform for the research catamaran. All attachment
// sockets and authored collision shapes remain in the ship frame.
struct FHelios
{
    int32 Site=-1,Body=-1,Kite=-1,Ray=-1,StairBase=-1;
    V Mid=V::ZeroVector,Course=V::ForwardVector;
    V At=V::ZeroVector,Axis=V::ForwardVector,Velocity=V::ZeroVector;
    double Length=0.,Turn=0.,Start=0.,Pace=0.,Distance=0.,MovedAt=0.;
    double Speed=0.,Bearing=0.,Swell=0.,Whistle=0.;
    TArray<FBoxShape> LocalBoxes;
    TArray<TArray<V>> Ramps,Passages;
    TArray<V> Lights,Foam,Wake,Entries;
    bool Valid()const{return Site>=0;}
    V World(V P)const{return At+Rot(P,Axis);}
    V OnBoard(V P)const{return Local(P-At,Axis);}
    static bool AboveDeck(V Relative)
    {
        if(Relative.Z<-.93||Relative.Z>29.||Relative.X>53.12||Relative.X< -51.5)return false;
        return FMath::Abs(Relative.Y)<(Relative.X< -26.?19.5:16.5);
    }
    V Along(double Travel,V& Heading)const
    {
        double A=(Travel-Length*.5)*Turn;
        double S=FMath::Sin(A),C=FMath::Cos(A);
        Heading=Rot(V(C,S,0.),Course);
        return Mid+Rot(V(S/Turn,(1.-C)/Turn,0.),Course);
    }
    double End()const{return Start+Length/Pace+5.4;}
    // Ease in and out with a continuous first derivative. Parametrise the
    // arc by distance so the same path can be predicted from the canopy.
    double TravelAt(double Clock)const
    {
        constexpr double Ease=5.4;
        double T0=Clock-Start,Left=End()-Clock;
        if(T0<=0.)return 0.;
        if(Left<=0.)return Length;
        if(T0<Ease)return Pace*T0*T0/(2.*Ease);
        if(Left<Ease)return Length-Pace*Left*Left/(2.*Ease);
        return Pace*(T0-Ease*.5);
    }
    V Lead(V Goal,double Ahead)const
    {
        if(!Valid()||V::DistSquared2D(At,Goal)>58.*58.)return Goal;
        V Offset=OnBoard(Goal);
        if(!AboveDeck(Offset))return Goal;
        V F;
        V Future=Along(TravelAt(MovedAt+Ahead),F);
        Future.Z=At.Z;
        return Future+Rot(Offset,F);
    }
};
enum class EPart : uint8 { Base, Wall, Roof, Prop, Tree, Rock, Cache, Wreck };
struct FPart
{
    int32 Structure=-1;
    EPart Kind=EPart::Prop;
    float HP=80;
    FSlot Slot;
    V Pos=V::ZeroVector;
    TArray<int32> Shapes;
    TArray<int32> ShadowTiles;
    TArray<int32> Dependents;
    bool Active=true;
};
struct FPanelSpec
{
    FName Mesh;
    V Socket=V::ZeroVector;
    double Radius=.5,Rest=.2;
};
struct FImpactSpec
{
    FString Shell;
    V Heat=V::ZeroVector;
    double Waterline=0.;
    TArray<FPanelSpec> Panels;
};
struct FWreckage
{
    FName Mesh;
    int32 Kind=-1,Support=-1;
    V P=V::ZeroVector,Velocity=V::ZeroVector;
    R Angle=R::ZeroRotator,Spin=R::ZeroRotator;
    double Age=0.,Elapsed=0.,Radius=.5,Rest=0.,HeatAt=.0,FloatTime=0.,Waterline=0.;
    bool Body=false,Grounded=false,Splash=false;
};

struct FCollapse
{
    FName Mesh;
    T Original;
    V Hinge,Pivot,Speed,At;
    double Length=1.,Age=0.,Angle=0.,Acceleration=18.,Strength=1.;
    bool Branch=false,Heavy=false,Wet=false,Landed=false;
};
struct FStructure
{
    V P=V::ZeroVector;
    double Heading=0;
    FString Name;
    TArray<int32> Parts;
    int32 Walls=0, Remaining=0;
    bool Ruined=false;
};
struct FBlock
{
    FName Model;
    EPart Kind=EPart::Prop;
    TArray<FBoxShape> Boxes;
};
struct FPrefab
{
    V Size=V::ZeroVector;
    TArray<FBlock> Models;
    TArray<V> Loot;
};
struct FTurbine { V P; R Rot; float Rate; };
struct FTrace
{
    double D=1.e6;
    int32 Shape=-1, Actor=-1, Hull=-1;
    V Point=V::ZeroVector, Normal=V::UpVector;
    bool Hit=false, Water=false;
};
struct FLook
{
    V P=V(-691,0,295);
    R Angles=R(-18,0,0);
    double Fov=95, Yaw=0, Pitch=0, Roll=0;
    double Aim=0,Run=0,Bob=0,Kick=0,Shake=0,SwayX=0,SwayY=0,Swap=0;
    double Hurt=0,HurtYaw=0,Hit=0,Break=0,Heal=0,Kill=0,Land=0,HitDmg=0;
    double Spray=0.;
    double Aspect=16./9.,Bloom=0,FloorOffset=0,PrevHeight=0,PrevYaw=0,PrevPitch=0,Travel=0;
    int32 LastEye=-1;
    bool Head=false;
    V Muzzle=V::ZeroVector;
};

enum class EState:uint8 { Flight, Dive, Chute, Ground, Driving, Out };
struct FGear
{
    int32 Id=-1, Level=0, Charges=0;
};
struct FInput
{
    double Forward=0,Right=0,MouseX=0,MouseY=0,Rise=0;
    bool Action=false,Jump=false,Fire=false,Fired=false,Aim=false,Run=false,Crouch=false,JumpHeld=false;
    bool Reload=false,Heal=false,Ability=false,Ping=false,View=false,Inspect=false;
    int32 Swap=-1;
};
struct FDriveNode
{
    V P=V::ZeroVector;
    TArray<int32,TInlineAllocator<4>> Links;
    // Endpoints share their geometry with complete spans. Keep a section
    // reference to invalidate the route on the very frame it falls.
    int32 Strip=-1,Bridge=-1,Obstacle=-1;
    int32 Previous=-1;
    double Cost=0.;
    bool Visited=false;
};
struct FDrivePath
{
    TArray<V> Points;
    TArray<double> Length;
    V Goal=V::ZeroVector;
    double Replan=.0,TestAt=.0;
    int32 Section=0;
    void Clear()
    {
        Points.Reset();Length.Reset();Section=0;
    }
    void Add(V P)
    {
        double Delta=Points.IsEmpty()?0.:V::Dist2D(P,Points.Last());
        if(!Points.IsEmpty()&&Delta<.27)return;
        Length.Add(Length.IsEmpty()?0.:Length.Last()+Delta);
        Points.Add(P);
    }
};
struct FObservatory
{
    int32 Radar=-1,Cups=-1,Shed=-1;
    V Panel=V::ZeroVector,Pad=V::ZeroVector,Sensor=V::ZeroVector;
    V Projected=V::ZeroVector;
    double NextRadius=.0,Yaw=.0,Ascent=0.,LastScan=-100.;
    bool Released=false,Disabled=false;
};
struct FMantle
{
    V Lip=V::ZeroVector,Axis=V::ForwardVector;
    V Left=V(.067,-.312,.0),Right=V(.088,.316,.0);
    double Start=-100.,Duration=0.,Rise=1.,Approach=.56,Depth=0.,Advance=.64,Drop=0.;
    double EntrySpeed=.0,RetryAt=-1.;
    int32 Shape=-1;
    bool RightKnee=false;
    bool Active()const{return Shape>=0;}
};
struct FPilot
{
    FString Name;
    EState State=EState::Flight;
    V P=V::ZeroVector, Velocity=V::ZeroVector, Wish=V::ZeroVector;
    double Yaw=0,Pitch=0,HP=100,Shield=0,Eye=1.61,StridePhase=0,Down=0;
    double Cool=0,Load=0,Med=0,Recharge=0,LastHit=-100,LastShot=-100,LastSound=-100;
    double SuitStride=0.,SuitReady=.0;
    double YawSpring=0,Recoil=0,SwapTimer=0,AirTime=0,HealFx=0,Foot=0;
    double Kick=0,Spring=0,Stamina=1,Slide=0,Chute=0,Join=0,Boost=0;
    double Launch=-10.,Lane=0.,Tip=0.;
    double GustAt=-100.,DeckUntil=-1.,RailAt=-100.;
    int32 Rail=-1,ForecastFor=-1;
    FMantle Mantle;
    double ImpactTime=-100.,LandingForce=0.,ReturnAt=-100.,LiftAt=-100.;
    int32 CabinSeat=-1;
    bool Standing=true,Wet=false,Sprinting=false,Submerging=false,Returning=false;
    double AirSupply=1.;
    double InspectStart=-100.,InspectCancel=-100.,InteractAt=-100.;
    V ReachItem=V::ZeroVector;
    int32 Ladder=-1;
    int32 Tram=-1,Origin=-1,WaitStop=-1,WantStop=-1;
    double TransitAfter=0.;
    double Climb=0.;
    V CatchPoint=V::ZeroVector;
    FGear Gear[2];
    double Damage=0,Travel=0;
    int32 Shots=0,Hits=0,Caches=0;
    int32 Slot=0,Kills=0,Medkits=1,Energy=120,Vehicle=-1,Rank=0,LostTo=-1,LastSource=-1;
    FGear& Held(){return Gear[Slot];}
    const FGear& Held()const{return Gear[Slot];}
    bool Alive()const{return State!=EState::Out;}
    V Eyes()const{return P+Z(Eye);}
    V AimVector()const{return R(Pitch,Yaw,0).Vector();}
    // Bot perception, memory and steering
    V Goal=V::ZeroVector,Known=V::ZeroVector,LastP=V::ZeroVector;
    TArray<V> Route;
    FDrivePath DrivePath;
    double DistanceOnRoad=0.;
    double Think=0,Retarget=0,React=0,Seen=-100,Accuracy=0,Decision=0,Stuck=0;
    double Strafe=1,StepAt=0,ExitAt=0,PathAt=0,Skill=.5,JumpAt=0;
    int32 Enemy=-1,Interest=-1,SeekVehicle=-1,Style=0;
    struct FBlocked {int32 Id=-1;double Until=-1.;};
    FBlocked Avoid[6];
    int32 Skip=0,Stair=-1,StairStep=0,StairEnd=0;
    double StairAt=0.,StairUntil=0.,EdgeAt=0.,EdgeUntil=0.,ProgressAt=0.;
    bool OnStair=false,Leaving=false,Vault=false;
    V Edge=V::ZeroVector,Progress=V::ZeroVector;
    bool Skipping(int32 Id,double Now)const
    {
        for(auto& K:Avoid)if(K.Id==Id&&K.Until>Now)return true;
        return false;
    }
    void Blocked(int32 Id,double Until){Avoid[Skip]={Id,Until};Skip=(Skip+1)%6;}
    int32 Crossing=-1,Boarding=-1,RampStep=0;
    double Replan=0,Sign=1,AccessUntil=0,SteerAt=0,Bearing=0;
    double LastHeard=-100.,TacticUntil=0.,LastSwitch=-5.;
    V Suspicion=V::ZeroVector;
    FInput Intent;
};
enum class EVehicle:uint8 { Rover, Boat, Jet, Bike, Ray };
struct FGondola
{
    T Mount=T::Identity,Body=T::Identity;
    V Velocity=V::ZeroVector;
    double Distance=0.,Speed=0.,Slope=0.,Open=0.,Pitch=0.,Roll=0.,Fraction=0.;
    int32 Passenger=-1,At=-1;
};
struct FCableWay
{
    V Pier[2],Axis=V::ForwardVector;
    FString Stop[2];
    int32 Part[2]={-1,-1};
    FGondola Car[2];
    PMC* Wires=nullptr;
    bool Working=true;
    double Length=0.,Sag=0.,Duration=0.,Offset=0.,Remaining=0.,Announced=-100.;
    static constexpr double Dwell=6.9;
    static constexpr double Accel=2.78;
    static constexpr double Cruise=36.;
    V Cable(double Along,int Lane)const;
    V Landing(int StopIndex,int SideSeat=0)const;
    void Advance(double Clock);
    double Cycle()const{return (Dwell+Duration)*2.;}
    int OpenCar(int StopIndex)const
    {
        for(int I=0;I<2;++I)if(Car[I].At==StopIndex&&Car[I].Open>.58)return I;
        return -1;
    }
};

struct FVehicle
{
    EVehicle Kind=EVehicle::Rover;
    V P=V::ZeroVector,Vel=V::ZeroVector;
    double Yaw=0,Pitch=0,Roll=0,Spin=0,Speed=0,Hull=280,Cool=0,Boost=1;
    double Forks=0,Damper=0,Steer=0,Idle=0,SmokeAt=0;
    double Bound=0.,SpringSpeed=0.,Airborne=0.;
    double HopAt=-100.,TouchAt=-100.,Drift=0.;
    double Thrust=0,Lift=0,Turn=0,Brake=0;
    bool Boosting=false;
    int32 Driver=-1;
    bool Active=true;
};
enum class ELoot:uint8 { Blaster, Power, Armor, Medical, Case, Supply };
struct FItem
{
    ELoot Type=ELoot::Blaster;
    V P=V::ZeroVector;
    int32 Gear=0,Quality=0,Amount=0,Part=-1;
    double Fall=0.;
    bool Active=true;
    bool Beacon=false,Sunken=false;
    double DropZ=-1.,DropSpeed=0.,Release=-1.,Yaw=0.;
};
struct FPassage
{
    V Mid=V::ZeroVector,Axis=V::ForwardVector;
    double Side=1.,Start=0.,Period=81.,Age=-1.;
};
struct FSpray
{
    V At=V::ZeroVector;
    double Age=0.,Weight=1.;
    int32 Kind=0,Stream=0;
};
struct FFreight
{
    V Destination=V::ZeroVector,Axis=V::ForwardVector;
    double Release=-1000.,Altitude=179.,Bank=1.;
    bool Released=true,Announced=false;
    bool InRange(double Now)const{return FMath::Abs(Now-Release)<29.;}
    T Pose(double Now)const;
    V Cargo(double Now)const;
};
struct FEvent
{
    FString A,B;
    int32 Icon=0;
    double At=0;
    bool Player=false;
};
struct FEcho { V CellCenter; int32 Index; };
struct FNotice{FString Text,Detail; double Until=0; C Color=C::White;};
struct FEffect
{
    V A=V::ZeroVector,B=V::ZeroVector,Vel=V::ZeroVector;
    C Color=C::White;
    double Time=0,Duration=.2,Radius=.1,Power=3;
    int32 Kind=0;
    bool Hand=false;
};
struct FDisc
{
    V P=V::ZeroVector,Velocity=V::ZeroVector;
    int32 Who=-1,Bounces=0,Slot=-1;
    double Born=0.,Power=0.,Distance=0.;
    bool Returning=false;
    uint64 Tag=0,Back=0;
    bool Heard=false;
};
struct FSteam
{
    V Source=V::ZeroVector;
    int32 Part=-1;
    double Volume=1.;
};
struct FOrb
{
    V P,Velocity;
    double Life,Radius,Power;
    int32 Owner;
};
// End-of-match review uses a compact sample every quarter second. Keep
// exact timestamps for eliminations, independently of the capture cadence.
struct FRoutePoint
{
    FVector3f P;
    float Yaw=0.f;
    uint8 State=0,Vehicle=0,Health=0,Shield=0,Kills=0,Tool=0,Active=0,Submerged=0;
};
struct FRouteFrame
{
    double At=0.,Radius=0.;
    FVector2f Zone;
    int32 Phase=0,Alive=0;
    FRoutePoint Track[Pilots];
};
struct FHistory
{
    TArray<FRouteFrame> Frames;
    TArray<int32> Out;
    double Next=0.,Cursor=0.,LastFrame=0.;
    int32 Selected=0,Speed=2;
    bool Open=false,Running=false,Dragging=false;
    static constexpr double Interval=.25;
    double Rate()const{return double(1<<Speed);}
    int FrameAt(double At)const
    {
        int32 Left=0,Right=Frames.Num()-1;
        while(Left<Right)
        {
            int32 Mid=(Left+Right+1)/2;
            if(Frames[Mid].At<=At)Left=Mid;else Right=Mid-1;
        }
        return Left;
    }
    V Where(int FrameId,int Id)const
    {
        const auto& A=Frames[FrameId];
        if(!Frames.IsValidIndex(FrameId+1))return V(A.Track[Id].P);
        const auto& B=Frames[FrameId+1];
        double T0=Sat((Cursor-A.At)/FMath::Max(.0001,B.At-A.At));
        return FMath::Lerp(V(A.Track[Id].P),V(B.Track[Id].P),T0);
    }
};
struct FOptions
{
    double Sensitivity=1.,Fov=95,Volume=.8,Music=.45,Scale=100;
    int32 Detail=2,Difficulty=1;
    bool Invert=false,ShowFPS=false,Auto=true,Audio=true;
};
struct FControls
{
    bool Map=false,Paused=false,Instructions=false,NoHUD=false,FirstDrive=true,Stats=false;
    int32 Menu=0,Submenu=0,Spectate=0;
    V Marker=V::ZeroVector;
    bool Pinged=false,MapHeld=false,WaitingForInput=false;
    double MapX=0,MapY=0;
    bool Pointing=false,ReturnMenu=false,Captured=false,SwallowClick=false;
    V2 Cursor=V2(330.,200.);
    int32 InputGuard=8;
};
struct FPhotography
{
    FControls ReturnUI;
    FLook Home;
    V Velocity=V::ZeroVector;
    double Timer=.0,Exposure=.0,Distance=8.,Flash=-10.;
    int32 Filter=0,Countdown=0;
    bool Open=false,Free=false,Grid=false,Clean=false,Focused=false,Pending=false,Written=false;
    FString Filename;
};
struct FRunAudit
{
    TArray<float> Ms,ByActivity[4];
    double Start=0.,Last=0.,Stop=0.,Peak=0.,Yaw=0.,Pitch=0.,CursorX=0.,CursorY=0.;
    int32 FirstSeed=0,Inputs=0,Invalid=0,Ride=-1,Previous=0;
    bool First=false;
};
struct FBus;
struct FMatch
{
    ATidePawn* Owner=nullptr;
    APlayerController* PC=nullptr;
    FScene Scene;
    FSpout Spout;
    FHelios Helios;
    FLook Look;
    FOptions Options;
    FHistory History;
    FControls UI;
    FRandomStream RNG,SimRNG,VisualRNG;
    int32 Seed=0;
    TArray<FGround> Grid;
    TArray<FRelief> Relief;
    TArray<FSite> Sites;
    TArray<FRoad> Roads;
    TArray<FDriveNode> DriveGraph;
    TArray<FCrossing> Bridges;
    TArray<FLineSpan> Wires;
    TArray<FLadder> Ladders;
    TArray<FStaircase> Stairs;
    TArray<FCableWay> Cables;
    TArray<FRookery> Rookeries;
    TArray<FPassage> Whales;
    TArray<FSpray> Plumes;
    TArray<int32> Moorings;
    TArray<V> Peaks;
    TMap<FString,FPrefab> Prefabs;
    TArray<FStructure> Buildings;
    TMap<int32,FSlot> Fixtures;
    TArray<FCollapse> Falls;
    FImpactSpec Scars[5];
    TArray<FWreckage> Debris;
    struct FUnderstory {V P;FSlot Slot;};
    TArray<TArray<FUnderstory>> Loose;
    TArray<FPart> Parts;
    TArray<FBoxShape> Boxes;
    TArray<TArray<int32>> Spatial;
    TArray<FTurbine> Rotors;
    int32 TowerCap=-1,WindMount=-1;
    FObservatory Apex;
    TArray<TArray<V>> Gangways;
    TArray<FPilot> Agents;
    TArray<FVehicle> Rides;
    TArray<FItem> Items;
    FFreight Freight;
    TArray<FEvent> Events;
    TArray<FEffect> FX;
    TArray<FOrb> Orbs;
    TArray<FDisc> Discs;
    TArray<FSteam> Vents;
    V SpringPoint=V::ZeroVector;
    int32 SpringPart=-1,WheelPart=-1;
    T WheelPose=T::Identity;
    FNotice Toast,Feed;
    TSharedPtr<FBus,ESPMode::ThreadSafe> Bus;
    UAudioComponent* Speaker=nullptr;
    double AudioAt=-1.;
    UTexture2D* Chart=nullptr;
    UTexture2D* Atlas=nullptr;
    double Time=0,Real=0,Dt=0,Start=0,Delta=0,Smoothed=.0167,Intro=0;
    double Radius=1250.,TargetRadius=1250.,OldRadius=1250.,ZoneStart=0.,ZoneEnd=0.;
    V Center=V::ZeroVector,OldCenter=V::ZeroVector,Target=V::ZeroVector,Final=V::ZeroVector;
    V Plane=V::ZeroVector,FlightDir=V::ForwardVector,Drift=V::ZeroVector;
    int32 Alive=0,Phase=0,Winner=-1,Focus=0,NextItem=-1,NextRide=-1,NextStop=-1;
    double JumpDeadline=0,PlaneYaw=0,SupplyAt=0,Finish=-1,Lightning=0,NextBolt=0;
    FString IslandName,Region,Prompt,SubPrompt;
    int32 CareerMatches=0,CareerWins=0,CareerKills=0,CareerBest=0;
    TArray<FEcho> Signals;
    double ResultAt=-1,SignalTime=-100.,LastHint=0,NextSweep=0.;
    bool SavedRound=false;
    bool Armed=false,Ended=false,Restart=false,SkipDraw=false,Automated=false;
    int32 Frame=0,Checks=0,TestIndex=0;
    FString Test;
    FRunAudit Audit;
    FPhotography Photo;
    bool PhotoInput(double DX,double DY,bool FromMenu);
    void CheckPhoto(const FString& Root,double Stamp);
    double TestAt=0,TestTotal=0;
    explicit FMatch(ATidePawn* In):Owner(In){}
    FPilot& Player(){return Agents[0];}
    FPilot& Watch(){return Agents[Focus];}
    double Rand(double A=0,double B=1){return Mix(A,B,RNG.FRand());}
    double Roll(double A=0,double B=1){return Mix(A,B,SimRNG.FRand());}
    FGround& G(int32 X,int32 Y){return Grid[Y*Stride+X];}
    const FGround& G(int32 X,int32 Y)const{return Grid[Y*Stride+X];}
    double Height(double X,double Y)const;
    double Height(V P)const{return Height(P.X,P.Y);}
    V Ground(V P)const{P.Z=Height(P);return P;}
    V Normal(V P)const;
    double Waves(V P)const;
    void Init();
    void NewRound(int32 InSeed);
    void Destroy();
    void Tick(double Seconds);
    void Draw(ATideHUD* HUD);
    void Diagnose();
    void CheckSystems();
    void CheckInput();
    void CheckBlue(const FString& Root,double Now);
    void CheckPerformance();
    // Landscape generation, terrain erosion and rendering
    void Generate();
    void PlanTransit();
    bool ReserveClearance(V Point,double Radius0,double Height0)const;
    void BuildCables(FCableWay& Line);
    void UpdateTransit();
    void TransitPrompt();
    void BoardTransit(int32 Who,int32 StopId);
    void LeaveTransit(int32 Who,bool Eject);
    void TravelTransit(int32 Who,const FInput& Command);
    void DrawTransit();
    void CheckCrew(const FString& Root,double Stamp);
    void CheckTransit(const FString& Root,double Stamp);
    void CheckGestures(const FString& Root,double Stamp);
    bool ReadScars();
    void BeginWreck(int32 Index);
    void UpdateDebris();
    void DrawWrecks();
    void CheckScars(const FString& Root,double Stamp);
    void TestRay(int& Passed,int& Failed);
    void TestScars(int& Passed,int& Failed);
    void CheckRoads(const FString& Root,double Stamp);
    void CheckTower(const FString& Root,double Stamp);
    bool RideTo(FPilot& A,V Goal,V& Next,bool& Straight);
    void TestTransit(int& Passed,int& Failed);

    void PlanTowns();
    void PlanCrossings();
    void BuildCrossings();
    void GroundCover();
    void Plant(FName Key,const T& At);
    void ClearCover(V P,double Size);
    void PrepareShades();
    void Repaint(int32 Block,FColor* Pixels,int32 Row);
    void RefreshShades();
    void StreamGrove();
    void Occlude(V P,double Reach,double Strength);
    void MakeTile(int32 X,int32 Y,int32 Level);
    void StreamTiles(bool Force=false);
    void SeaMesh();
    void WaterTextures();
    void WaterCut(int X0,int X1,int Y0,int Y1);
    void SurfaceRipple(V At,double Size,double Velocity,double Bubbles);
    void UpdateWater(bool Upload=true);
    void Horizon();
    void MakeMap();
    void Crater(V P,double Size);
    // Scene resources and rendering
    template<class U> U* Component(bool Register=true);
    UMaterialInterface* Material(FName Name);
    UStaticMesh* Mesh(FName Name);
    MID* Dynamic(FName Name);
    PMC* Surface(UMaterialInterface* Material,bool CastShadow=false);
    void CreateScene();
    void CheckWeather(const FString& Root,double Stamp);
    void CloudColumn();
    void Forecast();
    void AdvanceGale();
    void LaunchHelios();
    void AdvanceHelios();
    void DrawHelios();
    void WeatherStation(FSite& S);
    void DrawObservatory();
    void PlanNextEye();
    void Balloon();
    bool ForecastPanel(const FPilot& A,bool AutoRead=false)const;
    void ReadForecast(int Who);
    void CheckApex(const FString& Root,double Stamp);
    void TestApex(int& Passed,int& Failed);
    bool StartMantle(int32 Who,const FInput& Command,V InputDir);
    void TraverseLedge(int32 Who,const FInput& Command);
    void CheckLedge(const FString& Root,double Stamp);
    void TestLedge(int& Passed,int& Failed);
    void CheckHelios(const FString& Root,double Stamp);
    void TestHelios(int& Passed,int& Failed);
    void MoveShape(int32 Id,V CenterP,V Axis);
    void GustDamage();
    V CurrentWind(V Point)const;
    bool CanRideGale(const FPilot& A)const;
    bool RideGale(FPilot& A,const FInput& Command,int Who);
    bool SailGale(FPilot& A,const FInput& Cmd);
    void ApplyDetail();
    void Render();
    void DrawFleet();
    void DrawBirds();
    void SeedBirds();
    void Inlets();
    void DrawOceanLife();
    void DrawPeople();
    void DrawPickups();
    void DrawFX();
    void ClearScene();
    FSlot Place(FName Name,T In);
    void Erase(const FSlot& Slot);
    void SubmitWorld();
    void Show(FName Name,T In);
    void Flush();
    ISM* Batch(FName Name,bool Mobile);
    void View(double Seconds);
    // Spatial queries and interaction
    void ReadTowns();
    void BuildTowns();
    void Offshore(bool Station);
    void SunGate();
    void Resort();
    int32 PlaceBuilding(const FString& Name,V Pos,double Heading,bool Supplies=true);
    int32 AddShape(FBoxShape Box,int32 Part);
    void Collect(V P,double Reach,TArray<int32>& Out)const;
    bool Sweep(V& P,V Delta,double Rad,double Tall,double StepHeight,int32 Ignore=-1)const;
    double Floor(V P,double Limit,double Rad=.23)const;
    double Overhead(V P,double Rad)const;
    FTrace Cast(V From,V D,double Max,int32 Ignore=-2,bool Targets=true,bool Water=false,uint64 AlreadyHit=0,double Margin=0.)const;
    void HitPart(int32 Index,double Damage,V At);
    void Shatter(int32 Index,V Impact);
    void BreakAway(int32 Index,V Impact);
    void DrawFalls();
    void ItemHeight(FItem& L,double Level);
    void DropItem(FItem& L);
    void UncoverItems(int32 Id);
    void SettleLoot(V P,double Reach);
    void FindPrompt();
    void Take(int32 Who,int32 Index);
    void SpawnItem(ELoot Type,V Pos,int32 Gear=0,int32 Level=0,int32 Count=0);
    // Match simulation
    void Begin();
    FInput Input();
    void StepGame(double Seconds,const FInput& Command);
    void Glide(int32 Who,const FInput& Cmd);
    void Walk(int32 Who,const FInput& Cmd);
    void Drive(int32 Who,const FInput& Cmd);
    void Board(int32 Who,int32 Hull);
    void Exit(int32 Who);
    void SpawnRay();
    void MoveRay(int32 Index);
    void MoveRide(int32 Index);
    void ProcessGear(int32 Who,const FInput& Cmd);
    void Shoot(int32 Who,bool Mounted);
    void StepDiscs();
    void DrawDiscs();
    void CheckDiscs(const FString& Root,double Stamp);
    void TestDiscs(int& Passed,int& Failed);
    void Geothermal(int Site);
    void DrawWorks();
    void CheckGround(const FString& Root,double Stamp);
    void CheckWater(const FString& Root,double Stamp);
    void CheckCoast(const FString& Root,double Stamp);
    void CheckRay(const FString& Root,double Stamp);
    void CheckHomes(const FString& Root,double Stamp);
    void CheckWorks(const FString& Root,double Stamp);
    void TestWorks(int& Passed,int& Failed);
    bool RideSpring(FPilot& A,const FInput& Command,int Who);
    void HitPilot(int32 Who,int32 By,double Power,V Point,bool Critical=false);
    void HitVehicle(int32 Index,int32 By,double Power,V Point);
    void Blast(V Pos,int32 By,double Power,double Size);
    void UpdateFX();
    void FinishRound();
    void RecordCourse(bool FinalSample=false);
    bool ReviewInput(double W,double H,bool Click,bool Esc,bool Enter);
    void Zone();
    void Resupply();
    void FallSupply(FItem& Box);
    void UpdateStats();
    void Drop(int32 Who);
    void Eliminate(int32 Who,int32 By);
    // Perception and navigation
    FInput Bot(int32 Who);
    void Navigate(int32 Who,V Destination);
    void RegisterStairs(int32 Id);
    bool Descent(FPilot& A,V End,V& Next);
    bool ViaStairs(FPilot& A,V End,V& Next);
    V WayThrough(int32 Who,V End);
    double SteerTo(int32 Who,V Goal);
    void BuildDriveGraph();
    bool ChooseRoad(FPilot& Pilot,const FVehicle& Unit);
    bool FollowRoad(FPilot& Pilot,const FVehicle& Unit,FInput& Input,V& AimPoint,bool CloseCombat);
    bool Clear(V A,V B)const;
    // Feedback
    void Burst(V Pos,C Color,int Kind=0,double Scale=1);
    void Trail(V A,V B,C Color,double Size=.025,double Life=.11);
    void Tell(FString Title,FString Detail=TEXT(""),double Duration=2.2,C Color=C::White);
    void AudioInit();
    void AudioTick();
    void AudioStop();
    void Sound(FName Key,V Pos,double Gain=1,double Pitch=1,bool Local=false);
    void LoadSettings();
    void SaveSettings();
};
}
