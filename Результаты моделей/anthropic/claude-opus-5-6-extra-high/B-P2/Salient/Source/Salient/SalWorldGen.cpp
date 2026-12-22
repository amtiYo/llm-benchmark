#include "SalWorldGen.h"
#include "SalNoise.h"
#include "Async/ParallelFor.h"
#include "Salient.h"
using namespace SalNoise;

static FVector2D Rot(const FVector2D& v, float Deg) { float s, c; FMath::SinCos(&s, &c, FMath::DegreesToRadians(Deg)); return FVector2D(v.X * c - v.Y * s, v.X * s + v.Y * c); }

float FSalWorld::HeightAt(double X, double Y) const
{
	const float fx = (X + Half) / Cell, fy = (Y + Half) / Cell; const int32 ix = FMath::FloorToInt32(fx), iy = FMath::FloorToInt32(fy);
	const float u = fx - ix, v = fy - iy, a = HRaw(ix, iy), b = HRaw(ix + 1, iy), c = HRaw(ix, iy + 1), d = HRaw(ix + 1, iy + 1);
	return FMath::Lerp(FMath::Lerp(a, b, u), FMath::Lerp(c, d, u), v);
}
FVector FSalWorld::NormalAt(double X, double Y, float S) const
{
	return FVector(HeightAt(X - S, Y) - HeightAt(X + S, Y), HeightAt(X, Y - S) - HeightAt(X, Y + S), 2 * S).GetSafeNormal();
}
float FSalWorld::BaseAt(double X, double Y) const
{
	const float fx = FMath::Clamp((float)((X + Half) / BCell), 0.f, BN - 1.001f), fy = FMath::Clamp((float)((Y + Half) / BCell), 0.f, BN - 1.001f); const int32 ix = (int32)fx, iy = (int32)fy;
	const float u = fx - ix, v = fy - iy; const int32 x1 = FMath::Min(ix + 1, BN - 1), y1 = FMath::Min(iy + 1, BN - 1);
	return FMath::Lerp(FMath::Lerp(B[iy * BN + ix], B[iy * BN + x1], u), FMath::Lerp(B[y1 * BN + ix], B[y1 * BN + x1], u), v);
}
float FSalWorld::Slope(double X, double Y, float D) const
{
	const float dx = BaseAt(X + D, Y) - BaseAt(X - D, Y), dy = BaseAt(X, Y + D) - BaseAt(X, Y - D); return FMath::Sqrt(dx * dx + dy * dy) / (2 * D);
}

// ------------------------------------------------------------------ base shape (metres internally, stored in cm)
void FSalWorld::BaseShape()
{
	B.SetNumUninitialized(BN * BN); const uint32 S = Seed;
	const float MA = Rng.FRandRange(0.f, 360.f); const FVector2D Mtn = Rot(FVector2D(Rng.FRandRange(330.f, 480.f), 0), MA); const FVector2D Mtn2 = Rot(FVector2D(Rng.FRandRange(380.f, 620.f), 0), MA + Rng.FRandRange(70.f, 120.f) * (Rng.FRand() < 0.5f ? 1 : -1));
	const float MR = Rng.FRandRange(430.f, 560.f), MH = Rng.FRandRange(120.f, 175.f), M2H = Rng.FRandRange(45.f, 80.f); const float AX = Rng.FRandRange(0.9f, 1.12f), AY = 2.02f - AX;
	const FVector2D Plain = Rot(FVector2D(480, 0), MA + 180);
	ParallelFor(BN, [&](int32 y)
	{
		for (int32 x = 0; x < BN; x++)
		{
			const float X = (x * BCell - Half) * 0.01f, Y = (y * BCell - Half) * 0.01f;	// metres
			const float WX = X + 210 * Fbm(X / 620, Y / 620, 4, S + 1) + 40 * Fbm(X / 110, Y / 110, 3, S + 3), WY = Y + 210 * Fbm(X / 620 + 9.1f, Y / 620, 4, S + 2) + 40 * Fbm(X / 110, Y / 110 + 4, 3, S + 4);
			const float D = FMath::Sqrt(FMath::Square(WX / AX) + FMath::Square(WY / AY)); const float M = 1090.f - D;	// ~ metres inland
			const float Edge = FMath::Max(FMath::Abs(X), FMath::Abs(Y));
			float h;
			if (M <= 0) h = -FMath::Min(34.f, 0.055f * -M + 0.00042f * M * M) - 0.25f;
			else
			{
				const float Cliffy = SStep(0.08f, 0.32f, Fbm(X / 420 + 40, Y / 420, 3, S + 11));
				const float Beach = M < 38 ? M * 0.055f : 2.1f + 13.f * SStep(38, 330, M);
				const float Cliff = SStep(0, 13, M) * (15.f + 13.f * Cliffy + 5.f * Fbm(X / 60, Y / 60, 3, S + 12)) ;
				h = FMath::Lerp(Beach, FMath::Max(Beach, Cliff), Cliffy);
				const float In = SStep(20, 260, M); const float PlainK = SStep(620, 260, FVector2D::Distance(FVector2D(X, Y), Plain));
				h += In * (1 - 0.8f * PlainK) * (11.f * Fbm(X / 260, Y / 260, 5, S + 21) + 20.f * FMath::Max(0.f, Fbm(X / 420, Y / 420, 3, S + 22) + 0.1f));
				const float D1 = FVector2D::Distance(FVector2D(X + 70 * Fbm(X / 200, Y / 200, 3, S + 31), Y + 70 * Fbm(X / 200, Y / 200, 3, S + 32)), Mtn), D2 = FVector2D::Distance(FVector2D(X, Y), Mtn2);
				const float K1 = FMath::Square(SStep(MR, 0, D1)), K2 = SStep(300, 0, D2);
				h += FMath::Min(In * 1.2f, 1.f) * (K1 * MH * (0.45f + 0.85f * Ridged(X / 330, Y / 330, 5, S + 33)) + K2 * M2H * (0.5f + 0.7f * Ridged(X / 260 + 7, Y / 260, 4, S + 34)));
			}
			h = FMath::Lerp(h, -34.f, SStep(1330, 1500, Edge));
			B[y * BN + x] = h * 100.f;
		}
	});
}

void FSalWorld::Erode(int32 Drops)
{
	// classic droplet hydraulic erosion on the 3 m grid -> natural gullies, valley floors and talus
	FRandomStream R(Seed ^ 0x5bd1); const float Inertia = 0.06f, Cap = 5.f, MinSlope = 0.015f, Dep = 0.22f, Ero = 0.28f, Evap = 0.018f, G = 5.f;
	auto At = [&](int32 x, int32 y) -> float& { return B[y * BN + x]; };
	for (int32 n = 0; n < Drops; n++)
	{
		float px = R.FRandRange(4.f, BN - 5.f), py = R.FRandRange(4.f, BN - 5.f), dx = 0, dy = 0, vel = 1, water = 1, sed = 0;
		if (At((int32)px, (int32)py) < 300.f) continue;
		for (int32 life = 0; life < 42; life++)
		{
			const int32 ix = (int32)px, iy = (int32)py; const float u = px - ix, v = py - iy; const float a = At(ix, iy) * 0.01f, b = At(ix + 1, iy) * 0.01f, c = At(ix, iy + 1) * 0.01f, d = At(ix + 1, iy + 1) * 0.01f;
			const float gx = (b - a) * (1 - v) + (d - c) * v, gy = (c - a) * (1 - u) + (d - b) * u, h = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v;
			dx = dx * Inertia - gx * (1 - Inertia); dy = dy * Inertia - gy * (1 - Inertia); const float l = FMath::Sqrt(dx * dx + dy * dy); if (l < 1e-6f) break; dx /= l; dy /= l;
			px += dx; py += dy; if (px < 3 || py < 3 || px > BN - 4 || py > BN - 4) break;
			const int32 jx = (int32)px, jy = (int32)py; const float s = px - jx, t = py - jy;
			const float nh = 0.01f * FMath::Lerp(FMath::Lerp(At(jx, jy), At(jx + 1, jy), s), FMath::Lerp(At(jx, jy + 1), At(jx + 1, jy + 1), s), t); const float dh = nh - h;
			const float cap = FMath::Max(-dh / 3.f, MinSlope) * vel * water * Cap;
			if (sed > cap || dh > 0)
			{
				const float amt = dh > 0 ? FMath::Min(dh, sed) : (sed - cap) * Dep; sed -= amt; const float q = amt * 100;
				At(ix, iy) += q * (1 - u) * (1 - v); At(ix + 1, iy) += q * u * (1 - v); At(ix, iy + 1) += q * (1 - u) * v; At(ix + 1, iy + 1) += q * u * v;
			}
			else
			{
				const float amt = FMath::Min((cap - sed) * Ero, -dh); sed += amt;
				for (int32 oy = -1; oy <= 2; oy++) for (int32 ox = -1; ox <= 2; ox++) { const float w = FMath::Max(0.f, 1.9f - FMath::Sqrt(FMath::Square(ox - u) + FMath::Square(oy - v))); At(ix + ox, iy + oy) -= amt * 100 * w / 9.2f; }
			}
			vel = FMath::Sqrt(FMath::Max(0.f, vel * vel - dh * G)); water *= 1 - Evap; if (nh < -1.f) break;
		}
	}
	// light smoothing so that single-cell pits vanish
	TArray<float> C = B; ParallelFor(BN - 2, [&](int32 k) { const int32 y = k + 1; for (int32 x = 1; x < BN - 1; x++) { const float avg = (C[y * BN + x - 1] + C[y * BN + x + 1] + C[(y - 1) * BN + x] + C[(y + 1) * BN + x]) * 0.25f; B[y * BN + x] = FMath::Lerp(C[y * BN + x], avg, 0.45f); } });
}

void FSalWorld::FlattenBase(const FVector2D& C, float Yaw, float HX, float HY, float Fall, float Z, float Amount)
{
	const float R = FMath::Sqrt(HX * HX + HY * HY) + Fall; const int32 x0 = FMath::Max(0, (int32)((C.X - R + Half) / BCell)), x1 = FMath::Min(BN - 1, (int32)((C.X + R + Half) / BCell) + 1), y0 = FMath::Max(0, (int32)((C.Y - R + Half) / BCell)), y1 = FMath::Min(BN - 1, (int32)((C.Y + R + Half) / BCell) + 1);
	for (int32 y = y0; y <= y1; y++) for (int32 x = x0; x <= x1; x++)
	{
		const FVector2D L = Rot(FVector2D(x * BCell - Half, y * BCell - Half) - C, -Yaw); const float ex = FMath::Max(0.0, FMath::Abs(L.X) - HX), ey = FMath::Max(0.0, FMath::Abs(L.Y) - HY);
		const float w = Amount * (1 - SStep(0, Fall, FMath::Sqrt(ex * ex + ey * ey))); float& h = B[y * BN + x]; h = FMath::Lerp(h, Z, w);
	}
}
void FSalWorld::FlattenFull(const FVector2D& C, float Yaw, float HX, float HY, float Fall, float Z)
{
	const float R = FMath::Sqrt(HX * HX + HY * HY) + Fall; const int32 x0 = FMath::Max(0, (int32)((C.X - R + Half) / Cell)), x1 = FMath::Min(HN - 1, (int32)((C.X + R + Half) / Cell) + 1), y0 = FMath::Max(0, (int32)((C.Y - R + Half) / Cell)), y1 = FMath::Min(HN - 1, (int32)((C.Y + R + Half) / Cell) + 1);
	for (int32 y = y0; y <= y1; y++) for (int32 x = x0; x <= x1; x++)
	{
		const FVector2D L = Rot(FVector2D(x * Cell - Half, y * Cell - Half) - C, -Yaw); const float ex = FMath::Max(0.0, FMath::Abs(L.X) - HX), ey = FMath::Max(0.0, FMath::Abs(L.Y) - HY);
		const float w = 1 - SStep(0, Fall, FMath::Sqrt(ex * ex + ey * ey)); if (w <= 0) continue; uint16& h = H[y * HN + x]; h = Encode(FMath::Lerp(Decode(h), Z, w));
	}
}

