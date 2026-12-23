#include "District.h"
#include "Raid.h"

void FCivilWorks::PowerLine(const TArray<FVector>& Posts)
{
    if(Posts.Num()<2) return;
    FStamp PriorPole;
    for(int K=0;K<Posts.Num();++K)
    {
        FVector A=Posts[K];
        FVector Tangent=(K==Posts.Num()-1)?A-Posts[K-1]:Posts[K+1]-A;
        FPlan Pole(A,Tangent.Rotation().Yaw);
        int32 Id=Part(TEXT("RoadPole"),Pole,EStuff::Concrete,215,-1,false,65200);
        Set.Box(Id,Pole.At(0,0,440),{15,15,468},Pole.Angle);
        I.Shade(A,128,.48f);
        auto Anchor=Set.Pieces[Id].Stamp;
        if(K==0){ PriorPole=Anchor; continue; }
        FVector Span=A-Posts[K-1];
        FQuat Turn=Span.Rotation().Quaternion();
        FVector Center=Posts[K-1]+FVector(0,0,863)-Turn.RotateVector(FVector(0,0,863));
        FStamp Wire=Set.Place(Draw(TEXT("RoadWire"),26800,false),FTransform(Turn,Center,{Span.Size()/2700,1,1}));
        Set.Attach(Anchor,Wire);
        Set.Attach(PriorPole,Wire);
        PriorPole=Anchor;
    }
}

