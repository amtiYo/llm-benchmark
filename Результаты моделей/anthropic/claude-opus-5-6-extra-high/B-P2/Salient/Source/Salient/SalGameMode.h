#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "SalWorldGen.h"
#include "SalGameMode.generated.h"
class USalTerrainComponent; class ASalSky; class ASalIsland;

UENUM() enum class ESalPhase : uint8 { Menu, Generating, Plane, Playing, Over };

/** Match director. */
UCLASS()
class ASalGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	ASalGameMode(); virtual void BeginPlay() override; virtual void Tick(float Dt) override; virtual void InitGame(const FString& M, const FString& O, FString& E) override;
	static ASalGameMode* Get(const UObject* C);
	void GenerateIsland(int32 Seed); void NewMatch(); void Begin(bool bSkipPlane = false); float WaterZ(const FVector& P) const; static bool bAuto; static int32 NextSeed; bool bPending = false; float MenuT = 0, Fade = 1; int32 MenuShot = 0; int32 Stage = -1; void Quality(int32 Q); int32 QSet = -1; void SetGas(const FVector2D& C, float R);
	ESalPhase Phase = ESalPhase::Menu; TSharedPtr<FSalWorld> W; float LoadProgress = 0; FString LoadText;
	UPROPERTY() TObjectPtr<ASalIsland> Island; UPROPERTY() TObjectPtr<ASalSky> Sky;
	TFunction<void()> OnIslandReady;
private:
	TFuture<void> GenJob; bool bGenerating = false; void FinishIsland(); void Menu(float Dt); float Amp = 0.4f;
};

/** Holds everything generated for a match (terrain, buildings, foliage, water). */
UCLASS()
class ASalIsland : public AActor
{
	GENERATED_BODY()
public:
	ASalIsland(); UPROPERTY() TObjectPtr<USalTerrainComponent> Terrain; TSharedPtr<FSalWorld> W;
	void Build(TSharedPtr<FSalWorld> InW); void Ocean(); UPROPERTY() TObjectPtr<class UStaticMeshComponent> Sea; UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> SeaM;
};
