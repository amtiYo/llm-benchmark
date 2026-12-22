#include "SalFx.h"
#include "Salient.h"
#include "SalAssets.h"
#include "SalGameMode.h"
#include "SalSky.h"
#include "SalNoise.h"
#include "Components/PointLightComponent.h"
#include "Components/DecalComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "DynamicMeshBuilder.h"
#include "PrimitiveSceneProxy.h"
#include "SceneManagement.h"
#include "SceneView.h"
#include "Materials/Material.h"
#include "Materials/MaterialRenderProxy.h"
#include "PrimitiveUniformShaderParametersBuilder.h"
#include "Algo/Sort.h"

static float Rn(float a, float b) { return FMath::FRandRange(a, b); }
static FVector RDir(const FVector& N, float Cone) { return FMath::VRandCone(N, FMath::DegreesToRadians(Cone)); }

class FSalFxProxy final : public FPrimitiveSceneProxy
{
public:
	TArray<FFxVert> Pt; FMaterialRenderProxy* MP[2]; FMaterialRelevance Rel;
	FSalFxProxy(USalFxComponent* C) : FPrimitiveSceneProxy(C) { for (int32 i = 0; i < 2; i++) { MP[i] = C->Mats[i]->GetRenderProxy(); Rel |= C->Mats[i]->GetRelevance_Concurrent(GetScene().GetShaderPlatform()); } bVerifyUsedMaterials = false; }
	virtual SIZE_T GetTypeHash() const override { static size_t U; return reinterpret_cast<size_t>(&U); } virtual uint32 GetMemoryFootprint() const override { return sizeof(*this); } virtual bool CanBeOccluded() const override { return false; }
	virtual FPrimitiveViewRelevance GetViewRelevance(const FSceneView* V) const override { FPrimitiveViewRelevance R; R.bDrawRelevance = IsShown(V); R.bDynamicRelevance = true; R.bRenderInMainPass = true; R.bShadowRelevance = false; Rel.SetPrimitiveViewRelevance(R); return R; }
	virtual void GetDynamicMeshElements(const TArray<const FSceneView*>& Views, const FSceneViewFamily&, uint32 Vis, FMeshElementCollector& Col) const override
	{
		for (int32 vi = 0; vi < Views.Num(); vi++) if (Vis & (1 << vi))
		{
			const FSceneView* V = Views[vi]; const FVector3f Eye(V->ViewLocation), Rt(V->GetViewRight()), Up(V->GetViewUp()), Fw(V->GetViewDirection());
			for (int32 Ly = 0; Ly < 2; Ly++)
			{
				TArray<TPair<float, int32>> Ord; Ord.Reserve(Pt.Num()); for (int32 i = 0; i < Pt.Num(); i++) if ((Pt[i].Add != 255) == (Ly == 1)) { const float d = FVector3f::DotProduct(Pt[i].P - Eye, Fw); if (d < -Pt[i].Size) continue; Ord.Add({ -(d - (Pt[i].Emis > 0.004f ? FMath::Min(Pt[i].Size * 0.8f, d * 0.4f) : 0.f)), i }); } if (!Ord.Num()) continue; if (Ly == 0) Ord.Sort([](const TPair<float, int32>& a, const TPair<float, int32>& b) { return a.Key < b.Key; });
				FDynamicMeshBuilder B(V->GetFeatureLevel(), 4); B.ReserveVertices(Ord.Num() * 4); B.ReserveTriangles(Ord.Num() * 2);
				for (auto& O : Ord)
				{
					const FFxVert& p = Pt[O.Value]; FVector3f X, Y; const FVector3f To = (Eye - p.P).GetSafeNormal();
					if (p.Stretch > 0) { X = p.V.GetSafeNormal(); Y = FVector3f::CrossProduct(X, To).GetSafeNormal(); } else { FVector3f r = FVector3f::CrossProduct(FVector3f(0, 0, 1), -To).GetSafeNormal(); if (r.IsNearlyZero()) r = Rt; r = (r + Rt * 0.001f).GetSafeNormal(); const FVector3f u = FVector3f::CrossProduct(-To, r); float s, c; FMath::SinCos(&s, &c, p.Rot); X = r * c + u * s; Y = u * c - r * s; }
					const FVector3f hx = X * (p.Stretch > 0 ? p.Stretch : p.Size), hy = Y * p.Size;  
					for (int32 k = 0; k < 4; k++) { const float sx = (k == 1 || k == 2) ? 1.f : -1.f, sy = k >= 2 ? 1.f : -1.f; FDynamicMeshVertex v; v.Position = p.P + hx * sx + hy * sy; v.TextureCoordinate[0] = FVector2f(sx * 0.5f + 0.5f, 0.5f - sy * 0.5f); v.TextureCoordinate[1] = FVector2f(p.Frame, Ly ? p.Add : p.Slice); v.TextureCoordinate[2] = FVector2f(p.Alpha, p.Emis); v.TextureCoordinate[3] = FVector2f(p.Shade, p.Size); v.TangentX = FPackedNormal(X); v.TangentZ = FPackedNormal(To); v.TangentZ.Vector.W = FVector3f::DotProduct(FVector3f::CrossProduct(To, X), Y) < 0 ? -127 : 127; v.Color = p.C; const int32 idx = B.AddVertex(v); if (k == 3) { B.AddTriangle(idx - 3, idx - 2, idx - 1); B.AddTriangle(idx - 3, idx - 1, idx); } }
				}
				FMeshBatch* Dummy = nullptr; (void)Dummy; B.GetMesh(FMatrix::Identity, MP[Ly], SDPG_World, true, false, vi, Col);
			}
		}
	}
};
USalFxComponent::USalFxComponent() { SetCollisionEnabled(ECollisionEnabled::NoCollision); CastShadow = false; bAffectDynamicIndirectLighting = false; bAffectDistanceFieldLighting = false; Mobility = EComponentMobility::Movable; bUseAsOccluder = false; SetGenerateOverlapEvents(false); }
FPrimitiveSceneProxy* USalFxComponent::CreateSceneProxy() { for (auto& M : Mats) if (!M) return nullptr; return new FSalFxProxy(this); }
void USalFxComponent::SendRenderDynamicData_Concurrent() { Super::SendRenderDynamicData_Concurrent(); if (!SceneProxy) return; FSalFxProxy* P = (FSalFxProxy*)SceneProxy; ENQUEUE_RENDER_COMMAND(SalFx)([P, D = MoveTemp(Out)](FRHICommandListImmediate&) mutable { P->Pt = MoveTemp(D); }); Out.Reset(); }

