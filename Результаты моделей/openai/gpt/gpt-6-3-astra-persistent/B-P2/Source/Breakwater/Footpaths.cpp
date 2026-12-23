#include "Footpaths.h"
#include "Raid.h"
#include "Async/ParallelFor.h"
#include "Algo/Reverse.h"

using namespace BW;

namespace Marching
{
    static uint8 CostAt(const FIsland& I,int X,int Y)
    {
        const auto& Cell=I.At(X,Y);
        if(Cell.H<=-61) return 185;
        float DX=I.H(X+1,Y)-I.H(X-1,Y);
        float DY=I.H(X,Y+1)-I.H(X,Y-1);
        float AngleSq=(DX*DX+DY*DY)/(300.f*300.f);
        if(AngleSq>1.49f) return 255;
        float Ratio=Cell.Road<334?10.f:(Cell.Urban>178?12.f:14.f);
        return (uint8)FMath::Min(192.f,Ratio+AngleSq*24.f+Ramp(.54f,1.35f,AngleSq)*75.f);
    }
    static bool Blocking(const FBarrier& S,const FStageSet& Set)
    {
        const auto& Piece=Set.Pieces[S.Piece];
        return !Piece.Broken && Piece.Type!=EStuff::Shrub;
    }
    static FORCEINLINE float GapSq(const FBarrier& B,const FVector& P)
    {
        double Dx=FMath::Max(0.,FMath::Abs(P.X)-B.Half.X),Dy=FMath::Max(0.,FMath::Abs(P.Y)-B.Half.Y);
        return Dx*Dx+Dy*Dy;
    }
    static FVector Extents(const FBarrier& B,double Padding)
    {
        return {FMath::Abs(B.C)*B.Half.X+FMath::Abs(B.S)*B.Half.Y+Padding,
            FMath::Abs(B.S)*B.Half.X+FMath::Abs(B.C)*B.Half.Y+Padding,0};
    }
    static FORCEINLINE float Estimate(int DX,int DY)
    {
        int32 U=FMath::Abs(DX),V=FMath::Abs(DY);
        return FMath::Max(U,V)+.41421356f*FMath::Min(U,V);
    }
}

