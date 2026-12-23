#include "Footpaths.h"
#include "Raid.h"
#include "../../Art/Hotel/Hotel.inl"

// The regular 47 m search window fits a street or a house, but a route to
// the pad can traverse over 150 m within a single building. Split each trip
// at the two stair lobbies. Recheck the actual landings, flights and room
// geometry so a breach can cut off one tower without losing the other.
bool FFootpaths::InHotel(FVector Point,bool Upstairs) const
{
    const FSite& S=Raid->Island.Sites[12];
    if(FVector::DistSquared2D(Point,S.Center)>6400.*6400.) return false;
    const auto P=S.ToLocal(Point);
    if(!Upstairs) return FMath::Abs(P.X)<3830 && FMath::Abs(P.Y)<3980;
    double Height=Point.Z-S.Center.Z;
    return Height>211 && Height<2334 && FMath::Abs(P.X)<1576 && FMath::Abs(P.Y)<2760;
}

bool FFootpaths::Stairs(FVector A,FVector B,TArray<FVector>& Out,float Tolerance)
{
    using namespace BWHotel;
    const FSite& S=Raid->Island.Sites[12];
    const auto& Set=Raid->Field;
    auto FloorAt=[&](FVector Point)
    {
        float Height=Point.Z-S.Center.Z-FSite::HotelSill;
        for(int I=5;I>0;--I) if(Height>(HotelFloorZ[I]+HotelFloorZ[I-1])*.5) return I;
        return 0;
    };
    auto At=[&](int Floor,double X,double Y){return S.At(X,Y,HotelFloorZ[Floor]+FSite::HotelSill);};
    const int First=FloorAt(A),Last=FloorAt(B);
    const int Direction=Last>First?1:-1;
    const int Near=(S.ToLocal(A).Y+S.ToLocal(B).Y>=0)?1:-1;
    FVector Here=A;
    TArray<FVector> Segment;
    auto MoveTo=[&](FVector Goal,float Radius=35)
    {
        if(!Leg(Here,Goal,Segment,Radius)) return false;
        if(!Segment.IsEmpty())
        {
            Out.Append(Segment);
            Here=Out.Last();
        }
        return true;
    };
    // Use the central hall to connect the two wings. The doors at the front
    // and pool lead straight onto a transverse aisle through reception.
    auto Hall=[&](int Floor,FVector Goal,float Radius)
    {
        if(FVector::DistSquared2D(Here,Goal)<2020.*2020.) return MoveTo(Goal,Radius);
        auto Start=S.ToLocal(Here),End=S.ToLocal(Goal);
        if(Floor==0 && FMath::Abs(Start.Y)<457 && FMath::Abs(Start.X)>1060)
        {
            if(FMath::Abs(Start.X)>1960 && !MoveTo(At(0,Start.X>0?1464:-1210,0))) return false;
            if(!MoveTo(At(0,0,0))) return false;
            Start=S.ToLocal(Here);
        }
        bool Lobby=Floor==0 && FMath::Abs(End.Y)<457 && FMath::Abs(End.X)>1060;
        if(FMath::Abs(End.Y-Start.Y)>1640 || Lobby)
        {
            int Sections=FMath::CeilToInt32(FMath::Abs(End.Y-Start.Y)/1770.);
            Sections=FMath::Clamp(Sections,2,4);
            for(int K=1;K<Sections;++K)
            {
                double Middle=FMath::Lerp(Start.Y,End.Y,double(K)/Sections);
                if(!MoveTo(At(Floor,0,Middle))) return false;
            }
        }
        if(Lobby && !MoveTo(At(0,0,0))) return false;
        if(FVector::DistSquared2D(Here,Goal)>2100.*2100.)
        {
            const double Y=FMath::Clamp(End.Y,-1390.,1390.);
            if(!MoveTo(At(Floor,0,Y))) return false;
        }
        return MoveTo(Goal,Radius);
    };
    for(int Side:{Near,-Near})
    {
        Here=A;
        Out.Reset();
        bool Intact=true;
        const double X=Side*Direction*536.;
        for(int I=First;I!=Last;I+=Direction)
        {
            const int J=I+Direction;
            FVector Mid=(At(I,0,2470*Side)+At(J,0,2470*Side))*.5;
            const FVector Entry=At(I,-X,2470*Side),Exit=At(J,X,2470*Side);
            for(auto Q:{Entry,Mid,Exit,At(J,X,2110*Side)})
            {
                if(FMath::Abs(Q.Z-Set.Floor(Q,21,Q.Z+41))>35)
                {
                    Intact=false;
                    break;
                }
            }
            if(!Intact) break;
            if(I==First)
            {
                if(!Hall(I,Entry,26)) {Intact=false;break;}
            }
            else
            {
                Out.Add(At(I,X,2110*Side));
                Out.Add(At(I,-X,2110*Side));
                Out.Add(Entry);
            }
            Out.Add(Exit);
            Here=Exit;
        }
        if(Intact && Hall(Last,B,Tolerance)) return true;
        if(First==Last) break;
    }
    return false;
}

