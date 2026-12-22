#include "SalInst.h"
#include "Salient.h"
#include "SalAssets.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "PhysicsEngine/BodySetup.h"
#include "Materials/MaterialInterface.h"

ASalInst::ASalInst() { RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }
ASalInst* ASalInst::Get(const UObject* C) { static TWeakObjectPtr<ASalInst> P; if (P.IsValid() && P->GetWorld() == C->GetWorld()) return P.Get(); P = nullptr; { TActorIterator<ASalInst> I(C->GetWorld()); if (I) P = *I; } if (!P.IsValid()) P = C->GetWorld()->SpawnActor<ASalInst>(); return P.Get(); }
float ASalInst::Pack(const FLinearColor& C) { auto E = [](float v) { return (float)FMath::Clamp(FMath::RoundToInt(FMath::Sqrt(FMath::Max(v, 0.f)) * 255.f), 0, 255); }; return E(C.R) * 65536.f + E(C.G) * 256.f + E(C.B); }
int32 ASalInst::Comp(FName Mesh, FName Look, float Cull, bool bShadow, bool bCollide)
{
	const TPair<FName, FName> K(Mesh, Look); if (int32* P = Map.Find(K)) return *P; UStaticMesh* M = USalAssets::Get().Mesh(Mesh); if (!M) { Map.Add(K, -1); return -1; }
	auto* C = NewObject<UInstancedStaticMeshComponent>(this); C->SetStaticMesh(M); C->SetMobility(EComponentMobility::Movable); C->SetNumCustomDataFloats(3); C->bUseGpuLodSelection = true; C->SetRemoveSwap(); C->SetCastShadow(bShadow); C->bAffectDistanceFieldLighting = bShadow; C->SetReceivesDecals(true); C->bDisableCollision = !bCollide;
	C->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); if (bCollide) { C->SetCollisionObjectType(ECC_WorldStatic); C->SetCollisionResponseToAllChannels(ECR_Block); }
	C->SetGenerateOverlapEvents(false); C->bNavigationRelevant = false; if (Cull > 0) C->SetCullDistances(FMath::RoundToInt(Cull * 0.85f), (int32)Cull);
	if (!Look.IsNone()) { TArray<FString> P; Look.ToString().ParseIntoArray(P, TEXT(";")); for (auto& S : P) { FString A, B; if (S.Split(TEXT("="), &A, &B)) { const int32 i = C->GetMaterialIndex(*A); if (i >= 0) if (UMaterialInterface* X = USalAssets::Get().Mat(*B)) C->SetMaterial(i, X); } } }
	C->SetupAttachment(RootComponent); C->RegisterComponent(); Pend.AddDefaulted(); return Map.Add(K, Comps.Add(C));
}
void ASalInst::Queue(int32 i, const FTransform& T, FSalInstRef* O, float a, float b, float c) { if (i < 0) return; FPend& P = Pend[i]; P.T.Add(T); P.C.Append({ a, b, c }); P.O.Add(O); }
void ASalInst::Flush()
{
	for (int32 i = 0; i < Pend.Num(); i++) { FPend& P = Pend[i]; if (!P.T.Num()) continue; TArray<FPrimitiveInstanceId> Ids = Comps[i]->AddInstancesById(P.T, true, false); Comps[i]->SetCustomDataById(Ids, P.C); for (int32 k = 0; k < Ids.Num(); k++) if (P.O[k]) { P.O[k]->Comp = i; P.O[k]->Id = Ids[k]; } P = FPend(); }
}
FSalInstRef ASalInst::Add(int32 i, const FTransform& T, float a, float b, float c) { FSalInstRef R; if (i < 0) return R; R.Comp = i; R.Id = Comps[i]->AddInstanceById(T, true); const float D[3] = { a, b, c }; Comps[i]->SetCustomDataById(R.Id, MakeArrayView(D, 3)); return R; }
void ASalInst::Remove(FSalInstRef& R) { if (R.IsSet() && Comps[R.Comp]->IsValidId(R.Id)) Comps[R.Comp]->RemoveInstanceById(R.Id); R = FSalInstRef(); }
void ASalInst::Move(const FSalInstRef& R, const FTransform& T) { if (R.IsSet()) Comps[R.Comp]->UpdateInstanceTransformById(R.Id, T, true); }
void ASalInst::Data(const FSalInstRef& R, float a, float b, float c) { if (R.IsSet()) { const float D[3] = { a, b, c }; Comps[R.Comp]->SetCustomDataById(R.Id, MakeArrayView(D, 3)); } }
int32 ASalInst::FindComp(const UPrimitiveComponent* C) const { return Comps.IndexOfByPredicate([C](const TObjectPtr<UInstancedStaticMeshComponent>& X) { return X.Get() == C; }); }

USalBody::USalBody() { SetMobility(EComponentMobility::Movable); SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); SetCollisionObjectType(ECC_WorldStatic); SetCollisionResponseToAllChannels(ECR_Block); SetGenerateOverlapEvents(false); bNavigationRelevant = false; SetCastShadow(false); bHiddenInGame = true; }
FBoxSphereBounds USalBody::CalcBounds(const FTransform& T) const
{
	FBox B(ForceInit); for (auto& b : Boxes) { const double r = b.H.Size(); B += FVector(b.C) - FVector(r); B += FVector(b.C) + FVector(r); } for (auto& c : Caps) { B += FVector(c.A) - FVector(c.R, c.R, 0); B += FVector(c.A) + FVector(c.R, c.R, c.L); } if (!B.IsValid) B = FBox(FVector(-10), FVector(10)); return FBoxSphereBounds(B).TransformBy(T);
}
void USalBody::Rebuild()
{
	const bool bReg = IsRegistered(); if (bReg) DestroyPhysicsState(); Setup = NewObject<UBodySetup>(this); Setup->CollisionTraceFlag = CTF_UseSimpleAsComplex; Setup->bNeverNeedsCookedCollisionData = true; auto& G = Setup->AggGeom; G.BoxElems.Reserve(Boxes.Num());
	for (auto& b : Boxes) { FKBoxElem E(b.H.X * 2, b.H.Y * 2, b.H.Z * 2); E.Center = FVector(b.C); E.Rotation = FQuat(b.Q).Rotator(); G.BoxElems.Add(E); }
	for (auto& c : Caps) { const float Len = FMath::Max(1.f, c.L - 2 * c.R); FKSphylElem E(c.R, Len); E.Center = FVector(c.A) + FVector(0, 0, c.L * 0.5f); G.SphylElems.Add(E); }
	UpdateBounds(); if (bReg && (Boxes.Num() || Caps.Num())) CreatePhysicsState();
}
