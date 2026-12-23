#include "StageSet.h"
#include "Raid.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"

int32 FStageSet::Batch(const FString& Name,UMaterialInterface* Material,int32 Cull,bool Shadow)
{
    const FString Key=FString::Printf(TEXT("%s_%d_%d_%d"),*Name,Material?Material->GetUniqueID():0,Cull,int32(Shadow));
    if(const int32* Found=GroupIds.Find(Key)) return *Found;
    int32 Id=Groups.AddDefaulted();
    FRenderGroup& G=Groups[Id];
    GroupIds.Add(Key,Id);
    G.Name=Name;
    G.Material=Material;
    G.Shadow=Shadow;
    G.CullDistance=Cull;
    return Id;
}

FStamp FStageSet::Place(int32 BatchId,const FTransform& Pose)
{
    auto& Group=Groups[BatchId];
    int32 Index=Group.Instances.Add(Pose);
    return FStamp{BatchId,Index};
}

void FStageSet::Assemble()
{
    int32 Count=0,Draws=0;
    for(auto& G:Groups)
    {
        if(G.Instances.IsEmpty()) continue;
        Count+=G.Instances.Num();
        ++Draws;
        bool Cluster=G.Instances.Num()>=78;
        G.Primitive=Cluster ?
            Raid->MakePart<UHierarchicalInstancedStaticMeshComponent>() :
            Raid->MakePart<UInstancedStaticMeshComponent>();
        auto* Part=G.Primitive;
        Raid->Configure(Part,G.Shadow);
        Part->SetStaticMesh(Raid->Model(G.Name));
        Part->SetMaterial(0,G.Material);
        Part->SetCullDistances(int32(G.CullDistance*.83f),G.CullDistance);
        if(Cluster)
            CastChecked<UHierarchicalInstancedStaticMeshComponent>(Part)->bAutoRebuildTreeOnInstanceChanges=false;
        Part->PreAllocateInstancesMemory(G.Instances.Num());
        Part->AddInstances(G.Instances,false,false,false);
        Part->RegisterComponent();
        if(Cluster)
            CastChecked<UHierarchicalInstancedStaticMeshComponent>(Part)->BuildTreeIfOutdated(false,true);
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | %d static instances in %d groups. %d pieces, %d collision volumes, %d structures"),
        Count,Draws,Pieces.Num(),Barriers.Num(),Buildings.Num());
}

void FStageSet::Remove(FStamp Stamp)
{
    if(!Stamp.Valid()) return;
    auto& G=Groups[Stamp.Batch];
    if(!G.Primitive) return;
    FTransform Transform=G.Instances[Stamp.Index];
    Transform.SetScale3D(FVector(.00001));
    Transform.AddToTranslation(FVector(0,0,-2800));
    Update(Stamp,Transform);
    if(auto* Added=G.Accessories.Find(Stamp.Index))
        for(FStamp Child:*Added) Remove(Child);
}

void FStageSet::Animate(const FVector& Eye,float Time)
{
    Parked(Eye);
    if(Escort.Hull>=0) Escort.Display(*this,Eye,Time);
    for(auto& L:Lamps)
    {
        const bool On=Sound(L.Power) && Sound(L.Socket) &&
            FVector::DistSquared(Eye,L.Bulb->GetComponentLocation())<L.Distance*L.Distance;
        if(L.Bulb->IsVisible()!=On) L.Bulb->SetVisibility(On);
    }
    for(int32 Id:DistantBlocks)
    {
        auto& Block=Buildings[Id];
        const float Detail=Block.Simple ? 24500.f:27100.f;
        const bool Wants=!Block.Damaged && FVector::DistSquared(Block.Center,Eye)>Detail*Detail;
        if(Block.Simple==Wants) continue;
        Block.Simple=Wants;
        if(Wants) Update(Block.Distant,Pose(Block.Distant));
        else Remove(Block.Distant);
        for(int32 Part:Block.Parts)
        {
            if(Part<Block.ProxyFirst || Part>=Block.ProxyEnd) continue;
            const auto& P=Pieces[Part];
            if(P.Broken || !P.Stamp.Valid()) continue;
            if(Wants) Remove(P.Stamp);
            else Update(P.Stamp,Pose(P.Stamp));
        }
    }
    for(const auto& Motion:Rotors) if(Sound(Motion.Piece))
    {
        const auto& Part=Pieces[Motion.Piece];
        FTransform Base=Pose(Part.Stamp);
        Base.ConcatenateRotation(FQuat(Motion.Axis,FMath::DegreesToRadians(Motion.Speed*Time)));
        Update(Part.Stamp,Base);
    }
}