void FFootpaths::Bake(FRaid& Match)
{
    Raid=&Match;
    const auto& Land=Raid->Island;
    const auto& Set=Raid->Field;
    constexpr int W=FIsland::Width;
    Cost.SetNumUninitialized(W*W);
    Locator.SetNumZeroed(W*W);
    Columns.SetNumUninitialized(Deck);
    Visited.SetNumZeroed(Set.Barriers.Num());
    ParallelFor(W,[&](int Y){
        for(int X=0;X<W;++X) Cost[FIsland::Index(X,Y)]=Marching::CostAt(Land,X,Y);
    });
    for(const FBarrier& Shape:Set.Barriers)
        if(Marching::Blocking(Shape,Set)) Stamp(Shape,0,0,W-1,W-1);
    Span();
    // Route-scale samples favour roads and gentle slopes, with a large
    // penalty for swimming or picking through a dense stand of boulders.
    constexpr int M=FIsland::Cells/4+1;
    Macro.SetNumUninitialized(M*M);
    ParallelFor(M,[&](int Y){
        for(int X=0;X<M;++X)
        {
            int32 SumRate=0,N=0;
            for(int DY=-2;DY<=2;++DY)
            for(int DX=-2;DX<=2;++DX)
            {
                int U=FMath::Clamp(X*4+DX,0,W-1),V=FMath::Clamp(Y*4+DY,0,W-1);
                int32 C=Cost[FIsland::Index(U,V)];
                if(C<255) { SumRate+=C; ++N; }
            }
            int Value=N>0?SumRate/N+(25-N)*17/FMath::Max(N,3):224;
            Macro[Y*M+X]=FMath::Min(Value,248);
        }
    });
    Span();
    Beaches.Reset();
    // Plot gentle, open sections of shore. A target past a sheer cliff is
    // useless even if it is the closest point of dry land.
    for(int Y=5;Y<W-5;Y+=3)
    for(int X=5;X<W-5;X+=3)
    {
        const auto& Site=Land.At(X,Y);
        if(Site.H<16 || Site.H>258 || Cost[FIsland::Index(X,Y)]>24) continue;
        FVector Point(FIsland::Coord(X),FIsland::Coord(Y),Site.H);
        FVector Normal=Land.Normal(Point);
        if(Normal.Z<.845 || Normal.Z>.9996) continue;
        FVector Ocean=Normal.GetSafeNormal2D();
        if(Land.Ground(Point+Ocean*820)>-101 || Land.Ground(Point-Ocean*298)<10) continue;
        bool Clear=true;
        for(int I=-1;I<8;++I)
        {
            FVector Q=Point+Ocean*(I*111.);
            Q.Z=FMath::Max(-113.,Land.Ground(Q));
            if((Q.Z>-98 && Land.Normal(Q).Z<.78) || !Set.Room(Q+Up(8),62,156)) {Clear=false;break;}
        }
        if(Clear) Beaches.Add(Point);
    }
    Nodes.Reserve(8192);
    Shelves.Reserve(11700);
    Frontier.Reserve(3840);
}
void FFootpaths::Stamp(const FBarrier& B,int32 West,int32 North,int32 EastEnd,int32 South)
{
    using I=FIsland;
    FVector V=Marching::Extents(B,158);
    int X0=FMath::Max(West,I::Bin(B.Center.X-V.X)),X1=FMath::Min(EastEnd,I::Bin(B.Center.X+V.X));
    int Y0=FMath::Max(North,I::Bin(B.Center.Y-V.Y)),Y1=FMath::Min(South,I::Bin(B.Center.Y+V.Y));
    for(int Y=Y0;Y<=Y1;++Y)
    for(int X=X0;X<=X1;++X)
    {
        int Id=I::Index(X,Y);
        auto& Rate=Cost[Id];
        if(Rate==255) continue;
        float Z=FMath::Max(-113.f,Raid->Island.At(X,Y).H);
        auto Point=B.Local({I::Coord(X),I::Coord(Y),Z});
        float High=B.High(Point.X);
        if(High<Z+40 || B.Low(Point.X)>Z+175) continue;
        float Gap=Marching::GapSq(B,Point);
        if(Gap<82*82) Rate=255;
        else if(Gap<162*162) Rate=FMath::Max<uint8>(Rate,36);
    }
}
void FFootpaths::Invalidate(FVector P,float Range)
{
    if(!Raid) return;
    using I=FIsland;
    Range+=210;
    int X0=I::Bin(P.X-Range),X1=I::Bin(P.X+Range),Y0=I::Bin(P.Y-Range),Y1=I::Bin(P.Y+Range);
    for(int Y=Y0;Y<=Y1;++Y)
    for(int X=X0;X<=X1;++X)
        Cost[I::Index(X,Y)]=Marching::CostAt(Raid->Island,X,Y);
    Raid->Field.Nearby(P,Range+305,[&](int Id,const FBarrier& Shape)
    {
        if(Marching::Blocking(Shape,Raid->Field)) Stamp(Shape,X0,Y0,X1,Y1);
    });
    const auto& T=Raid->Island.Strait;
    if(T.Site>=0 && FVector::Dist2D(P,T.At(.5f*T.Length()))<.5f*T.Length()+Range+1360) Span();
}

