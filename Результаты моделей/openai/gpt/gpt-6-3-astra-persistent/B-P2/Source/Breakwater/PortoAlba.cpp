#include "District.h"
#include "Raid.h"
#include "../../Art/Street/Street.inl"
#include "../../Art/Motor/Civilian.inl"

void FCivilWorks::Frontage(const FPlan& Plane,int32 Parent,int32 Shop)
{
    check(Shop>=0 && Shop<BWStreet::ShopCount);
    const auto& Trade=BWStreet::Shops[Shop];
    auto& Block=Set.Buildings[Parent];
    auto Pose=Plane.Pose();
    const auto* Doorway=&BWStreet::StreetEntrance;
    Door(Plane.Child(Doorway->X,Doorway->Y,0,BWStreet::StreetDoorYaw));
    auto* Ink=Raid.Equipment(Trade.Atlas);
    Block.ProxyFirst=Set.Pieces.Num();
    TMap<FString,int32> ByName;
    for(int K=0;K<Trade.Count;++K)
    {
        const auto& PartData=Trade.Pieces[K];
        const bool Window=PartData.Material==BWAero::Glass;
        const bool Load=PartData.Section==BWAero::Wall;
        EStuff Type=Window?EStuff::Glass:(PartData.Material==BWAero::Concrete?EStuff::Plaster:
            (PartData.Material==BWAero::Steel?EStuff::Metal:EStuff::Timber));
        const int Health=Window?14:(Load?381:Type==EStuff::Metal?113:72);
        int Group=Set.Batch(PartData.Name,Ink,Load||Window?0:30100,!Window);
        int Id=Set.Piece(Set.Place(Group,Pose),Type,Health,Parent,Load);
        ByName.Add(PartData.Name,Id);
        for(int J=0;J<PartData.NumBoxes;++J)
        {
            const auto& Box=PartData.Box[J];
            Set.Box(Id,Pose.TransformPosition(Box.Center),Box.HalfSize,Plane.Angle+Box.Yaw,Box.Rise);
        }
    }
    Block.ProxyEnd=Set.Pieces.Num();
    for(int K=0;K<Trade.LinkCount;++K)
    {
        const auto& Edge=Trade.Links[K];
        Block.Links.Emplace(ByName.FindChecked(Edge.Parent),ByName.FindChecked(Edge.Child));
    }
    for(int K=0;K<Trade.LightCount;++K)
    {
        const auto& Lamp=Trade.Lights[K];
        FLinearColor Hue=Lamp.Warm?FLinearColor(1,.635,.37):FLinearColor(.72,.879,1);
        auto* Bulb=Raid.Light(nullptr,Pose.TransformPosition(Lamp.Center),Hue,Lamp.Radius*(Raid.Sky.Night()?1.17f:1.f),Raid.Sky.Radiance*(Lamp.Warm?2.16f:1.91f));
        Set.Lamps.Add({Bulb,ByName.FindChecked(Lamp.Part),ByName.FindChecked(Trade.Power),8700});
    }
    Block.Distant=Set.Place(Set.Batch(Trade.Proxy,Ink),Pose);
    Set.DistantBlocks.Add(Parent);
    const int Cache=Int(0,Trade.LootCount-1);
    for(int K=0;K<Trade.LootCount;++K)
    {
        auto Point=Trade.Loot[K];
        if(K!=Cache && Chance(.58f)) continue;
        Supply(Plane.Child(Point.X,Point.Y,Point.Z,Range(-37,28)),Shop==BWStreet::Berto?1:0,K!=Cache);
    }
}

