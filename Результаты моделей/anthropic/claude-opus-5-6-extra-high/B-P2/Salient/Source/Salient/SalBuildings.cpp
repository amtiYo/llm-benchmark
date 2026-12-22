#include "SalBuildings.h"
#include "Salient.h"
#include "SalAssets.h"
#include "SalNoise.h"
#include "SalFx.h"
#include "SalAudio.h"
#include "SalGameMode.h"
#include "EngineUtils.h"
#include "Engine/StaticMesh.h"

ASalBuildings::ASalBuildings() { PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }
ASalBuildings* ASalBuildings::Get(const UObject* C) { static TWeakObjectPtr<ASalBuildings> P; if (P.IsValid() && P->GetWorld() == C->GetWorld()) return P.Get(); P = nullptr; { TActorIterator<ASalBuildings> I(C->GetWorld()); if (I) P = *I; } if (!P.IsValid()) P = C->GetWorld()->SpawnActor<ASalBuildings>(); return P.Get(); }
static FVector3f V3(const TArray<TSharedPtr<FJsonValue>>& A) { return FVector3f(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()); }
void ASalBuildings::LoadMeta()
{
	if (Frac.Num()) return; auto M = USalAssets::Get().Meta(TEXT("build")); auto F = USalAssets::Obj(M, TEXT("fracture")); if (!F) return;
	for (auto& K : F->Values) { TArray<FSalChunk>& L = Frac.Add(FName(*FString(K.Key))); for (auto& V : K.Value->AsArray()) { auto O = V->AsObject(); FSalChunk C; C.Mesh = *O->GetStringField(TEXT("mesh")); C.Cen = V3(O->GetArrayField(TEXT("centroid"))); C.Half = V3(O->GetArrayField(TEXT("half"))); C.Ctr = V3(O->GetArrayField(TEXT("center"))); C.Nb = 0; for (auto& n : O->GetArrayField(TEXT("nb"))) C.Nb |= 1u << (int32)n->AsNumber(); const FString A = O->GetStringField(TEXT("anchor")); C.bB = A.Contains(TEXT("b")); C.bT = A.Contains(TEXT("t")); C.bL = A.Contains(TEXT("l")); C.bR = A.Contains(TEXT("r")); C.Vol = O->GetNumberField(TEXT("volume")); L.Add(C); } }
	if (auto R = USalAssets::Obj(M, TEXT("rules"))) if (auto A = USalAssets::Obj(R, TEXT("fracture_alias"))) for (auto& K : A->Values) Alias.Add(FName(*FString(K.Key)), FName(*K.Value->AsString()));
}
static const TCHAR* StyN[] = { TEXT("con"), TEXT("brk"), TEXT("ind"), TEXT("mil") };
static FName Kit(ESalStyle S, const TCHAR* P) { return FName(*FString::Printf(TEXT("SM_bld_%s_%s"), StyN[(int32)S], P)); }
static FName LookOf(ESalStyle S, int32 h)
{
	static const FName L[4][4] = {
		{ "ext=MI_bld_stucco", "ext=MI_bld_stucco_worn;int=MI_bld_int_wallpaper;frame=MI_bld_paintwood_brown", "ext=MI_bld_stucco;int=MI_bld_int_paint;frame=MI_bld_paintwood_green;trim=MI_bld_trim_stone", "ext=MI_bld_stucco;int=MI_bld_int_plaster;frame=MI_bld_paintwood_blue" },
		{ "ext=MI_bld_brick", "ext=MI_bld_brick_dark;int=MI_bld_int_plaster;frame=MI_bld_paintwood_brown", "ext=MI_bld_brick_yellow;int=MI_bld_int_paint;frame=MI_bld_paintwood_green", "ext=MI_bld_brick_smeared;int=MI_bld_int_wallpaper" },
		{ "ext=MI_bld_metal_paint", "ext=MI_bld_metal_rusty", "ext=MI_bld_metal_paint", "ext=MI_bld_metal_galv" },
		{ "ext=MI_bld_concrete", "ext=MI_bld_concrete_board", "ext=MI_bld_concrete_dirty;int=MI_bld_int_plaster", "ext=MI_bld_concrete" } };
	return L[(int32)S][h & 3];
}
void ASalBuildings::Assemble(FSalBuilding& B)
{
	const FSalBuildingPlan& P = B.P; const ESalStyle S = P.Style; FRandomStream R(P.Seed); const int32 NX = P.NX, NY = P.NY, Fl = P.Floors; const bool bHall = P.Kind == 3, bInd = S == ESalStyle::Ind, bMil = S == ESalStyle::Mil; B.Top = Fl * 300.f; B.T = FTransform(FRotator(0, P.Yaw, 0), P.Pos); B.Inv = B.T.Inverse(); B.Rad = FVector2D(P.HalfX(), P.HalfY()).Size() + 60;
	const FName Look = LookOf(S, R.RandHelper(4)); const float C0 = ASalInst::Pack(P.Tint);
	auto Add = [&](FName M, FVector L, float Yaw, EPiece K, int32 x, int32 y, int32 f, int32 s, FName Lk, float Cull = 0, float Pitch = 0) -> int32 { FSalPiece A; A.Mesh = M; A.Look = Lk; A.L = FTransform3f(FQuat4f(FRotator3f(Pitch, Yaw, 0)), FVector3f(L)); A.K = K; A.X = x; A.Y = y; A.F = f; A.S = s; A.C0 = C0; A.Cull = Cull; return B.Ps.Add(A); };
	auto SideN = [&](int32 s) { return (s & 1) ? NX : NY; };
	auto SidePos = [&](int32 s, int32 k, float z, int32& x, int32& y) -> FVector { switch (s) { case 0: x = NX - 1; y = k; return FVector(NX * 150.0, (k - (NY - 1) * 0.5) * 300, z); case 1: x = k; y = NY - 1; return FVector((k - (NX - 1) * 0.5) * 300, NY * 150.0, z); case 2: x = 0; y = k; return FVector(-NX * 150.0, (k - (NY - 1) * 0.5) * 300, z); default: x = k; y = 0; return FVector((k - (NX - 1) * 0.5) * 300, -NY * 150.0, z); } };
	// ---- stairs
	const bool bRY = (NX % 2) == 0 && (bInd || NX == 2 || NX == 4), bRX = (NY % 2) == 0 && (bInd || NY == 2 || NY == 4); const bool bPitch = P.Roof != 0 && P.Roof != 3 && (bRY || bRX), bFlat = !bPitch; const int32 Lv = bHall ? 1 : Fl; int32 StSide = -1, SdX = 0, SdY = 0; B.bRoofAccess = bFlat && !bHall && Fl >= (bMil ? 1 : 2) && P.Kind != 5 && P.Kind != 0 && NX * NY >= 6;
	if (!bHall && (Fl > 1 || B.bRoofAccess)) { TArray<int32> Try = { 2, 1, 3 }; for (int32 s : Try) if (SideN(s) >= 2 && StSide < 0) StSide = s;
		if (StSide >= 0) { const int32 n = SideN(StSide); const bool bLow = R.FRand() < 0.5f; B.StYaw = StSide * 90 - 90; const int32 k0 = StSide == 3 ? (bLow ? 1 : n - 1) : (bLow ? 0 : n - 2); if (StSide == 2) { B.StX = 0; B.StY = k0; SdY = 1; } else if (StSide == 1) { B.StX = k0; B.StY = NY - 1; SdX = 1; } else { B.StX = k0; B.StY = 0; SdX = -1; } } else B.bRoofAccess = false; }
	auto IsSt = [&](int32 x, int32 y) { return B.StX >= 0 && ((x == B.StX && y == B.StY) || (x == B.StX + SdX && y == B.StY + SdY)); };
	// ---- facade rhythm
	const int32 DoorK = NY >= 3 ? FMath::Clamp(NY / 2 + (R.FRand() < 0.4f ? 1 : 0), 0, NY - 1) : R.RandHelper(NY); TArray<uint8> Col[4]; for (int32 s = 0; s < 4; s++) for (int32 k = 0; k < SideN(s); k++) Col[s].Add(R.FRand() * 255); const bool bWide = R.FRand() < 0.35f, bBalc = S == ESalStyle::Con && P.Kind == 1 && R.FRand() < 0.7f; const int32 BackK = R.RandHelper(NY), SideDoor = R.RandHelper(NX);
	auto Open = [&](int32 f, int32 s, int32 k) -> EOpen
	{
		const float h = Col[s][k] / 255.f; int32 x, y; SidePos(s, k, 0, x, y); const bool bSt = IsSt(x, y) && s == StSide;
		switch (P.Kind)
		{
		case 3: if (s == 0) { const int32 m = NY / 2; if (f == 0 && (k == m || k == m - 1)) return EOpen::Garage; if (f == 0 && k == 0) return EOpen::Door; return f > 0 && h < 0.6f ? EOpen::Win2 : EOpen::Solid; } if (f == 0 && s == 2 && k == BackK) return EOpen::Door; if (f == 0 && s == 1 && k == SideDoor) return h < 0.5f ? EOpen::Garage : EOpen::Door; return ((k + s) & 1) && (f == Fl - 1 || Fl == 1) ? EOpen::Win2 : EOpen::Solid;
		case 5: if (s == 2 && f == 0) return k == NY / 2 ? EOpen::Door : EOpen::Solid; return s == 0 || h < 0.5f ? EOpen::Slit : EOpen::Solid;
		case 6: if (f == 0) return s == 0 && k == NY / 2 ? EOpen::Door : EOpen::Solid; if (f == Fl - 1) return EOpen::Slit; return k == SideN(s) / 2 ? EOpen::Win : EOpen::Solid;
		case 2: if (f == 0 && s == 0) return NY >= 4 && k == NY - 1 ? EOpen::Door : EOpen::Shop; break; default: break;
		}
		if (f == 0 && s == 0 && k == DoorK && P.Kind != 2) return EOpen::Door; if (f == 0 && s == 2 && k == BackK && !bSt) return EOpen::Door; if (f == 0 && P.Kind == 4 && s != 0 && k == SideN(s) / 2 && !bSt && s != 2) return EOpen::Door;
		if (bBalc && f > 0 && s == 0 && (k & 1) == (DoorK & 1)) return EOpen::Door; const float p = s == 0 ? 0.95f : s == 2 ? 0.7f : 0.45f; if (h > p) return EOpen::Solid; if (bMil) return EOpen::Win; return bWide && s == 0 && h < 0.5f ? EOpen::Win2 : EOpen::Win;
	};
	static const TCHAR* ON[] = { TEXT("wall"), TEXT("win"), TEXT("win2"), TEXT("door"), TEXT("shop"), TEXT("shop"), TEXT("win2") }; const FName FloorLook = bInd || bMil ? FName("floor=MI_bld_floorconc;ceil=MI_bld_concrete_dirty") : (P.Seed % 3 == 0 ? FName("floor=MI_bld_floortile") : FName("floor=MI_bld_woodfloor"));
	const FName PartLook = NAME_None; const bool bShut = S == ESalStyle::Con && P.Kind != 2 && R.FRand() < 0.6f; const FName LeafM = bInd || bMil ? FName("SM_bld_doorleaf_metal") : R.FRand() < 0.5f ? FName("SM_bld_doorleaf_wood") : FName("SM_bld_doorleaf_wood_glazed"); const FLinearColor ShC[] = { {0.06f,0.11f,0.08f}, {0.09f,0.15f,0.20f}, {0.16f,0.08f,0.04f}, {0.28f,0.26f,0.22f} }; const float Sh = ASalInst::Pack(ShC[R.RandHelper(4)]);
	auto Leaf = [&](const FVector& L, float Yaw, int32 par, int32 x, int32 y, int32 f, int32 s, bool bOut) { if (R.FRand() < 0.22f) return; const FVector H = FRotator(0, Yaw, 0).RotateVector(FVector(bOut ? -5 : 0, -44.5, 0)); const int32 i = Add(LeafM, L + H, Yaw - R.FRandRange(62.f, 128.f), EPiece::Leaf, x, y, f, s, NAME_None, 9000); B.Ps[i].Parent = par; };
	for (int32 f = 0; f < Fl; f++) for (int32 s = 0; s < 4; s++)
	{
		const float Yaw = s * 90.f; const int32 n = SideN(s);
		for (int32 k = 0; k < n; k++)
		{
			int32 x, y; const FVector L = SidePos(s, k, f * 300.f, x, y); EOpen O = Open(f, s, k); if (O == EOpen::Solid && (bInd == false) && R.FRand() < 0.10f) { const int32 d = Add(Kit(S, TEXT("wall_d1")), L, Yaw, EPiece::Wall, x, y, f, s, Look); B.Ps[d].HP = 80; B.Ps[d].bLoad = true; if (f == 0) B.Ps[Add(Kit(S, TEXT("plinth")), L, Yaw, EPiece::Trim, x, y, f, s, Look, 16000)].Parent = d; continue; }
			const int32 i = Add(Kit(S, ON[(int32)O]), L, Yaw, EPiece::Wall, x, y, f, s, Look); B.Ps[i].O = O; B.Ps[i].bLoad = true; B.Ps[i].HP = bMil ? 260 : bInd ? 70 : S == ESalStyle::Brk ? 150 : 110; if (O != EOpen::Solid) B.Ps[i].HP *= 0.75f;
			if (O == EOpen::Win || (O == EOpen::Win2 && !bMil) || O == EOpen::Shop) { const float g = R.FRand(); if (g < 0.86f) { const FString G = FString::Printf(TEXT("SM_bld_glass_%s_%s%s"), StyN[(int32)S], ON[(int32)O], g > 0.72f ? TEXT("_broken") : TEXT("")); const int32 q = Add(*G, L, Yaw, EPiece::Glass, x, y, f, s, NAME_None, 14000); B.Ps[q].Parent = i; B.Ps[q].O = O; B.Ps[q].St = 0; B.Ps[q].HP = g > 0.72f ? 0 : 1; B.Glass.Add(q); } }
			if (O == EOpen::Door) { Leaf(L, Yaw, i, x, y, f, s, true); if (f == 0 && R.FRand() < 0.4f && !bInd) B.Ps[Add("SM_bld_canopy", L, Yaw, EPiece::Trim, x, y, f, s, NAME_None, 16000)].Parent = i; if (f > 0) { const int32 q = Add("SM_bld_balcony", L, Yaw, EPiece::Trim, x, y, f, s, NAME_None, 22000); B.Ps[q].Parent = i; B.Ps[q].Bc = FVector3f(72, 0, -8); B.Ps[q].Bh = FVector3f(60, 140, 8); } }
			if (O == EOpen::Shop && R.FRand() < 0.55f) B.Ps[Add("SM_bld_awning", L, Yaw, EPiece::Trim, x, y, f, s, NAME_None, 16000)].Parent = i;
			if (O == EOpen::Garage) { const float g = R.FRand(); if (g < 0.4f) { const int32 q = Add("SM_bld_rollerdoor_half", L, Yaw, EPiece::Trim, x, y, f, s, NAME_None, 16000); B.Ps[q].Parent = i; B.Ps[q].Bc = FVector3f(0, 0, 230); B.Ps[q].Bh = FVector3f(6, 125, 22); } }
			if (O == EOpen::Win && bShut && R.FRand() < 0.9f) for (int32 q = -1; q <= 1; q += 2) { const bool bOpen = R.FRand() < 0.85f; const float yw = q > 0 ? (bOpen ? 0.f : 180.f) : (bOpen ? 180.f : 0.f); const FVector H = FRotator(0, Yaw, 0).RotateVector(FVector(17, 61.f * q, 90)); const int32 a = Add("SM_bld_shutter", L + H, Yaw + yw + (bOpen ? R.FRandRange(0.f, 14.f) * -q : 0.f), EPiece::Trim, x, y, f, s, NAME_None, 14000); B.Ps[a].Parent = i; B.Ps[a].C0 = Sh; }
			if (O == EOpen::Solid && f > 0 && R.FRand() < 0.14f && !bHall) B.Ps[Add(R.FRand() < 0.6f ? FName("SM_bld_ac") : FName("SM_bld_satdish"), L + FVector(0, 0, R.FRandRange(110.f, 180.f)), Yaw, EPiece::Trim, x, y, f, s, NAME_None, 9000)].Parent = i;
			if (f == 0 && O != EOpen::Shop && O != EOpen::Garage) B.Ps[Add(Kit(S, O == EOpen::Door ? TEXT("plinth_door") : TEXT("plinth")), L, Yaw, EPiece::Trim, x, y, f, s, Look, 16000)].Parent = i;
			if (f > 0 && !bInd) B.Ps[Add(Kit(S, TEXT("band")), L, Yaw, EPiece::Trim, x, y, f, s, Look, 20000)].Parent = i;
		}
		const FVector N(s == 0 || s == 3 ? NX * 150.0 : -NX * 150.0, s < 2 ? NY * 150.0 : -NY * 150.0, f * 300.0); const int32 cx = s == 0 || s == 3 ? NX - 1 : 0, cy = s < 2 ? NY - 1 : 0; const int32 c = Add(Kit(S, TEXT("corner")), N, Yaw, EPiece::Corner, cx, cy, f, s, Look); B.Ps[c].bLoad = true; B.Ps[c].HP = bMil ? 400 : bInd ? 110 : 220; B.Ps[c].Bc = FVector3f(0, 0, 150); B.Ps[c].Bh = FVector3f(12, 12, 150);
		if (f == 0) B.Ps[Add(Kit(S, TEXT("plinth_corner")), N, Yaw, EPiece::Trim, cx, cy, f, s, Look, 16000)].Parent = c; else if (!bInd) B.Ps[Add(Kit(S, TEXT("band_corner")), N, Yaw, EPiece::Trim, cx, cy, f, s, Look, 20000)].Parent = c;
		if (!bMil && s != 1 && R.FRand() < 0.8f) { const FVector dp = FRotator(0, Yaw, 0).RotateVector(FVector(0, (s & 1 ? NX : NY) * 150.f - 20.f, 0)); const FVector Mid = FRotator(0, Yaw, 0).RotateVector(FVector((s & 1 ? NY : NX) * 150.f, 0, 0)); B.Ps[Add(f == 0 ? FName("SM_bld_drainpipe_low") : FName("SM_bld_drainpipe"), Mid + dp + FVector(0, 0, f * 300.f), Yaw, EPiece::Trim, cx, cy, f, s, NAME_None, 12000)].Parent = c; }
	}
	// ---- floors, stairs, partitions
	B.Edge.Init(0, Fl * NX * NY * 2 + 2);
	for (int32 f = 0; f <= Lv; f++)
	{
		const bool bTop = f == Lv; if (bTop && bHall) break;
		for (int32 y = 0; y < NY; y++) for (int32 x = 0; x < NX; x++)
		{
			const FVector C = B.Cell(x, y, f * 300.f); const bool bA = B.StX == x && B.StY == y, bB2 = IsSt(x, y) && !bA; const bool bHole = f > 0 && (!bTop || B.bRoofAccess) && (bA || bB2);
			const int32 i = Add(bHole ? (bA ? FName("SM_bld_floor_hole_start") : FName("SM_bld_floor_hole")) : bTop && bFlat ? FName("SM_bld_roof_flat") : FName("SM_bld_floor"), C, bHole ? B.StYaw : 0, bTop ? EPiece::Roof : EPiece::Floor, x, y, f, 0, bTop && bFlat && !bHole ? (bMil ? FName("roof=MI_bld_roofgravel") : NAME_None) : FloorLook); B.Ps[i].O = bHole ? (bA ? EOpen::HoleA : EOpen::HoleB) : EOpen::Solid; B.Ps[i].HP = f == 0 ? 1e6f : bMil ? 300 : 150; B.Ps[i].Bc = FVector3f(0, 0, -12); B.Ps[i].Bh = FVector3f(150, 150, 12);
			if (!bTop && !IsSt(x, y)) { if (R.FRand() < 0.42f) B.Loot.Add(B.T.TransformPosition(C + FVector(R.FRandRange(-52.f, 52.f), R.FRandRange(-52.f, 52.f), 4))); } else if (bTop && bFlat && !bHole && R.FRand() < 0.10f) B.Loot.Add(B.T.TransformPosition(C + FVector(0, 0, 4)));
		}
		if (B.StX >= 0 && (f < Lv - 1 || (f == Lv - 1 && B.bRoofAccess))) { const int32 i = Add("SM_bld_stairs", B.Cell(B.StX, B.StY, f * 300.f), B.StYaw, EPiece::Stair, B.StX, B.StY, f, 0, bInd || bMil ? NAME_None : FName("floor=MI_bld_wood"), 16000); B.Ps[i].HP = 240; }
	}
	if (bHall) for (int32 y = 0; y < NY; y++) for (int32 x = 0; x < NX; x++) { const int32 i = Add("SM_bld_floor", B.Cell(x, y, 0), 0, EPiece::Floor, x, y, 0, 0, "floor=MI_bld_floorconc"); B.Ps[i].HP = 1e6f; B.Ps[i].Bc = FVector3f(0, 0, -12); B.Ps[i].Bh = FVector3f(150, 150, 12); if (R.FRand() < 0.18f) B.Loot.Add(B.T.TransformPosition(B.Cell(x, y, 4) + FVector(R.FRandRange(-90.f, 90.f), R.FRandRange(-90.f, 90.f), 0))); }
	if (!bHall && NX * NY >= 4 && P.Kind != 5) for (int32 f = 0; f < Fl; f++)
	{
		TArray<int32> Set; for (int32 i = 0; i < NX * NY; i++) Set.Add(i); TFunction<int32(int32)> Fd = [&](int32 a) { while (Set[a] != a) a = Set[a]; return a; }; struct E { int32 x, y, d; }; TArray<E> Es; const float pw = P.Kind == 2 && f == 0 ? 0.22f : P.Kind == 6 ? 0.1f : P.Kind == 4 ? 0.45f : 0.62f;
		for (int32 y = 0; y < NY; y++) for (int32 x = 0; x < NX; x++) for (int32 d = 0; d < 2; d++) { const int32 x2 = x + (d == 0), y2 = y + (d == 1); if (x2 >= NX || y2 >= NY) continue; const bool st = IsSt(x, y) && IsSt(x2, y2); if (st || R.FRand() > pw) Set[Fd(y * NX + x)] = Fd(y2 * NX + x2); else Es.Add({ x, y, d }); }
		for (int32 i = Es.Num() - 1; i > 0; i--) Es.Swap(i, R.RandHelper(i + 1));
		for (const E& e : Es) { const int32 a = Fd(e.y * NX + e.x), b = Fd((e.y + (e.d == 1)) * NX + e.x + (e.d == 0)); const bool door = a != b || R.FRand() < 0.18f; if (a != b) Set[a] = b; B.Edge[B.EIdx(f, e.x, e.y, e.d)] = door ? 2 : 1; const FVector L = B.Cell(e.x, e.y, f * 300.f) + (e.d == 0 ? FVector(150, 0, 0) : FVector(0, 150, 0)); const int32 i = Add(door ? FName("SM_bld_partition_door") : FName("SM_bld_partition"), L, e.d == 0 ? 0 : 90, EPiece::Part, e.x, e.y, f, e.d, PartLook, 15000); B.Ps[i].O = door ? EOpen::Door : EOpen::Solid; B.Ps[i].HP = 45; if (door) Leaf(L, e.d == 0 ? 0 : 90, i, e.x, e.y, f, 0, false); }
	}
	// ---- roof
	const float Z = B.Top; 
	if (bPitch)
	{
		const bool bAlongY = bRY && (NX <= NY || !bRX); const int32 span = bAlongY ? NX : NY, len = bAlongY ? NY : NX, runs = span / 2; const float rise = bInd ? 52.898f : 173.205f; B.Rise = rise * runs; const bool bMet = P.Roof == 2 && !bInd; auto RM = [&](const TCHAR* a) { FString q(a); if (bInd) return FName(*(TEXT("SM_bld_ind_") + (q == TEXT("roof_slope") ? FString(TEXT("roof")) : q))); if (bMet) { if (q.EndsWith(TEXT("_l")) || q.EndsWith(TEXT("_r"))) q = q.LeftChop(2) + TEXT("_metal") + q.Right(2); else q += TEXT("_metal"); } return FName(*(TEXT("SM_bld_") + q)); };
		const FName RL = bMet ? (R.FRand() < 0.5f ? FName("roof=MI_bld_metal_rusty") : FName("roof=MI_bld_corrugated")) : bInd ? NAME_None : (P.Seed % 5 == 0 ? FName("roof=MI_bld_rooftile_barrel") : FName("roof=MI_bld_rooftile"));
		for (int32 q = 0; q < 2; q++)
		{
			const int32 s = bAlongY ? q * 2 : q * 2 + 1; const float Yaw = s * 90.f; const FVector Out = FRotator(0, Yaw, 0).Vector(), Lat = FRotator(0, Yaw, 0).RotateVector(FVector(0, 1, 0));
			for (int32 k = 0; k < len; k++) for (int32 r = 0; r < runs; r++)
			{
				int32 x, y; const FVector E = SidePos(s, k, Z, x, y); const FVector L = E - Out * (300.0 * r) + FVector(0, 0, rise * r); const int32 cx = bAlongY ? (s == 0 ? NX - 1 - r : r) : k, cy = bAlongY ? k : (s == 1 ? NY - 1 - r : r); const int32 i = Add(RM(TEXT("roof_slope")), L, Yaw, EPiece::Roof, cx, cy, Fl, s, RL); B.Ps[i].HP = bInd || bMet ? 45 : 80; const float ang = FMath::Atan2(rise, 300.f), hl = 150.f / FMath::Cos(ang); B.Ps[i].Bc = FVector3f(-150, 0, rise * 0.5f - 9); B.Ps[i].Bh = FVector3f(hl, 150, 9); B.Ps[i].S = 10; // tilted box flag
				const float side = Lat | (E - FVector(0, 0, Z)); if (r == 0) B.Ps[Add(RM(TEXT("roof_eave")), L, Yaw, EPiece::Trim, cx, cy, Fl, s, RL, 26000)].Parent = i;
				if (len > 0) for (int32 e = 0; e < 2; e++) if ((e == 0 && side > (len - 1) * 150.f - 5) || (e == 1 && side < -(len - 1) * 150.f + 5)) { const TCHAR* a = e == 0 ? TEXT("roof_verge_r") : TEXT("roof_verge_l"); B.Ps[Add(RM(a), L, Yaw, EPiece::Trim, cx, cy, Fl, s, RL, 26000)].Parent = i; if (r == 0) B.Ps[Add(RM(e == 0 ? TEXT("roof_eave_verge_r") : TEXT("roof_eave_verge_l")), L, Yaw, EPiece::Trim, cx, cy, Fl, s, RL, 22000)].Parent = i; if (r == runs - 1 && q == 0) B.Ps[Add(RM(e == 0 ? TEXT("roof_ridge_end_r") : TEXT("roof_ridge_end_l")), E - Out * (300.0 * runs) + FVector(0, 0, B.Rise), Yaw, EPiece::Trim, cx, cy, Fl, s, RL, 22000)].Parent = i; }
				if (r == runs - 1 && q == 0) B.Ps[Add(RM(TEXT("roof_ridge")), E - Out * (300.0 * runs) + FVector(0, 0, B.Rise), Yaw, EPiece::Trim, cx, cy, Fl, s, RL)].Parent = i;
				if (!bInd && r == runs - 1 && q == 1 && k == len / 2 && R.FRand() < 0.75f) { const int32 c = Add(R.FRand() < 0.5f ? FName("SM_bld_chimney") : FName("SM_bld_chimney_big"), E - Out * (300.0 * runs - 110) + FVector(R.FRandRange(-60.f, 60.f) * Lat.X, R.FRandRange(-60.f, 60.f) * Lat.Y, B.Rise - 110 * rise / 300), Yaw, EPiece::Trim, cx, cy, Fl, s, NAME_None); B.Ps[c].Parent = i; B.Ps[c].Bc = FVector3f(0, 0, 40); B.Ps[c].Bh = FVector3f(30, 30, 90); }
				if (bInd && k > 0 && r < runs) { Add("SM_bld_ind_rafter", L - Lat * 150.0, Yaw, EPiece::Trim, cx, cy, Fl, s, NAME_None, 16000); B.Ps.Last().Parent = i; }
			}
			// gable walls on the two short sides
			const int32 gs = bAlongY ? (q ? 3 : 1) : (q ? 2 : 0); const float GY = gs * 90.f; for (int32 m = 0; m < span; m++) { const int32 fromEave = m < runs ? m : span - 1 - m; const bool bL = m < runs; const FVector Lt = FRotator(0, GY, 0).RotateVector(FVector(0, 1, 0)), Ou = FRotator(0, GY, 0).Vector(); const FVector L = Ou * (len * 150.0) + Lt * (((span - 1) * 0.5 - m) * 300.0) + FVector(0, 0, Z);
				const FString GN = FString::Printf(TEXT("gable%s_%s"), fromEave == 0 ? TEXT("") : fromEave == 1 ? TEXT("2") : TEXT("3"), bL ? TEXT("l") : TEXT("r")); const FVector CP = L - Ou * 20.0; const int32 cx = FMath::Clamp(int32(CP.X / 300 + NX * 0.5), 0, NX - 1), cy = FMath::Clamp(int32(CP.Y / 300 + NY * 0.5), 0, NY - 1); const int32 i = Add(Kit(S, *GN), L, GY, EPiece::Gable, cx, cy, Fl, gs, Look); B.Ps[i].HP = bInd ? 60 : 90; const float h0 = fromEave * rise; B.Ps[i].Bc = FVector3f(0, bL ? -50.f : 50.f, (h0 + rise * 0.7f) * 0.5f); B.Ps[i].Bh = FVector3f(12, 100, (h0 + rise * 0.7f) * 0.5f);
				if (fromEave == 1 && !bInd) { const int32 g = Add("SM_bld_glass_gable", L, GY, EPiece::Glass, cx, cy, Fl, gs, NAME_None, 12000); B.Ps[g].Parent = i; B.Ps[g].HP = 0; } }
		}
		if (bInd) for (int32 f = 0; f < Fl; f++) for (int32 q = 0; q < 2; q++) { const int32 s = bAlongY ? q * 2 : q * 2 + 1; const float Yaw = s * 90.f; for (int32 k = 1; k < len; k++) { int32 x, y; const FVector E = SidePos(s, k, f * 300.f, x, y) - FRotator(0, Yaw, 0).RotateVector(FVector(0, 1, 0)) * 150.0; Add("SM_bld_ind_column", E, Yaw, EPiece::Trim, x, y, f, s, NAME_None, 16000); } }
	}
	else
	{
		if (bHall) for (int32 y = 0; y < NY; y++) for (int32 x = 0; x < NX; x++) { const int32 i = Add("SM_bld_roof_flat", B.Cell(x, y, Z), 0, EPiece::Roof, x, y, Fl, 0, NAME_None); B.Ps[i].Bc = FVector3f(0, 0, -12); B.Ps[i].Bh = FVector3f(150, 150, 12); B.Ps[i].HP = 120; }
		for (int32 s = 0; s < 4; s++) { const float Yaw = s * 90.f; for (int32 k = 0; k < SideN(s); k++) { int32 x, y; const FVector L = SidePos(s, k, Z, x, y); const int32 i = Add(Kit(S, TEXT("half")), L, Yaw, EPiece::Gable, x, y, Fl, s, Look); B.Ps[i].HP = bMil ? 160 : 70; B.Ps[i].Bh = FVector3f(12, 150, 0); if (!bInd) B.Ps[Add(Kit(S, TEXT("cornice")), L, Yaw, EPiece::Trim, x, y, Fl, s, Look, 22000)].Parent = i; }
			const FVector N(s == 0 || s == 3 ? NX * 150.0 : -NX * 150.0, s < 2 ? NY * 150.0 : -NY * 150.0, Z); const int32 cx = s == 0 || s == 3 ? NX - 1 : 0, cy = s < 2 ? NY - 1 : 0; const int32 i = Add(Kit(S, TEXT("corner_half")), N, Yaw, EPiece::Gable, cx, cy, Fl, s, Look); B.Ps[i].Bh = FVector3f(12, 12, 0); if (!bInd) B.Ps[Add(Kit(S, TEXT("cornice_corner")), N, Yaw, EPiece::Trim, cx, cy, Fl, s, Look, 22000)].Parent = i; }
		for (int32 q = 0; q < 1 + NX * NY / 8; q++) if (!bHall && R.FRand() < 0.7f) { const int32 x = R.RandHelper(NX), y = R.RandHelper(NY); if (!IsSt(x, y)) Add(R.FRand() < 0.5f ? FName("SM_bld_antenna") : FName("SM_bld_ac"), B.Cell(x, y, Z + 1), R.FRand() * 360, EPiece::Trim, x, y, Fl, 0, NAME_None, 16000); }
	}
	// ---- furniture
	{
		struct FF { const TCHAR* N; FVector3f H, C; float HP; bool bLow, bSolid; }; static const FF T[] = { { TEXT("bed"), { 104, 72, 40 }, { 0, 0, 40 }, 90, true, true }, { TEXT("wardrobe"), { 32, 65, 102 }, { 2, 0, 102 }, 110, false, true }, { TEXT("bookshelf"), { 15, 45, 100 }, { 0, 0, 100 }, 80, false, true }, { TEXT("sofa"), { 46, 106, 42 }, { -2, 0, 42 }, 90, true, true }, { TEXT("tv_stand"), { 25, 75, 24 }, { 3, 0, 24 }, 60, true, true }, { TEXT("kitchen_counter"), { 33, 90, 46 }, { 3, 0, 46 }, 120, true, true }, { TEXT("fridge"), { 32, 30, 86 }, { 2, 0, 86 }, 160, false, true }, { TEXT("stove"), { 32, 30, 54 }, { 2, 0, 54 }, 150, true, true }, { TEXT("bathtub"), { 39, 88, 38 }, { 0, -3, 36 }, 200, true, true }, { TEXT("toilet"), { 35, 20, 47 }, { -3, 0, 47 }, 60, true, false }, { TEXT("washbasin"), { 23, 28, 49 }, { -3, 0, 49 }, 60, true, false }, { TEXT("radiator"), { 5, 46, 34 }, { 0, -2, 34 }, 80, true, false }, { TEXT("desk"), { 42, 75, 40 }, { 4, 0, 40 }, 70, true, true }, { TEXT("bunk_bed"), { 100, 43, 86 }, { 0, 1, 86 }, 100, false, true }, { TEXT("locker"), { 26, 45, 91 }, { 1, 0, 91 }, 130, false, true }, { TEXT("shelf_metal"), { 24, 62, 96 }, { 2, -2, 96 }, 90, false, true }, { TEXT("ammo_crate_stack"), { 48, 43, 43 }, { 0, -1, 43 }, 90, true, true }, { TEXT("crate_stack"), { 60, 40, 67 }, { 0, 0, 67 }, 90, true, true }, { TEXT("crate_small"), { 35, 30, 28 }, { 0, 0, 28 }, 50, true, true }, { TEXT("drum"), { 30, 30, 44 }, { 0, 0, 44 }, 80, true, true }, { TEXT("pallet_stack"), { 62, 42, 40 }, { 0, 0, 40 }, 80, true, true }, { TEXT("floor_lamp"), { 22, 22, 82 }, { 0, 0, 82 }, 10, false, false } };
		static const int8 Rm[][5] = { { 0, 1, 11, 21, -1 }, { 3, 4, 2, 21, 11 }, { 5, 7, 6, 11, -1 }, { 8, 10, 9, -1, -1 }, { 12, 2, 14, 11, -1 }, { 13, 14, 13, 11, -1 }, { 16, 15, 18, 19, -1 }, { 15, 15, 5, 18, -1 }, { 15, 17, 20, 19, 18 } };
		for (int32 f = 0; f < (bHall ? 1 : Fl); f++) for (int32 y = 0; y < NY; y++) for (int32 x = 0; x < NX; x++)
		{
			if (IsSt(x, y) || R.FRand() < (bHall ? 0.45f : 0.16f)) continue; const int32 k = P.Kind; const int32 rm = bHall ? 8 : k == 5 ? 6 : k == 4 ? 5 : k == 6 ? 4 : k == 2 && f == 0 ? 7 : NX * NY <= 4 ? R.RandHelper(3) : R.RandHelper(20) < 6 ? 0 : R.RandHelper(14) < 5 ? 1 : R.RandHelper(9) < 5 ? 2 : 3;
			TArray<FBox2f, TInlineAllocator<8>> Bl; int8 Wl[4]; for (int32 s = 0; s < 4; s++) { const int32 dx = s == 0 ? 1 : s == 2 ? -1 : 0, dy = s == 1 ? 1 : s == 3 ? -1 : 0; const int32 x2 = x + dx, y2 = y + dy; if (x2 < 0 || y2 < 0 || x2 >= NX || y2 >= NY) { Wl[s] = 0; for (auto& p : B.Ps) if (p.K == EPiece::Wall && p.F == f && p.S == s && p.X == x && p.Y == y) { Wl[s] = p.O == EOpen::Solid ? 3 : p.O == EOpen::Win || p.O == EOpen::Win2 || p.O == EOpen::Slit ? 2 : -1; break; } } else { const uint8 e = B.Edge[s == 0 ? B.EIdx(f, x, y, 0) : s == 2 ? B.EIdx(f, x - 1, y, 0) : s == 1 ? B.EIdx(f, x, y, 1) : B.EIdx(f, x, y - 1, 1)]; Wl[s] = e == 1 ? 4 : e == 2 ? -1 : 0; } if (Wl[s] == -1) { const FVector2f o(dx, dy), l(-dy, dx); FBox2f b(ForceInit); b += o * 150 + l * 58; b += o * 40 - l * 58; Bl.Add(b); } }
			const FVector C = B.Cell(x, y, f * 300.f); auto Put = [&](const FF& Q, FVector2f p2, float Yaw, bool bCheck) { const float cs = FMath::Abs(FMath::Cos(FMath::DegreesToRadians(Yaw))), sn = FMath::Abs(FMath::Sin(FMath::DegreesToRadians(Yaw))); const FVector2f h(Q.H.X * cs + Q.H.Y * sn, Q.H.X * sn + Q.H.Y * cs); FBox2f b(p2 - h, p2 + h); if (bCheck) for (auto& o : Bl) if (o.Intersect(b)) return false; Bl.Add(b); const int32 i = Add(*(FString(TEXT("SM_prop_")) + Q.N), C + FVector(p2.X, p2.Y, 0), Yaw, EPiece::Furn, x, y, f, 0, NAME_None, Q.H.Size() > 100 ? 7500 : 5000); B.Ps[i].HP = Q.HP; B.Ps[i].Bc = Q.C; B.Ps[i].Bh = Q.bSolid ? Q.H : FVector3f::ZeroVector; return true; };
			int32 n = 0; const int32 s0 = R.RandHelper(4); for (int32 q = 0; q < 4 && n < 3; q++) { const int32 s = (s0 + q) % 4; if (Wl[s] < 2) { if (bHall && R.FRand() < 0.25f) Put(T[Rm[8][1 + R.RandHelper(4)]], FVector2f(R.FRandRange(-70.f, 70.f), R.FRandRange(-70.f, 70.f)), R.RandHelper(4) * 90.f, true); continue; } for (int32 tr = 0; tr < 3; tr++) { const int32 id = Rm[rm][(n + tr) % 5]; if (id < 0) continue; const FF& Q = T[id]; if (Wl[s] == 2 && !Q.bLow) continue; const float in = (Wl[s] == 4 ? 143.f : 137.f) - Q.H.X + Q.C.X - 2, lt = FMath::Max(0.f, 138.f - Q.H.Y); const FVector2f o(s == 0 ? 1 : s == 2 ? -1 : 0, s == 1 ? 1 : s == 3 ? -1 : 0), l(-o.Y, o.X); if (Put(Q, o * in + l * (R.FRand() < 0.6f ? (R.FRand() < 0.5f ? -lt : lt) : R.FRandRange(-lt, lt)), s * 90.f + 180.f, true)) { n++; if (id == 4) Add("SM_prop_tv", C + FVector(o.X * in, o.Y * in, 48), s * 90.f + 180.f, EPiece::Furn, x, y, f, 0, NAME_None, 4000); if (id == 12) Add("SM_prop_office_chair", C + FVector(o.X * (in - 66), o.Y * (in - 66), 0), s * 90.f + R.FRandRange(-40.f, 40.f), EPiece::Furn, x, y, f, 0, NAME_None, 4000); break; } } if (Wl[s] >= 3 && rm < 2 && R.FRand() < 0.4f) { const FVector2f o(s == 0 ? 1 : s == 2 ? -1 : 0, s == 1 ? 1 : s == 3 ? -1 : 0); const float in = Wl[s] == 4 ? 144.f : 138.f; Add("SM_prop_painting", C + FVector(o.X * in, o.Y * in, 140), s * 90.f + 180.f, EPiece::Furn, x, y, f, 0, NAME_None, 4000); } }
			if (!bHall && k != 5 && R.FRand() < 0.6f) Add("SM_prop_ceiling_lamp", C + FVector(0, 0, 276), 0, EPiece::Furn, x, y, f, 0, NAME_None, 4500); bool bL = false; for (auto& l : B.Loot) if (FVector::Dist(B.Inv.TransformPosition(l), C) < 90) bL = true;
			if (!bHall && !bL && (rm == 2 || rm == 1 || rm == 6) && R.FRand() < 0.65f) { static const FF Tb { TEXT("table"), { 40, 70, 38 }, { 0, 0, 38 }, 60, true, true }; const float ty = R.RandHelper(2) * 90.f; if (Put(Tb, FVector2f(0, 0), ty, true)) { if (R.FRand() < 0.4f) B.Loot.Add(B.T.TransformPosition(C + FVector(0, 0, 80))); for (int32 q = 0; q < 2; q++) if (R.FRand() < 0.75f) { const FVector o = FRotator(0, ty + q * 180, 0).Vector(); const bool dn = R.FRand() < 0.2f; Add(dn ? FName("SM_prop_chair_fallen") : FName("SM_prop_chair"), C + o * 62.0 + FVector(0, 0, 0), ty + q * 180 + 180 + R.FRandRange(-25.f, 25.f), EPiece::Furn, x, y, f, 0, NAME_None, 4000); } } } else if (rm == 1 && R.FRand() < 0.7f) Add("SM_prop_rug", C + FVector(0, 0, 0.5f), R.RandHelper(2) * 90.f, EPiece::Furn, x, y, f, 0, NAME_None, 4500);
		}
	}
	for (auto& p : B.Ps) if (p.bLoad) B.Walls0++;
}
// ------------------------------------------------------------------ collision
void ASalBuildings::AddBoxes(const FSalBuilding& B, const FSalPiece& P, TArray<USalBody::FBox3>& Out) const
{
	if (P.St == 2 || P.K == EPiece::Glass || P.K == EPiece::Leaf) return; const FTransform3f& T = P.L; auto Bx = [&](FVector3f C, FVector3f H, FQuat4f Q = FQuat4f::Identity) { if (H.X < 0.5f || H.Y < 0.5f || H.Z < 0.5f) return; USalBody::FBox3 b; b.C = T.TransformPosition(C); b.H = H; b.Q = T.GetRotation() * Q; Out.Add(b); };
	auto MM = [&](float x0, float x1, float y0, float y1, float z0, float z1) { Bx(FVector3f((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), FVector3f((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)); };
	if (P.St == 1) { FName M = P.Mesh; if (auto* a = Alias.Find(M)) M = *a; if (auto* L = Frac.Find(M)) for (int32 i = 0; i < L->Num(); i++) if (P.Chunks & (1u << i)) { const FSalChunk& c = (*L)[i]; if (P.S == 10 && P.K == EPiece::Roof) Bx(c.Ctr, FVector3f(c.Half.X, c.Half.Y, 9), FQuat4f(FRotator3f(-FMath::RadiansToDegrees(FMath::Atan2(P.Bc.Z + 9, 150.f)), 0, 0))); else Bx(c.Ctr, c.Half * 0.92f); } return; }
	const bool bMil = B.P.Style == ESalStyle::Mil, bInd = B.P.Style == ESalStyle::Ind; const float x0 = -12, x1 = bMil ? 18 : 12;
	switch (P.K)
	{
	case EPiece::Wall: case EPiece::Part:
	{
		const float a = P.K == EPiece::Part ? -6 : x0, b = P.K == EPiece::Part ? 6 : x1, top = P.K == EPiece::Part ? 276 : 300; float hw = 0, z0 = 0, z1 = 0;
		switch (P.O) { case EOpen::Solid: MM(a, b, -150, 150, 0, top); return; case EOpen::Win: hw = 60; z0 = 90; z1 = 220; break; case EOpen::Win2: if (bInd) { hw = 138; z0 = 150; z1 = 240; } else { hw = 105; z0 = 90; z1 = 220; } break; case EOpen::Slit: hw = 95.6f; z0 = 130; z1 = 171; break; case EOpen::Door: hw = 50; z0 = 0; z1 = 215; break; case EOpen::Garage: hw = 125; z0 = 0; z1 = 250; break; case EOpen::Shop: hw = 125; z0 = 0; z1 = 250; MM(a, b, -30, 125, 0, 58); break; default: break; }
		MM(a, b, hw, 150, 0, top); MM(a, b, -150, -hw, 0, top); MM(a, b, -hw, hw, z1, top); if (z0 > 0) MM(a, b, -hw, hw, 0, z0); return;
	}
	case EPiece::Floor: case EPiece::Roof:
		if (P.O == EOpen::HoleA) { MM(-150, 150, -150, 18, -24, 0); MM(-150, 40, 18, 150, -24, 0); return; } if (P.O == EOpen::HoleB) { MM(-150, 150, -150, 18, -24, 0); MM(60, 150, 18, 150, -24, 0); return; }
		if (P.S == 10) { Bx(P.Bc, P.Bh, FQuat4f(FRotator3f(-FMath::RadiansToDegrees(FMath::Atan2(P.Bc.Z + 9, 150.f)), 0, 0))); return; } Bx(P.Bc, P.Bh); return;
	case EPiece::Stair: { const float ang = FMath::Atan2(300.f, 420.f), l = FMath::Sqrt(300.f * 300 + 420.f * 420) / 2; const FQuat4f Q(FRotator3f(FMath::RadiansToDegrees(ang), 0, 0)); Bx(FVector3f(150, 78.5f, 150) - Q.GetUpVector() * 10.f, FVector3f(l, 58, 10), Q); return; }
	default: if (P.Bh.Y > 1) { FVector3f H = P.Bh, C = P.Bc; if (H.Z < 1) { if (UStaticMesh* M = USalAssets::Get().Mesh(P.Mesh, true)) { const FBox b = M->GetBoundingBox(); H.Z = b.GetExtent().Z; C.Z = b.GetCenter().Z; } else { H.Z = 45; C.Z = 45; } } Bx(C, H); } return;
	}
}
void ASalBuildings::MakeBody(FSalBuilding& B)
{
	if (!B.Body.IsValid()) { B.Body = NewObject<USalBody>(this); B.Body->SetupAttachment(RootComponent); B.Body->SetWorldTransform(B.T); } B.Body->Boxes.Reset(); for (auto& p : B.Ps) AddBoxes(B, p, B.Body->Boxes); if (!B.Body->IsRegistered()) { B.Body->Rebuild(); B.Body->RegisterComponent(); } else B.Body->Rebuild(); B.bDirty = false;
}
void ASalBuildings::Spawn(FSalBuilding& B)
{
	ASalInst* I = ASalInst::Get(this); for (auto& p : B.Ps) if (p.St == 0) { const bool bSh = p.K != EPiece::Trim && p.K != EPiece::Glass && p.K != EPiece::Leaf && p.K != EPiece::Part && p.K != EPiece::Furn; const int32 c = I->Comp(p.Mesh, p.Look, p.Cull, bSh); I->Queue(c, World(B, p), &p.R, p.C0, p.C1, 0); }
}
void ASalBuildings::Build(TSharedPtr<FSalWorld> W)
{
	LoadMeta(); const double T0 = FPlatformTime::Seconds(); Bs.SetNum(W->Buildings.Num()); ParallelFor(Bs.Num(), [&](int32 i) { Bs[i].P = W->Buildings[i]; Assemble(Bs[i]); });
	int32 N = 0; for (int32 i = 0; i < Bs.Num(); i++) { FSalBuilding& B = Bs[i]; N += B.Ps.Num(); const int32 r = 1; const int32 gx = FMath::Clamp(int32((B.P.Pos.X + FSalWorld::Half) / 4800), 0, 63), gy = FMath::Clamp(int32((B.P.Pos.Y + FSalWorld::Half) / 4800), 0, 63); Grid[gx][gy].Add(i); (void)r;
		if (B.P.Ruin > 0) { FRandomStream R(B.P.Seed + 7); const int32 n = 1 + B.P.Ruin / 60; for (int32 k = 0; k < n; k++) { const int32 s = R.RandHelper(4); FVector L((s == 0 ? 1 : s == 2 ? -1 : R.FRandRange(-1.f, 1.f)) * B.P.HalfX(), (s == 1 ? 1 : s == 3 ? -1 : R.FRandRange(-1.f, 1.f)) * B.P.HalfY(), R.FRandRange(0.35f, 1.1f) * B.Top); const float rad = R.FRandRange(190.f, 420.f); for (int32 j = 0; j < B.Ps.Num(); j++) { FSalPiece& p = B.Ps[j]; if (p.St == 2 || p.HP > 1e5f) continue; const FVector c = FVector(p.L.TransformPosition(p.K == EPiece::Wall ? FVector3f(0, 0, 150) : p.Bc)); if (FVector::Dist(c, L) < rad + 60 && (p.K == EPiece::Wall || p.K == EPiece::Roof || p.K == EPiece::Floor || p.K == EPiece::Gable || p.K == EPiece::Corner)) Break(B, j, L, rad, FVector::ZeroVector, false); } } Support(B, B.T.TransformPosition(FVector(0, 0, B.Top))); }
		Spawn(B); MakeBody(B); }
	ASalInst::Get(this)->Flush(); for (auto& f : Falls) ASalInst::Get(this)->Remove(f.R); Falls.Reset(); Broken = 0; UE_LOG(LogSalient, Display, TEXT("buildings: %d with %d pieces in %.2fs, %d instanced comps"), Bs.Num(), N, FPlatformTime::Seconds() - T0, ASalInst::Get(this)->Num());
}
// ------------------------------------------------------------------ destruction
template<class F> void ASalBuildings::ForNear(const FVector& P, float R, F Fn)
{
	const int32 x0 = FMath::Clamp(int32((P.X - R - 1600 + FSalWorld::Half) / 4800), 0, 63), x1 = FMath::Clamp(int32((P.X + R + 1600 + FSalWorld::Half) / 4800), 0, 63), y0 = FMath::Clamp(int32((P.Y - R - 1600 + FSalWorld::Half) / 4800), 0, 63), y1 = FMath::Clamp(int32((P.Y + R + 1600 + FSalWorld::Half) / 4800), 0, 63);
	for (int32 x = x0; x <= x1; x++) for (int32 y = y0; y <= y1; y++) for (int32 i : Grid[x][y]) { FSalBuilding& B = Bs[i]; if (FVector::DistSquared2D(P, B.P.Pos) < FMath::Square(R + B.Rad) && P.Z > B.P.Pos.Z - R - 100 && P.Z < B.P.Pos.Z + B.Top + B.Rise + R + 200) Fn(B); }
}
const FSalBuilding* ASalBuildings::Inside(const FVector& P) const { const FSalBuilding* O = nullptr; const_cast<ASalBuildings*>(this)->ForNear(P, 10, [&](FSalBuilding& B) { const FVector L = B.Inv.TransformPosition(P); if (FMath::Abs(L.X) < B.P.HalfX() && FMath::Abs(L.Y) < B.P.HalfY() && L.Z > -30 && L.Z < B.Top + (B.P.Roof ? B.Rise * 0.6f : -40)) O = &B; }); return O; }
FSalBuilding* ASalBuildings::Near(const FVector& P, float R) { FSalBuilding* O = nullptr; double D = 1e18; ForNear(P, R, [&](FSalBuilding& B) { const double d = FVector::DistSquared2D(P, B.P.Pos); if (d < D) { D = d; O = &B; } }); return O; }
ESalSurface ASalBuildings::SurfaceAt(const FVector& P) const { ESalSurface S = ESalSurface::Concrete; const_cast<ASalBuildings*>(this)->ForNear(P, 30, [&](FSalBuilding& B) { FVector L; if (!B.Local(P, L)) return; const bool bIn = FMath::Abs(L.X) < B.P.HalfX() - 20 && FMath::Abs(L.Y) < B.P.HalfY() - 20; if (B.P.Style == ESalStyle::Ind) S = bIn && L.Z < 40 ? ESalSurface::Concrete : ESalSurface::Metal; else if (B.P.Style != ESalStyle::Mil && bIn) S = ESalSurface::Wood; }); return S; }
float ASalBuildings::RoofHeight(const FVector& P) const { float Z = -1e9f; const_cast<ASalBuildings*>(this)->ForNear(P + FVector(0, 0, 0), 10, [&](FSalBuilding& B) { const FVector L = B.Inv.TransformPosition(P); if (FMath::Abs(L.X) < B.P.HalfX() + 20 && FMath::Abs(L.Y) < B.P.HalfY() + 20) Z = FMath::Max(Z, (float)(B.P.Pos.Z + B.Top + B.Rise)); }); return Z; }
void ASalBuildings::Gone(FSalBuilding& B, int32 i, const FVector& Dir, bool bFx)
{
	FSalPiece& p = B.Ps[i]; if (p.St == 2) return; ASalInst* I = ASalInst::Get(this); const FTransform W = World(B, p); I->Remove(p.R); for (auto& c : p.CR) I->Remove(c); p.CR.Reset(); p.St = 2; p.Chunks = 0; B.bDirty = true; Broken++;
	if (bFx && FxBudget > 0) { ASalFx* Fx = ASalFx::Get(this); if (p.K == EPiece::Glass) { if (p.HP > 0) Fx->DebrisAt(W.TransformPosition(FVector(0, 0, 155)), ESalSurface::Glass, 10, 220, Dir * 0.4f); } else if (p.K == EPiece::Trim || p.K == EPiece::Leaf || p.K == EPiece::Furn) { FxBudget--; if (UStaticMesh* M = USalAssets::Get().Mesh(p.Mesh, true)) if (M->GetBoundingBox().GetExtent().GetMax() < 170) Fx->Debris(M, W, Dir * FMath::FRandRange(0.4f, 1.f) + FVector(FMath::FRandRange(-90.f, 90.f), FMath::FRandRange(-90.f, 90.f), FMath::FRandRange(60.f, 220.f)), FMath::VRand() * 160); } }
	for (int32 k = 0; k < B.Ps.Num(); k++) if (B.Ps[k].Parent == i && B.Ps[k].St != 2) Gone(B, k, Dir, bFx);
}
bool ASalBuildings::Break(FSalBuilding& B, int32 i, const FVector& C, float R, const FVector& Dir, bool bFx)
{
	FSalPiece& p = B.Ps[i]; if (p.St == 2) return false; FName M = p.Mesh; if (auto* a = Alias.Find(M)) M = *a; const TArray<FSalChunk>* L = Frac.Find(M); if (!L) { Gone(B, i, Dir, bFx); return true; }
	const FVector3f c = p.L.InverseTransformPosition(FVector3f(C)); uint32 m = p.St == 0 ? (1u << L->Num()) - 1 : p.Chunks; const uint32 old = m; for (int32 k = 0; k < L->Num(); k++) if (m & (1u << k)) { const float d = FMath::Max(0.f, ((*L)[k].Ctr - c).Size() - (*L)[k].Half.GetMin() * 0.5f); if (d < R * FMath::FRandRange(0.62f, 1.0f)) m &= ~(1u << k); }
	if (m == old) return false; uint32 s = 0; const bool bFlat = p.K == EPiece::Floor || p.K == EPiece::Roof; for (int32 k = 0; k < L->Num(); k++) if (m & (1u << k)) { const FSalChunk& q = (*L)[k]; if (q.bB || (bFlat && (q.bL || q.bR || q.bT)) || (!bFlat && (q.bL || q.bR) && q.Ctr.Z < 200)) s |= 1u << k; }
	for (int32 it = 0; it < 6; it++) { const uint32 b = s; for (int32 k = 0; k < L->Num(); k++) if ((m & (1u << k)) && !(s & (1u << k)) && ((*L)[k].Nb & s)) s |= 1u << k; if (b == s) break; } m &= s;
	float v = 0, v0 = 0; for (int32 k = 0; k < L->Num(); k++) { v0 += (*L)[k].Vol; if (m & (1u << k)) v += (*L)[k].Vol; } if (v < v0 * 0.2f) m = 0;
	const FTransform W = World(B, p); ASalInst* I = ASalInst::Get(this);
	if (bFx) { ASalFx* Fx = ASalFx::Get(this); const FVector Cw = B.T.TransformPosition(C); for (int32 k = 0; k < L->Num(); k++) if ((old & (1u << k)) && !(m & (1u << k)) && FxBudget > 0) { FxBudget--; const FVector q = W.TransformPosition(FVector((*L)[k].Cen)); FVector o = (q - Cw).GetSafeNormal(); const float sp = FMath::FRandRange(180.f, 620.f) * FMath::Clamp(R / 260.f, 0.5f, 1.8f); if (UStaticMesh* S = USalAssets::Get().Mesh((*L)[k].Mesh, true)) Fx->Debris(S, W, o * sp + Dir * FMath::FRandRange(0.3f, 1.f) + FVector(0, 0, FMath::FRandRange(40.f, 260.f)), FMath::VRand() * FMath::FRandRange(60.f, 260.f)); if ((k & 1) == 0) Fx->Dust(q, 1.2f, B.P.Style == ESalStyle::Ind ? FLinearColor(0.32f, 0.31f, 0.3f) : FLinearColor(0.5f, 0.46f, 0.4f), o * 160 + Dir * 0.25f); } }
	if (m == 0) { const bool f = bFx; Gone(B, i, Dir, f); return true; }
	if (p.St == 0) { I->Remove(p.R); p.CR.SetNum(L->Num()); for (int32 k = 0; k < L->Num(); k++) if (m & (1u << k)) p.CR[k] = I->Add(I->Comp((*L)[k].Mesh, p.Look, 0, true), W, p.C0, p.C1, bFx ? 0.12f : 0.05f); for (int32 k = 0; k < B.Ps.Num(); k++) if (B.Ps[k].Parent == i && B.Ps[k].St != 2 && (B.Ps[k].K == EPiece::Glass || B.Ps[k].K == EPiece::Leaf || (B.Ps[k].K == EPiece::Trim && FVector3f::Dist(p.L.InverseTransformPosition(B.Ps[k].L.GetTranslation()), c) < R + 170))) Gone(B, k, Dir, bFx); }
	else for (int32 k = 0; k < L->Num(); k++) if ((old & (1u << k)) && !(m & (1u << k))) I->Remove(p.CR[k]);
	p.St = 1; p.Chunks = m; p.HP = FMath::Min(p.HP, 60.f); B.bDirty = true; Broken++; return true;
}
void ASalBuildings::Support(FSalBuilding& B, const FVector& From)
{
	const int32 NX = B.P.NX, NY = B.P.NY, Fl = B.P.Floors; const bool bHall = B.P.Kind == 3; auto CI = [&](int32 x, int32 y) { return y * NX + x; }; auto Frac01 = [&](const FSalPiece& p) { if (p.St == 0) return 1.f; if (p.St == 2) return 0.f; return FMath::CountBits((uint64)p.Chunks) / (float)FMath::Max(1, p.CR.Num()); };
	TArray<uint8> Cell; Cell.Init(1, NX * NY); TArray<uint8> Wall[4]; for (int32 s = 0; s < 4; s++) Wall[s].Init(1, s & 1 ? NX : NY); bool bDown = false; TArray<int32> Fall; auto K = [&](const FSalPiece& p) { return (p.S & 1) ? p.X : p.Y; };
	for (int32 f = 0; f <= Fl; f++)
	{
		if (f > 0) // slabs at level f rest on the walls of storey f-1
		{
			TArray<uint8> N; N.Init(0, NX * NY); if (!bDown) { for (int32 s = 0; s < 4; s++) for (int32 k = 0; k < Wall[s].Num(); k++) if (Wall[s][k]) N[s == 0 ? CI(NX - 1, k) : s == 1 ? CI(k, NY - 1) : s == 2 ? CI(0, k) : CI(k, 0)] = 1; const int32 Reach = bHall ? 6 : 2; for (int32 it = 0; it < Reach; it++) { TArray<uint8> O = N; for (int32 y = 0; y < NY; y++) for (int32 x = 0; x < NX; x++) if (!O[CI(x, y)] && Cell[CI(x, y)]) if ((x > 0 && O[CI(x - 1, y)]) || (x < NX - 1 && O[CI(x + 1, y)]) || (y > 0 && O[CI(x, y - 1)]) || (y < NY - 1 && O[CI(x, y + 1)])) N[CI(x, y)] = 1; } }
			TArray<uint8> Has; Has.Init(0, NX * NY); for (auto& p : B.Ps) if ((p.K == EPiece::Floor || p.K == EPiece::Roof) && p.F == f && p.St != 2 && Frac01(p) > 0.3f) Has[CI(p.X, p.Y)] = 1; if (bHall && f < Fl) Has = N; for (int32 i = 0; i < N.Num(); i++) Cell[i] = N[i] && Has[i];
			for (int32 i = 0; i < B.Ps.Num(); i++) { auto& p = B.Ps[i]; if (p.F != f || p.St == 2 || p.Parent >= 0) continue; if (p.K == EPiece::Floor || p.K == EPiece::Roof) { if (!N[CI(p.X, p.Y)]) Fall.Add(i); } else if (p.K == EPiece::Part || p.K == EPiece::Stair || p.K == EPiece::Furn) { if (!Cell[CI(p.X, p.Y)]) Fall.Add(i); } }
		}
		int32 Ok = 0, Tot = 0; TArray<uint8> Nw[4]; for (int32 s = 0; s < 4; s++) Nw[s].Init(0, Wall[s].Num());
		for (int32 i = 0; i < B.Ps.Num(); i++) { auto& p = B.Ps[i]; if (p.F != f || (p.K != EPiece::Wall && p.K != EPiece::Gable && p.K != EPiece::Corner)) continue; const int32 k = K(p); bool Sup = f == 0 || (!bDown && ((p.S < 4 && Wall[p.S].IsValidIndex(k) && Wall[p.S][k]) || Cell[CI(p.X, p.Y)])); if (p.K == EPiece::Wall) Tot++; if (!Sup) { if (p.St != 2) Fall.Add(i); continue; } if (p.St == 2) continue; if (p.K == EPiece::Wall && Frac01(p) > 0.5f) { Nw[p.S][k] = 1; Ok++; } }
		for (int32 s = 0; s < 4; s++) Wall[s] = Nw[s]; if (Tot > 0 && Ok < Tot * (bHall ? 0.30f : 0.36f)) bDown = true;
	}
	if (!Fall.Num()) return; ASalInst* I = ASalInst::Get(this); const bool bBig = Fall.Num() > 14; const FVector Lf = B.Inv.TransformPosition(From);
	for (int32 i : Fall)
	{
		FSalPiece& p = B.Ps[i]; const FTransform W = World(B, p); const float d = FVector::Dist2D(FVector(p.L.GetTranslation()), Lf); const float Delay = d * 0.0007f + FMath::FRand() * 0.12f + (bBig ? p.F * 0.05f : 0); auto Push = [&](FSalInstRef& R) { if (!R.IsSet()) return; FFall F; F.R = R; F.P = W.GetLocation(); F.Q = W.GetRotation(); F.V = FVector::ZeroVector; F.W = FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-0.3f, 0.3f)) * (bBig ? 0.35f : 0.9f); F.T = 0; F.Delay = Delay; F.Ground = B.P.Pos.Z; Falls.Add(F); R = FSalInstRef(); };
		Push(p.R); for (auto& c : p.CR) Push(c); p.CR.Reset(); p.St = 2; p.Chunks = 0; for (int32 k = 0; k < B.Ps.Num(); k++) if (B.Ps[k].Parent == i && B.Ps[k].St != 2) { Push(B.Ps[k].R); B.Ps[k].St = 2; }
	}
	B.bDirty = true; if (HasActorBegunPlay() && ASalGameMode::Get(this) && Broken > 0) { FCol C; C.P = B.P.Pos + FVector(0, 0, 100); C.T = bBig ? 2.6f : 0.6f; C.Next = 0; C.R = bBig ? B.Rad : 220; Cols.Add(C); ASalAudio::At(this, bBig ? "S_collapse" : "S_wood_break", C.P, bBig ? 1.6f : 0.9f, FMath::FRandRange(0.9f, 1.05f), bBig ? 60000 : 9000, true, 3); }
	if (bBig) { B.bDown = bDown; const int32 np = FMath::Clamp(Fall.Num() / 14, 1, 6); for (int32 k = 0; k < np; k++) { static const FName PN[] = { "SM_rubble_pile_01", "SM_rubble_pile_02", "SM_rubble_pile_03" }; const FVector L(FMath::FRandRange(-0.8f, 0.8f) * B.P.HalfX(), FMath::FRandRange(-0.8f, 0.8f) * B.P.HalfY(), -8); const FTransform T(FRotator(0, FMath::FRand() * 360, 0), B.T.TransformPosition(L), FVector(FMath::FRandRange(0.8f, 1.25f))); I->Add(I->Comp(PN[FMath::RandHelper(3)], NAME_None, 0, true, true), T); } }
}
int32 ASalBuildings::Blast(const FVector& P, float R, float Dmg, const FVector& Dir)
{
	int32 N = 0; FxBudget = 26; ForNear(P, R, [&](FSalBuilding& B)
	{
		const FVector L = B.Inv.TransformPosition(P); bool bHit = false; const FVector Dl = Dir; const int32 n = B.Ps.Num();
		for (int32 i = 0; i < n; i++) { FSalPiece& p = B.Ps[i]; if (p.St == 2 || p.K == EPiece::Leaf) continue; const FVector3f c = p.K == EPiece::Wall || p.K == EPiece::Part || p.K == EPiece::Glass ? FVector3f(0, 0, 150) : p.Bc; const float d = FMath::Max(0.f, (float)FVector::Dist(FVector(p.L.TransformPosition(c)), L) - 130.f); if (p.K == EPiece::Glass) { if (d < R * 2.2f) { Gone(B, i, (B.T.TransformPosition(FVector(p.L.GetTranslation())) - P).GetSafeNormal() * 300, true); N++; } continue; } if (d > R) continue; if (p.Parent >= 0 && p.K == EPiece::Trim) { if (d < R * 0.5f) { Gone(B, i, Dl, true); N++; } continue; }
			p.HP -= Dmg * FMath::Square(1.f - d / R) * 1.25f; if (p.HP <= 0) { if (Break(B, i, L, R * 0.72f, Dl, true)) { bHit = true; N++; } } }
		if (bHit) { Support(B, P); if (OnBreach) OnBreach(B, P, R); }
	}); return N;
}
void ASalBuildings::HitPanel(const FVector& P, const FVector& Dir, float Dmg)
{
	FxBudget = 6; ForNear(P, 40, [&](FSalBuilding& B) { FVector L; if (!B.Local(P, L)) return; int32 Bi = -1; float bd = 60; for (int32 i = 0; i < B.Ps.Num(); i++) { FSalPiece& p = B.Ps[i]; if (p.St == 2 || p.K == EPiece::Glass || p.K == EPiece::Leaf || p.K == EPiece::Trim || p.HP > 1e5f) continue; const FVector3f q = p.L.InverseTransformPosition(FVector3f(L)); const FVector3f h = p.K == EPiece::Wall ? FVector3f(18, 150, 150) : p.K == EPiece::Part ? FVector3f(8, 150, 140) : p.Bh, c = p.K == EPiece::Wall || p.K == EPiece::Part ? FVector3f(0, 0, 150) : p.Bc; const FVector3f e = (q - c).GetAbs() - h; const float d = FMath::Max3(e.X, e.Y, e.Z); if (d < bd) { bd = d; Bi = i; } } if (Bi < 0) return; FSalPiece& p = B.Ps[Bi]; p.HP -= Dmg; if (p.HP <= 0) { if (Break(B, Bi, L, 62, Dir * 260, true)) { p.HP = 45; Support(B, P); if (OnBreach) OnBreach(B, P, 60); } } });
}
bool ASalBuildings::Ram(const FVector& P, float R, const FVector& Vel, float Dmg)
{
	bool O = false; FxBudget = 14; ForNear(P, R, [&](FSalBuilding& B) { const FVector L = B.Inv.TransformPosition(P); bool h = false; for (int32 i = 0; i < B.Ps.Num(); i++) { FSalPiece& p = B.Ps[i]; if (p.St == 2 || p.F > 0 || p.HP > 1e5f || (p.K != EPiece::Wall && p.K != EPiece::Part && p.K != EPiece::Corner && p.K != EPiece::Furn)) continue; const FVector3f q = p.L.InverseTransformPosition(FVector3f(L)); if (FMath::Abs(q.X) < R && FMath::Abs(q.Y) < 150 + R * 0.6f) { p.HP -= Dmg; if (p.HP <= 0 && Break(B, i, L, R * 1.05f, Vel * 0.5f, true)) h = true; } } if (h) { O = true; Support(B, P); if (OnBreach) OnBreach(B, P, R); } }); return O;
}
void ASalBuildings::GlassSegment(const FVector& A, const FVector& C)
{
	const FVector M = (A + C) * 0.5; FxBudget = 6; ForNear(M, FVector::Dist2D(A, C) * 0.5f + 20, [&](FSalBuilding& B) { const FVector3f a(B.Inv.TransformPosition(A)), c(B.Inv.TransformPosition(C)); for (int32 g : B.Glass) { FSalPiece& p = B.Ps[g]; if (p.St == 2 || p.HP <= 0) continue; const FVector3f x = p.L.InverseTransformPosition(a), y = p.L.InverseTransformPosition(c); if (x.X * y.X > 0) continue; const float t = x.X / (x.X - y.X); const FVector3f q = x + (y - x) * t; const float hw = p.O == EOpen::Win ? 60 : p.O == EOpen::Shop ? 125 : 105; if (FMath::Abs(q.Y) < hw && q.Z > 58 && q.Z < 250) { const FVector W = B.T.TransformPosition(FVector(p.L.TransformPosition(q))); ASalAudio::At(this, "S_glass_break", W, 0.9f, FMath::FRandRange(0.95f, 1.08f), 7000); Gone(B, g, FVector((c - a).GetSafeNormal()) * 260, true); B.bDirty = false; } } });
}
void ASalBuildings::Tick(float Dt)
{
	Super::Tick(Dt); int32 n = 0; for (auto& B : Bs) if (B.bDirty) { MakeBody(B); if (++n > 2) break; }
	ASalInst* I = ASalInst::Get(this); ASalFx* Fx = ASalFx::Get(this); int32 Puffs = 5; for (int32 i = Falls.Num() - 1; i >= 0; i--) { FFall& F = Falls[i]; if ((F.Delay -= Dt) > 0) continue; F.V.Z -= 980 * Dt; F.P += F.V * Dt; F.Q = FQuat(F.W.GetSafeNormal(), F.W.Size() * Dt) * F.Q; if (F.P.Z < F.Ground - 40) { if (Puffs > 0 && FMath::FRand() < 0.35f) { Puffs--; Fx->Dust(FVector(F.P.X, F.P.Y, F.Ground + 60), 2.6f, FLinearColor(0.5f, 0.46f, 0.4f), FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), 120)); } I->Remove(F.R); Falls.RemoveAtSwap(i); continue; } I->Move(F.R, FTransform(F.Q, F.P)); }
	for (int32 i = Cols.Num() - 1; i >= 0; i--) { FCol& C = Cols[i]; C.T -= Dt; if ((C.Next -= Dt) <= 0) { C.Next = 0.35f; Fx->Collapse(C.P, FVector(C.R * 0.7f, C.R * 0.7f, 150)); } if (C.T <= 0) Cols.RemoveAt(i); }
}
