#pragma once
#include "TideWorld.h"
#include "Street.h"
namespace Tide::Street
{
struct FSplits
{
    V P;
    int32 Road[2],At[2];
    V Direction[2];
    double Width[2];
    int Arm[2]; // 0 is through, +1 and -1 extend in one direction only.
};
inline TArray<FSplits> Junctions(const FMatch& M,bool IncludeMerges=false)
{
    TArray<FSplits> Found;
    auto Cross=[](V A,V B){return A.X*B.Y-A.Y*B.X;};
    for(int R1=0;R1<M.Roads.Num();++R1)
    {
        const auto& R=M.Roads[R1];
        for(int R2=0;R2<R1;++R2)
        {
            const auto& S=M.Roads[R2];
            if(S.Points.Num()<4||R.Points.Num()<4)continue;
            for(int I=1;I<R.Points.Num();++I)
            {
                V A=R.Points[I-1],D=R.Points[I]-A;
                for(int J=1;J<S.Points.Num();++J)
                {
                    V B=S.Points[J-1];
                    if(V::DistSquared2D(A,B)>10.*10.)continue;
                    V E=S.Points[J]-B;
                    double Den=Cross(D,E);
                    if(FMath::Abs(Den)<.002)continue;
                    double U=Cross(B-A,E)/Den,W=Cross(B-A,D)/Den;
                    if(U<-.001||U>1.001||W<-.001||W>1.001)continue;
                    auto Tangent=[](const FRoad& Line,int K)
                    {
                        return (Line.Points[FMath::Min(K+2,Line.Points.Num()-1)]-
                            Line.Points[FMath::Max(0,K-3)]).GetSafeNormal2D();
                    };
                    V F=Tangent(R,I),G=Tangent(S,J);
                    if(!IncludeMerges&&FMath::Abs(F|G)>.957)continue;
                    V P=M.Ground(A+D*U);
                    if(P.Z<.51)continue;
                    auto Type=[&](const FRoad& Line)
                    {
                        if(V::DistSquared2D(P,Line.Points[0])<2.1*2.1)return 1;
                        if(V::DistSquared2D(P,Line.Points.Last())<2.1*2.1)return -1;
                        return 0;
                    };
                    int Arm0=Type(R),Arm1=Type(S);
                    if(!IncludeMerges&&Arm0&&Arm1)continue;
                    bool Open=true;
                    for(const auto& Site:M.Sites)
                        if(!IncludeMerges&&V::DistSquared2D(P,Site.Pos)<FMath::Square(Site.Size+5.5)){Open=false;break;}
                    for(const auto& K:Found)if(V::DistSquared2D(P,K.P)<(IncludeMerges?3.*3.:24.*24.))Open=false;
                    if(Open)Found.Add({P,{R1,R2},{I,J},{F,G},{R.Width,S.Width},{Arm0,Arm1}});
                }
            }
        }
    }
    return Found;
}

inline void Signage(FMatch& M)
{
    if(!M.Prefabs.Contains(TEXT("give_way")))return;
    TArray<V> Placed;
    TArray<int32> Near;
    auto Put=[&](FString Name,V At,V Heading,bool Large)
    {
        At=M.Ground(At);
        if(At.Z<.76||M.Normal(At).Z<.858)return false;
        for(const auto& Other:Placed)if(V::DistSquared2D(At,Other)<12.*12.)return false;
        for(const auto& Site:M.Sites)if(V::DistSquared2D(At,Site.Pos)<FMath::Square(Site.Size+.5))return false;
        M.Collect(At,Large?2.36:1.04,Near);
        if(!Near.IsEmpty())return false;
        for(int S:{-1,1})
        {
            V Post=At+Side(Heading)*(Large?S*1.21:.0);
            if(FMath::Abs(M.Height(Post)-Post.Z)>.37)return false;
            int Ix=FMath::Clamp(FMath::RoundToInt32((Post.X+SeaExtent)/Cell),0,Cells);
            int Iy=FMath::Clamp(FMath::RoundToInt32((Post.Y+SeaExtent)/Cell),0,Cells);
            if(M.G(Ix,Iy).Road>.46)return false;
        }
        int Id=M.PlaceBuilding(Name,At,AngleTo(Heading),false);
        if(Id<0)return false;
        Placed.Add(At);
        return true;
    };
    auto PointsTo=[&](V Endpoint)
    {
        for(const auto& Site:M.Sites)if(V::Dist2D(Endpoint,Site.Pos)<Site.Size+24.)
            return Site.Type==5?2:Site.Port?1:0;
        return 0;
    };
    int Guides=0;
    auto Turns=Junctions(M);
    for(const auto& J:Turns)
    {
        for(int Lane:{0,1})
        {
            const auto& SideRoad=M.Roads[J.Road[1-Lane]];
            const auto& Road=M.Roads[J.Road[Lane]];
            for(int Sign:{1,-1})
            {
                if(J.Arm[Lane]==Sign)continue;
                int Back=J.Arm[1-Lane]>0?0:PointsTo(SideRoad.Points[0]);
                int Front=J.Arm[1-Lane]<0?0:PointsTo(SideRoad.Points.Last());
                bool Forward=(Front&&Front>=Back);
                bool Guide=Back||Front;
                V To=J.Direction[1-Lane]*(Forward?1.:-1.);
                V F=J.Direction[Lane]*Sign;
                FString Name=!Guide?TEXT("give_way"):FMath::Max(Back,Front)==2?TEXT("guide_air"):TEXT("guide_port");
                if(Guide&&(To|Side(F))<0.)Name+=TEXT("_left");
                for(int Offset:{4,5,6,8,10,12})
                {
                    int K=J.At[Lane]-Sign*Offset;
                    if(K<2||K>=Road.Points.Num()-1)continue;
                    V D=(Road.Points[K+1]-Road.Points[K-1]).GetSafeNormal2D()*Sign;
                    double Width=Road.Width*.5+(Guide?2.38:1.45);
                    if(Put(Name,Road.Points[K]+Side(D)*Width,D,Guide))
                    {
                        if(Guide)++Guides;
                        break;
                    }
                }
            }
        }
    }
    // Warn of bends before the turn, on the outside of the swept lane.
    for(const auto& Road:M.Roads)
    {
        const auto& P=Road.Points;
        if(P.Num()<19)continue;
        for(int Sign:{1,-1})
        {
            double Value=.0;int Index=-1;V Heading;
            for(int K=8;K<P.Num()-8;++K)
            {
                V Before=(P[K]-P[K-Sign*5]).GetSafeNormal2D();
                V After=(P[K+Sign*7]-P[K]).GetSafeNormal2D();
                double Bend=Side(Before)|After;
                if((Before|After)<-.16||FMath::Abs(Bend)<.32||FMath::Abs(Bend)<FMath::Abs(Value))continue;
                int Start=K-5*Sign;
                int Dir=Sign*2;
                V F=(P[Start+Dir]-P[Start-Dir]).GetSafeNormal2D();
                Heading=F;Index=Start;Value=Bend;
            }
            if(Index<0)continue;
            for(int Shift:{0,1,-1,2,-2})
            {
                V At=P[Index+Shift]+Side(Heading)*(Road.Width*.5+1.57);
                if(Put(Value>0.?TEXT("turn"):TEXT("turn_left"),At,Heading,false))break;
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE road network %d junctions, %d signs, %d guides"),Turns.Num(),Placed.Num(),Guides);
}
}
