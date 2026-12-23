#pragma once

#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "IslandImportCommandlet.generated.h"

/** Incremental offline converter for the authored mesh, texture and material sources. */
UCLASS()
class UIslandImportCommandlet : public UCommandlet
{
    GENERATED_BODY()
public:
    UIslandImportCommandlet();
    virtual int32 Main(const FString& Params) override;
};
