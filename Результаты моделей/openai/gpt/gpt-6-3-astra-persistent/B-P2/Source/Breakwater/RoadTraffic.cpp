#include "District.h"
#include "Raid.h"
#include "../../Art/Motor/Civilian.inl"

using namespace BW;

namespace ParkingLane
{
    // Match the four contact patches to the road camber and gradient.
    FTransform Bed(const FIsland& I,const FPlan& P,const BWCivil::FData& Data)
    {
        const double A=Data.Box[2].Center.X;
        const double B=Data.Box[4].Center.X;
        const double W=Data.Box[3].Center.Y;
        const double L0=I.Ground(P.At(A,-W)), R0=I.Ground(P.At(A,W));
        const double L1=I.Ground(P.At(B,-W)), R1=I.Ground(P.At(B,W));
        float Grade=FMath::Clamp(.5*(L1+R1-L0-R0)/(B-A),-.59,.59);
        float Camber=FMath::Clamp(.25*(L0-R0+L1-R1)/W,-.47,.47);
        FVector O=P.O;
        double Z=.5*(L0+R0)-Grade*A;
        O.Z=FMath::Max(Z,double(I.Ground(P.O))-23);
        return FTransform(FRotator(FMath::RadiansToDegrees(FMath::Atan(Grade)),P.Angle,
            FMath::RadiansToDegrees(FMath::Atan(Camber))),O);
    }
    void Shape(FStageSet& Set,int32 Piece,const FTransform& Pose,const BWCivil::FData& Body,bool UpdateOnly)
    {
        double Grade=FMath::Tan(FMath::DegreesToRadians(Pose.Rotator().Pitch));
        for(int I=0;I<Body.NumBoxes;++I)
        {
            const auto& Box=Body.Box[I];
            const FVector Pivot=Pose.TransformPosition(Box.Center);
            float RampZ=I<2?Grade:0;
            if(!UpdateOnly)
                Set.Box(Piece,Pivot,Box.Extent,Pose.Rotator().Yaw,RampZ);
            else
            {
                auto& Bound=Set.Barriers[Set.Pieces[Piece].First+I];
                Bound.Center=Pivot;
                Bound.Half=Box.Extent;
                Bound.RampZ=RampZ;
            }
        }
    }
}

int32 FCivilWorks::Abandoned(const FPlan& P,int Kind,int Livery,bool Burnt)
{
    // This independent random stream keeps the village plan stable when
    // changing the traffic mix. No two estates need the same parked cars.
    FRandomStream Lot((I.Seed^0x73afd2)+Set.RoadFleet.Num()*1833);
    if(Kind<0) Kind=Lot.FRand()<.22?BWCivil::Pickup:Lot.RandRange(0,1);
    if(Livery<0) Livery=Lot.FRand()<.24?2:Lot.RandRange(0,1);
    auto Spec=(Kind==BWCivil::Van && Livery==3)?BWCivil::Utility(Burnt):BWCivil::Spec(Kind,Livery,Burnt);
    auto* Alloy=Raid.Equipment(TEXT("MotCivil"));
    FTransform Pose=ParkingLane::Bed(I,P,Spec);
    auto Stamp=[&](const TCHAR* Name,int32 Limit)
    {
        return Set.Place(Set.Batch(Name,Alloy,Limit),Pose);
    };
    float Resistance=Kind>=BWCivil::Bus?544.f:Kind>=BWCivil::Pickup?394.f:301.f;
    FStamp Close=Stamp(Spec.Body,27500);
    float HP=Burnt?-1.f:Resistance*(Livery==2?.59f:1.f);
    const int32 Piece=Set.Piece(Close,Burnt?EStuff::Metal:EStuff::Fuel,HP);
    auto& Car=Set.RoadFleet.Add(Piece);
    Car.Kind=Kind;
    Car.Burnt=Burnt;
    Car.Capacity=Resistance;
    Car.Model[Burnt?2:0]=Close;
    Car.Model[Burnt?3:1]=Stamp(Spec.Low,81200);
    if(!Burnt)
    {
        Car.Model[2]=Stamp(Spec.Wreck,27500);
        Car.Model[3]=Stamp(Spec.WreckLow,81200);
    }
    if(Burnt && Lot.FRand()<.16) Car.LostAt=Lot.FRandRange(-24,-3);
    Car.Smoke=Pose.TransformPosition(Spec.Smoke);
    Car.Heat=Pose.TransformPosition(Spec.Heat);
    ParkingLane::Shape(Set,Piece,Pose,Spec,false);
    for(int K=-1;K<=1;++K)
        Set.CastShade(P.At(K*.31*Spec.Size.X,0),Spec.Size.Y*.85,Spec.Size.Z*.77);
    return Piece;
}

