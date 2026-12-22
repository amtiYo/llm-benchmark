#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalWeapons.h"
#include "SalTerrain.h"
#include "SalCombat.generated.h"
class ASalSoldier; class ASalVehicle; class UStaticMeshComponent; class UAudioComponent;

struct FSalDamage { float Dmg = 0; FVector P = FVector::ZeroVector, Dir = FVector::ForwardVector; TWeakObjectPtr<ASalSoldier> By; FName With; uint8 Zone = 1; /*0 head 1 torso 2 limb*/ bool bBlast = false, bGas = false, bFall = false; float Dist = 0, Pen = 0; };
struct FSalProj
{
	EProj K = EProj::Bullet; FVector P, V, P0; float Age = 0, Dmg = 30, Drag = 0, Pen = 0, Life = 6, V0 = 1; TWeakObjectPtr<ASalSoldier> By; TWeakObjectPtr<ASalVehicle> From, Lock; FName With; int32 Mesh = -1, Trail = 0; bool bTracer = false, bOwn = false, bCracked = false, bRest = false; float Fuse = -1; FVector Spin = FVector::ZeroVector; FQuat Q = FQuat::Identity; FVector Aim = FVector::ZeroVector; bool bGuided = false; UAudioComponent* Snd = nullptr; float NextBounce = 0;
};
/** Bullets, rockets, shells, bombs and grenades, simulated with travel time and drop; explosions. */
UCLASS()
class ASalCombat : public AActor
{
	GENERATED_BODY()
public:
	ASalCombat(); static ASalCombat* Get(const UObject* C); virtual void Tick(float Dt) override;
	void Bullet(const FVector& P, const FVector& V, float Dmg, float Drag, float Pen, ASalSoldier* By, FName With, bool bTracer, bool bOwn, ASalVehicle* From = nullptr, EProj K = EProj::Bullet);
	FSalProj& Launch(EProj K, const FVector& P, const FVector& V, ASalSoldier* By, FName With, ASalVehicle* From = nullptr);
	void Explode(const FVector& P, float Radius, float Damage, ASalSoldier* By, FName With, float Crater = 0, const FVector& N = FVector::UpVector, AActor* Direct = nullptr, float Pen = 0);
	void Smoke(const FVector& P, float Life = 22); bool SmokeBlocks(const FVector& A, const FVector& B) const;
	/** world hit including terrain, buildings, props, vehicles; soldiers are tested separately */
	bool Ray(const FVector& A, const FVector& B, FHitResult& H, const AActor* Ign = nullptr, bool bSight = false) const; ESalSurface SurfaceOf(const FHitResult& H) const;
	void Airstrike(const FVector& P, ASalSoldier* By, int32 Kind); // 0 mortar barrage 1 gun run 2 bomb
	TArray<FSalProj> Ps; struct FSmk { FVector P; float T, R; }; TArray<FSmk> Smk; struct FDanger { FVector P; float T, R; }; TArray<FDanger> Dangers; // for bots
	struct FNoise { FVector P; float T, Loud; TWeakObjectPtr<ASalSoldier> By; bool bShot; }; TArray<FNoise> Noises; void Noise(const FVector& P, float Range, ASalSoldier* By, bool bShot);
	static FVector Lead(const FVector& From, const FVector& To, const FVector& V, float V0, float Drag, float& T);
private:
	bool StepBullet(FSalProj& B, float Dt); bool StepRocket(FSalProj& B, float Dt); bool StepGrenade(FSalProj& B, float Dt); void Impact(FSalProj& B, const FHitResult& H); void Detonate(FSalProj& B, const FVector& N, AActor* Hit); void SetMesh(FSalProj& B, FName M); void FreeMesh(FSalProj& B);
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Ms; TArray<bool> Used; struct FPend { float T; TFunction<void()> F; }; TArray<FPend> Pend; TArray<FSalProj> New; bool bIter = false;
};