void FFootpaths::Window(FVector P)
{
    const FStageSet& Set=Raid->Field;
    const FIsland& Land=Raid->Island;
    if(Visited.Num()<Set.Barriers.Num()) Visited.SetNumZeroed(Set.Barriers.Num());
    ++Version;
    Base=FVector(P.X-Pitch*Half,P.Y-Pitch*Half,0);
    Shelves.Reset();
    for(int Y=0;Y<Count;++Y)
    for(int X=0;X<Count;++X)
    {
        auto& Cell=Columns[Y*Count+X];
        Cell.Ground=Land.Ground(Base.X+X*Pitch,Base.Y+Y*Pitch);
        Cell.First=-1;
    }
    Set.Nearby(P,Pitch*Half+65,[&](int Id,const FBarrier& Shape)
    {
        if(Visited[Id]==Version || !Marching::Blocking(Shape,Set)) return;
        Visited[Id]=Version;
        FVector Width=Marching::Extents(Shape,33.1);
        FVector O=Shape.Center-Base;
        int X0=FMath::Max(0,FMath::CeilToInt32((O.X-Width.X)/Pitch));
        int X1=FMath::Min(Count-1,FMath::FloorToInt32((O.X+Width.X)/Pitch));
        int Y0=FMath::Max(0,FMath::CeilToInt32((O.Y-Width.Y)/Pitch));
        int Y1=FMath::Min(Count-1,FMath::FloorToInt32((O.Y+Width.Y)/Pitch));
        for(int Y=Y0;Y<=Y1;++Y)
        for(int X=X0;X<=X1;++X)
        {
            FVector Local=Shape.Unrotate(FVector(X*Pitch,Y*Pitch,0)-O);
            if(Marching::GapSq(Shape,Local)>33*33) continue;
            FRouteColumn& Column=Columns[Y*Count+X];
            float Top=Shape.High(Local.X);
            if(Top<=Column.Ground-.5f) continue;
            int32 Next=Column.First;
            Column.First=Shelves.Add({Next,float(Shape.Low(Local.X)),Top,Shape.RampZ!=0.f?Id+1:0});
        }
    });
}
bool FFootpaths::Scan(int32 Index,float Height,float& Surface,int32& Tier,float& Rate) const
{
    const FRouteColumn& Cell=Columns[Index];
    const float Earth=FMath::Max(-114.f,Cell.Ground);
    float Floor=Earth,Roof=MAX_flt;
    for(int I=Cell.First;I>=0;I=Shelves[I].Next)
    {
        const auto& S=Shelves[I];
        if(S.High<=Height+(S.Ramp?55.f:38.2f))
            Floor=FMath::Max(Floor,S.High);
        else
            Roof=FMath::Min(Roof,S.Low);
    }
    if(Floor+173.f>Roof || Floor>Height+55.f || Height-Floor>322.f) return false;
    bool Wet=Floor<-86;
    if(Earth==Floor && !Wet && Floor>Height+48.f) return false;
    Rate=(Wet?2.54f:1.f)+FMath::Min(1.7f,FMath::Abs(Floor-Height)*.008f);
    Tier=FMath::Clamp(int((Floor-Earth+60)*.0042f),0,Layers-1);
    Surface=Floor;
    return true;
}
int32 FFootpaths::SnapCell(FVector Pos) const
{
    using I=FIsland;
    int X=I::Bin(Pos.X),Y=I::Bin(Pos.Y);
    int Origin=I::Index(X,Y);
    if(Cost[Origin]<255) return Origin;
    for(int R=1;R<20;++R)
    {
        int Best=-1;
        float Rate=MAX_flt;
        for(int J=-R;J<=R;++J)
        for(int K=-R;K<=R;K+=(J==R || J==-R?1:2*R))
        {
            if(X+K<0 || Y+J<0 || X+K>I::Cells || Y+J>I::Cells) continue;
            int Id=I::Index(X+K,Y+J);
            if(Cost[Id]==255) continue;
            float Score=Cost[Id]+(K*K+J*J)*9;
            if(Score<Rate){ Best=Id; Rate=Score; }
        }
        if(Best>=0) return Best;
    }
    return Origin;
}

