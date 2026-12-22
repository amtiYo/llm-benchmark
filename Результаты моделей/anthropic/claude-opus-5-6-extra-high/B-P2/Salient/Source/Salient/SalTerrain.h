#pragma once
#include "CoreMinimal.h"
#include "Components/PrimitiveComponent.h"
#include "SalWorldGen.h"
#include "Chaos/HeightField.h"
#include "SalTerrain.generated.h"
class UTexture2D; class UMaterialInstanceDynamic;


UENUM() enum class ESalSurface : uint8 { Grass, Dirt, Gravel, Sand, Rock, Concrete, Wood, Metal, Water, Flesh, Glass, Asphalt };

/** GPU-displaced CDLOD terrain with live craters + Chaos heightfield collision. */
UCLASS()
class USalTerrainComponent : public UPrimitiveComponent
{
	GENERATED_BODY()
public:
	USalTerrainComponent();
	void Build(TSharedPtr<FSalWorld> InW, UMaterialInterface* Mat);
	/** dig a crater; returns true if the ground really changed */
	bool Crater(const FVector& P, float Radius, float Depth);
	void Scorch(const FVector& P, float Radius, float Amount);
	/** squash tyre/track marks into the splat */
	float HeightAt(const FVector& P) const { return W ? W->HeightAt(P.X, P.Y) : 0; }
	ESalSurface SurfaceAt(const FVector& P) const;
	/** analytic ray vs heightfield */
	bool Trace(const FVector& A, const FVector& B, FVector& Hit) const;
	void SetViewOrigin(const FVector& O);

	virtual FPrimitiveSceneProxy* CreateSceneProxy() override; virtual FBoxSphereBounds CalcBounds(const FTransform& T) const override;
	virtual int32 GetNumMaterials() const override { return 1; } virtual UMaterialInterface* GetMaterial(int32) const override;
	virtual void GetUsedMaterials(TArray<UMaterialInterface*>& Out, bool) const override;
	virtual void OnCreatePhysicsState() override; virtual void OnDestroyPhysicsState() override;
	virtual FBodyInstance* GetBodyInstance(FName, bool, int32) const override { return const_cast<FBodyInstance*>(&BodyInstance); }

	TSharedPtr<FSalWorld> W;
	UPROPERTY() TObjectPtr<UTexture2D> HeightTex; UPROPERTY() TObjectPtr<UTexture2D> NormalTex; UPROPERTY() TObjectPtr<UTexture2D> SplatTex; UPROPERTY() TObjectPtr<UTexture2D> RoadTex; UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> MID;
	static constexpr int32 Patch = 64, Levels = 6;	// 64 quads per patch; level 5 = 2048 cells
	struct FMinMax { TArray<FVector2f> L[Levels]; }; TSharedPtr<FMinMax, ESPMode::ThreadSafe> MM;
private:
	void UploadHeight(FIntRect R); void UploadSplat(FIntRect R); void BuildMinMax(); void EditCollision(FIntRect R);
	static constexpr int32 Ch = 128, NCh = FSalWorld::HN / Ch;
	struct FChunk { TRefCountPtr<Chaos::FHeightField> Geo; FBodyInstance* Body = nullptr; }; TArray<FChunk> Chunks;
};
