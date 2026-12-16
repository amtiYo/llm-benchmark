#pragma once
#include "TideWorld.h"

namespace Tide::Highways
{
// Probe a coarse relief map once per island. Contour roads share nodes, so two
// towns can use the same pass and then diverge at a single real junction.
constexpr int Width=129;
constexpr int Area=Width*Width;
constexpr double Interval=2.*SeaExtent/(Width-1.);
inline int CellAt(double A){return FMath::Clamp(FMath::RoundToInt32((SeaExtent+A)/Cell),0,Cells);}
struct FNode
{
    V P=V::ZeroVector;
    V Axis=V::ZeroVector;
    double Bed=0.,Cost=1.e10;
    TArray<int32,TInlineAllocator<4>> Adj;
    int32 Previous=-1,Home=-1;
    float Drag=0.f;
    bool Open=false,Closed=false,Fixed=false,Gate=false;
};
struct FOption
{
    double Estimate;
    int Id;
    bool operator<(const FOption& Other)const{return Estimate<Other.Estimate;}
};
struct FLink
{
    int A,B;
    double Value;
    bool operator<(const FLink& Other)const{return Value<Other.Value;}
};
struct FEarth
{
    int Id;
    double Dist=1.e6,Ground=0.,Road=0.,Target=0.,Strength=0.;
};

struct FPlanner
{
    FMatch& M;
    TArray<FNode> Nodes;
    TArray<int32> Access[24];
    int32 Level[24]{};
    int32 Group[24]{};
    TSet<int32> Joined;
    TArray<int32> Lookup;
    TArray<FEarth> Grading;
    explicit FPlanner(FMatch& Map):M(Map){}

    void Survey()
    {
        Nodes.SetNum(Area);
        for(int Y=1;Y<Width-1;++Y)for(int X=1;X<Width-1;++X)
        {
            FNode& N=Nodes[X+Y*Width];
            N.P=M.Ground(V(X*Interval-SeaExtent,Y*Interval-SeaExtent,.0));
            N.Bed=N.P.Z;
            if(N.P.Z<.71)continue;
            N.Open=true;
            for(const auto& S:M.Sites)
            {
                if(V::DistSquared2D(N.P,S.Pos)<FMath::Square(S.Size+9.)){N.Open=false;break;}
                if(S.Port)
                {
                    V Q=Local(N.P-S.Pos,S.Axis);
                    if(Q.X>S.Size-19.&&Q.X<S.Size+76.&&FMath::Abs(Q.Y)<27.){N.Open=false;break;}
                }
            }
            if(!N.Open)continue;
            for(const auto& Bridge:M.Bridges)
            {
                V Q=Local(N.P-Bridge.Center,Bridge.Axis);
                // Keep the side of a bridge navigable. A new lane may join
                // the ramp or cross on the bank, never skirt the abutments.
                if(FMath::Abs(Q.Y)<22.&&FMath::Abs(Q.X)<Bridge.Count*8.+4.){N.Open=false;break;}
            }
            if(!N.Open)continue;
            auto& L=M.G(CellAt(N.P.X),CellAt(N.P.Y));
            N.Drag=.56*Step(3.2,.35,N.P.Z)+1.62*Step(.977,.68,M.Normal(N.P).Z)+.85*L.Road;
        }
        for(int I=0;I<M.Sites.Num();++I)
        {
            Group[I]=I;
            const auto& Site=M.Sites[I];
            for(int Q:{-1,1})
            {
                if(Site.Port&&Q==1)continue;
                V Dir0=Site.Axis*Q;
                V Outer=Site.Pos+Dir0*(Site.Size+11.);
                if(M.Height(Outer)<.37)continue;
                int Anchor=Nodes.AddDefaulted(2);
                Nodes[Anchor].P=Site.Pos+Dir0*(Site.Size*.764);
                Nodes[Anchor].Bed=Site.Pos.Z;Nodes[Anchor].Fixed=true;
                Nodes[Anchor].Home=I;
                auto& Entry=Nodes[Anchor+1];
                Entry.P=Outer;Entry.Axis=Dir0;Entry.Home=I;Entry.Gate=true;
                Entry.Bed=FMath::Clamp(Mix(Site.Pos.Z,M.Height(Outer),.37),Site.Pos.Z-1.42,Site.Pos.Z+1.42);
                Entry.P.Z=Entry.Bed;
                Access[I].Add(Anchor+1);
            }
        }
    }

