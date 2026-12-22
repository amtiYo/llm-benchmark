#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalWorldGen.h"
#include "SalWeapons.h"
#include "SalBots.generated.h"
class ASalSoldier; class ASalVehicle; class ASalMatch; struct FSalBuilding;

/** Walkability of the whole island: 75 cm grid (0 blocked, else cost), coarse 12 m grid for long routes. */
struct FSalNav
{
	static constexpr int32 N = FSalWorld::HN, CN = 256, CK = N / CN; static constexpr float C = FSalWorld::Cell, CC = C * CK; TArray<uint8> G; TArray<uint8> Co; TSharedPtr<FSalWorld> W;
	void Build(TSharedPtr<FSalWorld> InW, UWorld* World); void Free(const FVector& P, float R); void Block(const FTransform& T, const FVector& Cen, const FVector& Half, uint8 V = 0); void Coarse(int32 x0, int32 y0, int32 x1, int32 y1);
	FORCEINLINE int32 GX(double X) const { return FMath::Clamp((int32)((X + FSalWorld::Half) / C), 0, N - 1); } FORCEINLINE uint8 At(const FVector& P) const { return G[GX(P.Y) * N + GX(P.X)]; } FVector Pos(int32 x, int32 y) const { return FVector((x + 0.5) * C - FSalWorld::Half, (y + 0.5) * C - FSalWorld::Half, 0); } bool Near(FVector& P, float R) const; bool Line(const FVector& A, const FVector& B) const;
	bool Fine(const FVector& A, const FVector& B, TArray<FVector>& O, bool bVeh = false); bool Far(const FVector& A, const FVector& B, TArray<FVector>& O, bool bVeh = false);
private:
	static constexpr int32 WN = 320; TArray<float> Gs; TArray<int32> From; TArray<uint32> Stamp; uint32 Cur = 0; TArray<float> CG; TArray<int32> CF;
};
enum class EGoal : uint8 { None, Loot, Zone, Roam, Investigate, Fight, Cover, Heal, Flee, Vehicle, Drive, Hold };
struct FSalBot
{
	TWeakObjectPtr<ASalSoldier> S; float Skill = 0.5f, Aggro = 0.5f, Next = 0; EGoal Goal = EGoal::None; FVector Dest = FVector::ZeroVector; TArray<FVector> Path, Route; int32 Pi = 0, Ri = 0; float Repath = 0, GoalT = 0, Stuck = 0; FVector LastP = FVector::ZeroVector; int32 Item = -1, Items = 0; TSet<int32> Skip;
	TWeakObjectPtr<ASalSoldier> Tgt; FVector Seen = FVector::ZeroVector, SeenV = FVector::ZeroVector; float SeenT = -100, Aware = 0, React = 0; TWeakObjectPtr<ASalSoldier> Cand; bool bLos = false; FVector AimErr = FVector::ZeroVector, AimVel = FVector::ZeroVector; float Track = 0, BurstT = 0, PauseT = 0; int32 BurstN = 0; float StrafeT = 0, Strafe = 0; FVector CoverP = FVector::ZeroVector; bool bPeek = false; float PeekT = 0; FVector2D Land; float FragCd = 5, LookT = 0; FRotator Look = FRotator::ZeroRotator; TWeakObjectPtr<ASalVehicle> Veh; float VehT = 0; TArray<FVector> In; int32 Ii = 0; bool bInside = false; float Orbit = 0; int32 Style = 0; float Jitter = 0; float NoLoot = 0; float Phase = 0; bool bDown = false, bThen = false; float InJ = 0, InS = 0; FVector InP = FVector::ZeroVector;
};
UCLASS()
class ASalBots : public AActor
{
	GENERATED_BODY()
public:
	ASalBots(); virtual void Tick(float Dt) override; void Prepare(TSharedPtr<FSalWorld> W); void Start(ASalMatch* M); FVector2D PickLanding(int32 i, const FVector2D& A, const FVector2D& B, FRandomStream& R); void OnDeath(ASalSoldier* S, ASalSoldier* K); void Reveal(ASalSoldier* By); FSalNav Nav; TArray<FSalBot> Bs; float MsThink = 0; double LandErr = 0; int32 LandN = 0, NUp = 0, NDown = 0, NStuck = 0, NLate = 0, NFine = 0, NFar = 0; float MsPeak = 0; bool bFreeze = false;
private:
	TWeakObjectPtr<ASalMatch> M; TSharedPtr<FSalWorld> W; float Now = 0; int32 Budget = 0; int32 Rr = 0; TArray<int32> PoiLoad; bool Sight(const ASalSoldier* A, const ASalSoldier* B, bool bCount = true);
	void Think(FSalBot& B, float Dt); void Percept(FSalBot& B, float Dt); void Decide(FSalBot& B); void Act(FSalBot& B, float Dt); void Combat(FSalBot& B, float Dt, FVector& Wish, bool& bRun); void Go(FSalBot& B, const FVector& P, EGoal G); bool Follow(FSalBot& B, FVector& Wish, float Dt); void Turn(FSalBot& B, const FVector& To, float Dt, float Rate); bool FindCover(FSalBot& B, const FVector& From, FVector& O); bool FindLoot(FSalBot& B, float R); void Drive(FSalBot& B, float Dt); void AirPilot(FSalBot& B, ASalVehicle* V, float Dt); void Sky(FSalBot& B, float Dt); bool Indoor(FSalBot& B, const FVector& Dst); void Bark(FSalBot& B, const TCHAR* N, float P);
};
