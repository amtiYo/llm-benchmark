#pragma once
#include "Footprint.h"

namespace Tide::Egress
{
// A short, fine search is reserved for pilots who have already lost time.
// Expand the same capsule the player uses, fitting to the actual obstacles
// in the room. Keep the sequence of turns instead of steering at the end.
inline bool Plan(FMatch& M,FPilot& A,double& Seconds)
{
    if(A.Wet||A.Submerging||A.Ladder>=0)return false;
    constexpr int Half=17,Width=Half*2+1,Total=Width*Width,Start=Half*Width+Half;
    constexpr double Spacing=.326;
    struct FPoint {int16 Parent=-1,Steps=0;float H=0.f;};
    FPoint Nodes[Total];
    int16 Queue[Total];
    int Next=0,Count=1,Best=Start;
    Queue[0]=Start;
    Nodes[Start].Parent=Start;
    Nodes[Start].H=M.Floor(A.P,A.P.Z+.43,.32);
    V Axis=V::ForwardVector;
    TArray<int32> Close;
    M.Collect(A.P,1.81,Close);
    for(int Id:Close)
    {
        const auto& Box=M.Boxes[Id];
        if(Box.Center.Z+Box.Ext.Z<A.P.Z+.27||Box.Center.Z-Box.Ext.Z>A.P.Z+1.79)continue;
        Axis=Box.Axis;break;
    }
    V Pull=(A.Goal-A.P).GetSafeNormal2D();
    auto Position=[&](int Id)
    {
        V P=A.P+Rot(V((Id%Width-Half)*Spacing,(Id/Width-Half)*Spacing,.0),Axis);
        P.Z=Nodes[Id].H;
        return P;
    };
    double Grade=-100.;
    TArray<Traffic::FHull,TInlineAllocator<6>> Vehicles;
    for(const auto& Unit:M.Rides)
        if(Unit.Active&&V::DistSquared2D(Unit.P,A.P)<14.*14.)Vehicles.Emplace(Unit);
    // Edges shorter than a capsule diameter cannot cross a blocking face.
    // Longer segments used to simplify the route are sampled just as densely.
    auto CanWalk=[&](V From,V& To)
    {
        V Delta=Flat(To-From);
        // A regular grid step can jump over the last thin strip of low
        // clearance on a slope. Sample there at crouched walking speed.
        bool Under=M.Overhead(From,.37)-From.Z<1.99;
        int N=FMath::Max(1,FMath::CeilToInt(Delta.Size2D()/(Under?.036:.318)));
        Delta/=double(N);
        for(int I=0;I<N;++I)
        {
            V P=From+Delta;
            const double Support=FMath::Max(-.73,M.Floor(P,From.Z+.425,.32));
            if(Support-From.Z>.442||From.Z-Support>3.9)return false;
            P.Z=Support;
            double Height=Under?1.21:1.79;
            // At a tangent between a car and a wall even a centimetre of
            // extra planning radius could hide the only exit from the gap.
            if(M.Sweep(P,V::ZeroVector,.343,Height,.432))return false;
            if(Under&&P.Z>From.Z+.0001&&M.Overhead(P,.342)<P.Z+Height-.01)return false;
            for(const auto& B:Vehicles)if(B.Inside(P,Height,.001))return false;
            From=P;
        }
        To.Z=From.Z;
        return true;
    };
    while(Next<Count)
    {
        int Id=Queue[Next++];
        V From=Position(Id);
        if(Grade>6.9||Nodes[Id].Steps>=25)break;
        for(int Y=-1;Y<=1;++Y)for(int X=-1;X<=1;++X)
        {
            int J=Id%Width+X,K=Id/Width+Y;
            if(uint32(J)>=Width||uint32(K)>=Width)continue;
            int B=K*Width+J;
            if(Nodes[B].Parent>=0)continue;
            V At=Position(B);
            if(!CanWalk(From,At))continue;
            Nodes[B].Parent=Id;Nodes[B].Steps=Nodes[Id].Steps+1;Nodes[B].H=At.Z;
            Queue[Count++]=B;
            V Travel=Flat(At-A.P);
            double Distance=Travel.Size2D();
            double Score=FMath::Min(6.45,Distance)+.19*(Travel|Pull)-.036*Nodes[B].Steps;
            if(Score>Grade)
            {
                if(M.Overhead(At,.46)>At.Z+5.1)Score+=.21;
                if(Score>Grade){Grade=Score;Best=B;}
            }
        }
    }
    if(V::DistSquared2D(Position(Best),A.P)<2.*2.)return false;
    TArray<int32,TInlineAllocator<28>> Path;
    for(int Id=Best;Id>=0&&Id!=Start;Id=Nodes[Id].Parent)Path.Add(Id);
    A.Route.Reset();
    for(int I=0;I<Path.Num();)
    {
        int Aim=Path[I];
        A.Route.Add(Position(Aim));
        int J=Path.Num();
        for(;J>I+1;--J)
        {
            V To=Position(Aim);
            V From=Position(J==Path.Num()?Start:Path[J]);
            if(CanWalk(From,To)&&FMath::Abs(To.Z-Position(Aim).Z)<.21)break;
        }
        I=J;
    }
    A.Edge=A.Route[0];
    Seconds=FMath::Clamp(.57+.095*Nodes[Best].Steps+.18*(A.Route.Num()-1),1.25,3.8);
    return true;
}
}
