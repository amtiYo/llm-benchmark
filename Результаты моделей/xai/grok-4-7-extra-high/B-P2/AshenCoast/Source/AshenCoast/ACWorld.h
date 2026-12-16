#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ACHeight.h"
#include "ACWorld.generated.h"

class AACCharacter;
class AACVehicle;
class UProceduralMeshComponent;
class UHierarchicalInstancedStaticMeshComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;
class UAudioComponent;
class UPointLightComponent;

UCLASS()
class AACPiece : public AActor
{
	GENERATED_BODY()
public:
	AACPiece();
	void Init(UStaticMesh* Mesh, const FVector& Scale, FName Slot, const FLinearColor& Tint, float InHP, bool bInWall, bool bInRoof);
	bool Hurt(float Amount);
	bool IsDead() const { return bDead; }

	float HP = 100.f;
	float MaxHP = 100.f;
	bool bWall = false;
	bool bRoof = false;
	bool bDead = false;
	FName Slot = TEXT("Concrete");
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Mesh;
};

UCLASS()
class AACPickup : public AActor
{
	GENERATED_BODY()
public:
	AACPickup();
	void Init(EACItem InItem, int32 InCount);
	virtual void Tick(float DT) override;

	EACItem Item = EACItem::None;
	int32 Count = 1;
	float Phase = 0.f;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Mesh;
};

UCLASS()
class AACProjectile : public AActor
{
	GENERATED_BODY()
public:
	AACProjectile();
	void Launch(const FVector& Origin, const FVector& Dir, float Speed, float InDamage, float InSplash, float InGravity, EACItem InWeapon, AActor* InOwner, bool bInGrenade, bool bInSmoke, float InFuse);
	virtual void Tick(float DT) override;

private:
	FVector Vel = FVector::ZeroVector;
	float Damage = 0.f;
	float Splash = 0.f;
	float Gravity = 0.f;
	float Fuse = 0.f;
	bool bGrenade = false;
	bool bSmoke = false;
	bool bArmed = false;
	EACItem Weapon = EACItem::None;
	TWeakObjectPtr<AActor> OwnerActor;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Mesh;
	void Detonate();
};

UCLASS()
class AACTracer : public AActor
{
	GENERATED_BODY()
public:
	AACTracer();
	void Fire(const FVector& Start, const FVector& End, const FLinearColor& Color);
	virtual void Tick(float DT) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	FVector A = FVector::ZeroVector;
	FVector B = FVector::ZeroVector;
	float Age = 0.f;
	float Life = 0.12f;
	bool bCounted = false;
	UPROPERTY()
	TObjectPtr<UStaticMeshComponent> Mesh;
};

UCLASS()
class AACPlane : public AActor
{
	GENERATED_BODY()
public:
	AACPlane();
	void Launch(const FVector& From, const FVector& To, float InSpeed);
	virtual void Tick(float DT) override;
	FVector SeatLocal(int32 Index) const;
	FVector Velocity = FVector::ZeroVector;
	bool bAirborne = false;

private:
	FVector Start = FVector::ZeroVector;
	FVector Finish = FVector::ZeroVector;
	float Speed = 8000.f;
	float Traveled = 0.f;
	float Length = 1.f;
	float PropAngle = 0.f;
	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> Props;
	void BuildShell();
};

UCLASS()
class AACIsland : public AActor
{
	GENERATED_BODY()
public:
	AACIsland();
	virtual void BeginPlay() override;
	virtual void Tick(float DT) override;

	void StartGenerate(int32 InSeed);
	bool IsReady() const { return Stage >= 100; }
	float Progress() const;
	FString StatusLine() const;

	float GroundZ(float X, float Y) const;
	float WaterAt(float X, float Y) const;
	EACSurface SurfaceAt(float X, float Y) const;
	bool IsDeepWater(float X, float Y) const;
	FVector SuggestZone() const;

	void Explode(const FVector& Loc, float Radius, float Damage, AActor* Instigator, const FString& Weapon, bool bCrater);
	void AddSmoke(const FVector& Loc, float Radius, float Seconds);
	bool SmokeBlocks(const FVector& A, const FVector& B) const;
	void ReportNoise(const FVector& Loc, float Radius, AActor* Source);
	void SetPing(const FVector& Loc);
	void NotifyBroken(AACPiece* Piece, const FVector& At);