// ------------------------------------------------------------------ points of interest
void FSalWorld::PlacePOIs()
{
	auto MinDist = [&](const FVector2D& P) { float d = 1e9; for (auto& Q : POIs) d = FMath::Min(d, (float)FVector2D::Distance(P, FVector2D(Q.Pos)) - Q.Radius); return d; };
	auto Flatness = [&](const FVector2D& C, float Yaw, float HX, float HY, float& Mean, float& MinH)
	{
		float s = 0, s2 = 0; int32 n = 0; MinH = 1e9;
		for (int32 i = -6; i <= 6; i++) for (int32 j = -3; j <= 3; j++) { const FVector2D P = C + Rot(FVector2D(HX * i / 6, HY * j / 3), Yaw); const float h = BaseAt(P.X, P.Y); s += h; s2 += h * h; n++; MinH = FMath::Min(MinH, h); }
		Mean = s / n; return FMath::Sqrt(FMath::Max(0.f, s2 / n - Mean * Mean));
	};
	auto Add = [&](ESalPOI T, const TCHAR* N, FVector2D P, float R, float Yaw) { FSalPOI Q; Q.Type = T; Q.Name = N; Q.Pos = FVector(P, BaseAt(P.X, P.Y)); Q.Radius = R; Q.Yaw = Yaw; POIs.Add(Q); };
	// airfield: best 850 m strip
	{
		float Best = 1e9, BM = 0, BY = 0; FVector2D BP(0, 0);
		for (int32 i = 0; i < 900; i++)
		{
			const FVector2D P = Rot(FVector2D(Rng.FRandRange(0.f, 62000.f), 0), Rng.FRandRange(0.f, 360.f)); const float Y = Rng.FRandRange(0.f, 180.f); float M, Mn; const float F = Flatness(P, Y, 45000, 13000, M, Mn);
			const float Sc = F + (Mn < 350 ? (350 - Mn) * 3 : 0) + FMath::Max(0.f, M - 3500) * 0.25f; if (Sc < Best) { Best = Sc; BM = M; BP = P; BY = Y; }
		}
		BM = FMath::Max(BM, 620.f); Add(ESalPOI::Airfield, TEXT("Airfield"), BP, 30000, BY); POIs.Last().Pos.Z = BM; FlattenBase(BP, BY, 43000, 12500, 15000, BM, 1.f);
	}
	static const TCHAR* TownN[] = { TEXT("Karvenna"), TEXT("Port Halden"), TEXT("Drašin"), TEXT("Velmora"), TEXT("Ostrava Bay"), TEXT("Tarnholm") }; static const TCHAR* VilN[] = { TEXT("Mirna"), TEXT("Sorrel"), TEXT("Old Kesh"), TEXT("Lindmark"), TEXT("Brezovo"), TEXT("Saint Orlan"), TEXT("Vasko"), TEXT("Hollow Ford"), TEXT("Dorna"), TEXT("Tresk") };
	const int32 No = Rng.RandRange(0, 9);
	auto Try = [&](ESalPOI T, const TCHAR* N, float R, float HX, float HY, float Sep, float Zmin, float Zmax, float Flat, float Fall, int32 Tries) -> bool
	{
		float Best = 1e9, BM = 0, BY = 0; FVector2D BP(0, 0); bool ok = false;
		for (int32 i = 0; i < Tries; i++)
		{
			const FVector2D P = Rot(FVector2D(FMath::Sqrt(Rng.FRand()) * 100000.f, 0), Rng.FRandRange(0.f, 360.f)); if (MinDist(P) < R + Sep) continue; const float Y = Rng.FRandRange(0.f, 360.f); float M, Mn; const float F = Flatness(P, Y, HX, HY, M, Mn);
			if (Mn < Zmin || M > Zmax) continue; if (F < Best) { Best = F; BM = M; BP = P; BY = Y; ok = true; }
		}
		if (!ok) return false; Add(T, N, BP, R, BY); POIs.Last().Pos.Z = BM; if (Flat > 0) FlattenBase(BP, BY, HX, HY, Fall, BM, Flat); return true;
	};
	Try(ESalPOI::Town, TownN[Rng.RandRange(0, 5)], 19000, 16500, 12500, 1500, 420, 6500, 0.86f, 9000, 700);
	// harbour: coastal point with land behind it
	{
		float Best = 1e9; FVector2D BP(0, 0); float BY = 0; bool ok = false;
		for (int32 i = 0; i < 500; i++)
		{
			const float A = Rng.FRandRange(0.f, 360.f); FVector2D Dir = Rot(FVector2D(1, 0), A); float r = 30000; while (r < 145000 && BaseAt(Dir.X * r, Dir.Y * r) > 100) r += 400; const FVector2D P = Dir * r; if (r > 140000 || MinDist(P) < 14000) continue;
			const float In = BaseAt(P.X - Dir.X * 6000, P.Y - Dir.Y * 6000), In2 = BaseAt(P.X - Dir.X * 11000, P.Y - Dir.Y * 11000), Out = BaseAt(P.X + Dir.X * 6000, P.Y + Dir.Y * 6000);
			const float Sc = FMath::Abs(In - 350) + FMath::Abs(In2 - 500) + (Out > -250 ? (Out + 250) * 2 : 0); if (Sc < Best) { Best = Sc; BP = P; BY = A; ok = true; }
		}
		if (ok) { const FVector2D D = Rot(FVector2D(1, 0), BY); Add(ESalPOI::Harbour, TEXT("Harbour"), BP - D * 5500, 13500, BY); POIs.Last().Pos.Z = 260; FlattenBase(BP - D * 6200, BY, 6200, 10500, 6500, 260, 1.f); FlattenBase(BP + D * 5000, BY, 4600, 10500, 3500, -650, 1.f); }
	}
	Try(ESalPOI::Base, TEXT("FOB Anvil"), 12000, 9000, 8000, 5000, 600, 9000, 0.96f, 6000, 500);
	Try(ESalPOI::Industrial, TEXT("Cement Works"), 11500, 8500, 7500, 4000, 400, 6500, 0.95f, 6000, 500);
	for (int32 i = 0; i < 5; i++) Try(ESalPOI::Village, VilN[(No + i) % 10], 9000, 7500, 5500, 2800, 380, 8500, 0.55f, 6000, 350);
	for (int32 i = 0; i < 5; i++) Try(ESalPOI::Farm, TEXT("Farm"), 6000, 4000, 3500, 1500, 350, 7000, 0.7f, 5000, 250);
	// radar on the highest summit
	{
		float Bh = -1e9; FVector2D BP(0, 0); for (int32 y = 40; y < BN - 40; y += 4) for (int32 x = 40; x < BN - 40; x += 4) if (B[y * BN + x] > Bh) { const FVector2D P(x * BCell - Half, y * BCell - Half); if (MinDist(P) > 3000) { Bh = B[y * BN + x]; BP = P; } }
		Add(ESalPOI::Radar, TEXT("Radar Station"), BP, 4500, Rng.FRandRange(0.f, 360.f)); POIs.Last().Pos.Z = Bh - 350; FlattenBase(BP, POIs.Last().Yaw, 2600, 2200, 3200, Bh - 350, 1.f);
	}
	// lighthouse on a cape: coastal land point farthest from centre
	{
		float Br = 0, BA = 0; for (int32 a = 0; a < 360; a += 3) { const FVector2D Dir = Rot(FVector2D(1, 0), a); float r = 145000; while (r > 40000 && BaseAt(Dir.X * r, Dir.Y * r) < 250) r -= 300; if (r > Br && MinDist(Dir * r) > 6000) { Br = r; BA = a; } }
		const FVector2D P = Rot(FVector2D(Br - 1600, 0), BA); Add(ESalPOI::Lighthouse, TEXT("Lighthouse"), P, 3000, BA); const float Z = FMath::Max(BaseAt(P.X, P.Y), 400.f); POIs.Last().Pos.Z = Z; FlattenBase(P, BA, 900, 900, 1600, Z, 1.f);
	}
	// coastal bunkers, frigate at anchor, grounded freighter
	for (int32 i = 0, a = Rng.RandRange(0, 359); i < 5; i++, a += 72 + Rng.RandRange(-18, 18))
	{
		const FVector2D Dir = Rot(FVector2D(1, 0), a); float r = 145000; while (r > 40000 && BaseAt(Dir.X * r, Dir.Y * r) < 330) r -= 300; const FVector2D P = Dir * (r - 700); if (MinDist(P) < 2500) continue; Add(ESalPOI::Bunkers, TEXT("Coastal Battery"), P, 3500, a);
	}
	{
		const FSalPOI* Hb = POIs.FindByPredicate([](const FSalPOI& P) { return P.Type == ESalPOI::Harbour; }); const float A = Hb ? Hb->Yaw + Rng.FRandRange(-24.f, 24.f) : 0.f; const FVector2D Dir = Rot(FVector2D(1, 0), A);
		float r = 40000; while (r < 150000 && BaseAt(Dir.X * r, Dir.Y * r) > -900) r += 500; const FVector2D P = Dir * FMath::Min(r + 14000, 139000.f); Add(ESalPOI::Frigate, TEXT("FNS Resolute"), P, 7000, A + 90 + Rng.FRandRange(-20.f, 20.f)); POIs.Last().Pos.Z = 0;
		for (int32 i = 0; i < 60; i++) { const float A2 = Rng.FRandRange(0.f, 360.f); const FVector2D D2 = Rot(FVector2D(1, 0), A2); float q = 148000; while (q > 40000 && BaseAt(D2.X * q, D2.Y * q) < -180) q -= 300; const FVector2D P2 = D2 * q; if (MinDist(P2) < 9000 || BaseAt(P2.X - D2.X * 3000, P2.Y - D2.Y * 3000) > 500) continue; Add(ESalPOI::CargoShip, TEXT("Wreck of the Marisol"), P2, 5000, A2 + Rng.FRandRange(50.f, 80.f)); POIs.Last().Pos.Z = -120; break; }
	}
}

