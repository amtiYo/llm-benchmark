#include "BattleCanvas.h"
#include "DynamicMeshBuilder.h"
#include "PrimitiveSceneProxy.h"
#include "SceneManagement.h"
#include "Materials/MaterialInterface.h"
#include "MaterialShared.h"
#include "RenderingThread.h"

class FBattleCanvasProxy final : public FPrimitiveSceneProxy
{
public:
    FCanvasPacket Frame;
    const FMaterialRenderProxy* Sheets[int32(ESheet::Count)]{};
    FMaterialRelevance Usage;
    explicit FBattleCanvasProxy(UBattleCanvas* Component)
     : FPrimitiveSceneProxy(Component), Frame(Component->Current), Usage(Component->GetMaterialRelevance(GetScene().GetShaderPlatform()))
    {
        for(int32 I=0;I<int32(ESheet::Count);++I)
            if(UMaterialInterface* Material=Component->GetMaterial(I))
                Sheets[I]=Material->GetRenderProxy();
    }
    SIZE_T GetTypeHash() const override
    {
        static size_t Identifier;
        return reinterpret_cast<SIZE_T>(&Identifier);
    }
    uint32 GetMemoryFootprint() const override { return sizeof(*this)+GetAllocatedSize(); }
    bool CanBeOccluded() const override { return false; }
    FPrimitiveViewRelevance GetViewRelevance(const FSceneView* View) const override
    {
        FPrimitiveViewRelevance What;
        What.bDrawRelevance=IsShown(View);
        What.bDynamicRelevance=true;
        What.bRenderInMainPass=ShouldRenderInMainPass();
        What.bShadowRelevance=false;
        Usage.SetPrimitiveViewRelevance(What);
        return What;
    }
    void GetDynamicMeshElements(const TArray<const FSceneView*>& Views,const FSceneViewFamily& Family,
        uint32 VisibilityMap,FMeshElementCollector& Collector) const override
    {
        if(!Frame) return;
        FDynamicMeshBuilderSettings Config;
        Config.CastShadow=false;
        Config.bDisableBackfaceCulling=true;
        Config.bReceivesDecals=false;
        Config.bUseSelectionOutline=false;
        for(int32 ViewIndex=0;ViewIndex<Views.Num();++ViewIndex)
        {
            if(!(VisibilityMap&(1u<<ViewIndex))) continue;
            const auto* View=Views[ViewIndex];
            if(View->bIsSceneCapture || View->bIsReflectionCapture) continue;
            for(int32 I=0;I<int32(ESheet::Count);++I)
            {
                const auto& Batch=Frame->Atlas[I];
                if(Batch.IsEmpty() || !Sheets[I]) continue;
                FDynamicMeshBuilder Mesh(View->GetFeatureLevel(),3);
                Mesh.ReserveVertices(Batch.Num()*4);
                Mesh.ReserveTriangles(Batch.Num()*2);
                for(const auto& Face:Batch)
                {
                    int32 Start=0;
                    for(int K=0;K<4;++K)
                    {
                        FDynamicMeshVertex V(Face.Point[K]);
                        V.Color=Face.Color;
                        V.TextureCoordinate[0]=FVector2f(K&1,K>>1);
                        V.TextureCoordinate[1]=Face.Tile;
                        V.TextureCoordinate[2]=Face.Gain;
                        const int32 At=Mesh.AddVertex(V);
                        if(!K) Start=At;
                    }
                    Mesh.AddTriangle(Start,Start+1,Start+2);
                    Mesh.AddTriangle(Start+2,Start+1,Start+3);
                }
                Mesh.GetMesh(FMatrix::Identity,Sheets[I],SDPG_World,Config,nullptr,ViewIndex,Collector);
            }
        }
    }
};

FPrimitiveSceneProxy* UBattleCanvas::CreateSceneProxy()
{
    return new FBattleCanvasProxy(this);
}
FBoxSphereBounds UBattleCanvas::CalcBounds(const FTransform& LocalToWorld) const
{
    return FBoxSphereBounds(FBox(FVector(-726000,-726000,-2500),FVector(726000,726000,97500)));
}
void UBattleCanvas::Submit(FCanvasPacket Next)
{
    Current=Next;
    auto* Proxy=static_cast<FBattleCanvasProxy*>(GetSceneProxy());
    if(!Proxy) return;
    ENQUEUE_RENDER_COMMAND(BattleCanvasSwap)(
        [Proxy,Next=MoveTemp(Next)](FRHICommandListImmediate&) mutable { Proxy->Frame=MoveTemp(Next); });
}