bool FFootpaths::Search(bool Street,int32 Start,FVector From,FVector To,TArray<FVector>& Out,float ExitRange,bool Wide,bool Motor)
{
    using I=FIsland;
    const auto& Land=Raid->Island;
    const int Width=Wide?I::Cells/4+1:(Street?I::Width:Count);
    auto MacroId=[Width](const FVector& Pos)
    {
        return ((I::Bin(Pos.X)+2)/4)+((I::Bin(Pos.Y)+2)/4)*Width;
    };
    if(Wide) Start=MacroId(From);
    const bool Upstairs=!Street && To.Z-Land.Ground(To)>138 && From.Z<To.Z-105;
    const int BudgetNodes=Motor?6340:Wide?14200:(Street?5310:(Upstairs?8650:3660));
    const int Target=Wide?MacroId(To):(Street?SnapCell(To):0);
    const int GX=Street?Target%Width:FMath::RoundToInt32((To.X-Base.X)/Pitch);
    const int GY=Street?Target/Width:FMath::RoundToInt32((To.Y-Base.Y)/Pitch);
    const float CellSize=Street?I::Grid:Pitch;
    const float Reach=Motor?3.7f:Street?.1f:ExitRange/CellSize;
    const float Weight=Motor?2.69f:Wide?2.07f:(Street?2.31f:(Upstairs?2.54f:1.39f));
    Nodes.Reset();
    Frontier.Reset();
    Out.Reset();
    float Original=Marching::Estimate(Start%Width-GX,Start/Width-GY);
    float Near=Original+(Street?0:FMath::Abs(From.Z-To.Z)/62.f);
    int Closest=0;
    int32 Layer=0;
    if(!Street) Layer=FMath::Clamp(int((From.Z-Columns[Start].Ground+60)*.0042f),0,Layers-1);
    Nodes.Add({Start+Layer*Deck,-1,float(From.Z),0.f,false});
    Locator[Start+Layer*Deck]=1;
    Frontier.HeapPush({0,0});
    constexpr int XShift[]={1,0,-1,0,1,-1,-1,1};
    constexpr int YShift[]={0,1,0,-1,1,1,-1,-1};
    bool Reached=false;
    // Architectural ramps at successive storeys share the same XY. A
    // horizontal heuristic alone would search the whole block before turning
    // away from a supply cache to climb the second flight of stairs.
    FVector StairEntry=FVector::ZeroVector;
    const FStructure* House=nullptr;
    if(Upstairs)
    {
        for(auto& Place:Raid->Field.Buildings)
        {
            if(Place.Fallen || FMath::Abs(Place.Half.Y-680)>1 || Place.Half.X>515) continue;
            FRotator Yaw(0,Place.Yaw,0);
            FVector Point=Yaw.UnrotateVector(To-Place.Center);
            if(FMath::Abs(Point.X)>Place.Half.X+1 || FMath::Abs(Point.Y)>Place.Half.Y+1) continue;
            StairEntry=Place.Center+Yaw.RotateVector(FVector(-Place.Half.X+163,-227,17-Place.Half.Z));
            House=&Place;break;
        }
    }
    int Steps=0;
    while(Frontier.Num() && Steps<BudgetNodes)
    {
        FRouteChoice Open;
        Frontier.HeapPop(Open,EAllowShrinking::No);
        if(Nodes[Open.Node].Closed) continue;
        Nodes[Open.Node].Closed=true;
        const FRouteNode Step=Nodes[Open.Node];
        int Position=Street?Step.Cell:Step.Cell%Deck;
        int U=Position%Width,V=Position/Width;
        float Gap=Marching::Estimate(GX-U,GY-V);
        float Alt=Street?0:FMath::Abs(Step.Z-To.Z);
        float Distance=Gap+Alt/62.f;
        ++Steps;
        if(Distance<Near){ Near=Distance; Closest=Open.Node; }
        if(Gap<=Reach && Alt<101.f)
        {
            Closest=Open.Node;
            Reached=true;
            break;
        }
        for(int K=0;K<8;++K)
        {
            int X=U+XShift[K],Y=V+YShift[K];
            if(X<0 || Y<0 || X>=Width || Y>=Width) continue;
            const int Next=Y*Width+X;
            float Z=0,Rate=0;
            int HeightLayer=0;
            if(Wide)
            {
                Z=Cost[I::Index(X*4,Y*4)]<10?float(Land.Strait.Landing.Z):FMath::Max(-114.f,Land.At(4*X,4*Y).H);
                Rate=Macro[Next]*.074f;
                if(Z-Step.Z>506) Rate+=6.f;
            }
            else if(Street)
            {
                if(Cost[Next]==255) continue;
                const bool Bridge=Cost[Next]<10;
                Z=Bridge?float(Land.Strait.Landing.Z):FMath::Max(-114.f,Land.Samples[Next].H);
                if(Motor)
                {
                    if(Z< -44 || FMath::Abs(Z-Step.Z)>(K<4?91:124)) continue;
                    const float D=Bridge?0.f:Land.Samples[Next].Road;
                    Rate=1.f+FMath::Min(1.71f,D*.001f+Ramp(156,426,D)*1.24f);
                    Rate+=Ramp(23,87,FMath::Abs(Z-Step.Z))*.81f;
                    if(Cost[Next]>=36) Rate+=8.7f;
                    if(X>0 && Y>0 && X+1<Width && Y+1<Width &&
                        (Cost[Next+1]==255 || Cost[Next-1]==255 || Cost[Next-Width]==255 || Cost[Next+Width]==255)) Rate+=5.2f;
                    if(K>=4 && (Cost[V*Width+X]==255 || Cost[Y*Width+U]==255)) Rate+=9.f;
                    if(Step.Parent>=0 && Step.Cell-Nodes[Step.Parent].Cell!=Next-Step.Cell) Rate+=.72f;
                }
                else
                {
                    if(Z-Step.Z>168.f && Step.Parent>=0) continue;
                    Rate=Cost[Next]*.074f;
                    if(K>=4 && (Cost[V*Width+X]==255 && Cost[Y*Width+U]==255)) Rate+=3.f;
                }
            }
            else
            {
                if(!Scan(Next,Step.Z,Z,HeightLayer,Rate)) continue;
                if(K>=4)
                {
                    float H0=0,P0=0;
                    int L0=0;
                    if(!Scan(V*Width+X,Step.Z,H0,L0,P0) && !Scan(Y*Width+U,Step.Z,H0,L0,P0))
                        continue;
                }
            }
            float Score=Step.Cost+(K<4?Rate:1.414214f*Rate);
            int32 Key=Next+HeightLayer*Deck;
            int32 Id=Locator[Key]-1;
            if(Id>=0)
            {
                if(Nodes[Id].Closed || Score>=Nodes[Id].Cost) continue;
                Nodes[Id].Parent=Open.Node;
                Nodes[Id].Cost=Score;
                Nodes[Id].Z=Z;
            }
            else
            {
                Id=Nodes.Add({Key,Open.Node,Z,Score,false});
                Locator[Key]=Id+1;
            }
            float Heuristic=Marching::Estimate(GX-X,GY-Y)+(Street?0:FMath::Abs(Z-To.Z)/62.f);
            if(House && To.Z>Z+79.f)
            {
                FVector Q=Base+FVector(X*Pitch,Y*Pitch,Z);
                float H=FMath::Max(0.f,Z-float(StairEntry.Z));
                int StepsLeft=FMath::CeilToInt32((To.Z-Z-63)/315.);
                float StairHeight=FMath::Fmod(H,315.f);
                auto Aim=StairEntry+Right(East(House->Yaw))*FMath::Min(1.f,StairHeight/315.f)*458;
                Heuristic=FVector::Dist2D(Aim,Q)/Pitch+FMath::Max(0,StepsLeft)*19.f;
            }
            Frontier.HeapPush({Score+Weight*Heuristic,Id});
        }
    }
    Expanded+=Steps;
    for(int K=Closest;K>0;K=Nodes[K].Parent)
    {
        const auto& Node=Nodes[K];
        int Id=Street?Node.Cell:Node.Cell%Deck;
        int X=Id%Width,Y=Id/Width;
        if(Wide)
        {
            FVector Q=FVector(I::Coord(4*X),I::Coord(4*Y),Node.Z);
            int32 C=SnapCell(Q);
            Out.Add(FVector(I::Coord(C%I::Width),I::Coord(C/I::Width),Cost[C]<10?float(Land.Strait.Landing.Z):FMath::Max(-114.f,Land.Samples[C].H)));
        }
        else if(Street) Out.Add(FVector(I::Coord(X),I::Coord(Y),Node.Z));
        else Out.Add(Base+FVector(X*Pitch,Y*Pitch,Node.Z));
    }
    Algo::Reverse(Out);
    for(const auto& Node:Nodes) Locator[Node.Cell]=0;
    if(!Reached) ++Partial;
    return Reached;
}
bool FFootpaths::Wheels(FVector From,FVector To,TArray<FVector>& Out)
{
    const double T=FPlatformTime::Seconds();
    ++Routes;
    // Plan the next stretch. Beyond several hundred metres we only need
    // the macro route far enough to choose a headland or a pass.
    if(FVector::DistSquared2D(From,To)>47200.*47200.)
    {
        Search(true,0,From,To,Out,0,true);
        if(Out.Num()>31) To=Out[31];
    }
    const bool Found=Search(true,SnapCell(From),From,To,Out,0,false,true);
    const float Elapsed=(FPlatformTime::Seconds()-T)*1000;
    Total+=Elapsed;
    Peak=FMath::Max(Peak,Elapsed);
    return Found;
}
bool FFootpaths::Coarse(FVector From,FVector To,TArray<FVector>& Out)
{
    double T=FPlatformTime::Seconds();
    ++Routes;
    bool Wide=FVector::DistSquared2D(From,To)>24600.*24600.;
    bool Reached=Search(true,SnapCell(From),From,To,Out,0,Wide);
    if(!Reached && !Wide && FVector::DistSquared2D(From,To)>7400.*7400.)
        Reached=Search(true,0,From,To,Out,0,true);
    float Elapsed=(FPlatformTime::Seconds()-T)*1000;
    Total+=Elapsed;
    Peak=FMath::Max(Peak,Elapsed);
    return Reached;
}

