#pragma once
#include "TideWorld.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "HAL/PlatformMisc.h"

namespace Tide
{
inline void RoadStats(FMatch& M)
{
    int Rounds=1,Probe=-1;
    FParse::Value(FCommandLine::Get(),TEXT("TideProbeRoad="),Probe);
    FParse::Value(FCommandLine::Get(),TEXT("TideRounds="),Rounds);
    const int First=M.Seed;
    for(int Rnd=0;Rnd<Rounds;++Rnd)
    {
        if(Rnd)M.NewRound(First+Rnd*3517);
        if(Rnd==0&&Probe>=0)
        {
            for(int I=0;I<M.Sites.Num();++I)
            {
                const auto& S=M.Sites[I];
                UE_LOG(LogTemp,Display,TEXT("TOWNS %d %s %.1f %.1f %s"),I,*S.Pos.ToString(),S.Size,S.Direction,*S.Name);
            }
            for(const auto& B:M.Bridges)UE_LOG(LogTemp,Display,TEXT("SPANS %s %.1f %d"),*B.Center.ToString(),AngleTo(B.Axis),B.Count);
        }
        double Run=.0,Up=.0,Bank=.0,Shoulder=.0,Sharp=.0,Parallel=.0,Blocked=.0,Low=.0;
        double MaxGrade=.0,MaxBank=.0,MaxSlip=.0;
        int Total=0,Sections=0;
        TArray<int32> Near;
        for(int I=0;I<M.Roads.Num();++I)
        {
            const FRoad& Road=M.Roads[I];
            const auto& P=Road.Points;
            if(P.Num()<11)continue;
            double Grade0=.0;
            ++Sections;
            for(int J=1;J<P.Num()-1;++J)
            {
                V D=P[J+1]-P[J-1];
                V Sh=Side(D.GetSafeNormal2D());
                double Length=D.Size2D()*.5;
                V Spot=P[J];
                double H=M.Height(Spot);
                bool Span=false;
                for(const auto& Bridge:M.Bridges)
                {
                    V U=Local(Spot-Bridge.Center,Bridge.Axis);
                    if(FMath::Abs(U.Y)<9.&&FMath::Abs(U.X)<Bridge.Count*8.+3.){Span=true;break;}
                }
                if(Span)continue;
                double Grade=FMath::Abs(M.Height(P[J+1])-M.Height(P[J-1]))/FMath::Max(.01,2.*Length);
                double Incline=FMath::Abs(M.Height(Spot+Sh*2.35)-M.Height(Spot-Sh*2.35))/4.7;
                double Side0=.0;
                for(int Sign:{1,-1})
                {
                    V U=Spot+Sh*(Sign*4.);
                    Side0=FMath::Max(Side0,FMath::Abs(M.Height(U)-M.Height(U+Sh*(Sign*5.)))/5.);
                }
                V In=(P[J]-P[J-1]).GetSafeNormal2D(),Out=(P[J+1]-P[J]).GetSafeNormal2D();
                double Angle=FMath::RadiansToDegrees(FMath::Acos(In|Out));
                bool Dup=false;
                if(J>8&&J<P.Num()-9)for(int K0=0;K0<I&&!Dup;++K0)
                {
                    const auto& Q=M.Roads[K0].Points;
                    for(int K=1;K<Q.Num()-1;K+=2)
                    {
                        if(V::DistSquared2D(Spot,Q[K])>13.*13.)continue;
                        if(FMath::Abs((Q[K+1]-Q[K-1]).GetSafeNormal2D()|In)>.974){Dup=true;break;}
                    }
                }
                M.Collect(Spot,1.71,Near);
                bool Obstacle=false;
                for(int K:Near)
                {
                    const auto& B=M.Boxes[K];
                    if(B.Center.Z+B.Ext.Z>H+.44&&B.Center.Z-B.Ext.Z<H+2.17){Obstacle=true;break;}
                }
                if(Rnd==0&&(I==Probe||Grade>.51||Angle>Length*13.||Incline>.34||Obstacle))
                    UE_LOG(LogTemp,Display,TEXT("PROBE %d [%d] at %s slope %.2f bank %.2f angle %.1f in %.2f hazard %d"),
                        I,J,*Spot.ToString(),Grade,Incline,Angle,Length,int(Obstacle));
                if(Grade>.68||Incline>.36||(Obstacle&&Rnd==0))
                {
                    int X=FMath::RoundToInt32((Spot.X+SeaExtent)/Cell);
                    int Y=FMath::RoundToInt32((Spot.Y+SeaExtent)/Cell);
                    const auto& L=M.G(X,Y);
                    double Best=1.e6;
                    int Site=-1;
                    for(int K=0;K<M.Sites.Num();++K)
                    {
                        double Delta=V::Dist2D(Spot,M.Sites[K].Pos)-M.Sites[K].Size;
                        if(Delta<Best){Site=K;Best=Delta;}
                    }
                    double Head=1.e6;
                    for(const auto& Bridge:M.Bridges)
                    {
                        for(int Sign:{-1,1})Head=FMath::Min(Head,V::Dist2D(Spot,Bridge.Center+Bridge.Axis*(Sign*8.*Bridge.Count)));
                    }
                    UE_LOG(LogTemp,Display,TEXT("HAZARD %d %d %d %.3f %.3f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %d %.2f %.2f %d"),
                        M.Seed,I,J,Grade,Incline,H,Spot.Z,M.Height(P[J-1]),M.Height(P[J+1]),
                        L.Road,L.Pad,M.Sites[Site].Pos.Z,Site,Best,Head,int(Obstacle));
                }
                Run+=Length;++Total;
                if(Grade>.35)Up+=Length;
                if(Incline>.127)Bank+=Length;
                if(Side0>1.)Shoulder+=Length;
                if(Angle>Length*5.)Sharp+=Length;
                if(Dup)Parallel+=Length;
                if(Obstacle)Blocked+=Length;
                if(H<.19)Low+=Length;
                MaxGrade=FMath::Max(MaxGrade,Grade);MaxBank=FMath::Max(MaxBank,Incline);
                MaxSlip=FMath::Max(MaxSlip,Side0);Grade0=FMath::Max(Grade0,Grade);
            }
            if(Rnd==0)UE_LOG(LogTemp,Display,TEXT("LANE %d points %d from %s to %s max %.2f"),I,P.Num(),*P[0].ToString(),*P.Last().ToString(),Grade0);
        }
        UE_LOG(LogTemp,Display,TEXT("ROADSTATS %d %d %d %.1f %.2f %.2f %.2f %.2f %.2f %.2f %.2f %.3f %.3f %.3f"),
            M.Seed,Sections,Total,Run,Up,Bank,Shoulder,Sharp,Parallel,Blocked,Low,MaxGrade,MaxBank,MaxSlip);
    }
    FPlatformMisc::RequestExit(false);
}
}
