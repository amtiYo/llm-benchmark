#include "SalTerrain.h"
#include "Salient.h"
#include "SalNoise.h"
#include "Async/ParallelFor.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "TextureResource.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialRenderProxy.h"
#include "PrimitiveSceneProxy.h"
#include "PrimitiveUniformShaderParametersBuilder.h"
#include "PrimitiveViewRelevance.h"
#include "LocalVertexFactory.h"
#include "StaticMeshResources.h"
#include "DynamicMeshBuilder.h"
#include "SceneManagement.h"
#include "SceneView.h"
#include "SceneInterface.h"
#include "MaterialShared.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PhysicsEngine/BodyInstance.h"
#include "Physics/PhysicsInterfaceCore.h"
#include "Physics/PhysicsFiltering.h"
#include "Physics/Experimental/PhysScene_Chaos.h"
#include "Chaos/HeightField.h"
#include "Chaos/ShapeInstance.h"
#include "PhysicsProxy/SingleParticlePhysicsProxy.h"
#include "PBDRigidsSolver.h"

static constexpr float RangeK = 2.3f;	// LOD ring radius in patches
static float LodRange(int32 L) { return USalTerrainComponent::Patch * FSalWorld::Cell * (1 << L) * RangeK; }

class FSalTerrainProxy final : public FPrimitiveSceneProxy
{
public:
	FSalTerrainProxy(USalTerrainComponent* C) : FPrimitiveSceneProxy(C), VF(GetScene().GetFeatureLevel(), "FSalTerrainProxy"), Mat(C->GetMaterial(0)), MM(C->MM), Relevance(C->GetMaterial(0)->GetRelevance_Concurrent(GetScene().GetShaderPlatform()))
	{
		const int32 N = USalTerrainComponent::Patch; TArray<FDynamicMeshVertex> V; V.Reserve((N + 1) * (N + 1));
		for (int32 y = 0; y <= N; y++) for (int32 x = 0; x <= N; x++) { FDynamicMeshVertex D(FVector3f(x, y, 0), FVector2f(x, y), FColor::White); D.SetTangents(FVector3f(1, 0, 0), FVector3f(0, 1, 0), FVector3f(0, 0, 1)); V.Add(D); }
		for (int32 q = 0; q < 4; q++) { const int32 ox = (q & 1) * N / 2, oy = (q >> 1) * N / 2; for (int32 y = 0; y < N / 2; y++) for (int32 x = 0; x < N / 2; x++) { const uint32 a = (y + oy) * (N + 1) + x + ox, b = a + 1, c = a + N + 1, d = c + 1; if ((x + y) & 1) IB.Indices.Append({ a, c, b, b, c, d }); else IB.Indices.Append({ a, c, d, a, d, b }); } }
		VB.InitFromDynamicVertex(&VF, V, 1); QuadTris = N * N / 2 / 1 / 2 * 2 / 2; QuadTris = (N / 2) * (N / 2) * 2;
		BeginInitResource(&IB); bVerifyUsedMaterials = false;
	}
	virtual ~FSalTerrainProxy() { VB.PositionVertexBuffer.ReleaseResource(); VB.StaticMeshVertexBuffer.ReleaseResource(); VB.ColorVertexBuffer.ReleaseResource(); IB.ReleaseResource(); VF.ReleaseResource(); }
	virtual SIZE_T GetTypeHash() const override { static size_t U; return reinterpret_cast<size_t>(&U); }
	virtual uint32 GetMemoryFootprint() const override { return sizeof(*this) + GetAllocatedSize(); }
	virtual bool CanBeOccluded() const override { return false; }
	virtual FPrimitiveViewRelevance GetViewRelevance(const FSceneView* View) const override
	{
		FPrimitiveViewRelevance R; R.bDrawRelevance = IsShown(View); R.bShadowRelevance = IsShadowCast(View); R.bDynamicRelevance = true; R.bRenderInMainPass = true; R.bRenderInDepthPass = true; Relevance.SetPrimitiveViewRelevance(R); R.bVelocityRelevance = false; return R;
	}
	struct FSel { int32 L, X, Y; uint8 Mask; };
	bool Select(int32 L, int32 X, int32 Y, const FConvexVolume* Fr, TArray<FSel>& Out, const FVector& O, float MaxD) const
	{
		const float S = USalTerrainComponent::Patch * FSalWorld::Cell * (1 << L); const FVector2f mm = MM->L[L][Y * (FSalWorld::HN / (USalTerrainComponent::Patch << L)) + X];
		const FVector Mn(X * S - FSalWorld::Half, Y * S - FSalWorld::Half, mm.X), Mx(Mn.X + S, Mn.Y + S, mm.Y); const double D2 = ComputeSquaredDistanceFromBoxToPoint(Mn, Mx, O);
		if (L < USalTerrainComponent::Levels - 1 && D2 > FMath::Square(LodRange(L))) return false; if (D2 > MaxD * MaxD) return true;
		const FVector C = (Mn + Mx) * 0.5, E = (Mx - Mn) * 0.5; if (Fr && !Fr->IntersectBox(C, E)) return true; if (mm.Y < -2600) return true;
		if (L == 0 || D2 > FMath::Square(LodRange(L - 1))) { Out.Add({ L, X, Y, 15 }); return true; }
		uint8 M = 0; for (int32 q = 0; q < 4; q++) if (!Select(L - 1, X * 2 + (q & 1), Y * 2 + (q >> 1), Fr, Out, O, MaxD)) M |= 1 << q; if (M) Out.Add({ L, X, Y, M }); return true;
	}
	virtual void GetDynamicMeshElements(const TArray<const FSceneView*>& Views, const FSceneViewFamily& Fam, uint32 Vis, FMeshElementCollector& Col) const override
	{
		if (!MM) return;
		for (int32 vi = 0; vi < Views.Num(); vi++) if (Vis & (1 << vi))
		{
			const FSceneView* V = Views[vi]; const FConvexVolume* Sh = V->GetDynamicMeshElementsShadowCullFrustum(); FConvexVolume SF; const FConvexVolume* Fr = &V->ViewFrustum; const FVector Pre = V->GetPreShadowTranslation();
			if (Sh) { TArray<FPlane, TInlineAllocator<6>> P; for (const FPlane& p : Sh->Planes) P.Add(FPlane(p.X, p.Y, p.Z, p.W - (p.X * Pre.X + p.Y * Pre.Y + p.Z * Pre.Z))); SF = FConvexVolume(P); Fr = &SF; }
			TArray<FSel> Sel; const int32 R = FSalWorld::HN / (USalTerrainComponent::Patch << (USalTerrainComponent::Levels - 1)); for (int32 y = 0; y < R; y++) for (int32 x = 0; x < R; x++) Select(USalTerrainComponent::Levels - 1, x, y, Fr, Sel, Origin, Sh ? 60000.f : 1e7f);
			FMaterialRenderProxy* MP = Mat->GetRenderProxy();
			for (const FSel& s : Sel)
			{
				const float Cs = FSalWorld::Cell * (1 << s.L), S = Cs * USalTerrainComponent::Patch; const FVector Org(s.X * S - FSalWorld::Half, s.Y * S - FSalWorld::Half, 0); const FMatrix M = FScaleMatrix(FVector(Cs, Cs, 1)) * FTranslationMatrix(Org);
				FDynamicPrimitiveUniformBuffer& U = Col.AllocateOneFrameResource<FDynamicPrimitiveUniformBuffer>(); FPrimitiveUniformShaderParametersBuilder B; BuildUniformShaderParameters(B); FCustomPrimitiveData CPD; CPD.Data = { Cs, LodRange(s.L), LodRange(s.L) * 0.62f, 0.f }; const FBoxSphereBounds WB(FBox(FVector(Org.X, Org.Y, FSalWorld::HMin), FVector(Org.X + S, Org.Y + S, FSalWorld::HMin + FSalWorld::HRange)));
				B.LocalToWorld(M).PreviousLocalToWorld(M).ActorWorldPosition(Org).WorldBounds(WB).CustomPrimitiveData(&CPD); U.Set(Col.GetRHICommandList(), B);
				for (int32 q = 0; q < 4; q++)
				{
					if (s.Mask != 15 && !(s.Mask & (1 << q))) continue; FMeshBatch& Me = Col.AllocateMesh(); FMeshBatchElement& E = Me.Elements[0]; E.IndexBuffer = &IB; Me.VertexFactory = &VF; Me.MaterialRenderProxy = MP; E.PrimitiveUniformBufferResource = &U.UniformBuffer; E.FirstIndex = s.Mask == 15 ? 0 : q * QuadTris * 3; E.NumPrimitives = s.Mask == 15 ? QuadTris * 4 : QuadTris; E.MinVertexIndex = 0; E.MaxVertexIndex = VB.PositionVertexBuffer.GetNumVertices() - 1;
					Me.ReverseCulling = false; Me.Type = PT_TriangleList; Me.DepthPriorityGroup = SDPG_World; Me.bCanApplyViewModeOverrides = true; Me.CastShadow = true; Col.AddMesh(vi, Me); if (s.Mask == 15) break;
				}
			}
		}
	}
	FVector Origin = FVector::ZeroVector;
private:
	FStaticMeshVertexBuffers VB; FDynamicMeshIndexBuffer32 IB; FLocalVertexFactory VF; UMaterialInterface* Mat; TSharedPtr<USalTerrainComponent::FMinMax, ESPMode::ThreadSafe> MM; FMaterialRelevance Relevance; int32 QuadTris;
};