void FCivilWorks::PortoAlba(const FSite& S)
{
    const FPlan P(S);
    // Straight through-running route from the island road, through the
    // departures arch and on to a driveable second surface on the ship.
    Monument(P.Child(2300,1480,8),EMonument::Passenger);
    Monument(P.Child(S.ExtentX-118,0,-P.O.Z),EMonument::Ship);
    // Past the entrance is a parade of four local businesses, split by
    // low garden walls and sheltered courtyards.
    const int Choices[]={BWStreet::Forno,BWStreet::Cesta,BWStreet::Berto,BWStreet::Sole};
    int Order=Int(0,3);
    for(int Side:{-1,1})
    {
        Street(P.Child(-250,0),true,Side,2);
        for(int J=0;J<2;++J)
        {
            float X=-4410+1770*J;
            House(P.Child(X,1376*Side,0,-90*Side),4,3,Int(2,3),Int(0,3),Chance(.26f),Choices[Order++%4]);
            Stock(TEXT("Lamp"),P.Child(X+743,652*Side,4,-90*Side));
            if(J==0) Plant(P.Child(X-796,1617*Side),5,.85f);
            if(Side>0)
            {
                House(P.Child(X,3410,0,-90+Range(-8,8)),3,2,1,1);
                Plant(P.Child(X-695,3071),3,.92);
            }
            else
            {
                House(P.Child(X,-3180,0,90+Range(-6,6)),3,2,1,0,true);
                Plant(P.Child(X+738,-2723),5,.756);
            }
        }
        Stock(TEXT("Barrier"),P.Child(-839,551*Side,0,90));
        Stock(TEXT("Bollard"),P.Child(-1477,406*Side));
        Stock(TEXT("Bollard"),P.Child(-1321,406*Side));
        for(int N=0;N<4;++N)
            Stock(TEXT("Bollard"),P.Child(4730+N*376,534*Side));
        Stock(TEXT("Lamp"),P.Child(5141,821*Side,0,-90*Side));
        Stock(TEXT("Bags"),P.Child(6258,841*Side,0,11*Side));
        Stock(TEXT("Quay"),P.Child(6836,1174*Side,9,90));
        Supply(P.Child(5912,858*Side,0,31),1);
    }
    Abandoned(P.Child(-3980,448),BWCivil::Van,1);
    Abandoned(P.Child(-2310,-441,0,176),BWCivil::Hatch,2);
    // Coach stop and taxi rank. Low hard cover runs toward the ferry but
    // leaves multiple crosscuts for infantry arriving from the beach.
    Abandoned(P.Child(-1117,2510,0,91),BWCivil::Bus,0);
    for(int K=0;K<3;++K)
    {
        Stock(TEXT("Bench"),P.Child(-445,1530+K*512,0,180));
        Stock(TEXT("Pot"),P.Child(-414,1741+K*512));
        Plant(P.Child(944+1591*K,4371),3,Range(.917,1.08));
        Boundary(P.Child(1002+1509*K,4191),3,1);
    }
    Motor(P.Child(-2407,4931,0,179),MotorJeep);
    Stock(TEXT("Bike"),P.Child(-664,3130,0,96));
    Stock(TEXT("Bin"),P.Child(-497,3593));
    for(int K=0;K<5;++K)
    {
        auto End=P.Child(-4725+K*1757,5537);
        Plant(End,5,Range(.77f,1.067f));
        Boundary(End.Child(690,62),3,4);
        if(K%2)
        {
            Stock(TEXT("Cafe"),End.Child(555,-633,0,19));
            Stock(TEXT("Kiosk"),End.Child(714,-710,0,201));
        }
    }
    Stock(TEXT("Kiosk"),P.Child(-1093,-1083,0,180));
    Stock(TEXT("Tent"),P.Child(-920,-2332,0,91));
    Stock(TEXT("Timber"),P.Child(-1172,-2239));
    Stock(TEXT("Gen"),P.Child(-1057,-2892));
    Supply(P.Child(-742,-2125),1);
    Motor(P.Child(1648,-1470,0,3),MotorJeep);
    Stock(TEXT("Light"),P.Child(3541,-958));
    // Freight lanes behind the ticket hall.
    for(int K=0;K<3;++K)
    {
        float X=1590+1480*K;
        bool Loaded=K!=1;
        Abandoned(P.Child(X,-2996,0,Range(-4,4)),K==1?BWCivil::Saloon:BWCivil::Van,K%3);
        if(Loaded) Abandoned(P.Child(X-383,-3547,0,Range(-7,1)),BWCivil::Pickup,K);
        if(!Loaded)
        {
            Stock(TEXT("Car"),P.Child(X,-4618,0,11));
            Supply(P.Child(X,-4057,0,-27),0,true);
        }
        Boundary(P.Child(X,-5176),3,2);
    }
    Container(P.Child(-2744,-5257),4,true);
    Container(P.Child(-4051,-5876),3,false);
    Industrial(TEXT("Reel"),P.Child(-1856,-4575,0,7));
    Stock(TEXT("Pallet"),P.Child(-1468,-4639));
    Stock(TEXT("Fuel"),P.Child(-1783,-4270));
    Stock(TEXT("Stack"),P.Child(-1447,-4826));
    Supply(P.Child(-1365,-4261),1);
    Stock(TEXT("Light"),P.Child(-4822,-4557));
    Industrial(TEXT("Van"),P.Child(5026,2983,0,-24));
    Stock(TEXT("Pallet"),P.Child(5367,3113));
    Stock(TEXT("Fish"),P.Child(5339,3100,16));
}