ASalFx::ASalFx() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PostUpdateWork; Comp = CreateDefaultSubobject<USalFxComponent>("Fx"); RootComponent = Comp; }
ASalFx* ASalFx::Get(const UObject* C) { static TWeakObjectPtr<ASalFx> P; if (P.IsValid() && P->GetWorld() == C->GetWorld()) return P.Get(); { TActorIterator<ASalFx> I(C->GetWorld()); if (I) { P = *I; return *I; } } FActorSpawnParameters S; P = C->GetWorld()->SpawnActor<ASalFx>(S); return P.Get(); }
void ASalFx::BeginPlay()
{
	Super::BeginPlay(); auto& A = USalAssets::Get(); Comp->Mats[0] = A.Mat(TEXT("M_fx_smoke")); Comp->Mats[1] = A.Mat(TEXT("M_fx_add")); for (auto& M : Comp->Mats) if (!M) M = UMaterial::GetDefaultMaterial(MD_Surface); Comp->MarkRenderStateDirty();
	for (int32 i = 0; i < 8; i++) { UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(RootComponent); L->SetCastShadows(false); L->SetVisibility(false); L->SetUsingAbsoluteLocation(true); L->bUseInverseSquaredFalloff = true; L->SetSourceRadius(6); L->SetVolumetricScatteringIntensity(0); L->SetSpecularScale(0.4f); L->RegisterComponent(); LtPool.Add(L); } for (int32 i = 0; i < 3; i++) { UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetMobility(EComponentMobility::Movable); L->SetupAttachment(RootComponent); L->SetCastShadows(false); L->SetVisibility(false); L->SetUsingAbsoluteLocation(true); L->SetIntensityUnits(ELightUnits::Candelas); L->SetLightColor(FLinearColor(1, 0.42f, 0.14f)); L->SetAttenuationRadius(2600); L->SetSourceRadius(40); L->SetVolumetricScatteringIntensity(0); L->SetSpecularScale(0.3f); L->RegisterComponent(); FireL.Add(L); }
	for (const TCHAR* N : { TEXT("MI_dec_bullet_concrete"), TEXT("MI_dec_bullet_metal"), TEXT("MI_dec_bullet_wood"), TEXT("MI_dec_bullet_glass"), TEXT("MI_dec_bullet_dirt"), TEXT("MI_dec_scorch"), TEXT("MI_dec_blood"), TEXT("MI_dec_crack") }) DecM.Add(A.Mat(N));
	for (int32 i = 0; i < 140; i++) { UDecalComponent* D = NewObject<UDecalComponent>(this); D->SetupAttachment(RootComponent); D->SetUsingAbsoluteLocation(true); D->SetUsingAbsoluteRotation(true); D->SetVisibility(false); D->FadeScreenSize = 0.004f; D->RegisterComponent(); Dec.Add(D); }
	CaseN = { TEXT("SM_case_556"), TEXT("SM_case_762"), TEXT("SM_case_338"), TEXT("SM_case_9"), TEXT("SM_case_12ga"), TEXT("SM_link_556") };
	for (FName N : CaseN) { UInstancedStaticMeshComponent* I = NewObject<UInstancedStaticMeshComponent>(this); I->SetupAttachment(RootComponent); I->SetStaticMesh(A.Mesh(N)); I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(false); I->SetCullDistances(0, 3000); I->RegisterComponent(); CaseI.Add(I); }
	for (int32 i = 0; i < 70; i++) { UStaticMeshComponent* D = NewObject<UStaticMeshComponent>(this); D->SetupAttachment(RootComponent); D->SetMobility(EComponentMobility::Movable); D->SetUsingAbsoluteLocation(true); D->SetUsingAbsoluteRotation(true); D->SetUsingAbsoluteScale(true); D->SetCollisionEnabled(ECollisionEnabled::NoCollision); D->SetVisibility(false); D->SetGenerateOverlapEvents(false); D->SetCanEverAffectNavigation(false); D->RegisterComponent(); Deb.Add(D); DebT.Add(0); }
}
float ASalFx::SunVis(const FVector& P) const
{
	ASalGameMode* G = ASalGameMode::Get(this); if (!G || !G->Sky) return 1; FHitResult H; FCollisionQueryParams Q(NAME_None, false, this); return GetWorld()->LineTraceTestByChannel(P + FVector(0, 0, 60), P + G->Sky->SunDir() * 6000 + FVector(0, 0, 60), ECC_Visibility, Q) ? 0.12f : 1.f;
}
FFxP& ASalFx::Add(const FVector& P, EFxSlice S, float S0, float S1, float L, float Al)
{
	static FFxP Trash; if (Ps.Num() > 3600) return Trash; FFxP& p = Ps.AddDefaulted_GetRef(); p.P = FVector3f(P); p.V = FVector3f::ZeroVector; p.Age = 0; p.Life = L; p.S0 = S0; p.S1 = S1; p.Rot = Rn(-0.35f, 0.35f); p.RotV = 0; p.Drag = 1; p.Grav = 0; p.Alpha = Al; p.Emis = 0; p.Shade = 1; p.Stretch = 0; p.Frame0 = 0; p.Fps = 64.f / L; p.C = FColor::White; p.Slice = (uint8)S; p.Add = 255; p.Fade = 0; p.bLoop = false; p.bGround = false; return p;
}
FFxP& ASalFx::AddE(const FVector& P, EFxAdd A, float S0, float S1, float L, float E) { FFxP& p = Add(P, EFxSlice::ExplBig, S0, S1, L, 1); p.Add = (uint8)A; p.Emis = E * (A == EFxAdd::Muzzle ? DarkK : A == EFxAdd::Glow ? DarkK * DarkK : 1.f); p.Rot = Rn(-PI, PI); return p; }

