#include "Effects.h"
#include "Raid.h"
#include "Engine/StaticMesh.h"

using namespace BW;

// A collapse releases the assembled bays, panels and fittings under gravity.
// The initial failure propagates through the connections at neighbouring
// points. The resulting dust originates where the moving pieces strike.
void FCombatVisuals::Fold(int32 PartId,FVector Source)
{
    auto& Field=R->Field;
    auto& Piece=Field.Pieces[PartId];
    auto& Structure=Field.Buildings[Piece.Structure];
    const auto& Group=Field.Groups[Piece.Stamp.Batch];
    FVector To=Structure.Center-R->Eye;
    const float Distance=To.Size();
    if(Distance>43500 || !Group.Primitive || !Group.Primitive->GetStaticMesh() || Falls.Num()>=189) return;
    if((To|R->Look.Vector())< -Structure.Half.Size()*1.41) return;
    const auto& Base=Field.Pose(Piece.Stamp);
    const auto Bounds=Group.Primitive->GetStaticMesh()->GetBounds();
    const float Radius=Bounds.SphereRadius*Base.GetMaximumAxisScale();
    if(Radius<56 || Radius<Distance*.0042f) return;
    FVector Center=Base.TransformPosition(Bounds.Origin);
    const auto Away=(Center-Source).GetSafeNormal2D();
    const auto Inward=(Structure.Center-Center).GetSafeNormal2D();
    const auto Wind=(Away*.54+Inward*Range(.14,.81)+Toss()*.41).GetSafeNormal2D();
    float Pile=Structure.Center.Z-Structure.Half.Z;
    float Height=FMath::Max(float(Center.Z)-Pile-68.f,81.f);
    auto& F=Falls.AddDefaulted_GetRef();
    F.Mark=Piece.Stamp;
    F.Center=Center;
    F.Radius=Radius;
    F.Velocity=Wind*Range(39,180)-Up(Range(16,87));
    if(Radius<109) F.Velocity+=Away*Range(5,101);
    F.Axis=((FVector::UpVector^Wind)+Toss()*.41).GetSafeNormal();
    F.Speed=Range(.36,1.4)*FMath::Clamp(274.f/Radius,.29f,1.92f);
    F.Start=R->Time+FMath::Clamp(float(FVector::Dist(Center,Source))*.000141f,.0f,.359f)+Range(0,.086);
    F.Contact=FMath::Clamp(float(FMath::Sqrt(Height/490.)),.24f,2.4f);
    // Keep a slot for the full flight. Changes to the brass and spray pools
    // must not force new mesh bindings on every moving piece of the facade.
    int Index=0;
    for(;Index<FallPool.Num();++Index) if(!FallPool[Index].Active) break;
    if(Index==FallPool.Num()) FallPool.AddDefaulted();
    F.Slot=Index;
    auto& Instance=FallPool[Index];
    if(!Instance.Mesh) Instance.Mesh=R->Prop(Group.Name,Group.Material,Base,nullptr,Radius>101);
    else
    {
        if(Instance.Model!=Group.Name) Instance.Mesh->SetStaticMesh(Group.Primitive->GetStaticMesh());
        Instance.Mesh->SetCastShadow(Radius>101);
        if(Instance.Skin!=Group.Material) Instance.Mesh->SetMaterial(0,Group.Material);
        Instance.Mesh->SetWorldTransform(Base);
        Instance.Mesh->SetVisibility(true);
    }
    Instance.Active=true;
    Instance.Model=Group.Name;
    Instance.Skin=Group.Material;
}
void FCombatVisuals::Collapse()
{
    for(int I=Falls.Num()-1;I>=0;--I)
    {
        auto& F=Falls[I];
        float Age=Time-F.Start;
        if(Age<0) continue;
        auto& Instance=FallPool[F.Slot];
        if(Age>=F.Contact+.34f)
        {
            Instance.Active=false;
            Instance.Mesh->SetVisibility(false);
            Falls.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        const float Duration=F.Contact;
        const float Touch=FMath::Min(Age,Duration);
        const float Sink=Ramp(Duration-.08f,Duration+.34f,Age);
        const auto& Original=R->Field.Pose(F.Mark);
        FTransform Final=Original;
        auto Pivot=F.Center+F.Velocity*Touch-Up(490*Touch*Touch+Sink*F.Radius*.74f);
        float Angle=F.Speed*FMath::Square(Touch)*.71f+Sink*.17f;
        auto Torque=FQuat(F.Axis,Angle);
        Final.SetRotation(Torque*Original.GetRotation());
        Final.SetTranslation(Pivot+Torque.RotateVector(Original.GetTranslation()-F.Center));
        Instance.Mesh->SetWorldTransform(Final);
        if(!F.Broken && Age>Duration-.1f)
        {
            F.Broken=true;
            if(F.Radius<113 || Dice.FRand()<.29) continue;
            const float Radius=FMath::Min(F.Radius,365.f);
            const FVector Velocity=F.Velocity*.84 + Toss()*108+Up(Range(88,209));
            auto& Fan=Puff(ESheet::Fleck,Pivot,Radius*1.41f,Range(.85f,2.99f),.7f);
            Fan.Motion=Velocity;
            Fan.Expand=Radius*1.65f;
            Fan.Hue=FColor(181,170,151);
            Fan.Light=.43;
            Fan.Damping=.75;
            Fan.Soft=.93;
            if(Dice.FRand()<.19f) Chips(Pivot,Up(1),1.04f,4,FColor(242,167,119));
        }
    }
}