void FStageSet::Parked(const FVector& Eye)
{
    for(auto& Pair:RoadFleet)
    {
        auto& V=Pair.Value;
        float Range=(V.Current<0 || V.Current%2)?11400:12800;
        const int Next=2*int(V.Burnt)+int(FVector::DistSquared(V.Smoke,Eye)>Range*Range);
        if(Next==V.Current) continue;
        if(V.Current<0)
        {
            for(int K=0;K<4;++K) if(K!=Next && V.Model[K].Valid()) Remove(V.Model[K]);
        }
        else
        {
            Remove(V.Model[V.Current]);
            Update(V.Model[Next],Pose(V.Model[Next]));
        }
        V.Current=Next;
    }
}

void FStageSet::Burn(int32 Id,FRoadVehicle& Vehicle,int32 From)
{
    auto& Part=Pieces[Id];
    Vehicle.Burnt=true;
    Vehicle.LostAt=Raid->Time;
    Part.Type=EStuff::Metal;
    Part.Health=-1;
    Part.Stamp=Vehicle.Model[2];
    const auto& Chassis=Pose(Part.Stamp);
    const auto Wreck=BWCivil::Spec(Vehicle.Kind,0,true);
    ParkingLane::Shape(*this,Id,Chassis,Wreck,true);
    Vehicle.Heat=Chassis.TransformPosition(Wreck.Heat);
    Vehicle.Smoke=Chassis.TransformPosition(Wreck.Smoke);
    const bool Big=Vehicle.Kind>=BWCivil::Bus;
    const FVector Origin=Vehicle.Smoke+Up(29);
    Raid->Combat.Pending.Add(FExplosion{Origin,Up(1),Big?737.f:573.f,Big?466.f:310.f,78,Big?171.f:125.f,From,EDeath::Blast});
    Raid->Cue(EBeat::Debris,Origin,Up(1),From,int(EStuff::Metal),1.26f,Id);
    Raid->Trails.Invalidate(Origin,Wreck.Size.X);
}

void FStageSet::SettleCars(const FVector& Center,float Range)
{
    for(auto& Pair:RoadFleet)
    {
        auto& V=Pair.Value;
        if(FVector::DistSquared2D(Center,V.Smoke)>FMath::Square(Range+940)) continue;
        FStamp Base=V.Model[V.Burnt?2:0];
        FPlan P(Pose(Base).GetLocation(),Pose(Base).Rotator().Yaw);
        const auto Car=BWCivil::Spec(V.Kind,0,V.Burnt);
        auto Platform=ParkingLane::Bed(Raid->Island,P,Car);
        V.Smoke=Platform.TransformPosition(Car.Smoke);
        V.Heat=Platform.TransformPosition(Car.Heat);
        for(auto& Stamp:V.Model) if(Stamp.Valid()) Groups[Stamp.Batch].Instances[Stamp.Index]=Platform;
        if(V.Current>=0) Update(V.Model[V.Current],Platform);
        ParkingLane::Shape(*this,Pair.Key,Platform,Car,true);
    }
}