void FFootpaths::CheckHotel()
{
    using namespace BWHotel;
    const FSite& S=Raid->Island.Sites[12];
    auto W=[&](const FVector& Q){return S.At(Q.X,Q.Y,Q.Z+FSite::HotelSill);};
    TArray<FVector> Result;
    int Solved=0,Counted=0;
    Peak=Total=0;
    for(const auto& Gate:HotelDoors)
    {
        FVector Door=W(Gate.Center)+BW::East(S.Heading+Gate.Yaw)*(Gate.Yaw==180?59:136);
        for(const auto& Cache:HotelLoot)
        {
            if(Cache.Z<400) continue;
            for(int Sign:{1,-1})
            {
                ++Counted;
                auto Start=Sign==1?Door:W(Cache);
                auto End=Sign==1?W(Cache):Door;
                if(Walk(Start,End,Result,82)) ++Solved;
                else UE_LOG(LogTemp,Display,TEXT("Breakwater | Lobby gap %d door %.0f crate %s"),Sign,Gate.Yaw,*Cache.ToCompactString());
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Hotel %d/%d paths mean %.2fms max %.2fms"),Solved,Counted,Total/Counted,Peak);
}



// Leave an upper floor by a real exit before asking the road planner for
// directions. In particular it must never flatten a goal onto another deck.
bool FFootpaths::ShortTrip(FVector A,FVector& B) const
{
    if(InHotel(A))
    {
        if(InHotel(B,true)) return true;
        if(InHotel(A,true))
        {
            if(!InHotel(B))
            {
                const auto& Site=Raid->Island.Sites[12];
                FVector2D Delta=Site.ToLocal(B);
                float Side=(Delta.Y+Site.ToLocal(A).Y>0)?1.f:-1.f;
                B=FMath::Abs(Delta.X)>FMath::Abs(Delta.Y)?
                    Site.At(Delta.X>0?1726:-1312,0):Site.At(Side*594,Side*2884);
            }
            return true;
        }
    }
    for(const auto& Hub:Raid->Field.Concourses)
    {
        if(!Hub.Contains(A) || Raid->Field.Buildings[Hub.Building].Fallen) continue;
        if(Hub.Contains(B)) return Hub.High(A) || Hub.High(B);
        if(!Hub.High(A)) return false;
        FVector Goal=B;
        double BestCost=MAX_dbl;
        for(const FVector& Exit:Hub.Doors)
        {
            double D=FVector::Dist2D(A,Exit)*.37+FVector::Dist2D(Goal,Exit);
            if(D<BestCost) {BestCost=D; B=Exit;}
        }
        return true;
    }
    return false;
}

bool FFootpaths::Concourse(const FConcourse& Hub,FVector A,FVector B,TArray<FVector>& Out,float Tolerance)
{
    const auto& Set=Raid->Field;
    if(Set.Buildings[Hub.Building].Fallen) return false;
    const bool Climb=B.Z>A.Z;
    TArray<FVector> Route;
    const auto Crossing=Hub.Site.GetLocation();
    Out.Reset();
    auto WalkAcross=[&](FVector Start,FVector Goal,float Radius)
    {
        if(FVector::DistSquared2D(Start,Goal)>3350.*3350. && !Hub.High(Start) && !Hub.High(Goal))
        {
            if(!Leg(Start,Crossing,Route,79)) return false;
            Out.Append(Route);
            if(!Route.IsEmpty()) Start=Route.Last();
        }
        if(!Leg(Start,Goal,Route,Radius)) return false;
        Out.Append(Route);
        return true;
    };
    struct FOption
    {
        double Cost;
        FVector Entry,Exit;
    };
    auto Advance=[&](auto& Self,FVector Here,int CountTaken)->bool
    {
        if(FMath::Abs(Here.Z-B.Z)<105) return WalkAcross(Here,B,Tolerance);
        if(CountTaken>4) return false;
        TArray<FOption,TInlineAllocator<5>> Options;
        for(const auto& Step:Hub.Stairs)
        {
            FVector Entry=Climb?Step.Foot:Step.Head;
            FVector Exit=Climb?Step.Head:Step.Foot;
            if(FMath::Abs(Entry.Z-Here.Z)>105 || FMath::Abs(Exit.Z-B.Z)>FMath::Abs(Here.Z-B.Z)) continue;
            const FVector Mid=(Entry+Exit)*.5;
            if(FMath::Abs(Set.Floor(Mid,19,Mid.Z+36)-Mid.Z)>32) continue;
            const FVector Along=(Exit-Entry).GetSafeNormal2D();
            Entry-=Along*74;
            Exit+=Along*84;
            const double Score=FVector::Dist2D(Here,Entry)+FVector::Dist2D(Exit,B);
            Options.Add({Score,Entry,Exit});
        }
        Options.Sort([](const FOption& L,const FOption& R){return L.Cost<R.Cost;});
        const int Checkpoint=Out.Num();
        for(const FOption& Step:Options)
        {
            if(WalkAcross(Here,Step.Entry,32))
            {
                Out.Add(Step.Exit);
                if(Self(Self,Step.Exit,CountTaken+1)) return true;
            }
            Out.SetNum(Checkpoint,EAllowShrinking::No);
        }
        return false;
    };
    return Advance(Advance,A,0);
}
