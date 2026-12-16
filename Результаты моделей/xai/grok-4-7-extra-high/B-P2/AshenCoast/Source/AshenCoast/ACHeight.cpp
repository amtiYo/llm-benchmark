#include "ACHeight.h"
#include "ACMath.h"

void FACHeightfield::Reset()
{
	Heights.SetNumUninitialized(AC::HeightRes * AC::HeightRes);
	Surfaces.SetNumUninitialized(AC::HeightRes * AC::HeightRes);
	for (int32 i = 0; i < Heights.Num(); ++i)
	{
		Heights[i] = -800.f;
		Surfaces[i] = uint8(EACSurface::Deep);
	}
}

static void ToGrid(float X, float Y, float& FX, float& FY)
{
	FX = FMath::Clamp((X + AC::MapHalf) / AC::MapSize, 0.f, 0.9999f) * float(AC::HeightRes - 1);
	FY = FMath::Clamp((Y + AC::MapHalf) / AC::MapSize, 0.f, 0.9999f) * float(AC::HeightRes - 1);
}

float FACHeightfield::Sample(float X, float Y) const
{
	if (Heights.Num() == 0)
	{
		return 0.f;
	}
	float FX, FY;
	ToGrid(X, Y, FX, FY);
	const int32 X0 = FMath::Clamp(FMath::FloorToInt(FX), 0, AC::HeightRes - 2);
	const int32 Y0 = FMath::Clamp(FMath::FloorToInt(FY), 0, AC::HeightRes - 2);
	const float TX = FX - X0;
	const float TY = FY - Y0;
	const float A = Heights[Index(X0, Y0)];
	const float B = Heights[Index(X0 + 1, Y0)];
	const float C = Heights[Index(X0, Y0 + 1)];
	const float D = Heights[Index(X0 + 1, Y0 + 1)];
	return FMath::Lerp(FMath::Lerp(A, B, TX), FMath::Lerp(C, D, TX), TY);
}

FVector FACHeightfield::Normal(float X, float Y) const
{
	const float E = 200.f;
	const float L = Sample(X - E, Y);
	const float R = Sample(X + E, Y);
	const float U = Sample(X, Y + E);
	const float D = Sample(X, Y - E);
	return FVector(L - R, D - U, 2.f * E).GetSafeNormal();
}

float FACHeightfield::SlopeZ(float X, float Y) const
{
	return Normal(X, Y).Z;
}

EACSurface FACHeightfield::SurfaceAt(float X, float Y) const
{
	if (Surfaces.Num() == 0)
	{
		return EACSurface::Grass;
	}
	float FX, FY;
	ToGrid(X, Y, FX, FY);
	const int32 X0 = FMath::Clamp(FMath::RoundToInt(FX), 0, AC::HeightRes - 1);
	const int32 Y0 = FMath::Clamp(FMath::RoundToInt(FY), 0, AC::HeightRes - 1);
	return EACSurface(Surfaces[Index(X0, Y0)]);
}

void FACHeightfield::SetHeight(int32 X, int32 Y, float H)
{
	if (X >= 0 && Y >= 0 && X < AC::HeightRes && Y < AC::HeightRes)
	{
		Heights[Index(X, Y)] = H;
	}
}

void FACHeightfield::SetSurface(int32 X, int32 Y, EACSurface S)
{
	if (X >= 0 && Y >= 0 && X < AC::HeightRes && Y < AC::HeightRes)
	{
		Surfaces[Index(X, Y)] = uint8(S);
	}
}