    void AddEdge(int A,int B)
    {
        if(A==B)return;
        Nodes[A].Adj.AddUnique(B);Nodes[B].Adj.AddUnique(A);
    }
    bool Route(int Source,int Dest)
    {
        if(Access[Source].IsEmpty()||Access[Dest].IsEmpty())return false;
        int Key=FMath::Min(Source,Dest)*32+FMath::Max(Source,Dest);
        if(Joined.Contains(Key))return false;
        Joined.Add(Key);
        const V Goal=M.Sites[Dest].Pos;
        const double Distance=Source<M.Sites.Num()?V::Dist2D(M.Sites[Source].Pos,Goal):V::Dist2D(Nodes[Access[Source][0]].P,Goal)+38.;
        TArray<FOption,TInlineAllocator<512>> Open;
        for(auto& N:Nodes){N.Closed=false;N.Cost=1.e10;N.Previous=-1;}
        for(int G:Access[Source])
        {
            auto& N=Nodes[G];
            N.Cost=0.;Open.HeapPush(FOption{V::Dist2D(N.P,Goal),G});
        }
        int Last=-1;
        double FinalCost=1.e9;
        auto Visit=[&](int Id,int Other)
        {
            const auto& From=Nodes[Id];
            auto& To=Nodes[Other];
            if(To.Closed||(!To.Open&&!To.Gate)||From.Cost>=To.Cost)return;
            V V0=To.P-From.P;
            double Span=V0.Size2D();
            if(Span<5.3)return;
            const V D=Flat(V0)/Span;
            if((From.Gate&&(From.Axis|D)<.196)||(To.Gate&&(To.Axis|D)>-.196))return;
            V In=From.Previous>=0?(From.P-Nodes[From.Previous].P).GetSafeNormal2D():From.Axis;
            double Dot=FMath::Clamp(In|D,-1.,1.);
            if(Dot<.03)return;
            double Bend=FMath::Square(1.-Dot);
            if(To.Gate)Bend+=FMath::Square(1.+(To.Axis|D));
            V Mid=(To.P+From.P)*.5;
            double MidH=M.Height(Mid);
            if(MidH<.42)return;
            if(MidH<23.)for(const auto& Bridge:M.Bridges)
            {
                V Q=Local(Mid-Bridge.Center,Bridge.Axis);
                if(FMath::Abs(Q.Y)<19.24&&FMath::Abs(Q.X)<Bridge.Count*8.+3.)return;
            }
            double Shore=0.;
            if(MidH<11.||FMath::Min(From.P.Z,To.P.Z)<8.)
            {
                double Lower=FMath::Min(M.Height(From.P+V0*.25),M.Height(From.P+V0*.75));
                if(Lower<.32)return;
                const V Across=Side(D)*4.3;
                double Bay=FMath::Min(M.Height((To.P+From.P)*.5+Across),M.Height((To.P+From.P)*.5-Across));
                Shore=Step(3.2,.12,Lower)*.68+Step(2.4,-.14,Bay)*.89;
            }
            double Slope=FMath::Abs(V0.Z)/Span;
            double Relief=FMath::Abs(MidH-(To.P.Z+From.P.Z)*.5);
            double Grade=FMath::Max(.0,Slope-.138);
            bool Reuse=From.Adj.Contains(Other);
            double Cost=From.Cost+Span*(Reuse?.61:1.+.54*(From.Drag+To.Drag)+Shore)+
                (Reuse?.19:1.)*(Span*(26.2*Grade*Grade+.34*Slope)+FMath::Max(0.,Relief-.96)*1.45)+53.*Bend;
            if(Cost>=To.Cost||Cost>=FinalCost)return;
            To.Cost=Cost;To.Previous=Id;
            if(To.Gate)
            {
                Last=Other;FinalCost=Cost;
            }
            else Open.HeapPush(FOption{Cost+V::Dist2D(To.P,Goal)*.991,Other});
        };
        int Budget=2200;
        while(!Open.IsEmpty()&&--Budget>0)
        {
            FOption Top;Open.HeapPop(Top,EAllowShrinking::No);
            int Id=Top.Id;
            auto& N=Nodes[Id];
            if(N.Closed)continue;
            if(Top.Estimate>=FinalCost+M.Sites[Dest].Size+12.)break;
            N.Closed=true;
            if(V::Dist2D(N.P,Goal)<M.Sites[Dest].Size+64.)
                for(int G:Access[Dest])if(V::DistSquared2D(N.P,Nodes[G].P)<42.*42.)Visit(Id,G);
            if(N.Gate)
            {
                int GX=FMath::RoundToInt32((N.P.X+SeaExtent)/Interval);
                int GY=FMath::RoundToInt32((N.P.Y+SeaExtent)/Interval);
                for(int Y=GY-2;Y<=GY+2;++Y)for(int X=GX-2;X<=GX+2;++X)
                {
                    if(X<1||X>=Width-1||Y<1||Y>=Width-1)continue;
                    V D=Nodes[X+Y*Width].P-N.P;
                    double L=D.Size2D();
                    if(L>12.&&L<42.1)Visit(Id,X+Y*Width);
                }
            }
            else
            {
                constexpr int Steps[][2]={{0,1},{0,-1},{1,0},{-1,0},{1,1},{1,-1},{-1,1},{-1,-1},
                    {2,1},{2,-1},{-2,1},{-2,-1},{1,2},{1,-2},{-1,2},{-1,-2}};
                int X=Id%Width,Y=Id/Width;
                for(auto& Step0:Steps)
                {
                    int X1=X+Step0[0],Y1=Y+Step0[1];
                    if(X1<=0||X1>=Width-1||Y1<=0||Y1>=Width-1)continue;
                    Visit(Id,X1+Y1*Width);
                }
            }
        }
        if(Last<0||FinalCost>Distance*4.82+195.)return false;
        for(int Id=Last;Id>=0;Id=Nodes[Id].Previous)
        {
            if(Nodes[Id].Gate)AddEdge(Id-1,Id);
            if(Nodes[Id].Previous>=0)AddEdge(Id,Nodes[Id].Previous);
        }
        ++Level[Source];++Level[Dest];
        int Old=Group[Source],New=Group[Dest];
        for(int I=0;I<M.Sites.Num();++I)if(Group[I]==Old)Group[I]=New;
        return true;
    }

