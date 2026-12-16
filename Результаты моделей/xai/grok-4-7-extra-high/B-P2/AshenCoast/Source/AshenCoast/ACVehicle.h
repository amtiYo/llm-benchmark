#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ACVehicle.generated.h"

class AACCharacter;
class UStaticMeshComponent;
class UCameraComponent;
class UAudioComponent;

UENUM()
enum class EACVehicle : uint8
{
	Truck,
	Boat,
	Heli
};

UCLASS()
class AACVehicle : public AActor
{
	GENERATED_BODY()
public:
	AACVehicle();
	void Init(EACVehicle InKind, float Yaw);
	virtual void Tick(float DT) override;

	void Drive(float Throttle, float Steer, bool bBrake, float DT, const FRotator& Look);
	bool CanEnter() const { return !Driver.IsValid() && HP > 0.f && !bBurning; }
	void SetDriver(AACCharacter* Who);
	void ClearDriver();
	FVector SeatWorld() const;
	EACVehicle Kind = EACVehicle::Truck;
	float HP = 800.f;
	float Fuel = 1.f;

	UCameraComponent* Cam = nullptr;

private:
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Hull;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> ExtraA;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> ExtraB;
	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> Wheels;
	UPROPERTY()
	TObjectPtr<UAudioComponent> Engine;
	TWeakObjectPtr<AACCharacter> Driver;

	FVector Vel = FVector::ZeroVector;
	float WheelSpin = 0.f;
	float Rotor = 0.f;
	float Collective = 0.55f;
	float Roll = 0.f;
	bool bBurning = false;
	float BurnTime = 0.f;
	float Susp[4] = {0, 0, 0, 0};

	void Blow();
	UStaticMeshComponent* AddMesh(const FString& Name, const FVector& Loc, const FRotator& Rot, const FVector& Scale, bool bCollide);
};
