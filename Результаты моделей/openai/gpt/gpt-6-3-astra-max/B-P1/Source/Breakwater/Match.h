#pragma once
#include "Breakwater.h"
#include "ViewArt.h"
#include "HarborArt.h"
#include "CastArt.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"
#include "Sound/SoundWaveProcedural.h"
#include "Components/AudioComponent.h"

constexpr int32 Grid=640, Step=200, Half=Grid*Step/2, Tiles=16, Blocks=32, Packs=32;
inline FVector Flat(FVector V){return {V.X,V.Y,0};}
inline FVector Head(double Degrees){return FRotator(0,Degrees,0).Vector();}
inline double Cut(double A){return FMath::Clamp(A,0.,1.);}
inline double Smooth(double A){double T=Cut(A);return T*T*(3.-2.*T);}
inline FVector Zed(double H){return {0,0,H};}
inline double Range(FVector A,FVector B){return FVector::Dist2D(A,B);}
inline int Cell(double A){return FMath::Clamp(FMath::FloorToInt((A+Half)/(2*Half/Blocks)),0,Blocks-1);}
inline int At(int X,int Y){return X+Y*(Grid+1);}
inline int Spot(double V){return FMath::Clamp(FMath::RoundToInt((V+Half)/Step),0,Grid);}
inline FVector GridPos(int X,int Y){return FVector(X*Step-Half,Y*Step-Half,0);}
using FProc=UProceduralMeshComponent;
struct FPlace {FString Name; FVector P; int Type;};
struct FPad {FVector P; double W,D; int Type; double Yaw;};
struct FRoad { FVector A,B; };
struct FZone { FVector P; double Size,Until; };
struct FTile { FProc* Ground=nullptr; };
struct FBlock { TArray<int> Pieces; };
struct FWall
{
    FBox Box;
    int Structure=-1, Section=0;
    float Life=0;
    bool Roof=false,Floor=false;
};
struct FStructure { FProc* Mesh; int First,Count,Type; };
struct FBurn { FVector P; double Remaining; };
struct FItem { FVector P; int Type; FProc* Mesh; int Qty=1; };
struct FRig
{
    int Type=0, Driver=-1;
    FVector P{0},V{0};
    double Yaw=0,Power=0,Life=235,Load=0,Move=0,Last=0,Stall=0;
    FProc *Root=nullptr,*Parts[2]{};
    FRotator Rotation{0};
    bool Alive()const{return Life>0;}
};
enum EPhase {Cabin,Fall,Glide,Foot};
struct FUnit
{
    FString Name;
    EPhase Phase=Cabin;
    FVector P{0},V{0},Goal{0},LastSeen{0},Dodge{0};
    double Yaw=0,Pitch=0,Hp=100,Shield=0,Think=0,Focus=0,Timer=0,Act=0,Cool=0,Load=0,Heal=0,SinceShot=50,SinceHit=60;
    double Forget=0,Mind=0,Plan=0,Brave=0,Nav=0; FVector Path{0},Intent{0}; int Model=-1;
    double StepCycle=0,Cycle=0,Drop=0,Stuck=0,Aim=0,Evade=0,Burst=0,Breath=0,NextFX=0;
    int Target=-1,Ride=-1,Slot=0,Clips[4]={14,0,0,0},Ammo[4]={42,0,0,0},Kills=0,Kits=1,Bombs=2,LastThreat=-1,Seek=-1;
    bool Grounded=false,Ducked=false,Armed[4]={true,false,false,false},Visible=false;
    FProc* Body[8]{};
    bool Alive()const{return Hp>0;}
    double Height()const{return Ducked?107:166;}
    FVector Eye()const{return P+Zed(Height());}
};
struct FHit {double Dist; FVector P; int Wall=-1,Enemy=-1,Rig=-1; bool Headshot=false;};
struct FSpark {FVector P,V; FColor Shade; double Life,Time,Radius,Gravity; int Type;};
struct FShell {FVector P,V; double Time; int Owner,Type;};
struct FNotice {FString Text; double Time; bool Focus;};
struct FReport {FString From,To; double Time;};
struct FKit {const TCHAR* Name; const TCHAR* Class; double Delay,Hurt,Reload,Zoom,Spread,Kick; int Clip,Count;};
extern const FKit Gear[4];
enum ESfx { SSide,SCarb,SShot,SLong,SBoom,SCrack,SStep,SSwim,SMove,SLoad,SClick,SMark,SKill,SNotice,SChute,SJump,SHurt,SOut,SWin,SPing,SBreak,SDrop,SLaunch,SWind,SProp,SSea,SMotor,SRotor,SCoda,SSoundCount };
struct FLoop { UAudioComponent* Audio=nullptr; USoundWaveProcedural* Wave=nullptr; };
struct FScore
{
    AIslander* Parent=nullptr;
    TArray<int16> Samples[SSoundCount];
    FLoop Loops[6];
    void Init(AIslander* Pawn);
    void Play(int Type,FVector Rel=FVector(0),float Vol=1,float Pitch=1);
    void Bed(int Type,float Volume,float Pitch=1);
};

