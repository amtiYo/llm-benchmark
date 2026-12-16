#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "ACTypes.h"
#include "ACChar.generated.h"

class UCameraComponent;
class UPointLightComponent;
class USceneComponent;
class USpotLightComponent;
class UStaticMeshComponent;
class UACSkinnedComponent;
class AACPlane;
class AACVehicle;
class AACIsland;
class AACPickup;

UCLASS()
class AACCharacter : public ACharacter
{
	GENERATED_BODY()
public:
	AACCharacter();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void PossessedBy(AController* NewController) override;
	virtual float TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser) override;

	bool ReceiveHit(float Amount, AACCharacter* Attacker, bool bHead, const FString& Weapon);
	void Give(EACItem Item, int32 Count, bool bForce);
	void Board(AACPlane* InPlane, int32 Seat);
	void BeginFreefall();
	void OpenChute();
	void CutChute();
	void EnterVehicle(AACVehicle* Vehicle);
	void LeaveVehicle();
	bool IsAboard() const { return bAboard; }
	void Shake(float Amount);
	void SetTrigger(bool bDown) { bFireHeld = bDown; }
	void SetAim(bool bDown) { bADSHeld = bDown; }
	void SetSprint(bool bDown) { bSprintHeld = bDown; }
	void SetCrouchHeld(bool bDown) { bCrouchHeld = bDown; }
	void SetMove(const FVector2D& Axis) { MoveAxis = Axis; }
	void SetLean(float Value) { LeanWant = Value; }
	void PressJump() { bJumpQueued = true; }
	void PressInteract() { bInteractQueued = true; }
	void PressGrenade() { bGrenadeQueued = true; }
	void PressHeal() { bHealQueued = true; }
	void PressReload() { bReloadQueued = true; }
	void PressFireMode() { bForceSemi = !bForceSemi; }
	void PressSlot(int32 Index);
	void PressLight() { bLampOn = !bLampOn; }
	void PressCut() { bCutQueued = true; }
	void PressBreath(bool bDown) { bBreathHeld = bDown; }

	FVector Eye() const;
	FVector AimDir() const;
	bool IsAlive() const { return !bDead; }
	bool IsFighting() const { return !bDead && !bDowned; }
	bool CanSee(const AACCharacter* Other) const;

	bool bBot = false;
	EACFaction Faction = EACFaction::Independent;
	int32 Squad = -1;
	FString SoldierName = TEXT("Reed Vale");
	float Health = 100.f;
	float Armor = 0.f;
	float ArmorMax = 0.f;
	bool bHelmet = false;
	bool bDowned = false;
	bool bDead = false;
	EACStance Stance = EACStance::OnFoot;
	int32 Kills = 0;

	EACItem Guns[3] = {EACItem::None, EACItem::None, EACItem::P17};
	int32 MagAmmo[3] = {0, 0, 15};
	int32 ReserveAmmo[8] = {};
	int32 Slot = 2;
	int32 Frags = 0;
	int32 Smokes = 0;
	int32 Bandages = 1;
	int32 Medkits = 0;
	EACItem Optic = EACItem::None;
	bool bSuppressor = false;
	bool bGrip = false;
	bool bForceSemi = false;

	bool bADS = false;
	bool bSprinting = false;
	float Lean = 0.f;
	float SpreadNow = 1.f;
	float Breath = 4.f;
	bool bMap = false;
	bool bInventory = false;
	FString Prompt;
	float LastHurtTime = -10.f;
	float HurtFlash = 0.f;
	float HitMarker = 0.f;
	bool bHitHead = false;
	FVector HurtDir = FVector::ForwardVector;
	float FallVelZ = 0.f;

	FVector2D MoveAxis = FVector2D::ZeroVector;
	TWeakObjectPtr<AACVehicle> Vehicle;
	TWeakObjectPtr<AACCharacter> LastAttacker;

	UCameraComponent* Camera = nullptr;
	virtual void OnMovementModeChanged(EMovementMode PrevMovementMode, uint8 PreviousCustomMode) override;

private:
	UPROPERTY()
	TObjectPtr<UACSkinnedComponent> Body;
	UPROPERTY()
	TObjectPtr<USceneComponent> ViewRig;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> ViewGun;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> ViewMag;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> ViewOptic;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> ViewSupp;
	UPROPERTY()
	TObjectPtr<UPointLightComponent> ViewFill;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> ViewArms;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> WorldGun;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Chute;
	UPROPERTY()
	TObjectPtr<USpotLightComponent> Lamp;
	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> BlockParts;

	bool bFireHeld = false;
	bool bFireWas = false;
	bool bCrouchWas = false;
	bool bADSHeld = false;
	bool bSprintHeld = false;
	bool bCrouchHeld = false;
	bool bBreathHeld = false;
	bool bJumpQueued = false;
	bool bInteractQueued = false;
	bool bGrenadeQueued = false;
	bool bHealQueued = false;
	bool bReloadQueued = false;
	bool bCutQueued = false;
	bool bLampOn = false;
	bool bReloading = false;
	bool bHealing = false;
	bool bAboard = false;
	bool bSliding = false;
	float SlideLeft = 0.f;
	float FireCD = 0.f;
	float ReloadLeft = 0.f;
	float HealLeft = 0.f;
	float SwitchLeft = 0.f;
	float SpreadHeat = 0.f;
	float RecoilPitch = 0.f;
	float RecoilYaw = 0.f;
	float KickPitch = 0.f;
	float KickYaw = 0.f;
	float Bob = 0.f;
	float SwayX = 0.f;
	float SwayY = 0.f;
	float ADSBlend = 0.f;
	float Muzzle = 0.f;
	float FootDist = 0.f;
	float ActionLock = 0.f;
	float LeanWant = 0.f;
	float BreathRecover = 0.f;
	int32 ShotIndex = 0;
	int32 Seat = 0;
	FVector PlaneRel = FVector::ZeroVector;
	FVector LookPrev = FVector::ZeroVector;
	TWeakObjectPtr<AACPlane> Plane;
	TWeakObjectPtr<AACPickup> Focused;
	float ReviveLeft = 0.f;
	TWeakObjectPtr<AACCharacter> ReviveTarget;

	void ApplyView();
	void RefreshGunMesh();
	void TickMove(float DT);
	void TickPlane(float DT);
	void TickFall(float DT);
	void TickSwim(float DT);
	void TickGun(float DT);
	void TickView(float DT);
	void Shoot();
	void Hitscan(const FVector& Origin, const FVector& Dir, float DamageScale);
	void StartReload();
	void FinishReload();
	void ThrowGrenade(bool bSmoke);
	void UseHeal();
	void Die(AACCharacter* Killer, const FString& Weapon, bool bHead);
	void LandedHard(float Speed);
	AACIsland* Island() const;
	const FACWeaponDef& Gun() const;
	int32 AmmoIndex() const;
	void Footstep();
	void TryFocus();
	void TakeFocused(bool bAutoOnly);
	bool WantAuto() const;
};
