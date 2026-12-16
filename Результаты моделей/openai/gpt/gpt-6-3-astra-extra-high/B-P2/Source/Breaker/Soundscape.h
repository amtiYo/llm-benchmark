#pragma once
#include "CoreMinimal.h"

class AActor;
class UAudioComponent;
struct FBreakerMixer;

// Game-thread API. Gain is linear. Optional pan and range place sounds in
// the horizontal sound field. Distance rolls off highs without changing gain.
struct FSoundscape
{
    static bool CheckBank();
    void Init(AActor* Owner);
    ~FSoundscape();
    void Play(int id, float volume = 1, float pitch = 1, float pan = 0, float distance = 0);
    void Loop(int id, float volume, float pitch = 1, float pan = 0, float distance = 0);
    void SetMuted(bool muted);

  private:
    TSharedPtr<FBreakerMixer, ESPMode::ThreadSafe> Mix;
    TWeakObjectPtr<UAudioComponent> Voice;
};