    void Landings()
    {
        int Virtual=M.Sites.Num();
        for(int I=0;I<M.Bridges.Num();++I)
        {
            auto& Road=M.Roads[I];
            const auto& Bridge=M.Bridges[I];
            for(int Side0=0;Side0<2;++Side0)
            {
                int Home=Bridge.Join[Side0];
                if(Home<0||Virtual>=24)continue;
                int A=Nodes.AddDefaulted(2);
                V F=Bridge.Axis*(Side0==0?-1.:1.);
                V Boundary=Side0==0?Road.Points[0]:Road.Points.Last();
                auto& Vertex=Nodes[A];
                Vertex.P=Boundary;Vertex.P.Z=M.Height(Boundary);
                Vertex.Bed=Vertex.P.Z;Vertex.Fixed=true;
                auto& Gate0=Nodes[A+1];
                Gate0.P=Vertex.P+F*14.;
                Gate0.P.Z=FMath::Clamp(M.Height(Gate0.P),Vertex.P.Z-3.1,Vertex.P.Z+3.1);
                Gate0.Axis=F;Gate0.Gate=true;Gate0.Bed=Gate0.P.Z;
                Group[Virtual]=Virtual;Access[Virtual].Add(A+1);
                int Before=Level[Home];
                if(!Route(Virtual,Home))
                {
                    int Closest=-1;
                    double Best=1.e12;
                    for(int End:Access[Home])
                    {
                        double D=V::DistSquared2D(Nodes[End].P,Gate0.P);
                        if(D<Best){Closest=End;Best=D;}
                    }
                    if(Closest>=0)
                    {
                        V P0=Gate0.P,P1=Nodes[Closest].P;
                        AddEdge(A,A+1);
                        int From=A+1;
                        int N=FMath::Max(1,FMath::CeilToInt32(V::Dist2D(P0,P1)/27.));
                        for(int J=1;J<N;++J)
                        {
                            int Id=Nodes.AddDefaulted();
                            auto& Q=Nodes[Id];
                            Q.P=M.Ground(FMath::Lerp(P0,P1,double(J)/N));
                            Q.Bed=Q.P.Z;AddEdge(From,Id);From=Id;
                        }
                        AddEdge(From,Closest);
                        AddEdge(Closest,Closest-1);
                    }
                }
                Level[Home]=Before;
                ++Virtual;
            }
        }
    }

