#include "TideWorld.h"

namespace Tide
{
// Find useful channels after the settlements have claimed their pads. Only one
// opening per connection is acceptable, so the approaches can be driven end to end.
void FMatch::PlanCrossings()
{
    struct FCandidate
    {
        V Center,Axis,A,B;
        int32 Count,Origin,Dest;
        double Score;
    };
    TArray<FCandidate> Candidates;
    auto Consider=[&](V A,V B,int32 Origin,int32 Dest,double Bias)
    {
        V F=(B-A).GetSafeNormal2D();
        double Distance=V::Dist2D(A,B);
        if(Distance<107.||Distance>787.)return;
        double StartBank=0.,EndBank=0.,Deepest=0.,Overland=0.,Hill=0.;
        bool Wet=false;
        for(double X=0.;X<Distance;X+=4.)
        {
            V P=A+F*X;
            double H=Height(P);
            if(H<.35)
            {
                if(!Wet)StartBank=X;
                if(Wet&&X-EndBank>20.)return;
                Wet=true;
                EndBank=X;
                Deepest=FMath::Min(Deepest,H);
            }
            else
            {
                Overland+=FMath::Max(0.,H-14.)*.04;
                Hill=FMath::Max(Hill,H);
            }
        }
        if(!Wet||Deepest>-.72||StartBank<29.||Distance-EndBank<29.||Hill>82.)return;
        int Count=FMath::CeilToInt32((EndBank-StartBank+11.)/16.);
        if(Count<3||Count>17)return;
        double Mid=(StartBank+EndBank)*.5;
        V CenterP=Flat(A+F*Mid)+Z(5.8);
        for(int I=0;I<Sites.Num();++I)
        {
            const auto& S=Sites[I];
            V LocalP=Local(S.Pos-A,F);
            if(I!=Origin&&I!=Dest)
            {
                double Miss=LocalP.X-FMath::Clamp(LocalP.X,.0,Distance);
                if(Miss*Miss+LocalP.Y*LocalP.Y<FMath::Square(S.Size+7.))return;
            }
            if(FMath::Abs(LocalP.Y)<S.Size+7.&&FMath::Abs(LocalP.X-Mid)<Count*8.+S.Size+11.)return;
        }
        double Score=Bias-FMath::Abs(Count-7)*4.-Distance*.083-Overland*.1-Hill*.56;
        if(Deepest< -3.)Score+=17.;
        // Measure the banks before selecting a channel. A short crossing
        // terminating in a cliff is less useful than a longer, flatter span.
        double Demand=.0;
        for(int Sign:{-1,1})
        {
            const int Home=Sign<0?Origin:Dest;
            double Run=(Sign<0?Mid:Distance-Mid)-Count*8.;
            V End=CenterP+F*(Sign*Count*8.);
            for(double L=4.;L<FMath::Min(82.,Run);L+=4.)
            {
                V P=End+F*(Sign*L);
                const double Terrain=Height(P);
                const double Excess=FMath::Max(.0,FMath::Abs(Terrain-5.8)-2.5-.216*L);
                Demand=FMath::Max(Demand,Excess);
            }
            if(Home>=0&&Run<131.)
            {
                const auto& Settlement=Sites[Home];
                double FlatRun=Run;
                for(double L=1.;L<Run;L+=2.)
                {
                    if(V::Dist2D(End+F*(Sign*L),Settlement.Pos)<Settlement.Size+1.5)
                        {FlatRun=L;break;}
                }
                Demand=FMath::Max(Demand,1.3*(FMath::Abs(Settlement.Pos.Z-5.8)-.25*FMath::Max(1.,FlatRun-2.4)));
            }
        }
        Score-=Demand*5.7+FMath::Square(Demand)*.46;
        Candidates.Add({CenterP,F,A,B,Count,Origin,Dest,Score});
    };
    for(int A=0;A<Sites.Num();++A)
    {
        auto& S=Sites[A];
        for(int B=A+1;B<Sites.Num();++B)
        {
            auto& D=Sites[B];
            V Diff=D.Pos-S.Pos;
            V First=S.Axis*(S.Port||(S.Axis|Diff)<0.?-1.:1.);
            V Last=D.Axis*(D.Port||(D.Axis|Diff)>0.?-1.:1.);
            V StartP=S.Pos+First*S.Size*.84;
            V EndP=D.Pos+Last*D.Size*.84;
            V F=(EndP-StartP).GetSafeNormal2D();
            if((F|First)<-.27||(F|Last)>.27)continue;
            Consider(StartP,EndP,A,B,120.+((F|First)-(F|Last))*6.);
        }
    }
    // A landfall on one of the lesser cays can provide the second endpoint
    // even if it wasn't large enough to hold a full village.
    for(int A=0;A<Sites.Num();++A)
    {
        auto& S=Sites[A];
        for(int J=0;J<36;++J)
        {
            V F=Dir(J*10.+Seed%10);
            V Out=S.Axis*(S.Port||(S.Axis|F)<0.?-1.:1.);
            if((F|Out)<-.05)continue;
            V StartP=S.Pos+Out*S.Size*.84;
            double LastWet=-1.e6;
            for(double X=32.;X<=532.;X+=8.)
            {
                V P=StartP+F*X;
                if(FMath::Max(FMath::Abs(P.X),FMath::Abs(P.Y))>1088.)break;
                if(Height(P)<.15)LastWet=X;
                if(LastWet>0.&&X-LastWet>=64.&&Height(P)>1.3&&Normal(P).Z>.947)
                {
                    Consider(StartP,Ground(P),A,-1,(F|Out)*15.);
                    break;
                }
            }
        }
    }
    Candidates.Sort([](const FCandidate& A,const FCandidate& B){return A.Score>B.Score;});
    TSet<int32> Linked;
    for(const FCandidate& C0:Candidates)
    {
        if(Bridges.Num()>=3||Linked.Contains(C0.Origin)||Linked.Contains(C0.Dest))continue;
        if(C0.Dest<0&&Bridges.Num()>=2)continue;
        if(!Bridges.IsEmpty()&&C0.Score< -127.)continue;
        bool Free=true;
        for(const auto& Other:Bridges)
        {
            if(V::Dist2D(Other.Center,C0.Center)<(Other.Count+C0.Count)*8.+176.)Free=false;
        }
        if(!Free)continue;
        auto& Crossing=Bridges.AddDefaulted_GetRef();
        Crossing.Center=C0.Center; Crossing.Axis=C0.Axis;Crossing.Count=C0.Count;
        Linked.Add(C0.Origin);
        if(C0.Dest>=0)Linked.Add(C0.Dest);
        V Axis=C0.Axis;
        double Half=C0.Count*8.;
        const double Deck=C0.Center.Z;
        // Keep the short straight concrete causeway on either side. A long
        // trip from a mountain town to this landing uses the same contour
        // survey as all the other mountain roads.
        auto Landing=[&](double X,int Endpoint,int Home)
        {
            double Run=FMath::Abs(X)-Half;
            if(Home<0||Run<131.)return X;
            double Sign=X<.0?-1.:1.;
            double Candidate=X,Best=1.e7;
            for(double L=31.;L<=72.;L+=4.)
            {
                V P=Crossing.Center+Axis*((Half+L)*Sign);
                double H=Height(P),Next=Height(P+Axis*Sign*14.);
                if(H<.81||Next<.73)continue;
                double Grade=FMath::Abs(H-Deck)/L;
                double Cost=L*.092+Grade*49.+FMath::Abs(Next-H)*.85+
                    FMath::Max(.0,Grade-.218)*136.+FMath::Max(.0,FMath::Abs(Next-H)-4.5)*3.1;
                if(Cost<Best){Best=Cost;Candidate=(Half+L)*Sign;}
            }
            if(Candidate!=X)Crossing.Join[Endpoint]=Home;
            return Candidate;
        };
        double StartX=Landing(-V::Dist2D(C0.Center,C0.A),0,C0.Origin);
        double EndX=Landing(V::Dist2D(C0.Center,C0.B),1,C0.Dest);
        auto& Street=Roads.AddDefaulted_GetRef();
        Street.Width=7.85;
        int32 N=FMath::CeilToInt32((EndX-StartX)/2.25);
        auto CellId=[](double P){return FMath::Clamp(FMath::RoundToInt32((P+SeaExtent)/Cell),0,Cells);};
        struct FRamp {double Finish,Height;};
        auto Ramp=[&](double X,int Endpoint,int Home)
        {
            const double Sign=X<.0?-1.:1.;
            double End=FMath::Abs(X)-Half;
            double Goal=Height(C0.Center+Axis*X);
            if(Home>=0&&Crossing.Join[Endpoint]<0)
            {
                // Reach the site plane at the start of its foundation, not
                // the street end, which can be several metres into the town.
                const auto& Settlement=Sites[Home];
                for(double L=3.;L<End;L+=.63)
                {
                    V P=C0.Center+Axis*(Sign*(Half+L));
                    if(V::Dist2D(P,Settlement.Pos)<Settlement.Size+1.7)
                    {
                        End=L;break;
                    }
                }
                Goal=Settlement.Pos.Z;
            }
            else
            {
                double Rise=FMath::Max(.0,End-2.9)*.206;
                Goal=FMath::Max(.99,FMath::Clamp(Goal,Deck-Rise,Deck+Rise));
            }
            return FRamp{FMath::Max(End,5.),Goal};
        };
        FRamp Left=Ramp(StartX,0,C0.Origin),Right=Ramp(EndX,1,C0.Dest);
        // Build a continuous eased ramp. Limit the influence of natural
        // relief to the middle of long approaches, where it is safe to bend.
        for(int J=0;J<=N;++J)
        {
            double X=Mix(StartX,EndX,double(J)/N);
            V P=Ground(C0.Center+Axis*X);
            double Distance=FMath::Abs(X)-Half;
            auto& Plan=X<0.?Left:Right;
            double U=Sat((Distance-2.9)/(Plan.Finish-2.9));
            double RampZ=Mix(Deck,Plan.Height,Mix(U,Smooth(U),.36));
            double Interest=4.*U*(1.-U)*Step(61.,115.,Plan.Finish);
            P.Z=RampZ+FMath::Clamp(P.Z-RampZ,-3.6,3.6)*Interest*.49;
            Street.Points.Add(P);
        }
        for(int J=0;J<6;++J)for(int K=1;K<N;++K)
            Street.Points[K].Z=.5*Street.Points[K].Z+.25*(Street.Points[K-1].Z+Street.Points[K+1].Z);
        for(int Y=CellId(FMath::Min(C0.A.Y,C0.B.Y)-21.);Y<=CellId(FMath::Max(C0.A.Y,C0.B.Y)+21.);++Y)
            for(int X=CellId(FMath::Min(C0.A.X,C0.B.X)-21.);X<=CellId(FMath::Max(C0.A.X,C0.B.X)+21.);++X)
            {
                V Q=Local(V(X*Cell-SeaExtent,Y*Cell-SeaExtent,0)-C0.Center,Axis);
                double Y0=FMath::Abs(Q.Y);
                if(Q.X<StartX-3.||Q.X>EndX+3.||Y0>18.)continue;
                auto& L=G(X,Y);
                double Along=Sat((Q.X-StartX)/(EndX-StartX))*N;
                int K=FMath::Min(N-1,int(Along));
                double RoadZ=Mix(Street.Points[K].Z,Street.Points[K+1].Z,Along-K);
                double FromLand=Half-FMath::Abs(Q.X);
                if(FromLand>0.) RoadZ=Mix(Deck,FMath::Min(-2.2,double(L.H)),Step(1.75,12.7,FromLand));
                else if(FromLand> -3.)RoadZ=Deck-.034;
                double Grade=Step(17.,5.8,Y0)*(1.-L.Pad);
                L.H=Mix(L.H,RoadZ,Grade);
                L.Road=FMath::Max<double>(L.Road,Step(5.5,3.8,Y0));
                if(FromLand<2.)L.Soil=FMath::Max(L.Soil,L.Road);
                L.Rock=Mix(L.Rock,0.,L.Road);
            }
        UE_LOG(LogTemp,Display,TEXT("RIPTIDE bridge %s to %s  %d m"),*Sites[C0.Origin].Name,
            C0.Dest>=0?*Sites[C0.Dest].Name:TEXT("cay"),C0.Count*16);
    }
}
void FMatch::BuildCrossings()
{
    for(auto& Bridge:Bridges)
    {
        double Yaw=AngleTo(Bridge.Axis);
        for(int J=0;J<Bridge.Count;++J)
        {
            double Offset=J*16.-Bridge.Count*8.;
            V End=Bridge.Center+Bridge.Axis*Offset;
            int Support=J>0?PlaceBuilding(TEXT("pylon"),End,Yaw,false):-1;
            bool CenterSpan=FMath::Abs(Offset+8.)<FMath::Min(26.,Bridge.Count*3.1);
            int32 Id=PlaceBuilding(CenterSpan?TEXT("span"):TEXT("bridge"),End+Bridge.Axis*8.,Yaw,false);
            if(Id>=0)
            {
                int Section=Buildings[Id].Parts[0];
                if(Support>=0)
                {
                    auto& Load=Parts[Buildings[Support].Parts[0]].Dependents;
                    if(!Bridge.Sections.IsEmpty())Load.Add(Bridge.Sections.Last());
                    Load.Add(Section);
                }
                Bridge.Sections.Add(Section);
            }
        }
    }
}
}
