#include "Effects.h"
#include "Raid.h"
#include "Engine/StaticMesh.h"
#include "../../Art/Rubble/Rubble.inl"
#include "../../Art/World/Remains.inl"

using namespace BW;
namespace BuildingDebris
{
inline const BWRubble::FDebris& Unit(int32 K)
{
    return K<8?BWRubble::Piles[K]:BWRemains::Ruins[K-8];
}
}
void FCombatVisuals::LoadDebris()
{
    for(auto& Chunk:BWRubble::Chunks) R->Model(Chunk.Name);
    for(int K=0;K<FleetKinds;++K) R->Model(FleetWreck(K).Fragment);
    static_assert(BWRubble::PileCount+UE_ARRAY_COUNT(BWRemains::Ruins)==UE_ARRAY_COUNT(PileBatch));
    auto& Field=R->Field;
    auto* Skin=R->Equipment(TEXT("Rubble"));
    for(int I=0;I<UE_ARRAY_COUNT(PileBatch);++I)
    {
        const auto& Heap=BuildingDebris::Unit(I);
        PileBatch[I]=Field.Batch(Heap.Name,Skin,31100,true);
        auto& Group=Field.Groups[PileBatch[I]];
        if(Group.Primitive) continue;
        Group.Primitive=R->MakePart<UInstancedStaticMeshComponent>();
        R->Configure(Group.Primitive,true);
        Group.Primitive->SetStaticMesh(R->Model(Heap.Name));
        Group.Primitive->SetMaterial(0,Skin);
        Group.Primitive->SetCullDistances(26400,31100);
        Group.Primitive->RegisterComponent();
    }
}
void FCombatVisuals::Launch(int32 Variant,FVector P,FVector V,float Scale)
{
    if(Fragments.Num()>=87) return;
    const auto& Bit=BWRubble::Chunks[Variant];
    auto& Object=Fragments.AddDefaulted_GetRef();
    Object.Model=Bit.Name;
    Object.Pos=P;
    Object.Motion=V;
    Object.Attitude=FQuat(Toss(),Range(0,UE_PI));
    Object.Spin=Toss()*Range(4,17);
    Object.Born=Time;
    Object.Size=Scale;
    Object.Radius=Bit.Radius*Scale*.47;
    Object.Height=Bit.Size.Z*Scale*.41f;
    Object.Life=Range(3.35,7.77);
}
void FCombatVisuals::Fracture(const FImpulse& Event)
{
    const FVector P=Event.Pos;
    const float Distance=FVector::Dist(P,Eye);
    auto& Field=R->Field;
    if(Event.Kind==EBeat::Explosion)
    {
        if(Distance<19500 && FMath::Abs(P.Z-R->Island.Ground(P))<206)
            for(int K=0;K<9;++K)
            {
                auto Q=Toss();
                Q.Z=FMath::Abs(Q.Z)*.82+.41;
                Launch(Pick(0,1),P+Q*64,Q*Range(416,931),Range(.53,1.08));
            }
        return;
    }
    if(Event.Kind==EBeat::Collapse)
    {
        if(!Field.Buildings.IsValidIndex(Event.Type)) return;
        const auto& House=Field.Buildings[Event.Type];
        if(House.Fabric) return;
        const auto O=House.Center-Up(House.Half.Z);
        const auto Ax=East(House.Yaw);
        const auto Ay=Right(Ax);
        const int M=FMath::Clamp(FMath::RoundToInt(House.Half.X/123),3,9);
        const int N=FMath::Clamp(FMath::RoundToInt(House.Half.Y/124),3,9);
        for(int I=0;I<M;++I)
        for(int J=0;J<N;++J)
        {
            if(Settling.Num()>163) continue;
            bool Edge=(I==0 || J==0 || I==M-1 || J==N-1);
            FVector T=O+Ax*House.Half.X*(2.f*(I+Range(.17,.83f))/M-1)+Ay*House.Half.Y*(2.f*(J+Range(.13,.87f))/N-1);
            const bool Core=!Edge && ((I+J)%2==0 || Dice.FRand()<.24f);
            int32 Variant=Core?Pick(8,11):Pick(0,7);
            float Angle=House.Yaw+Range(-37,37)+90*Pick(0,3);
            float Span=Sat((House.Half.Z-183)/311);
            float Scale=Core?Range(.82f,1.16f)*(.79f+.25f*Span):Range(1.03f,1.42f);
            Settling.Add({T+Up(34),Time+Range(.41f,1.23f)+(Core?.38f:0.f),Angle,Scale,Variant});
            if(Edge && Dice.FRand()<.64f)
            {
                auto Q=T+(T-O).GetSafeNormal2D()*Range(124,239);
                Settling.Add({Q+Up(55),Time+Range(.42f,1.17f),Angle+Range(32,100),Range(.53f,.96f),Pick(0,7)});
            }
            if(Distance<23800)
            {
                auto Velocity=(T-O).GetSafeNormal2D()*Range(197,471)+Up(Range(169,562));
                Launch(Pick(0,8),T+Up(Range(110,House.Half.Z*1.94)),Velocity,Range(1.11,2.1));
            }
        }
        return;
    }
    if(Distance>32900 || !Field.Pieces.IsValidIndex(Event.Surface)) return;
    const auto& Piece=Field.Pieces[Event.Surface];
    if(Piece.Type==EStuff::Glass || Piece.Type==EStuff::Cloth || Piece.Type==EStuff::Shrub) return;
    for(int Batch:PileBatch) if(Piece.Stamp.Batch==Batch) return;
    int A=0,B=3,Heap=Pick(0,1);
    switch(Piece.Type)
    {
        case EStuff::Tree:
        case EStuff::Timber:
        case EStuff::Plank: A=9;B=10;Heap=5;break;
        case EStuff::Wheel:
        case EStuff::Metal: A=11;B=13;Heap=Pick(6,7);break;
        case EStuff::Plaster: A=4;B=5;Heap=2;break;
        case EStuff::Stone: A=B=6;Heap=3;break;
        case EStuff::Roof: A=7;B=8;Heap=4;break;
        default: break;
    }
    float Size=Piece.Count?Field.Barriers[Piece.First].Half.Size():20;
    bool Major=Size>157;
    if(Piece.Count && Major && Piece.Structure>=0 && !Field.Buildings[Piece.Structure].Fallen &&
        Settling.Num()<96 && (Piece.Bearing || Dice.FRand()<.38f))
    {
        auto Position=Field.Barriers[Piece.First].Center;
        Position+=Event.Normal*48;
        Settling.Add({Position,Time+Range(.32,.68),Range(0,360),Range(.56,.86),Heap});
    }
    const int Count=Major?Pick(5,9):Pick(2,5);
    for(int I=0;I<Count;++I)
    {
        FVector Q=Toss();
        float Scale=Range(.44,Major?1.38:.97);
        auto Velocity=(Event.Normal*.63f+Q*.87f)*Range(186,625)*Event.Strength;
        Velocity.Z=Velocity.Z*.5+Range(143,355);
        Launch(Pick(A,B),P+Q*FMath::Min(82.f,Size*.35f)+Event.Normal*18,Velocity,Scale);
    }
}
void FCombatVisuals::Rubble(FRubbleBed Heap)
{
    auto& Field=R->Field;
    auto& Group=Field.Groups[PileBatch[Heap.Type]];
    const auto& Data=BuildingDebris::Unit(Heap.Type);
    if(Group.Instances.Num()>220 || !Group.Primitive) return;
    FVector Point=Heap.Point;
    int Below=-1;
    const float Height=Field.Floor(Point,14,Point.Z+26,&Below);
    if(Height<1 || FMath::Abs(Point.Z-Height)>1910) return;
    bool Heavy=Heap.Type>=8;
    if(Below>=0)
        for(int Id:PileBatch) if(Id==Field.Pieces[Below].Stamp.Batch && !Heavy) return;
    if(Heavy)
    {
        for(const auto& S:R->Troops) if(!S.Dead && S.Vehicle<0 && FVector::DistSquared2D(S.Feet,Point)<165*165)
            return;
    }
    Point.Z=Height-3;
    float H=FMath::Min(float(Data.Size.Z*(Heavy?.91:.94)*Heap.Size),Heavy?162.f:57.f);
    FVector Scale(Heap.Size,Heap.Size,H/Data.Size.Z);
    auto Turn=FRotator(0,Heap.Yaw,0).Quaternion();
    if(Below<0) Turn=FQuat::FindBetweenNormals(FVector::UpVector,R->Island.Normal(Point))*Turn;
    const FTransform Pose(Turn,Point,Scale);
    auto Stamp=Field.Place(PileBatch[Heap.Type],Pose);
    Group.Primitive->AddInstance(Pose);
    // Stacked material covers the footprint, with a step low enough to cross
    // on foot. Further shelling can break the rubble up again.
    int Id=Field.Piece(Stamp,Data.Surface,Heavy?391.f:184.f);
    FVector Half=Data.Size*Scale*FVector(.267,.24,Heavy?.38:.30);
    Field.Box(Id,Point+Up(Half.Z),Half,Heap.Yaw);
    if(Heavy)
    {
        Field.Box(Id,Point+Up(14),FVector(Half.X*1.41,Half.Y*1.34,14),Heap.Yaw);
        R->Trails.Invalidate(Point,Heap.Size*Data.Radius);
    }
    for(auto& Store:R->Stock.Items)
        if(FVector::DistSquared(Store.Point,Point)<Data.Radius*Data.Radius*Scale.X*Scale.X)
        {
            Store.Landing=true;
            Store.Point.Z=FMath::Max(Store.Point.Z,double(Point.Z+H+6));
        }
}
void FCombatVisuals::Debris(float Dt)
{
    for(int I=Settling.Num()-1;I>=0;--I) if(Time>=Settling[I].Due)
    {
        Rubble(Settling[I]);
        Settling.RemoveAtSwap(I,1,EAllowShrinking::No);
    }
    for(auto& Car:R->Fleet.List)
    {
        if(!Car.Wreck || Time-Car.LostAt>1 || Detached.Contains(Car.Id)) continue;
        Detached.Add(Car.Id);
        if(FVector::DistSquared(Eye,Car.Pos)>39500.*39500.) continue;
        const auto& Piece=FleetWreck(Car.Kind());
        FSliver& Part=Fragments.AddDefaulted_GetRef();
        Part.Model=Piece.Fragment;
        Part.Pos=Car.World(Piece.Launch);
        Part.Motion=Car.Velocity*.82+(Part.Pos-Car.Pos).GetSafeNormal2D()*Range(345,622)+Up(Range(714,1185));
        Part.Spin=Toss()*Range(4,9);
        Part.Attitude=Car.Rotation.Quaternion();
        Part.Born=Time;
        Part.Life=Range(19,31);
        Part.Radius=Piece.Half.GetMin();
        Part.Height=Part.Radius*.91;
        Part.Chassis=true;
        Part.Atlas=FleetAtlas(Car.Kind());
    }
    for(int I=Fragments.Num()-1;I>=0;--I)
    {
        auto& Q=Fragments[I];
        const float Age=Time-Q.Born;
        if(Age>.018f && !Q.Rest)
        {
            const float Step=FMath::Min(Age,Dt);
            FVector To=Q.Pos+Q.Motion*Step-Up(492*Step*Step);
            Q.Motion.Z-=984*Step;
            Q.Motion*=1.f-.146f*Step;
            Q.Attitude=FQuat(Q.Spin.GetSafeNormal(),Q.Spin.Size()*Step)*Q.Attitude;
            FSurfaceHit Hit;
            if(R->Field.Sweep(Q.Pos,To,Hit,Q.Radius))
            {
                const auto N=Hit.Normal;
                To=Hit.Point+N*.86;
                float W=Q.Motion|N;
                Q.Motion=(Q.Motion-N*W*1.41f)*.64;
                Q.Spin*=.66f;
                if(++Q.Bounces>3 || (W> -175 && N.Z>.5 && Q.Motion.SizeSquared()<137*137))
                {
                    Q.Rest=true;
                    To.Z=R->Field.Floor(To,3,To.Z+3)+Q.Height;
                    Q.Attitude=FRotator(0,Q.Attitude.Rotator().Yaw,Q.Chassis?86:0).Quaternion();
                }
                else if(W< -260 && N.Z>.5)
                {
                    auto& Dust=Puff(ESheet::Fleck,To,47,.41,.42);
                    Dust.Expand=73;
                    Dust.Light=.44;
                    Dust.Hue=FColor(181,166,153);
                    Dust.Motion=Q.Motion*.21+Up(38);
                }
            }
            Q.Pos=To;
        }
        float D=FVector::Dist(Eye,Q.Pos);
        if(Age>=Q.Life || Q.Pos.Z< -83 || D>(Q.Chassis?47500:22700))
        {
            Fragments.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        if(((Q.Pos-Eye)|Forward)<-154 || D>Q.Radius*Focal*1.8) continue;
        const float Scale=Q.Size*(1-Ramp(Q.Life-.46f,Q.Life,Age));
        Place(Q.Model,R->Equipment(Q.Atlas),FTransform(Q.Attitude,Q.Pos,FVector(Scale)),D<5190);
    }
}