// ------------------------------------------------------------------ roads
TArray<FVector2D> FSalWorld::FindPath(FVector2D A, FVector2D C) const
{
	constexpr int32 N = 256; const float CS = 2 * Half / N; auto ToC = [&](FVector2D P) { return FIntPoint(FMath::Clamp((int32)((P.X + Half) / CS), 1, N - 2), FMath::Clamp((int32)((P.Y + Half) / CS), 1, N - 2)); }; auto ToW = [&](int32 x, int32 y) { return FVector2D((x + 0.5f) * CS - Half, (y + 0.5f) * CS - Half); };
	const FIntPoint S = ToC(A), E = ToC(C); TArray<float> Gc; Gc.Init(1e18f, N * N); TArray<int32> From; From.Init(-1, N * N); struct FN { float f; int32 i; bool operator<(const FN& o) const { return f < o.f; } }; TArray<FN> Open; auto Hu = [&](int32 x, int32 y) { return FMath::Sqrt(float(FMath::Square(x - E.X) + FMath::Square(y - E.Y))) * CS; };
	Gc[S.Y * N + S.X] = 0; Open.HeapPush({ Hu(S.X, S.Y), S.Y * N + S.X }); const FSalPOI* Af = POIs.Num() ? &POIs[0] : nullptr;
	while (Open.Num())
	{
		FN n; Open.HeapPop(n, EAllowShrinking::No); const int32 x = n.i % N, y = n.i / N; if (x == E.X && y == E.Y) break; if (n.f > Gc[n.i] + Hu(x, y) + 1) continue; const FVector2D W = ToW(x, y); const float h = BaseAt(W.X, W.Y);
		for (int32 dy = -1; dy <= 1; dy++) for (int32 dx = -1; dx <= 1; dx++) if (dx || dy)
		{
			const int32 X = x + dx, Y = y + dy; if (X < 1 || Y < 1 || X >= N - 1 || Y >= N - 1) continue; const FVector2D Q = ToW(X, Y); const float hq = BaseAt(Q.X, Q.Y), L = CS * ((dx && dy) ? 1.414f : 1.f), g = FMath::Abs(hq - h) / L; float c = L * (1 + 60 * g * g + 260 * FMath::Max(0.f, g - 0.16f));
			if (hq < 220) c += L * (hq < 60 ? 400 : 12); const FColor r = RoadAt(Q.X, Q.Y); if (r.A > 0) c *= 0.4f;
			if (Af) { const FVector2D l = Rot(Q - FVector2D(Af->Pos), -Af->Yaw); if (FMath::Abs(l.X) < 45000 && l.Y > -5000 && l.Y < 13000 && l.Y < 8000) c += L * 30; }
			const int32 i = Y * N + X; if (Gc[n.i] + c < Gc[i]) { Gc[i] = Gc[n.i] + c; From[i] = n.i; Open.HeapPush({ Gc[i] + Hu(X, Y), i }); }
		}
	}
	TArray<FVector2D> P; int32 i = E.Y * N + E.X; while (i >= 0 && P.Num() < 4000) { P.Add(ToW(i % N, i / N)); i = From[i]; } Algo::Reverse(P); if (P.Num() > 1) { P[0] = A; P.Last() = C; }
	for (int32 k = 0; k < 3 && P.Num() > 2; k++) { TArray<FVector2D> Q; Q.Add(P[0]); for (int32 j = 0; j < P.Num() - 1; j++) { Q.Add(P[j] * 0.75 + P[j + 1] * 0.25); Q.Add(P[j] * 0.25 + P[j + 1] * 0.75); } Q.Add(P.Last()); P = MoveTemp(Q); }
	return P;
}
void FSalWorld::AddRoad(const TArray<FVector2D>& In, float HalfW, ESalRoad T)
{
	if (In.Num() < 2) return; FSalRoad R; R.HalfW = HalfW; R.Type = T; const float Step = 400; R.P.Add(In[0]); float Acc = 0;
	for (int32 i = 1; i < In.Num(); i++) { FVector2D a = In[i - 1], b = In[i]; float L = FVector2D::Distance(a, b), t = Step - Acc; while (t <= L) { R.P.Add(FMath::Lerp(a, b, t / L)); t += Step; } Acc = L - (t - Step); }
	if (FVector2D::Distance(R.P.Last(), In.Last()) > 60) R.P.Add(In.Last());
	const int32 n = R.P.Num(); TArray<float> Z; Z.SetNum(n); for (int32 i = 0; i < n; i++) Z[i] = FMath::Max(BaseAt(R.P[i].X, R.P[i].Y), 170.f); R.Z = Z;
	const int32 W = T == ESalRoad::Runway ? 200 : 9; for (int32 it = 0; it < 2; it++) { for (int32 i = 0; i < n; i++) { float s = 0; int32 c = 0; const int32 w = FMath::Min3(W, i + (T == ESalRoad::Runway ? 200 : 0), n - 1 - i + (T == ESalRoad::Runway ? 200 : 0)); for (int32 j = FMath::Max(0, i - w); j <= FMath::Min(n - 1, i + w); j++) { s += Z[j]; c++; } R.Z[i] = s / c; } Z = R.Z; }
	const uint8 TA = T == ESalRoad::Asphalt ? 255 : T == ESalRoad::Runway ? 170 : T == ESalRoad::Gravel ? 100 : 60;
	// rasterise distance field + dash phase; carve base heights so later roads/paths join smoothly
	float SAcc = 0; const float Reach = FMath::Max(800.f, HalfW + 300.f);
	for (int32 i = 0; i + 1 < n; i++)
	{
		const FVector2D a = R.P[i], b = R.P[i + 1], ab = b - a; const float L = ab.Size(); if (L < 1) continue; const int32 x0 = FMath::Max(0, (int32)((FMath::Min(a.X, b.X) - Reach + Half) / SCell)), x1 = FMath::Min(SN - 1, (int32)((FMath::Max(a.X, b.X) + Reach + Half) / SCell) + 1), y0 = FMath::Max(0, (int32)((FMath::Min(a.Y, b.Y) - Reach + Half) / SCell)), y1 = FMath::Min(SN - 1, (int32)((FMath::Max(a.Y, b.Y) + Reach + Half) / SCell) + 1);
		for (int32 y = y0; y <= y1; y++) for (int32 x = x0; x <= x1; x++)
		{
			const FVector2D p((x + 0.5f) * SCell - Half, (y + 0.5f) * SCell - Half); const float t = FMath::Clamp((float)(FVector2D::DotProduct(p - a, ab) / (L * L)), 0.f, 1.f), d = FVector2D::Distance(p, a + ab * t);
			// R: distance beyond the road edge (128 = edge, 0.32/cm), G: signed distance to centreline, B: triangle wave along the road (dashes), A: type
			const float Rel = d - HalfW, Sg = (ab.X * (p.Y - a.Y) - ab.Y * (p.X - a.X)) >= 0 ? 1.f : -1.f; const int32 V = FMath::Clamp(FMath::RoundToInt(128 + Rel * 0.32f), 0, 255); FColor& C = Road[y * SN + x]; const bool bRw = T == ESalRoad::Runway;
			if (V < 255 && (C.A == 0 || V < C.R || (TA > C.A && V < 128))) { const float ph = FMath::Frac((SAcc + t * L) / (bRw ? 6000.f : 1200.f)); C = FColor(V, FMath::Clamp(FMath::RoundToInt(128 + Sg * d * (bRw ? 0.07f : 0.25f)), 0, 255), 255 * FMath::Abs(ph * 2 - 1), TA); }
		}
		SAcc += L;
	}
	Roads.Add(MoveTemp(R));
}
void FSalWorld::MakeRoads()
{
	Road.Init(FColor(255, 128, 128, 0), SN * SN);
	const FSalPOI Af = POIs[0]; const FVector2D AC(Af.Pos), U = Rot(FVector2D(1, 0), Af.Yaw), V = Rot(FVector2D(0, 1), Af.Yaw);
	AddRoad({ AC - U * 41000 - V * 3500, AC + U * 41000 - V * 3500 }, 1500, ESalRoad::Runway); AddRoad({ AC - U * 30000 - V * 3500, AC - U * 28000 + V * 1500, AC - U * 26000 + V * 2500, AC + U * 26000 + V * 2500, AC + U * 28000 + V * 1500, AC + U * 30000 - V * 3500 }, 650, ESalRoad::Runway);
	AddRoad({ AC - U * 9000 + V * 5600, AC + U * 9000 + V * 5600 }, 2600, ESalRoad::Runway); for (float o : { -6000.f, 6000.f }) AddRoad({ AC + U * o + V * 2500, AC + U * o + V * 5600 }, 650, ESalRoad::Runway);
	for (const FSalPOI& P : POIs) if (P.Type == ESalPOI::Town)
	{
		const FVector2D C(P.Pos), X = Rot(FVector2D(1, 0), P.Yaw), Y = Rot(FVector2D(0, 1), P.Yaw); for (float o : { -8200.f, 0.f, 8200.f }) AddRoad({ C - X * 15800 + Y * o, C - X * 5000 + Y * (o + Rng.FRandRange(-250.f, 250.f)), C + X * 5000 + Y * (o + Rng.FRandRange(-250.f, 250.f)), C + X * 15800 + Y * o }, 340, ESalRoad::Asphalt);
		for (float o : { -10500.f, -3600.f, 3600.f, 10500.f }) AddRoad({ C + X * o - Y * 11500, C + X * (o + Rng.FRandRange(-200.f, 200.f)), C + X * o + Y * 11500 }, 340, ESalRoad::Asphalt);
	}
	else if (P.Type == ESalPOI::Village) { const FVector2D C(P.Pos), X = Rot(FVector2D(1, 0), P.Yaw), Y = Rot(FVector2D(0, 1), P.Yaw); AddRoad({ C - X * 7800, C - X * 2500 + Y * 500, C + X * 2500 - Y * 400, C + X * 7800 }, 340, ESalRoad::Asphalt); AddRoad({ C + Y * 100, C + Y * 3000 + X * 600, C + Y * 5600 + X * 300 }, 220, ESalRoad::Gravel); }
	// network: greedy MST between road-connected POIs + a few loops
	TArray<int32> Id; for (int32 i = 0; i < POIs.Num(); i++) if (POIs[i].Type <= ESalPOI::Lighthouse) Id.Add(i);
	auto Gate = [&](int32 i) -> FVector2D { const FSalPOI& P = POIs[i]; const FVector2D C(P.Pos); switch (P.Type) { case ESalPOI::Airfield: return AC + V * 9800; case ESalPOI::Harbour: return C - Rot(FVector2D(1, 0), P.Yaw) * 6500; case ESalPOI::Base: return C + Rot(FVector2D(7800, 0), P.Yaw); case ESalPOI::Industrial: return C + Rot(FVector2D(7600, 0), P.Yaw); case ESalPOI::Radar: return C + Rot(FVector2D(2300, 0), P.Yaw); case ESalPOI::Farm: return C + Rot(FVector2D(2600, 0), P.Yaw); case ESalPOI::Lighthouse: return C - Rot(FVector2D(1000, 0), P.Yaw); default: return C; } };
	TArray<int32> In; In.Add(Id[0]); TArray<int32> Out = Id; Out.RemoveAt(0); TArray<TPair<int32, int32>> E;
	while (Out.Num()) { float Bd = 1e18; int32 ba = 0, bb = 0; for (int32 a : In) for (int32 b : Out) { const float d = FVector::Dist2D(POIs[a].Pos, POIs[b].Pos); if (d < Bd) { Bd = d; ba = a; bb = b; } } In.Add(bb); Out.Remove(bb); E.Add({ ba, bb }); }
	E.Sort([&](const TPair<int32, int32>& a, const TPair<int32, int32>& b) { auto Mi = [&](const TPair<int32, int32>& p) { return POIs[p.Key].Type == ESalPOI::Farm || POIs[p.Value].Type == ESalPOI::Farm || POIs[p.Value].Type == ESalPOI::Lighthouse || POIs[p.Value].Type == ESalPOI::Radar; }; return !Mi(a) && Mi(b); });
	for (int32 k = 0; k < 4; k++) { const int32 a = Id[Rng.RandRange(0, Id.Num() - 1)], b = Id[Rng.RandRange(0, Id.Num() - 1)]; if (a != b && FVector::Dist2D(POIs[a].Pos, POIs[b].Pos) < 95000) E.Add({ a, b }); }
	int32 n = 0; for (auto& e : E) { const ESalPOI T1 = POIs[e.Key].Type, T2 = POIs[e.Value].Type; const bool Minor = T1 >= ESalPOI::Radar || T2 >= ESalPOI::Radar || n >= Id.Num() - 1; AddRoad(FindPath(Gate(e.Key), Gate(e.Value)), Minor ? 230 : 340, Minor ? (Rng.FRand() < 0.5f ? ESalRoad::Dirt : ESalRoad::Gravel) : ESalRoad::Asphalt); n++; }
	for (int32 k = 0; k < 7; k++)
	{
		const FSalRoad& R = Roads[Rng.RandRange(0, Roads.Num() - 1)]; if (R.Type == ESalRoad::Runway || R.P.Num() < 60) continue; const int32 i = R.P.Num() / 2 + Rng.RandRange(-10, 10); bool bNear = false; for (auto& P : POIs) if (FVector2D::Distance(FVector2D(P.Pos), R.P[i]) < P.Radius + 3000) bNear = true; if (bNear) continue;
		FSalPOI P; P.Type = ESalPOI::Checkpoint; P.Name = TEXT("Checkpoint"); P.Pos = FVector(R.P[i], R.Z[i]); P.Radius = 2500; const FVector2D D = R.P[i + 1] - R.P[i]; P.Yaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); POIs.Add(P);
	}
}

