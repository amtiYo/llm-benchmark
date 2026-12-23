#pragma once
#include "Contest.h"

class UStaticMeshComponent;

// All distances used by the simulation are centimetres.
struct FBallistics
{
    const TCHAR* Category;
    int32 Supply;
    float Damage;
    float Cadence;
    float Velocity;
    float Drift;
    float Drop;
    float Hip;
    float Tight;
    float Throw;
    float Pull;
    float Reach;
};
inline const FBallistics& RoundsFor(int32 Key)
{
    static const FBallistics Arsenal[]={
        {TEXT("CARBINE"),      1, 33.f,.087f,82800,.18f, 930,1.31f,.076f,.64f,.17f,19500},
        {TEXT("MARKSMAN"),     2, 78.f,.236f,91600,.11f, 947,2.38f,.017f,2.25f,.31f,38400},
        {TEXT("SUBMACHINE"),   0, 27.f,.066f,47300,.29f,1098,1.09f,.117f,.44f,.14f,10800},
        {TEXT("SIDEARM"),      0, 36.f,.171f,41600,.28f,1110,1.62f,.178f,1.59f,.24f,9500},
        {TEXT("LAUNCHER"),     3,154.f,1.12f,16200,.07f, 423,1.67f,.037f,3.54f,.56f,35000},
        {TEXT("SUPPORT"),      1, 38.f,.103f,86400,.18f, 944,2.02f,.116f,.86f,.29f,24400},
        {TEXT("SHOTGUN"),      4, 19.f,.245f,39400,.77f,1107,1.08f,.118f,2.77f,.41f,3700},
        {TEXT("BOLT ACTION"),  5,119.f,1.16f,95600,.10f, 950,3.54f,.005f,3.16f,.48f,57200},
        {TEXT("HEAVY GUN"),    1, 43.f,.093f,85400,.16f, 931, .14f,.095f,.22f,.13f,30800},
        {TEXT("CANNON"),       2,127.f,.42f,55200,.08f, 841,.085f,.042f,.39f,.08f,53900},
        {TEXT("ROCKET POD"),   3,139.f,.34f,25200,.05f, 540, .26f,.19f,.23f,.08f,48200},
        {TEXT("COAXIAL"),      1, 34.f,.085f,79400,.16f, 921, .17f,.104f,.22f,.13f,29400},
        {TEXT("FRAG"),         0,157.f,1.56f, 2074,.10f,1020, .0f, .0f, .0f, .0f,4600},
        {TEXT("MAIN GUN"),     2,205.f,4.27f,89700,.07f, 860,.034f,.021f,.72f,.13f,69000}
    };
    static_assert(UE_ARRAY_COUNT(Arsenal)==BWGun::Count);
    return Arsenal[FMath::Clamp(Key,0,int32(BWGun::Count)-1)];
}
inline const TCHAR* AmmoLabel(int32 Family)
{
    static const TCHAR* Types[]={TEXT("9 MM"),TEXT("5.56"),TEXT("7.62"),TEXT("AT"),TEXT("12 GA"),TEXT(".338")};
    static_assert(UE_ARRAY_COUNT(Types)==BWGun::AmmoCount);
    return Types[FMath::Clamp(Family,0,BWGun::AmmoCount-1)];
}

