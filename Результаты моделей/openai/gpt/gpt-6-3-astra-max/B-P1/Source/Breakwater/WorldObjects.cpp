#include "Match.h"
void FMatch::AddWall(FWall Wall)
{
    int Id=Walls.Add(Wall);
    auto& Box=Wall.Box;
    for(int j=Cell(Box.Min.Y);j<=Cell(Box.Max.Y);j++)for(int i=Cell(Box.Min.X);i<=Cell(Box.Max.X);i++)
        Spatial[i+Blocks*j].Pieces.Add(Id);
}
void FMatch::CreateStructure(const FPad& Pad)
{
    TArray<FHarborPart> Parts;
    HarborArt::Make(Pad.Type,Rand.RandRange(10,900000),Parts);
    FTransform T(FRotator(0,Pad.Yaw,0),Pad.P);
    auto* M=Comp<FProc>();
    M->SetCanEverAffectNavigation(false);M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    M->SetRelativeTransform(T);
    int Id=Buildings.Add({M,Walls.Num(),Parts.Num(),Pad.Type});
    int j=0;
    for(auto& Part:Parts){
        Part.Geo.Build(M,Alloy,j);
        AddWall({Part.Bounds.TransformBy(T),Id,j,Part.HP,Part.bRoof,Part.bFloor});
        j++;
    }
    M->RegisterComponent();
    if(Pad.Type<=3){
        SpawnItem(T.TransformPosition(FVector(131,207,11)),Rand.RandRange(1,3));
        SpawnItem(T.TransformPosition(FVector(-178,-240,11)),Rand.RandRange(4,6));
    }
}
void FMatch::SpawnItem(FVector Pos,int Type)
{
    auto* M=Mesh(true);
    PickupModel[Type].Build(M,Alloy);
    M->SetWorldLocationAndRotation(Pos,FRotator(0,R(-80,80),0)); M->SetCullDistance(9800);
    Items.Add({Pos,Type,M});
}
void FMatch::MakeRig(FVector Pos,int Type,double Yaw)
{
    FRig& Rig=Rigs.AddDefaulted_GetRef();Rig.Type=Type;Rig.P=Pos;Rig.Yaw=Yaw;Rig.Rotation.Yaw=Yaw;
    Rig.Life=Type==0?325:Type==1?280:245;
    Rig.Root=Mesh();
    CastArt::Vehicle(Type,Type==0?1:0).Build(Rig.Root,Instrument);
    Rig.Root->SetWorldLocationAndRotation(Pos,FRotator(0,Yaw,0));
    if(Type!=1)for(int j=0;j<2;j++){
        Rig.Parts[j]=Mesh(true,Rig.Root);
        CastArt::Vehicle(Type,(Type==0?2:1)+j).Build(Rig.Parts[j],Instrument);
    }
}
