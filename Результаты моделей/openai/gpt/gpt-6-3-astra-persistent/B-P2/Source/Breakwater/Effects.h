#pragma once
#include "BattleCanvas.h"
#include "StageSet.h"
#include "Arsenal.h"

class UPointLightComponent;
class UTexture2D;
class FRaid;

struct FAirborne
{
    ESheet Type=ESheet::Dust;
    float Born=0, Life=1, Width=1,Height=1, Expand=0, Angle=0, Spin=0, Gravity=0, Damping=0;
    float Opacity=1, Light=1, Soft=2, Pace=24, First=0;
    FVector Pos=FVector::ZeroVector, Motion=FVector::ZeroVector;
    FColor Hue=FColor::White;
    bool Reflect=false;
};
struct FLuminousTrail
{
    FVector Start, End, Velocity;
    FColor Tint;
    float Born, Life, Width, Power;
    bool Spark=false;
};
struct FSurfaceDamage
{
    FVector Point,Axis,Down;
    int32 Piece=-1,Pattern=0;
    float Until=0,Grey=1;
};
struct FBarrelFlash
{
    FVector Point,Direction;
    int32 Kind=-1,Who=-1,Row=0;
    float Born=0,Scale=1,Angle=0;
    bool Local=false;
};
struct FLightPulse
{
    FVector Point;
    float Born=0,Life=.15f,Power=1,Range=130;
};
struct FSpentMetal
{
    FString Model;
    FVector Point,Motion;
    FQuat Spin;
    FVector Twist;
    float Start=0,Life=0;
    bool Rest=false;
    int32 Who=-1,Kind=-1;
};
struct FStructuralFall
{
    FStamp Mark;
    FVector Center,Velocity,Axis;
    float Start=0,Contact=0,Speed=0,Radius=0;
    int32 Slot=-1;
    bool Broken=false;
};
struct FSliver
{
    const TCHAR* Model=nullptr;
    FVector Pos,Motion,Spin;
    FQuat Attitude;
    float Born=0,Life=1,Radius=1,Size=1,Height=1;
    int32 Bounces=0;
    bool Chassis=false,Rest=false;
    const TCHAR* Atlas=TEXT("Rubble");
};
struct FRubbleBed
{
    FVector Point;
    float Due=0,Yaw=0,Size=1;
    int32 Type=0;
};
struct FStaticSlot
{
    UStaticMeshComponent* Mesh=nullptr;
    UMaterialInterface* Skin=nullptr;
    FString Model;
    bool Active=false;
};
struct FSeabird
{
    FTransform Perch;
    float Seed=0, Delay=0, Rise=0;
};
struct FRoost
{
    FVector Point;
    TArray<FSeabird> Birds;
    float Started=0, Check=0;
    bool Flying=false, Persistent=false;
};
class FCombatVisuals
{
public:
    FRaid* R=nullptr;
    UBattleCanvas* Canvas=nullptr;
    TSharedPtr<FCombatCanvas,ESPMode::ThreadSafe> Current;
    FRandomStream Dice;
    float Time=0,Focal=645,Clock=0,LastPilot=0;
    FVector Eye=FVector::ZeroVector,Forward=FVector::ForwardVector,Across=FVector::RightVector,Above=FVector::UpVector;
    TArray<FAirborne> Particles;
    TArray<FLuminousTrail> Lines;
    TArray<FSurfaceDamage> Damage;
    TArray<FBarrelFlash> Flashes;
    TArray<FLightPulse> Pulses;
    TArray<FSpentMetal> Brass;
    TArray<FStaticSlot> Pool;
    TArray<FSliver> Fragments;
    TArray<FRubbleBed> Settling;
    TSet<int32> Detached;
    TArray<FStructuralFall> Falls;
    TArray<FStaticSlot> FallPool;
    int32 PileBatch[12]={};
    void Fold(int32 PartId,FVector Source);
    void Collapse();
    void LoadDebris();
    void Fracture(const FImpulse& Event);
    void Rubble(FRubbleBed Heap);
    void Launch(int32 Variant,FVector P,FVector V,float Scale);
    UPointLightComponent* Lamp[5]={};
    int32 Cursor=0;
    void Start(FRaid& Match);
    void Tick();
    void Emit(const FImpulse& Cue);
    void Shot(const FImpulse& Event);
    void Impact(const FImpulse& Event);
    void Burst(const FImpulse& Event);
    void Travel(const FTracer& Round);
    void DrawTrails(float Dt);
    void Plumes(float Dt);
    void Weapons(float Dt);
    void Motors(float Dt);
    // Signed lateral momentum of wakes is sampled on the moving vessel,
    // deposited in world coordinates and kept as the boat changes course.
    struct FFoamLine
    {
        FVector Point,Axis;
        float Born,Size,Speed,Throw,Drift;
    };
    struct FSeaRing { FVector Point; float Born,Scale; };
    TArray<FFoamLine> Swirls;
    TArray<FSeaRing> Rings;
    UTexture2D* WaterFilm=nullptr;
    float NextSwirl=0,NextWaves=0;
    bool HasWater=false;
    void Wash();
    void Screen();

    TArray<FRoost> ShoreLife;
    void CoastBirds();
    void Flocks(float Dt);
    struct FRainCell
    {
        FIntPoint Key{MAX_int32,MAX_int32};
        float Top=0,Due=-1;
    };
    struct FDropSeed
    {
        FVector3f Position;
        float Scale;
    };
    struct FStroke
    {
        FVector A,B;
        float Width;
    };
    TArray<FDropSeed> Shower;
    TArray<FRainCell> Clouds;
    TArray<FStroke> Arcs;
    int32 Discharge=-1;
    float Visor=0;
    void Lightning();
    void Precipitation(float Dt);
    void HarborLights();
    void Environment(float Dt);
    void Perimeter(float Dt);
    void AirPatrol(float Dt);
    void CargoPlanes(float Dt);
    void Lights();
    void Debris(float Dt);
    FVector Muzzle(int32 Who,int32 Kind,FVector Location,FVector Direction) const;
    void Place(const FString& Name,UMaterialInterface* Material,FTransform Pose,bool Shadow=false);
    void Pulse(FVector Point,float Life,float Power,float Range);
    FAirborne& Puff(ESheet Type,FVector Point,float Diameter,float Life,float Opacity=1);
    void Chips(FVector Point,FVector Axis,float Energy,int32 Number,FColor Hue);
    void Scuff(FVector Point,FVector Normal,int32 Owner,int32 Frame,float Diameter,float Grey);
    void Quad(ESheet Sheet,FVector Anchor,FVector U,FVector V,float Frame,FColor Hue=FColor::White,
        float Alpha=1,float Energy=1,float Soft=0,float Left=.5f,float Top=.5f);
    void Sprite(ESheet Sheet,FVector Pos,float Width,float Height,float Angle,float Frame,FColor Hue,
        float Alpha,float Energy,float Soft=0,float Left=.5f,float Top=.5f);
    void Ribbon(FVector A,FVector B,float Width,float Frame,FColor Hue,float Alpha,float Energy,bool Bright=true);
    float Range(float A,float B){return Dice.FRandRange(A,B);}
    int32 Pick(int32 A,int32 B){return Dice.RandRange(A,B);}
    FVector Toss(){return Dice.VRand();}
};
