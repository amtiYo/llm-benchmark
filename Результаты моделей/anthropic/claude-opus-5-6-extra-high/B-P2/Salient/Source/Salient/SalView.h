#pragma once
#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Actor.h"
#include "SalWeapons.h"
#include "SalAnim.h"
#include "SalCombat.h"
#include "SalVehicle.h"
#include "SalView.generated.h"
class UCameraComponent; class ASalSoldier; class ASalVehicle; class USkeletalMeshComponent; class UStaticMeshComponent; class UMaterialInstanceDynamic; class USpotLightComponent; class UAudioComponent;

/** The player's eyes: first-person arms and weapon, vehicle and spectator cameras, screen feel. */
UCLASS()
class ASalView : public AActor
{
	GENERATED_BODY()
public:
	ASalView(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; UPROPERTY() TObjectPtr<UCameraComponent> Cam; TWeakObjectPtr<ASalSoldier> S;
	enum class EMode : uint8 { None, Player, Free, Spectate, Menu }; EMode Mode = EMode::None; FVector FreeP = FVector::ZeroVector; FRotator FreeR = FRotator::ZeroRotator; bool bThird = true; float Trauma = 0; float ScopeA = 0; float Zoom = 1; float HitT = -10, KillT = -10; bool bHitHead = false; float HitArmor = 0; TWeakObjectPtr<ASalSoldier> Spec; FRotator Orbit = FRotator(-14, 0, 0); FVector LookP = FVector::ZeroVector; float LookD = 0; void Shake(float K) { Trauma = FMath::Min(1.f, Trauma + K); } float Fov = 90; bool bHideGun = false; float Breath = 1; bool bHoldB = false; bool bLight = false; bool bReticle = false; void Look(FVector2D D) { Sway += D; }
private:
	void Gun(float Dt); void Vehicle(float Dt); void Screen(float Dt); void SetGun(); UStaticMeshComponent* Pt(const TCHAR* N); UPROPERTY() TObjectPtr<USkeletalMeshComponent> Arms; UPROPERTY() TMap<FName, TObjectPtr<UStaticMeshComponent>> P; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Ret; UPROPERTY() TObjectPtr<USpotLightComponent> Torch; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Rain; const FSalWeaponDef* Cur = nullptr; FName CurOpt; bool CurS = false, CurG = false, CurL = false; FVector2D Sway = FVector2D::ZeroVector, SwayV = FVector2D::ZeroVector; FVector Bob = FVector::ZeroVector; float BobT = 0, SprA = 0, LowA = 0, LandV = 0, LandP = 0, Rol = 0, KickZ = 0; FVector KickP = FVector::ZeroVector, KickV = FVector::ZeroVector; FRotator KickR = FRotator::ZeroRotator, KickRV = FRotator::ZeroRotator; float LastShot = -1; FVector CamP = FVector::ZeroVector; FRotator CamR = FRotator::ZeroRotator; float ShT = 0; float CrP = 0; float TrigA = 0; UPROPERTY() TObjectPtr<UAudioComponent> Breathe; UPROPERTY() TObjectPtr<UAudioComponent> MaskS; UPROPERTY() TObjectPtr<UAudioComponent> HeartS; UPROPERTY() TObjectPtr<UAudioComponent> AmbA; UPROPERTY() TObjectPtr<UAudioComponent> AmbB; UPROPERTY() TObjectPtr<UAudioComponent> AmbC; void Ambience(float Dt); float NextBird = 5; float VDist = 900; FVector VCam = FVector::ZeroVector; float OldFall = 0; float SmokeT = 0;
};
UCLASS()
class ASalPC : public APlayerController
{
	GENERATED_BODY()
public:
	ASalPC(); virtual void BeginPlay() override; virtual void PlayerTick(float Dt) override; UPROPERTY() TObjectPtr<ASalView> View; TWeakObjectPtr<ASalSoldier> S; void Attach(ASalSoldier* InS); void Free(bool b); bool bUi = false; void Ui(bool b); bool bMap = false, bInv = false, bPause = false, bPhoto = false; int32 Focus = -1; TWeakObjectPtr<ASalVehicle> FocusV; float HoldF = 0, HoldN = 0; FVector Marker = FVector::ZeroVector; bool bMarker = false; TSharedPtr<class SSalHud> Hud; bool bScript = false; FSalVIn* VIn(); bool bCrTog = false; float MapZoom = 1; FVector2D MapC = FVector2D::ZeroVector; bool bInvert = false; void Quit(); void ToMenu(); void Play(); float LookScale() const; int32 HoldThrow = -1;
private:
	void Foot(float Dt); void Drive(float Dt); void Interact(float Dt); FRotator VAim = FRotator::ZeroRotator;
};
