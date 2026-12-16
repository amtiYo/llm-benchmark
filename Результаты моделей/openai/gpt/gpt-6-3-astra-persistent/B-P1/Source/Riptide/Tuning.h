#pragma once
#include "TideWorld.h"
namespace Tide
{
struct FKit
{
    const TCHAR* Name;
    const TCHAR* Label;
    const TCHAR* Cue;
    uint32 Color;
    int32 Capacity;
    double Damage,Interval,SwapTime,Kick,Distance,Scatter;
};
inline const FKit Kits[]={
    {TEXT("SURGE"),TEXT("PULSE AUTO"),TEXT("surge"),0x54f8ed,30,18.5,.088,1.42,.84,292,.012},
    {TEXT("BREAKER"),TEXT("WAVE ARRAY"),TEXT("breaker"),0xffac52,8,13.2,.53,1.79,4.,98,.079},
    {TEXT("PRISM"),TEXT("LANCE BEAM"),TEXT("prism"),0xb8a2ff,6,78.,.81,1.93,3.8,620,.003},
    {TEXT("VORTEX"),TEXT("IMPLOSION"),TEXT("vortex"),0xfb744d,4,91.,.87,2.18,4.7,292,.014},
    {TEXT("LOOP"),TEXT("RETURN DISC"),TEXT("loop"),0xff6ab5,9,47.,.385,1.71,1.81,66.,.006}
};
inline const FKit& Kit(int32 Id){return Kits[FMath::Clamp(Id,0,4)];}
inline const TCHAR* Tier(int32 Grade){return Grade>=2?TEXT("SOLAR"):Grade==1?TEXT("ION"):TEXT("FIELD");}
inline uint32 Rarity(int32 Grade){return Grade>=2?0xffbe5c:Grade==1?0x87a9ff:0x7deddf;}
inline const TCHAR* VehicleName(EVehicle Vehicle)
{
    return Vehicle==EVehicle::Ray?TEXT("RAY"):Vehicle==EVehicle::Bike?TEXT("DART"):Vehicle==EVehicle::Rover?TEXT("JACKAL"):Vehicle==EVehicle::Jet?TEXT("KITE"):TEXT("MANTA");
}
inline bool HopReady(const FVehicle& Unit,double Time)
{
    return Unit.Boost>=.31&&Unit.Airborne<.043&&Time-Unit.HopAt>1.61&&Time-Unit.TouchAt>.24;
}
inline double MaxHull(EVehicle Kind){return Kind==EVehicle::Ray?244.:Kind==EVehicle::Bike?159.:Kind==EVehicle::Jet?235.:Kind==EVehicle::Boat?325.:280.;}
inline C ItemColor(const FItem& Item)
{
    if(Item.Sunken)return RGB(0x64ffe1);
    switch(Item.Type)
    {
        case ELoot::Power:return RGB(0xfcdf87);
        case ELoot::Armor:return RGB(0x5caaff);
        case ELoot::Medical:return RGB(0x91f293);
        case ELoot::Blaster:return RGB(Rarity(Item.Quality));
        default:return RGB(0xff9f40);
    }
}
inline FString ItemName(const FItem& Item)
{
    if(Item.Sunken)return TEXT("REEF CACHE");
    switch(Item.Type)
    {
        case ELoot::Power:return TEXT("POWER CELLS");
        case ELoot::Armor:return TEXT("SHIELD CORE");
        case ELoot::Medical:return TEXT("MED PATCH");
        case ELoot::Blaster:return Kit(Item.Gear).Name;
        case ELoot::Supply:return TEXT("HALCYON CACHE");
        default:return TEXT("SUPPLY CASE");
    }
}
}
