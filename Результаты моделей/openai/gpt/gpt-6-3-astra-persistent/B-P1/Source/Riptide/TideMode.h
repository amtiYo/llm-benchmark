#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/Pawn.h"
#include "TideMode.generated.h"

namespace Tide { struct FMatch; }

UCLASS()
class ATideMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ATideMode();
};

UCLASS()
class ATideHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
    UCanvas* Surface() const { return Canvas; }
};

UCLASS()
class ATidePawn : public APawn
{
    GENERATED_BODY()
public:
    ATidePawn();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
    virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;
    Tide::FMatch* Game = nullptr;

    UPROPERTY(Transient)
    TArray<TObjectPtr<UObject>> Resources;
};
