#include "TideWorld.h"
#include "HighwayDriver.h"
#include "Algo/Reverse.h"

namespace Tide
{
namespace Traffic
{
struct FChoice
{
    double Estimate;
    int32 Node;
    bool operator<(const FChoice& Other)const{return Estimate<Other.Estimate;}
};
}
void FMatch::BuildDriveGraph()
{
    DriveGraph.Reset();
    constexpr double Reach=5.1;
    TMap<FIntPoint,TArray<int32>> Links;
    TArray<int32> Near;
    auto Insert=[&](V P,int Strip,int Bridge,int Previous)
    {
        const int Id=DriveGraph.AddDefaulted();
        auto& Node=DriveGraph[Id];
        Node.P=P;Node.Strip=Strip;Node.Bridge=Bridge;
        Collect(P,1.08,Near);
        for(int BoxId:Near)
        {
            const auto& Box=Boxes[BoxId];
            if(Box.Center.Z-Box.Ext.Z<P.Z+1.86&&Box.Center.Z+Box.Ext.Z>P.Z+.5)
            {
                Node.Obstacle=Box.Part;break;
            }
        }
        auto Link=[&](int Other)
        {
            Node.Links.Add(Other);DriveGraph[Other].Links.Add(Id);
        };
        if(Previous>=0)Link(Previous);
        FIntPoint CellId(FMath::FloorToInt32(P.X/Reach),FMath::FloorToInt32(P.Y/Reach));
        for(int Y=-1;Y<=1;++Y)for(int X=-1;X<=1;++X)
        {
            const auto* Block=Links.Find(CellId+FIntPoint(X,Y));
            if(!Block)continue;
            for(int Other:*Block)
            {
                const auto& Adjacent=DriveGraph[Other];
                if(Adjacent.Strip==Strip)continue;
                double Dist=V::Dist2D(P,Adjacent.P);
                if(Dist>Reach||FMath::Abs(P.Z-Adjacent.P.Z)>.49+Dist*.321)continue;
                Link(Other);
            }
        }
        Links.FindOrAdd(CellId).Add(Id);
        return Id;
    };

    for(int I=0;I<Roads.Num();++I)
    {
        int Last=-1;
        for(const V& P:Roads[I].Points)
        {
            int Bridge=-1;
            if(Bridges.IsValidIndex(I))
            {
                const auto& Span=Bridges[I];
                if(FMath::Abs((P-Span.Center)|Span.Axis)<Span.Count*8.+1.)Bridge=I;
            }
            Last=Insert(P,I,Bridge,Last);
        }
    }
    // Town streets were painted separately. The centre line passes the
    // storefronts and joins the two terrain approaches at either end.
    for(int I=0;I<Sites.Num();++I)
    {
        const auto& S=Sites[I];
        if(S.Type>=8)continue;
        int Last=-1;
        double Ext=S.Size*.93;
        int Count=FMath::CeilToInt32(2.*Ext/2.5);
        for(int J=0;J<=Count;++J)
        {
            V P=Ground(S.Pos+S.Axis*Mix(-Ext,Ext,double(J)/Count));
            Last=Insert(P,I+Roads.Num(),-1,Last);
        }
    }
}

bool FMatch::ChooseRoad(FPilot& Pilot,const FVehicle& Unit)
{
    using namespace Traffic;
    FDrivePath& Plan=Pilot.DrivePath;
    Plan.Clear();Plan.Replan=Time+1.6;
    const V BeginP=Unit.P,Goal=Pilot.Goal;
    const double Distance=V::Dist2D(BeginP,Goal);
    if(Distance<52.||DriveGraph.IsEmpty())return false;
    const V Heading=Dir(Unit.Yaw);
    auto Crossable=[&](int Id)
    {
        if(Id<0)return true;
        for(int K:Bridges[Id].Sections)if(!Parts[K].Active)return false;
        return true;
    };
    auto Blocked=[&](const FDriveNode& N)
    {
        return (N.Obstacle>=0&&Parts[N.Obstacle].Active)||!Crossable(N.Bridge)||
               (N.Bridge<0&&Height(N.P)<N.P.Z-1.11);
    };
    auto OpenLane=[&](V P)
    {
        V DeltaP=P-BeginP;
        if(FMath::Abs(DeltaP.Z)>DeltaP.Size2D()*.48+1.19)return false;
        const int Samples=FMath::CeilToInt32(DeltaP.Size2D()/4.);
        V From=BeginP;
        V Offset=Side(DeltaP.GetSafeNormal2D())*.85;
        for(int K=1;K<=Samples;++K)
        {
            V To=FMath::Lerp(BeginP,P,double(K)/Samples);
            To.Z=Floor(To,From.Z+2.6,.59);
            if(To.Z<-.19||FMath::Abs(To.Z-From.Z)>2.34)return false;
            V A=From+Z(1.09),B=To+Z(1.09);
            if(!Clear(A,B)||!Clear(A-Offset,B-Offset)||!Clear(A+Offset,B+Offset))return false;
            From=To;
        }
        return true;
    };
    TArray<FChoice,TInlineAllocator<256>> Queue;
    double Closest=1.e7;
    for(int I=0;I<DriveGraph.Num();++I)
    {
        auto& N=DriveGraph[I];
        N.Cost=1.e10;N.Previous=-1;N.Visited=false;
        double D=V::DistSquared2D(N.P,BeginP);
        if(D>43.*43.||Blocked(N))continue;
        double Dist=FMath::Sqrt(D);
        double Aim=Dist<1.?1.:((N.P-BeginP)|Heading)/Dist;
        if(Dist>Closest+23.||Aim<-.57||!OpenLane(N.P))continue;
        Closest=FMath::Min(Closest,Dist);
        N.Cost=Dist*1.86+(1.-Aim)*14.;
        Queue.HeapPush(FChoice{N.Cost+V::Dist2D(N.P,Goal),I});
    }
    if(Queue.IsEmpty())return false;
    double Water=.0;
    for(int K=1;K<=21;++K)if(Height(FMath::Lerp(BeginP,Goal,K/21.))<-.4)Water+=Distance/21.;
    double Winning=FMath::Min(Distance*2.37,Distance*1.54+Water*2.1);
    int End=-1;
    while(!Queue.IsEmpty())
    {
        FChoice Best;Queue.HeapPop(Best,EAllowShrinking::No);
        if(Best.Estimate>=Winning)break;
        FDriveNode& N=DriveGraph[Best.Node];
        if(N.Visited)continue;
        N.Visited=true;
        const double Tail=V::Dist2D(N.P,Goal);
        double Total=N.Cost+Tail*1.95;
        if(Total<Winning&&N.Bridge<0&&Tail<Distance*.67)
        {
            double Gap=0.;
            for(int K=1;K<9;++K)if(Height(FMath::Lerp(N.P,Goal,K/9.))<-.46)Gap+=Tail*.41;
            if(Total+Gap<Winning){Winning=Total+Gap;End=Best.Node;}
        }
        const V In=N.Previous<0?Heading:(N.P-DriveGraph[N.Previous].P).GetSafeNormal2D();
        for(int I:N.Links)
        {
            auto& Next=DriveGraph[I];
            if(Next.Visited||Next.Cost<=N.Cost)continue;
            V DeltaP=Next.P-N.P;
            double Span=DeltaP.Size2D();
            double Turn=Span<.01?1.:FMath::Clamp((DeltaP|In)/Span,-1.,1.);
            double Cost=N.Cost+Span+FMath::Square(1.-Turn)*6.3+FMath::Abs(DeltaP.Z)*.39;
            if(V::DistSquared2D(Next.P,Center)>Radius*Radius)Cost+=Span*1.3;
            if(Cost>=Next.Cost||Blocked(Next))continue;
            Next.Cost=Cost;Next.Previous=Best.Node;
            Queue.HeapPush(FChoice{Cost+V::Dist2D(Next.P,Goal),I});
        }
    }
    if(End<0)return false;
    TArray<int,TInlineAllocator<256>> Selected;
    for(int Id=End;Id>=0;Id=DriveGraph[Id].Previous)Selected.Add(Id);
    if(Selected.Num()<9)return false;
    Plan.Add(BeginP);
    for(int K=Selected.Num()-1;K>=0;--K)Plan.Add(DriveGraph[Selected[K]].P);
    if(Plan.Length.Last()<36.){Plan.Clear();return false;}
    Plan.Goal=Goal;Plan.Replan=Time+2.4;Plan.TestAt=Time;
    Pilot.Crossing=-1;
    return true;
}

// Use the same controller on roads, at town junctions and over a bridge.
// Direct local steering takes over once the planned road no longer helps.
bool FMatch::FollowRoad(FPilot& Pilot,const FVehicle& Unit,FInput& Input,V& AimPoint,bool CloseCombat)
{
    auto& Plan=Pilot.DrivePath;
    if(Unit.Kind!=EVehicle::Rover&&Unit.Kind!=EVehicle::Bike)return false;
    if(CloseCombat||Pilot.Stuck>.56||Unit.P.Z<-.19||V::DistSquared2D(Pilot.Goal,Unit.P)<18.*18.)
    {
        if(!Plan.Points.IsEmpty()){Plan.Clear();Plan.Replan=Time+1.9;}
        return false;
    }
    if(!Plan.Points.IsEmpty()&&Time>=Plan.Replan&&
       V::DistSquared2D(Plan.Goal,Pilot.Goal)>91.*91.)
        Plan.Clear();
    if(Plan.Points.IsEmpty()&&(Time<Plan.Replan||!ChooseRoad(Pilot,Unit)))return false;

    FInput Steering;
    const auto Guide=Traffic::Follow(Unit,Steering,Plan,.55);
    bool Valid=Guide.Remaining>7.5&&Guide.Offset<6.45;
    if(Valid&&Time>=Plan.TestAt)
    {
        Plan.TestAt=Time+.126;
        // A missing span, fallen section, crater or wreck can invalidate
        // a turn after the search. Return to local avoidance in that case.
        for(int K=Plan.Section+1;K<Plan.Points.Num()&&Plan.Length[K]<Guide.Progress+39.;++K)
        {
            V Point=Plan.Points[K];
            double Support=Floor(Point,Point.Z+1.27,.68);
            if(Support<Point.Z-1.11||Support>Point.Z+.75){Valid=false;break;}
        }
    }
    if(!Valid){Plan.Clear();Plan.Replan=Time+1.28;return false;}
    AimPoint=Guide.Target;
    Input.Forward=Steering.Forward;Input.Right=Steering.Right;
    Input.Crouch=Steering.Crouch;Input.Run=Steering.Run;
    Pilot.DistanceOnRoad+=Unit.Vel.Size2D()*Dt;
    return true;
}
}