void ASalFx::Tick(float Dt)
{
	Super::Tick(Dt); Dt = FMath::Min(Dt, 0.05f); if (auto* Gm = ASalGameMode::Get(this)) if (Gm->W) DarkK = Gm->W->Weather == ESalWeather::Night ? 0.17f : Gm->W->Weather == ESalWeather::Rain || Gm->W->Weather == ESalWeather::Overcast ? 0.7f : 1.f; APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (PC) { FRotator Ro; PC->GetPlayerViewPoint(Eye, Ro); }
	for (int32 i = Es.Num() - 1; i >= 0; i--) { FFxEmitter& E = Es[i]; E.Life -= Dt; if (E.Attach.IsValid()) E.P = E.Attach->GetComponentTransform().TransformPosition(E.Off); if (E.Life <= 0) { Es.RemoveAtSwap(i); continue; } RunEmitter(E, Dt); }
	ASalGameMode* G = ASalGameMode::Get(this); USalTerrainComponent* T = G && G->Island ? G->Island->Terrain : nullptr; const FVector3f Wd(WindV);
	Comp->Out.Reset(Ps.Num() + Trs.Num());
	for (int32 i = Ps.Num() - 1; i >= 0; i--)
	{
		FFxP& p = Ps[i]; p.Age += Dt; if (p.Age < 0) continue; if (p.Age >= p.Life) { Ps.RemoveAtSwap(i, EAllowShrinking::No); continue; }
		p.V *= FMath::Exp(-p.Drag * Dt); if (p.Add == 255 && p.Drag < 6) p.V += (Wd - p.V) * FMath::Min(1.f, 0.22f * Dt); p.V.Z -= p.Grav * Dt; p.P += p.V * Dt; p.Rot += p.RotV * Dt; const float t = p.Age / p.Life;
		if (p.bGround && T && p.V.Z < 0) { const float h = T->HeightAt(FVector(p.P)); if (p.P.Z < h + 2) { p.P.Z = h + 2; p.V = p.V * 0.35f; p.V.Z = FMath::Abs(p.V.Z) * 0.5f; } }
		float a = p.Alpha; switch (p.Fade) { case 0: a *= FMath::Min(1.f, (1 - t) * 4.f); break; case 1: a *= FMath::Min(1.f, t * 6.f) * FMath::Min(1.f, (1 - t) * 1.6f); break; case 2: a *= (1 - t) * (1 - t); break; case 3: a *= FMath::Min(1.f, t * 8.f) * (1 - t); break; }
		FFxVert& v = Comp->Out.AddDefaulted_GetRef(); v.P = p.P; v.V = p.V; v.Size = FMath::Lerp(p.S0, p.S1, p.Add == 255 ? FMath::Sqrt(t) : t); v.Rot = p.Rot; v.Alpha = a; v.Emis = (p.Emis * (p.Add != 255 ? a / FMath::Max(p.Alpha, 0.01f) : 1.f)) * (p.Add == 255 ? FMath::Min(1.f, DarkK * DarkK * (DarkK < 0.3f ? 0.42f : 1.5f)) : p.Add == (uint8)EFxAdd::Fire ? (DarkK < 0.3f ? 0.085f : 0.9f) : 1.f); v.Shade = p.Shade; v.Stretch = p.Stretch > 0 ? FMath::Clamp(p.V.Size() * p.Stretch, p.S0, 400.f) : 0; v.Frame = p.Frame0 + p.Age * p.Fps; v.Frame = p.bLoop || p.Add == (uint8)EFxAdd::Fire ? FMath::Fmod(v.Frame, 63.f) : FMath::Min(v.Frame, 62.9f); v.C = p.C; v.Slice = p.Slice; v.Add = p.Add;
	}
	for (int32 i = Trs.Num() - 1; i >= 0; i--) { FTr& r = Trs[i]; const FVector C = (r.A + r.B) * 0.5; FFxVert& v = Comp->Out.AddDefaulted_GetRef(); v.P = FVector3f(C); v.V = FVector3f((r.B - r.A).GetSafeNormal()); v.Stretch = (r.B - r.A).Size() * 0.5f; const float D = FVector::Dist(C, Eye); v.Size = FMath::Max(r.W, D * 0.00055f); v.Rot = 0; v.Alpha = 1; v.Emis = r.E * r.W / v.Size; v.Shade = 1; v.Frame = 0; v.C = r.C.ToFColor(true); v.Slice = 0; v.Add = (uint8)EFxAdd::Spark; if ((r.Age += Dt) > 0.001f) Trs.RemoveAtSwap(i, EAllowShrinking::No); }
	Comp->MarkRenderDynamicDataDirty();
	// burning wrecks light their surroundings after dark
	{
		TArray<TPair<float, const FFxEmitter*>> Fi; if (DarkK < 0.3f) for (const FFxEmitter& E : Es) if (E.Kind == EM_Fire || E.Kind == EM_FireSmall) { const float Ds = FVector::DistSquared(E.P, Eye); if (Ds < FMath::Square(22000)) Fi.Add({ Ds, &E }); } if (Fi.Num() > FireL.Num()) Fi.Sort([](const auto& x, const auto& y) { return x.Key < y.Key; }); const float Now = GetWorld()->GetTimeSeconds();
		for (int32 i = 0; i < FireL.Num(); i++) { UPointLightComponent* L = FireL[i]; const bool bOn = i < Fi.Num(); if (L->IsVisible() != bOn) L->SetVisibility(bOn); if (!bOn) continue; const FFxEmitter& Em = *Fi[i].Value; const float Sm = Em.Kind == EM_Fire ? 1.f : 0.25f, n = FMath::PerlinNoise1D(Now * 7.3f + Em.Id * 13.7f), n2 = FMath::PerlinNoise1D(Now * 2.9f + Em.Id * 5.1f); L->SetWorldLocation(Em.P + FVector(n * 25, n2 * 25, 170 * Em.Scale)); L->SetIntensity(26.f * Sm * Em.Scale * FMath::Min(1.f, Em.Life * 0.2f) * (1 + 0.45f * n + 0.25f * n2)); }
	}
	for (int32 i = Lts.Num() - 1; i >= 0; i--) { FLt& L = Lts[i]; L.T += Dt; if (L.T >= L.Life) { L.L->SetVisibility(false); Lts.RemoveAtSwap(i); } else L.L->SetIntensity(L.I * FMath::Square(1 - L.T / L.Life)); }
	TickCasings(Dt); for (int32 i = 0; i < Deb.Num(); i++) if (DebT[i] > 0 && (DebT[i] -= Dt) < 0.6f) { if (DebT[i] <= 0) { Deb[i]->SetSimulatePhysics(false); Deb[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision); Deb[i]->SetVisibility(false); } else if (Deb[i]->IsSimulatingPhysics()) Deb[i]->SetSimulatePhysics(false); else Deb[i]->AddWorldOffset(FVector(0, 0, -40 * Dt)); }
}