    void Connect()
    {
        TArray<FLink> Spine,Shores;
        for(int I=0;I<M.Sites.Num();++I)for(int J=I+1;J<M.Sites.Num();++J)
        {
            const auto& A=M.Sites[I];const auto& B=M.Sites[J];
            if(A.Port&&B.Port)continue;
            double Span=V::Distance(A.Pos,B.Pos);
            if(Span>(A.Port||B.Port?647.:823.))continue;
            double Grade=FMath::Abs(A.Pos.Z-B.Pos.Z)/Span;
            V Heading=(B.Pos-A.Pos).GetSafeNormal2D();
            double Bend=2.-FMath::Abs(A.Axis|Heading)-FMath::Abs(B.Axis|Heading);
            double Score=Span*(1.+FMath::Max(.0,Grade-.15)*1.8)+Bend*26.;
            if(A.Port||B.Port)Shores.Add({A.Port?I:J,A.Port?J:I,Score});
            else Spine.Add({I,J,Score});
        }
        Spine.Sort();Shores.Sort();
        // Choose a spanning tree over reachable sites, then add a handful of
        // alternative passes before connecting the quays, one branch apiece.
        for(auto& L:Spine)if(Group[L.A]!=Group[L.B])Route(L.A,L.B);
        int Extra=0;
        for(auto& L:Spine)
        {
            if(Extra>=4||L.Value>617.)break;
            if(Level[L.A]>=4||Level[L.B]>=4)continue;
            if(Level[L.A]>1&&Level[L.B]>1&&L.Value>417.)continue;
            if(Route(L.A,L.B))++Extra;
        }
        for(auto& L:Shores)
        {
            if(Level[L.A]!=0)continue;
            if(Level[L.B]>=4&&L.Value>431.)continue;
            Route(L.A,L.B);
        }
        for(auto& L:Shores)if(!Level[L.A])Route(L.A,L.B);
    }

