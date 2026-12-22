#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "SalWeapons.h"
#include "SalAnim.h"
#include "SalCombat.h"
#include "SalSoldier.generated.h"
class UCapsuleComponent; class USkeletalMeshComponent; class UStaticMeshComponent; class ASalVehicle; class UMaterialInstanceDynamic; class UAudioComponent;

enum class EStance : uint8 { Stand, Crouch, Prone };
enum class EMove : uint8 { Ground, Air, Swim, Freefall, Chute, Vehicle, Plane, Vault, Dead };
struct FSalInput { float Fwd = 0, Right = 0, Lean = 0; bool bSprint = false, bFire = false, bAim = false, bJump = false, bHold = false; };
struct FHitCap { FVector A, B; float R; uint8 Zone; };

/** A paratrooper: player or bot. Movement, stance, weapons, inventory, damage. */
UCLASS()
class ASalSoldier : public APawn
{
	GENERATED_BODY()
public:
	ASalSoldier(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; virtual void EndPlay(const EEndPlayReason::Type R) override;
	// ---- identity
	FString Nick; int32 Num = 0; bool bGod = false; bool bPlayer = false; int32 Kills = 0, Place = 0; float DmgDone = 0; int32 Shots = 0, Hits = 0, HeadHits = 0; float BestKill = 0, AliveT = 0;
	// ---- control
	FSalInput In; FRotator Aim = FRotator::ZeroRotator; FVector Vel = FVector::ZeroVector; EStance Stance = EStance::Stand, Want = EStance::Stand; EMove Mv = EMove::Ground; float Lean = 0, SprintA = 0, AdsA = 0, CrouchA = 0, ProneA = 0; bool bSliding = false; float SlideT = 0, Stamina = 1; float HH = 90; int32 Lod = 0; float WaterDepth = 0; float GroundT = 0; ESalSurface Ground = ESalSurface::Grass; bool bIndoor = false; float FallV = 0;
	void SetStance(EStance S); FVector Eye() const; FVector Feet() const { return GetActorLocation() - FVector(0, 0, HH); } float Speed2D() const { return Vel.Size2D(); } FVector AimDir() const { return Aim.Vector(); } void Teleport(const FVector& FeetPos, float Yaw); bool Alive() const { return Mv != EMove::Dead; } bool OnFoot() const { return Mv == EMove::Ground || Mv == EMove::Air || Mv == EMove::Swim || Mv == EMove::Vault; }
	// ---- weapons
	FSalWeapon W[3]; int32 Cur = 2, NextW = -1; EWState WS = EWState::Ready; float WSt = 0, WSd = 1; float NextShot = 0; int32 Burst = 0; bool bTrig = false; float Bloom = 0, Kick = 0; FRotator Recoil = FRotator::ZeroRotator, Punch = FRotator::ZeroRotator; int32 ShotIdx = 0; float LastShot = -100; float BoltT = 1; FSalHands Hands;
	int32 Ammo[7] = {}; int32 Frag = 0, SmokeN = 0, FlashN = 0, Bandages = 0, Medkits = 0, Plates = 0; bool bMask = false, bMaskOn = false, bNvg = false, bNvgOn = false; int32 NvgPose = -1; int32 Radio = 0; uint8 RadioKind = 0; int32 ThrowSel = 0; float FilterT = 0;
	FSalWeapon& Gun() { return W[Cur]; } const FSalWeapon& Gun() const { return W[Cur]; } bool HasGun() const { return W[Cur].Valid(); } bool Busy() const { return WS != EWState::Ready && WS != EWState::Bolt; }
	void Equip(int32 Slot, bool bInstant = false); void Reload(); void CancelAction(); void Throw(int32 Kind); void Use(int32 Kind); /*0 bandage 1 medkit 2 plate*/ void Melee(); void ToggleMode(); bool Give(const FSalWeapon& N, FSalWeapon* Old = nullptr); void CallRadio(const FVector& Target);
	float Spread() const; FTransform MuzzleWorld() const; FVector MuzzleP = FVector::ZeroVector; bool bMuzzleValid = false; float ThrowPow = 1;
	// ---- health
	float Health = 100, Armor = 0; int32 Vest = 0 /*max plates*/; int32 Helmet = 0; float Hurt = 0, Suppress = 0, Flash = 0, GasT = 0; TWeakObjectPtr<ASalSoldier> LastBy; FName LastWith; float LastHitT = -100; FVector LastHitDir = FVector::ZeroVector; float Bleed = 0;
	void Damage(const FSalDamage& D); void Die(const FSalDamage& D); void Caps(TArray<FHitCap, TInlineAllocator<16>>& O) const; bool TraceMe(const FVector& A, const FVector& B, float Grow, FVector& P, uint8& Zone, float& T) const;
	// ---- vehicles / air
	TWeakObjectPtr<ASalVehicle> Veh, LockT; int32 Seat = -1; float LockA = 0; void Enter(ASalVehicle* V, int32 S); void Leave(bool bForce = false); void Jump(const FVector& P, const FVector& V); void OpenChute(); void CutChute(); float ChuteT = 0; float ChuteYaw = 0, ChuteBank = 0;
	// ---- parts
	UPROPERTY() TObjectPtr<UCapsuleComponent> Cap; UPROPERTY() TObjectPtr<USkeletalMeshComponent> Body; UPROPERTY() TObjectPtr<UStaticMeshComponent> GunBody; UPROPERTY() TObjectPtr<UStaticMeshComponent> GunMag; UPROPERTY() TObjectPtr<UStaticMeshComponent> GunOptic; UPROPERTY() TObjectPtr<UStaticMeshComponent> GunMuz; UPROPERTY() TObjectPtr<UStaticMeshComponent> Pack; UPROPERTY() TObjectPtr<UStaticMeshComponent> Canopy; UPROPERTY() TObjectPtr<UStaticMeshComponent> Lines; UPROPERTY() TObjectPtr<UStaticMeshComponent> MaskM; UPROPERTY() TObjectPtr<UStaticMeshComponent> NvgM;
	USalAnim* Anim() const; void RefreshGun(); void SetCamo(int32 i); int32 Camo = 0; float Dist = 0; bool bSeen = false; float DeadT = 0; bool bRag = false; void Freeze();
	TFunction<void(const FSalDamage&, float /*done*/, bool /*killed*/)> OnDealt; // local player feedback
	static const TArray<ASalSoldier*>& All(); FVector BotTarget = FVector::ZeroVector;
private:
	void Move(float Dt); void MoveGround(float Dt); void MoveAir(float Dt); void MoveSwim(float Dt); void MoveSky(float Dt); void MoveFar(float Dt); bool Sweep(FVector& P, FVector D, FHitResult& H, float Shrink = 0) const; bool Floor(const FVector& P, float Down, FHitResult& H) const; bool TryVault(); void Resize(float Dt); void Weapons(float Dt); void Shoot(); void EndAction(); void Pose(float Dt); void Steps(float Dt); void Landed(float V);
	FVector VaultA, VaultB, VaultC; float VaultT = 0, VaultD = 0.5f; float StepD = 0; int32 StepN = 0; uint32 Ev = 0; UPROPERTY() TObjectPtr<UAudioComponent> WindSnd; FVector Smooth = FVector::ZeroVector; float FarT = 0; float FloorZ = 0;
};