void ASalFx::Light(const FVector& P, const FLinearColor& C, float I, float Ra, float L)
{
	if (FVector::DistSquared(P, Eye) > FMath::Square(Ra * 6 + 9000)) return; UPointLightComponent* B = nullptr; for (auto& l : LtPool) if (!l->IsVisible()) { B = l; break; } if (!B) { if (!Lts.Num()) return; B = Lts[0].L; Lts.RemoveAt(0); }
	B->SetWorldLocation(P); B->SetLightColor(C); B->SetIntensityUnits(ELightUnits::Candelas); if (I > 200) I *= 0.4f + 0.6f * DarkK; B->SetIntensity(I); B->SetAttenuationRadius(Ra); B->SetVisibility(true); Lts.Add({ B, 0, L, I });
}
void ASalFx::Explosion(const FVector& P, float S, ESalSurface Su, bool bAir)
{
	const float Sh = FMath::Max(0.35f, SunVis(P)); const bool bWat = Su == ESalSurface::Water;
	if (bWat) { Splash(P, 3.2f * S); Splash(P + FVector(0, 0, 100), 2.2f * S); Light(P + FVector(0, 0, 150), FLinearColor(1, 0.6f, 0.3f), 900 * S, 4500 * S, 0.12f); return; }
	auto Tint = [](float r, float g, float b) { return FLinearColor(r, g, b).ToFColor(true); }; const FLinearColor Dc = Su == ESalSurface::Sand ? FLinearColor(0.50f, 0.40f, 0.27f) : Su == ESalSurface::Concrete || Su == ESalSurface::Asphalt || Su == ESalSurface::Rock ? FLinearColor(0.34f, 0.32f, 0.29f) : FLinearColor(0.17f, 0.125f, 0.08f);
	{ FFxP& p = Add(P + FVector(0, 0, bAir ? 0 : 330 * S), bAir ? EFxSlice::ExplAir : EFxSlice::ExplBig, 390 * S, 760 * S, 3.0f + 0.6f * S, 1); p.Emis = 0.95f; p.C = Tint(0.13f, 0.115f, 0.10f); p.Shade = Sh; p.V = FVector3f(0, 0, 190 * S); p.Drag = 0.8f; p.Fade = 0; p.Rot = Rn(-0.15f, 0.15f); }
	// secondary fire balls thrown outwards, each rolls over into soot
	for (int32 i = 0; i < 5; i++) { const float a = i * 1.257f + Rn(0, 0.9f); const FVector D = FVector(FMath::Cos(a), FMath::Sin(a), bAir ? Rn(-0.8f, 0.8f) : Rn(0.25f, 1.1f)).GetSafeNormal(); FFxP& p = Add(P + D * 130 * S + FVector(0, 0, 70 * S), EFxSlice::ExplAir, Rn(60, 110) * S, Rn(170, 420) * S, Rn(0.9f, 2.1f), 0.95f); p.Emis = Rn(0.3f, 0.8f); p.C = Tint(0.11f, 0.10f, 0.09f); p.Shade = Sh; p.V = FVector3f(D * Rn(450, 1100) * S); p.Drag = 2.7f; p.Rot = Rn(-3, 3); p.Frame0 = Rn(13, 23); p.Fps = 40.f / p.Life; p.Age = -Rn(0, 0.12f); }
	if (!bAir)
	{
		{ FFxP& p = Add(P + FVector(0, 0, 360 * S), EFxSlice::ExplDirt, 420 * S, 700 * S, 3.0f, 1); p.C = Dc.ToFColor(true); p.Shade = Sh; p.V = FVector3f(0, 0, 90 * S); p.Rot = 0; } // crown of soil
		for (int32 i = 0; i < 9; i++) { const float a = i * 0.7f + Rn(0, 0.5f); const FVector D(FMath::Cos(a), FMath::Sin(a), 0.10f); FFxP& p = Add(P + D * 90 * S + FVector(0, 0, 60 * S), EFxSlice::Puff, 100 * S, 470 * S, Rn(2.4f, 4.5f), 0.75f); p.V = FVector3f(D * Rn(800, 1500) * S); p.Drag = 2.5f; p.C = Dc.ToFColor(true); p.Shade = Sh; p.Fade = 3; p.Rot = Rn(-3, 3); }
		for (int32 i = 0; i < 4; i++) { const float a = i * 1.57f + Rn(0, 1); const FVector D(FMath::Cos(a), FMath::Sin(a), 0); FFxP& p = Add(P + D * 260 * S + FVector(0, 0, 120 * S), EFxSlice::SmokeLoop, 200 * S, Rn(620, 880) * S, Rn(7, 12), 0.42f); p.C = (Dc * 1.1f).ToFColor(true); p.V = FVector3f(D * Rn(130, 260) * S + FVector(0, 0, 20)); p.Drag = 0.7f; p.Shade = Sh; p.Fade = 1; p.bLoop = true; p.Fps = 11; p.Frame0 = Rn(0, 60); p.Rot = Rn(-3, 3); p.Age = -Rn(0.1f, 0.4f); } // ground haze that hangs around
		// streamers: soil clods dragging arcs of dust
		const int32 Ns = FVector::DistSquared(P, Eye) < FMath::Square(40000) ? 5 : 0; for (int32 i = 0; i < Ns; i++) { const FVector V = RDir(FVector::UpVector, 52) * Rn(1300, 2300) * FMath::Sqrt(S); const float T1 = Rn(0.8f, 1.35f); for (int32 k = 0; k < 11; k++) { const float t = 0.05f + T1 * k / 11.f; FFxP& p = Add(P + V * t * (1 - 0.18f * t) - FVector(0, 0, 490 * t * t), EFxSlice::Puff, (34 - k * 1.8f) * S, (105 - k * 6) * S, Rn(1.0f, 1.9f), 0.62f); p.V = FVector3f(V * 0.05f); p.C = (Dc * 0.9f).ToFColor(true); p.Shade = Sh; p.Fade = 3; p.Rot = Rn(-3, 3); p.Age = -t; } }
	}
	// the black column: rises, leans with the wind, stays for a while
	for (int32 i = 0; i < 9; i++) { const float h = i / 8.f; FFxP& p = Add(P + FVector(Rn(-130, 130), Rn(-130, 130), 180 + 520 * h) * S, EFxSlice::SmokeLoop, (210 + 60 * h) * S, Rn(650, 980) * S, Rn(8, 14), 0.80f); const float c = Rn(0.028f, 0.075f); p.C = Tint(c * 1.08f, c, c * 0.93f); p.V = FVector3f(FVector(Rn(-45, 45), Rn(-45, 45), Rn(110, 210) + 230 * h) * S); p.Drag = 0.30f; p.Shade = Sh; p.Fade = 1; p.bLoop = true; p.Fps = 13; p.Frame0 = Rn(0, 60); p.Rot = Rn(-3, 3); p.RotV = Rn(-0.14f, 0.14f); p.Age = -0.25f - 0.5f * h; }
	Sparks(P + FVector(0, 0, 40), FVector::UpVector, 40 * S, 3000 * S, 2.6f * S); Ember(P, 22 * S, 300 * S); { FFxP& g = AddE(P + FVector(0, 0, 120 * S), EFxAdd::Glow, 1000 * S, 1500 * S, 0.16f, 6); g.C = FColor(255, 170, 90); } Light(P + FVector(0, 0, 220), FLinearColor(1, 0.55f, 0.25f), 1500 * S * FMath::Sqrt(S), 6500 * S, 0.40f); if (DarkK < 0.3f) Light(P + FVector(0, 0, 420 * S), FLinearColor(1, 0.42f, 0.14f), 260 * S * FMath::Sqrt(S), 6000 * S, 2.2f);
	if (!bAir) DebrisAt(P, Su, FMath::Min(14, int32(9 * S)), 950 * S, FVector(0, 0, 550));
}
void ASalFx::Grenade(const FVector& P, ESalSurface Su)
{
	if (Su == ESalSurface::Water) { Splash(P, 1.6f); return; } const float Sh = FMath::Max(0.3f, SunVis(P)); { FFxP& p = Add(P + FVector(0, 0, 90), EFxSlice::ExplBig, 110, 270, 1.5f, 1); p.Emis = 0.6f; p.C = FLinearColor(0.20f, 0.18f, 0.155f).ToFColor(true); p.Shade = Sh; p.V = FVector3f(0, 0, 120); } const FLinearColor Dc = Su == ESalSurface::Concrete || Su == ESalSurface::Asphalt ? FLinearColor(0.45f, 0.43f, 0.40f) : FLinearColor(0.24f, 0.18f, 0.12f);
	{ FFxP& p = Add(P + FVector(0, 0, 150), EFxSlice::ExplDirt, 180, 300, 1.7f, 0.9f); p.C = Dc.ToFColor(true); p.Shade = Sh; p.Rot = 0; } for (int32 i = 0; i < 6; i++) { const FVector D = RDir(FVector::UpVector, 88); FFxP& p = Add(P + D * 40, EFxSlice::Puff, 50, 260, Rn(1.6f, 3.2f), 0.6f); p.V = FVector3f(D * Rn(300, 900)); p.Drag = 3.4f; p.C = (Dc * 1.4f).ToFColor(true); p.Shade = Sh; p.Fade = 3; }
	for (int32 i = 0; i < 3; i++) { FFxP& p = Add(P + FVector(Rn(-60, 60), Rn(-60, 60), 90), EFxSlice::SmokeLoop, 90, Rn(300, 420), Rn(4, 7), 0.45f); p.C = (Dc * 0.8f).ToFColor(true); p.V = FVector3f(Rn(-50, 50), Rn(-50, 50), Rn(50, 120)); p.Drag = 0.6f; p.Shade = Sh; p.Fade = 1; p.bLoop = true; p.Fps = 12; p.Frame0 = Rn(0, 60); p.Rot = Rn(-3, 3); p.Age = -0.15f; }
	Sparks(P, FVector::UpVector, 34, 3000, 1.6f); Light(P + FVector(0, 0, 80), FLinearColor(1, 0.65f, 0.35f), 1500, 3000, 0.12f); DebrisAt(P, Su, 3, 500, FVector(0, 0, 300));
}
void ASalFx::Sparks(const FVector& P, const FVector& N, int32 Num, float Sp, float Sz) { for (int32 i = 0; i < Num; i++) { FFxP& p = AddE(P, EFxAdd::Spark, Sz, Sz * 0.4f, Rn(0.18f, 0.75f), Rn(20, 60)); p.V = FVector3f(RDir(N, 75) * Sp * Rn(0.25f, 1.f)); p.Stretch = 0.018f; p.Drag = 1.6f; p.Grav = 980; p.C = FColor(255, 176, 92); p.bGround = true; } }
void ASalFx::Ember(const FVector& P, int32 N, float Ra) { for (int32 i = 0; i < N; i++) { FFxP& p = AddE(P + FMath::VRand() * Ra * 0.4f, EFxAdd::Glow, Rn(2, 5), 0.5f, Rn(1.2f, 3.8f), 22); p.V = FVector3f(RDir(FVector::UpVector, 70) * Rn(2, 7) * Ra * 0.5f); p.Drag = 0.9f; p.Grav = 260; p.C = FColor(255, 120, 40); p.bGround = true; } }
void ASalFx::Impact(const FVector& P, const FVector& N, const FVector& Dir, ESalSurface S, float Cal, USceneComponent* On)
{
	const float D = FVector::Dist(P, Eye); if (D > 45000) return; const FVector Rf = FMath::GetReflectionVector(Dir, N), E = (N * 1.2f + Rf * 0.5f).GetSafeNormal(); const float K = FMath::Clamp(Cal, 0.6f, 4.f); const float Sh = D < 6000 ? SunVis(P + N * 10) : 0.8f;
	auto Pf = [&](FLinearColor C, float s, float L, float Al, float Sp) { FFxP& p = Add(P + N * 4, EFxSlice::Puff, s * 0.25f, s, L, Al); p.V = FVector3f(E * Sp); p.Drag = 5; p.C = C.ToFColor(true); p.Shade = Sh; p.Fade = 3; p.Rot = Rn(-3, 3); };
	switch (S)
	{
	case ESalSurface::Water: Splash(P, 0.35f * K); return;
	case ESalSurface::Metal: Sparks(P, E, 6 + 5 * K, 900, 0.7f); Pf(FLinearColor(0.3f, 0.3f, 0.3f), 22 * K, 0.5f, 0.35f, 120); Decal(1, P, N, 5 * K, On); if (D < 4000) Light(P + N * 12, FLinearColor(1, 0.7f, 0.4f), 18 * K, 250, 0.05f); break;
	case ESalSurface::Wood: Pf(FLinearColor(0.46f, 0.36f, 0.24f), 38 * K, 0.7f, 0.5f, 220); Decal(2, P, N, 6 * K, On); break; case ESalSurface::Glass: Pf(FLinearColor(0.8f, 0.85f, 0.88f), 26 * K, 0.5f, 0.4f, 200); Decal(3, P, N, 16 * K, On); break; case ESalSurface::Flesh: Blood(P, Dir, false); break;
	case ESalSurface::Concrete: case ESalSurface::Rock: case ESalSurface::Asphalt: Pf(FLinearColor(0.55f, 0.52f, 0.47f), 70 * K, 1.3f, 0.62f, 380); Pf(FLinearColor(0.50f, 0.47f, 0.43f), 40 * K, 0.6f, 0.75f, 620); if (FMath::FRand() < 0.4f) Sparks(P, E, 3, 600, 0.6f); Decal(0, P, N, 9 * K, On); break;
	case ESalSurface::Sand: Pf(FLinearColor(0.62f, 0.51f, 0.36f), 85 * K, 1.2f, 0.7f, 420); { FFxP& p = Add(P + FVector(0, 0, 26 * K), EFxSlice::ExplDirt, 20 * K, 46 * K, 0.8f, 0.9f); p.C = FColor(196, 168, 126); p.Shade = Sh; p.Rot = 0; } break;
	default: Pf(FLinearColor(0.30f, 0.24f, 0.17f), 66 * K, 1.2f, 0.65f, 380); { FFxP& p = Add(P + FVector(0, 0, 30 * K), EFxSlice::ExplDirt, 24 * K, 54 * K, 0.8f, 0.95f); p.C = FColor(118, 95, 68); p.Shade = Sh; p.Rot = 0; } if (!On) Decal(4, P, N, 10 * K); break;
	}
}
void ASalFx::Blood(const FVector& P, const FVector& Dir, bool bHead) { for (int32 i = 0; i < (bHead ? 4 : 2); i++) { FFxP& p = Add(P, EFxSlice::Puff, 5, bHead ? 42 : 28, Rn(0.35f, 0.7f), 0.75f); p.V = FVector3f((Dir + FMath::VRand() * 0.4f) * Rn(120, 420)); p.Drag = 5; p.Grav = 240; p.C = FColor(74, 6, 5); p.Fade = 2; p.Rot = Rn(-3, 3); } FHitResult H; FCollisionQueryParams Q(NAME_None, false); if (GetWorld()->LineTraceSingleByObjectType(H, P, P + (Dir * 1.2f + FVector(0, 0, -0.8f)) * 260, FCollisionObjectQueryParams(ECC_WorldStatic), Q)) Decal(6, H.ImpactPoint, H.ImpactNormal, Rn(16, 34)); }
void ASalFx::Muzzle(const FVector& P, const FVector& Dir, float S, bool bSupp, bool bFirst, const FVector& Vel)
{
	const float D = FVector::Dist(P, Eye); if (D > 90000) return; if (!bSupp)
	{
		if (!bFirst || FMath::FRand() < 0.85f) { FFxP& p = AddE(P + Dir * 9 * S, EFxAdd::Muzzle, (bFirst ? 9 : 13) * S * Rn(0.75f, 1.25f), (bFirst ? 11 : 16) * S, 0.034f, bFirst ? 4.5f * DarkK : 30); p.Frame0 = 8 + FMath::RandRange(0, 7); p.Fps = 0; p.V = FVector3f(Vel); p.Drag = 0; }
		{ FFxP& p = AddE(P + Dir * 14 * S, EFxAdd::Muzzle, 9 * S, 11 * S, 0.034f, bFirst ? 12 : 30); p.Frame0 = FMath::RandRange(0, 7); p.Fps = 0; p.V = FVector3f(Dir) * 900; p.Stretch = 0.022f * S; p.Drag = 0; }
		if (!bFirst) { FFxP& g = AddE(P, EFxAdd::Glow, 50 * S, 64 * S, 0.045f, 2.6f); g.C = FColor(255, 170, 96); } Light(P + Dir * 14, FLinearColor(1, 0.62f, 0.32f), (bFirst ? 34 : 60 * FMath::Clamp(D / 1200, 0.06f, 1.f)) * S * S, 900 * S, 0.055f); if (FMath::FRand() < 0.5f) Sparks(P, Dir, 2, 1300, 0.35f);
	}
	const float Sh = bFirst ? 0.8f : 1; { FFxP& p = Add(P + Dir * 12, EFxSlice::Puff, 5 * S, 46 * S, Rn(0.5f, 1.0f), bFirst ? 0.10f : 0.22f); p.V = FVector3f(Dir * Rn(240, 460) + Vel); p.Drag = 4.5f; p.C = FColor(205, 200, 195); p.Shade = Sh; p.Fade = 3; p.Rot = Rn(-3, 3); }
}
void ASalFx::MuzzleSmoke(const FVector& P, const FVector& Dir, float H) { FFxP& p = Add(P, EFxSlice::Puff, 1.5f, 14, Rn(0.9f, 1.6f), 0.10f * H); p.V = FVector3f(Dir * 12 + FVector(Rn(-4, 4), Rn(-4, 4), 32)); p.Drag = 0.6f; p.C = FColor(215, 212, 208); p.Fade = 1; p.Shade = 0.8f; }
void ASalFx::Tracer(const FVector& A, const FVector& B, float W, const FLinearColor& C, float E) { if (Trs.Num() < 160) Trs.Add({ A, B, W, E, 0, C }); }
void ASalFx::Dust(const FVector& P, float S, const FLinearColor& C, FVector V) { FFxP& p = Add(P, EFxSlice::Puff, 24 * S, 120 * S, Rn(0.9f, 1.9f), 0.30f); p.V = FVector3f(V + FVector(Rn(-30, 30), Rn(-30, 30), Rn(20, 60)) * S); p.Drag = 2.4f; p.C = C.ToFColor(true); p.Fade = 3; p.Shade = 0.9f; p.Rot = Rn(-3, 3); }
void ASalFx::Splash(const FVector& P, float S) { FVector Q = P; { FFxP& p = Add(Q + FVector(0, 0, 105 * S), EFxSlice::Splash, 95 * S, 130 * S, 1.1f + 0.45f * S, 0.95f); p.Rot = 0; p.C = FColor(226, 234, 238); } for (int32 i = 0; i < 3; i++) { FFxP& p = Add(Q + FVector(Rn(-30, 30), Rn(-30, 30), 30) * S, EFxSlice::Spray, 40 * S, 170 * S, Rn(0.8f, 1.7f), 0.4f); p.V = FVector3f(Rn(-90, 90), Rn(-90, 90), Rn(60, 260)) * S; p.Grav = 200; p.C = FColor(220, 230, 235); p.Fade = 3; } }
void ASalFx::Collapse(const FVector& P, const FVector& H)
{
	const float Sh = FMath::Max(0.4f, SunVis(P + FVector(0, 0, H.Z * 2))); const FColor C(158, 148, 134); for (int32 i = 0; i < 14; i++) { const float a = i / 14.f * 2 * PI + Rn(0, 0.3f); const FVector D(FMath::Cos(a), FMath::Sin(a), 0); FFxP& p = Add(P + FVector(D.X * H.X, D.Y * H.Y, Rn(30, 160)), EFxSlice::DustWall, 260, Rn(700, 1150), Rn(5, 8), 0.85f); p.V = FVector3f(D * Rn(380, 800) + FVector(0, 0, Rn(10, 90))); p.Drag = 0.9f; p.C = C; p.Shade = Sh; p.Fade = 1; p.Rot = Rn(-0.3f, 0.3f); }
	for (int32 i = 0; i < 10; i++) { FFxP& p = Add(P + FVector(Rn(-H.X, H.X), Rn(-H.Y, H.Y), Rn(0, H.Z)), EFxSlice::SmokeLoop, 320, Rn(800, 1200), Rn(7, 12), 0.6f); p.V = FVector3f(Rn(-70, 70), Rn(-70, 70), Rn(60, 190)); p.Drag = 0.4f; p.C = C; p.Shade = Sh; p.Fade = 1; p.bLoop = true; p.Fps = 12; p.Frame0 = Rn(0, 60); p.Rot = Rn(-3, 3); }
}
void ASalFx::RotorWash(const FVector& P, float Ra, bool bW) { for (int32 i = 0; i < 2; i++) { const float a = Rn(0, 2 * PI); const FVector D(FMath::Cos(a), FMath::Sin(a), 0.05f); FFxP& p = Add(P + D * Ra * Rn(0.4f, 1.f), bW ? EFxSlice::Spray : EFxSlice::Puff, 90, 460, Rn(0.8f, 1.6f), 0.24f); p.V = FVector3f(D * Rn(900, 1600)); p.Drag = 1.6f; p.C = bW ? FColor(222, 232, 238) : FColor(158, 138, 108); p.Fade = 3; p.Rot = Rn(-3, 3); } }
void ASalFx::Backblast(const FVector& P, const FVector& Dir, float S) { for (int32 i = 0; i < 9; i++) { FFxP& p = Add(P, EFxSlice::Puff, 24 * S, Rn(180, 330) * S, Rn(1.2f, 2.8f), 0.6f); p.V = FVector3f(RDir(Dir, 16) * Rn(700, 2600) * S); p.Drag = 4; p.C = FColor(158, 150, 138); p.Fade = 3; p.Rot = Rn(-3, 3); } { FFxP& g = AddE(P + Dir * 30, EFxAdd::Muzzle, 60 * S, 90 * S, 0.07f, 40); g.Frame0 = 9; g.Fps = 0; } Light(P, FLinearColor(1, 0.65f, 0.35f), 500 * S, 1800, 0.1f); }

