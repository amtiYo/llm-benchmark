#pragma once
#include "FieldMix.h"
#include "Contest.h"
#include "StageSet.h"

class FRaid;

struct FAmbientMotor
{
    float Pitch=0,Last=0,Brake=0,Rev=0,Speed=0,Warning=0;
};
class FSoundscape
{
    FRaid* R=nullptr;
    UFieldMixComponent* Output=nullptr;
    FAudioPassRef Channel;
    FAudioFrame* Frame=nullptr;
    TUniquePtr<FFieldMixer> Silent;
    TArray<int16> TestBuffer;
    double Fraction=0,Rendering=0;
    FRandomStream Dice;
    float Last=0,Muted=0,Shock=0,Room=0,Roof=0,Shore=0,Canopy=0;
    float NextAir=0,NextPulse=0,NextBreath=0,Pant=0,NextFoley=0,NextHit=0,NextPing=0,NextBird=0;
    float LastWorld=0,Intensity=0,NextGust=0;
    int32 Thunder=0;
    bool Shouldered=false;
    int32 Parts=0,Impacts=0,Started=0;
    FAudioEvent NullEvent;
    TMap<FName,int32> Recent;
    TArray<FAmbientMotor> Engines;
    TSet<FName> Unknown;
    TArray<float> LastReport;
    float Uniform(float A,float B){return Dice.FRandRange(A,B);}
    FString Pick(const FString& Group,int32 Variants);
    FAudioEvent& Queue(const FString& Key,float Gain,float Pitch=1,float Pan=0,int32 Loop=-1,bool UI=false);
    FAudioEvent& Spatial(const FString& Key,FVector At,float Gain,float Range,float Pitch=1,
        float Spread=0,int32 Loop=-1,bool Delay=true,bool Test=true);
    void Respond(const FImpulse& Cue);
    void Contacts(const FImpulse& Cue);
    void Steps(const FImpulse& Cue);
    void EnginesAndFlight(float Dt);
    void Field(float Dt);
    void Weather();
    void Music(float Dt);
    void Render(float Dt);
public:
    void Begin(FRaid& Match);
    void Update(float Delta);
    void End();
};
