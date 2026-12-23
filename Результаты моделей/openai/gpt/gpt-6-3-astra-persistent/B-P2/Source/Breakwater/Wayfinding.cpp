#include "District.h"
#include "Raid.h"

// Civil road furniture. Signs are authored facing an approaching driver on
// local -X. Shoulder and direction use the smoothed alignment of each road.
void FCivilWorks::Wayfinding()
{
    auto* Ink=Raid.Equipment(TEXT("Signs"));
    auto PanelId=[](EPort Type)
    {
        if(Type==EPort::Hospital) return 10;
        if(Type==EPort::Ferry) return 18;
        if(Type==EPort::Bastion) return 19;
        if(Type==EPort::Resort) return 20;
        return int(Type);
    };
    int32 Panels[21];
    for(int32 N=0;N<21;++N)
        Panels[N]=Set.Batch(FString::Printf(TEXT("Sign%d"),N),Ink,32200);
    int32 Spindle=Set.Batch(TEXT("SignPost"),Ink,22700);
    int32 Districts=0,Warnings=0,Markers=0;
    TArray<FVector> Installed;
    TSet<int32> Posted;
    auto Install=[&](const FPlan& P,int Key,float Off,float Keep=2410.f)
    {
        const auto Point=I.Snap(P.At(0,Off),-3);
        if((Keep>700.f && I.Sample(Point).Urban>122) || I.LaneDistance(Point)<422 || I.Normal(Point).Z<.917) return false;
        for(const auto& Other:Installed)
            if(FVector::DistSquared2D(Other,Point)<FMath::Square(Keep)) return false;
        const bool Town=Key<=10 || Key>=18;
        if(!Set.Room(Point,Town?128.f:76.f,253.f)) return false;
        float Heading=P.Angle+(Off>0?-4.f:18.f);
        FPlan Face(Point,Heading);
        if(Town)
        {
            if(FMath::Abs(I.Ground(Face.At(0,-54))-I.Ground(Face.At(0,54)))>25) return false;
            Posted.Add(Key);
            ++Districts;
        }
        else ++Warnings;
        int32 Sign=Set.Piece(Set.Place(Panels[Key],Face.Pose()),EStuff::Metal,Town?68.f:32.f);
        float H=Town?200.f:Key>15?133.f:198.f;
        if(Town)
        {
            for(int Side:{-1,1}) Set.Box(Sign,Face.At(6,Side*52,109),{5,5,121},Face.Angle);
        }
        else Set.Box(Sign,Face.At(6,0,H*.5f),{5,5,H*.56f},Face.Angle);
        Set.Box(Sign,Face.At(0,0,H),{2.8,Town?96.:36.,Town?23.:34.},Face.Angle);
        Installed.Add(Point);
        I.Shade(Point,90,.33f);
        return true;
    };
    for(int K=TownRoadCount;K<I.Roads.Num();++K)
    {
        const FTrack& T=I.Roads[K];
        const int32 Last=T.Path.Num()-1;
        if(Last<5) continue;
        for(int Side:{1,-1})
        {
            int32 End=Side>0?Last:0;
            const auto Place=T.Path[End];
            int32 Nearest=-1;
            for(int Id=0;Id<I.Sites.Num();++Id)
            {
                const auto& S=I.Sites[Id];
                if(S.Name.IsEmpty()) continue;
                auto Coords=S.ToLocal(Place);
                if(S.Type==EPort::Resort)
                {
                    if(FMath::Abs(Coords.X-4290)<148 && FMath::Abs(FMath::Abs(Coords.Y)-S.ExtentY)<960)
                    { Nearest=Id;break; }
                    continue;
                }
                if(FMath::Abs(Coords.Y)<147 && FMath::Abs(Coords.X)<S.ExtentX+740)
                { Nearest=Id;break; }
            }
            if(Nearest<0) continue;
            const auto& S=I.Sites[Nearest];
            const int Key=PanelId(S.Type);
            for(int J=2;J<10 && J<Last-1;++J)
            {
                int M=End-Side*J;
                FVector Travel=T.Path[M+Side]-T.Path[M-Side];
                FPlan Along(T.Path[M],Travel.Rotation().Yaw);
                if(Install(Along,Key,547.f,1490)) break;
            }
        }
    }
    // If merging roads have absorbed the approach, put the name on the
    // inward side of the district threshold instead.
    for(const auto& S:I.Sites)
    {
        if(S.Name.IsEmpty()) continue;
        const int32 Key=PanelId(S.Type);
        if(Posted.Contains(Key)) continue;
        if(S.Type==EPort::Bastion)
        {
            for(int U:{-3848,-3293,-2351,-855})
                if(Install(FPlan(I.Strait.At(U),I.Strait.Heading),19,658,690)) break;
            continue;
        }
        if(S.Type==EPort::Resort)
        {
            for(int V:{-4327,4327,-3885,3885})
                if(Install(FPlan(S.At(4290,V),S.Heading+(V<0?90:-90)),20,575,675)) break;
            continue;
        }
        const int Side=Key==10?1:-1;
        for(float U:{-1240.f,-746.f,-418.f,21.f,283.f,628.f,968.f,1344.f})
        {
            FPlan P(S.At(Side*(S.ExtentX+U),0),S.Heading+(Side<0?0:180));
            if(Install(P,Key,511,650) || Install(P,Key,636,650)) break;
        }
    }
    for(int K=TownRoadCount;K<I.Roads.Num();++K)
    {
        const FTrack& T=I.Roads[K];
        const int32 Last=T.Path.Num()-1;
        if(Last<8) continue;
        // Put a chevron on the outside of tight bends, and the triangular
        // caution sign on the approach. Don't clutter overlapping alignments.
        for(int J=3;J<Last-3;++J)
        {
            FVector Before=(T.Path[J]-T.Path[J-3]).GetSafeNormal2D();
            FVector After=(T.Path[J+3]-T.Path[J]).GetSafeNormal2D();
            float Turn=FMath::FindDeltaAngleDegrees(Before.Rotation().Yaw,After.Rotation().Yaw);
            if(FMath::Abs(Turn)<41) continue;
            int Side=Turn>0?1:-1;
            float Angle=Side>0?Before.Rotation().Yaw:(-After).Rotation().Yaw;
            FPlan Bend(T.Path[J],Angle);
            if(Install(Bend,17,-486.f,1270.f))
            {
                for(int D:{-1,1})
                {
                    int Index=J-D*5;
                    if(Index<2 || Index>Last-2) continue;
                    FPlan Warning(T.Path[Index],(T.Path[Index+D]-T.Path[Index-D]).Rotation().Yaw);
                    Install(Warning,D*Side>0?14:13,497.f,1740.f);
                }
                J+=3;
            }
        }
        float NextPost=0;
        for(int J=2;J<Last-2;++J)
        {
            FVector Direction=T.Path[J+1]-T.Path[J-1];
            float Bearing=Direction.Rotation().Yaw;
            FPlan P(T.Path[J],Bearing);
            float Distance=T.Station[J];
            if(T.Station.Last()>12700.f)
            {
                if(J==10 || J==Last-10)
                {
                    FPlan Base(P.O,Bearing+(J==10?0:180));
                    Install(Base,T.Station.Last()<23750.f?11:12,477.f,3430.f);
                }
                if(J==Last/2 && FMath::Abs(Direction.Z)>137.f) Install(P,15,497.f,3750.f);
            }
            if(Distance<NextPost) continue;
            if(I.Sample(P.O).Route!=K) continue;
            NextPost=Distance+1720;
            for(int D:{-1,1})
            {
                FVector Point=I.Snap(P.At(0,D*421),-2);
                const auto& C=I.Sample(Point);
                if(C.Urban>20 || I.LaneDistance(Point)<367 || C.Road>536) continue;
                if(!Set.Room(Point,69,150) || I.Normal(Point).Z<.90) continue;
                const float Tilt=Range(-2,2);
                const float Tilt2=Range(-3,3);
                const FRotator R0(Tilt,Bearing+(D==1?0:180),Tilt2);
                const int32 Id=Set.Piece(Set.Place(Spindle,FTransform(R0,Point)),EStuff::Timber,7);
                Set.Box(Id,Point+FVector(0,0,49),{5,6,66},Bearing);
                I.Shade(Point,89,.29f);
                ++Markers;
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | %d district panels, %d hazard signs, %d delineators"),Districts,Warnings,Markers);
}
