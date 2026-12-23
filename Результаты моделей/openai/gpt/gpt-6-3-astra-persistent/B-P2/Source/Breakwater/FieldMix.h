#pragma once
#include "CoreMinimal.h"
#include "Components/SynthComponent.h"
#include "Sound/SoundGenerator.h"
#include <atomic>
#include "FieldMix.generated.h"

// A soundbank is immutable after loading. Both threads keep it alive as long
// as needed, including any final callback after the world stops ticking.
struct FSoundTake
{
    const int16* Samples=nullptr;
    int32 Frames=0,Channels=1;
    float Frequency=48000;
    float Seconds() const { return float(Frames)/Frequency; }
};
struct FAudioEvent
{
    const FSoundTake* Clip=nullptr;
    FVector3f Point=FVector3f::ZeroVector;
    float Volume=1,Pitch=1,Filter=19600,Ambience=0;
    float Wait=0,Balance=0,Offset=0;
    int32 Loop=-1;
    bool StaticPan=false,Menu=false,Music=false;
};
struct FAudioFrame
{
    FVector3f Ear=FVector3f::ZeroVector,Right=FVector3f::RightVector,Look=FVector3f::ForwardVector;
    static constexpr int32 Capacity=116;
    FAudioEvent Events[Capacity];
    int32 Count=0;
    float Room=0,Shock=0,MusicLevel=1,Volume=1;
    bool Paused=false;
};

class FAudioPass
{
    static constexpr int32 Ring=24;
    FAudioFrame Packets[Ring];
    alignas(64) std::atomic<int32> Head{0};
    alignas(64) std::atomic<int32> Tail{0};
public:
    TArray<uint8> Samples;
    TMap<FName,FSoundTake> Takes;
    bool Load();
    // Fixed single producer / single consumer queue. The real-time callback
    // never touches a UObject, waits for a lock or loads a file.
    FAudioFrame* Write()
    {
        int32 Index=Head.load(std::memory_order_relaxed);
        if((Index+1)%Ring==Tail.load(std::memory_order_acquire)) return nullptr;
        return &Packets[Index];
    }
    void Publish(){Head.store((Head.load(std::memory_order_relaxed)+1)%Ring,std::memory_order_release);}
    const FAudioFrame* Read() const
    {
        int32 Index=Tail.load(std::memory_order_relaxed);
        return Index==Head.load(std::memory_order_acquire)?nullptr:&Packets[Index];
    }
    void Release(){Tail.store((Tail.load(std::memory_order_relaxed)+1)%Ring,std::memory_order_release);}
};
using FAudioPassRef=TSharedPtr<FAudioPass,ESPMode::ThreadSafe>;

struct FVoiceHead
{
    FAudioEvent Emit;
    double Cursor=0,Rate=1;
    float Left=0,Right=0,AirL=1,AirR=1,HistoryL=0,HistoryR=0,TimeDiff=0;
    int32 Delay=0;
    bool Armed=false,Wanted=false;
    float Cost() const;
};

class FFieldMixer final:public ISoundGenerator
{
    FAudioPassRef Channel;
    float Rate=48000;
    FVoiceHead Voices[88];
    FVector3f Ear=FVector3f::ZeroVector,RightAxis=FVector3f::RightVector,Sight=FVector3f::ForwardVector;
    float Room=0,Shock=0,Music=1,Level=1,Duck=1,Peak=0,Resonance=0;
    float DampL=0,DampR=0,PreviousL=0,PreviousR=0,HighPassL=0,HighPassR=0;
    bool Paused=false;
    struct FDelayLine
    {
        float Line[4103]={};
        float Damp=0;
        int32 Index=0,Length=1;
    } Chamber[4];
    void Dispatch(const FAudioFrame& Frame);
    void RenderBlock(float* Stereo,int32 Frames);
    void Source(FVoiceHead& V,float* Stereo,float* Echo,int32 Frames);
public:
    int32 Shots=0,Dropped=0,Maximum=0;
    explicit FFieldMixer(FAudioPassRef SourceChannel,float Frequency);
    virtual int32 GetNumChannels() const override { return 2; }
    virtual int32 OnGenerateAudio(float* OutAudio,int32 NumSamples) override;
};

UCLASS(Transient)
class UFieldMixComponent : public USynthComponent
{
    GENERATED_BODY()
public:
    FAudioPassRef Channel;
    UFieldMixComponent(const FObjectInitializer& Init);
    virtual ISoundGeneratorPtr CreateSoundGenerator(const FSoundGeneratorInitParams& InParams) override;
};