int32 ASalFx::Emit(uint8 K, const FVector& P, float S, float L, USceneComponent* A, FLinearColor C) { FFxEmitter E; E.Id = NextId++; E.Kind = K; E.P = P; E.Scale = S; E.Life = L; E.Attach = A; if (A) E.Off = A->GetComponentTransform().InverseTransformPosition(P); E.C = C; Es.Add(E); return E.Id; }
FFxEmitter* ASalFx::Emitter(int32 Id) { return Id ? Es.FindByPredicate([Id](const FFxEmitter& E) { return E.Id == Id; }) : nullptr; }
void ASalFx::StopEmit(int32 Id) { Es.RemoveAll([Id](const FFxEmitter& E) { return E.Id == Id; }); }
TArray<FVector> ASalFx::SmokeScreens(float M) const { TArray<FVector> R_; for (auto& E : Es) if (E.Kind == EM_SmokeGrenade && E.Scale >= M) R_.Add(E.P); return R_; }
void ASalFx::RunEmitter(FFxEmitter& E, float Dt)
{
	const float D2 = FVector::DistSquared(E.P, Eye); auto N = [&](float Rate, float Max) -> int32 { if (D2 > Max * Max) return 0; if (D2 > FMath::Square(Max * 0.35f)) Rate *= 0.55f; E.Acc += Rate * E.Rate * Dt; const int32 n = (int32)E.Acc; E.Acc -= n; return FMath::Min(n, 4); }; const float S = E.Scale;
	switch (E.Kind)
	{
	case EM_WreckSmoke: for (int32 i = N(1.9f, 160000); i > 0; i--) { FFxP& p = Add(E.P + FVector(Rn(-40, 40), Rn(-40, 40), 40) * S, EFxSlice::SmokeLoop, 110 * S, Rn(700, 1050) * S, Rn(8, 12), 0.72f); p.V = FVector3f(Rn(-30, 30), Rn(-30, 30), Rn(330, 460)); p.Drag = 0.06f; p.C = FColor(38, 35, 33); p.bLoop = true; p.Fps = 13; p.Frame0 = Rn(0, 63); p.Fade = 1; p.Rot = Rn(-3, 3); p.RotV = Rn(-0.12f, 0.12f); } break;
	case EM_Fire: for (int32 i = N(7, 60000); i > 0; i--) { FFxP& p = AddE(E.P + FVector(Rn(-60, 60), Rn(-60, 60), Rn(20, 60)) * S, EFxAdd::Fire, 70 * S, 110 * S, Rn(0.5f, 0.9f), 6); p.V = FVector3f(0, 0, Rn(90, 200)); p.Drag = 0.2f; p.Rot = Rn(-0.15f, 0.15f); p.Frame0 = Rn(0, 40); p.Fps = 34; p.Fade = 3; } if (FMath::FRand() < Dt * 5) Ember(E.P + FVector(0, 0, 60), 1, 70 * S); break;
	case EM_FireSmall: for (int32 i = N(6, 25000); i > 0; i--) { FFxP& p = AddE(E.P + FVector(Rn(-20, 20), Rn(-20, 20), 10) * S, EFxAdd::Fire, 24 * S, 42 * S, Rn(0.4f, 0.7f), 5); p.V = FVector3f(0, 0, Rn(60, 110)); p.Rot = Rn(-0.2f, 0.2f); p.Frame0 = Rn(0, 40); p.Fps = 34; p.Fade = 3; } break;
	case EM_SmokeGrenade: for (int32 i = N(5.5f, 60000); i > 0; i--) { FFxP& p = Add(E.P + FVector(Rn(-60, 60), Rn(-60, 60), 30), EFxSlice::SmokeLoop, 90 * S, Rn(460, 640) * S, Rn(7, 11), 0.92f); p.V = FVector3f(Rn(-190, 190), Rn(-190, 190), Rn(30, 110)); p.Drag = 0.7f; p.C = E.C.ToFColor(true); p.bLoop = true; p.Fps = 12; p.Frame0 = Rn(0, 63); p.Fade = 1; p.Rot = Rn(-3, 3); p.RotV = Rn(-0.1f, 0.1f); } break;
	case EM_Exhaust: for (int32 i = N(9, 9000); i > 0; i--) { FFxP& p = Add(E.P, EFxSlice::Puff, 7 * S, 60 * S, Rn(0.6f, 1.2f), 0.16f); p.V = FVector3f(E.V + FVector(Rn(-15, 15), Rn(-15, 15), Rn(20, 60))); p.C = FColor(74, 72, 70); p.Fade = 3; p.Rot = Rn(-3, 3); } break;
	case EM_RocketTrail: { const FVector L = E.V.IsZero() ? E.P : E.V; const float d = FVector::Dist(L, E.P); const int32 n = FMath::Clamp(int32(d / (70 * S)), 0, 8); for (int32 i = 0; i < n; i++) { FFxP& p = Add(FMath::Lerp(L, E.P, (i + Rn(0, 1)) / n), EFxSlice::Puff, 14 * S, Rn(80, 150) * S, Rn(1.6f, 3.4f), 0.62f); p.V = FVector3f(FMath::VRand() * 26); p.C = FColor(214, 210, 204); p.Fade = 2; p.Rot = Rn(-3, 3); } E.V = E.P; FFxP& g = AddE(E.P, EFxAdd::Glow, 55 * S, 65 * S, 0.03f, 16); g.C = FColor(255, 186, 110); break; }
	case EM_Dust: for (int32 i = N(16, 30000); i > 0; i--) { FFxP& p = Add(E.P + FVector(Rn(-40, 40), Rn(-40, 40), 10), EFxSlice::Puff, 50 * S, Rn(240, 420) * S, Rn(1.3f, 2.8f), 0.30f * FMath::Min(1.f, S)); p.V = FVector3f(E.V * 0.25f + FVector(Rn(-60, 60), Rn(-60, 60), Rn(30, 130))); p.Drag = 1.8f; p.C = E.C.ToFColor(true); p.Fade = 3; p.Rot = Rn(-3, 3); } break;
	case EM_Flare: { FFxP& g = AddE(E.P, EFxAdd::Glow, 90 * S, 95 * S, 0.04f, 60); g.C = E.C.ToFColor(true); for (int32 i = N(26, 90000); i > 0; i--) { FFxP& p = Add(E.P, EFxSlice::Puff, 16 * S, 130 * S, Rn(2.4f, 4), 0.4f); p.C = FColor(225, 220, 214); p.V = FVector3f(0, 0, 26); p.Fade = 2; p.Rot = Rn(-3, 3); } break; }
	case EM_Chimney: for (int32 i = N(0.9f, 90000); i > 0; i--) { FFxP& p = Add(E.P, EFxSlice::SmokeLoop, 34 * S, Rn(260, 360) * S, Rn(9, 13), 0.3f); p.V = FVector3f(0, 0, Rn(110, 170)); p.Drag = 0.1f; p.C = FColor(190, 188, 184); p.bLoop = true; p.Fps = 10; p.Frame0 = Rn(0, 63); p.Fade = 1; p.Rot = Rn(-3, 3); } break;
	case EM_Damage: for (int32 i = N(12, 40000); i > 0; i--) { FFxP& p = Add(E.P, EFxSlice::Puff, 24 * S, 210 * S, Rn(1.6f, 3.0f), 0.5f); p.V = FVector3f(E.V + FVector(Rn(-20, 20), Rn(-20, 20), 130)); p.Drag = 1.2f; p.C = FColor(52, 48, 46); p.Fade = 3; p.Rot = Rn(-3, 3); } break;
	}
}

