#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Components/PrimitiveComponent.h"
#include "SalTerrain.h"
#include "SalFx.generated.h"
class UPointLightComponent; class UDecalComponent; class UInstancedStaticMeshComponent; class UStaticMeshComponent; class UStaticMesh;

/** Flipbook slices of the smoke texture arrays (order must match Tools/make_mats_fx.py). */
enum class EFxSlice : uint8 { ExplBig, ExplDirt, SmokeLoop, Puff, ExplAir, DustWall, Splash, Spray, Num };
enum class EFxAdd : uint8 { Fire, Muzzle, Glow, Spark, Num };

struct FFxP
{
	FVector3f P, V; float Age, Life, S0, S1, Rot, RotV, Drag, Grav, Alpha, Emis, Shade, Stretch, Frame0, Fps; FColor C; uint8 Slice, Add, Fade; bool bLoop, bGround;
};
struct FFxVert { FVector3f P, V; float Size, Rot, Alpha, Emis, Shade, Stretch, Frame; FColor C; uint8 Slice, Add; };

UCLASS()
class USalFxComponent : public UPrimitiveComponent
{
	GENERATED_BODY()
public:
	USalFxComponent(); virtual FPrimitiveSceneProxy* CreateSceneProxy() override; virtual FBoxSphereBounds CalcBounds(const FTransform&) const override { return FBoxSphereBounds(FVector::ZeroVector, FVector(400000), 700000); }
	virtual void SendRenderDynamicData_Concurrent() override; virtual int32 GetNumMaterials() const override { return 2; } virtual UMaterialInterface* GetMaterial(int32 i) const override { return Mats[i]; } virtual void GetUsedMaterials(TArray<UMaterialInterface*>& O, bool) const override { O.Append({ Mats[0], Mats[1] }); }
	UPROPERTY() TObjectPtr<UMaterialInterface> Mats[2]; TArray<FFxVert> Out;
};

/** persistent emitter handle */
struct FFxEmitter { int32 Id = 0; uint8 Kind = 0; FVector Off = FVector::ZeroVector, P = FVector::ZeroVector, V = FVector::ZeroVector; float Scale = 1, Life = 1e9f, Acc = 0, Rate = 1; TWeakObjectPtr<USceneComponent> Attach; FLinearColor C = FLinearColor::White; };
enum EFxEmit : uint8 { EM_WreckSmoke, EM_Fire, EM_SmokeGrenade, EM_Exhaust, EM_RocketTrail, EM_Dust, EM_Flare, EM_Chimney, EM_Damage, EM_FireSmall };

UCLASS()
class ASalFx : public AActor
{
	GENERATED_BODY()
public:
	ASalFx(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; static ASalFx* Get(const UObject* C);
	// one-shots
	void Explosion(const FVector& P, float Scale, ESalSurface S, bool bAir = false); void Grenade(const FVector& P, ESalSurface S); void Impact(const FVector& P, const FVector& N, const FVector& Dir, ESalSurface S, float Cal, USceneComponent* On = nullptr); void Blood(const FVector& P, const FVector& Dir, bool bHead);
	void Muzzle(const FVector& P, const FVector& Dir, float Scale, bool bSupp, bool bFirst, const FVector& Vel); void MuzzleSmoke(const FVector& P, const FVector& Dir, float Heat); void Tracer(const FVector& A, const FVector& B, float Width, const FLinearColor& C, float Emis);
	void Dust(const FVector& P, float Scale, const FLinearColor& C, FVector V = FVector::ZeroVector); void Splash(const FVector& P, float Scale); void Collapse(const FVector& P, const FVector& Half); void Sparks(const FVector& P, const FVector& N, int32 Num, float Speed, float Size = 1.2f); void RotorWash(const FVector& P, float R, bool bWater); void Backblast(const FVector& P, const FVector& Dir, float Scale); void Ember(const FVector& P, int32 N, float R);
	void Casing(FName Mesh, const FTransform& T, const FVector& V, bool bFirst); void Decal(int32 Kind, const FVector& P, const FVector& N, float Size, USceneComponent* On = nullptr); void Light(const FVector& P, const FLinearColor& C, float Intensity, float Radius, float Life);
	void Debris(UStaticMesh* M, const FTransform& T, const FVector& V, const FVector& Spin, UMaterialInterface* Over = nullptr, float Life = 12); void DebrisAt(const FVector& P, ESalSurface S, int32 N, float Speed, const FVector& Bias);
	int32 Emit(uint8 Kind, const FVector& P, float Scale, float Life = 1e9f, USceneComponent* Attach = nullptr, FLinearColor C = FLinearColor::White); FFxEmitter* Emitter(int32 Id); void StopEmit(int32 Id);
	FFxP& Add(const FVector& P, EFxSlice S, float Size0, float Size1, float Life, float Alpha); FFxP& AddE(const FVector& P, EFxAdd A, float Size0, float Size1, float Life, float Emis);
	float SunVis(const FVector& P) const; TArray<FVector> SmokeScreens(float MinScale) const; int32 Count() const { return Ps.Num(); } FVector WindV = FVector(180, 60, 0);
private:
	void RunEmitter(FFxEmitter& E, float Dt); TArray<FFxP> Ps; TArray<FFxEmitter> Es; int32 NextId = 1; UPROPERTY() TObjectPtr<USalFxComponent> Comp; float DarkK = 1; FVector Eye = FVector::ZeroVector; struct FTr { FVector A, B; float W, E, Age; FLinearColor C; }; TArray<FTr> Trs;
	struct FLt { UPointLightComponent* L; float T, Life, I; }; TArray<FLt> Lts; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> LtPool; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> FireL; UPROPERTY() TArray<TObjectPtr<UDecalComponent>> Dec; int32 DecI = 0; UPROPERTY() TArray<TObjectPtr<UMaterialInterface>> DecM;
	struct FCase { FVector P, V, W; FQuat Q; float Age; int32 Type; bool bRest; }; TArray<FCase> Cs; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> CaseI; TArray<FName> CaseN; void TickCasings(float Dt);
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Deb; TArray<float> DebT; int32 DebI = 0; FRandomStream R;
};
