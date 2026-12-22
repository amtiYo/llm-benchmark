#include "SalSoldier.h"
#include "Salient.h"
#include "SalAssets.h"
#include "SalGameMode.h"
#include "SalNoise.h"
#include "SalTerrain.h"
#include "SalBuildings.h"
#include "SalVehicle.h"
#include "SalFx.h"
#include "SalAudio.h"
#include "SalMatch.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "PhysicsEngine/PhysicsAsset.h"

static TArray<ASalSoldier*> GAll; const TArray<ASalSoldier*>& ASalSoldier::All() { return GAll; }
ASalSoldier::ASalSoldier()
{
	PrimaryActorTick.bCanEverTick = true; AutoPossessAI = EAutoPossessAI::Disabled; Cap = CreateDefaultSubobject<UCapsuleComponent>("Cap"); RootComponent = Cap; Cap->InitCapsuleSize(32, 90); Cap->SetCollisionEnabled(ECollisionEnabled::QueryOnly); Cap->SetCollisionObjectType(ECC_Pawn); Cap->SetCollisionResponseToAllChannels(ECR_Ignore); Cap->SetCollisionResponseToChannel(ECC_PhysicsBody, ECR_Overlap); Cap->SetGenerateOverlapEvents(false); Cap->bNavigationRelevant = false; Cap->SetCanEverAffectNavigation(false);
	Body = CreateDefaultSubobject<USkeletalMeshComponent>("Body"); Body->SetupAttachment(Cap); Body->SetRelativeLocationAndRotation(FVector(0, 0, -90), FRotator(0, -90, 0)); Body->SetCollisionEnabled(ECollisionEnabled::NoCollision); Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; Body->bEnableUpdateRateOptimizations = true; Body->SetGenerateOverlapEvents(false); Body->bCastInsetShadow = false; Body->SetBoundsScale(1.4f); Body->bUseAttachParentBound = false;
	auto Mk = [&](const TCHAR* N, USceneComponent* P) { auto* C = CreateDefaultSubobject<UStaticMeshComponent>(N); C->SetupAttachment(P); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetGenerateOverlapEvents(false); C->SetUsingAbsoluteScale(false); return C; };
	GunBody = Mk(TEXT("GunBody"), Body); GunMag = Mk(TEXT("GunMag"), GunBody); GunOptic = Mk(TEXT("GunOptic"), GunBody); GunMuz = Mk(TEXT("GunMuz"), GunBody); Pack = Mk(TEXT("Pack"), Body); Canopy = Mk(TEXT("Canopy"), Cap); Lines = Mk(TEXT("Lines"), Cap); MaskM = Mk(TEXT("MaskM"), Body); NvgM = Mk(TEXT("NvgM"), Body); for (auto* c : { Canopy.Get(), Lines.Get(), MaskM.Get(), NvgM.Get(), Pack.Get() }) c->SetVisibility(false); for (auto* c : { GunMag.Get(), GunOptic.Get(), GunMuz.Get() }) c->SetCastShadow(false);
}
USalAnim* ASalSoldier::Anim() const { return Cast<USalAnim>(Body->GetAnimInstance()); }
void ASalSoldier::BeginPlay()
{
	Super::BeginPlay(); GAll.Add(this); auto& A = USalAssets::Get(); USkeletalMesh* M = A.Skel("SK_soldier"); if (!M) M = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple")); Body->SetSkeletalMesh(M); Body->SetAnimInstanceClass(USalAnim::StaticClass()); if (UPhysicsAsset* PA = LoadObject<UPhysicsAsset>(nullptr, TEXT("/Game/Characters/Mannequins/Rigs/PA_Mannequin.PA_Mannequin"))) Body->SetPhysicsAsset(PA);
	auto Att = [&](UStaticMeshComponent* C, const TCHAR* N, const TCHAR* Key) { UStaticMesh* S = A.Mesh(N, true); if (!S) return; C->SetStaticMesh(S); auto O = USalAssets::Obj(USalAssets::Obj(A.Meta(TEXT("soldier")), TEXT("attachments")), N); FString B = TEXT("head"); if (O) O->TryGetStringField(TEXT("bone"), B); C->AttachToComponent(Body, FAttachmentTransformRules::KeepRelativeTransform, *B); const FVector R = USalAssets::Vec(O, TEXT("rel_rotation_pitch_yaw_roll")); C->SetRelativeLocationAndRotation(USalAssets::Vec(O, TEXT("rel_location_cm")), FRotator(R.X, R.Y, R.Z)); };
	Att(MaskM, TEXT("SM_sol_GasMask"), TEXT("mask")); Att(NvgM, TEXT("SM_sol_NVG"), TEXT("nvg")); Att(Pack, TEXT("SM_sol_ParachutePack"), TEXT("pack")); Canopy->SetStaticMesh(A.Mesh("SM_chute_canopy", true)); Lines->SetStaticMesh(A.Mesh("SM_chute_lines", true));
}
void ASalSoldier::EndPlay(const EEndPlayReason::Type R) { GAll.Remove(this); Super::EndPlay(R); }
void ASalSoldier::SetCamo(int32 i)
{
	Camo = i; static const FName T[] = { "T_camo_woodland", "T_camo_multi", "T_camo_arid", "T_camo_urban" }; UTexture* X = USalAssets::Get().Tex(T[i & 3]); for (int32 m = 0; m < Body->GetNumMaterials(); m++) if (UMaterialInterface* I = Body->GetMaterial(m)) { UMaterialInstanceDynamic* D = Body->CreateDynamicMaterialInstance(m, I); if (D && X) { D->SetTextureParameterValue(TEXT("Camo"), X); } }
}
FVector ASalSoldier::Eye() const
{
	if (Mv == EMove::Vehicle && Veh.IsValid()) return Veh->EyePos(Seat); const float h = FMath::Lerp(FMath::Lerp(164.f, 118.f, CrouchA), 34.f, ProneA); return FVector(Smooth.X, Smooth.Y, Smooth.Z) + FVector(0, 0, h) + FRotator(0, Aim.Yaw, 0).RotateVector(FVector(8 + 14 * ProneA, Lean * 30 * (1 - ProneA), -FMath::Abs(Lean) * 6));
}
void ASalSoldier::Teleport(const FVector& F, float Y) { SetActorLocation(F + FVector(0, 0, HH), false, nullptr, ETeleportType::ResetPhysics); Smooth = F; Aim = FRotator(0, Y, 0); Vel = FVector::ZeroVector; SetActorRotation(FRotator(0, Y, 0)); }
void ASalSoldier::SetStance(EStance S) { if (Mv == EMove::Swim) S = EStance::Stand; Want = S; }
void ASalSoldier::Resize(float Dt)
{
	const float T = Want == EStance::Stand ? 90.f : Want == EStance::Crouch ? 60.f : 34.f; if (T > HH + 0.5f) { FHitResult H; FVector P = GetActorLocation(); const float Up = (T - HH) * 2; if (Lod == 0) { FCollisionQueryParams Q; Q.AddIgnoredActor(this); if (GetWorld()->SweepSingleByChannel(H, P, P + FVector(0, 0, Up), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(26), Q)) return; } } if (FMath::Abs(T - HH) > 0.5f) { const FVector F = Feet(); HH = T; Cap->SetCapsuleSize(FMath::Min(32.f, T), T); SetActorLocation(F + FVector(0, 0, HH)); } Stance = Want;
	const float kc = Stance == EStance::Prone ? 5.f : 9.f; CrouchA = FMath::FInterpTo(CrouchA, Stance == EStance::Crouch ? 1.f : 0.f, Dt, kc); ProneA = FMath::FInterpTo(ProneA, Stance == EStance::Prone ? 1.f : 0.f, Dt, 4.5f);
}
bool ASalSoldier::Sweep(FVector& P, FVector D, FHitResult& H, float Sh) const { FCollisionQueryParams Q(SCENE_QUERY_STAT(SalMove), false, this); const bool b = GetWorld()->SweepSingleByChannel(H, P, P + D, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(FMath::Min(30.f, HH) - Sh, HH - Sh), Q); if (b && H.bStartPenetrating) { P += H.Normal * (H.PenetrationDepth + 0.6f); return true; } P = b ? P + D * FMath::Max(0.f, H.Time - 0.4f / FMath::Max(0.4f, (float)D.Size())) : P + D; return b; }
bool ASalSoldier::Floor(const FVector& P, float Down, FHitResult& H) const { FCollisionQueryParams Q(SCENE_QUERY_STAT(SalFloor), false, this); return GetWorld()->SweepSingleByChannel(H, P, P - FVector(0, 0, Down), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(FMath::Min(28.f, HH - 1), HH - 1), Q) && !H.bStartPenetrating; }
void ASalSoldier::MoveGround(float Dt)
{
	const float Yaw = Aim.Yaw; FVector Wish = FRotator(0, Yaw, 0).RotateVector(FVector(In.Fwd, In.Right, 0)); const float Mag = FMath::Min(1.f, (float)Wish.Size()); Wish = Wish.GetSafeNormal(); const float Wt = HasGun() ? Gun().D->Weight : 1; const bool bSpr = In.bSprint && In.Fwd > 0.5f && Stance == EStance::Stand && !In.bAim && WS != EWState::Reload && WS != EWState::ReloadEmpty && Stamina > 0.02f && WaterDepth < 60;
	SprintA = FMath::FInterpTo(SprintA, bSpr && Mag > 0.1f ? 1.f : 0.f, Dt, 8.f); Stamina = FMath::Clamp(Stamina + (bSpr && Mag > 0 ? -Dt / 14.f : Dt / 9.f), 0.f, 1.f); float Sp = Stance == EStance::Prone ? 95.f : Stance == EStance::Crouch ? 215.f : bSpr ? 640.f : 430.f; if (In.bAim && Stance != EStance::Prone) Sp = FMath::Min(Sp, Stance == EStance::Crouch ? 150.f : 235.f); Sp *= 1.03f - Wt * 0.012f; if (In.Fwd < -0.1f) Sp *= 0.78f; if (WS == EWState::Heal || WS == EWState::Medkit || WS == EWState::Plate) Sp *= 0.55f; if (WaterDepth > 30) Sp *= FMath::GetMappedRangeValueClamped(FVector2f(30, 130), FVector2f(0.85f, 0.45f), WaterDepth); if (Hurt > 0.4f) Sp *= 0.92f;
	if (bSliding) { SlideT += Dt; Vel *= FMath::Exp(-Dt * 1.15f); if (SlideT > 0.95f || Vel.Size2D() < 230) bSliding = false; } else { const FVector T = Wish * Sp * Mag; FVector h(Vel.X, Vel.Y, 0); const float Acc = T.SizeSquared() > h.SizeSquared() ? 9.5f : 11.f; h = FMath::VInterpTo(h, T, Dt, Acc * (Stance == EStance::Prone ? 0.8f : 1)); if (h.Size() < 4 && Mag < 0.01f) h = FVector::ZeroVector; Vel = FVector(h.X, h.Y, 0); }
	if (In.bJump) { In.bJump = false; if (Stance != EStance::Stand) { SetStance(EStance::Stand); } else if (TryVault()) return; else if (Stamina > 0.1f) { Vel.Z = 395; Stamina -= 0.08f; Mv = EMove::Air; GroundT = 0; ASalAudio::At(this, "S_jump", Feet(), 0.5f, 1, 1800); MoveAir(Dt); return; } }
	FVector P = GetActorLocation(); FVector D = FVector(Vel.X, Vel.Y, 0) * Dt; FHitResult H; const float z0 = P.Z;
	if (!D.IsNearlyZero())
	{
		const FVector P0 = P; if (Sweep(P, D, H)) { // step up, slide
			FVector Q = P0; FHitResult U; Sweep(Q, FVector(0, 0, 48), U); FVector R = Q; FHitResult F; const bool bF = Sweep(R, D, F); if (bF) { FVector S = FVector::VectorPlaneProject(D * (1 - F.Time), FVector(F.Normal.X, F.Normal.Y, 0).GetSafeNormal()); FHitResult F2; Sweep(R, S, F2); } FHitResult G; FVector T = R; const bool g = Sweep(T, FVector(0, 0, -96), G); const bool bWalk = g && G.ImpactNormal.Z > 0.66f && T.Z - z0 < 49 && T.Z - z0 > -48;
			if (bWalk && FVector::DistSquared2D(T, P0) > FVector::DistSquared2D(P, P0) + 0.05f) P = T; else { FVector N = H.Normal; if (N.Z < 0.66f) N.Z = FMath::Min(N.Z, 0.0); N = N.GetSafeNormal(); FVector S = FVector::VectorPlaneProject(D * (1 - H.Time), N); FHitResult H2; if (Sweep(P, S, H2)) { FVector S2 = FVector::VectorPlaneProject(S * (1 - H2.Time), H2.Normal); if ((S2 | D) > 0) Sweep(P, S2, H2); } const FVector v = FVector::VectorPlaneProject(Vel, N); Vel.X = v.X; Vel.Y = v.Y; } }
	}
	FHitResult G; if (Floor(P, 52, G)) { P.Z = G.Location.Z + 1.2f; if (G.ImpactNormal.Z < 0.62f) { Vel += FVector(G.ImpactNormal.X, G.ImpactNormal.Y, 0) * 900 * Dt; P += FVector(G.ImpactNormal.X, G.ImpactNormal.Y, 0) * 120 * Dt; } GroundT += Dt; if (++StepN % 7 == 0) Ground = ASalCombat::Get(this)->SurfaceOf(G); } else { Mv = EMove::Air; GroundT = 0; } SetActorLocation(P);
}
void ASalSoldier::MoveAir(float Dt)
{
	const FVector W0 = FRotator(0, Aim.Yaw, 0).RotateVector(FVector(In.Fwd, In.Right, 0)); Vel += FVector(W0.X, W0.Y, 0) * 260 * Dt; Vel.Z -= 980 * Dt; if (In.bJump) { In.bJump = false; if (TryVault()) return; } FVector P = GetActorLocation(); FHitResult H; const FVector D = Vel * Dt; if (Sweep(P, D, H)) { if (H.ImpactNormal.Z > 0.62f && Vel.Z <= 0) { Landed(-Vel.Z); Vel.Z = 0; Mv = EMove::Ground; } else { const FVector S = FVector::VectorPlaneProject(D * (1 - H.Time), H.Normal); FHitResult H2; Sweep(P, S, H2); Vel = FVector::VectorPlaneProject(Vel, H.Normal); } } SetActorLocation(P); SprintA = FMath::FInterpTo(SprintA, 0.f, Dt, 5.f);
}
void ASalSoldier::Landed(float V) { FallV = V; if (bPlayer || Dist < 4000) ASalAudio::At(this, V > 650 ? "S_land_hard" : "S_land_soft", Feet(), FMath::Clamp(V / 700, 0.25f, 1.f), 1, 2500); if (V > 1050) { FSalDamage D; D.Dmg = (V - 1050) * 0.085f; D.bFall = true; D.P = Feet(); D.Dir = FVector::UpVector; D.With = "Fall"; Damage(D); } if (V > 500 && Ground != ESalSurface::Concrete) ASalFx::Get(this)->Dust(Feet(), 0.5f, FLinearColor(0.3f, 0.25f, 0.18f)); }
bool ASalSoldier::TryVault()
{
	if (Stance == EStance::Prone) return false; const FVector F = FRotator(0, Aim.Yaw, 0).Vector(), Ft = Feet(); FCollisionQueryParams Q(SCENE_QUERY_STAT(SalVault), false, this); FHitResult H; const FVector A = Ft + FVector(0, 0, 62); if (!GetWorld()->SweepSingleByChannel(H, A, A + F * 95, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeSphere(14), Q) || H.bStartPenetrating || H.ImpactNormal.Z > 0.5f) return false;
	FHitResult T; const FVector B = H.ImpactPoint + F * 16; if (!GetWorld()->LineTraceSingleByChannel(T, FVector(B.X, B.Y, Ft.Z + 215), FVector(B.X, B.Y, Ft.Z + 40), ECC_Pawn, Q) || T.bStartPenetrating) return false; const float h = T.ImpactPoint.Z - Ft.Z; if (h < 45 || h > 205) return false;
	FVector Over = H.ImpactPoint + F * 75; FHitResult L; float zl = T.ImpactPoint.Z; const bool bOver = h < 135 && !GetWorld()->LineTraceSingleByChannel(L, FVector(B.X, B.Y, T.ImpactPoint.Z + 40), FVector(Over.X, Over.Y, T.ImpactPoint.Z + 40), ECC_Pawn, Q) && GetWorld()->LineTraceSingleByChannel(L, FVector(Over.X, Over.Y, T.ImpactPoint.Z + 40), FVector(Over.X, Over.Y, T.ImpactPoint.Z - 260), ECC_Pawn, Q); FVector End = bOver ? FVector(Over.X, Over.Y, L.ImpactPoint.Z) : T.ImpactPoint + F * 26;
	if (GetWorld()->OverlapBlockingTestByChannel(End + FVector(0, 0, 64), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(24, 58), Q)) { End = T.ImpactPoint + F * 12; if (GetWorld()->OverlapBlockingTestByChannel(End + FVector(0, 0, 64), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(24, 58), Q)) return false; }
	VaultA = Ft; VaultB = FVector(T.ImpactPoint.X, T.ImpactPoint.Y, FMath::Max(T.ImpactPoint.Z + 4, End.Z)); VaultC = End; VaultT = 0; VaultD = FMath::Lerp(0.42f, 0.85f, FMath::Clamp((h - 45) / 150, 0.f, 1.f)); Mv = EMove::Vault; ASalAudio::At(this, "S_vault", Ft, 0.7f, 1, 2000); return true;
}
void ASalSoldier::MoveSwim(float Dt)
{
	const FVector F = FRotator(FMath::Clamp(Aim.Pitch, -50.0, 20.0), Aim.Yaw, 0).Vector(), R = FRotator(0, Aim.Yaw, 0).RotateVector(FVector::RightVector); FVector T = F * In.Fwd + R * In.Right; if (In.bJump) T.Z += 0.6f; T = T.GetClampedToMaxSize(1) * (In.bSprint ? 235.f : 165.f); const float Sf = ASalGameMode::Get(this)->WaterZ(GetActorLocation()); const float Want0 = Sf - 104; const float z = Feet().Z; if (T.Z > -30 || Feet().Z > Want0 + 5) T.Z = FMath::Clamp((Want0 - z) * 3.0, -160.0, 160.0); Vel = FMath::VInterpTo(Vel, T, Dt, 2.2f); FVector P = GetActorLocation(); FHitResult H; if (Sweep(P, Vel * Dt, H)) { const FVector S = FVector::VectorPlaneProject(Vel * Dt * (1 - H.Time), H.Normal); FHitResult H2; Sweep(P, S + FVector(0, 0, 2), H2); } SetActorLocation(P); SprintA = 0; if (WS != EWState::Ready) CancelAction();
}
void ASalSoldier::Jump(const FVector& P, const FVector& V) { Mv = EMove::Freefall; SetActorHiddenInGame(false); SetActorLocation(P); Smooth = P - FVector(0, 0, HH); Vel = V; ChuteT = 0; Pack->SetVisibility(true); if (bPlayer && !WindSnd) WindSnd = ASalAudio::Loop2D(this, "S_freefall_wind_loop", 0.01f); }
void ASalSoldier::OpenChute() { if (Mv != EMove::Freefall) return; Mv = EMove::Chute; ChuteT = 0; ChuteYaw = Aim.Yaw; Canopy->SetVisibility(true); Lines->SetVisibility(true); ASalAudio::At(this, "S_parachute_open", GetActorLocation(), 1, 1, 9000); }
void ASalSoldier::CutChute() { Canopy->SetVisibility(false); Lines->SetVisibility(false); Pack->SetVisibility(false); }
void ASalSoldier::MoveSky(float Dt)
{
	FVector P = GetActorLocation(); const auto* G = ASalGameMode::Get(this); const float gz = G && G->W ? FMath::Max(0.f, G->W->HeightAt(P.X, P.Y)) : 0; ChuteT += Dt;
	if (Mv == EMove::Freefall)
	{
		// tracking: pitch controls glide, terminal velocity about 55 m/s flat, 75 m/s head down
		const float dive = FMath::Clamp(-Aim.Pitch / 80.f, 0.f, 1.f) * FMath::Max(0.f, In.Fwd); const float Vt = FMath::Lerp(5000.f, 7600.f, dive), Vh = In.Fwd > 0 ? FMath::Lerp(2700.f, 900.f, dive) : 0; const FVector Hd = FRotator(0, Aim.Yaw, 0).Vector() * (In.Fwd > 0 ? Vh : In.Fwd * 900.f) + FRotator(0, Aim.Yaw, 0).RotateVector(FVector::RightVector) * In.Right * 1400; Vel.X = FMath::FInterpTo(Vel.X, Hd.X, Dt, 0.75f); Vel.Y = FMath::FInterpTo(Vel.Y, Hd.Y, Dt, 0.75f); Vel.Z = FMath::FInterpTo(Vel.Z, -Vt, Dt, 0.42f); if (P.Z - HH - gz < (bPlayer ? 16000.f : 13000.f + 9000.f * FMath::Frac(Num * 0.618f))) OpenChute();
	}
	else
	{
		const float Op = FMath::Clamp(ChuteT / 1.7f, 0.f, 1.f); ChuteYaw = FMath::FixedTurn(ChuteYaw, bPlayer ? ChuteYaw + In.Right * 60 : Aim.Yaw, 60 * Dt); ChuteBank = FMath::FInterpTo(ChuteBank, bPlayer ? In.Right * 26 : FMath::Clamp(FRotator::NormalizeAxis(Aim.Yaw - ChuteYaw), -25.0, 25.0), Dt, 2.f); const float brake = FMath::Max(0.f, -In.Fwd), spd = FMath::Max(0.f, In.Fwd); const FVector T = FRotator(0, ChuteYaw, 0).Vector() * FMath::Lerp(1120.f + 620 * spd, 420.f, brake) + FVector(0, 0, -(780 + 640 * spd - 340 * brake + FMath::Abs(ChuteBank) * 8)); Vel = FMath::VInterpTo(Vel, T, Dt, FMath::Lerp(0.6f, 3.0f, Op)); if (P.Z - HH - gz < 700) Vel.Z = FMath::Max(Vel.Z, -480.0);
	}
	FHitResult H; const FVector D = Vel * Dt; if (P.Z - gz < 9000 || Mv == EMove::Freefall) { if (Sweep(P, D, H)) { if (H.ImpactNormal.Z > 0.5f || P.Z - HH - gz < 60) { const float v = -Vel.Z; const bool bC = Mv == EMove::Chute; Mv = EMove::Ground; CutChute(); if (WindSnd) { WindSnd->Stop(); WindSnd = nullptr; } Vel *= 0.35f; Vel.Z = 0; Landed(bC ? FMath::Min(v, 560.f) : v); if (bPlayer) { ASalAudio::UI(this, "S_parachute_release", 0.6f); ASalAudio::Say(this, "S_vo_land_boots", 0.6f); } Equip(W[0].Valid() ? 0 : 2); } else { Vel = FVector::VectorPlaneProject(Vel, H.Normal) + H.Normal * 120; } } } else P += D;
	if (P.Z - HH < 0 && gz <= 1) { P.Z = HH - 60; Mv = EMove::Swim; CutChute(); if (WindSnd) { WindSnd->Stop(); WindSnd = nullptr; } ASalFx::Get(this)->Splash(P, 1.f); ASalAudio::At(this, "S_water_enter", P, 1, 1, 6000); Vel *= 0.1f; } SetActorLocation(P); if (WindSnd) { WindSnd->SetVolumeMultiplier(FMath::Clamp((float)Vel.Size() / 5500.f, 0.f, 1.f) * 0.9f); WindSnd->SetPitchMultiplier(FMath::Lerp(0.8f, 1.15f, FMath::Clamp((float)Vel.Size() / 7000.f, 0.f, 1.f))); }
	if (Mv == EMove::Chute) { const float s = FMath::InterpEaseOut(0.05f, 1.f, FMath::Clamp(ChuteT / 1.5f, 0.f, 1.f), 2.5f); const FRotator R(FMath::Sin(ChuteT * 1.1f) * 3 - In.Fwd * 5, ChuteYaw, ChuteBank); for (auto* c : { Canopy.Get(), Lines.Get() }) { c->SetWorldLocationAndRotation(P + FVector(0, 0, HH - 33), R); c->SetWorldScale3D(FVector(s, s, FMath::Min(1.f, s * 1.6f))); } SetActorRotation(FRotator(0, ChuteYaw, 0)); } else SetActorRotation(FRotator(0, Aim.Yaw, 0));
}
void ASalSoldier::MoveFar(float Dt)
{
	// cheap movement for distant bots: follow the path height, refresh the floor now and then
	FVector Wish = FRotator(0, Aim.Yaw, 0).RotateVector(FVector(In.Fwd, In.Right, 0)); const float Sp = Stance == EStance::Prone ? 95 : Stance == EStance::Crouch ? 210 : In.bSprint ? 600 : 410; SprintA = In.bSprint && Wish.SizeSquared() > 0.1 ? 1 : 0; Vel = FMath::VInterpTo(FVector(Vel.X, Vel.Y, 0), Wish.GetClampedToMaxSize(1) * Sp, Dt, 6.f); FVector P = GetActorLocation() + Vel * Dt; In.bJump = false; if ((FarT -= Dt) <= 0) { FarT = 0.25f + FMath::FRand() * 0.1f; FHitResult H; const FVector A = P + FVector(0, 0, 60), E = P - FVector(0, 0, HH + 260); if (ASalCombat::Get(this)->Ray(A, E, H, this)) FloorZ = H.ImpactPoint.Z; else FloorZ = ASalGameMode::Get(this)->W->HeightAt(P.X, P.Y); } else { const float tz = ASalGameMode::Get(this)->W->HeightAt(P.X, P.Y); if (FMath::Abs(FloorZ - tz) < 60) FloorZ = tz; } P.Z = FMath::FInterpTo(P.Z, FloorZ + HH, Dt, 12.f); SetActorLocation(P); GroundT += Dt;
}
void ASalSoldier::Move(float Dt)
{
	const FVector P = GetActorLocation(); ASalGameMode* G = ASalGameMode::Get(this); if (!G || !G->W) return; if (Mv == EMove::Vault) { VaultT += Dt / VaultD; const float t = FMath::Min(1.f, VaultT); const FVector F = t < 0.5f ? FMath::Lerp(VaultA, VaultB, FVector(SalNoise::SStep(0.15f, 0.5f, t), SalNoise::SStep(0.15f, 0.5f, t), SalNoise::SStep(0.f, 0.42f, t))) : FMath::Lerp(VaultB, VaultC, FVector(SalNoise::SStep(0.5f, 1.f, t), SalNoise::SStep(0.5f, 1.f, t), SalNoise::SStep(0.62f, 1.f, t))); SetActorLocation(F + FVector(0, 0, HH)); Vel = (VaultC - VaultA).GetSafeNormal2D() * 160; if (t >= 1) { Mv = EMove::Ground; if (Lod == 0) { FHitResult H; if (!Floor(GetActorLocation() + FVector(0, 0, 4), 40, H)) Mv = EMove::Air; } } return; }
	if (Mv == EMove::Freefall || Mv == EMove::Chute) { MoveSky(Dt); return; } if (Mv == EMove::Plane || Mv == EMove::Vehicle || Mv == EMove::Dead) return;
	const float Wz = G->WaterZ(P); WaterDepth = FMath::Max(0.f, Wz - (float)Feet().Z); if (Mv == EMove::Swim) { if (WaterDepth < 105) { Mv = EMove::Ground; ASalAudio::At(this, "S_water_exit", P, 0.6f, 1, 2500); } } else if (WaterDepth > 132) { Mv = EMove::Swim; SetStance(EStance::Stand); if (Vel.Z < -250) { ASalFx::Get(this)->Splash(FVector(P.X, P.Y, Wz), 0.6f); ASalAudio::At(this, "S_water_enter", P, 0.9f, 1, 5000); } }
	Resize(Dt); if (Mv == EMove::Swim) MoveSwim(Dt); else if (Lod >= 1 && !bPlayer && Mv == EMove::Ground) MoveFar(Dt); else if (Mv == EMove::Air) MoveAir(Dt); else MoveGround(Dt); Lean = FMath::FInterpTo(Lean, Mv == EMove::Ground && SprintA < 0.3f ? In.Lean : 0.f, Dt, 9.f);
}
void ASalSoldier::Steps(float Dt)
{
	if (Mv == EMove::Swim) { StepD += Vel.Size() * Dt; if (StepD > 190) { StepD = 0; if (Dist < 4000) ASalAudio::At(this, "S_swim_stroke", GetActorLocation(), 0.5f, 1, 3000); } return; } if (Mv != EMove::Ground || Dist > 3800 || bSliding) return; const float v = Speed2D(); StepD += v * Dt; const float L = Stance == EStance::Prone ? 90 : v > 520 ? 178 : v > 300 ? 142 : 96; if (StepD < L) return; StepD = 0; if (Stance == EStance::Prone) { ASalAudio::At(this, "S_crawl", Feet(), 0.35f, 1, 1500); return; }
	const TCHAR* S = WaterDepth > 8 ? TEXT("water") : Ground == ESalSurface::Grass ? TEXT("grass") : Ground == ESalSurface::Dirt ? TEXT("dirt") : Ground == ESalSurface::Gravel || Ground == ESalSurface::Rock ? TEXT("gravel") : Ground == ESalSurface::Sand ? TEXT("sand") : Ground == ESalSurface::Metal ? TEXT("metal") : Ground == ESalSurface::Wood ? TEXT("wood") : TEXT("concrete"); const bool r = v > 300; const float Vo = (Stance == EStance::Crouch ? 0.18f : r ? (v > 520 ? 0.75f : 0.5f) : 0.3f) * (bPlayer ? 0.62f : 1.25f); ASalAudio::At(this, *FString::Printf(TEXT("S_step_%s_%s"), S, r ? TEXT("run") : TEXT("walk")), Feet(), Vo, FMath::FRandRange(0.94f, 1.06f), r ? 3800 : 1700, false, bPlayer ? 2 : 1); if (r && FMath::FRand() < 0.35f) ASalAudio::At(this, "S_gear_rattle", GetActorLocation(), Vo * 0.4f, 1, 1500, false, 0); if (r) ASalCombat::Get(this)->Noise(Feet(), v > 520 ? 3600 : 2400, this, false);
	if (WaterDepth > 8 && Dist < 2500) ASalFx::Get(this)->Splash(FVector(Feet().X, Feet().Y, ASalGameMode::Get(this)->WaterZ(Feet())), 0.12f);
}
// ------------------------------------------------------------------ weapons
void ASalSoldier::RefreshGun()
{
	auto& A = USalAssets::Get(); const FSalWeapon& G = Gun(); const bool v = G.Valid(); GunBody->SetVisibility(v, true); if (!v) return; const FSalWMeta& M = FSalArsenal::Meta(G.D->Id); GunBody->SetStaticMesh(A.Mesh(*G.D->Mesh(TEXT("Body")), true)); if (!GunBody->GetStaticMesh()) GunBody->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Weapons/Rifle/Meshes/SM_Rifle.SM_Rifle"))); GunMag->SetStaticMesh(A.Mesh(*G.D->Mesh(G.D->Id == "rpg7" ? TEXT("Rocket") : TEXT("Mag")), true)); GunMag->SetVisibility(!G.D->Tube()); GunMag->SetRelativeLocation(FVector::ZeroVector); GunOptic->SetStaticMesh(G.Optic.IsNone() ? nullptr : A.Mesh(*FString::Printf(TEXT("SM_opt_%s"), *G.Optic.ToString()), true)); GunOptic->SetRelativeLocation(M.Optic); GunMuz->SetStaticMesh(G.bSupp ? A.Mesh(G.D->Cal == ECal::C9 ? "SM_att_supp9" : "SM_att_supp556", true) : nullptr); GunMuz->SetRelativeLocation(M.MuzzleMount);
}
void ASalSoldier::Equip(int32 S, bool bI) { if (S < 0 || S > 2 || !W[S].Valid()) return; if (bI) { Cur = S; NextW = -1; WS = EWState::Ready; WSt = 0; RefreshGun(); return; } if (S == Cur && WS != EWState::Lower) return; NextW = S; if (!W[Cur].Valid()) { Cur = S; NextW = -1; WS = EWState::Raise; WSt = 0; WSd = 0.45f; RefreshGun(); } else { WS = EWState::Lower; WSt = 0; WSd = 0.22f + W[Cur].D->Weight * 0.012f; } Ev = 0; }
void ASalSoldier::Reload()
{
	if (!HasGun() || Busy() || Mv == EMove::Swim) return; FSalWeapon& G = Gun(); if (G.D->Tube() ? G.Ammo >= G.D->Mag : G.Ammo >= G.D->Mag + (G.D->Launcher() || G.D->Class == EWClass::LMG ? 0 : 1)) return; if (Ammo[(int32)G.D->Cal] <= 0) return; Ev = 0; WSt = 0; BoltT = 1; if (G.D->Tube()) { WS = EWState::ShellIn; WSd = G.D->Reload; } else { const bool E = G.Ammo == 0; WS = E ? EWState::ReloadEmpty : EWState::Reload; WSd = E ? G.D->ReloadE : G.D->Reload; } if (!bPlayer && FMath::FRand() < 0.3f && Dist < 5000) ASalAudio::At(this, "S_vo_bark_reloading", Eye(), 0.8f, FMath::Lerp(0.92f, 1.08f, FMath::Frac(Num * 0.37f)), 5000);
}
void ASalSoldier::CancelAction() { if (WS == EWState::Lower || WS == EWState::Raise) return; WS = EWState::Ready; WSt = 0; Ev = 0; }
void ASalSoldier::Throw(int32 K) { if (Busy() || !OnFoot() || Mv == EMove::Swim) return; int32& N = K == 0 ? Frag : K == 1 ? SmokeN : FlashN; if (N <= 0) return; ThrowSel = K; WS = EWState::Throw; WSt = 0; WSd = 1.05f; Ev = 0; ASalAudio::At(this, "S_grenade_pin", Eye(), 0.6f, 1, 1500); }
void ASalSoldier::Use(int32 K) { if (Busy() || Mv == EMove::Swim) return; if (K == 0 && (Bandages <= 0 || Health >= 75)) return; if (K == 1 && (Medkits <= 0 || Health >= 100)) return; if (K == 2 && (Plates <= 0 || Armor > Vest * 50.f - 1)) return; WS = K == 0 ? EWState::Heal : K == 1 ? EWState::Medkit : EWState::Plate; WSt = 0; WSd = K == 0 ? 3.2f : K == 1 ? 6.0f : 2.6f; Ev = 0; ASalAudio::At(this, K == 0 ? "S_use_bandage" : K == 1 ? "S_use_medkit" : "S_armor_plate_insert", Eye(), 0.8f, 1, 1500); }
void ASalSoldier::Melee() { if (Busy() || !OnFoot()) return; WS = EWState::Melee; WSt = 0; WSd = 0.62f; Ev = 0; ASalAudio::At(this, "S_knife_swing", Eye(), 0.8f, 1, 1500); }
void ASalSoldier::CallRadio(const FVector& T) { if (Radio <= 0 || Busy()) return; Radio--; WS = EWState::Radio; WSt = 0; WSd = 1.8f; Ev = 0; BotTarget = T; }
void ASalSoldier::ToggleMode() { if (!HasGun()) return; FSalWeapon& G = Gun(); if (G.D->Modes == 5) { G.Mode = G.Mode == 4 ? 1 : 4; ASalAudio::UI(this, G.D->Id == "ak" ? "S_ak_selector" : "S_rifle_selector", 0.7f); } }
bool ASalSoldier::Give(const FSalWeapon& N, FSalWeapon* Old) { const int32 S = N.D->Class == EWClass::Pistol ? 2 : !W[0].Valid() ? 0 : !W[1].Valid() ? 1 : Cur < 2 ? Cur : 0; if (Old && W[S].Valid()) *Old = W[S]; W[S] = N; if (Cur == S) { WS = EWState::Raise; WSt = 0; WSd = 0.5f; RefreshGun(); } else if (Cur == 2 || !W[Cur].Valid()) Equip(S); return true; }
float ASalSoldier::Spread() const { if (!HasGun()) return 0; const auto* D = Gun().D; float s = FMath::Lerp(D->SpreadHip, D->SpreadAds, AdsA); const float mv = FMath::Clamp(Speed2D() / 430.f, 0.f, 1.5f); s += FMath::Lerp(1.9f, 0.45f, AdsA) * mv; if (Mv == EMove::Air) s += 4; if (Stance == EStance::Crouch) s *= 0.78f; else if (Stance == EStance::Prone) s *= 0.55f; if (Gun().bLaser) s *= FMath::Lerp(0.72f, 1.f, AdsA); return s + Bloom * FMath::Lerp(1.f, 0.35f, AdsA); }
FTransform ASalSoldier::MuzzleWorld() const { const FSalWMeta& M = FSalArsenal::Meta(Gun().D->Id); const FVector m = M.Muzzle + FVector(Gun().bSupp ? 15 : 0, 0, 0); return FTransform(GunBody->GetComponentQuat(), GunBody->GetComponentTransform().TransformPosition(m)); }
void ASalSoldier::Shoot()
{
	FSalWeapon& G = Gun(); const FSalWeaponDef& D = *G.D; const float Now = GetWorld()->GetTimeSeconds(); if (G.Ammo <= 0) { if (!bTrig) { ASalAudio::At(this, *FString::Printf(TEXT("S_%s_dry"), D.Foley), Eye(), 0.7f, 1, 1200); bTrig = true; NextShot = Now + 0.3f; if (Ammo[(int32)D.Cal] > 0) Reload(); } return; }
	G.Ammo--; NextShot = FMath::Max(NextShot, Now - 0.03f) + 60.f / D.RPM; ShotIdx = Now - LastShot > 0.35f ? 0 : ShotIdx + 1; LastShot = Now; Shots++; ASalCombat* C = ASalCombat::Get(this); ASalFx* Fx = ASalFx::Get(this); const FVector E = Eye(); FVector Dir = AimDir();
	const float Sp = Spread() * 0.0174533f; const FVector Mz = bPlayer && bMuzzleValid ? MuzzleP : Lod < 2 && bMuzzleValid ? MuzzleP : E + Dir * 60 - FVector(0, 0, 8); const int32 nP = FMath::Max(1, D.Pellets); const FVector Vb = Vel * 0.6f;
	if (D.Id == "rpg7") { FSalProj& P = C->Launch(EProj::RPG, E + Dir * 90, Dir * D.V0 + Vb, this, D.Id); P.bOwn = bPlayer; Fx->Backblast(E - Dir * 90, -Dir, 1.f); ASalAudio::At(this, "S_rpg_fire", E, 1.6f, 1, 60000, true, 6); C->Noise(E, 40000, this, true); }
	else if (D.Id == "fim") { FSalProj& P = C->Launch(EProj::Stinger, E + Dir * 90, Dir * D.V0, this, D.Id); P.bOwn = bPlayer; P.Lock = LockT; Fx->Backblast(E - Dir * 90, -Dir, 0.8f); ASalAudio::At(this, "S_missile_fire", E, 1.6f, 1, 60000, true, 6); C->Noise(E, 40000, this, true); }
	else
	{
		for (int32 i = 0; i < nP; i++) { const float a = FMath::FRand() * 2 * PI, r = FMath::Sqrt(FMath::FRand()) * Sp; FVector X, Y; Dir.FindBestAxisVectors(X, Y); const FVector d = (Dir + X * (FMath::Cos(a) * r) + Y * (FMath::Sin(a) * r)).GetSafeNormal(); C->Bullet(E + d * 25, d * D.V0 * (G.bSupp ? 0.96f : 1), D.Dmg, D.Drag, D.Pen, this, D.Id, nP == 1 && (D.Class == EWClass::LMG ? G.Ammo % 4 == 0 : G.Ammo % 6 == 0), bPlayer); C->Ps.Last().Aim = Mz; }
		Fx->Muzzle(Mz, Dir, D.Class == EWClass::Pistol || D.Class == EWClass::SMG ? 0.6f : D.Class == EWClass::Sniper ? 1.6f : D.Class == EWClass::Shotgun ? 1.4f : 1.f, G.bSupp, bPlayer, Vel); if (bPlayer) G.Heat = FMath::Min(1.f, G.Heat + 0.035f);
		if (G.bSupp) ASalAudio::At(this, D.Cal == ECal::C9 ? "S_supp_9mm" : "S_supp_rifle", bPlayer ? E : Mz, bPlayer ? 0.75f : 0.8f, FMath::FRandRange(0.97f, 1.03f), 9000, true, 4); else ASalAudio::Gun(this, D.FireSnd(), D.FarSnd(), Mz, D.Loud, bPlayer, bIndoor, 1.f); C->Noise(E, G.bSupp ? 5500 : 42000 * D.Loud, this, true);
		if (D.Bolt()) { WS = EWState::Bolt; WSt = -0.12f; WSd = 1.05f; Ev = 0; } if (Dist < 1800 && D.Case[0] && !D.Bolt()) { const FSalWMeta& M = FSalArsenal::Meta(D.Id); if (!bPlayer) { const FTransform T = GunBody->GetComponentTransform(); Fx->Casing(D.Case, FTransform(T.GetRotation(), T.TransformPosition(M.Eject)), T.TransformVector(M.EjectDir) * FMath::FRandRange(180.f, 300.f) + Vel, false); } }
	}
	BoltT = 0; const float st = Stance == EStance::Prone ? 0.5f : Stance == EStance::Crouch ? 0.78f : 1.f; const float gr = G.bGrip ? 0.82f : 1.f, sg = G.bSupp ? 0.9f : 1.f; const float ramp = ShotIdx < 1 ? 0.85f : ShotIdx < 6 ? 1.0f : 0.72f; const float hz = D.RecH * (FMath::FRandRange(-1.f, 1.f) + 0.75f * FMath::Sin(ShotIdx * 0.7f + D.Mag)); const FRotator k(D.RecV * ramp * st * gr * sg * FMath::Lerp(1.15f, 0.9f, AdsA), hz * st * gr * sg, 0); if (bPlayer) { Aim += k * 0.62f; Recoil += k * 0.62f; Punch.Pitch += D.RecKick * 0.55f; Punch.Yaw += FMath::FRandRange(-0.3f, 0.3f) * D.RecKick; Punch.Roll += FMath::FRandRange(-0.6f, 0.6f) * D.RecKick; } else Aim += k * 0.35f;
	Kick = FMath::Min(3.f, Kick + D.RecKick); Bloom = FMath::Min(3.2f, Bloom + D.RecV * 0.42f); if (bPlayer && ASalMatch::Get(this)) ASalMatch::Get(this)->OnPlayerShot(D);
	if (!(G.Mode & 4)) bTrig = true;
}
void ASalSoldier::EndAction()
{
	FSalWeapon& G = Gun(); const EWState S = WS; WS = EWState::Ready; WSt = 0; Ev = 0;
	switch (S)
	{
	case EWState::Lower: Cur = NextW >= 0 ? NextW : Cur; NextW = -1; WS = EWState::Raise; WSd = 0.32f + (W[Cur].Valid() ? W[Cur].D->Weight * 0.02f : 0); AdsA = 0; Bloom = 0; RefreshGun(); ASalAudio::At(this, "S_weapon_raise", Eye(), 0.45f, 1, 1200); break;
	case EWState::ShellIn: { int32& A = Ammo[(int32)G.D->Cal]; if (A > 0) { A--; G.Ammo++; } if (A > 0 && G.Ammo < G.D->Mag && !bTrig && !In.bFire) { WS = EWState::ShellIn; WSd = G.D->Reload; } break; }
	default: break;
	}
}
void ASalSoldier::Weapons(float Dt)
{
	const float Now = GetWorld()->GetTimeSeconds(); Bloom = FMath::FInterpTo(Bloom, 0.f, Dt, 5.f); Kick = FMath::FInterpTo(Kick, 0.f, Dt, 13.f); BoltT = FMath::Min(1.f, BoltT + Dt * 11.f); if (!In.bFire) { bTrig = false; Burst = 0; }
	if (bPlayer) { const FRotator b = Recoil * FMath::Min(1.f, Dt * (Now - LastShot > 0.13f ? 7.5f : 1.2f)); Aim -= b * 0.72f; Recoil -= b; Punch = FMath::RInterpTo(Punch, FRotator::ZeroRotator, Dt, 12.f); }
	const bool bFoot = Mv == EMove::Ground || Mv == EMove::Air || Mv == EMove::Vault; const bool bCan = bFoot && HasGun() && SprintA < 0.35f && !(WS != EWState::Ready && WS != EWState::Bolt) && Mv != EMove::Vault; const float At = HasGun() ? Gun().D->AdsTime : 0.2f; AdsA = FMath::Clamp(AdsA + (In.bAim && bCan ? Dt / At : -Dt / (At * 0.8f)), 0.f, 1.f); if (!HasGun()) return; FSalWeapon& G = Gun(); const FSalWeaponDef& D = *G.D; G.Heat = FMath::Max(0.f, G.Heat - Dt * 0.12f);
	if (WS != EWState::Ready)
	{
		WSt += Dt; const float t = WSt / WSd; auto At1 = [&](int32 b, float x, TFunctionRef<void()> F) { if (!(Ev & (1u << b)) && t >= x) { Ev |= 1u << b; F(); } }; auto Fol = [&](const TCHAR* s, float v = 0.8f) { ASalAudio::At(this, *FString::Printf(TEXT("S_%s_%s"), D.Foley, s), GunBody->GetComponentLocation(), v, FMath::FRandRange(0.97f, 1.03f), 1600, false, 3); };
		switch (WS)
		{
		case EWState::Reload: case EWState::ReloadEmpty:
		{
			const bool E = WS == EWState::ReloadEmpty; const float k = E ? 0.8f : 1.f; auto Fill = [&] { int32& A = Ammo[(int32)D.Cal]; const int32 Cap0 = D.Mag + (!E && !D.Launcher() && D.Class != EWClass::LMG ? 1 : 0); const int32 n = FMath::Min(Cap0 - G.Ammo, A); G.Ammo += n; A -= n; };
			if (D.Class == EWClass::Launcher) { At1(0, 0.05f, [&] { ASalAudio::At(this, "S_zipper", Eye(), 0.6f, 1, 1200); }); At1(1, 0.75f, [&] { Fol(TEXT("mag_in")); Fill(); }); }
			else if (D.Class == EWClass::LMG) { At1(0, 0.12f, [&] { Fol(TEXT("cover_open")); }); At1(1, 0.30f, [&] { Fol(TEXT("mag_out")); }); At1(2, 0.61f, [&] { Fol(TEXT("mag_in")); }); At1(3, 0.68f, [&] { Fol(TEXT("belt")); }); At1(4, 0.76f, [&] { Fol(TEXT("cover_close")); Fill(); }); At1(5, 0.87f, [&] { Fol(TEXT("bolt_back")); }); At1(6, 0.92f, [&] { Fol(TEXT("bolt_release")); }); }
			else { At1(0, 0.21f * k, [&] { Fol(TEXT("mag_out")); }); At1(1, 0.62f * k, [&] { Fol(TEXT("mag_in")); Fill(); }); if (E) At1(2, 0.865f, [&] { Fol(TEXT("bolt_release")); }); } break;
		}
		case EWState::ShellIn: At1(0, 0.72f, [&] { ASalAudio::At(this, "S_shotgun_shell_insert", Eye(), 0.8f, 1, 1500); }); if (In.bFire && t > 0.2f && G.Ammo > 0) { WS = EWState::Ready; WSt = 0; } break;
		case EWState::Bolt: At1(0, 0.12f, [&] { Fol(TEXT("bolt_up"), 0.6f); }); At1(1, 0.32f, [&] { Fol(TEXT("bolt_back")); const FSalWMeta& M = FSalArsenal::Meta(D.Id); if (!bPlayer && Dist < 1500) { const FTransform T = GunBody->GetComponentTransform(); ASalFx::Get(this)->Casing(D.Case, FTransform(T.GetRotation(), T.TransformPosition(M.Eject)), T.TransformVector(M.EjectDir) * 180 + Vel, false); } }); At1(2, 0.56f, [&] { Fol(TEXT("bolt_forward")); }); At1(3, 0.78f, [&] { Fol(TEXT("bolt_down"), 0.6f); }); break;
		case EWState::Throw: At1(0, 0.52f, [&] { int32& N = ThrowSel == 0 ? Frag : ThrowSel == 1 ? SmokeN : FlashN; N--; const FVector V = (AimDir() + FVector(0, 0, 0.16f)).GetSafeNormal() * 1750 * ThrowPow + Vel * 0.7f; FSalProj& P = ASalCombat::Get(this)->Launch(ThrowSel == 0 ? EProj::Frag : ThrowSel == 1 ? EProj::Smoke : EProj::Flash, Eye() + AimDir() * 45, V, this, ThrowSel == 0 ? "M67" : ThrowSel == 1 ? "M18S" : "M84"); P.bOwn = bPlayer; ASalAudio::At(this, "S_grenade_throw", Eye(), 0.7f, 1, 1500); if (!bPlayer && Dist < 6000 && FMath::FRand() < 0.6f) ASalAudio::At(this, "S_vo_bark_frag_out", Eye(), 1.f, 1, 6000); }); break;
		case EWState::Heal: At1(0, 0.95f, [&] { Bandages--; Health = FMath::Min(75.f, Health + 30); Bleed = 0; }); break; case EWState::Medkit: At1(0, 0.97f, [&] { Medkits--; Health = 100; Bleed = 0; }); break; case EWState::Plate: At1(0, 0.92f, [&] { Plates--; Armor = FMath::Min(Vest * 50.f, Armor + 50); }); break;
		case EWState::Radio: At1(0, 0.6f, [&] { ASalCombat::Get(this)->Airstrike(BotTarget, this, RadioKind); }); break;
		case EWState::Melee: At1(0, 0.34f, [&] { const FVector E = Eye(); ASalSoldier* Bt = nullptr; float bd = 210; for (ASalSoldier* s : GAll) if (s != this && s->Alive()) { const FVector d = s->GetActorLocation() + FVector(0, 0, 20) - E; if (d.Size() < bd && (d.GetSafeNormal() | AimDir()) > 0.6f) { bd = d.Size(); Bt = s; } } if (Bt) { FSalDamage X; const bool bBack = (Bt->AimDir().GetSafeNormal2D() | AimDir().GetSafeNormal2D()) > 0.5f; X.Dmg = bBack ? 200 : 65; X.By = this; X.With = "Knife"; X.Dir = AimDir(); X.P = E + AimDir() * bd * 0.7f; Bt->Damage(X); ASalFx::Get(this)->Blood(X.P, X.Dir, false); ASalAudio::At(this, "S_knife_hit", X.P, 1, 1, 2000); } else { FHitResult H; if (ASalCombat::Get(this)->Ray(E, E + AimDir() * 130, H, this)) ASalAudio::At(this, "S_knife_hit_hard", H.ImpactPoint, 0.8f, 1, 2000); } }); break;
		default: break;
		}
		if (WS != EWState::Ready && WSt >= WSd) EndAction(); if (WS != EWState::Ready) return;
	}
	if (In.bFire && bCan && !bTrig && Now >= NextShot) { int32 g = 0; while (Now >= NextShot && !bTrig && g++ < 3 && WS == EWState::Ready) Shoot(); } if (G.Ammo == 0 && !In.bFire && Ammo[(int32)D.Cal] > 0 && WS == EWState::Ready && Now - LastShot > 0.35f && bCan) Reload();
}
// ------------------------------------------------------------------ damage
void ASalSoldier::Caps(TArray<FHitCap, TInlineAllocator<16>>& O) const
{
	const bool bPose = bSeen && Dist < 20000 && Body->WasRecentlyRendered(0.3f); if (bPose) { auto S = [&](const TCHAR* N) { return Body->GetBoneLocation(N); }; const FVector Hd = S(TEXT("head")), Nk = S(TEXT("neck_01")), S4 = S(TEXT("spine_04")), Pl = S(TEXT("pelvis")); const FVector up = (Hd - Nk).GetSafeNormal(); O.Add({ Hd + up * 5, Hd + up * 10, 12.5f, 0 }); O.Add({ Pl, S4, 17, 1 }); O.Add({ S4, Nk, 17, 1 }); for (const TCHAR* s : { TEXT("_l"), TEXT("_r") }) { const FVector a = S(*(FString(TEXT("upperarm")) + s)), b = S(*(FString(TEXT("lowerarm")) + s)), c = S(*(FString(TEXT("hand")) + s)), t = S(*(FString(TEXT("thigh")) + s)), k = S(*(FString(TEXT("calf")) + s)), f = S(*(FString(TEXT("foot")) + s)); O.Add({ a, b, 7, 2 }); O.Add({ b, c, 6, 2 }); O.Add({ t, k, 10, 2 }); O.Add({ k, f, 7.5f, 2 }); } return; }
	const FVector F = Feet(), D = FRotator(0, GetActorRotation().Yaw, 0).Vector(); if (ProneA > 0.5f) { O.Add({ F + D * 38 + FVector(0, 0, 28), F + D * 44 + FVector(0, 0, 30), 13, 0 }); O.Add({ F - D * 30 + FVector(0, 0, 18), F + D * 22 + FVector(0, 0, 20), 18, 1 }); O.Add({ F - D * 110 + FVector(0, 0, 12), F - D * 35 + FVector(0, 0, 14), 14, 2 }); return; } const float h = FMath::Lerp(1.f, 0.68f, CrouchA); O.Add({ F + D * 6 + FVector(0, 0, 164 * h), F + D * 6 + FVector(0, 0, 170 * h), 13, 0 }); O.Add({ F + FVector(0, 0, 98 * h), F + FVector(0, 0, 145 * h), 21, 1 }); O.Add({ F + FVector(0, 0, 12), F + FVector(0, 0, 90 * h), 16, 2 });
}
bool ASalSoldier::TraceMe(const FVector& A, const FVector& B, float Gr, FVector& P, uint8& Z, float& T) const
{
	const FVector C = GetActorLocation(); if (FMath::PointDistToSegmentSquared(C, A, B) > FMath::Square(135.f + Gr)) return false; TArray<FHitCap, TInlineAllocator<16>> L; Caps(L); float bt = 2; for (auto& c : L) { FVector p, q; FMath::SegmentDistToSegmentSafe(A, B, c.A, c.B, p, q); if (FVector::DistSquared(p, q) < FMath::Square(c.R + Gr)) { const float t = FVector::Dist(A, p) / FMath::Max(1.0, FVector::Dist(A, B)); if (t < bt - (c.Zone == 0 ? -0.002f : 0.0f)) { bt = t; P = p; Z = c.Zone; } } } T = bt; return bt <= 1;
}
void ASalSoldier::Damage(const FSalDamage& D0)
{
	if (!Alive() || bGod) return; FSalDamage D = D0; ASalMatch* M = ASalMatch::Get(this); if (M && !M->DamageOn()) return; float d = D.Dmg; if (!D.bBlast && !D.bGas && !D.bFall) { d *= D.Zone == 0 ? 2.7f : D.Zone == 1 ? 1.f : 0.72f; if (D.Zone == 0 && Helmet > 0) { d *= 0.62f; Helmet--; ASalAudio::At(this, "S_impact_helmet", D.P, 1, 1, 4000); } } if (D.By.IsValid() && !D.By->bPlayer && D.By.Get() != this) d *= bPlayer ? 0.82f : M && M->PlayT < 150 ? 0.42f : 0.62f;
	if (Armor > 0 && !D.bGas && !D.bFall && D.Zone != 0 && D.Zone != 2) { const float ab = FMath::Min(Armor, d * 0.62f); Armor -= ab; d -= ab; if (Armor <= 0.5f) { Armor = 0; ASalAudio::At(this, bPlayer ? "S_armor_break" : "S_ui_armor_break", D.P, 0.9f, 1, 4000); } }
	Health -= d; Hurt = FMath::Min(1.f, Hurt + d / 45.f); if (!D.bGas) { LastHitDir = -D.Dir; LastHitT = GetWorld()->GetTimeSeconds(); } if (D.By.IsValid() && D.By.Get() != this) { LastBy = D.By; LastWith = D.With; D.By->DmgDone += FMath::Min(d, d + Health); if (!D.bBlast) { D.By->Hits++; if (D.Zone == 0) D.By->HeadHits++; } } const bool bK = Health <= 0; if (D.By.IsValid() && D.By->OnDealt && D.By.Get() != this) D.By->OnDealt(D, d, bK); if (bPlayer && d > 4 && !D.bGas) { ASalAudio::UI(this, "S_player_hurt", 0.8f); Punch += FRotator(FMath::FRandRange(-2.f, 3.f), FMath::FRandRange(-2.f, 2.f), FMath::FRandRange(-4.f, 4.f)); } if (bK) { if (!D.By.IsValid() && LastBy.IsValid() && GetWorld()->GetTimeSeconds() - LastHitT < 12) D.By = LastBy; Die(D); }
	else if (!bPlayer && Dist < 5000 && FMath::FRand() < 0.25f) ASalAudio::At(this, "S_vo_bark_im_hit", Eye(), 1, FMath::Lerp(0.92f, 1.08f, FMath::Frac(Num * 0.37f)), 6000);
}
void ASalSoldier::Die(const FSalDamage& D)
{
	if (!Alive()) return; if (Mv == EMove::Vehicle) Leave(true); CutChute(); if (WindSnd) { WindSnd->Stop(); WindSnd = nullptr; } Health = 0; Mv = EMove::Dead; DeadT = 0; In = FSalInput(); GunBody->SetVisibility(false, true); Cap->SetCollisionEnabled(ECollisionEnabled::NoCollision); ASalAudio::At(this, "S_player_death", Eye(), 1, FMath::Lerp(0.9f, 1.1f, FMath::Frac(Num * 0.37f)), 5000);
	if (Dist < 9000 || bPlayer) { bRag = true; Body->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); Body->SetCollisionObjectType(ECC_PhysicsBody); Body->SetCollisionResponseToAllChannels(ECR_Ignore); Body->SetCollisionResponseToChannel(ECC_WorldStatic, ECR_Block); Body->SetCollisionResponseToChannel(ECC_WorldDynamic, ECR_Block); Body->bEnableUpdateRateOptimizations = false; Body->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; Body->SetAllBodiesSimulatePhysics(true); Body->SetSimulatePhysics(true); Body->SetAllPhysicsLinearVelocity(Vel); Body->AddImpulse(D.Dir * (D.bBlast ? 520.f : 210.f) + FVector(0, 0, D.bBlast ? 260 : 30), D.Zone == 0 ? FName("head") : FName("spine_03"), true); }
	else if (auto* A = Anim()) { A->In.Mode = EPose::Dead; const float f = D.Dir | GetActorForwardVector(); A->In.DeathAnim = f > 0.3f ? FMath::RandHelper(3) : f < -0.3f ? 3 : (D.Dir | GetActorRightVector()) > 0 ? 4 : 5; A->In.DeathT = 0; } if (ASalMatch* M = ASalMatch::Get(this)) M->OnDeath(this, D);
}
void ASalSoldier::Freeze() { if (bRag) { bRag = false; Body->PutAllRigidBodiesToSleep(); Body->SetAllBodiesSimulatePhysics(false); Body->bPauseAnims = true; Body->bNoSkeletonUpdate = true; Body->SetCollisionEnabled(ECollisionEnabled::NoCollision); } }
// ------------------------------------------------------------------ vehicles
void ASalSoldier::Enter(ASalVehicle* V, int32 S) { if (!V || !Alive()) return; CancelAction(); Mv = EMove::Vehicle; Veh = V; Seat = S; AttachToComponent(V->Phys, FAttachmentTransformRules::KeepWorldTransform); Vel = FVector::ZeroVector; SetStance(EStance::Stand); HH = 90; AdsA = SprintA = 0; Aim = FRotator(0, V->GetActorRotation().Yaw, 0); SetActorEnableCollision(false); GunBody->SetVisibility(false, true); }
void ASalSoldier::Leave(bool bF)
{
	ASalVehicle* V = Veh.Get(); if (Mv != EMove::Vehicle) return; DetachFromActor(FDetachmentTransformRules::KeepWorldTransform); Mv = EMove::Ground; Veh = nullptr; const int32 S = Seat; Seat = -1; SetActorEnableCollision(true); SetActorHiddenInGame(false); if (V) { const FVector E = V->ExitPos(S, this); const FVector v = V->Velocity(); V->OnLeft(this, S); const bool bHigh = E.Z - FMath::Max(0.f, ASalGameMode::Get(this)->W->HeightAt(E.X, E.Y)) > 1800; Teleport(E, Aim.Yaw); if (bHigh) Jump(E, v); else { Vel = v * 0.6f; Mv = EMove::Air; } } RefreshGun(); GunBody->SetVisibility(HasGun(), true); if (HasGun()) { WS = EWState::Raise; WSt = 0; WSd = 0.5f; }
}
// ------------------------------------------------------------------ frame
void ASalSoldier::Pose(float Dt)
{
	USalAnim* A = Anim(); if (!A) return; FSalAnimIn& I = A->In; const FRotator Ry(0, GetActorRotation().Yaw, 0); const FVector L = Ry.UnrotateVector(Vel); I.Fwd = L.X; I.Right = L.Y; I.Crouch = CrouchA; I.Prone = ProneA; I.Sprint = SprintA; I.Lean = Lean; I.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Aim.Pitch), -75.0, 75.0); I.Kick = Kick; I.Ads = AdsA; I.Low = FMath::Clamp(SprintA + (Mv == EMove::Vault ? 1.f : 0.f), 0.f, 1.f); I.bHandTargets = false;
	I.Mode = Mv == EMove::Freefall ? EPose::Freefall : Mv == EMove::Chute ? EPose::Chute : Mv == EMove::Swim ? EPose::Swim : Mv == EMove::Air || Mv == EMove::Vault ? EPose::Air : Mv == EMove::Vehicle ? EPose::Seat : Mv == EMove::Plane ? EPose::PlaneStand : EPose::Ground; I.bGun = HasGun() && (Mv == EMove::Ground || Mv == EMove::Air || Mv == EMove::Vault || Mv == EMove::Plane); if (I.bGun) { const FSalWMeta& M = FSalArsenal::Meta(Gun().D->Id); I.Stock = M.Stock; I.Left = M.Left; I.LeftN = M.LeftN; I.LeftF = M.LeftF; I.RightP = M.Right; I.bPistol = Gun().D->Class == EWClass::Pistol; I.bLauncher = Gun().D->Launcher(); SalHandsAt(Gun(), WS, WSd > 0 ? FMath::Clamp(WSt / WSd, 0.f, 1.f) : 0, Hands); if (WS == EWState::Ready) Hands.Bolt = BoltT < 1 ? FMath::Sin(BoltT * PI) : 0; I.H = Hands; if (Mv == EMove::Plane) I.Low = 1; }
	if (Mv == EMove::Vehicle && Veh.IsValid()) Veh->SeatPose(this, Seat, I);
	const bool bV = I.bGun && A->Out.bValid; if (bV) { GunBody->SetRelativeTransform(A->Out.Gun); MuzzleP = bPlayer ? MuzzleP : MuzzleWorld().GetLocation(); if (!bPlayer) bMuzzleValid = Body->WasRecentlyRendered(0.2f); GunMag->SetRelativeLocation(Hands.Mag); if (!Gun().D->Tube()) GunMag->SetVisibility(Hands.bMag && (!Gun().D->Launcher() || Gun().Ammo > 0 || WS == EWState::ReloadEmpty)); } else if (!bPlayer) bMuzzleValid = false; if (Mv != EMove::Dead) GunBody->SetVisibility(bV && !Body->bOwnerNoSee, true);
}
void ASalSoldier::Tick(float Dt)
{
	Super::Tick(Dt); if (Mv == EMove::Dead) { DeadT += Dt; if (auto* A = Anim()) A->In.DeathT += Dt; if (bRag && DeadT > 7) Freeze(); return; } AliveT += Dt; Hurt = FMath::Max(0.f, Hurt - Dt * 0.9f); Suppress = FMath::Max(0.f, Suppress - Dt * 0.55f); Flash = FMath::Max(0.f, Flash - Dt * 0.34f);
	Move(Dt); const FVector F = Feet(); Smooth.X = F.X; Smooth.Y = F.Y; const float dz = F.Z - Smooth.Z; Smooth.Z = Mv == EMove::Ground && FMath::Abs(dz) < 70 ? FMath::FInterpTo(Smooth.Z, F.Z, Dt, 14.f) : F.Z;
	if (OnFoot() || Mv == EMove::Plane) { const float ty = Aim.Yaw; if (Mv != EMove::Plane) SetActorRotation(FRotator(0, ty, 0)); Body->SetRelativeLocation(FVector(0, 0, -HH + (Smooth.Z - F.Z))); } Weapons(Dt); Steps(Dt); Pose(Dt); if (bPlayer || ((GetUniqueID() + GFrameCounter) & 15) == 0) bIndoor = ASalBuildings::Get(this)->Inside(GetActorLocation()) != nullptr;
	const bool bM = bMaskOn && bMask, bN = bNvgOn && bNvg; if (MaskM->IsVisible() != bM) MaskM->SetVisibility(bM); if (NvgM->IsVisible() != (bNvg && !bM)) NvgM->SetVisibility(bNvg && !bM); if (bNvg && NvgPose != (int32)bN) { NvgPose = bN; if (auto O = USalAssets::Obj(USalAssets::Obj(USalAssets::Get().Meta(TEXT("soldier")), TEXT("attachments")), bN ? TEXT("SM_sol_NVG") : TEXT("SM_sol_NVG_up"))) { const FVector R = USalAssets::Vec(O, TEXT("rel_rotation_pitch_yaw_roll")); NvgM->SetRelativeLocationAndRotation(USalAssets::Vec(O, TEXT("rel_location_cm")), FRotator(R.X, R.Y, R.Z)); } }
}