	bool FindPath(const FVector& From, const FVector& To, TArray<FVector>& Out) const;

	const TArray<FACPOISite>& Sites() const { return POIs; }
	UTexture2D* MapTexture() const { return MapTex; }
	AACPlane* GetPlane() const { return Plane; }
	int32 GetSeed() const { return Seed; }
	EACWeather GetWeather() const { return Weather; }

	FVector ZoneCenter = FVector::ZeroVector;
	float ZoneRadius = 110000.f;
	float ZoneTarget = 110000.f;

	struct FHeard
	{
		FVector Loc = FVector::ZeroVector;
		float Radius = 0.f;
		float Time = 0.f;
		TWeakObjectPtr<AActor> Source;
	};
	TArray<FHeard> Noises;

	UPROPERTY()
	TArray<TObjectPtr<AACPiece>> Pieces;
	UPROPERTY()
	TArray<TObjectPtr<AACPickup>> Pickups;
	UPROPERTY()
	TArray<TObjectPtr<AACVehicle>> Vehicles;

	AACPickup* SpawnLoot(const FVector& Loc, EACItem Item, int32 Count);
	AACVehicle* SpawnVehicle(const FVector& Loc, float Yaw, uint8 Kind);
	void StartPlane();
	FVector PlaneStart = FVector::ZeroVector;
	FVector PlaneEnd = FVector::ZeroVector;

private:
	FACHeightfield Height;
	TArray<FACPOISite> POIs;
	TArray<TArray<FVector>> Roads;
	int32 Seed = 1;
	int32 Stage = 0;
	int32 Cursor = 0;
	EACWeather Weather = EACWeather::Clear;

	UPROPERTY()
	TArray<TObjectPtr<UProceduralMeshComponent>> Chunks;
	TArray<int32> ChunkX;
	TArray<int32> ChunkY;
	UPROPERTY()
	TObjectPtr<UProceduralMeshComponent> Ocean;
	UPROPERTY()
	TObjectPtr<UProceduralMeshComponent> ZoneWall;
	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> TerrainMID;
	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> WaterMID;
	UPROPERTY()
	TObjectPtr<UMaterialInstanceDynamic> ZoneMID;
	UPROPERTY()
	TObjectPtr<UTexture2D> MapTex;
	UPROPERTY()
	TObjectPtr<AACPlane> Plane;
	UPROPERTY()
	TObjectPtr<UAudioComponent> WindAudio;
	UPROPERTY()
	TObjectPtr<UAudioComponent> OceanAudio;
	UPROPERTY()
	TArray<TObjectPtr<UHierarchicalInstancedStaticMeshComponent>> Foliage;

	struct FSmoke { FVector Loc; float Radius; float Until; };
	TArray<FSmoke> Smokes;
	struct FShell { FVector Loc; float When; };
	TArray<FShell> Shells;
	float SupplyLeft = 95.f;
	UPROPERTY()
	TArray<TObjectPtr<UStaticMeshComponent>> DropMeshes;
	TArray<FVector> DropXY;
	TArray<float> DropZ;
	float ShellLeft = 12.f;
	int32 Debris = 0;
	float VisTimer = 0.f;
	float Fps = 60.f;
	int32 Quality = 1;
	float QualityHold = 0.f;
	bool bClouds = true;
	float BuiltZone = -1.f;

	TWeakObjectPtr<AActor> SunActor;
	TWeakObjectPtr<AActor> SkyLightActor;
	TWeakObjectPtr<AActor> FogActor;
	TWeakObjectPtr<AActor> CloudActor;
	UPROPERTY()
	TObjectPtr<AActor> PingBeam;
	float PingUntil = 0.f;

	void BuildSky();
	void ApplyWeather();
	void BuildOcean();
	void BuildChunk(int32 CX, int32 CY);
	void RebuildChunkAt(float X, float Y);
	void DressFoliage();
	void DressPlaces();
	void BuildMinimap();
	void UpdateZoneWall();
	void TickShells(float DT);
	void TickSupply(float DT);
	void TickQuality(float DT);
	void CullChunks();
	AACPiece* AddBox(const FVector& Center, const FVector& Size, const FRotator& Rot, FName Slot, const FLinearColor& Tint, float HP, bool bWall, bool bRoof);
	void PlacePOI(const FACPOISite& Site, FRandomStream& Rng);
};

AACIsland* ACFindIsland(const UObject* Context);