namespace FitLabel
{
inline const TCHAR* Name(int32 Kit)
{
    return Kit==BWFit::Suppressor?TEXT("Cove 07"):Kit==BWFit::Magnifier?TEXT("AER MX/3"):TEXT("Beam L4");
}
inline const TCHAR* Type(int32 Kit)
{
    return Kit==BWFit::Suppressor?TEXT("Suppressor"):Kit==BWFit::Magnifier?TEXT("Magnifier"):TEXT("Weapon light");
}
inline const TCHAR* Short(int32 Kit)
{
    return Kit==BWFit::Suppressor?TEXT("SD"):Kit==BWFit::Magnifier?TEXT("3X"):TEXT("L4");
}
}
struct FStore
{
    FVector Point=FVector::ZeroVector;
    float Yaw=0, OpenedAt=-10, Spawned=0;
    int32 District=-1;
    int32 Shipment=-1,Anchor=-1;
    EItem Type=EItem::Crate;
    FMagazine Display;
    int32 Ammo[BWGun::AmmoCount]={};
    int32 Care=0, Plates=0, Grenades=0, Radios=0, Smokes=0, Charges=0;
    int32 Tools=0,SpareTools=0;
    bool Trauma=false,Glasses=false,Tern=false;
    bool Empty=false,Open=false,Military=false,Landing=false;
    float Speed=0;
    void Stow(FPockets& Pack);
    FString Label() const;
    FString Detail() const;
};
struct FLootMesh
{
    UStaticMeshComponent* Primitive=nullptr;
    UStaticMesh* Mesh=nullptr;
    int32 Owner=-1;
};
struct FSupplyCache
{
    TArray<FStore> Items;
    TArray<FLootMesh> Pool;
    int32 Focus=-1;
    int32 Around=-1,Use=-1;
    float Near=0;
    FString Picked;
    float Flash=0;
};
namespace FragPhysics
{
    constexpr float Fuse=2.65f,Tick=1.f/90.f;
    inline bool Blooms(float Age,int Bumps,bool Impact)
    {
        return (Bumps>=6 && Age>.62f) || (Impact && Age>1.17f) || Age>7.5f;
    }
    inline FVector Velocity(FVector Dir,FVector Moving,bool Short)
    {
        return Dir*(Short?974.f:2074.f)+BW::Up(Short?146.f:317.f)+Moving*.39;
    }
    inline FVector Step(FVector V,float Dt)
    {
        return V*(1.f-.1f*Dt)-BW::Up(1020.f*Dt);
    }
    inline FVector Rebound(FVector V,FVector Normal)
    {
        const double Inward=FMath::Min(0.,V|Normal);
        return (V-Normal*Inward*1.63)*.604;
    }
    inline bool Rest(FVector V)
    {
        return V.SizeSquared2D()<32*32 && FMath::Abs(V.Z)<92;
    }
}

struct FTracer
{
    FVector Start=FVector::ZeroVector;
    FVector Pos=FVector::ZeroVector;
    FVector Velocity=FVector::ZeroVector;
    FVector Last=FVector::ZeroVector;
    float Life=0,Length=0,Damage=0,Boost=1,Residual=0;
    int32 Kind=0,From=-1,Mount=-1,Bounces=0;
    bool Sharp=false,Whiz=false,Spent=false,Glint=false,Smoke=false;
};
struct FExplosion
{
    FVector Pos=FVector::ZeroVector;
    FVector Normal=FVector::UpVector;
    float Range=0,Power=0,Carve=0,Damage=0;
    int32 Owner=-1;
    EDeath Type=EDeath::Blast;
};
struct FReport
{
    int32 From=-1;
    int32 Target=-1;
    int32 Weapon=-1;
    EDeath Cause=EDeath::Round;
    float Time=0;
    float Range=0;
};
struct FContact
{
    float T=1;
    int32 Trooper=-1,Vehicle=-1,Zone=0,Piece=-1,Drone=-1,Pack=-1;
    FVector Pos=FVector::ZeroVector, Normal=FVector::UpVector;
    bool Water=false,Blocked=false;
};
struct FAudioClue
{
    float At=-60,Range=0;
    int32 Source=-1;
    FVector Point=FVector::ZeroVector;
};
namespace BWKit
{
    enum : int32 { Draw, Throw, Bounce, Pop, Plant, Toss, Click, Stick };
}

// Centimetres in world space. Smoke screens share their evolving extinction
// field with vision checks. Ballistics and steering ignore that field.
struct FSmokeCloud
{
    FVector Start=FVector::ZeroVector,Center=FVector::ZeroVector;
    FVector Radii=FVector::OneVector,Drift=FVector::ZeroVector;
    float At=0,Power=0,Seed=0,Shadow=1;
    int32 Id=0;
};
struct FFieldPack
{
    FTransform Pose=FTransform::Identity,Relative=FTransform::Identity;
    FVector Speed=FVector::ZeroVector;
    float At=0;
    int32 Owner=-1,Piece=-1,Vehicle=-1,Panel=-1;
    bool Stuck=false,Signal=false;
};
struct FFirefight
{
    TArray<FTracer> Shots;
    TArray<FSmokeCloud> Curtains;
    TArray<FFieldPack> Charges;
    int32 Larks=0,Breaches=0,Screened=0;
    TArray<FExplosion> Pending;
    TArray<FReport> Feed;
    TArray<FAudioClue> Noises;
    int32 Queue=0,FragAttempts=0,FragTossed=0,FragHits=0,FragEvaded=0;
    float KillTimer=0,KillDistance=0,LastShot=0;
    int32 Victim=-1,LastWeapon=-1;
    bool Vital=false;
};
