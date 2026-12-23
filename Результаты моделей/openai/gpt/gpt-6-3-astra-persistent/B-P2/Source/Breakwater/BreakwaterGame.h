#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/HUD.h"
#include "BreakwaterGame.generated.h"

class UCameraComponent;
class FRaid;

UCLASS()
class ABreakwaterGame : public AGameModeBase
{
    GENERATED_BODY()
public:
    ABreakwaterGame();
};

UCLASS()
class AOperatorPawn : public APawn
{
    GENERATED_BODY()
public:
    AOperatorPawn();
    UPROPERTY() TObjectPtr<UCameraComponent> Eyes;
    UPROPERTY() TArray<TObjectPtr<UObject>> Resources;
    TSharedPtr<FRaid> Game;

    virtual void BeginPlay() override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void Tick(float DeltaSeconds) override;
};

UCLASS()
class AFieldDisplay : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