    void Relax()
    {
        // Match the grade at junctions before laying out either approach.
        // Penalize sharp changes while bounding cuts and fills around a pass.
        TArray<int> Active;
        for(int Id=0;Id<Nodes.Num();++Id)
            if(!Nodes[Id].Adj.IsEmpty()&&!Nodes[Id].Fixed)Active.Add(Id);
        // Propagate reachable height intervals outwards from town plazas
        // and bridge ramps. A steep mid-route rise must begin far enough
        // back for the available distance on both sides of the summit.
        struct FBound{double Low=.65,High=1.e5,FromPeak=.0,FromBase=.0;};
        TArray<FBound> Bounds;
        Bounds.SetNum(Nodes.Num());
        for(int Id:Active)if(Nodes[Id].Gate)
        {
            double Reach=Nodes[Id].Home<0?2.45:2.08;
            Bounds[Id]={FMath::Max(.65,Nodes[Id-1].P.Z-Reach),Nodes[Id-1].P.Z+Reach};
        }
        for(int It=0;It<48;++It)
        {
            bool Moved=false;
            for(int K=0;K<Active.Num();++K)
            {
                const int Index=Active[It&1?Active.Num()-K-1:K];
                auto& B=Bounds[Index];
                const auto& N=Nodes[Index];
                if(N.Gate)continue;
                for(int Id:N.Adj)
                {
                    const double Limit=V::Dist2D(Nodes[Id].P,N.P)*.221;
                    double Lo=Bounds[Id].Low-Limit,Hi=Bounds[Id].High+Limit;
                    if(B.High>Hi+.0001){B.High=Hi;B.FromBase=Bounds[Id].FromBase+Limit;Moved=true;}
                    if(B.Low<Lo-.0001){B.Low=Lo;B.FromPeak=Bounds[Id].FromPeak+Limit;Moved=true;}
                }
            }
            if(!Moved)break;
        }
        for(int Iter=0;Iter<59;++Iter)
        {
            for(int K=0;K<Active.Num();++K)
            {
                int Index=Active[Iter&1?Active.Num()-K-1:K];
                auto& N=Nodes[Index];
                double Sum=N.Bed*.014,Weight=.014;
                for(int Id:N.Adj)
                {
                    const V P=Nodes[Id].P;
                    double Length=V::Dist2D(P,N.P);
                    double Slope=(P.Z-N.P.Z)/Length;
                    double Excess=FMath::Max(.0,FMath::Abs(Slope)-.203);
                    double Move=P.Z-FMath::Sign(Slope)*FMath::Min(.203,FMath::Abs(Slope))*Length;
                    double K0=7.8/Length;
                    Sum+=K0*(P.Z*.11+Move*(.89+Excess*8.));
                    Weight+=K0*(1.+Excess*8.);
                }
                if(N.Gate)
                {
                    const V Base=Nodes[Index-1].P;
                    double Range=N.Home>=0?2.12:2.99;
                    N.P.Z=FMath::Max(.65,FMath::Clamp(Sum/Weight,Base.Z-Range,Base.Z+Range));
                }
                else
                {
                    // Absorb a sustained climb into a longer cutting instead of
                    // leaving a step where a mountain pass reaches a port.
                    const auto& Band=Bounds[Index];
                    // If the entire pass is steeper than the design grade,
                    // distribute the extra rise by distance from each end.
                    // A midpoint split would move the first bend abruptly.
                    if(Band.High<Band.Low)
                    {
                        double Progress=Band.FromBase/FMath::Max(.01,Band.FromBase+Band.FromPeak);
                        N.P.Z=Mix(Band.High,Band.Low,Progress);
                    }
                    else N.P.Z=FMath::Clamp(Sum/Weight,Band.Low,Band.High);
                }
            }
        }
    }

    // Only the two straightest opposing branches have right of way. Mark
    // them as a continuous centreline so bends flow through three-way joins.
    int Pair(int Prev,int Id)const
    {
        const auto& N=Nodes[Id];
        if(N.Adj.Num()<=1)return -1;
        if(N.Adj.Num()==2)return N.Adj[0]==Prev?N.Adj[1]:N.Adj[0];
        double Best=-.37;
        int A=-1,B=-1;
        for(int I=0;I<N.Adj.Num();++I)for(int J=I+1;J<N.Adj.Num();++J)
        {
            V D=(Nodes[N.Adj[I]].P-N.P).GetSafeNormal2D();
            V E=(Nodes[N.Adj[J]].P-N.P).GetSafeNormal2D();
            if((D|E)<Best){Best=D|E;A=N.Adj[I];B=N.Adj[J];}
        }
        return A==Prev?B:B==Prev?A:-1;
    }

