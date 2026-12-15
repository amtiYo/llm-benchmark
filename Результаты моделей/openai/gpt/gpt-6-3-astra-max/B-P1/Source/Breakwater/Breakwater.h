#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/HUD.h"
#include "Breakwater.generated.h"

class UCameraComponent;
class UFont;
struct FMatch;

UCLASS()
class ABreakwaterMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ABreakwaterMode();
    virtual void BeginPlay() override;
};

UCLASS()
class AIslander : public APawn
{
    GENERATED_BODY()
public:
    AIslander();
    virtual void Tick(float Dt) override;
    UPROPERTY() TObjectPtr<UCameraComponent> Lens;
    UPROPERTY() TObjectPtr<UTexture2D> Chart;
    UPROPERTY() TArray<TObjectPtr<UObject>> Bank;
    TSharedPtr<FMatch> Round;
};

UCLASS()
class AOverlayHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
    UPROPERTY() TObjectPtr<UFont> Title;
    UPROPERTY() TObjectPtr<UFont> Body;
    UPROPERTY() TObjectPtr<UFont> Mono;
};
