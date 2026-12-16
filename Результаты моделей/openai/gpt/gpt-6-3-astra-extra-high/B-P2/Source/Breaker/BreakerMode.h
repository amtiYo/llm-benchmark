#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "BreakerMode.generated.h"

struct FMatch;
UCLASS()
class ABreakerMode : public AGameModeBase
{
 GENERATED_BODY()
public:
 ABreakerMode();
 virtual void BeginPlay() override;
 virtual void Tick(float dt) override;
 virtual void EndPlay(const EEndPlayReason::Type reason) override;
 UPROPERTY() TArray<TObjectPtr<UObject>> Bank;
 FMatch* Game=nullptr;
};

UCLASS()
class AFieldHUD : public AHUD
{
 GENERATED_BODY()
public:
 virtual void DrawHUD() override;
};