struct FMatch
{
    AIslander* Owner;
    APlayerController* PC;
    FRandomStream Rand;
    int Seed=0;
    UMaterialInterface *Instrument=nullptr,*Alloy=nullptr,*Ground=nullptr,*Water=nullptr,*Sky=nullptr,*Rock=nullptr,*Leaf=nullptr,*Front=nullptr,*Smoke=nullptr,*Fire=nullptr,*Combustion=nullptr;
    USceneComponent *Plane=nullptr;
    FProc *Cargo=nullptr;
    FProc *Dome=nullptr,*WallFX=nullptr,*WaterMesh=nullptr,*SkyFX=nullptr,*Effect[4]{};
    UPointLightComponent* Flash=nullptr;
    FViewArt View;
    FScore Sound;
    TArray<float> Height,Char;
    TArray<FColor> Splat;
    TArray<FPlace> Places;
    TArray<FRoad> Roads;
    TArray<FPad> Pads;
    FBlock Spatial[Blocks*Blocks];
    FTile Soil[Tiles*Tiles];
    TArray<FStructure> Buildings;
    TArray<TPair<int,FProc*>> Windmills;
    TArray<FWall> Walls;
    TArray<FRig> Rigs;
    TArray<FItem> Items;
    FGeo PickupModel[7];
    TArray<FUnit> Units;
    TArray<FSpark> FX;
    TArray<FBurn> Fires;
    TArray<FShell> Projectiles;
    TArray<FZone> Zones;
    TArray<FNotice> Notices;
    TArray<FReport> Reports;
    FVector Approach{0},Ship{0};
    FVector Camera{0},Marker{0},AirPos{0},Zone{0},HurtDir{0},Supply{0},Takeoff{0};
    FRotator Look{0};
    TArray<FVector> Doors,Landings;
    double Clock=0,Intro=0,Flight=0,Radius=76000,Ads=0,Sprint=0,Roll=0,Kick=0,Shake=0,Fov=93,Hurt=0,Hit=0,Bob=0,Footstep=0,Kill=0,FlashTime=0;
    double DeathTime=0,Wait=0,Altitude=0,Wind=0,Overheat=0,Victory=0,Zoom=1,Speed=0,Lift=0,SupplyTime=0,EndTime=0,Start=0,Real=0;
    int Stage=0,Alive=Packs,Place=0,Nearby=-1,Mount=-1,Frames=0,ImpactKind=0,Spec=0,Quality=1;
    int Frags=0,Total=0,Shots=0,Hits=0,Best=0;
    FString Cause,LastKill;
    int Preparing=0,Jobs=0;
    bool Loading=true;
    bool ToggleZoom=false,InvertY=false,SuppressFire=false,Map=false,Ended=false,Mark=false,Pause=false,Free=false,Prompt=false,Airborne=false,CanUse=false,Playing=true,Driving=false;
    double Climb=0,Sens=1,Volume=.8;
    FString Test;
    int TestStep=0;
    TArray<double> Timings;
    double DX=0,DY=0,Scope=0,Stance=0,Landing=0,ShakeYaw=0,ShakePitch=0,SupplyDelay=0,RoundEnd=0;
    int Winner=-1,MenuIndex=0,WaveIndex=0; bool FirstInput=false;
    FVector2D Cursor{0,0};
    explicit FMatch(AIslander* Pawn);
    FUnit& Me(){return Units[0];}
    bool Down(FKey K)const;
    bool Press(FKey K)const;
    double Axis(FKey K,FKey L)const;
    double R(double A=0.,double B=1.){return Rand.FRandRange(A,B);}
    template<class T> T* Comp(USceneComponent* Parent=nullptr){
        T* Obj=NewObject<T>(Owner);
        Obj->SetMobility(EComponentMobility::Movable);
        Obj->SetupAttachment(Parent?Parent:Owner->GetRootComponent());
        return Obj;
    }
    FProc* Mesh(bool Shadows=true,USceneComponent* Parent=nullptr);
    void BuildSky();
    void Island();
    void Surface(int TX,int TY);
    void Sea();
    void Crater(FVector P,double Rad);
    void Flora();
    void Freighter();
    void Streets();
    void Scatter(FGeo& Shape,UMaterialInterface* Material,const TArray<FTransform>& Instances,float Cull=0,bool Shadow=true);
    void MapTexture();
    void CreateStructure(const FPad& Pad);
    void AddWall(FWall Wall);
    double Alt(double X,double Y)const;
    double Alt(FVector P)const{return Alt(P.X,P.Y);}
    double Base(FVector P)const{return FMath::Max(-107.,Alt(P));}
    bool Blocked(FVector P,double Rad,double H,int* Piece=nullptr)const;
    bool Sight(FVector A,FVector B)const;
    double SurfaceZ(FVector P,double Top)const;
    FHit Trace(FVector A,FVector D,double Dist,int Shooter,bool Combat=true)const;
    void DamageWall(int Index,double Amount,int By=-1);
    void Airlift(double Dt);
    void SpawnItem(FVector Pos,int Type);
    void MakeRig(FVector Pos,int Type,double Yaw);
    void Deploy();
    void Drop(int I);
    void Land(int I);
    void Interact(int I,int Item);
    void Board(int I,int Index);
    void Leave(int I);
    void Motor(int I,double Dt,double Thrust,double Turn,double Up);
    void Think(int I,double Dt);
    void Move(int I,double Dt,FVector Wish,bool Fast,bool Hop);
    void Equip(int Slot);
    void Reload(int I);
    void Shoot(int I,FVector Aim);
    void Launch(int I,FVector Aim,int Type);
    void Wound(int I,double Damage,int By,bool Critical=false);
    void HitRig(int I,double Damage,int By);
    void Blast(FVector P,int By,double Rad=790,double Damage=146);
    void Spark(int Type,FVector P,FVector V,FColor Shade,double Life,double Radius,double Gravity=0);
    void Effects(double Dt);
    void Visuals(double Dt);
    void UpdateCamera(double Dt);
    void Add(const FString& Text,bool Highlight=false);
    void Player(double Dt);
    void Flow(double Dt);
    void Tick(double Dt);
    void TestDrive(double Dt);
    void Replay();
    void SaveOptions();
    void Resolution();
    void Toggle(bool UI);
};