void FSalWorld::CarveFull()
{
	// upsample 3 m base to 0.75 m with bicubic + detail, then press the roads in
	H.SetNumUninitialized(HN * HN); const uint32 S = Seed; auto BR = [&](int32 x, int32 y) { return B[FMath::Clamp(y, 0, BN - 1) * BN + FMath::Clamp(x, 0, BN - 1)]; };
	auto CR = [](float p0, float p1, float p2, float p3, float t) { return p1 + 0.5f * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0))); };
	ParallelFor(HN, [&](int32 y)
	{
		const float fy = y * 0.25f; const int32 iy = (int32)fy; const float v = fy - iy;
		for (int32 x = 0; x < HN; x++)
		{
			const float fx = x * 0.25f; const int32 ix = (int32)fx; const float u = fx - ix; float r[4]; for (int32 k = 0; k < 4; k++) r[k] = CR(BR(ix - 1, iy - 1 + k), BR(ix, iy - 1 + k), BR(ix + 1, iy - 1 + k), BR(ix + 2, iy - 1 + k), u); float h = CR(r[0], r[1], r[2], r[3], v);
			const float X = (x * Cell - Half) * 0.01f, Y = (y * Cell - Half) * 0.01f; const float sl = FMath::Sqrt(FMath::Square(BR(ix + 1, iy) - BR(ix, iy)) + FMath::Square(BR(ix, iy + 1) - BR(ix, iy))) / BCell;
			if (h > -400) { const float K = SStep(0.25f, 0.9f, sl); h += (10 + 30 * SStep(0.1f, 0.4f, sl)) * Fbm(X / 9, Y / 9, 3, S + 51) + K * 210 * (Ridged(X / 16, Y / 16, 4, S + 52) - 0.45f) + 22 * Fbm(X / 34, Y / 34, 2, S + 53) * FMath::Min(1.f, FMath::Max(0.f, h - 100) / 200); }
			H[y * HN + x] = Encode(h);
		}
	});
	// roads: blend heights to the road profile within half width + shoulder
	TArray<float> W, Zt; W.Init(1e9f, HN * HN); Zt.Init(0.f, HN * HN); 
	for (const FSalRoad& R : Roads)
	{
		const float Sh = R.Type == ESalRoad::Runway ? 1800.f : 750.f, Reach = R.HalfW + Sh;
		for (int32 i = 0; i + 1 < R.P.Num(); i++)
		{
			const FVector2D a = R.P[i], b = R.P[i + 1], ab = b - a; const double L2 = ab.SizeSquared(); if (L2 < 1) continue; const int32 x0 = FMath::Max(0, (int32)((FMath::Min(a.X, b.X) - Reach + Half) / Cell)), x1 = FMath::Min(HN - 1, (int32)((FMath::Max(a.X, b.X) + Reach + Half) / Cell) + 1), y0 = FMath::Max(0, (int32)((FMath::Min(a.Y, b.Y) - Reach + Half) / Cell)), y1 = FMath::Min(HN - 1, (int32)((FMath::Max(a.Y, b.Y) + Reach + Half) / Cell) + 1);
			for (int32 y = y0; y <= y1; y++) for (int32 x = x0; x <= x1; x++) { const FVector2D p(x * Cell - Half, y * Cell - Half); const float t = FMath::Clamp((float)(FVector2D::DotProduct(p - a, ab) / L2), 0.f, 1.f), d = FMath::Max(0.f, (float)FVector2D::Distance(p, a + ab * t) - R.HalfW - 60) / Sh; const int32 k = y * HN + x; if (d < W[k]) { W[k] = d; Zt[k] = FMath::Lerp(R.Z[i], R.Z[i + 1], t); } }
		}
	}
	ParallelFor(HN, [&](int32 y) { for (int32 x = 0; x < HN; x++) { const int32 k = y * HN + x; if (W[k] < 1) { const float h = Decode(H[k]), w = 1 - SStep(0, 1, W[k]); const float camber = W[k] <= 0 ? 0 : -14.f * FMath::Exp(-FMath::Square((W[k] - 0.14f) / 0.09f)); H[k] = Encode(FMath::Lerp(h, Zt[k], w) + camber); } } });
}

// ------------------------------------------------------------------ placement helpers
void FSalWorld::Block(const FVector2D& P, float R) { const int32 i = Blocks.Add(FVector4f(P.X, P.Y, R, 0)); for (double y = P.Y - R; y < P.Y + R + 2000; y += 2000) for (double x = P.X - R; x < P.X + R + 2000; x += 2000) BlockGrid.Add(BKey(x, y), i); }
bool FSalWorld::Free(const FVector2D& P, float R) const
{
	for (double y = P.Y - R; y < P.Y + R + 2000; y += 2000) for (double x = P.X - R; x < P.X + R + 2000; x += 2000) for (auto It = BlockGrid.CreateConstKeyIterator(BKey(x, y)); It; ++It) { const FVector4f& b = Blocks[It.Value()]; if (FMath::Square(b.X - P.X) + FMath::Square(b.Y - P.Y) < FMath::Square(b.Z + R)) return false; }
	return true;
}
FLinearColor FSalWorld::Stucco()
{
	static const FLinearColor C[] = { {0.72f,0.66f,0.55f}, {0.80f,0.76f,0.68f}, {0.66f,0.52f,0.36f}, {0.62f,0.60f,0.56f}, {0.70f,0.46f,0.33f}, {0.55f,0.60f,0.58f}, {0.76f,0.62f,0.42f}, {0.50f,0.52f,0.55f}, {0.78f,0.72f,0.60f}, {0.58f,0.44f,0.36f} }; return C[Rng.RandRange(0, 9)];
}
bool FSalWorld::AddBuilding(FVector2D C, float Yaw, ESalStyle S, int32 NX, int32 NY, int32 Fl, int32 Roof, int32 Kind, float Pad, bool bForce)
{
	const float HX = NX * 150.f, HY = NY * 150.f; const float r = FMath::Min(HX, HY); TArray<FVector2D, TInlineAllocator<16>> Cs; const float Lm = FMath::Max(HX, HY) - r; const int32 n = FMath::CeilToInt(Lm / r); for (int32 i = -n; i <= n; i++) Cs.Add(C + Rot((HX > HY ? FVector2D(1, 0) : FVector2D(0, 1)) * (n ? Lm * i / n : 0), Yaw));
	if (!bForce) for (const FVector2D& c : Cs) if (!Free(c, r * 1.15f + Pad)) return false;
	float mn = 1e9, mx = -1e9, s = 0; int32 k = 0; for (float a : { -1.f, 0.f, 1.f }) for (float b : { -1.f, 0.f, 1.f }) { const FVector2D p = C + Rot(FVector2D(HX * a, HY * b), Yaw); const float h = HeightAt(p.X, p.Y); mn = FMath::Min(mn, h); mx = FMath::Max(mx, h); s += h; k++; const FColor R = RoadAt(p.X, p.Y); if (!bForce && R.A > 0 && R.A != 170 && R.R < 150) return false; if (!bForce && h < 150) return false; }
	if (!bForce && mx - mn > 330) return false; const float Z = s / k * 0.6f + mx * 0.4f + 12; FlattenFull(C, Yaw, HX + 90, HY + 90, 420, Z - 9);
	FSalBuildingPlan P; P.Pos = FVector(C, Z); P.Yaw = Yaw; P.Style = S; P.NX = NX; P.NY = NY; P.Floors = Fl; P.Roof = Roof; P.Kind = Kind; P.Seed = Rng.RandRange(1, 1 << 30); P.Tint = S == ESalStyle::Con ? Stucco() : S == ESalStyle::Brk ? FLinearColor(1, 1, 1) * Rng.FRandRange(0.75f, 1.05f) : S == ESalStyle::Ind ? (Rng.FRand() < 0.4f ? FLinearColor(0.36f, 0.44f, 0.50f) : Rng.FRand() < 0.5f ? FLinearColor(0.62f, 0.63f, 0.62f) : FLinearColor(0.42f, 0.46f, 0.36f)) : FLinearColor(0.75f, 0.74f, 0.70f); P.Ruin = Rng.FRand() < 0.22f ? Rng.RandRange(60, 255) : 0;
	Buildings.Add(P); for (const FVector2D& c : Cs) Block(c, r * 1.2f);
	const int32 R = FMath::CeilToInt((FMath::Max(HX, HY) * 1.42f + 500) / SCell), cx = (C.X + Half) / SCell, cy = (C.Y + Half) / SCell; for (int32 y = cy - R; y <= cy + R; y++) for (int32 x = cx - R; x <= cx + R; x++) if (x >= 0 && y >= 0 && x < SN && y < SN) { const FVector2D l = Rot(FVector2D((x + 0.5f) * SCell - Half, (y + 0.5f) * SCell - Half) - C, -Yaw); const float d = FMath::Max(FMath::Abs(l.X) - HX, FMath::Abs(l.Y) - HY); FColor& c = Splat[y * SN + x]; c.B = FMath::Max<int32>(c.B, 210 * (1 - SStep(20, 480, d))); c.R = c.R * SStep(0, 700, d); c.G = c.G * SStep(0, 400, d); }
	return true;
}
void FSalWorld::Prop(const TCHAR* M, FVector2D P, float Yaw, float BlockR, FLinearColor T, float ZOff, float Scale, bool bAlign)
{
	FSalProp A; A.Mesh = M; const float Z = HeightAt(P.X, P.Y); FQuat Q = FRotator(0, Yaw, 0).Quaternion(); if (bAlign) Q = FQuat::FindBetweenNormals(FVector::UpVector, NormalAt(P.X, P.Y, 150)) * Q; A.T = FTransform(Q, FVector(P, Z + ZOff), FVector(Scale)); A.Tint = T; Props.Add(A); if (BlockR > 0) Block(P, BlockR);
}
void FSalWorld::Vehicle(const TCHAR* Id, FVector2D P, float Yaw, float BlockR) { Vehicles.Add({ Id, FVector(P, HeightAt(P.X, P.Y)), Yaw }); Block(P, BlockR); }