bool FFootpaths::Clear(FVector A,FVector B,float Radius) const
{
    const FStageSet& Set=Raid->Field;
    int Steps=FMath::Max(1,FMath::CeilToInt32(FVector::Dist2D(A,B)/38.));
    float Current=A.Z;
    for(int I=1;I<=Steps;++I)
    {
        FVector Point=FMath::Lerp(A,B,float(I)/Steps);
        double Z=Set.Floor(Point,Radius,Current+44);
        Z=FMath::Max(Z,-114.);
        if(Z>Current+47 || Z<Current-259) return false;
        Point.Z=Z+1;
        if(!Set.Room(Point,Radius,173)) return false;
        Current=Z;
    }
    return FMath::Abs(Current-B.Z)<114;
}

bool FFootpaths::Walk(FVector A,FVector B,TArray<FVector>& Out,float Tolerance)
{
    double T=FPlatformTime::Seconds();
    ++Detours;
    bool Reached=false;
    if(InHotel(A) && InHotel(B) && (InHotel(A,true) || InHotel(B,true)))
        Reached=Stairs(A,B,Out,Tolerance);
    if(!Reached && FMath::Abs(A.Z-B.Z)>209)
        for(const auto& Hub:Raid->Field.Concourses)
            if(Hub.Contains(A) && Hub.Contains(B) && (Hub.High(A) || Hub.High(B)))
            {
                Reached=Concourse(Hub,A,B,Out,Tolerance);
                break;
            }
    if(!Reached) Reached=Leg(A,B,Out,Tolerance);
    const float Elapsed=(FPlatformTime::Seconds()-T)*1000;
    Total+=Elapsed;
    Peak=FMath::Max(Peak,Elapsed);
    return Reached;
}

