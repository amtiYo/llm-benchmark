#pragma once
#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "ForgeCommandlet.generated.h"

/** Bakes authored geometry and custom shader graphs into ordinary cooked Unreal assets. */
UCLASS()
class UForgeCommandlet : public UCommandlet
{
    GENERATED_BODY()
public:
    UForgeCommandlet();
    virtual int32 Main(const FString& Params) override;
};