void FACHeightfield::FlattenDisk(float CX, float CY, float Radius, float Feather, float TargetZ)
{
	const float Reach = Radius + Feather;
	const int32 MinX = FMath::Clamp(FMath::FloorToInt((CX - Reach + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 MaxX = FMath::Clamp(FMath::CeilToInt((CX + Reach + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 MinY = FMath::Clamp(FMath::FloorToInt((CY - Reach + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 MaxY = FMath::Clamp(FMath::CeilToInt((CY + Reach + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	for (int32 Y = MinY; Y <= MaxY; ++Y)
	{
		for (int32 X = MinX; X <= MaxX; ++X)
		{
			const float WX = -AC::MapHalf + X * AC::HeightCell;
			const float WY = -AC::MapHalf + Y * AC::HeightCell;
			const float Dist = FVector2D::Distance(FVector2D(WX, WY), FVector2D(CX, CY));
			if (Dist > Reach)
			{
				continue;
			}
			const float T = 1.f - FMath::SmoothStep(Radius, Reach, Dist);
			Heights[Index(X, Y)] = FMath::Lerp(Heights[Index(X, Y)], TargetZ, T);
			if (T > 0.65f)
			{
				Surfaces[Index(X, Y)] = uint8(EACSurface::Dirt);
			}
		}
	}
}

void FACHeightfield::PaintRoad(float AX, float AY, float BX, float BY, float HalfWidth)
{
	const float MinX = FMath::Min(AX, BX) - HalfWidth;
	const float MaxX = FMath::Max(AX, BX) + HalfWidth;
	const float MinY = FMath::Min(AY, BY) - HalfWidth;
	const float MaxY = FMath::Max(AY, BY) + HalfWidth;
	const int32 X0 = FMath::Clamp(FMath::FloorToInt((MinX + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 X1 = FMath::Clamp(FMath::CeilToInt((MaxX + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 Y0 = FMath::Clamp(FMath::FloorToInt((MinY + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 Y1 = FMath::Clamp(FMath::CeilToInt((MaxY + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const FVector2D A(AX, AY);
	const FVector2D B(BX, BY);
	const FVector2D AB = B - A;
	const float Len2 = FMath::Max(AB.SizeSquared(), 1.f);
	for (int32 Y = Y0; Y <= Y1; ++Y)
	{
		for (int32 X = X0; X <= X1; ++X)
		{
			const FVector2D P(-AC::MapHalf + X * AC::HeightCell, -AC::MapHalf + Y * AC::HeightCell);
			const float T = FMath::Clamp(FVector2D::DotProduct(P - A, AB) / Len2, 0.f, 1.f);
			const float Dist = FVector2D::Distance(P, A + AB * T);
			if (Dist <= HalfWidth && Heights[Index(X, Y)] > -40.f)
			{
				Surfaces[Index(X, Y)] = uint8(EACSurface::Asphalt);
			}
		}
	}
}

void FACHeightfield::Carve(float CX, float CY, float Radius, float Depth)
{
	const int32 MinX = FMath::Clamp(FMath::FloorToInt((CX - Radius + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 MaxX = FMath::Clamp(FMath::CeilToInt((CX + Radius + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 MinY = FMath::Clamp(FMath::FloorToInt((CY - Radius + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	const int32 MaxY = FMath::Clamp(FMath::CeilToInt((CY + Radius + AC::MapHalf) / AC::HeightCell), 0, AC::HeightRes - 1);
	for (int32 Y = MinY; Y <= MaxY; ++Y)
	{
		for (int32 X = MinX; X <= MaxX; ++X)
		{
			const float WX = -AC::MapHalf + X * AC::HeightCell;
			const float WY = -AC::MapHalf + Y * AC::HeightCell;
			const float Dist = FVector2D::Distance(FVector2D(WX, WY), FVector2D(CX, CY));
			if (Dist > Radius)
			{
				continue;
			}
			const float Bowl = FMath::Cos((Dist / Radius) * PI * 0.5f);
			Heights[Index(X, Y)] -= Depth * Bowl;
			if (Bowl > 0.25f)
			{
				Surfaces[Index(X, Y)] = uint8(EACSurface::Dirt);
			}
		}
	}
}

bool FACHeightfield::InOcean(float X, float Y) const
{
	return Sample(X, Y) < -80.f;
}

namespace
{
	float IslandMask(float X, float Y, int32 Seed)
	{
		const float NX = X / AC::MapHalf;
		const float NY = Y / AC::MapHalf;
		const float WX = NX + (AC::FBM(NX * 1.6f + 4.f, NY * 1.6f, 4, Seed) - 0.5f) * 0.42f;
		const float WY = NY + (AC::FBM(NX * 1.6f, NY * 1.6f + 8.f, 4, Seed + 5) - 0.5f) * 0.42f;
		const float R = FMath::Sqrt(WX * WX * 0.78f + WY * WY * 1.22f);
		const float N = AC::FBM(NX * 3.4f + 2.f, NY * 3.4f, 5, Seed + 11);
		const float Coast = 0.58f + (N - 0.5f) * 0.20f;
		float Mask = 1.f - FMath::SmoothStep(Coast - 0.05f, Coast + 0.10f, R);
		const float BX = WX - 0.42f;
		const float BY = WY + 0.22f;
		const float R2 = FMath::Sqrt(BX * BX * 1.3f + BY * BY);
		const float Islet = 1.f - FMath::SmoothStep(0.10f, 0.24f, R2);
		const float Channel = FMath::SmoothStep(0.04f, 0.12f, FMath::Abs(WY + 0.02f + WX * 0.15f));
		Mask = FMath::Max(Mask, Islet * Channel);
		return AC::Saturate(Mask);
	}

	float RawHeight(float X, float Y, int32 Seed, float& OutMask)
	{
		OutMask = IslandMask(X, Y, Seed);
		const float NX = X / AC::MapHalf;
		const float NY = Y / AC::MapHalf;
		const float Ridge = AC::Ridged(NX * 2.15f + 1.2f, NY * 2.15f, 6, Seed + 40);
		const float Hills = AC::FBM(NX * 3.1f, NY * 3.1f, 5, Seed + 70);
		const float Detail = AC::FBM(NX * 9.f, NY * 9.f, 3, Seed + 90);
		const float Mountains = FMath::Lerp(Hills, Ridge, FMath::SmoothStep(0.32f, 0.72f, Ridge));
		const float Shore = FMath::SmoothStep(0.05f, 0.30f, OutMask);
		const float Amp = FMath::Lerp(600.f, 17500.f, FMath::Pow(OutMask, 0.72f));
		float Land = (Mountains * 0.92f + Detail * 0.08f) * Amp * Shore;
		const float Shelf = FMath::Lerp(-220.f, -1900.f, AC::FBM(NX * 2.f, NY * 2.f, 3, Seed + 21));
		const float Blend = FMath::SmoothStep(0.03f, 0.16f, OutMask);
		return FMath::Lerp(Shelf, Land + 30.f, Blend);
	}

	struct FNavNode
	{
		int32 X = 0, Y = 0;
		float G = 0.f, F = 0.f;
	};

	void ConnectRoads(FACHeightfield& HF, TArray<FACPOISite>& POIs, TArray<TArray<FVector>>& Roads)
	{
		if (POIs.Num() < 2)
		{
			return;
		}
		const int32 N = 96;
		const float Cell = AC::MapSize / N;
		auto CostAt = [&](int32 X, int32 Y)
		{
			const float WX = -AC::MapHalf + (X + 0.5f) * Cell;
			const float WY = -AC::MapHalf + (Y + 0.5f) * Cell;
			const float H = HF.Sample(WX, WY);
			if (H < -30.f)
			{
				return 80.f;
			}
			const float S = 1.f - HF.SlopeZ(WX, WY);
			return 1.f + S * 14.f + (H < 80.f ? 3.f : 0.f);
		};
		TArray<int32> Used;
		Used.SetNumZeroed(POIs.Num());
		for (int32 I = 0; I < POIs.Num() - 1; ++I)
		{
			int32 Best = INDEX_NONE;
			float BestD = TNumericLimits<float>::Max();
			for (int32 J = I + 1; J < POIs.Num(); ++J)
			{
				const float D = FVector::Dist2D(POIs[I].Location, POIs[J].Location);
				if (D < BestD)
				{
					BestD = D;
					Best = J;
				}
			}
			if (Best == INDEX_NONE)
			{
				continue;
			}
			const FVector A = POIs[I].Location;
			const FVector B = POIs[Best].Location;
			TArray<FVector> Path;
			const int32 Steps = FMath::Clamp(int32(BestD / 1800.f), 2, 24);
			for (int32 S = 0; S <= Steps; ++S)
			{
				const float T = float(S) / float(Steps);
				FVector P = FMath::Lerp(A, B, T);
				const float Jitter = (AC::Hash01(S, I * 13 + Best, 99) - 0.5f) * 1800.f;
				const FVector Side = FVector(B.Y - A.Y, A.X - B.X, 0.f).GetSafeNormal();
				if (S != 0 && S != Steps)
				{
					P += Side * Jitter;
				}
				P.Z = HF.Sample(P.X, P.Y);
				Path.Add(P);
			}
			for (int32 S = 0; S < Path.Num() - 1; ++S)
			{
				const float Grade = FMath::Lerp(Path[S].Z, Path[S + 1].Z, 0.5f);
				const FVector M = (Path[S] + Path[S + 1]) * 0.5f;
				HF.FlattenDisk(M.X, M.Y, 420.f, 700.f, FMath::Max(Grade, 40.f));
				HF.PaintRoad(Path[S].X, Path[S].Y, Path[S + 1].X, Path[S + 1].Y, 520.f);
			}
			Roads.Add(Path);
			(void)CostAt;
			(void)Cell;
			(void)N;
		}
	}
}

void ACBuildIsland(FACHeightfield& Out, int32 Seed, TArray<FACPOISite>& POIs, TArray<TArray<FVector>>& Roads)
{
	Out.Reset();
	POIs.Reset();
	Roads.Reset();
	FRandomStream Rng(Seed);

	for (int32 Y = 0; Y < AC::HeightRes; ++Y)
	{
		for (int32 X = 0; X < AC::HeightRes; ++X)
		{
			const float WX = -AC::MapHalf + X * AC::HeightCell;
			const float WY = -AC::MapHalf + Y * AC::HeightCell;
			float Mask = 0.f;
			const float H = RawHeight(WX, WY, Seed, Mask);
			Out.Heights[Out.Index(X, Y)] = H;
			EACSurface Surf = EACSurface::Grass;
			if (H < -120.f) Surf = EACSurface::Deep;
			else if (H < 40.f) Surf = EACSurface::Shallow;
			else if (H < 220.f) Surf = EACSurface::Sand;
			Out.Surfaces[Out.Index(X, Y)] = uint8(Surf);
		}
	}

	struct FCandidate
	{
		FVector P;
		float Flat = 0.f;
		float H = 0.f;
	};
	TArray<FCandidate> Cands;
	for (int32 i = 0; i < 80; ++i)
	{
		const float A = Rng.FRandRange(0.f, 2.f * PI);
		const float Rad = Rng.FRandRange(8000.f, 62000.f);
		const FVector P(FMath::Cos(A) * Rad, FMath::Sin(A) * Rad * 0.86f, 0.f);
		const float H = Out.Sample(P.X, P.Y);
		if (H < 180.f || H > 12000.f)
		{
			continue;
		}
		FCandidate C;
		C.P = P;
		C.H = H;
		C.Flat = Out.SlopeZ(P.X, P.Y);
		Cands.Add(C);
	}
	Cands.Sort([](const FCandidate& A, const FCandidate& B) { return A.Flat > B.Flat; });

	const EACPOI Kinds[] = {
		EACPOI::Airfield, EACPOI::Harbor, EACPOI::FOB, EACPOI::Village,
		EACPOI::Radar, EACPOI::Lighthouse, EACPOI::Farm, EACPOI::Depot, EACPOI::Camp
	};
	const TCHAR* Labels[] = {
		TEXT("NORTH RUNWAY"), TEXT("SABLE HARBOR"), TEXT("FOB HALCYON"), TEXT("MERROW"),
		TEXT("RADAR HILL"), TEXT("GREY LIGHT"), TEXT("EAST PASTURE"), TEXT("FUEL DEPOT"), TEXT("CINDER CAMP")
	};

	auto FarEnough = [&](FVector P)
	{
		for (const FACPOISite& S : POIs)
		{
			if (FVector::Dist2D(S.Location, P) < 22000.f)
			{
				return false;
			}
		}
		return true;
	};

	// Harbor prefers a coastal sample.
	{
		FVector Best(0, 0, 0);
		float BestScore = -1.f;
		for (int32 i = 0; i < 200; ++i)
		{
			const float A = Rng.FRandRange(0.f, 2.f * PI);
			const float Rad = Rng.FRandRange(28000.f, 70000.f);
			const FVector P(FMath::Cos(A) * Rad, FMath::Sin(A) * Rad, 0.f);
			const float H = Out.Sample(P.X, P.Y);
			if (H > 40.f && H < 280.f && Out.SlopeZ(P.X, P.Y) > 0.82f)
			{
				const float Score = 1.f - H / 400.f;
				if (Score > BestScore)
				{
					BestScore = Score;
					Best = P;
				}
			}
		}
		if (BestScore > 0.f)
		{
			FACPOISite S;
			S.Kind = EACPOI::Harbor;
			S.Location = Best;
			S.Location.Z = Out.Sample(Best.X, Best.Y);
			S.Yaw = Rng.FRandRange(0.f, 360.f);
			S.Label = TEXT("SABLE HARBOR");
			S.PadHeight = FMath::Max(80.f, S.Location.Z);
			POIs.Add(S);
		}
	}

	for (int32 K = 0; K < UE_ARRAY_COUNT(Kinds) && POIs.Num() < 8; ++K)
	{
		if (Kinds[K] == EACPOI::Harbor && POIs.Num() && POIs[0].Kind == EACPOI::Harbor)
		{
			continue;
		}
		for (const FCandidate& C : Cands)
		{
			if (!FarEnough(C.P))
			{
				continue;
			}
			if (Kinds[K] == EACPOI::Radar && C.H < 4000.f)
			{
				continue;
			}
			if (Kinds[K] == EACPOI::Lighthouse && (C.H < 80.f || C.H > 900.f))
			{
				continue;
			}
			if (Kinds[K] == EACPOI::Airfield && C.Flat < 0.9f)
			{
				continue;
			}
			FACPOISite S;
			S.Kind = Kinds[K];
			S.Location = C.P;
			S.Location.Z = C.H;
			S.Yaw = Rng.FRandRange(0.f, 360.f);
			S.Label = Labels[K];
			S.PadHeight = C.H;
			POIs.Add(S);
			break;
		}
	}

	// Guarantee a few pads even on awkward seeds.
	int32 Guard = 0;
	while (POIs.Num() < 6 && Guard++ < 40)
	{
		const float A = Rng.FRandRange(0.f, 2.f * PI);
		const float Rad = Rng.FRandRange(12000.f, 50000.f);
		FVector P(FMath::Cos(A) * Rad, FMath::Sin(A) * Rad, 0.f);
		if (Out.Sample(P.X, P.Y) < 200.f || !FarEnough(P))
		{
			continue;
		}
		FACPOISite S;
		S.Kind = EACPOI::Camp;
		S.Location = P;
		S.Location.Z = Out.Sample(P.X, P.Y);
		S.PadHeight = S.Location.Z;
		S.Yaw = Rng.FRandRange(0.f, 360.f);
		S.Label = TEXT("OUTPOST");
		POIs.Add(S);
	}

	for (FACPOISite& S : POIs)
	{
		float Radius = 2800.f;
		float Feather = 2200.f;
		if (S.Kind == EACPOI::Airfield) { Radius = 9000.f; Feather = 2500.f; }
		if (S.Kind == EACPOI::Harbor) { Radius = 4200.f; Feather = 1800.f; }
		if (S.Kind == EACPOI::FOB || S.Kind == EACPOI::Depot) { Radius = 3600.f; }
		if (S.Kind == EACPOI::Village || S.Kind == EACPOI::Farm) { Radius = 4200.f; }
		const float Target = FMath::Max(90.f, Out.Sample(S.Location.X, S.Location.Y));
		Out.FlattenDisk(S.Location.X, S.Location.Y, Radius, Feather, Target);
		S.PadHeight = Target;
		S.Location.Z = Target;
		if (S.Kind == EACPOI::Airfield)
		{
			const FVector Fwd(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw)), 0.f);
			const FVector Side(-Fwd.Y, Fwd.X, 0.f);
			for (int32 Step = -8; Step <= 8; ++Step)
			{
				const FVector P = S.Location + Fwd * (Step * 1800.f);
				Out.FlattenDisk(P.X, P.Y, 1400.f, 600.f, Target);
				Out.PaintRoad((P - Fwd * 900.f).X, (P - Fwd * 900.f).Y, (P + Fwd * 900.f).X, (P + Fwd * 900.f).Y, 1600.f);
			}
			(void)Side;
		}
	}

	ConnectRoads(Out, POIs, Roads);

	// Reclassify steep ground as rock after edits, and keep asphalt.
	for (int32 Y = 1; Y < AC::HeightRes - 1; ++Y)
	{
		for (int32 X = 1; X < AC::HeightRes - 1; ++X)
		{
			const int32 I = Out.Index(X, Y);
			if (Out.Surfaces[I] == uint8(EACSurface::Asphalt))
			{
				continue;
			}
			const float H = Out.Heights[I];
			const float WX = -AC::MapHalf + X * AC::HeightCell;
			const float WY = -AC::MapHalf + Y * AC::HeightCell;
			const float Sz = Out.Normal(WX, WY).Z;
			if (H < -120.f) Out.Surfaces[I] = uint8(EACSurface::Deep);
			else if (H < 70.f) Out.Surfaces[I] = uint8(EACSurface::Sand);
			else if (H > 14500.f && Sz > 0.55f) Out.Surfaces[I] = uint8(EACSurface::Snow);
			else if (Sz < 0.62f) Out.Surfaces[I] = uint8(EACSurface::Rock);
			else
			{
				const float Forest = AC::FBM(WX * 0.00075f, WY * 0.00075f, 3, Seed + 200);
				Out.Surfaces[I] = uint8(Forest < 0.36f ? EACSurface::Dirt : EACSurface::Grass);
			}
		}
	}
}