bool FFootpaths::Leg(FVector A,FVector B,TArray<FVector>& Out,float Tolerance)
{
    Out.Reset();
    if(Clear(A,B,32))
    {
        Out.Add(B);
        return true;
    }
    // Shift long walks inside the same raster without changing the
    // alignment of cells at either end of a flight.
    auto Shift=[](double D)
    {
        return FMath::Abs(D)<1760?0:FMath::Clamp(FMath::RoundToInt32(D/(2*Pitch)),-47,47);
    };
    const int X=Shift(B.X-A.X),Y=Shift(B.Y-A.Y);
    Window(A+FVector(X*Pitch,Y*Pitch,0));
    bool Reached=Search(false,(Half-Y)*Count+Half-X,A,B,TempPath,Tolerance);
    // String-pull only across walkable samples. Retain every hard corner of
    // the path, particularly narrow doorways and the ends of the stair ramps.
    FVector From=A;
    int32 Current=-1;
    while(Current+1<TempPath.Num())
    {
        int32 Next=Current+1;
        int32 Last=FMath::Min(Current+25,TempPath.Num()-1);
        for(int I=Last;I>Next;I-=FMath::Max(1,(I-Next)/3))
        {
            const FVector& P=TempPath[I];
            const int N=FMath::Max(1,FMath::CeilToInt32(FVector::Dist2D(From,P)/27.));
            float Height=From.Z;
            bool Permitted=true;
            for(int J=1;J<=N;++J)
            {
                FVector Q=FMath::Lerp(From,P,float(J)/N);
                int Cell=FMath::RoundToInt32((Q.X-Base.X)/Pitch)+Count*FMath::RoundToInt32((Q.Y-Base.Y)/Pitch);
                float Rate;
                int32 Level;
                if(!Columns.IsValidIndex(Cell) || !Scan(Cell,Height,Height,Level,Rate)) {Permitted=false;break;}
            }
            if(Permitted && FMath::Abs(P.Z-Height)<91)
            {
                Next=I;
                break;
            }
        }
        Current=Next;
        From=TempPath[Current];
        Out.Add(From);
    }
    // A broad walking disc can use the side of a step as support. A turn
    // cut a few cm short of that support would leave the walker on the lower
    // storey. Center the approach and finish the flight before turning.
    int LastRamp=-1;
    for(int I=0;I<Out.Num();++I)
    {
        const auto Point=Out[I];
        int Cell=FMath::RoundToInt32((Point.X-Base.X)/Pitch)+Count*FMath::RoundToInt32((Point.Y-Base.Y)/Pitch);
        if(!Columns.IsValidIndex(Cell)) continue;
        for(int J=Columns[Cell].First;J>=0;J=Shelves[J].Next)
        {
            const auto& Surface=Shelves[J];
            if(Surface.Ramp<=0 || FMath::Abs(Point.Z-Surface.High)>1) continue;
            const auto& Shape=Raid->Field.Barriers[Surface.Ramp-1];
            if(Shape.RampZ<.46f || Shape.Half.Y>130.f) continue;
            FVector Prev=I==0?A:Out[I-1];
            FVector Next=I+1<Out.Num()?Out[I+1]:Point;
            bool Climbing=Prev.Z<Next.Z;
            double Dir=Climbing?1.:-1.;
            double End=Shape.Half.X*Dir;
            FVector Local=Shape.Local(Point);
            double H0=Shape.High(-End);
            if(LastRamp!=Surface.Ramp && FMath::Abs(Prev.Z-H0)<57. && (Next.Z-H0)*Dir>65.)
            {
                double Entry=-End-18*Dir;
                FVector At=Shape.Center+Shape.Rotate(FVector(Entry,0,0));
                At.Z=H0;
                Out.Insert(At,I++);
            }
            LastRamp=Surface.Ramp;
            Out[I]=Shape.Center+Shape.Rotate(FVector(Local.X,0,0));
            Out[I].Z=Surface.High;
            if(I+1<Out.Num() && FMath::Abs(Next.Z-Shape.High(End))<39. && (Shape.High(End)-Prev.Z)*Dir>62.)
            {
                FVector Exit=Shape.Center+Shape.Rotate(FVector(End+31*Dir,0,0));
                Exit.Z=Shape.High(End);
                Out.Insert(Exit,++I);
            }
            break;
        }
    }
    return Reached;
}

