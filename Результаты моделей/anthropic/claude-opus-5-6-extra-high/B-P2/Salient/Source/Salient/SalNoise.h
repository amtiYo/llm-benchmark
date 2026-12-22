#pragma once
#include "CoreMinimal.h"

/** Small deterministic noise toolkit (metres in, roughly -1..1 out). */
namespace SalNoise
{
	FORCEINLINE uint32 Hash(uint32 x, uint32 y, uint32 s)
	{
		uint32 h = x * 374761393u + y * 668265263u + s * 2246822519u;
		h = (h ^ (h >> 13)) * 1274126177u; return h ^ (h >> 16);
	}
	FORCEINLINE float Rnd(int32 x, int32 y, uint32 s) { return (Hash((uint32)x, (uint32)y, s) & 0xFFFFFF) / 16777216.f; }
	FORCEINLINE float Grad(int32 ix, int32 iy, float fx, float fy, uint32 s)
	{
		static const float G[16][2] = {{1,0},{0.9239f,0.3827f},{0.7071f,0.7071f},{0.3827f,0.9239f},{0,1},{-0.3827f,0.9239f},{-0.7071f,0.7071f},{-0.9239f,0.3827f},
			{-1,0},{-0.9239f,-0.3827f},{-0.7071f,-0.7071f},{-0.3827f,-0.9239f},{0,-1},{0.3827f,-0.9239f},{0.7071f,-0.7071f},{0.9239f,-0.3827f}};
		const float* g = G[Hash((uint32)ix, (uint32)iy, s) & 15]; return g[0] * fx + g[1] * fy;
	}
	FORCEINLINE float Perlin(float x, float y, uint32 s)
	{
		const int32 ix = FMath::FloorToInt32(x), iy = FMath::FloorToInt32(y); const float fx = x - ix, fy = y - iy;
		const float u = fx * fx * fx * (fx * (fx * 6 - 15) + 10), v = fy * fy * fy * (fy * (fy * 6 - 15) + 10);
		const float a = Grad(ix, iy, fx, fy, s), b = Grad(ix + 1, iy, fx - 1, fy, s), c = Grad(ix, iy + 1, fx, fy - 1, s), d = Grad(ix + 1, iy + 1, fx - 1, fy - 1, s);
		return FMath::Lerp(FMath::Lerp(a, b, u), FMath::Lerp(c, d, u), v) * 1.5f;
	}
	FORCEINLINE float Fbm(float x, float y, int32 Oct, uint32 s, float Gain = 0.5f, float Lac = 2.03f)
	{
		float a = 1, sum = 0, n = 0;
		for (int32 i = 0; i < Oct; i++) { sum += a * Perlin(x, y, s + i * 17); n += a; a *= Gain; const float t = x; x = (x * 0.8f - y * 0.6f) * Lac; y = (t * 0.6f + y * 0.8f) * Lac; }
		return sum / n;
	}
	/** ridged multifractal 0..1 */
	FORCEINLINE float Ridged(float x, float y, int32 Oct, uint32 s)
	{
		float a = 0.5f, sum = 0, w = 1;
		for (int32 i = 0; i < Oct; i++)
		{
			float r = 1.f - FMath::Abs(Perlin(x, y, s + i * 31)); r *= r; r *= w; w = FMath::Clamp(r * 1.8f, 0.f, 1.f); sum += r * a; a *= 0.5f;
			const float t = x; x = (x * 0.8f - y * 0.6f) * 2.07f; y = (t * 0.6f + y * 0.8f) * 2.07f;
		}
		return sum;
	}
	FORCEINLINE float SStep(float a, float b, float x) { const float t = FMath::Clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3 - 2 * t); }
}
