#pragma once

#include "CoreMinimal.h"
#include "AIController.h"
#include "ACBot.generated.h"

class AACCharacter;
class AACIsland;
class AACVehicle;
class AACPickup;

UCLASS()
class AACBotController : public AAIController
{
	GENERATED_BODY()
public:
	AACBotController();
	virtual void OnPossess(APawn* InPawn) override;
	virtual void Tick(float DeltaSeconds) override;

	FVector DropTarget = FVector::ZeroVector;
	float Skill = 1.f;

private:
	enum class EState : uint8 { Plane, Fall, Loot, Rotate, Fight, Heal, Revive, Drive };
	EState State = EState::Plane;
	TWeakObjectPtr<AACCharacter> Me;
	TWeakObjectPtr<AACCharacter> Enemy;
	TWeakObjectPtr<AACCharacter> Buddy;
	TWeakObjectPtr<AACPickup> Loot;
	TWeakObjectPtr<AACVehicle> Ride;
	FVector LastSeen = FVector::ZeroVector;
	FVector Goal = FVector::ZeroVector;
	float SeenTime = -10.f;
	float Think = 0.f;
	float Burst = 0.f;
	float Stuck = 0.f;
	float HealLock = 0.f;
	bool bJumped = false;
	TArray<FVector> Path;
	int32 PathI = 0;

	AACIsland* Island() const;
	void Perceive();
	void Decide(float DT);
	void Follow(float DT);
	void AimAndShoot(float DT);
	void Repath(const FVector& To);
	AACCharacter* VisibleEnemy() const;
	AACPickup* UsefulLoot() const;
	AACVehicle* NearbyRide() const;
	AACCharacter* DownedSquadmate() const;
};