// ------------------------------------------------------------------ settlements
void FSalWorld::BuildTown(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); }; const float Ys[] = { -8200, 0, 8200 }, Xs[] = { -10500, -3600, 3600, 10500 };
	Block(W(0, 0), 1700); Prop(TEXT("SM_prop_market_stall"), W(700, 600), P.Yaw + 20, 0); Prop(TEXT("SM_prop_market_stall"), W(-800, 700), P.Yaw - 10, 0); Prop(TEXT("SM_wreck_apc"), W(300, -500), P.Yaw + 63, 0);
	for (int32 si = 0; si < 3; si++) for (int32 sd = -1; sd <= 1; sd += 2)
	{
		float x = -15500; while (x < 15500)
		{
			const float dc = FVector2D(x, Ys[si]).Size(); const bool bCore = dc < 9000; const int32 ny = Rng.RandRange(3, bCore ? 6 : 4), nx = Rng.RandRange(3, 4), Fl = bCore ? Rng.RandRange(2, 4) : Rng.RandRange(1, 2); const float L = ny * 300.f; bool cross = false; for (float X : Xs) if (FMath::Abs(x + L / 2 - X) < L / 2 + 560) { x = X + 570; cross = true; break; } if (cross) continue;
			const float off = (si == 1 ? 420 : 330) + 240 + nx * 150.f + (bCore ? 0 : Rng.FRandRange(0.f, 350.f)); const ESalStyle S = Rng.FRand() < (bCore ? 0.45f : 0.22f) ? ESalStyle::Brk : ESalStyle::Con;
			AddBuilding(W(x + L / 2, Ys[si] + sd * off), P.Yaw + (sd > 0 ? -90 : 90), S, nx, ny, Fl, bCore && Fl > 2 ? 0 : 1, bCore ? (Rng.FRand() < 0.45f ? 2 : 1) : 0, 40); x += L + (bCore ? Rng.FRandRange(40.f, 420.f) : Rng.FRandRange(500.f, 1200.f));
		}
	}
	for (float X : Xs) for (int32 sd = -1; sd <= 1; sd += 2) for (float y = -11500; y < 11500;) { const int32 ny = Rng.RandRange(3, 4), nx = 3; const float L = ny * 300.f; AddBuilding(W(X + sd * (310 + 260 + nx * 150), y + L / 2), P.Yaw + (sd > 0 ? 180 : 0), Rng.FRand() < 0.3f ? ESalStyle::Brk : ESalStyle::Con, nx, ny, Rng.RandRange(1, 3), 1, 0, 60); y += L + Rng.FRandRange(200.f, 900.f); }
	for (int32 si = 0; si < 3; si++) for (float x = -15000; x < 15000; x += 2400) for (int32 sd = -1; sd <= 1; sd += 2) { const FVector2D q = W(x + (sd > 0 ? 1200 : 0), Ys[si] + sd * 520); if (Free(q, 40)) Prop(TEXT("SM_prop_street_lamp"), q, P.Yaw + (sd > 0 ? -90 : 90), 40); }
	static const TCHAR* Cars[] = { TEXT("SM_car_sedan"), TEXT("SM_car_van"), TEXT("SM_wreck_sedan"), TEXT("SM_wreck_mule"), TEXT("SM_car_sedan"), TEXT("SM_wreck_bus") };
	for (int32 i = 0; i < 34; i++) { const int32 si = Rng.RandRange(0, 2); const FVector2D q = W(Rng.FRandRange(-15000.f, 15000.f), Ys[si] + (Rng.FRand() < 0.5f ? -1 : 1) * 235); if (Free(q, 260)) { static const FLinearColor CC[] = { {0.55f,0.55f,0.55f}, {0.05f,0.06f,0.08f}, {0.30f,0.05f,0.04f}, {0.10f,0.16f,0.25f}, {0.45f,0.42f,0.34f} }; Prop(Cars[Rng.RandRange(0, 5)], q, P.Yaw + (Rng.FRand() < 0.5f ? 0 : 180) + Rng.FRandRange(-7.f, 7.f), 260, CC[Rng.RandRange(0, 4)]); } }
	static const TCHAR* St[] = { TEXT("SM_prop_dumpster"), TEXT("SM_prop_bench"), TEXT("SM_prop_barrier_jersey"), TEXT("SM_prop_pallets"), TEXT("SM_prop_oil_drum"), TEXT("SM_prop_sandbags_straight"), TEXT("SM_prop_tyres"), TEXT("SM_rubble_pile_01"), TEXT("SM_rubble_pile_02"), TEXT("SM_prop_crate_wood") };
	for (int32 i = 0; i < 190; i++) { const FVector2D q = W(Rng.FRandRange(-15500.f, 15500.f), Rng.FRandRange(-11500.f, 11500.f)); const FColor R = RoadAt(q.X, q.Y); if (R.A && R.R < 120 && Rng.FRand() < 0.8f) continue; if (Free(q, 150)) Prop(St[Rng.RandRange(0, 9)], q, Rng.FRandRange(0.f, 360.f), 150, FLinearColor::White, 0, 1, true); }
	Vehicle(TEXT("mule"), W(-4300, -620), P.Yaw, 380); Vehicle(TEXT("warden"), W(4500, 700), P.Yaw + 180, 380); Vehicle(TEXT("bastion"), W(-1000, -1000), P.Yaw + 45, 600);
}
void FSalWorld::BuildVillage(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); };
	for (int32 sd = -1; sd <= 1; sd += 2) for (float x = -7300 + Rng.FRandRange(0.f, 900.f); x < 7300;)
	{
		const int32 ny = Rng.RandRange(3, 4), nx = Rng.RandRange(2, 3); const float L = ny * 300.f, off = 300 + Rng.FRandRange(380.f, 900.f) + nx * 150; const FVector2D Q = W(x + L / 2, sd * off);
		if (AddBuilding(Q, P.Yaw + (sd > 0 ? -90 : 90) + Rng.FRandRange(-7.f, 7.f), Rng.FRand() < 0.25f ? ESalStyle::Brk : ESalStyle::Con, nx, ny, Rng.FRand() < 0.45f ? 2 : 1, Rng.FRand() < 0.85f ? 1 : 2, 0, 150))
		{
			const TCHAR* F = Rng.FRand() < 0.5f ? TEXT("SM_prop_wall_stone") : TEXT("SM_prop_fence_wood"); for (int32 k = 0; k < 6; k++) { const FVector2D q = W(x - 350 + (k < 3 ? 0 : L + 700), sd * (off - 250 + (k % 3) * 300)); if (Free(q, 60) && Rng.FRand() < 0.82f) Prop(F, q, P.Yaw, 0, FLinearColor::White, 0, 1, true); }
			if (Rng.FRand() < 0.6f) { static const TCHAR* Y[] = { TEXT("SM_prop_pallets"), TEXT("SM_prop_crate_wood"), TEXT("SM_prop_oil_drum"), TEXT("SM_prop_tyres"), TEXT("SM_tree_log") }; const FVector2D q = W(x + Rng.FRandRange(0.f, L), sd * (off + nx * 150 + 320)); if (Free(q, 120)) Prop(Y[Rng.RandRange(0, 4)], q, Rng.FRandRange(0.f, 360.f), 120, FLinearColor::White, 0, 1, true); }
		}
		x += L + Rng.FRandRange(700.f, 1900.f);
	}
	for (float y = 1400; y < 5400; y += 1700) for (int32 sd = -1; sd <= 1; sd += 2) AddBuilding(W(sd * 1150 + 400, y), P.Yaw + (sd > 0 ? 180 : 0), ESalStyle::Con, 2, 3, 1, 1, 0, 120);
	for (float x = -7600; x < 7600; x += 3300) { const FVector2D q = W(x, -420); if (Free(q, 40)) Prop(TEXT("SM_prop_power_pole"), q, P.Yaw + 90, 40); }
	const FVector2D q = W(Rng.FRandRange(-5000.f, 5000.f), 200); Vehicle(Rng.FRand() < 0.6f ? TEXT("mule") : TEXT("warden"), q, P.Yaw, 380); for (int32 i = 0; i < 3; i++) { const FVector2D r = W(Rng.FRandRange(-7000.f, 7000.f), -190); if (Free(r, 260)) Prop(Rng.FRand() < 0.5f ? TEXT("SM_car_sedan") : TEXT("SM_wreck_sedan"), r, P.Yaw + Rng.FRandRange(-12.f, 12.f), 260, FLinearColor(0.25f, 0.27f, 0.3f)); }
}
void FSalWorld::BuildHarbour(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); }; // +x = out to sea; shoreline near x=5500
	AddRoad({ W(-6500, 0), W(-2500, 0), W(3000, 200) }, 340, ESalRoad::Asphalt);
	for (float y = -9000; y <= 9000; y += 600) for (float x = 4600; x <= 5200; x += 300) { FSalProp A; A.Mesh = TEXT("SM_prop_pier_concrete"); A.T = FTransform(FRotator(0, P.Yaw, 0), FVector(W(x, y), 262)); if (x == 4600 || 1) Props.Add(A); }
	for (int32 k = 0; k < 3; k++) { const float y = -6200 + k * 6200; for (float x = 5500; x < 11000; x += 300) for (int32 o = 0; o < 1; o++) { FSalProp A; A.Mesh = TEXT("SM_prop_pier_concrete"); A.T = FTransform(FRotator(0, P.Yaw, 0), FVector(W(x, y), 262)); Props.Add(A); } Vehicles.Add({ TEXT("rhib"), FVector(W(8200, y + 620), 20), P.Yaw }); if (k == 1) Vehicles.Add({ TEXT("rhib"), FVector(W(9800, y - 620), 20), P.Yaw + 180 }); }
	Prop(TEXT("SM_prop_gantry_crane"), W(4300, -2900), P.Yaw, 900); for (int32 i = 0; i < 4; i++) AddBuilding(W(-3200, -8600 + i * 5200), P.Yaw, ESalStyle::Ind, 4, 6, 1, 2, 3, 80);
	static const FLinearColor CC[] = { {0.35f,0.08f,0.05f}, {0.05f,0.14f,0.28f}, {0.10f,0.24f,0.14f}, {0.42f,0.26f,0.06f}, {0.45f,0.46f,0.46f} };
	for (int32 r = 0; r < 9; r++) for (int32 c = 0; c < 3; c++) if (Rng.FRand() < 0.78f) { const FVector2D q = W(1100 + c * 800, -8200 + r * 1900 + (r > 3 ? 1200 : 0)); if (!Free(q, 280)) continue; const int32 St = Rng.RandRange(1, 3); for (int32 s = 0; s < St; s++) Prop(Rng.FRand() < 0.16f ? TEXT("SM_prop_container_open") : TEXT("SM_prop_container"), q + FVector2D(Rng.FRandRange(-12.f, 12.f), Rng.FRandRange(-12.f, 12.f)), P.Yaw + 90 + Rng.FRandRange(-1.5f, 1.5f), 0, CC[Rng.RandRange(0, 4)], s * 259); Block(q, 330); }
	Vehicle(TEXT("warden"), W(-300, 900), P.Yaw + 90); for (int32 i = 0; i < 26; i++) { static const TCHAR* Y[] = { TEXT("SM_prop_pallets"), TEXT("SM_prop_oil_drum"), TEXT("SM_prop_crate_wood"), TEXT("SM_prop_barrier_jersey"), TEXT("SM_prop_tyres") }; const FVector2D q = W(Rng.FRandRange(-4500.f, 4300.f), Rng.FRandRange(-9000.f, 9000.f)); if (Free(q, 130)) Prop(Y[Rng.RandRange(0, 4)], q, Rng.FRandRange(0.f, 360.f), 130); }
	for (float y = -8000; y <= 8000; y += 4000) Prop(TEXT("SM_prop_floodlight"), W(4000, y + 900), P.Yaw, 90);
}
void FSalWorld::BuildAirfield(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); };
	for (int32 i = -1; i <= 1; i++) Prop(TEXT("SM_prop_hangar"), W(i * 5200, 10200), P.Yaw - 90, 1900); AddBuilding(W(9600, 9000), P.Yaw - 90, ESalStyle::Mil, 3, 3, 4, 0, 6, 100); AddBuilding(W(12200, 9300), P.Yaw - 90, ESalStyle::Mil, 3, 6, 1, 0, 4, 100); AddBuilding(W(-10200, 9300), P.Yaw - 90, ESalStyle::Mil, 3, 6, 1, 0, 4, 100); AddBuilding(W(-13200, 9300), P.Yaw - 90, ESalStyle::Ind, 4, 5, 1, 2, 3, 100);
	Vehicle(TEXT("boar"), W(-3000, 5200), P.Yaw - 90, 900); Vehicle(TEXT("boar"), W(-600, 5200), P.Yaw - 90, 900); Vehicle(TEXT("kestrel"), W(3300, 5000), P.Yaw - 90, 900); Vehicle(TEXT("heron"), W(6500, 5000), P.Yaw - 90, 900); Vehicle(TEXT("warden"), W(9000, 7300), P.Yaw, 380); Vehicle(TEXT("mule"), W(-8200, 7300), P.Yaw, 380);
	Prop(TEXT("SM_prop_fuel_tank"), W(15800, 8800), P.Yaw, 600); Prop(TEXT("SM_prop_fuel_tank"), W(15800, 10400), P.Yaw, 600); Prop(TEXT("SM_prop_sat_trailer"), W(11000, 7000), P.Yaw + 200, 300); Prop(TEXT("SM_prop_generator"), W(8300, 8200), P.Yaw, 200); Prop(TEXT("SM_truck_cargo"), W(-9300, 6900), P.Yaw + 90, 450); Prop(TEXT("SM_truck_cargo"), W(1800, 7600), P.Yaw + 8, 450);
	for (float x = -17000; x <= 17000; x += 1300) { const FVector2D q = W(x, 12400); if (Free(q, 100)) Prop(TEXT("SM_prop_fence_chain"), q, P.Yaw + 90, 0, FLinearColor::White, 0, 1, true); } for (int32 i = 0; i < 34; i++) { static const TCHAR* Y[] = { TEXT("SM_prop_sandbags_straight"), TEXT("SM_prop_hesco"), TEXT("SM_prop_crate_ammo"), TEXT("SM_prop_barrier_jersey"), TEXT("SM_prop_oil_drum"), TEXT("SM_prop_pallets") }; const FVector2D q = W(Rng.FRandRange(-15000.f, 15500.f), Rng.FRandRange(7000.f, 11900.f)); if (Free(q, 170)) Prop(Y[Rng.RandRange(0, 5)], q, P.Yaw + 90 * Rng.RandRange(0, 3), 170); }
	for (float x = -40000; x <= 40000; x += 16000) { const FVector2D q = W(x + 3000, -7600 + Rng.FRandRange(-300.f, 300.f)); Prop(TEXT("SM_prop_sandbags_curved"), q, P.Yaw + 180, 200, FLinearColor::White, 0, 1, true); } for (float x = -13000; x <= 13000; x += 5200) Prop(TEXT("SM_prop_floodlight"), W(x + 2600, 8400), P.Yaw - 90, 90);
}
void FSalWorld::BuildBase(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); }; const float HX = 7200, HY = 6200;
	for (float x = -HX; x <= HX; x += 420) for (int32 s = -1; s <= 1; s += 2) { Prop(TEXT("SM_prop_hesco"), W(x, s * HY), P.Yaw + 90, 210); } for (float y = -HY; y <= HY; y += 420) { Prop(TEXT("SM_prop_hesco"), W(-HX, y), P.Yaw, 210); if (FMath::Abs(y) > 700) Prop(TEXT("SM_prop_hesco"), W(HX, y), P.Yaw, 210); }
	for (int32 i = 0; i < 4; i++) Prop(TEXT("SM_prop_guard_tower"), W((i & 1 ? 1 : -1) * (HX - 450), (i & 2 ? 1 : -1) * (HY - 450)), P.Yaw, 260); AddBuilding(W(-4600, 3300), P.Yaw + 90, ESalStyle::Mil, 3, 5, 1, 0, 4, 60); AddBuilding(W(-4600, -3300), P.Yaw + 90, ESalStyle::Mil, 3, 5, 2, 0, 4, 60); AddBuilding(W(-1000, 4500), P.Yaw, ESalStyle::Mil, 3, 3, 1, 0, 5, 60);
	for (int32 i = 0; i < 4; i++) Prop(TEXT("SM_prop_tent_gp"), W(-1200 + i * 950, -4500), P.Yaw + 90, 420); Prop(TEXT("SM_prop_helipad"), W(3600, 3600), P.Yaw, 0); Vehicle(TEXT("kestrel"), W(3600, 3600), P.Yaw, 900); Prop(TEXT("SM_prop_helipad"), W(600, 1100), P.Yaw, 0); Vehicle(TEXT("heron"), W(600, 1100), P.Yaw + 90, 900);
	Vehicle(TEXT("bastion"), W(4300, -2600), P.Yaw, 600); Vehicle(TEXT("warden"), W(5600, -2600), P.Yaw, 380); Vehicle(TEXT("warden"), W(5600, -4100), P.Yaw, 380); Prop(TEXT("SM_prop_howitzer"), W(-5700, 200), P.Yaw + 180, 400); Prop(TEXT("SM_prop_sam_launcher"), W(-2700, 200), P.Yaw + 35, 400); Prop(TEXT("SM_prop_camo_net"), W(4900, -3400), P.Yaw, 0); Prop(TEXT("SM_truck_cargo"), W(2700, -3000), P.Yaw + 90, 450); Prop(TEXT("SM_prop_radio_mast"), W(-6200, -5000), P.Yaw, 200);
	for (int32 i = 0; i < 44; i++) { static const TCHAR* Y[] = { TEXT("SM_prop_sandbags_straight"), TEXT("SM_prop_sandbags_curved"), TEXT("SM_prop_crate_ammo"), TEXT("SM_prop_crate_ammo_open"), TEXT("SM_prop_twall"), TEXT("SM_prop_generator"), TEXT("SM_prop_oil_drum"), TEXT("SM_prop_pallets") }; const FVector2D q = W(Rng.FRandRange(-6700.f, 6700.f), Rng.FRandRange(-5700.f, 5700.f)); if (Free(q, 170)) Prop(Y[Rng.RandRange(0, 7)], q, P.Yaw + 90 * Rng.RandRange(0, 3), 170); }
	for (int32 s = -1; s <= 1; s += 2) { Prop(TEXT("SM_prop_barrier_jersey"), W(HX + 900, s * 420), P.Yaw + 90, 160); Prop(TEXT("SM_prop_barrier_jersey"), W(HX + 1900, -s * 260), P.Yaw + 90, 160); Prop(TEXT("SM_prop_concertina"), W(HX + 600, s * 1900), P.Yaw, 0); }
}
void FSalWorld::BuildIndustrial(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); };
	AddBuilding(W(-3300, -3300), P.Yaw, ESalStyle::Ind, 6, 9, 2, 2, 3, 50); AddBuilding(W(-3600, 2600), P.Yaw, ESalStyle::Ind, 5, 7, 1, 2, 3, 50); AddBuilding(W(2300, 4300), P.Yaw + 90, ESalStyle::Brk, 4, 6, 3, 0, 1, 50); AddBuilding(W(2600, -4700), P.Yaw + 90, ESalStyle::Ind, 4, 6, 1, 2, 3, 50);
	for (int32 i = 0; i < 4; i++) Prop(TEXT("SM_prop_silo"), W(600 + (i % 2) * 750, -1700 + (i / 2) * 800), P.Yaw, 400); Prop(TEXT("SM_prop_fuel_tank"), W(-6400, 5600), P.Yaw, 600); Prop(TEXT("SM_prop_water_tower"), W(5600, 2500), P.Yaw, 400); Prop(TEXT("SM_prop_gantry_crane"), W(3400, 600), P.Yaw + 90, 900);
	static const FLinearColor CC[] = { {0.35f,0.08f,0.05f}, {0.05f,0.14f,0.28f}, {0.42f,0.26f,0.06f} }; static const TCHAR* Y[] = { TEXT("SM_prop_pallets"), TEXT("SM_prop_oil_drum"), TEXT("SM_prop_container"), TEXT("SM_prop_dumpster"), TEXT("SM_prop_barrier_jersey"), TEXT("SM_rubble_pile_01"), TEXT("SM_prop_tyres"), TEXT("SM_prop_crate_wood") };
	for (int32 i = 0; i < 60; i++) { const FVector2D q = W(Rng.FRandRange(-8000.f, 7600.f), Rng.FRandRange(-7000.f, 7000.f)); const int32 k = Rng.RandRange(0, 7); if (Free(q, k == 2 ? 340 : 160)) Prop(Y[k], q, P.Yaw + 90 * Rng.RandRange(0, 3) + Rng.FRandRange(-9.f, 9.f), k == 2 ? 340 : 160, CC[Rng.RandRange(0, 2)]); }
	Vehicle(TEXT("mule"), W(6200, -600), P.Yaw); Vehicle(TEXT("warden"), W(4700, -2300), P.Yaw + 90); Prop(TEXT("SM_truck_cargo"), W(5200, 5200), P.Yaw, 450); for (float x = -8000; x <= 8000; x += 1300) for (int32 s = -1; s <= 1; s += 2) { const FVector2D q = W(x, s * 7300); if (Free(q, 100)) Prop(TEXT("SM_prop_fence_chain"), q, P.Yaw + 90, 0, FLinearColor::White, 0, 1, true); }
}
void FSalWorld::BuildRadar(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); }; Prop(TEXT("SM_prop_radio_mast"), W(-900, 700), P.Yaw, 250); Prop(TEXT("SM_prop_sat_trailer"), W(500, 900), P.Yaw + 30, 300); AddBuilding(W(-500, -900), P.Yaw, ESalStyle::Mil, 2, 4, 1, 0, 5, 30, true); Prop(TEXT("SM_prop_generator"), W(900, -1500), P.Yaw, 200); Prop(TEXT("SM_prop_sam_launcher"), W(1500, -300), P.Yaw, 300);
	for (int32 i = 0; i < 9; i++) { const float a = i * 40; if (a > 330 || a < 25) continue; Prop(TEXT("SM_prop_sandbags_straight"), W(2100 * FMath::Cos(FMath::DegreesToRadians(a)), 1800 * FMath::Sin(FMath::DegreesToRadians(a))), P.Yaw + a, 160, FLinearColor::White, 0, 1, true); } Prop(TEXT("SM_prop_crate_ammo"), W(300, -1700), 20, 100); Vehicle(TEXT("mule"), W(1700, 900), P.Yaw + 90);
}
void FSalWorld::BuildFarm(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); }; AddBuilding(W(0, -900), P.Yaw, ESalStyle::Con, 3, 4, 2, 1, 0, 50); AddBuilding(W(-2000, 1300), P.Yaw + 90, ESalStyle::Ind, 4, 5, 1, 2, 3, 50); Prop(TEXT("SM_prop_silo"), W(-3300, -500), 0, 400); if (Rng.FRand() < 0.6f) Vehicle(TEXT("mule"), W(1500, 900), P.Yaw + 30);
	for (int32 i = 0; i < 8; i++) { static const TCHAR* Y[] = { TEXT("SM_prop_pallets"), TEXT("SM_prop_oil_drum"), TEXT("SM_tree_log"), TEXT("SM_prop_crate_wood") }; const FVector2D q = W(Rng.FRandRange(-3300.f, 2600.f), Rng.FRandRange(-3000.f, 3000.f)); if (Free(q, 130)) Prop(Y[Rng.RandRange(0, 3)], q, Rng.FRandRange(0.f, 360.f), 130, FLinearColor::White, 0, 1, true); }
	// ploughed / wheat plots around the farm
	for (int32 k = 0; k < 4; k++)
	{
		const float Yw = P.Yaw + k * 90; const FVector2D F = C + Rot(FVector2D(7600, Rng.FRandRange(-2500.f, 2500.f)), Yw); const float hx = Rng.FRandRange(2600.f, 3800.f), hy = Rng.FRandRange(3000.f, 5200.f); if (BaseAt(F.X, F.Y) < 350 || Slope(F.X, F.Y, 2500) > 0.12f) continue; const uint8 Kind = k & 1 ? 255 : 150;
		const int32 R = (hx + hy) / SCell, cx = (F.X + Half) / SCell, cy = (F.Y + Half) / SCell; for (int32 y = cy - R; y <= cy + R; y++) for (int32 x = cx - R; x <= cx + R; x++) if (x >= 0 && y >= 0 && x < SN && y < SN) { const FVector2D l = Rot(FVector2D((x + 0.5f) * SCell - Half, (y + 0.5f) * SCell - Half) - F, -Yw); const FColor Rd = Road[y * SN + x]; if (FMath::Abs(l.X) < hx && FMath::Abs(l.Y) < hy && (Rd.A == 0 || Rd.R > 190) && Splat[y * SN + x].B < 60) { Splat[y * SN + x].G = Kind; Splat[y * SN + x].R = 0; } }
	}
}
void FSalWorld::BuildLighthouse(const FSalPOI& P) { const FVector2D C(P.Pos); Prop(TEXT("SM_prop_lighthouse"), C, P.Yaw, 500); AddBuilding(C + Rot(FVector2D(-1300, 500), P.Yaw), P.Yaw, ESalStyle::Con, 2, 3, 1, 1, 0, 30, true); for (int32 i = 0; i < 6; i++) Prop(TEXT("SM_prop_wall_stone"), C + Rot(FVector2D(650, -750 + i * 300), P.Yaw), P.Yaw, 0, FLinearColor::White, 0, 1, true); }
void FSalWorld::BuildCheckpoint(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); }; Prop(TEXT("SM_prop_barrier_jersey"), W(-600, -210), P.Yaw + 90, 150); Prop(TEXT("SM_prop_barrier_jersey"), W(0, 210), P.Yaw + 90, 150); Prop(TEXT("SM_prop_barrier_jersey"), W(600, -210), P.Yaw + 90, 150); Prop(TEXT("SM_prop_sandbags_curved"), W(200, 700), P.Yaw + 90, 200, FLinearColor::White, 0, 1, true); Prop(TEXT("SM_prop_sandbags_curved"), W(-300, -760), P.Yaw - 90, 200, FLinearColor::White, 0, 1, true);
	Prop(TEXT("SM_prop_hedgehog"), W(-1200, 150), 30, 100); Prop(TEXT("SM_prop_hedgehog"), W(-1500, -180), 80, 100); Prop(Rng.FRand() < 0.5f ? TEXT("SM_wreck_warden") : TEXT("SM_wreck_bastion"), W(1500, 260), P.Yaw + 24, 400); Prop(TEXT("SM_prop_crate_ammo"), W(350, 950), P.Yaw, 90); Prop(TEXT("SM_prop_tent_gp"), W(-300, 1500), P.Yaw, 420, FLinearColor::White, 0, 1, true); Prop(TEXT("SM_prop_concertina"), W(-1600, 700), P.Yaw, 0, FLinearColor::White, 0, 1, true);
}
void FSalWorld::BuildBunkers(const FSalPOI& P)
{
	const FVector2D C(P.Pos); auto W = [&](float x, float y) { return C + Rot(FVector2D(x, y), P.Yaw); }; AddBuilding(C, P.Yaw, ESalStyle::Mil, 2, 3, 1, 0, 5, 20); AddBuilding(W(-300, 2200), P.Yaw + 8, ESalStyle::Mil, 2, 2, 1, 0, 5, 20); for (int32 i = -4; i <= 4; i++) { const FVector2D q = W(1500 + Rng.FRandRange(-300.f, 600.f), i * 620); if (HeightAt(q.X, q.Y) > -150) Prop(TEXT("SM_prop_hedgehog"), q, Rng.FRandRange(0.f, 360.f), 100, FLinearColor::White, 0, 1, true); if (i & 1) Prop(TEXT("SM_prop_concertina"), W(1000, i * 620), P.Yaw, 0, FLinearColor::White, 0, 1, true); else Prop(TEXT("SM_prop_sandbags_straight"), W(650, i * 480), P.Yaw, 160, FLinearColor::White, 0, 1, true); }
	Prop(TEXT("SM_prop_crate_ammo_open"), W(-600, 600), P.Yaw, 90);
}

