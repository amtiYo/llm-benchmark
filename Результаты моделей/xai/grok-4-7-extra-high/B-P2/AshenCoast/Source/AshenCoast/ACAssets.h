#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "ProceduralMeshComponent.h"
#include "ACAssets.generated.h"

class USoundAttenuation;
class UAudioComponent;
class UMaterialInstanceDynamic;
class USoundWaveProcedural;

struct FACBone
{
	FName Name;
	int32 Parent = -1;
	FVector RestPos = FVector::ZeroVector;
	FQuat RestRot = FQuat::Identity;
};

struct FACAnim
{
	int32 Frames = 0;
	float FPS = 30.f;
	TArray<FVector> Pos;
	TArray<FQuat> Rot;
};

struct FACSkinnedVert
{
	FVector Pos;
	FVector Normal;
	FVector2D UV;
	uint8 J[4] = {0, 0, 0, 0};
	uint8 W[4] = {255, 0, 0, 0};
};

struct FACSkinnedSection
{
	FName Name;
	int32 FirstIndex = 0;
	int32 IndexCount = 0;
};

struct FACSkinnedMesh
{
	TArray<FACSkinnedVert> Verts;
	TArray<uint32> Indices;
	TArray<FACSkinnedSection> Sections;
	TArray<FACBone> Bones;
	TArray<FTransform> InvBind;
	TMap<FName, FACAnim> Anims;
	void BuildInvBind();
	bool Sample(FName Anim, float Time, bool bLoop, TArray<FTransform>& OutLocal) const;
};

UCLASS()
class UACSkinnedComponent : public UProceduralMeshComponent
{
	GENERATED_BODY()
public:
	UACSkinnedComponent(const FObjectInitializer& ObjectInitializer);
	void UseMesh(const FACSkinnedMesh* InMesh);
	void SetLocomotion(float SpeedCm, bool bCrouch, bool bAir, float AimYaw, float AimPitch, float DT, bool bDead);
	FTransform BoneWorld(FName Name) const;
	bool HasMesh() const { return Mesh && Mesh->Verts.Num() > 0; }
	void Paint(const FLinearColor& Tint);

private:
	const FACSkinnedMesh* Mesh = nullptr;
	TArray<FTransform> Local;
	TArray<FTransform> Global;
	TArray<FVector> SkinnedPos;
	TArray<FVector> SkinnedNorm;
	struct FSec
	{
		TArray<int32> Source;
		TArray<FVector> Pos;
		TArray<FVector> Norm;
		TArray<FVector2D> UV;
		TArray<FLinearColor> Color;
		TArray<FProcMeshTangent> Tan;
		TArray<int32> Tris;
		FName Mat;
	};
	TArray<FSec> Secs;
	float Time = 0.f;
	float Accum = 0.f;
	bool bReady = false;
	void RebuildSections();
	void Skin(float DT, float Speed, bool bCrouch, bool bAir, float AimYaw, float AimPitch, bool bDead);
};

UCLASS()
class UACAssets : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	static UACAssets* Get(const UObject* Context);

	UStaticMesh* GetMesh(const FString& Name, bool bCollision = true);
	const FACSkinnedMesh* GetSoldier();
	UMaterialInterface* Master() const { return MMaster; }
	UMaterialInterface* Terrain() const { return MTerrain; }
	UMaterialInterface* Water() const { return MWater; }
	UMaterialInterface* Foliage() const { return MFoliage; }
	UMaterialInterface* Glass() const { return MGlass; }
	UMaterialInterface* Emissive() const { return MEmissive; }
	UMaterialInterface* Zone() const { return MZone; }
	UMaterialInterface* Resolve(FName Slot, const FLinearColor& Tint = FLinearColor::White, float Metallic = 0.f, float Rough = 0.6f, float UV = 1.f);
	UTexture2D* TextureNamed(const FString& Name) const;
	UPROPERTY()
	TObjectPtr<UTexture2D> LeafTex;
	UPROPERTY()
	TObjectPtr<UTexture2D> ScopeTex;
	UPROPERTY()
	TObjectPtr<UTexture2D> CamoTex;
	UPROPERTY()
	TObjectPtr<UTexture2D> WeaponFlat;
	UPROPERTY()
	TObjectPtr<UTexture2D> MiniMap;

	void PlayAt(const FString& Name, const FVector& Loc, float Volume = 1.f, float Pitch = 1.f, float Range = 2500.f);
	void Play2D(const FString& Name, float Volume = 1.f, float Pitch = 1.f);
	UAudioComponent* AttachLoop(const FString& Name, USceneComponent* Parent, float Volume = 1.f);

	void SetMiniMap(UTexture2D* Tex) { MiniMap = Tex; }

private:
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MMaster;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MTerrain;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MWater;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MFoliage;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MGlass;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MEmissive;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MZone;
	UPROPERTY()
	TObjectPtr<UMaterialInterface> MDefault;
	UPROPERTY()
	TObjectPtr<USoundAttenuation> AttenGun;
	UPROPERTY()
	TObjectPtr<USoundAttenuation> AttenFar;
	UPROPERTY()
	TObjectPtr<USoundAttenuation> AttenClose;

	UPROPERTY()
	TMap<FString, TObjectPtr<UStaticMesh>> Meshes;
	UPROPERTY()
	TMap<FString, TObjectPtr<UTexture2D>> Textures;
	UPROPERTY()
	TMap<FString, TObjectPtr<UMaterialInstanceDynamic>> Solids;

	TMap<FString, TArray<uint8>> Waves;
	FACSkinnedMesh Soldier;
	bool bSoldierReady = false;

	UTexture2D* MakeSolidTex(int32 N, FColor Color);
	UTexture2D* MakeCamo();
	UTexture2D* MakeLeaf();
	UTexture2D* MakeScope();
	void LoadTextures();
	void LoadWaves();
	bool LoadAcmesh(const FString& Path, FACSkinnedMesh& Out) const;
	bool LoadAnim(const FString& Path, FACAnim& Out) const;
	UStaticMesh* BuildStatic(const FACSkinnedMesh& Src, bool bCollision);
	UStaticMesh* FallbackMesh(const FString& Name, bool bCollision);
	USoundWaveProcedural* MakeWave(const FString& Name, bool bLoop);
	TArray<TSharedPtr<TArray<uint8>>> LoopBuffers;
};
