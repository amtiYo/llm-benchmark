#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalWorldGen.h"
#include "SalInst.h"
#include "SalTerrain.h"
#include "SalBuildings.generated.h"

enum class EPiece : uint8 { Wall, Corner, Floor, Roof, Stair, Part, Gable, Trim, Glass, Leaf, Furn };
enum class EOpen : uint8 { Solid, Win, Win2, Door, Shop, Garage, Slit, HoleA, HoleB };
struct FSalPiece
{
	FName Mesh, Look; FTransform3f L; EPiece K = EPiece::Wall; EOpen O = EOpen::Solid; int8 X = 0, Y = 0, F = 0, S = 0; uint8 St = 0; /* 0 whole 1 fractured 2 gone */ bool bLoad = false; int32 Parent = -1; float HP = 100, C0 = -1, C1 = -1, Cull = 0; uint32 Chunks = 0; FVector3f Bc = FVector3f::ZeroVector, Bh = FVector3f::ZeroVector; FSalInstRef R; TArray<FSalInstRef> CR;
};
struct FSalChunk { FName Mesh; FVector3f Cen, Half, Ctr; uint32 Nb; bool bB, bT, bL, bR; float Vol; };
struct FSalBuilding
{
	FSalBuildingPlan P; FTransform T, Inv; float Rad = 0, Top = 0, Rise = 0; TArray<FSalPiece> Ps; TArray<uint8> Edge; // interior edges per floor: 0 open 1 wall 2 door
	int32 StX = -1, StY = -1; float StYaw = 0; bool bRoofAccess = false; TWeakObjectPtr<USalBody> Body; bool bDirty = false; int32 Walls0 = 0; TArray<FVector> Loot; TArray<int32> Glass; bool bDown = false;
	bool Local(const FVector& W, FVector& O) const { O = Inv.TransformPosition(W); return FMath::Abs(O.X) < P.HalfX() + 60 && FMath::Abs(O.Y) < P.HalfY() + 60 && O.Z > -80 && O.Z < Top + Rise + 160; }
	int32 EIdx(int32 f, int32 x, int32 y, int32 d) const { return ((f * P.NY + y) * P.NX + x) * 2 + d; }	// d 0: edge towards +X, 1: +Y
	FVector Cell(int32 x, int32 y, float z) const { return FVector((x - (P.NX - 1) * 0.5) * 300, (y - (P.NY - 1) * 0.5) * 300, z); }
};

/** All buildings of the island: assembled from kit panels, damaged panel by panel, collapsing when their support is gone. */
UCLASS()
class ASalBuildings : public AActor
{
	GENERATED_BODY()
public:
	ASalBuildings(); static ASalBuildings* Get(const UObject* C); void Build(TSharedPtr<FSalWorld> W); virtual void Tick(float Dt) override;
	/** explosion: breaks panels, kills support, starts collapses. returns number of broken panels */
	int32 Blast(const FVector& P, float Radius, float Damage, const FVector& Dir = FVector::ZeroVector);
	/** bullets / shells hitting a wall */
	void HitPanel(const FVector& P, const FVector& Dir, float Damage);
	/** vehicles pushing through */
	bool Ram(const FVector& P, float Radius, const FVector& Vel, float Damage);
	/** break window panes crossed by the segment */
	void GlassSegment(const FVector& A, const FVector& B);
	const FSalBuilding* Inside(const FVector& P) const; FSalBuilding* Near(const FVector& P, float R); TArray<FSalBuilding> Bs; ESalSurface SurfaceAt(const FVector& P) const;
	float RoofHeight(const FVector& P) const;
	TFunction<void(const FSalBuilding&, const FVector& /*world*/, float /*radius*/)> OnBreach; int32 Broken = 0;
private:
	TMap<FName, TArray<FSalChunk>> Frac; TMap<FName, FName> Alias; TArray<int32> Grid[64][64]; void LoadMeta();
	void Assemble(FSalBuilding& B); void Spawn(FSalBuilding& B); void MakeBody(FSalBuilding& B); void AddBoxes(const FSalBuilding& B, const FSalPiece& P, TArray<USalBody::FBox3>& Out) const;
	bool Break(FSalBuilding& B, int32 i, const FVector& LocalC, float R, const FVector& Dir, bool bFx); void Gone(FSalBuilding& B, int32 i, const FVector& Dir, bool bFx); void Support(FSalBuilding& B, const FVector& From); FTransform World(const FSalBuilding& B, const FSalPiece& P) const { return FTransform(FTransform(P.L) * B.T); }
	template<class F> void ForNear(const FVector& P, float R, F Fn);
	struct FFall { FSalInstRef R; FVector P, V; FQuat Q; FVector W; float T, Ground, Delay; }; TArray<FFall> Falls; struct FCol { FVector P; float T, Next, R; }; TArray<FCol> Cols; int32 FxBudget = 0;
};