void FSalWorld::Settle()
{
	Progress = 0.62f; TArray<FSalPOI> L = POIs;
	for (const FSalPOI& P : L) switch (P.Type)
	{
		case ESalPOI::Airfield: BuildAirfield(P); break; case ESalPOI::Town: BuildTown(P); break; case ESalPOI::Harbour: BuildHarbour(P); break; case ESalPOI::Village: BuildVillage(P); break; case ESalPOI::Base: BuildBase(P); break; case ESalPOI::Industrial: BuildIndustrial(P); break;
		case ESalPOI::Radar: BuildRadar(P); break; case ESalPOI::Farm: BuildFarm(P); break; case ESalPOI::Lighthouse: BuildLighthouse(P); break; case ESalPOI::Checkpoint: BuildCheckpoint(P); break; case ESalPOI::Bunkers: BuildBunkers(P); break;
		case ESalPOI::Frigate: for (const TCHAR* M : { TEXT("SM_frigate_Hull"), TEXT("SM_frigate_Super"), TEXT("SM_frigate_Mast"), TEXT("SM_frigate_Fittings") }) { FSalProp A; A.Mesh = M; A.T = FTransform(FRotator(0, P.Yaw, 0), FVector(P.Pos.X, P.Pos.Y, 0)); Props.Add(A); } Vehicles.Add({ TEXT("rhib"), FVector(FVector2D(P.Pos) + Rot(FVector2D(0, 1900), P.Yaw), 20), P.Yaw }); break;
		case ESalPOI::CargoShip: { FSalProp A; A.Mesh = TEXT("SM_ship_cargo"); A.T = FTransform(FRotator(2, P.Yaw, 7), FVector(P.Pos.X, P.Pos.Y, -60)); Props.Add(A); break; }
	}
	// lone wrecks and craters of earlier fighting along the roads
	for (const FSalRoad& R : Roads) if (R.Type != ESalRoad::Runway && R.P.Num() > 40) for (int32 i = 20; i < R.P.Num() - 10; i += Rng.RandRange(45, 120)) { const FVector2D D = (R.P[i + 1] - R.P[i]).GetSafeNormal(), q = R.P[i] + FVector2D(-D.Y, D.X) * Rng.FRandRange(-520.f, 520.f); if (!Free(q, 350)) continue; static const TCHAR* X[] = { TEXT("SM_wreck_warden"), TEXT("SM_wreck_bastion"), TEXT("SM_wreck_mule"), TEXT("SM_wreck_apc"), TEXT("SM_wreck_sedan"), TEXT("SM_wreck_bus") }; Prop(X[Rng.RandRange(0, 5)], q, Rng.FRandRange(0.f, 360.f), 350, FLinearColor::White, 0, 1, true); }
	for (const FSalRoad& R : Roads) if (R.Type == ESalRoad::Asphalt && R.P.Num() > 80) for (int32 i = 8; i < R.P.Num() - 8; i += 9) { const FVector2D D = (R.P[i + 1] - R.P[i - 1]).GetSafeNormal(), q = R.P[i] + FVector2D(-D.Y, D.X) * (R.HalfW + 260); if (Free(q, 60)) Prop(TEXT("SM_prop_power_pole"), q, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) + 90, 40); }
	for (int32 i = 0; i < 260; i++)
	{
		const FVector2D q(Rng.FRandRange(-Half * 0.8f, Half * 0.8f), Rng.FRandRange(-Half * 0.8f, Half * 0.8f)); if (HeightAt(q.X, q.Y) < 200 || !Free(q, 500)) continue; const FColor Rd = RoadAt(q.X, q.Y); if (Rd.A == 170 && Rd.R < 220) continue; const float R = Rng.FRandRange(150.f, 460.f);
		const int32 r = R * 1.7f / Cell + 1, cx = (q.X + Half) / Cell, cy = (q.Y + Half) / Cell; for (int32 y = cy - r; y <= cy + r; y++) for (int32 x = cx - r; x <= cx + r; x++) { const float d = FMath::Sqrt(FMath::Square(x * Cell - Half - q.X) + FMath::Square(y * Cell - Half - q.Y)) / R; if (d > 1.7f) continue; const float dz = d < 1 ? -0.42f * R * (1 - d * d) + 0.09f * R * d : 0.09f * R * (1 - SStep(1, 1.7f, d)); uint16& h = H[y * HN + x]; h = Encode(Decode(h) + dz); }
		const int32 rs = R * 1.9f / SCell + 1, sx = (q.X + Half) / SCell, sy = (q.Y + Half) / SCell; for (int32 y = sy - rs; y <= sy + rs; y++) for (int32 x = sx - rs; x <= sx + rs; x++) { const float d = FMath::Sqrt(FMath::Square((x + 0.5f) * SCell - Half - q.X) + FMath::Square((y + 0.5f) * SCell - Half - q.Y)) / R; FColor& c = Splat[y * SN + x]; c.A = FMath::Max<int32>(c.A, 150 * (1 - SStep(0.7f, 1.9f, d))); c.R = c.R * SStep(0.5f, 1.8f, d); } Block(q, R);
	}
}

