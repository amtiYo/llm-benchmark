#pragma once

#include "CoreMinimal.h"

// Shared noise, waves, and small math. Water constants are duplicated in the ocean material.
namespace AC
{
	constexpr float MapSize = 204800.f;   // 2048 m
	constexpr float MapHalf = 102400.f;
	constexpr int32 HeightRes = 1025;     // 2 m samples
	constexpr float HeightCell = MapSize / float(HeightRes - 1);
	constexpr float SeaLevel = 0.f;
	constexpr float ChunkSize = 12800.f;  // 128 m
	constexpr int32 ChunksPerSide = 16;

	inline float Saturate(float V) { return FMath::Clamp(V, 0.f, 1.f); }
	inline float Smooth(float T) { return T * T * T * (T * (T * 6.f - 15.f) + 10.f); }
	inline float Hash01(int32 X, int32 Y, int32 Seed)
	{
		uint32 H = uint32(X) * 374761393u + uint32(Y) * 668265263u + uint32(Seed) * 1442695041u;
		H = (H ^ (H >> 13)) * 1274126177u;
		H ^= (H >> 16);
		return float(H & 0x00FFFFFFu) / float(0x01000000u);
	}

	inline float ValueNoise(float X, float Y, int32 Seed)
	{
		const int32 X0 = FMath::FloorToInt(X);
		const int32 Y0 = FMath::FloorToInt(Y);
		const float Tx = Smooth(X - float(X0));
		const float Ty = Smooth(Y - float(Y0));
		const float A = Hash01(X0, Y0, Seed);
		const float B = Hash01(X0 + 1, Y0, Seed);
		const float C = Hash01(X0, Y0 + 1, Seed);
		const float D = Hash01(X0 + 1, Y0 + 1, Seed);
		return FMath::Lerp(FMath::Lerp(A, B, Tx), FMath::Lerp(C, D, Tx), Ty);
	}

	inline float FBM(float X, float Y, int32 Octaves, int32 Seed, float Lacunarity = 2.02f, float Gain = 0.5f)
	{
		float Sum = 0.f, Amp = 1.f, Norm = 0.f;
		for (int32 i = 0; i < Octaves; ++i)
		{
			Sum += ValueNoise(X, Y, Seed + i * 17) * Amp;
			Norm += Amp;
			X *= Lacunarity;
			Y *= Lacunarity;
			Amp *= Gain;
		}
		return Norm > 0.f ? Sum / Norm : 0.f;
	}

	inline float Ridged(float X, float Y, int32 Octaves, int32 Seed)
	{
		float Sum = 0.f, Amp = 1.f, Norm = 0.f;
		for (int32 i = 0; i < Octaves; ++i)
		{
			float N = ValueNoise(X, Y, Seed + i * 29);
			N = 1.f - FMath::Abs(N * 2.f - 1.f);
			Sum += N * N * Amp;
			Norm += Amp;
			X *= 2.07f;
			Y *= 2.07f;
			Amp *= 0.5f;
		}
		return Norm > 0.f ? Sum / Norm : 0.f;
	}

	struct FWave
	{
		float Dx, Dy, Amp, Len, Speed, Steep;
	};

	// Amplitudes are centimetres. Keep this list identical to the ocean material.
	inline const FWave& Wave(int32 Index)
	{
		static const FWave Waves[4] = {
			{ 0.920f, 0.391f, 46.f, 5200.f, 0.85f, 0.30f },
			{ -0.342f, 0.940f, 26.f, 2600.f, 1.15f, 0.36f },
			{ 0.174f, -0.985f, 12.f, 1200.f, 1.45f, 0.40f },
			{ 0.707f, 0.707f, 5.5f, 520.f, 1.85f, 0.25f }
		};
		return Waves[Index];
	}

	inline float WaterDisplacement(float X, float Y, float Time, FVector& OutHoriz, FVector& OutNormal)
	{
		float Height = 0.f;
		float DxH = 0.f, DyH = 0.f;
		OutHoriz = FVector::ZeroVector;
		for (int32 i = 0; i < 4; ++i)
		{
			const FWave& W = Wave(i);
			const float Len = FMath::Sqrt(W.Dx * W.Dx + W.Dy * W.Dy);
			const float Dx = W.Dx / Len;
			const float Dy = W.Dy / Len;
			const float K = 2.f * PI / W.Len;
			const float Phase = K * (X * Dx + Y * Dy) - Time * W.Speed * K * 90.f;
			const float S = FMath::Sin(Phase);
			const float C = FMath::Cos(Phase);
			Height += W.Amp * S;
			OutHoriz.X += Dx * W.Steep * W.Amp * C;
			OutHoriz.Y += Dy * W.Steep * W.Amp * C;
			DxH += W.Amp * C * K * Dx;
			DyH += W.Amp * C * K * Dy;
		}
		OutNormal = FVector(-DxH, -DyH, 1.f).GetSafeNormal();
		return Height;
	}

	inline float WaterZ(float X, float Y, float Time)
	{
		FVector H, N;
		return WaterDisplacement(X, Y, Time, H, N);
	}
}
