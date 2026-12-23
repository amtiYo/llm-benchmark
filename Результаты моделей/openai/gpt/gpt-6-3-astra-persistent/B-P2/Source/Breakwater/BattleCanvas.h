#pragma once
#include "CoreMinimal.h"
#include "Components/MeshComponent.h"
#include "BattleCanvas.generated.h"

// A frame of short-lived geometry. The game thread knows the exact camera,
// muzzle sockets and projectile paths. The render thread only needs the baked
// positions, lighting and flipbook indices. One draw per nonempty atlas.
enum class ESheet : uint8
{
    Scar, Wake, Signal, Smoke, Dust, Splash, Blast, Flame, Jet, Muzzle, Fleck, Sparks, Rain,
    Count
};
struct FCombatQuad
{
    FVector3f Point[4];
    FColor Color;
    FVector2f Tile,Gain;
    float Depth=0;
};
struct FCombatCanvas
{
    TArray<FCombatQuad> Atlas[int32(ESheet::Count)];
};
using FCanvasPacket=TSharedPtr<const FCombatCanvas,ESPMode::ThreadSafe>;

UCLASS(Transient)
class UBattleCanvas : public UMeshComponent
{
    GENERATED_BODY()
public:
    FCanvasPacket Current;
    void Submit(FCanvasPacket Next);
    virtual FPrimitiveSceneProxy* CreateSceneProxy() override;
    virtual FBoxSphereBounds CalcBounds(const FTransform& LocalToWorld) const override;
    virtual int32 GetNumMaterials() const override { return int32(ESheet::Count); }
};
