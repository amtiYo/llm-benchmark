#pragma once
#include "CoreMinimal.h"

enum class ESalPOI : uint8 { Airfield, Town, Harbour, Village, Base, Industrial, Radar, Farm, Lighthouse, Checkpoint, Bunkers, Frigate, CargoShip };
enum class ESalStyle : uint8 { Con, Brk, Ind, Mil, Num };
enum class ESalWeather : uint8 { ClearMorning, Noon, GoldenHour, Overcast, Rain, Mist, Night, Num };
enum class ESalRoad : uint8 { Asphalt, Gravel, Dirt, Runway };

struct FSalPOI { ESalPOI Type; FString Name; FVector Pos = FVector::ZeroVector; float Radius = 10000; float Yaw = 0; };
struct FSalRoad { TArray<FVector2D> P; TArray<float> Z; float HalfW = 350; ESalRoad Type = ESalRoad::Asphalt; };
/** A building: grid of 3 m modules. Pos = centre of the footprint at ground-floor level. */
struct FSalBuildingPlan
{
	FVector Pos = FVector::ZeroVector; float Yaw = 0; ESalStyle Style = ESalStyle::Con; uint8 NX = 3, NY = 3, Floors = 1;
	uint8 Roof = 0;			// 0 flat, 1 pitched tile, 2 pitched metal, 3 none (ruin)
	uint8 Kind = 0;			// 0 house, 1 apartment, 2 shop, 3 hall, 4 barracks, 5 bunker, 6 tower
	uint8 Ruin = 0;			// 0..255 pre-damage
	FLinearColor Tint = FLinearColor::White; int32 Seed = 0;
	float HalfX() const { return NX * 150.f; } float HalfY() const { return NY * 150.f; }
};
struct FSalProp { FName Mesh; FTransform T; FLinearColor Tint = FLinearColor::White; };
struct FSalTree { FVector3f P; float Yaw; float Scale; uint8 Type; bool bAlive = true; };
struct FSalVehicleSpawn { FName Id; FVector P; float Yaw; };
struct FSalLootSpot { FVector P; uint8 Tier; };	// 0 civil, 1 good, 2 military

/** Entire generated island. Pure data, built off the game thread. */
struct FSalWorld
{
	static constexpr int32 HN = 4096;				// height samples per side
	static constexpr float Cell = 75.f;				// cm
	static constexpr float Half = HN * Cell * 0.5f;	// 1536 m
	static constexpr int32 SN = 2048;				// splat / road map samples per side
	static constexpr float SCell = 150.f;
	static constexpr float HMin = -6000.f, HRange = 40000.f;

	int32 Seed = 0; FString Name; ESalWeather Weather = ESalWeather::ClearMorning; float SunPitch = -35, SunYaw = 40;
	TArray<uint16> H;
	TArray<FColor> Splat;	// R forest floor, G field, B worn dirt, A scorch/crater
	TArray<FColor> Road;	// R distance to centreline /8 m, G,B cos/sin of dash phase, A type (255 asphalt, 170 runway, 100 gravel, 60 dirt, 0 none)
	TArray<FSalPOI> POIs; TArray<FSalRoad> Roads; TArray<FSalBuildingPlan> Buildings; TArray<FSalProp> Props; TArray<FSalTree> Trees; TArray<FSalVehicleSpawn> Vehicles; TArray<FSalLootSpot> Loot;
	TAtomic<float> Progress { 0.f };

	void Generate(int32 InSeed);

	static FORCEINLINE float Decode(uint16 v) { return HMin + v * (HRange / 65535.f); }
	static FORCEINLINE uint16 Encode(float z) { return (uint16)FMath::Clamp(FMath::RoundToInt((z - HMin) * (65535.f / HRange)), 0, 65535); }
	FORCEINLINE float HRaw(int32 x, int32 y) const { return Decode(H[FMath::Clamp(y, 0, HN - 1) * HN + FMath::Clamp(x, 0, HN - 1)]); }
	float HeightAt(double X, double Y) const;
	FVector NormalAt(double X, double Y, float Step = 100.f) const;
	FColor SplatAt(double X, double Y) const { return Splat[SIdx(X, Y)]; }
	FColor RoadAt(double X, double Y) const { return Road[SIdx(X, Y)]; }
	static int32 SIdx(double X, double Y) { return FMath::Clamp((int32)((Y + Half) / SCell), 0, SN - 1) * SN + FMath::Clamp((int32)((X + Half) / SCell), 0, SN - 1); }
	/** true if a circle is free of buildings/props already placed */
	bool Free(const FVector2D& P, float R) const;

private:
	FRandomStream Rng; TArray<float> B; static constexpr int32 BN = 1024; static constexpr float BCell = 300.f;	// base map
	TArray<FVector4f> Blocks;	// x,y,radius
	TMultiMap<int32, int32> BlockGrid;
	void Block(const FVector2D& P, float R); static int32 BKey(double X, double Y) { return FMath::FloorToInt32(X / 2000.0) * 4096 + FMath::FloorToInt32(Y / 2000.0); }
	float BaseAt(double X, double Y) const; void BaseShape(); void Erode(int32 Drops); void PlacePOIs(); void FlattenBase(const FVector2D& C, float Yaw, float HX, float HY, float Fall, float Z, float Amount);
	void MakeRoads(); void CarveFull(); void Settle(); void Vegetation(); float Slope(double X, double Y, float D = 600) const;
	void FlattenFull(const FVector2D& C, float Yaw, float HX, float HY, float Fall, float Z);
	bool AddBuilding(FVector2D C, float Yaw, ESalStyle S, int32 NX, int32 NY, int32 Fl, int32 Roof, int32 Kind, float Pad = 150, bool bForce = false);
	void Prop(const TCHAR* M, FVector2D P, float Yaw, float BlockR = 0, FLinearColor T = FLinearColor::White, float ZOff = 0, float Scale = 1.f, bool bAlign = false);
	void Vehicle(const TCHAR* Id, FVector2D P, float Yaw, float BlockR = 400);
	void BuildTown(const FSalPOI&), BuildVillage(const FSalPOI&), BuildHarbour(const FSalPOI&), BuildAirfield(const FSalPOI&), BuildBase(const FSalPOI&), BuildIndustrial(const FSalPOI&), BuildRadar(const FSalPOI&), BuildFarm(const FSalPOI&), BuildLighthouse(const FSalPOI&), BuildCheckpoint(const FSalPOI&), BuildBunkers(const FSalPOI&);
	void AddRoad(const TArray<FVector2D>& P, float HalfW, ESalRoad T); TArray<FVector2D> FindPath(FVector2D A, FVector2D C) const;
	FLinearColor Stucco();
};
