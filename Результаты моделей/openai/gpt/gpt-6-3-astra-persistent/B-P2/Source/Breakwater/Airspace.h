#pragma once
#include "CoreMinimal.h"

struct FTrackReturn
{
    FVector Point;
    int32 Id,Kind;
    float At;
    bool Above=false;
};

struct FReconFlight
{
    static constexpr float Range=18700.f,Orbit=16300.f,Speed=3560.f;
    static constexpr float Approach=5.1f,Turn=16.48f,Departure=8.42f;
    static constexpr float Life=Approach+Turn+Departure,OnAir=19.58f;
    FVector Center=FVector::ZeroVector,Position=FVector::ZeroVector,Velocity=FVector::ZeroVector;
    FRotator Rotation=FRotator::ZeroRotator;
    float Course=0,Altitude=0,Radius=Range,Strength=94,Started=0,Next=0,Last=-100,LostAt=-100,TrailAt=-100;
    int32 Requested=-1,Serial=0,Hunter=-1,Sweeps=0;
    bool Warning=false;
    TArray<FTrackReturn> Returns;
    FTransform Path(float T) const;
    FTransform Pose() const;
    bool Active(float At) const {return Strength>0 && At-Started<OnAir;}
};
struct FCargoFlight
{
    FVector Goal=FVector::ZeroVector,Position=FVector::ZeroVector;
    float Release=0,Heading=0,Height=0,Descent=0,GroundAt=-1,OpenAt=-1;
    int32 Number=0,Anchor=-1,Volume=-1,Supply=-1;
    bool Deployed=false,Inbound=false;
    FVector Bundle(float T) const;
    FTransform Aircraft(float T) const;
    FTransform Pose() const { return FTransform(FRotator(0,Heading,0),Position); }
};
struct FAirspace
{
    TArray<FReconFlight> Scouts;
    TArray<FCargoFlight> Cargo;
    float NextSupply=53.f;
    int32 Collected=0;
    FRandomStream Weather;
    float HostileUntil=-100,Spotted=-100,NextBot=55,Knockdown=-100;
    int32 Serial=0,Reports=0,Down=0;
    const FReconFlight* Support(int Id,float Time) const
    {
        for(const auto& Run:Scouts) if(Id==Run.Requested && Run.Active(Time)) return &Run;
        return nullptr;
    }
};