USalTerrainComponent::USalTerrainComponent()
{
	CastShadow = true; bCastDynamicShadow = true; bAffectDistanceFieldLighting = false; bAffectDynamicIndirectLighting = false; Mobility = EComponentMobility::Movable; SetCollisionProfileName(TEXT("BlockAll")); SetCollisionObjectType(ECC_WorldStatic); SetGenerateOverlapEvents(false); bReceivesDecals = true;
}
UMaterialInterface* USalTerrainComponent::GetMaterial(int32) const { return MID ? (UMaterialInterface*)MID : (UMaterialInterface*)UMaterial::GetDefaultMaterial(MD_Surface); }
void USalTerrainComponent::GetUsedMaterials(TArray<UMaterialInterface*>& O, bool) const { O.Add(GetMaterial(0)); }
FPrimitiveSceneProxy* USalTerrainComponent::CreateSceneProxy() { return W && MM && MID ? new FSalTerrainProxy(this) : nullptr; }
FBoxSphereBounds USalTerrainComponent::CalcBounds(const FTransform&) const { return FBoxSphereBounds(FBox(FVector(-FSalWorld::Half, -FSalWorld::Half, FSalWorld::HMin), FVector(FSalWorld::Half, FSalWorld::Half, FSalWorld::HMin + FSalWorld::HRange))); }
void USalTerrainComponent::SetViewOrigin(const FVector& O)
{
	if (MID) MID->SetVectorParameterValue(TEXT("ViewOrg"), FLinearColor(O.X, O.Y, O.Z, 0)); FSalTerrainProxy* Pr = (FSalTerrainProxy*)SceneProxy; if (Pr) { ENQUEUE_RENDER_COMMAND(SalTerr)([Pr, O](FRHICommandListImmediate&) { Pr->Origin = O; }); }
}