    void Paint(const FRoad& Line)
    {
        double Core=Line.Width*.5;
        for(int I=1;I<Line.Points.Num();++I)
        {
            V A=Line.Points[I-1],B=Line.Points[I],Mid=(A+B)*.5;
            V D=(B-A).GetSafeNormal2D();
            double Len=V::Dist2D(A,B);
            if(Len<.01)continue;
            double Rise=(B.Z-A.Z)/Len;
            // Each map vertex receives its nearest perpendicular road
            // profile exactly once, regardless of curve sampling density.
            constexpr double Reach=29.;
            for(int Y=CellAt(Mid.Y-Reach);Y<=CellAt(Mid.Y+Reach);++Y)
            for(int X=CellAt(Mid.X-Reach);X<=CellAt(Mid.X+Reach);++X)
            {
                V Offset=Local(V(X*Cell-SeaExtent-Mid.X,Y*Cell-SeaExtent-Mid.Y,0.),D);
                double U=FMath::Clamp(Offset.X,-Len*.5,Len*.5);
                double Dist2=FMath::Square(Offset.X-U)+Offset.Y*Offset.Y;
                if(Dist2>26.*26.)continue;
                int Id=X+Y*Stride;
                auto& L=M.G(X,Y);
                if(L.Road>.47f||(L.H<.01f&&(Dist2>=91.||L.H< -3.1f)))continue;
                if(L.H<.71f)
                {
                    bool Channel=false;
                    for(const auto& Bridge:M.Bridges)
                    {
                        V Q=Local(Mid+Rot(Offset,D)-Bridge.Center,Bridge.Axis);
                        if(FMath::Abs(Q.Y)<13.4&&FMath::Abs(Q.X)<Bridge.Count*8.+3.74){Channel=true;break;}
                    }
                    if(Channel)continue;
                }
                double Z0=Mid.Z+U*Rise-.037*Sat(FMath::Abs(Offset.Y)/Core);
                double OffsetH=FMath::Abs(Z0-L.H);
                double Edge=FMath::Min(26.,Core+10.77+OffsetH*1.14);
                if(Dist2>=Edge*Edge)continue;
                int32& Ref=Lookup[Id];
                if(Ref<0)
                {
                    Ref=Grading.AddDefaulted();
                    Grading[Ref].Id=Id;Grading[Ref].Ground=L.H;
                }
                FEarth& E=Grading[Ref];
                if(Dist2>=E.Dist)continue;
                E.Dist=Dist2;
                double Dist=FMath::Sqrt(Dist2);
                E.Road=Step(Core+2.18,Core-1.,Dist);
                E.Strength=Step(Edge,Core+.71,Dist)*Step(.99,.53,L.Pad)*
                    FMath::Max(Step(.03,.78,L.H),Step(9.42,Core+.87,Dist));
                E.Target=Z0;
            }
        }
    }

