#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalWorldGen.h"
#include "SalInst.h"
#include "SalTerrain.h"
#include "SalFoliage.generated.h"
class ASalSoldier;

struct FSalPropDef { FName Mesh; FVector Half = FVector(50), Cen = FVector::ZeroVector; float HP = 500; bool bExpl = false, bFence = false, bRock = false, bBig = false, bFlat = false, bSoft = false; float ER = 0, ED = 0; ESalSurface Surf = ESalSurface::Concrete; TArray<FVector> Loot; int32 Comp = -1; float Cull = 0; float Mass = 1; };
struct FSalPropI { int16 Def = -1; bool bAlive = true; float HP = 100; FTransform T; FSalInstRef R; float C0 = -1; };

/** Trees, bushes, grass, rocks and every free-standing prop; all of it can be shot, blown up or driven over. */
UCLASS()
class ASalFoliage : public AActor
{
	GENERATED_BODY()
public:
	ASalFoliage(); static ASalFoliage* Get(const UObject* C); void Build(TSharedPtr<FSalWorld> W); virtual void Tick(float Dt) override;
	void Blast(const FVector& P, float R, float Dmg, ASalSoldier* By); void Hit(const FHitResult& H, float Dmg, const FVector& Dir, ASalSoldier* By); float Ram(const FVector& P, float R, const FVector& V, float E, const AActor* Who); void ClearGrass(const FVector& P, float R); ESalSurface SurfaceOf(const FHitResult& H) const; float Conceal(const FVector& A, const FVector& B) const;
	TArray<FSalPropDef> Defs; TArray<FSalPropI> Props; void View(const FVector& P, const FVector& Dir); const FSalPropDef* DefOf(const FSalPropI& P) const { return Defs.IsValidIndex(P.Def) ? &Defs[P.Def] : nullptr; } float GrassDist = 5200, GrassDen = 1; int32 GrassN = 0; TFunction<void(const FVector&, float)> OnCleared; static FName Fix(FName N);
private:
	int32 DefFor(FName M); int32 PropOf(const FHitResult& H) const; void Kill(int32 i, const FVector& Dir, ASalSoldier* By, bool bBlast); void Fell(int32 t, const FVector& Dir, float Speed); void CellBody(int32 c); int32 Key(double X, double Y) const { return FMath::Clamp((int32)((Y + FSalWorld::Half) / CS), 0, CN - 1) * CN + FMath::Clamp((int32)((X + FSalWorld::Half) / CS), 0, CN - 1); }
	static constexpr float CS = 3200; static constexpr int32 CN = 96; TSharedPtr<FSalWorld> W; struct FCell { TArray<int32> T, P; TWeakObjectPtr<USalBody> B; bool bDirty = false; }; TArray<FCell> Cells; TArray<FSalInstRef> TR; struct FTDef { FName M; int32 Comp = -1; float R = 18, H = 1200; bool bTrunk = true; }; TArray<FTDef> TD; TMap<FName, int32> DefMap; TMap<uint64, int32> InstMap; struct FFall { int32 T; FVector Ax; float A, V; float Yaw; bool bHit; }; TArray<FFall> Falls;
	static constexpr float GS = 1280; struct FChunk { TArray<TPair<int32, TArray<FPrimitiveInstanceId>>> I; }; TMap<FIntPoint, FChunk> Gr; TArray<FIntPoint> Want; FVector LastV = FVector(1e9); struct FHole { FVector P; float R; }; TArray<FHole> Holes; struct FGDef { int32 Comp; float W; float S0, S1; uint8 K; }; TArray<FGDef> GD; void MakeChunk(FIntPoint C); void DropChunk(FIntPoint C);
};
