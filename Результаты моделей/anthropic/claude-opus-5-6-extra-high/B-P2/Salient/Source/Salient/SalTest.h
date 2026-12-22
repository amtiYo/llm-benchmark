#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "InputCoreTypes.h"
#include "SalTest.generated.h"
class ACameraActor;
/** Scripted automation: -saltest=<file with one command per line>. Used to look at and profile the game unattended. */
UCLASS()
class ASalTest : public AActor
{
	GENERATED_BODY()
public:
	ASalTest(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; static bool bActive;
	void Cam(FVector P, FRotator R, float Fov = 80);
private:
	bool Run(const FString& Line); FKey Release; bool bGod = false, bAuto = false; FRandomStream GlobR { 77 }; TArray<FString> Lines; int32 Pc = 0; float Wait = 0; bool bWaitIsland = false; UPROPERTY() TObjectPtr<ACameraActor> CamA; FString OutDir; float FpsT = 0, FpsD = 0; int32 FpsN = 0; double GpuS = 0, GtS = 0, RtS = 0; float Worst = 0; FString FpsName; TArray<float> Fr;
};