void FSalWorld::Vegetation()
{
	const uint32 S = Seed; const float G = 430; const int32 N = 2 * Half / G; TArray<TArray<FSalTree>> Rows; Rows.SetNum(N);
	// forest density map -> splat R
	ParallelFor(SN, [&](int32 y) { for (int32 x = 0; x < SN; x++) { const float X = ((x + 0.5f) * SCell - Half) * 0.01f, Y = ((y + 0.5f) * SCell - Half) * 0.01f; FColor& c = Splat[y * SN + x]; if (c.G > 0) continue; const float h = HeightAt(X * 100, Y * 100); if (h < 350) { continue; } const float f = Fbm(X / 210, Y / 210, 4, S + 71) + 0.35f * Fbm(X / 40, Y / 40, 2, S + 72); float k = SStep(-0.02f, 0.22f, f) * SStep(350, 800, h); const FColor r = Road[y * SN + x]; if (r.A) k *= SStep(150, 250, r.R); for (const FSalPOI& P : POIs) if (P.Type <= ESalPOI::Industrial) { const float d = FVector2D::Distance(FVector2D(X * 100, Y * 100), FVector2D(P.Pos)); if (P.Type == ESalPOI::Airfield) { const FVector2D l = Rot(FVector2D(X * 100, Y * 100) - FVector2D(P.Pos), -P.Yaw); k *= SStep(0, 2500, FMath::Max(FMath::Abs(l.X) - 45000, FMath::Abs(l.Y) - 13000)); } else k *= SStep(P.Radius * 0.75f, P.Radius * 1.15f, d); } c.R = FMath::Max<int32>(0, 255 * k - c.B); } });
	ParallelFor(N, [&](int32 j)
	{
		for (int32 i = 0; i < N; i++)
		{
			const float jx = Rnd(i, j, S + 81), jy = Rnd(i, j, S + 82), r = Rnd(i, j, S + 83), r2 = Rnd(i, j, S + 84); const FVector2D P((i + 0.1f + 0.8f * jx) * G - Half, (j + 0.1f + 0.8f * jy) * G - Half); const float h = HeightAt(P.X, P.Y); if (h < 260 || h > 15500) continue; const FVector Nn = NormalAt(P.X, P.Y, 150); if (Nn.Z < 0.76f) continue;
			const FColor s = SplatAt(P.X, P.Y), rd = RoadAt(P.X, P.Y); if (s.G > 20 || s.B > 120 || s.A > 60) continue; if (rd.A && rd.R < 200) continue; const float X = P.X * 0.01f, Y = P.Y * 0.01f; const float d = s.R / 255.f; const float lone = 0.018f + 0.05f * SStep(0.05f, 0.3f, Fbm(X / 90, Y / 90, 2, S + 85)); const float p = FMath::Max(lone, d * 0.80f) * SStep(15500, 11000, h) * SStep(0.76f, 0.88f, Nn.Z); if (r > p) continue; if (!Free(P, 150)) continue;
			const float bi = Fbm(X / 260 + 5, Y / 260, 3, S + 86) + (h - 4200) / 9000.f; FSalTree T; T.P = FVector3f(P.X, P.Y, h - 12); T.Yaw = r2 * 360; T.Scale = 0.78f + 0.5f * Rnd(i, j, S + 87); const float q = Rnd(i, j, S + 88);
			// 0..2 pine, 3..4 spruce, 5..6 birch, 7..8 oak, 9 cypress, 10..11 dead, 12..14 bush, 15 fern
			if (q < 0.035f) T.Type = 10 + (q < 0.017f); else if (d < 0.35f && q > 0.62f) T.Type = 12 + int32(q * 100) % 3; else if (bi > 0.16f) T.Type = q < 0.55f ? 3 + int32(q * 100) % 2 : int32(q * 100) % 3; else if (bi > -0.12f) T.Type = q < 0.7f ? int32(q * 100) % 3 : 5 + int32(q * 100) % 2; else T.Type = q < 0.45f ? 7 + int32(q * 100) % 2 : q < 0.8f ? 5 + int32(q * 100) % 2 : 9;
			Rows[j].Add(T);
		}
	});
	for (auto& R : Rows) Trees.Append(R);
	// boulders and outcrops
	for (int32 i = 0; i < 9000; i++)
	{
		const FVector2D P(Rng.FRandRange(-Half * 0.82f, Half * 0.82f), Rng.FRandRange(-Half * 0.82f, Half * 0.82f)); const float h = HeightAt(P.X, P.Y); if (h < -250) continue; const FVector Nn = NormalAt(P.X, P.Y, 400); const float X = P.X * 0.01f, Y = P.Y * 0.01f; const float steep = SStep(0.93f, 0.72f, Nn.Z), shore = SStep(260, 60, h) * SStep(0.0f, 0.3f, Fbm(X / 80, Y / 80, 2, S + 91)); const float p = 0.02f + 0.5f * steep + 0.5f * shore; if (Rng.FRand() > p) continue; const FColor rd = RoadAt(P.X, P.Y); if (rd.A && rd.R < 215) continue; if (SplatAt(P.X, P.Y).G > 0 || !Free(P, 260)) continue;
		static const TCHAR* Rk[] = { TEXT("SM_rock_a"), TEXT("SM_rock_b"), TEXT("SM_rock_c"), TEXT("SM_rock_d"), TEXT("SM_rock_e"), TEXT("SM_rock_f"), TEXT("SM_rock_small_a"), TEXT("SM_rock_small_b") }; static const TCHAR* Cl[] = { TEXT("SM_cliff_a"), TEXT("SM_cliff_b"), TEXT("SM_cliff_c") }; FSalProp A; const bool bCliff = Nn.Z < 0.70f && Rng.FRand() < 0.30f; A.Mesh = bCliff ? Cl[Rng.RandRange(0, 2)] : Rk[Rng.RandRange(0, 7)]; const float Sc = bCliff ? Rng.FRandRange(0.6f, 1.1f) : Rng.FRandRange(0.5f, 1.35f);
		const FQuat Q = bCliff ? FRotator(Rng.FRandRange(-8.f, 8.f), FMath::RadiansToDegrees(FMath::Atan2(Nn.Y, Nn.X)) + Rng.FRandRange(-20.f, 20.f), Rng.FRandRange(-6.f, 6.f)).Quaternion() : FQuat::FindBetweenNormals(FVector::UpVector, Nn) * FRotator(0, Rng.FRandRange(0.f, 360.f), 0).Quaternion(); A.T = FTransform(Q, FVector(P, h - (bCliff ? 260 : 25) * Sc), FVector(Sc)); Props.Add(A); Block(P, bCliff ? 500 : 130 * Sc);
	}
}

