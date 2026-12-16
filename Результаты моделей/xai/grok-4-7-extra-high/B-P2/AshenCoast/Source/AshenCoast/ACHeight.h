#pragma once

#include "CoreMinimal.h"
#include "ACMath.h"
#include "ACTypes.h"

struct FACPOISite
{
	EACPOI Kind = EACPOI::Camp;
	FVector Location = FVector::ZeroVector;
	float Yaw = 0.f;
	float PadHeight = 0.f;
	FName Label;
};

struct FACHeightfield
{
	void Reset();
	float Sample(float X, float Y) const;
	FVector Normal(float X, float Y) const;
	EACSurface SurfaceAt(float X, float Y) const;
	float SlopeZ(float X, float Y) const;
	void SetHeight(int32 X, int32 Y, float H);
	void SetSurface(int32 X, int32 Y, EACSurface S);
	void FlattenDisk(float CX, float CY, float Radius, float Feather, float TargetZ);
	void PaintRoad(float AX, float AY, float BX, float BY, float HalfWidth);
	void Carve(float CX, float CY, float Radius, float Depth);
	bool InOcean(float X, float Y) const;
	int32 Index(int32 X, int32 Y) const { return Y * AC::HeightRes + X; }

	TArray<float> Heights;
	TArray<uint8> Surfaces;
};

void ACBuildIsland(FACHeightfield& Out, int32 Seed, TArray<FACPOISite>& POIs, TArray<TArray<FVector>>& Roads);