// Ground costs are 10 or greater. Values 8 and 9 represent an intact
// carriageway on a level above navigable water and its narrow shoulders.
void FFootpaths::Span()
{
    if(!Raid || !Cost.Num() || !Raid->Field.Viaduct.Ready()) return;
    const auto& T=Raid->Island.Strait;
    const auto& Bridge=Raid->Field.Viaduct;
    const auto& Road=Raid->Island.Sites[T.Site];
    const auto& Set=Raid->Field;
    const FVector End=T.At(T.Length());
    constexpr int M=FIsland::Cells/4+1;
    const int MinX=FIsland::Bin(FMath::Min(T.Landing.X,End.X)-1250);
    const int MaxX=FIsland::Bin(FMath::Max(T.Landing.X,End.X)+1250);
    const int MinY=FIsland::Bin(FMath::Min(T.Landing.Y,End.Y)-1250);
    const int MaxY=FIsland::Bin(FMath::Max(T.Landing.Y,End.Y)+1250);
    bool Through=Bridge.Passable();
    for(const auto& Bay:Bridge.Bays)
        if(!Set.Sound(Bay.Lane[0]) && !Set.Sound(Bay.Lane[1])) Through=false;
    for(int Y=MinY;Y<=MaxY;++Y)
    for(int X=MinX;X<=MaxX;++X)
    {
        const auto Point=FVector(FIsland::Coord(X),FIsland::Coord(Y),0)-T.Landing;
        float U=Point|Road.X,V=Point|Road.Y;
        if(U< -67 || U>T.Length()+67 || FMath::Abs(V)>1160) continue;
        int Key=FIsland::Index(X,Y);
        if(FMath::Abs(V)<=353)
        {
            bool Solid=true;
            if(U>=T.Hinge() && U<T.Hinge()+2400) Solid=Bridge.Passable();
            else
            {
                int K=FMath::FloorToInt((U>=T.Hinge()?U-2400:U)/600);
                if(Bridge.Bays.IsValidIndex(K))
                    Solid=Set.Sound(Bridge.Bays[K].Lane[V>0?1:0]);
            }
            Cost[Key]=Solid?(FMath::Abs(V)<179?8:9):255;
        }
        else if(U>610 && U<T.Length()-610 && FMath::Abs(V)<640) Cost[Key]=255;
        if(!(X%4) && !(Y%4) && Macro.Num() && FMath::Abs(V)<492)
            Macro[Y/4*M+X/4]=Through?9:192;
    }
}