void FSalWorld::Generate(int32 InSeed)
{
	Seed = InSeed; Rng.Initialize(Seed); const double T0 = FPlatformTime::Seconds(); double T = T0; auto Lap = [&](const TCHAR* N) { const double n = FPlatformTime::Seconds(); UE_LOG(LogSalient, Display, TEXT("worldgen %-10s %.2fs"), N, n - T); T = n; };
	static const TCHAR* A[] = { TEXT("Skarholm"), TEXT("Veyra"), TEXT("Kestrel Rock"), TEXT("Isla Corva"), TEXT("Halvorn"), TEXT("Morrow Key"), TEXT("Draugen"), TEXT("Cape Sable"), TEXT("Ostrenga"), TEXT("Tarsis"), TEXT("Anselm"), TEXT("Vardø Skerry") }; Name = A[Rng.RandRange(0, 11)];
	const float w = Rng.FRand(); Weather = w < 0.20f ? ESalWeather::ClearMorning : w < 0.36f ? ESalWeather::Noon : w < 0.58f ? ESalWeather::GoldenHour : w < 0.70f ? ESalWeather::Overcast : w < 0.80f ? ESalWeather::Rain : w < 0.88f ? ESalWeather::Mist : ESalWeather::Night;
	Progress = 0.02f; BaseShape(); Lap(TEXT("shape")); Progress = 0.12f; Erode(170000); Lap(TEXT("erosion")); Progress = 0.3f; PlacePOIs(); Lap(TEXT("pois")); Splat.Init(FColor(0, 0, 0, 0), SN * SN); Progress = 0.38f; MakeRoads(); Lap(TEXT("roads")); Progress = 0.48f; CarveFull(); Lap(TEXT("upsample")); Settle(); Lap(TEXT("settle")); Progress = 0.72f; Vegetation(); Lap(TEXT("plants")); Progress = 0.8f;
	UE_LOG(LogSalient, Display, TEXT("worldgen total %.2fs seed %d: %d POI, %d roads, %d buildings, %d props, %d trees, %d vehicles"), FPlatformTime::Seconds() - T0, Seed, POIs.Num(), Roads.Num(), Buildings.Num(), Props.Num(), Trees.Num(), Vehicles.Num());
}
