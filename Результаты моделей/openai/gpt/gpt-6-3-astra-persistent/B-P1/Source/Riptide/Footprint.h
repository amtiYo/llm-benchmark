#pragma once
#include "TideWorld.h"

// Include body radius once so pathfinding, dismounts and movement agree.
namespace Tide::Traffic
{
inline V Extent(EVehicle Kind)
{
    if(Kind==EVehicle::Ray)return V(2.94,1.86,2.1);
    if(Kind==EVehicle::Bike)return V(1.38,.72,1.22);
    if(Kind==EVehicle::Rover)return V(2.54,1.41,1.95);
    if(Kind==EVehicle::Jet)return V(3.58,1.73,2.38);
    return V(3.58,1.41,1.95);
}
struct FHull
{
    V P,D,Size;
    explicit FHull(const FVehicle& U):P(U.P),D(Dir(U.Yaw)),Size(Extent(U.Kind)){}
    bool Inside(V At,double Tall=1.79,double Extra=0.)const
    {
        if(At.Z>=P.Z+Size.Z||At.Z+Tall<=P.Z)return false;
        V Offset=Local(At-P,D);
        return FMath::Abs(Offset.X)<Size.X+Extra&&FMath::Abs(Offset.Y)<Size.Y+Extra;
    }
    bool Across(V A,V B)const
    {
        V Base=Local(A-P,D),StepV=Local(B-A,D);
        double From=0.,Until=1.;
        for(int N=0;N<3;++N)
        {
            double Far=Size[N]+.09,Near=N==2?-1.79:-Far;
            if(FMath::Abs(StepV[N])<.00001)
            {
                if(Base[N]<Near||Base[N]>Far)return false;
                continue;
            }
            double Enter=(Near-Base[N])/StepV[N],Leave=(Far-Base[N])/StepV[N];
            if(Enter>Leave)Swap(Enter,Leave);
            From=FMath::Max(From,Enter);
            Until=FMath::Min(Until,Leave);
            if(From>Until)return false;
        }
        return true;
    }
};
inline bool Occupied(const TArray<FVehicle>& Rides,V At,double Tall,double Extra=0.)
{
    for(const auto& U:Rides)
        if(U.Active&&V::DistSquared2D(U.P,At)<25.&&FHull(U).Inside(At,Tall,Extra))return true;
    return false;
}
inline void Separate(const FMatch& World,V& At,V Before,double Tall,double StepH)
{
    for(const auto& U:World.Rides)
    {
        if(!U.Active||V::DistSquared2D(U.P,At)>25.)continue;
        FHull Hull(U);
        if(!Hull.Inside(At,Tall))continue;
        V Q=Local(At-U.P,Hull.D),Pad=Hull.Size+V(.004);
        double PenX=Pad.X-FMath::Abs(Q.X),PenY=Pad.Y-FMath::Abs(Q.Y);
        auto Try=[&](V Point)
        {
            V Candidate=U.P+Rot(Point,Hull.D);
            V Check=Candidate;
            if(World.Sweep(Check,V::ZeroVector,.343,Tall,StepH)||Occupied(World.Rides,Candidate,Tall))return false;
            At=Candidate;
            return true;
        };
        // A pilot should slide along the near face without being pushed into a wall.
        V X(Q.X>0.?Pad.X:-Pad.X,Q.Y,Q.Z),Y(Q.X,Q.Y>0.?Pad.Y:-Pad.Y,Q.Z);
        if(Try(PenX<PenY?X:Y))return;
        if(!Occupied(World.Rides,Before,Tall)){At=Before;return;}
        if(Try(PenX<PenY?Y:X))return;
        // A moving hull can pin a pilot against a pier. Search outwards from
        // the contact before trying the other side.
        for(int I=1;I<=15;++I)for(int Sign:{1,-1})
        {
            if(Try(Y+V(I*Sign*.24,0.,0.))||Try(X+V(0.,I*Sign*.24,0.)))return;
        }
        if(Try(V(Q.X,-Y.Y,Q.Z))||Try(V(-X.X,Q.Y,Q.Z)))return;
    }
}
}