void ASalFx::Casing(FName M, const FTransform& T, const FVector& V, bool bF) { const int32 i = CaseN.IndexOfByKey(M); if (i < 0 || (!bF && FVector::DistSquared(T.GetLocation(), Eye) > FMath::Square(2500))) return; if (Cs.Num() > 90) Cs.RemoveAt(0); Cs.Add({ T.GetLocation(), V, FMath::VRand() * Rn(14, 34), T.GetRotation(), 0, i, false }); }
void ASalFx::TickCasings(float Dt)
{
	if (!Cs.Num() && (!CaseI.Num() || !CaseI[0] || CaseI[0]->GetInstanceCount() == 0)) { bool any = false; for (auto& I : CaseI) any |= I && I->GetInstanceCount() > 0; if (!any) return; }
	TArray<TArray<FTransform>, TInlineAllocator<8>> X; X.SetNum(CaseI.Num());
	for (int32 i = Cs.Num() - 1; i >= 0; i--) { FCase& c = Cs[i]; if ((c.Age += Dt) > 14) { Cs.RemoveAt(i); continue; } if (!c.bRest) { c.V.Z -= 980 * Dt; const FVector Nx = c.P + c.V * Dt; FHitResult H; if (GetWorld()->LineTraceSingleByObjectType(H, c.P, Nx, FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(NAME_None, false))) { c.P = H.ImpactPoint + H.ImpactNormal * 0.6f; c.V = FMath::GetReflectionVector(c.V, H.ImpactNormal) * Rn(0.25f, 0.42f) + FMath::VRand() * 14; c.W *= 0.6f; if (c.V.Size() < 34) { c.bRest = true; FVector Ax = c.Q.GetForwardVector(); Ax -= H.ImpactNormal * (Ax | H.ImpactNormal); c.Q = FRotationMatrix::MakeFromXZ(Ax.GetSafeNormal(), H.ImpactNormal).ToQuat(); } } else c.P = Nx; const float w = c.W.Size(); if (w > 0.1f && !c.bRest) c.Q = FQuat(c.W / w, w * Dt) * c.Q; } X[c.Type].Add(FTransform(c.Q, c.P)); }
	for (int32 t = 0; t < CaseI.Num(); t++) { auto& I = CaseI[t]; if (!I->GetStaticMesh()) continue; while (I->GetInstanceCount() > X[t].Num()) I->RemoveInstance(I->GetInstanceCount() - 1); while (I->GetInstanceCount() < X[t].Num()) I->AddInstance(X[t][I->GetInstanceCount()], true); if (X[t].Num()) I->BatchUpdateInstancesTransforms(0, X[t], true, true, true); }
}
void ASalFx::Decal(int32 K, const FVector& P, const FVector& N, float Sz, USceneComponent* On)
{
	if (!DecM.IsValidIndex(K) || !DecM[K] || FVector::DistSquared(P, Eye) > FMath::Square(K == 5 ? 60000 : 9000)) return; UDecalComponent* D = Dec[DecI++ % Dec.Num()]; D->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform); D->SetUsingAbsoluteLocation(true); D->SetUsingAbsoluteRotation(true); D->SetDecalMaterial(DecM[K]); D->DecalSize = FVector(FMath::Max(3.f, Sz * 0.35f), Sz, Sz); FRotator Ro = (-N).Rotation(); Ro.Roll = Rn(0, 360); D->SetWorldLocationAndRotation(P, Ro);
	if (On && On->Mobility == EComponentMobility::Movable) { D->SetUsingAbsoluteLocation(false); D->SetUsingAbsoluteRotation(false); D->AttachToComponent(On, FAttachmentTransformRules::KeepWorldTransform); D->SetWorldLocationAndRotation(P, Ro); } D->SetVisibility(true); D->MarkRenderStateDirty();
}
void ASalFx::Debris(UStaticMesh* M, const FTransform& T, const FVector& V, const FVector& Sp, UMaterialInterface* Ov, float L)
{
	if (!M || FVector::DistSquared(T.GetLocation(), Eye) > FMath::Square(35000)) return; const int32 i = DebI++ % Deb.Num(); UStaticMeshComponent* D = Deb[i]; D->SetSimulatePhysics(false); D->SetStaticMesh(M); D->EmptyOverrideMaterials(); if (Ov) for (int32 k = 0; k < D->GetNumMaterials(); k++) D->SetMaterial(k, Ov); D->SetWorldTransform(T, false, nullptr, ETeleportType::ResetPhysics); D->SetVisibility(true); D->SetCastShadow(true); D->SetCollisionObjectType(ECC_GameTraceChannel2); D->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); D->SetCollisionResponseToAllChannels(ECR_Ignore); D->SetCollisionResponseToChannel(ECC_WorldStatic, ECR_Block); D->SetSimulatePhysics(true); D->SetLinearDamping(0.05f); D->SetAngularDamping(0.4f); D->SetPhysicsLinearVelocity(V); D->SetPhysicsAngularVelocityInDegrees(Sp); DebT[i] = L * Rn(0.7f, 1.2f);
}
void ASalFx::DebrisAt(const FVector& P, ESalSurface S, int32 N, float Sp, const FVector& Bias) { if (FVector::DistSquared(P, Eye) > FMath::Square(20000)) return; for (int32 i = 0; i < N; i++) { const FString Nm = S == ESalSurface::Wood ? FString::Printf(TEXT("SM_debris_plank_0%d"), FMath::RandRange(1, 4)) : FString::Printf(TEXT("SM_rubble_0%d"), FMath::RandRange(1, 6)); UStaticMesh* M = USalAssets::Get().Mesh(*Nm, true); if (!M) return; Debris(M, FTransform(FMath::VRand().ToOrientationQuat(), P + FMath::VRand() * 60 + FVector(0, 0, 60), FVector(Rn(0.35f, 0.9f))), RDir(FVector::UpVector, 60) * Sp * Rn(0.4f, 1.2f) + Bias, FMath::VRand() * Rn(100, 600), nullptr, 9); } }