    void Trace(TArray<int>& List)
    {
        if(List.Num()<2)return;
        TArray<V> P,Prev;
        for(int I:List)P.Add(Nodes[I].P);
        // Keep shared locations exact, and round the intermediate bends.
        for(int It=0;It<3;++It)
        {
            Prev=P;
            for(int J=1;J<P.Num()-1;++J)
            {
                const auto& N=Nodes[List[J]];
                if(N.Gate||N.Adj.Num()!=2)continue;
                V Mid=Prev[J-1]*.5+Prev[J+1]*.5;
                V Q=Prev[J]+(Mid-Prev[J])*.48;
                if(M.Height(Q)<.41||M.G(CellAt(Q.X),CellAt(Q.Y)).Pad>.42)continue;
                Q.Z=FMath::Clamp(Q.Z,N.P.Z-2.69,N.P.Z+2.69);
                P[J]=Q;
            }
        }
        FRoad& Line=M.Roads.AddDefaulted_GetRef();
        Line.Width=6.9+Hash(List[0]*2143+List.Last()*1457)*.78;
        Line.Points.Add(P[0]);
        for(int J=0;J<P.Num()-1;++J)
        {
            double Span=V::Dist2D(P[J],P[J+1]);
            if(Span<.01)continue;
            auto Direction=[&](int Id)
            {
                const auto& N=Nodes[List[Id]];
                V Chord=P[FMath::Min(Id+1,P.Num()-1)]-P[FMath::Max(0,Id-1)];
                double Scale=Span/FMath::Max(.01,Chord.Size2D());
                V V0=Chord*Scale;
                if(N.Gate&&FMath::Abs(Chord.GetSafeNormal2D()|N.Axis)>.66)
                {
                    V0.X=N.Axis.X*Span*FMath::Sign(Chord|N.Axis);
                    V0.Y=N.Axis.Y*Span*FMath::Sign(Chord|N.Axis);
                    V0.Z*=.77;
                }
                V0.Z=FMath::Clamp(V0.Z,-Span*.39,Span*.39);
                return V0;
            };
            V A=P[J],B=P[J+1],D0=Direction(J),D1=Direction(J+1);
            int Steps=FMath::CeilToInt32(Span/2.63);
            for(int K=1;K<=Steps;++K)
            {
                double U=double(K)/Steps,Q=1.-U;
                V Point=FMath::Lerp(A,B,Smooth(U))+D0*(U*Q*Q)-D1*(U*U*Q);
                Point.Z=FMath::Max(.59,Point.Z);
                Line.Points.Add(Point);
            }
        }
        Paint(Line);
    }

    void FairJunctions()
    {
        // Solve for one continuous ground height per vertex, including roads
        // laid to meet the bridges. Preserve the deck, the channel underneath
        // it, the town slabs and open water. The stricter slope constraints
        // apply to the carriageway, while the bank can absorb the cut.
        struct FVertex
        {
            int32 Id;float Height,Limit,Trust;
            float Side;
        };
        TArray<FVertex> Surface;
        Surface.Reserve(Grading.Num());
        TArray<int> Active;
        auto& Grid=M.Grid;
        auto Flag=[&](int Id)
        {
            if(Id<Stride+1||Id>Grid.Num()-Stride-2||Lookup[Id]==-2)return;
            auto& L=Grid[Id];
            if(L.H<.08||L.Pad>.86)return;
            V P=V((Id%Stride)*Cell-SeaExtent,(Id/Stride)*Cell-SeaExtent,.0);
            for(const auto& Bridge:M.Bridges)
            {
                V Q=Local(P-Bridge.Center,Bridge.Axis);
                if(FMath::Abs(Q.Y)<13.4&&FMath::Abs(Q.X)<Bridge.Count*8.+3.74)return;
            }
            float Verge=Lookup[Id]>=0?float(Grading[Lookup[Id]].Dist):100.f;
            bool Paved=L.Road>.17f||Verge<19.f;
            float Hold=FMath::Max(float(Step(.48,.92,L.Pad)*.56),Paved?.004f:Verge<49?.017f:.048f);
            float Slope=Paved?.209f:Verge<44.f?.49f:.75f;
            Lookup[Id]=-2;
            if(Paved)Active.Add(Surface.Num());
            Surface.Add({Id,L.H,Slope,Hold,Verge});
        };
        for(auto& E:Grading)if(E.Dist<215.)Flag(E.Id);
        for(int I=0;I<M.Bridges.Num();++I)
        {
            const auto& Road=M.Roads[I];
            V Normal0=Side(M.Bridges[I].Axis);
            for(const auto& P:Road.Points)for(int J=-6;J<=6;++J)
            {
                V Q=P+Normal0*J*Cell;
                Flag(CellAt(Q.X)+CellAt(Q.Y)*Stride);
            }
        }
        constexpr int Offset[]={1,-1,Stride,-Stride};
        auto Pass=[&](FVertex& E)
        {
            auto& Vertex=Grid[E.Id];
            float H=Vertex.H,Sum=.0,Minimum=1.e7,Maximum=-1.e7;
            int Count=0;
            for(int D:Offset)
            {
                const auto& Other=Grid[E.Id+D];
                if(Other.H<.075f)continue;
                if(E.Limit<.4f&&Other.Road<.065f)continue;
                Minimum=FMath::Min(Minimum,Other.H);Maximum=FMath::Max(Maximum,Other.H);
                Sum+=Other.H;++Count;
            }
            if(Count<2)return;
            float Fair=FMath::Lerp(H,Sum/Count,E.Limit<.4f?.57f:.29f);
            float MaxDiff=E.Limit*float(Cell);
            if(Maximum-Minimum>2.f*MaxDiff)Fair=FMath::Lerp(Fair,.5f*(Minimum+Maximum),.77f);
            else Fair=FMath::Clamp(Fair,Maximum-MaxDiff,Minimum+MaxDiff);
            Vertex.H=FMath::Lerp(Fair,E.Height,E.Trust);
        };
        for(int K=0;K<50;++K)
        {
            if(K%4==3)
            {
                for(int I=0;I<Surface.Num();++I)Pass(Surface[I]);
            }
            else
                for(int I=0;I<Active.Num();++I)Pass(Surface[Active[K&1?Active.Num()-1-I:I]]);
        }
        for(auto& R:M.Roads)for(auto& P:R.Points)
        {
            bool Deck=false;
            for(auto& B:M.Bridges)
            {
                V D=Local(P-B.Center,B.Axis);
                if(FMath::Abs(D.Y)<6.&&FMath::Abs(D.X)<B.Count*8.+2.61){Deck=true;break;}
            }
            if(!Deck)P.Z=M.Height(P);
        }
    }