template<class T, class Avg> static UTexture2D* MakeTex(int32 N, EPixelFormat F, const T* Src, int32 Mips, Avg&& A, TextureCompressionSettings TC, TextureFilter Fl)
{
	UTexture2D* X = NewObject<UTexture2D>(GetTransientPackage(), NAME_None, RF_Transient); FTexturePlatformData* PD = new FTexturePlatformData(); PD->SizeX = PD->SizeY = N; PD->SetNumSlices(1); PD->PixelFormat = F; X->SetPlatformData(PD); TArray<T> Prev, Cur; const T* S = Src; int32 n = N;
	for (int32 m = 0; m < Mips; m++)
	{
		if (m) { Cur.SetNumUninitialized((n / 2) * (n / 2)); const int32 h = n / 2; ParallelFor(h, [&](int32 y) { for (int32 x = 0; x < h; x++) Cur[y * h + x] = A(S[2 * y * n + 2 * x], S[2 * y * n + 2 * x + 1], S[(2 * y + 1) * n + 2 * x], S[(2 * y + 1) * n + 2 * x + 1]); }); Prev = MoveTemp(Cur); S = Prev.GetData(); n = h; }
		FTexture2DMipMap* M = new FTexture2DMipMap(n, n, 1); PD->Mips.Add(M); M->BulkData.Lock(LOCK_READ_WRITE); void* D = M->BulkData.Realloc((int64)n * n * sizeof(T)); FMemory::Memcpy(D, S, (int64)n * n * sizeof(T)); M->BulkData.Unlock();
	}
	X->SRGB = false; X->CompressionSettings = TC; X->Filter = Fl; X->AddressX = X->AddressY = TA_Clamp; X->NeverStream = true; X->LODGroup = TEXTUREGROUP_Pixels2D; X->UpdateResource(); return X;
}
static FColor AvgC(FColor a, FColor b, FColor c, FColor d) { return FColor((a.R + b.R + c.R + d.R + 2) >> 2, (a.G + b.G + c.G + d.G + 2) >> 2, (a.B + b.B + c.B + d.B + 2) >> 2, (a.A + b.A + c.A + d.A + 2) >> 2); }
static FColor AvgRoad(FColor a, FColor b, FColor c, FColor d) { FColor r = AvgC(a, b, c, d); r.A = FMath::Max(FMath::Max(a.A, b.A), FMath::Max(c.A, d.A)); return r; }
static FColor NormTexel(const FSalWorld& W, int32 x, int32 y)
{
	const float c = W.HRaw(x, y), dx = W.HRaw(x - 1, y) - W.HRaw(x + 1, y), dy = W.HRaw(x, y - 1) - W.HRaw(x, y + 1); const FVector3f n = FVector3f(dx, dy, 2 * FSalWorld::Cell).GetSafeNormal();
	// curvature (cavity) in B, for wetness/dirt accumulation & highlights on ridges
	const float cv = (W.HRaw(x - 2, y) + W.HRaw(x + 2, y) + W.HRaw(x, y - 2) + W.HRaw(x, y + 2)) * 0.25f - c; return FColor(FMath::RoundToInt((n.X * 0.5f + 0.5f) * 255), FMath::RoundToInt((n.Y * 0.5f + 0.5f) * 255), FMath::Clamp(128 + cv * 1.6f, 0.f, 255.f), 255);
}
void USalTerrainComponent::BuildMinMax()
{
	TSharedPtr<FMinMax, ESPMode::ThreadSafe> M = MakeShared<FMinMax, ESPMode::ThreadSafe>();
	for (int32 L = 0; L < Levels; L++)
	{
		const int32 n = FSalWorld::HN / (Patch << L); M->L[L].SetNum(n * n);
		if (L == 0) ParallelFor(n, [&](int32 y) { for (int32 x = 0; x < n; x++) { uint16 a = 65535, b = 0; for (int32 j = 0; j <= Patch; j++) for (int32 i = 0; i <= Patch; i++) { const uint16 v = W->H[FMath::Min(y * Patch + j, FSalWorld::HN - 1) * FSalWorld::HN + FMath::Min(x * Patch + i, FSalWorld::HN - 1)]; a = FMath::Min(a, v); b = FMath::Max(b, v); } M->L[0][y * n + x] = FVector2f(FSalWorld::Decode(a) - 800, FSalWorld::Decode(b) + 100); } });
		else for (int32 y = 0; y < n; y++) for (int32 x = 0; x < n; x++) { FVector2f r(1e9f, -1e9f); for (int32 q = 0; q < 4; q++) { const FVector2f c = M->L[L - 1][(y * 2 + (q >> 1)) * n * 2 + x * 2 + (q & 1)]; r.X = FMath::Min(r.X, c.X); r.Y = FMath::Max(r.Y, c.Y); } M->L[L][y * n + x] = r; }
	}
	MM = M;
}
void USalTerrainComponent::Build(TSharedPtr<FSalWorld> InW, UMaterialInterface* Mat)
{
	W = InW; BuildMinMax(); const int32 N = FSalWorld::HN; TArray<FColor> Nm; Nm.SetNumUninitialized(N * N); ParallelFor(N, [&](int32 y) { for (int32 x = 0; x < N; x++) Nm[y * N + x] = NormTexel(*W, x, y); });
	HeightTex = MakeTex<uint16>(N, PF_G16, W->H.GetData(), 1, [](uint16 a, uint16, uint16, uint16) { return a; }, TC_Displacementmap, TF_Bilinear);
	NormalTex = MakeTex<FColor>(N, PF_B8G8R8A8, Nm.GetData(), 9, AvgC, TC_VectorDisplacementmap, TF_Trilinear); SplatTex = MakeTex<FColor>(FSalWorld::SN, PF_B8G8R8A8, W->Splat.GetData(), 8, AvgC, TC_VectorDisplacementmap, TF_Trilinear); RoadTex = MakeTex<FColor>(FSalWorld::SN, PF_B8G8R8A8, W->Road.GetData(), 6, AvgRoad, TC_VectorDisplacementmap, TF_Trilinear);
	MID = UMaterialInstanceDynamic::Create(Mat, this); MID->SetTextureParameterValue(TEXT("HeightTex"), HeightTex); MID->SetTextureParameterValue(TEXT("NormalTex"), NormalTex); MID->SetTextureParameterValue(TEXT("SplatTex"), SplatTex); MID->SetTextureParameterValue(TEXT("RoadTex"), RoadTex);
	// collision chunks (skip deep sea)
	Chunks.SetNum(NCh * NCh); ParallelFor(NCh * NCh, [&](int32 c)
	{
		const int32 cx = c % NCh, cy = c / NCh; TArray<uint16> Ht; Ht.SetNumUninitialized((Ch + 1) * (Ch + 1)); uint16 Mx = 0; for (int32 y = 0; y <= Ch; y++) for (int32 x = 0; x <= Ch; x++) { const uint16 v = W->H[FMath::Min(cy * Ch + y, N - 1) * N + FMath::Min(cx * Ch + x, N - 1)]; Ht[y * (Ch + 1) + x] = v; Mx = FMath::Max(Mx, v); }
		if (FSalWorld::Decode(Mx) < -2400) return; TArray<uint8> Mi; Mi.Init(0, Ch * Ch); Chunks[c].Geo = new Chaos::FHeightField(TArrayView<const uint16>(Ht), TArrayView<const uint8>(Mi), Ch + 1, Ch + 1, Chaos::FVec3(1)); Chunks[c].Geo->SetScale(Chaos::FVec3(FSalWorld::Cell, FSalWorld::Cell, FSalWorld::HRange / 65535.f));
	});
	if (IsPhysicsStateCreated()) RecreatePhysicsState(); else if (IsRegistered()) CreatePhysicsState(); MarkRenderStateDirty();
}
void USalTerrainComponent::OnCreatePhysicsState()
{
	USceneComponent::OnCreatePhysicsState(); if (!W || !GetWorld() || !GetWorld()->GetPhysicsScene()) return; FPhysScene* PS = GetWorld()->GetPhysicsScene(); TArray<Chaos::FMaterialHandle> Mats; Mats.Add(GEngine->DefaultPhysMaterial->GetPhysicsMaterial()); TArray<FPhysicsActorHandle> Actors;
	for (int32 c = 0; c < Chunks.Num(); c++) if (Chunks[c].Geo)
	{
		const FTransform TM(FVector((c % NCh) * Ch * FSalWorld::Cell - FSalWorld::Half, (c / NCh) * Ch * FSalWorld::Cell - FSalWorld::Half, FSalWorld::HMin + 32768.f * FSalWorld::HRange / 65535.f)); FActorCreationParams P; P.InitialTM = TM; P.InitialTM.SetScale3D(FVector(0)); P.bQueryOnly = false; P.bStatic = true; P.Scene = PS; FPhysicsActorHandle H; FPhysicsInterface::CreateActor(P, H); Chaos::FRigidBodyHandle_External& B = H->GetGameThreadAPI();
		Chaos::FImplicitObjectPtr G(Chunks[c].Geo.GetReference()); Chaos::FImplicitObjectPtr GT = MakeImplicitObjectPtr<Chaos::TImplicitObjectTransformed<Chaos::FReal, 3>>(G, Chaos::FRigidTransform3(FTransform::Identity)); Chaos::FShapesArray SA; TUniquePtr<Chaos::FPerShapeData> S = Chaos::FShapeInstanceProxy::Make(0, GT);
		FPhysicsFilterBuilder F; F.SetOwnerID(GetOwner()->GetUniqueID()); F.SetComponentID(GetUniqueID()); F.SetCollisionChannelIndex(GetCollisionObjectType()); F.SetResponses(GetCollisionResponseToChannels()); F.SetFlags(Chaos::EFilterFlags::SimpleCollision, true); F.SetFlags(Chaos::EFilterFlags::ComplexCollision, true); F.SetFlags(Chaos::EFilterFlags::CCD, true); F.SetFlags(Chaos::EFilterFlags::StaticShape, true);
		S->SetFilterInstanceData(F.BuildInstanceData()); S->SetShapeFilterData(F.BuildShapeFilterData()); S->SetMaterials(Mats); SA.Emplace(MoveTemp(S)); B.SetGeometry(GT); for (auto& Sh : SA) Sh->UpdateShapeBounds(Chaos::FRigidTransform3(B.X(), B.R())); B.MergeShapesArray(MoveTemp(SA));
		FBodyInstance* BI = new FBodyInstance(); BI->CopyBodyInstancePropertiesFrom(&BodyInstance); BI->PhysicsUserData = FPhysicsUserData(BI); BI->OwnerComponent = this; BI->SetPhysicsActor(H); B.SetUserData(&BI->PhysicsUserData); Chunks[c].Body = BI; Actors.Add(H);
	}
	FPhysicsCommand::ExecuteWrite(PS, [&]() { PS->AddActorsToScene_AssumesLocked(Actors, true); }); for (auto& H : Actors) PS->AddToComponentMaps(this, H);
}
void USalTerrainComponent::OnDestroyPhysicsState()
{
	if (FPhysScene* PS = GetWorld() ? GetWorld()->GetPhysicsScene() : nullptr) for (auto& C : Chunks) if (C.Body) { FPhysicsActorHandle H = C.Body->GetPhysicsActor(); if (FPhysicsInterface::IsValid(H)) PS->RemoveFromComponentMaps(H); C.Body->TermBody(); }
	for (auto& C : Chunks) { delete C.Body; C.Body = nullptr; } USceneComponent::OnDestroyPhysicsState();
}
void USalTerrainComponent::EditCollision(FIntRect R)
{
	for (int32 cy = FMath::Max(0, R.Min.Y / Ch - 1); cy <= FMath::Min(NCh - 1, R.Max.Y / Ch); cy++) for (int32 cx = FMath::Max(0, R.Min.X / Ch - 1); cx <= FMath::Min(NCh - 1, R.Max.X / Ch); cx++)
	{
		FChunk& C = Chunks[cy * NCh + cx]; if (!C.Geo || !C.Body) continue; const int32 x0 = FMath::Max(R.Min.X - cx * Ch, 0), x1 = FMath::Min(R.Max.X - cx * Ch, Ch), y0 = FMath::Max(R.Min.Y - cy * Ch, 0), y1 = FMath::Min(R.Max.Y - cy * Ch, Ch); if (x1 < x0 || y1 < y0) continue; const int32 w = x1 - x0 + 1, h = y1 - y0 + 1;
		TArray<uint16> D; D.SetNumUninitialized(w * h); for (int32 y = 0; y < h; y++) for (int32 x = 0; x < w; x++) D[y * w + x] = W->H[FMath::Min(cy * Ch + y0 + y, FSalWorld::HN - 1) * FSalWorld::HN + FMath::Min(cx * Ch + x0 + x, FSalWorld::HN - 1)];
		FPhysicsActorHandle H = C.Body->GetPhysicsActor(); FPhysicsCommand::ExecuteWrite(H, [&](const FPhysicsActorHandle& A) { C.Geo->EditHeights(TArrayView<const uint16>(D), y0, x0, h, w); });
	}
}
void USalTerrainComponent::UploadHeight(FIntRect R)
{
	const int32 N = FSalWorld::HN; R.Clip(FIntRect(0, 0, N, N)); const int32 w = R.Width(), h = R.Height(); if (w <= 0 || h <= 0) return;
	{ uint16* D = (uint16*)FMemory::Malloc(w * h * 2); for (int32 y = 0; y < h; y++) FMemory::Memcpy(D + y * w, &W->H[(R.Min.Y + y) * N + R.Min.X], w * 2); FUpdateTextureRegion2D* U = new FUpdateTextureRegion2D(R.Min.X, R.Min.Y, 0, 0, w, h); HeightTex->UpdateTextureRegions(0, 1, U, w * 2, 2, (uint8*)D, [](uint8* d, const FUpdateTextureRegion2D* u) { FMemory::Free(d); delete u; }); }
	FIntRect Q(R.Min - FIntPoint(2, 2), R.Max + FIntPoint(2, 2)); Q.Clip(FIntRect(0, 0, N, N)); Q.Min.X &= ~7; Q.Min.Y &= ~7; Q.Max.X = FMath::Min(N, (Q.Max.X + 7) & ~7); Q.Max.Y = FMath::Min(N, (Q.Max.Y + 7) & ~7); int32 qw = Q.Width(), qh = Q.Height(); TArray<FColor> M; M.SetNumUninitialized(qw * qh); for (int32 y = 0; y < qh; y++) for (int32 x = 0; x < qw; x++) M[y * qw + x] = NormTexel(*W, Q.Min.X + x, Q.Min.Y + y);
	for (int32 m = 0; m < 4; m++) { if (m) { TArray<FColor> K; K.SetNumUninitialized((qw / 2) * (qh / 2)); for (int32 y = 0; y < qh / 2; y++) for (int32 x = 0; x < qw / 2; x++) K[y * (qw / 2) + x] = AvgC(M[2 * y * qw + 2 * x], M[2 * y * qw + 2 * x + 1], M[(2 * y + 1) * qw + 2 * x], M[(2 * y + 1) * qw + 2 * x + 1]); M = MoveTemp(K); qw /= 2; qh /= 2; } if (!qw || !qh) break;
		FColor* D = (FColor*)FMemory::Malloc(qw * qh * 4); FMemory::Memcpy(D, M.GetData(), qw * qh * 4); FUpdateTextureRegion2D* U = new FUpdateTextureRegion2D(Q.Min.X >> m, Q.Min.Y >> m, 0, 0, qw, qh); NormalTex->UpdateTextureRegions(m, 1, U, qw * 4, 4, (uint8*)D, [](uint8* d, const FUpdateTextureRegion2D* u) { FMemory::Free(d); delete u; }); }
}
void USalTerrainComponent::UploadSplat(FIntRect Q)
{
	const int32 N = FSalWorld::SN; Q.Clip(FIntRect(0, 0, N, N)); Q.Min.X &= ~7; Q.Min.Y &= ~7; Q.Max.X = FMath::Min(N, (Q.Max.X + 7) & ~7); Q.Max.Y = FMath::Min(N, (Q.Max.Y + 7) & ~7);
	for (int32 k = 0; k < 2; k++) { int32 qw = Q.Width(), qh = Q.Height(); if (qw <= 0 || qh <= 0) return; const TArray<FColor>& Src = k ? W->Road : W->Splat; UTexture2D* T = k ? RoadTex : SplatTex; TArray<FColor> M; M.SetNumUninitialized(qw * qh); for (int32 y = 0; y < qh; y++) FMemory::Memcpy(&M[y * qw], &Src[(Q.Min.Y + y) * N + Q.Min.X], qw * 4);
		for (int32 m = 0; m < 4; m++) { if (m) { TArray<FColor> K; K.SetNumUninitialized((qw / 2) * (qh / 2)); for (int32 y = 0; y < qh / 2; y++) for (int32 x = 0; x < qw / 2; x++) K[y * (qw / 2) + x] = (k ? AvgRoad : AvgC)(M[2 * y * qw + 2 * x], M[2 * y * qw + 2 * x + 1], M[(2 * y + 1) * qw + 2 * x], M[(2 * y + 1) * qw + 2 * x + 1]); M = MoveTemp(K); qw /= 2; qh /= 2; } if (!qw || !qh) break;
			FColor* D = (FColor*)FMemory::Malloc(qw * qh * 4); FMemory::Memcpy(D, M.GetData(), qw * qh * 4); FUpdateTextureRegion2D* U = new FUpdateTextureRegion2D(Q.Min.X >> m, Q.Min.Y >> m, 0, 0, qw, qh); T->UpdateTextureRegions(m, 1, U, qw * 4, 4, (uint8*)D, [](uint8* d, const FUpdateTextureRegion2D* u) { FMemory::Free(d); delete u; }); } }
}
void USalTerrainComponent::Scorch(const FVector& P, float R, float Amt)
{
	const int32 N = FSalWorld::SN; const float S = FSalWorld::SCell; const FIntRect Q(FMath::FloorToInt((P.X - R + FSalWorld::Half) / S), FMath::FloorToInt((P.Y - R + FSalWorld::Half) / S), FMath::CeilToInt((P.X + R + FSalWorld::Half) / S) + 1, FMath::CeilToInt((P.Y + R + FSalWorld::Half) / S) + 1);
	for (int32 y = FMath::Max(0, Q.Min.Y); y < FMath::Min(N, Q.Max.Y); y++) for (int32 x = FMath::Max(0, Q.Min.X); x < FMath::Min(N, Q.Max.X); x++) { const float d = FMath::Sqrt(FMath::Square((x + 0.5f) * S - FSalWorld::Half - P.X) + FMath::Square((y + 0.5f) * S - FSalWorld::Half - P.Y)) / R; const float k = Amt * (1 - SalNoise::SStep(0.45f, 1.f, d + 0.18f * (SalNoise::Rnd(x, y, 5) - 0.5f))); if (k <= 0) continue; FColor& c = W->Splat[y * N + x]; c.A = FMath::Clamp<int32>(FMath::Max<int32>(c.A, k * 255), 0, 255); c.R = c.R * (1 - k); c.G = c.G * (1 - k); if (k > 0.6f) { FColor& r = W->Road[y * N + x]; r.R = FMath::Min<int32>(255, r.R + k * 160); } }
	UploadSplat(Q);
}
bool USalTerrainComponent::Crater(const FVector& P, float R, float Depth)
{
	if (!W) return false; const int32 N = FSalWorld::HN; const float C = FSalWorld::Cell, Rm = R * 1.7f; const int32 x0 = FMath::Max(1, FMath::FloorToInt((P.X - Rm + FSalWorld::Half) / C)), x1 = FMath::Min(N - 2, FMath::CeilToInt((P.X + Rm + FSalWorld::Half) / C)), y0 = FMath::Max(1, FMath::FloorToInt((P.Y - Rm + FSalWorld::Half) / C)), y1 = FMath::Min(N - 2, FMath::CeilToInt((P.Y + Rm + FSalWorld::Half) / C)); if (x1 <= x0 || y1 <= y0) return false;
	const float Gz = W->HeightAt(P.X, P.Y); if (Gz < -1200) return false;
	for (int32 y = y0; y <= y1; y++) for (int32 x = x0; x <= x1; x++)
	{
		const float dx = x * C - FSalWorld::Half - P.X, dy = y * C - FSalWorld::Half - P.Y, d = FMath::Sqrt(dx * dx + dy * dy) / R; if (d > 1.7f) continue; const float n = SalNoise::Fbm(x * 0.37f, y * 0.37f, 2, 77) * 0.22f; const float dd = d + n * d;
		float dz = dd < 1 ? -Depth * (1 - dd * dd) + Depth * 0.2f * dd * dd : Depth * 0.2f * (1 - SalNoise::SStep(1, 1.7f, dd)); uint16& h = W->H[y * N + x]; const float Old = FSalWorld::Decode(h); h = FSalWorld::Encode(FMath::Max(Old + dz, Gz - 700.f));
	}
	UploadHeight(FIntRect(x0, y0, x1 + 1, y1 + 1)); EditCollision(FIntRect(x0, y0, x1, y1)); Scorch(P, R * 2.1f, 0.95f); return true;
}
ESalSurface USalTerrainComponent::SurfaceAt(const FVector& P) const
{
	if (!W) return ESalSurface::Dirt; const float h = W->HeightAt(P.X, P.Y); const FColor r = W->RoadAt(P.X, P.Y), s = W->SplatAt(P.X, P.Y); if (r.A && r.R < 132) return r.A > 140 ? ESalSurface::Asphalt : ESalSurface::Gravel; if (s.A > 120 || s.B > 120) return ESalSurface::Dirt; if (h < 230) return ESalSurface::Sand; if (W->NormalAt(P.X, P.Y).Z < 0.78f) return ESalSurface::Rock; return s.G > 120 ? ESalSurface::Dirt : ESalSurface::Grass;
}
bool USalTerrainComponent::Trace(const FVector& A, const FVector& B, FVector& Hit) const
{
	if (!W) return false; const FVector D = B - A; const float L = D.Size(); const int32 n = FMath::Clamp(FMath::CeilToInt(L / 150.f), 1, 4000); float Pv = A.Z - W->HeightAt(A.X, A.Y); if (Pv < 0) { Hit = A; return true; }
	for (int32 i = 1; i <= n; i++) { const FVector P = A + D * ((float)i / n); const float v = P.Z - W->HeightAt(P.X, P.Y); if (v < 0) { Hit = P - D * (1.f / n) * (v / (v - Pv)); return true; } Pv = v; } return false;
}
