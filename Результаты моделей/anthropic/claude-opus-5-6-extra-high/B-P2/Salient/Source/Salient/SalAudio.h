#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalAudio.generated.h"
class UAudioComponent; class USoundAttenuation; class USoundWave; class USoundClass; class USoundSubmix;

/** Sound playback: variations, distance layers, speed-of-sound delay, occlusion muffling, voice budget, loops, radio voice queue. */
UCLASS()
class ASalAudio : public AActor
{
	GENERATED_BODY()
public:
	ASalAudio(); static ASalAudio* Get(const UObject* C); virtual void Tick(float Dt) override; virtual void BeginPlay() override;
	/** positional one-shot; Base is the name without _NN. Range = audible distance in cm. bDelay = arrives at the speed of sound */
	static void At(const UObject* C, FName Base, const FVector& P, float Vol = 1, float Pitch = 1, float Range = 6000, bool bDelay = false, int32 Prio = 1);
	static void UI(const UObject* C, FName Base, float Vol = 1, float Pitch = 1);
	/** full gun report: close layer, tail, distant layer, all depending on the distance to the listener */
	static void Gun(const UObject* C, FName Fire, FName Far, const FVector& P, float Loud, bool bOwn, bool bIndoor, float Pitch = 1);
	static void Explosion(const UObject* C, const FVector& P, float Scale, bool bWater = false);
	static UAudioComponent* Loop(const UObject* C, FName Name, USceneComponent* On, float Range, float Vol = 1); static UAudioComponent* Loop2D(const UObject* C, FName Name, float Vol = 0);
	static void Say(const UObject* C, FName Line, float Delay = 0, int32 Prio = 1); // radio
	FName Saying; float SayT = -100, SayLen = 0; float MasterVol = 1, Deaf = 0; bool bForest = false; bool bMuffled = false;
private:
	USoundWave* Pick(FName Base); UAudioComponent* Fire(USoundWave* W, const FVector& P, float Vol, float Pitch, float Range, bool b2D, int32 Prio, float LPF = 20000); USoundAttenuation* Att(float Range);
	TMap<FName, TArray<TWeakObjectPtr<USoundWave>>> Bank; TMap<FName, int32> Last; UPROPERTY() TMap<int32, TObjectPtr<USoundAttenuation>> Atts; UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Pool; TArray<int32> Prio; TArray<float> Started;
	struct FDel { FName B; FVector P; float Vol, Pitch, Range, T, LPF; int32 Prio; bool b2D; }; TArray<FDel> Dels; struct FSay { FName L; float T; int32 Prio; }; TArray<FSay> Says; float SayBusy = 0; FVector Ear = FVector::ZeroVector; FVector EarF = FVector::ForwardVector;
};
