#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalWorldGen.h"
#include "SalWeapons.h"
#include "SalInst.h"
#include "SalCombat.h"
#include "SalMatch.generated.h"
class ASalSoldier; class ASalVehicle; class ASalBots; class UStaticMeshComponent; class UPointLightComponent; class UAudioComponent; class UMaterialInstanceDynamic; struct FSalVGun;

enum class EItem : uint8 { Weapon, Ammo, Vest, Helmet, Plate, Bandage, Medkit, Frag, Smoke, Flash, Mask, Nvg, Radio, Optic, Supp, Grip, Laser, Num };
struct FSalItem { EItem K = EItem::Ammo; FSalWeapon W; ECal Cal = ECal::C556; int32 N = 1; FName Opt; FVector P = FVector::ZeroVector; float Yaw = 0; uint8 Tier = 0; bool bOn = true; TArray<FSalInstRef, TInlineAllocator<2>> R; int32 Id = 0; bool bDeath = false; };
struct FSalFeed { FString A, B, W; bool bHead = false, bYou = false, bYouDead = false; float T = 0; };
struct FSalOpts { float Sens = 1, AdsSens = 0.85f, Fov = 90, Master = 0.9f, Music = 0.6f, Bright = 1; int32 Quality = 2, Skill = 1, Weather = -1, Bots = 63, Seed = 0; bool bInvert = false, bHoldAds = true, bHoldCrouch = false, bBlood = true, bShake = true; int32 Wins = 0, Kills = 0, Matches = 0, BestKills = 0; void Load(); void Save() const; };

UCLASS()
class ASalMatch : public AActor
{
	GENERATED_BODY()
public:
	ASalMatch(); static ASalMatch* Get(const UObject* C); virtual void Tick(float Dt) override;
	enum class EPh : uint8 { None, Plane, Play, Over }; EPh Ph = EPh::None; void Start(TSharedPtr<FSalWorld> W, bool bSkipPlane = false); float T = 0, PlayT = 0; TSharedPtr<FSalWorld> W; TArray<TWeakObjectPtr<ASalSoldier>> Men; UPROPERTY() TObjectPtr<ASalSoldier> Me; UPROPERTY() TObjectPtr<ASalBots> Bots; int32 Alive = 0; bool bWon = false, bOut = false, bWatch = false; TWeakObjectPtr<ASalSoldier> Winner, Killer; FVector ViewP = FVector::ZeroVector, ViewD = FVector::ForwardVector; static FSalOpts Opt;
	// ---- zone
	struct FZone { FVector2D C0, C1, C; float R0 = 190000, R1 = 190000, R = 190000; int32 Stage = -1; float Wait = 0, Shrink = 0, Clock = 0; bool bMoving = false; float Dps = 1; } Z; bool InGas(const FVector& P) const { return Ph == EPh::Play && FVector2D::DistSquared(FVector2D(P), Z.C) > (double)Z.R * Z.R; } float ZoneLeft() const { return Z.bMoving ? Z.Shrink - Z.Clock : Z.Wait - Z.Clock; }
	// ---- plane
	FVector PlaneP, PlaneV; float PlaneYaw = 0; float GreenT = 34, EndT = 80; bool bGreen = false; float RampA = 0; struct FJump { float T; int32 Slot; FVector2D Land; bool bGone = false; float Walk = 0; }; TArray<FJump> Jumps; FVector MyLocal = FVector(-150, 0, 0); FTransform PlaneT() const { return FTransform(FRotator(PlaneTilt.Pitch, PlaneYaw, PlaneTilt.Roll), PlaneP); } FRotator PlaneTilt = FRotator::ZeroRotator; void PlayerJump(); FVector2D PathA, PathB;
	// ---- loot
	TArray<FSalItem> Items; int32 AddItem(FSalItem I); void RemoveItem(int32 i); void ItemsNear(const FVector& P, float R, TArray<int32>& O) const; bool Take(ASalSoldier* S, int32 i); static FString ItemName(const FSalItem& I); bool Useful(const ASalSoldier* S, const FSalItem& I, float* Score = nullptr) const; void DropAll(ASalSoldier* S); static const TCHAR* RadioName(int32 k); FSalItem RandomItem(FRandomStream& R, int32 Tier) const;
	// ---- events
	bool DamageOn() const { return Ph == EPh::Play || Ph == EPh::Over; } void OnPlayerShot(const FSalWeaponDef& D); void OnVehicleShot(const FSalVGun& G); void OnExplosion(const FVector& P, float S); void OnDeath(ASalSoldier* S, const FSalDamage& D); void OnWreck(ASalVehicle* V, ASalSoldier* By); void Flyover(const FVector& T, ASalSoldier* By, int32 Kind); void Supply(const FVector2D& P); TArray<FSalFeed> Feed; TFunction<void(float)> OnShake; TFunction<void(const FSalWeaponDef&)> OnShot; TFunction<void(const FSalVGun&)> OnVShot; float UavT = 0; struct FMsg { FString T; float A; int32 K; }; TArray<FMsg> Msgs; void Say(const FString& S, int32 K = 0) { Msgs.Add({ S, 0, K }); } TArray<FVector> SupplyP; struct FCrate { FVector P; float V; bool bLand; UStaticMeshComponent* A; UStaticMeshComponent* B; int32 Em; float G; }; TArray<FCrate> Crates; int32 Placed = 0; float MatchLen = 0; float CamShake = 0;
private:
	void Loot(); void Plane(float Dt); void ZoneTick(float Dt); void NextZone(); void Fly(float Dt); void Lods(); UStaticMeshComponent* Part(FName M, USceneComponent* P, const FVector& L); UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> PlaneC; UPROPERTY() TObjectPtr<USceneComponent> PlaneRoot; UPROPERTY() TObjectPtr<UStaticMeshComponent> Ramp; UPROPERTY() TObjectPtr<UStaticMeshComponent> Door; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Props; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lamps; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Jl; UPROPERTY() TObjectPtr<UAudioComponent> Eng; UPROPERTY() TObjectPtr<UAudioComponent> Wind; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Gas; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> GasM; TArray<FVector> Stand; TArray<FVector> Sit; TArray<float> SitY; TMap<int64, TArray<int32>> Hash; static int64 HK(const FVector& P) { return ((int64)FMath::FloorToInt(P.X / 800) << 32) ^ (uint32)FMath::FloorToInt(P.Y / 800); } FRandomStream R; uint32 Said = 0; float NextSup = 0; int32 SupN = 0; float GasDmg = 0; FVector RampP; float RampOpen = 18, DoorOpen = 32;
	struct FFly { int32 Kind; FVector P, V, T; float Age; TWeakObjectPtr<ASalSoldier> By; UStaticMeshComponent* M; bool bDone; float Acc; UAudioComponent* S; bool bVo; }; TArray<FFly> Flys; float MusicV = 0; UPROPERTY() TObjectPtr<UAudioComponent> Mus; void Music(const TCHAR* N, float V); FString MusN; void DropPlane();
};