void FStageSet::Update(FStamp Stamp,const FTransform& Next)
{
    auto& G=Groups[Stamp.Batch];
    if(!G.Primitive) return;
    G.Primitive->UpdateInstanceTransform(Stamp.Index,Next,false,false,true);
    if(!G.Pending)
    {
        Changed.Add(Stamp.Batch);
        G.Pending=true;
    }
}
void FStageSet::Flush()
{
    for(int32 Id:Changed)
    {
        FRenderGroup& G=Groups[Id];
        G.Pending=false;
        if(auto* Tree=Cast<UHierarchicalInstancedStaticMeshComponent>(G.Primitive))
            Tree->BuildTreeIfOutdated(true,false);
        G.Primitive->MarkRenderStateDirty();
    }
    Changed.Reset();
}

int32 FStageSet::Piece(FStamp Stamp,EStuff Type,float Health,int32 Building,bool Bearing)
{
    int32 Id=Pieces.AddDefaulted();
    FPiece& P=Pieces[Id];
    P.Stamp=Stamp;
    P.Type=Type;
    P.Health=Health;
    P.Structure=Building;
    P.Bearing=Bearing;
    if(Building>=0)
    {
        Buildings[Building].Parts.Add(Id);
        if(Bearing) ++Buildings[Building].Supports;
    }
    return Id;
}

int32 FStageSet::Box(int32 Part,const FVector& Center,const FVector& HalfSize,float Yaw,float Rise)
{
    const int32 Id=Barriers.AddDefaulted();
    FBarrier& B=Barriers[Id];
    FPiece& P=Pieces[Part];
    if(!P.Count) P.First=Id;
    check(P.First+P.Count==Id);
    ++P.Count;
    B.Center=Center;
    B.Half=HalfSize;
    B.Piece=Part;
    B.RampZ=Rise;
    FMath::SinCos(&B.S,&B.C,FMath::DegreesToRadians(Yaw));
    float XHalf=HalfSize.X*FMath::Abs(B.C)+HalfSize.Y*FMath::Abs(B.S);
    float YHalf=HalfSize.Y*FMath::Abs(B.C)+HalfSize.X*FMath::Abs(B.S);
    int32 LoX=Cell(Center.X-XHalf),HiX=Cell(Center.X+XHalf),HiY=Cell(Center.Y+YHalf);
    for(int32 Y=Cell(Center.Y-YHalf);Y<=HiY;++Y)
    for(int32 X=LoX;X<=HiX;++X) Hash[GridId(X,Y)].Add(Id);
    return Id;
}
int32 FStageSet::Solid(int32 BatchId,FTransform Pose,FVector Size,EStuff Type,float Health,int32 Building,bool Bearing)
{
    int32 Id=Piece(Place(BatchId,Pose),Type,Health,Building,Bearing);
    Box(Id,Pose.TransformPosition(FVector(0,0,Size.Z*.5)),Size*Pose.GetScale3D()*.5,Pose.Rotator().Yaw);
    return Id;
}
void FStageSet::CastShade(FVector P,float Radius,float Height)
{
    Raid->Island.Shade(P,Radius*.77f,.56f);
    FVector D=-Raid->Sky.Sun;
    D.Z=0;
    D*=Height/FMath::Max(.37,Raid->Sky.Sun.Z);
    const int32 N=FMath::Clamp(FMath::CeilToInt(D.Size()/Radius*1.6),1,12);
    for(int32 I=0;I<=N;I++)
        Raid->Island.Shade(P+D*(double(I)/N),1.08f*Radius,.695f,true);
}
void FStageSet::Build(FRaid& Match)
{
    Raid=&Match;
    Stream.Initialize(Raid->Seed^0x78F06);
    Pieces.Reserve(40000);
    Barriers.Reserve(38000);
    Hash.SetNum(Bins*Bins);
    Forest();
    Stones();
    Districts();
    if(Match.Sky.Dim() && !Match.League) ShoreLighting();
    Assemble();
    if(Escort.Hull>=0) Remove(Escort.Distant);
    for(int32 Id:DistantBlocks) Remove(Buildings[Id].Distant);
    Grass=Raid->Surface(TEXT("Herb"));
    Meadows.SetNum(81);
    for(int32 K=0;K<6;++K) Raid->Model(FString::Printf(TEXT("Herb%d"),K));
}