    void Construct()
    {
        Lookup.Init(-1,M.Grid.Num());
        Grading.Reserve(43500);
        TSet<uint64> Used;
        auto Mark=[](int A,int B){return uint64(FMath::Min(A,B))<<32|uint64(FMath::Max(A,B));};
        // First trace paths with distinct ends, then any pure cycles.
        int Initial=M.Roads.Num();
        for(int Pass=0;Pass<=1;++Pass)
        for(int I=0;I<Nodes.Num();++I)
        {
            if(Nodes[I].Adj.IsEmpty())continue;
            for(int J:Nodes[I].Adj)
            {
                if(Pass==0&&Pair(J,I)>=0)continue;
                if(Used.Contains(Mark(I,J)))continue;
                TArray<int> List;
                List.Add(I);
                int Current=J,From=I;
                while(Current>=0&&!Used.Contains(Mark(Current,From)))
                {
                    List.Add(Current);Used.Add(Mark(Current,From));
                    int To=Pair(From,Current);
                    From=Current;Current=To;
                }
                Trace(List);
            }
        }
        for(const auto& E:Grading)
        {
            auto& L=M.Grid[E.Id];
            L.H=Mix(E.Ground,E.Target,E.Strength);
            L.Road=FMath::Max<double>(L.Road,E.Road);
            L.Soil=FMath::Max<double>(L.Soil,E.Road);
        }
        FairJunctions();
        int Count=0;
        for(int I=0;I<M.Sites.Num();++I)Count+=Level[I]>0;
        UE_LOG(LogTemp,Display,TEXT("RIPTIDE survey %d linked sites, %d new corridors, %d cells"),Count,M.Roads.Num()-Initial,Grading.Num());
    }
};
inline void Build(FMatch& Map)
{
    FPlanner Plan(Map);
    Plan.Survey();Plan.Landings();Plan.Connect();Plan.Relax();Plan.Construct();
}
}
