#pragma once
#include "CoreMinimal.h"
#include "Sound/SoundWaveProcedural.h"
#include "RiptideWave.generated.h"

namespace Tide {struct FBus;}

// One long-running source. The mixer is owned jointly by this sound and the game.
// No world pointers are ever accessed on the audio thread.
UCLASS(Transient)
class URiptideWave final : public USoundWaveProcedural
{
    GENERATED_BODY()
public:
    void Attach(const TSharedPtr<Tide::FBus,ESPMode::ThreadSafe>& InBus);
    virtual int32 OnGeneratePCMAudio(TArray<uint8>& OutAudio,int32 NumSamples) override;
    virtual Audio::EAudioMixerStreamDataFormat::Type GetGeneratedPCMDataFormat()const override
    {
        return Audio::EAudioMixerStreamDataFormat::Float;
    }
private:
    TSharedPtr<Tide::FBus,ESPMode::ThreadSafe> Bus;
};
