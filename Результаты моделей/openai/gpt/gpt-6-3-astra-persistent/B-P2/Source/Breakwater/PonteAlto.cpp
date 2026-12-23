#include "District.h"
#include "Raid.h"
#include "../../Art/Airbase/Airbase.inl"
#include "../../Art/Crossing/Crossing.inl"

void FCivilWorks::Bastion(const FSite& S)
{
    using namespace BWCrossing;
    const auto& Str=I.Strait;
    const FPlan Quay(Str.Landing,Str.Heading);
    const FPlan Court(S);
    const FPlan Swing=Quay.Child(Str.Hinge(),0);
    Monument(Court,EMonument::Bastion);
    // Recon truck inside the arched gate. A small boat is drawn up on
    // the beach on the opposite side of the battery as a second escape.
    Motor(Court.Child(35,0,0,180),MotorJeep);
    Motor(Court.Child(-434,7182,-Court.O.Z,96),MotorBoat);
    // Guard post on the approach and an alcove clear of the lane.
    const FPlan Pad=Quay.Child(0,0,-8);
    House(Pad.Child(-1983,-1213,0,90),2,2,1,1,true);
    Motor(Pad.Child(-2877,892,0,-6),MotorAPC);
    Supply(Pad.Child(-824,1027,0,111),1);
    Stock(TEXT("Barrier"),Pad.Child(-612,735,0,-21));
    Stock(TEXT("Bags"),Pad.Child(-1098,1242,0,-84));
    Stock(TEXT("Stack"),Pad.Child(-809,1238,0,7));
    Stock(TEXT("Light"),Pad.Child(-402,1323,0,28));
    Stock(TEXT("Wire"),Pad.Child(-394,-673,0,-12));
    Stock(TEXT("Gate"),Pad.Child(-1717,-656,0,20));
    Plant(Pad.Child(-3012,-1310),5,.84f);
    Plant(Pad.Child(-3342,-1160),5,.78f);
    Plant(Pad.Child(-3580,1437),1,.83f);
    Plant(Court.Child(-1966,-3142),3,.83f);
    Plant(Court.Child(1717,3152),5,.89f);
    Plant(Court.Child(2554,2093),5,1.04f);

    auto& D=Set.Viaduct;
    D.Span=Swing.Pose();
    D.First=Set.Pieces.Num();
    auto* Skin=Raid.Equipment(Atlas);
    // Pier, truss, sidewalk and lane floor are independently addressable.
    // The full undamaged structure can swap to single-draw proxies.
    auto Fit=[&](const FModule& M,const FTransform& Pose,bool IsRamp=false)
    {
        int32 Building=Set.Buildings.AddDefaulted();
        auto& Block=Set.Buildings[Building];
        Block.Center=Pose.TransformPosition(M.Center);
        Block.Half=M.HalfSize;
        Block.Yaw=Pose.Rotator().Yaw;
        Block.Crossing=true;
        const int Base=Set.Pieces.Num();
        for(int K=0;K<M.Count;++K)
        {
            const auto& Unit=M.Pieces[K];
            const bool Stone=Unit.Material==BWAero::Concrete;
            const bool Deck=Unit.Section==BWAero::Deck;
            const bool Shell=Unit.Section==BWAero::Foundation;
            const bool Lamp=Unit.Material==BWAero::Equipment;
            float HP=Shell?-1.f:Lamp?163.f:Deck?(Stone?537.f:318.f):Unit.Section==BWAero::Fittings?522.f:Stone?417.f:626.f;
            const int Id=Set.Piece(Set.Place(Set.Batch(Unit.Name,Skin),Pose),Stone?EStuff::Concrete:EStuff::Metal,HP,Building);
            for(int N=0;N<Unit.NumBoxes;++N)
            {
                const auto& Shape=Unit.Box[N];
                Set.Box(Id,Pose.TransformPosition(Shape.Center),Shape.HalfSize,Block.Yaw+Shape.Yaw,Shape.Rise);
            }
        }
        Block.Distant=Set.Place(Set.Batch(M.Low,Skin),Pose);
        Set.DistantBlocks.Add(Building);
        if(M.Count>=14)
        {
            const int Wing=IsRamp?3:4;
            const int Count=IsRamp?2:4;
            for(int N=0;N<Count;++N)
            {
                auto& Bay=D.Bays.AddDefaulted_GetRef();
                Bay.Pose=FTransform(FVector(600.*N,0,0))*Pose;
                int Start=Base+N*(Wing*2+1);
                Bay.Frame=Start+Wing*2;
                for(int Side=0;Side<2;++Side)
                {
                    int Lane=Bay.Lane[Side]=Start+Side*Wing;
                    Set.Bear(Bay.Frame,Lane);
                    Set.Bear(Bay.Frame,Lane+2);
                    Set.Bear(Lane,Lane+1);
                    if(!IsRamp) Set.Bear(Bay.Frame,Lane+3);
                    for(int Face=0;Face<3;++Face)
                    {
                        const auto Cap=FracturePose(0,Side?1:-1,Face<2?Face:(Side?3:2));
                        auto Hidden=Cap.Pose*Bay.Pose;
                        Hidden.SetScale3D(FVector(.00001));
                        Bay.Face[Side][Face]=Set.Place(Set.Batch(Cap.Name,Skin,27900),Hidden);
                    }
                }
            }
        }
        if(M.Count==38)
        {
            for(int K=0;K<2;++K)
            {
                const FVector Bulb=Pose.TransformPosition(Lights[K]);
                auto* Glow=Raid.Light(nullptr,Bulb,FLinearColor(.81,.914,1.),1140,Raid.Sky.Radiance*(Raid.Sky.Dim()?3.7f:.19f));
                Set.Lamps.Add({Glow,Base+36+K,-1,18500});
                Set.Bear(Base+9+K*4+3,Base+36+K);
            }
        }
        return Base;
    };
    Fit(Ramp(),Quay.Pose(),true);
    for(int K=0;K<=Str.Before+Str.After;++K)
    {
        float X=1200+2400*K;
        auto Land=Quay.Child(X,0);
        if(K!=Str.Before && K!=Str.Before+1) Fit(Pier(),Land.Pose());
        if(K==Str.Before) continue;
        Fit(Fixed(K%2==0?1:0),Land.Pose());
        int Side=K<Str.Before?0:1;
        if(!K || K==Str.Before+Str.After || Chance(.38))
        {
            auto L=WalkLoot[Side];
            Supply(Land.Child(L.X,L.Y,L.Z,90),1,true);
        }
    }
    Fit(Pier(),Quay.Pose(Str.Length()-1200,0));
    Fit(Ramp(),Quay.Pose(Str.Length()-1200,0),true);
    for(int Side=0;Side<2;++Side)
    {
        const auto H=PivotPose(Side)*D.Span;
        const int Base=Fit(Pivot(),H);
        D.Signal[Side]=Base+8;
        const auto Button=FTransform(SwitchMount())*H;
        D.Panel[Side]=Fit(BWCrossing::Switch(),Button);
        D.Handle[Side]=Button.TransformPosition(SwitchContact());
    }
    auto Lift=BWCrossing::Pose(0,1);
    for(int K=0;K<8;++K)
    {
        const auto& Unit=Lift.Part[K];
        const auto Pose=Unit.Pose*D.Span;
        const float HP=K<2?1150:K<4?82:385;
        const int32 Id=Set.Piece(Set.Place(Set.Batch(Unit.Name,Skin),Pose),EStuff::Metal,HP);
        D.Part[K]=Id;
        if(K<2)
        {
            Set.Box(Id,Pose.TransformPosition(Unit.Center),Unit.HalfSize,Pose.Rotator().Yaw);
            for(int Side:{-1,1})
            {
                Set.Box(Id,Pose.TransformPosition({657.,364.*Side,38}),{543,16,38},Pose.Rotator().Yaw);
                Set.Box(Id,Pose.TransformPosition({712.,478.*Side,57}),{488,8,57},Pose.Rotator().Yaw);
            }
        }
        else if(K<4)
        {
            for(int Column=0;Column<10;++Column)
                Set.Box(Id,Pose.TransformPosition({0,34.+68.*Column,0}),{14,34,12},Pose.Rotator().Yaw);
            Set.Bear(D.Signal[K-2]-1,Id);
        }
        else
        {
            // The paired hydraulic arms move through the full arc. A slim
            // swept box for each ram leaves the centre open to swimmers.
            for(int Side:{-1,1})
                Set.Box(Id,Pose.TransformPosition({Unit.Center.X,Side*268.,0}),{260,29,25},Pose.Rotator().Yaw);
            Set.Bear(D.Part[K%2],Id);
        }
        // Keep the entire possible sweep in the static spatial hash.
        auto Hub=Swing.At(2400*(K%2),0);
        for(int Y=Set.Cell(Hub.Y-1596);Y<=Set.Cell(Hub.Y+1596);++Y)
        for(int X=Set.Cell(Hub.X-1596);X<=Set.Cell(Hub.X+1596);++X)
        {
            auto& List=Set.Hash[Set.GridId(X,Y)];
            for(int J=0;J<Set.Pieces[Id].Count;++J)
                List.AddUnique(Set.Pieces[Id].First+J);
        }
    }
    for(int K=0;K<2;++K)
    {
        const TCHAR* Color[]={TEXT("CrossStop"),TEXT("CrossCaution"),TEXT("CrossGo")};
        auto Pose=Lift.Part[8+K].Pose*D.Span;
        for(int H=0;H<3;++H)
        {
            auto T=Pose;
            if(H!=2) T.SetScale3D(FVector(.00001));
            D.SwitchLight[K][H]=Set.Place(Set.Batch(Color[H],Skin,57000,false),T);
            Set.Attach(Set.Pieces[D.Signal[K]].Stamp,D.SwitchLight[K][H]);
        }
    }
    D.Last=Set.Pieces.Num();
    D.Position(Raid,true);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Ponte Alto %d cm, %d pairs of deck panels"),int32(Str.Length()),D.Bays.Num());
}