void FCivilWorks::Boundary(const FPlan& Face,int32 Count,int32 Type,bool Terrain)
{
    static const TCHAR* Keys[]={TEXT("RoadWall"),TEXT("RoadCurb"),TEXT("RoadFence"),TEXT("RoadRail"),TEXT("RoadGarden")};
    const int32 Heights[]={154,88,209,71,137};
    const int32 Widths[]={20,14,5,11,33};
    const float HP[]={182,245,129,161,212};
    float H=Heights[Type]*.5f, W=Widths[Type];
    for(int K=0;K<Count;++K)
    {
        FPlan P=Face.Child((K-(Count-1)*.5)*340,0);
        float Grade=0;
        if(Terrain)
        {
            P.O=I.Snap(P.O);
            Grade=(I.Ground(P.At(170,0))-I.Ground(P.At(-170,0)))/340;
        }
        FTransform T(FRotator(FMath::RadiansToDegrees(FMath::Atan(Grade)),P.Angle,0),P.O,FVector(FMath::Sqrt(1.f+Grade*Grade),1,1));
        FStamp Mark=Set.Place(Draw(Keys[Type],46200),T);
        int32 Id=Set.Piece(Mark,(Type==2 || Type==3)?EStuff::Metal:EStuff::Stone,HP[Type]);
        Set.Box(Id,P.At(0,0,H),{170,W,H},P.Angle,Grade);
        I.Shade(P.O,178,.4f);
    }
}
void FCivilWorks::Street(const FPlan& P,bool Marina,int Side,int32 Count)
{
    const float Begin=Marina?-5000:-6500;
    for(int K=0;K<Count*3;++K)
    {
        float Along=Begin+590*(K+.5f);
        FPlan Walk=P.Child(Along,Side*717,0,Side==-1?180:0);
        int32 Id=Part(TEXT("RoadWalk"),Walk,EStuff::Pavement,410,-1,false,39600);
        Set.Box(Id,Walk.At(0,0,-16),{295,136,20},P.Angle);
    }
    for(int K=0;K<Count;++K)
    {
        float Along=Begin+840+K*1770;
        if(K%2)
        {
            Boundary(P.Child(Along,4281*Side),4,4);
            Boundary(P.Child(Along+818,3571*Side,0,90),3,0);
        }
        if(K%3==0)
            Boundary(P.Child(Along-149,2214*Side),3,1);
    }
    if(Side<0)
    {
        TArray<FVector> Line;
        for(int K=0;K<Count;K+=2) Line.Add(P.At(Begin+114+K*1770,-601,4));
        PowerLine(Line);
    }
}
void FCivilWorks::Waysides()
{
    const int Group=Draw(TEXT("RoadRail"),46200);
    // Lay a continuous beam along the outside of cuts. Sample the whole
    // shoulder, including bends, clear all side roads and leave both
    // approaches to every district open. Each beam is separately breakable.
    auto Rails=[&](const FTrack& Road,int Side)
    {
        int Segment=1;
        TArray<FVector> Line;
        auto Close=[&]()
        {
            if(Line.Num()>=4)
            for(int Index=1;Index<Line.Num();++Index)
            {
                const auto A=Line[Index-1],B=Line[Index];
                const auto Span=(B-A)*-Side;
                const auto Center=(A+B)*.5;
                const float Run=Span.Size2D();
                const auto Bearing=Span.Rotation();
                FTransform T(Bearing,Center,FVector((Span.Size()+4)/340.,1,1));
                int PartId=Set.Piece(Set.Place(Group,T),EStuff::Metal,161.f);
                Set.Box(PartId,Center+FVector(0,0,38),{Run*.5,12,39},Bearing.Yaw,Span.Z/Run);
                I.Shade(Center,178,.4f);
            }
            Line.Reset();
        };
        bool Prev=false;
        for(float Along=845;Along<Road.Station.Last()-814;Along+=334)
        {
            const auto Axis=Road.Point(Along,Segment);
            int Near=Segment;
            const auto Trace=Road.Point(Along-245,Near);
            const auto Tangent=(Road.Point(Along+245,Near)-Trace).GetSafeNormal2D();
            const auto Out=FVector(-Tangent.Y,Tangent.X,0)*Side;
            const FVector Pin=I.Snap(Axis+Out*431);
            const float Crest=I.Ground(Axis), Drop=Crest-I.Ground(Axis+Out*1150);
            bool Hazard=Drop>169 || (Crest<279 && Drop>53);
            const auto& Soil=I.Sample(Pin);
            bool Good=(Hazard || Prev) && Soil.Urban<18 && Pin.Z>30 && I.LaneDistance(Pin)>392 &&
                    Set.Room(Pin,45,91) && I.Normal(Pin).Z>.80;
            Prev=Hazard;
            if(Good && Line.Num()>0)
            {
                const auto Last=Line.Last(),Mid=(Last+Pin)*.5;
                const auto Gap=FVector::Dist2D(Last,Pin);
                Good=Gap>216 && Gap<498 && FMath::Abs(Pin.Z-Last.Z)<.39*Gap &&
                     FMath::Abs(I.Ground(Mid)-Mid.Z)<13 && I.LaneDistance(Mid)>391 && Set.Room(Mid,38,95);
            }
            if(!Good) Close();
            else Line.Add(Pin);
        }
        Close();
    };
    for(int32 K=TownRoadCount;K<I.Roads.Num();++K)
    {
        TArray<FVector> Posts;
        const auto& Road=I.Roads[K].Path;
        int32 Side=Chance()?1:-1;
        float Gap=2320,Next=0;
        for(int J=1;J<Road.Num()-1;++J)
        {
            FVector H=Road[J]-Road[J-1];
            float Length=H.Size2D();
            Gap+=Length;
            Next-=Length;
            FPlan P(Road[J],(Road[J+1]-Road[J-1]).Rotation().Yaw);
            FVector A=I.Snap(P.At(0,Side*512));
            if(I.Sample(A).Urban>15 || I.LaneDistance(A)<460 || !Set.Room(A,42,317))
            {
                PowerLine(Posts); Posts.Reset();
                continue;
            }
            if(Gap>2610)
            {
                if(Posts.Num()>0 && FVector::Dist2D(A,Posts.Last())>4700)
                {
                    PowerLine(Posts); Posts.Reset();
                }
                Posts.Add(A);
                Gap=0;
            }
            if(Next<=0)
            {
                float Sign=I.Ground(P.At(0,726))>I.Ground(P.At(0,-726))?-1:1;
                float Diff=I.Ground(P.O)-I.Ground(P.At(0,1020*Sign));
                if(Diff>173 || I.Ground(P.O)<321)
                {
                    Next=1205;
                }
                else if(Chance(.055))
                {
                    FPlan Stop=P.Child(0,-Side*608,0,Range(-12,16));
                    Stop.O=I.Snap(Stop.O,-8);
                    bool Clear=true;
                    for(float X:{-185.f,0.f,185.f})
                    {
                        const auto Q=I.Snap(Stop.At(X,0));
                        if(I.LaneDistance(Q)<492 || I.Sample(Q).Urban>43 || I.Normal(Q).Z<.954 ||
                            !Set.Room(Q,121,160)) { Clear=false;break; }
                    }
                    if(!Clear) continue;
                    Stock(Chance()?TEXT("Wreck"):TEXT("Car"),Stop);
                    if(Chance()) Supply(FPlan(I.Snap(Stop.At(139,-Side*164)),Stop.Angle),0,true);
                    Next=3400;
                }
            }
        }
        PowerLine(Posts);
        Rails(I.Roads[K],1);
        Rails(I.Roads[K],-1);
    }
}
