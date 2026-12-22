#include "SalCombat.h"
#include "Salient.h"
#include "SalAssets.h"
#include "SalGameMode.h"
#include "SalBuildings.h"
#include "SalFoliage.h"
#include "SalSoldier.h"
#include "SalVehicle.h"
#include "SalFx.h"
#include "SalAudio.h"
#include "SalMatch.h"
#include "SalSky.h"
#include "Components/StaticMeshComponent.h"
#include "Components/AudioComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"

static ASalCombat* GC = nullptr;
ASalCombat::ASalCombat() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostPhysics; RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }
ASalCombat* ASalCombat::Get(const UObject* C) { UWorld* W = C->GetWorld(); if (!GC || !IsValid(GC) || GC->GetWorld() != W) { GC = nullptr; { TActorIterator<ASalCombat> I(W); if (I) GC = *I; } if (!GC) GC = W->SpawnActor<ASalCombat>(); } return GC; }
static constexpr ECollisionChannel CBullet = ECC_GameTraceChannel1, CSight = ECC_GameTraceChannel3;
bool ASalCombat::Ray(const FVector& A, const FVector& B, FHitResult& H, const AActor* Ign, bool bSight) const { FCollisionQueryParams Q(SCENE_QUERY_STAT(SalRay), false, Ign); if (Ign) if (auto* S = Cast<ASalSoldier>(Ign)) if (S->Veh.IsValid()) Q.AddIgnoredActor(S->Veh.Get()); return GetWorld()->LineTraceSingleByChannel(H, A, B, bSight ? CSight : CBullet, Q); }
ESalSurface ASalCombat::SurfaceOf(const FHitResult& H) const
{
	const AActor* A = H.GetActor(); const auto* G = ASalGameMode::Get(this); if (!A) return ESalSurface::Dirt; if (A->IsA<ASalVehicle>()) return ESalSurface::Metal; if (A->IsA<ASalIsland>()) return H.ImpactPoint.Z < 1 ? ESalSurface::Water : G->Island->Terrain->SurfaceAt(H.ImpactPoint); if (A->IsA<ASalBuildings>()) return ASalBuildings::Get(this)->SurfaceAt(H.ImpactPoint); if (A->IsA<ASalFoliage>()) return ASalFoliage::Get(this)->SurfaceOf(H); return ESalSurface::Concrete;
}
void ASalCombat::Noise(const FVector& P, float R, ASalSoldier* By, bool bS) { if (Noises.Num() < 160) Noises.Add({ P, 0, R, By, bS }); }
FVector ASalCombat::Lead(const FVector& From, const FVector& To, const FVector& V, float V0, float Drag, float& T) { FVector P = To; T = 0; for (int32 i = 0; i < 3; i++) { const float d = FVector::Dist(From, P) * 0.01f, v = V0 * 0.01f; T = Drag > 0 ? (FMath::Exp(FMath::Min(3.f, Drag * d)) - 1) / (Drag * v) : d / v; P = To + V * T; } P.Z += 490 * T * T; return P; }
void ASalCombat::Bullet(const FVector& P, const FVector& V, float Dmg, float Drag, float Pen, ASalSoldier* By, FName With, bool bTr, bool bOwn, ASalVehicle* From, EProj K) { FSalProj B; B.K = K; B.P = B.P0 = P; B.V = V; B.V0 = V.Size(); B.Dmg = Dmg; B.Drag = Drag; B.Pen = Pen; B.By = By; B.With = With; B.bTracer = bTr; B.bOwn = bOwn; B.From = From; B.Life = 3.5f; B.Aim = P; Ps.Add(B); }
void ASalCombat::SetMesh(FSalProj& B, FName N)
{
	UStaticMesh* M = USalAssets::Get().Mesh(N, true); if (!M) return; int32 i = Used.IndexOfByKey(false); if (i < 0) { if (Ms.Num() > 90) return; auto* C = NewObject<UStaticMeshComponent>(this); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(RootComponent); C->SetUsingAbsoluteLocation(true); C->SetUsingAbsoluteRotation(true); C->RegisterComponent(); i = Ms.Add(C); Used.Add(false); } Used[i] = true; Ms[i]->SetStaticMesh(M); Ms[i]->EmptyOverrideMaterials(); Ms[i]->SetWorldLocation(B.P); Ms[i]->SetVisibility(true); B.Mesh = i;
}
void ASalCombat::FreeMesh(FSalProj& B) { if (B.Mesh >= 0) { Used[B.Mesh] = false; Ms[B.Mesh]->SetVisibility(false); B.Mesh = -1; } if (B.Trail) { ASalFx::Get(this)->StopEmit(B.Trail); B.Trail = 0; } if (B.Snd) { B.Snd->Stop(); B.Snd = nullptr; } }
FSalProj& ASalCombat::Launch(EProj K, const FVector& P, const FVector& V, ASalSoldier* By, FName With, ASalVehicle* From)
{
	FSalProj B; B.K = K; B.P = B.P0 = P; B.V = V; B.V0 = V.Size(); B.By = By; B.With = With; B.From = From; B.Aim = P; B.Q = V.ToOrientationQuat(); ASalFx* Fx = ASalFx::Get(this); B.Life = 14;
	switch (K)
	{
	case EProj::RPG: SetMesh(B, "SM_rpg7_Rocket"); break; case EProj::Stinger: SetMesh(B, "SM_ord_hydra"); B.bGuided = true; B.Life = 11; break; case EProj::Hellfire: SetMesh(B, "SM_ord_hellfire"); B.bGuided = true; break; case EProj::Hydra: SetMesh(B, "SM_ord_hydra"); B.Life = 7; break; case EProj::Bomb: case EProj::Artillery: SetMesh(B, "SM_ord_bomb"); B.Life = 30; break;
	case EProj::Frag: SetMesh(B, "SM_gren_frag"); B.Fuse = 3.6f; break; case EProj::Smoke: SetMesh(B, "SM_gren_smoke"); B.Fuse = 1.6f; break; case EProj::Flash: SetMesh(B, "SM_gren_flash"); B.Fuse = 1.5f; break; default: break;
	}
	if (K == EProj::Frag || K == EProj::Smoke || K == EProj::Flash) { B.Spin = FVector(FMath::FRandRange(-9.f, 9.f), FMath::FRandRange(6.f, 14.f), FMath::FRandRange(-5.f, 5.f)); B.Life = 40; } if (K == EProj::RPG || K == EProj::Stinger || K == EProj::Hellfire || K == EProj::Hydra) B.Trail = Fx->Emit(EM_RocketTrail, P, K == EProj::Hydra ? 0.7f : 1.f); auto& L = bIter ? New : Ps; L.Add(B); return L.Last();
}
void ASalCombat::Smoke(const FVector& P, float Life) { Smk.Add({ P + FVector(0, 0, 180), Life, 0 }); ASalFx::Get(this)->Emit(EM_SmokeGrenade, P, 1.f, Life - 5); }
bool ASalCombat::SmokeBlocks(const FVector& A, const FVector& B) const { for (auto& S : Smk) if (S.R > 120 && FMath::PointDistToSegmentSquared(S.P, A, B) < S.R * S.R * 0.72f) return true; return false; }
bool ASalCombat::StepBullet(FSalProj& B, float Dt)
{
	B.Age += Dt; if (B.Age > B.Life) return false; const float v = B.V.Size(); if (v < 4500) return false; B.V *= 1.f / (1.f + B.Drag * v * 0.01f * Dt); B.V.Z -= 980 * Dt; const FVector A = B.P; FVector E = A + B.V * Dt; FHitResult H; const AActor* Ign = B.From.IsValid() ? (AActor*)B.From.Get() : (AActor*)B.By.Get(); bool bH = Ray(A, E, H, Ign); if (bH && H.bStartPenetrating && H.Distance <= 0) { B.P = E; return true; } if (E.Z < 0 && A.Z > 0) { const float t = A.Z / (A.Z - E.Z); if (!bH || t < H.Time) { const FVector W = FMath::Lerp(A, E, t); if (ASalGameMode::Get(this)->W->HeightAt(W.X, W.Y) < -5) { ASalFx::Get(this)->Impact(W, FVector::UpVector, B.V.GetSafeNormal(), ESalSurface::Water, B.K == EProj::Bullet ? 1.f : 2.f); ASalAudio::At(this, "S_impact_water", W, 0.6f, 1, 4000); return false; } } }
	const FVector End = bH ? H.ImpactPoint : E; ASalBuildings::Get(this)->GlassSegment(A, End); ASalSoldier* Bs = nullptr; float bt = 2; FVector bp; uint8 bz = 1; for (ASalSoldier* S : ASalSoldier::All())
	{
		if (!S->Alive() || S == B.By.Get()) continue; FVector p; uint8 z; float t; if (S->Mv == EMove::Vehicle && S->Veh.IsValid() && S->Veh.Get() == B.From.Get()) continue; if (S->TraceMe(A, End, 0, p, z, t) && t < bt) { bt = t; bp = p; bz = z; Bs = S; }
		else if (B.Age > 0.02f && !(S->Mv == EMove::Vehicle)) { const FVector ear = S->GetActorLocation() + FVector(0, 0, S->HH * 0.8f); const float d = FMath::PointDistToSegment(ear, A, End); if (d < 330 && !B.bCracked) { const float w = 1 - d / 330; S->Suppress = FMath::Min(1.f, S->Suppress + w * (B.K == EProj::Bullet ? 0.16f : 0.4f)); if (S->bPlayer) { B.bCracked = true; ASalAudio::At(this, v > 36000 ? "S_bullet_crack" : "S_bullet_whiz", FMath::ClosestPointOnSegment(ear, A, End), 0.9f * w + 0.2f, FMath::FRandRange(0.92f, 1.08f), 2500, false, 3); } } }
	}
	// tracer: own shots start at the muzzle and merge with the real path
	if (B.bTracer || (B.bOwn && B.K != EProj::Bullet)) { const float d0 = FVector::Dist(A, B.P0), k = FMath::Clamp(1 - d0 / 4000, 0.f, 1.f); const FVector o = (B.Aim - B.P0) * k; if (d0 > 600 || B.bOwn) ASalFx::Get(this)->Tracer(A + o, (Bs ? bp : End) + (B.Aim - B.P0) * FMath::Clamp(1 - FVector::Dist(End, B.P0) / 4000, 0.0, 1.0), B.K == EProj::Bullet ? 3.2f : 7.f, FLinearColor(1.f, 0.42f, 0.12f), B.K == EProj::Bullet ? 26.f : 45.f); }
	const float ef = FMath::Clamp(FMath::Pow(v / B.V0, 1.25f), 0.3f, 1.f);
	if (Bs) { FSalDamage D; D.Dmg = B.Dmg * ef; D.P = bp; D.Dir = B.V.GetSafeNormal(); D.By = B.By; D.With = B.With; D.Zone = bz; D.Dist = FVector::Dist(B.P0, bp); ASalFx::Get(this)->Blood(bp, D.Dir, bz == 0); ASalAudio::At(this, "S_impact_flesh", bp, 0.9f, 1, 4500, true, 2); Bs->Damage(D); if (B.Pen > 12 && B.Dmg > 30) { B.Dmg *= 0.45f; B.Pen *= 0.4f; B.P = bp + D.Dir * 60; return true; } return false; }
	if (!bH) { B.P = E; return true; }
	const FVector Dir = B.V.GetSafeNormal(); const ESalSurface Sf = SurfaceOf(H); ASalFx* Fx = ASalFx::Get(this); const bool bBig = B.K == EProj::HMG || B.K == EProj::Auto30; Fx->Impact(H.ImpactPoint, H.ImpactNormal, Dir, Sf, B.K == EProj::Auto30 ? 3.f : bBig ? 2.f : B.Dmg > 80 ? 1.6f : 1.f, Cast<ASalVehicle>(H.GetActor()) ? H.GetComponent() : nullptr); const FVector Ls = H.ImpactPoint; static const FName SN[] = { "S_impact_dirt", "S_impact_dirt", "S_impact_dirt", "S_impact_dirt", "S_impact_concrete", "S_impact_concrete", "S_impact_wood", "S_impact_metal", "S_impact_water", "S_impact_flesh", "S_impact_glass", "S_impact_concrete" }; ASalAudio::At(this, SN[(int32)Sf], Ls, 0.75f, FMath::FRandRange(0.93f, 1.07f), 5500, true, 1);
	if (B.K == EProj::Auto30) { Explode(H.ImpactPoint + H.ImpactNormal * 10, 330, 62, B.By.Get(), B.With, 0, H.ImpactNormal, H.GetActor(), 20); return false; }
	if (auto* V = Cast<ASalVehicle>(H.GetActor())) { V->Hit(B.Dmg * ef, H.ImpactPoint, Dir, B.By.Get(), B.With, false, B.Pen); return false; }
	if (H.GetActor() && H.GetActor()->IsA<ASalBuildings>()) ASalBuildings::Get(this)->HitPanel(H.ImpactPoint, Dir, B.Dmg * (bBig ? 1.1f : 0.35f)); else if (H.GetActor() && H.GetActor()->IsA<ASalFoliage>()) ASalFoliage::Get(this)->Hit(H, B.Dmg * (bBig ? 1.6f : 0.6f), Dir, B.By.Get());
	const float c = FMath::Abs(Dir | H.ImpactNormal); if (c < 0.2f && (Sf == ESalSurface::Concrete || Sf == ESalSurface::Metal || Sf == ESalSurface::Asphalt || Sf == ESalSurface::Rock) && FMath::FRand() < 0.45f) { B.V = (Dir - H.ImpactNormal * 2 * (Dir | H.ImpactNormal) + FMath::VRand() * 0.09f).GetSafeNormal() * v * 0.5f; B.P = H.ImpactPoint + H.ImpactNormal * 3; B.Dmg *= 0.4f; B.Pen = 0; B.bTracer = true; ASalAudio::At(this, "S_ricochet", Ls, 0.8f, 1, 7000, true, 1); return true; }
	// penetration: find the exit point
	const float mf = Sf == ESalSurface::Wood ? 3.2f : Sf == ESalSurface::Glass ? 6.f : Sf == ESalSurface::Metal ? 0.35f : Sf == ESalSurface::Concrete ? 1.f : 0.f; const float Th = B.Pen * mf * ef; if (Th > 2) { FHitResult X; const FVector q = H.ImpactPoint + Dir * (Th + 2); if (Ray(q, H.ImpactPoint + Dir * 0.5f, X, Ign) && !X.bStartPenetrating && X.Distance > 0.5f && (X.ImpactNormal | Dir) > 0) { const float th = FVector::Dist(X.ImpactPoint, H.ImpactPoint), k = FMath::Clamp(1 - th / Th, 0.1f, 1.f); B.Dmg *= 0.35f + 0.55f * k; B.V *= 0.55f + 0.4f * k; B.Pen *= k * 0.7f; B.P = X.ImpactPoint + Dir * 2; Fx->Impact(X.ImpactPoint, X.ImpactNormal, -Dir, Sf, 0.8f); return true; } } return false;
}
bool ASalCombat::StepRocket(FSalProj& B, float Dt)
{
	B.Age += Dt; if (B.Age > B.Life) { if (B.K != EProj::Bomb) Detonate(B, FVector::UpVector, nullptr); return false; } const FVector Dir = B.V.GetSafeNormal(); float v = B.V.Size(); ASalFx* Fx = ASalFx::Get(this);
	switch (B.K)
	{
	case EProj::RPG: v = B.Age < 0.1f ? v : FMath::Min(29500.f, v + 34000 * Dt); B.V = Dir * v + FVector(0, 0, -180 * Dt); B.V += FVector::CrossProduct(Dir, FVector(FMath::Sin(B.Age * 9), FMath::Cos(B.Age * 7), 0)) * 260 * Dt; break;
	case EProj::Hydra: v = FMath::Min(62000.f, v + 80000 * Dt); B.V = Dir * v + FVector(0, 0, -400 * Dt); break;
	case EProj::Stinger: case EProj::Hellfire: { v = FMath::Min(B.K == EProj::Stinger ? 42000.f : 33000.f, v + 30000 * Dt); FVector T = Dir; if (B.Lock.IsValid() && !B.Lock->bDead) { if (GetWorld()->GetTimeSeconds() - B.Lock->FlareT < 1.6f && B.Age > 0.4f) B.Lock = nullptr; else { float tt; const FVector P = B.K == EProj::Stinger ? Lead(B.P, B.Lock->Center(), B.Lock->Velocity(), v, 0, tt) - FVector(0, 0, 490 * tt * tt) : B.Lock->Center(); T = (P - B.P).GetSafeNormal(); } } else if (B.K == EProj::Hellfire && B.From.IsValid() && B.From->Driver()) T = (B.From->AimPoint() - B.P).GetSafeNormal(); if (B.Age > 0.25f) B.V = FMath::VInterpNormalRotationTo(Dir, T, Dt, B.K == EProj::Stinger ? 75.f : 60.f) * v; else B.V = Dir * v; break; }
	default: B.V.Z -= 980 * Dt; B.V *= 1 - 0.02f * Dt; break;
	}
	const FVector A = B.P, E = A + B.V * Dt; FHitResult H; const AActor* Ign = B.From.IsValid() ? (AActor*)B.From.Get() : (AActor*)B.By.Get(); const bool bH = B.Age > 0.04f || B.K == EProj::RPG ? Ray(A, E, H, Ign) : false; const FVector End = bH ? H.ImpactPoint : E; ASalBuildings::Get(this)->GlassSegment(A, End); const float Gz = ASalGameMode::Get(this)->WaterZ(End); if (End.Z < Gz && ASalGameMode::Get(this)->W->HeightAt(End.X, End.Y) < -20) { B.P = FVector(End.X, End.Y, Gz); Detonate(B, FVector::UpVector, nullptr); return false; }
	for (ASalSoldier* S : ASalSoldier::All()) if (S->Alive() && S != B.By.Get()) { FVector p; uint8 z; float t; if (S->TraceMe(A, End, 12, p, z, t)) { B.P = p; Detonate(B, -Dir, S); return false; } } if (B.K == EProj::Stinger && B.Lock.IsValid() && FMath::PointDistToSegment(B.Lock->Center(), A, End) < 260) { B.P = FMath::ClosestPointOnSegment(B.Lock->Center(), A, End); Detonate(B, -Dir, B.Lock.Get()); return false; }
	if (bH) { B.P = H.ImpactPoint + H.ImpactNormal * 4; Detonate(B, H.ImpactNormal, H.GetActor()); return false; } B.P = E; B.Q = B.V.ToOrientationQuat(); if (B.Trail) if (auto* X = Fx->Emitter(B.Trail)) { X->P = B.P - Dir * 60; X->V = -Dir * 900; } if (B.Mesh >= 0) Ms[B.Mesh]->SetWorldLocationAndRotation(B.P, B.Q); if (B.K != EProj::Shell && B.K != EProj::Bomb && B.K != EProj::Artillery && B.Mesh >= 0 && !B.Snd && B.Age > 0.08f) B.Snd = ASalAudio::Loop(this, "S_rocket_fly_loop", Ms[B.Mesh], 14000, 0.8f); if (B.K == EProj::Shell) Fx->Tracer(A, E, 9, FLinearColor(1, 0.55f, 0.25f), 40);
	if (B.K == EProj::Artillery && !B.bCracked && B.V.Z < 0 && B.P.Z < 26000) { B.bCracked = true; ASalAudio::At(this, "S_artillery_whistle", FVector(B.P.X, B.P.Y, 2000), 0.9f, FMath::FRandRange(0.9f, 1.1f), 26000, false, 5); } return true;
}
bool ASalCombat::StepGrenade(FSalProj& B, float Dt)
{
	B.Age += Dt; B.Fuse -= Dt; if (B.Fuse <= 0) { Detonate(B, FVector::UpVector, nullptr); return false; } if (!B.bRest)
	{
		B.V.Z -= 980 * Dt; FVector A = B.P, E = A + B.V * Dt; FHitResult H; if (Ray(A, E, H, B.By.Get())) { const float n = B.V | H.ImpactNormal; const ESalSurface S = SurfaceOf(H); const float r = S == ESalSurface::Grass || S == ESalSurface::Dirt || S == ESalSurface::Sand ? 0.28f : 0.45f; const FVector Vn = H.ImpactNormal * n; B.V = (B.V - Vn) * 0.72f - Vn * r; B.P = H.ImpactPoint + H.ImpactNormal * 3; B.Spin *= 0.7f; if (n < -90 && B.Age > B.NextBounce) { B.NextBounce = B.Age + 0.07f; ASalAudio::At(this, "S_grenade_bounce", B.P, FMath::Clamp(-n / 700, 0.15f, 1.f), 1, 2500, false, 2); } if (B.V.Size() < 45 && H.ImpactNormal.Z > 0.7f) B.bRest = true; } else B.P = E; const float Wz = ASalGameMode::Get(this)->WaterZ(B.P); if (B.P.Z < Wz) { B.V *= FMath::Exp(-3 * Dt); } B.Q = FQuat(B.Spin.GetSafeNormal(), B.Spin.Size() * Dt) * B.Q;
	}
	if (B.Mesh >= 0) Ms[B.Mesh]->SetWorldLocationAndRotation(B.P, B.Q); if (B.K == EProj::Frag && !B.bCracked && B.Age > 0.6f) { B.bCracked = true; Dangers.Add({ B.P, B.Fuse, 750 }); } return true;
}
void ASalCombat::Detonate(FSalProj& B, const FVector& N, AActor* Hit)
{
	ASalSoldier* By = B.By.Get(); switch (B.K)
	{
	case EProj::RPG: Explode(B.P, 620, 165, By, B.With, 150, N, Hit, 90); break; case EProj::Stinger: Explode(B.P, 420, 110, By, B.With, 0, N, Hit, 90); break; case EProj::Hellfire: Explode(B.P, 780, 240, By, B.With, 230, N, Hit, 130); break; case EProj::Hydra: Explode(B.P, 560, 135, By, B.With, 130, N, Hit, 45); break; case EProj::Shell: Explode(B.P, 720, 215, By, B.With, 210, N, Hit, 120); break; case EProj::Bomb: Explode(B.P, 1750, 420, By, B.With, 520, N, Hit, 160); break; case EProj::Artillery: Explode(B.P, 1050, 260, By, B.With, 330, N, Hit, 70); break;
	case EProj::Frag: Explode(B.P + FVector(0, 0, 12), 720, 145, By, B.With, 60, N, nullptr, 6); break; case EProj::Smoke: Smoke(B.P); ASalAudio::At(this, "S_grenade_spoon", B.P, 0.8f, 0.7f, 3000); break;
	case EProj::Flash: { ASalFx::Get(this)->Light(B.P + FVector(0, 0, 40), FLinearColor(0.9f, 0.95f, 1), 4000, 3500, 0.18f); ASalAudio::At(this, "S_expl_grenade", B.P, 1.2f, 1.5f, 15000, true, 6); for (ASalSoldier* S : ASalSoldier::All()) if (S->Alive() && FVector::Dist(S->Eye(), B.P) < 1500) { FHitResult H; if (Ray(B.P + FVector(0, 0, 20), S->Eye(), H, S, true) && H.Distance < FVector::Dist(B.P, S->Eye()) - 40) continue; const FVector d = B.P - S->Eye(); const float f = FMath::Clamp(1.25f - d.Size() / 1500, 0.f, 1.f) * FMath::GetMappedRangeValueClamped(FVector2f(-0.2f, 0.6f), FVector2f(0.35f, 1.f), (float)(S->AimDir() | d.GetSafeNormal())); S->Flash = FMath::Max(S->Flash, f); if (S->bPlayer) ASalAudio::Get(this)->Deaf = FMath::Max(ASalAudio::Get(this)->Deaf, f); } break; }
	default: break;
	}
}
void ASalCombat::Explode(const FVector& P, float R, float Dmg, ASalSoldier* By, FName With, float Cr, const FVector& N, AActor* Direct, float Pen)
{
	ASalGameMode* G = ASalGameMode::Get(this); ASalFx* Fx = ASalFx::Get(this); const float Wz = G->WaterZ(P), Gz = G->W->HeightAt(P.X, P.Y); const bool bWat = P.Z < Wz + 60 && Gz < Wz - 60; const float S = FMath::Clamp(R / 700.f, 0.3f, 3.f); const bool bSmall = R < 400 && Dmg < 100; const float Hg = P.Z - Gz;
	if (bWat) { Fx->Splash(FVector(P.X, P.Y, Wz), S * 2.6f); ASalAudio::Explosion(this, P, S, true); } else { FHitResult H; ESalSurface Sf = ESalSurface::Dirt; const bool bAir = !Ray(P + N * 20, P - N * 120, H) && Hg > 250; if (H.bBlockingHit) Sf = SurfaceOf(H); if (With == "M67") Fx->Grenade(P, Sf); else if (bSmall) { Fx->Sparks(P, N, 14, 900); Fx->Dust(P, 0.8f, FLinearColor(0.35f, 0.32f, 0.28f)); Fx->Light(P + N * 30, FLinearColor(1, 0.6f, 0.3f), 700, 900, 0.08f); } else Fx->Explosion(P, S, Sf, bAir); if (bSmall) ASalAudio::At(this, "S_expl_grenade", P, 0.7f, FMath::FRandRange(1.1f, 1.3f), 14000, true, 3); else ASalAudio::Explosion(this, P, S, false); }
	if (!bSmall) Noise(P, 60000, By, true); const float Eff = Dmg / 150.f; ASalBuildings::Get(this)->Blast(P, R * 0.62f, Dmg * (Pen > 60 ? 2.1f : 1.2f) + Pen, FVector::ZeroVector); ASalFoliage::Get(this)->Blast(P, R * 0.8f, Dmg * 1.3f, By); if (Cr > 0 && Hg < Cr * 0.9f && !bWat) { G->Island->Terrain->Crater(P, Cr, Cr * 0.33f); G->Island->Terrain->Scorch(P, Cr * 2.2f, 0.9f); ASalFoliage::Get(this)->ClearGrass(P, Cr * 1.1f); }
	FHitResult H; const FVector O = P + N * 25; for (ASalSoldier* s : TArray<ASalSoldier*>(ASalSoldier::All()))
	{
		if (!s->Alive() || s->Mv == EMove::Vehicle || s->Mv == EMove::Plane) continue; const FVector C = s->GetActorLocation(); const float d = FMath::Max(0.f, (float)FVector::Dist(C, P) - 35); if (d > R * 1.0f) continue; float vis = 0; for (const FVector& q : { C, C + FVector(0, 0, s->HH * 0.8f) }) if (!Ray(O, q, H, s) || H.Distance > FVector::Dist(O, q) - 40) vis += 0.5f; if (s == Direct) vis = 1; if (vis <= 0 && d > R * 0.22f) continue; FSalDamage D; const float f = FMath::Pow(1 - d / (R * 1.0f), 1.35f); D.Dmg = Dmg * f * FMath::Max(0.3f, vis) * (s->Stance == EStance::Prone ? 0.62f : 1.f) * (s == Direct ? 2.f : 1.f); D.bBlast = true; D.P = C; D.Dir = ((C - P).GetSafeNormal() + FVector(0, 0, 0.4f)).GetSafeNormal(); D.By = By; D.With = With; D.Zone = 1; D.Dist = By ? FVector::Dist(By->GetActorLocation(), C) : 0; s->Suppress = FMath::Min(1.f, s->Suppress + f); if (s->OnFoot()) s->Vel += D.Dir * 420 * f; s->Damage(D); if (s->bPlayer) ASalAudio::Get(this)->Deaf = FMath::Max(ASalAudio::Get(this)->Deaf, f * 0.9f * FMath::Min(1.f, Eff));
	}
	for (ASalVehicle* v : TArray<ASalVehicle*>(ASalVehicle::All())) { if (v->bDead && v->DeadT > 0.2f && v != Direct) { continue; } const float d = FMath::Max(0.f, (float)FVector::Dist(v->Center(), P) - v->Radius() * 0.6f); if (v == Direct) v->Hit(Dmg * 1.2f + Pen * 7.f, P, -N, By, With, true, Pen); else if (d < R) { v->Hit(Dmg * (1 - d / R) * 0.7f, P, (v->Center() - P).GetSafeNormal(), By, With, true, Pen * 0.1f); } if (d < R && v->D && !v->bDead) v->Impulse(P, ((v->Center() - P).GetSafeNormal() + FVector(0, 0, 0.5f)) * (1 - d / R) * Dmg * 6500); }
	if (ASalMatch* M = ASalMatch::Get(this)) M->OnExplosion(P, S);
}
void ASalCombat::Airstrike(const FVector& T, ASalSoldier* By, int32 Kind)
{
	const bool bPl = By && By->bPlayer; if (bPl) { ASalAudio::UI(this, "S_ui_radio_open", 0.7f); ASalAudio::Say(this, "S_vo_sup_fire_mission_received", 0.3f, 5); } ASalMatch* M = ASalMatch::Get(this);
	if (Kind == 0) { if (bPl) { ASalAudio::Say(this, "S_vo_sup_shot", 2.8f, 5); ASalAudio::Say(this, "S_vo_sup_splash", 5.2f, 5); } Dangers.Add({ T, 22, 2600 }); for (int32 i = 0; i < 12; i++) Pend.Add({ 6.f + i * 1.05f + FMath::FRand() * 0.5f, [this, T, By = TWeakObjectPtr<ASalSoldier>(By)] { const float a = FMath::FRand() * 6.283f, r = FMath::Sqrt(FMath::FRand()) * 2300; const FVector P(T.X + FMath::Cos(a) * r, T.Y + FMath::Sin(a) * r, 0); const float gz = FMath::Max(0.f, ASalGameMode::Get(this)->W->HeightAt(P.X, P.Y)); Launch(EProj::Artillery, FVector(P.X, P.Y, gz + 42000), FVector(0, 0, -21000), By.Get(), "155mm"); } }); }
	else if (M) M->Flyover(T, By, Kind);
}
void ASalCombat::Tick(float Dt)
{
	Super::Tick(Dt); if (!ASalGameMode::Get(this) || !ASalGameMode::Get(this)->W || !ASalGameMode::Get(this)->Island) return; Dt = FMath::Min(Dt, 0.1f); for (int32 i = Pend.Num() - 1; i >= 0; i--) if ((Pend[i].T -= Dt) <= 0) { auto F = MoveTemp(Pend[i].F); Pend.RemoveAtSwap(i); F(); }
	bIter = true; for (int32 i = 0; i < Ps.Num();) { bool k; FSalProj B = Ps[i]; switch (B.K) { case EProj::Bullet: case EProj::Pellet: case EProj::HMG: case EProj::Auto30: k = StepBullet(B, Dt); break; case EProj::Frag: case EProj::Smoke: case EProj::Flash: k = StepGrenade(B, Dt); break; default: k = StepRocket(B, Dt); } if (k) Ps[i++] = B; else { FreeMesh(B); Ps.RemoveAtSwap(i, EAllowShrinking::No); } } bIter = false; Ps.Append(New); New.Reset();
	for (int32 i = Smk.Num() - 1; i >= 0; i--) { auto& S = Smk[i]; S.T -= Dt; S.R = FMath::Min(520.f, S.R + 210 * Dt) * (S.T < 3 ? S.T / 3 : 1); if (S.T <= 0) Smk.RemoveAtSwap(i); } for (int32 i = Dangers.Num() - 1; i >= 0; i--) if ((Dangers[i].T -= Dt) <= 0) Dangers.RemoveAtSwap(i); for (int32 i = Noises.Num() - 1; i >= 0; i--) if ((Noises[i].T += Dt) > 0.6f) Noises.RemoveAtSwap(i);
}
