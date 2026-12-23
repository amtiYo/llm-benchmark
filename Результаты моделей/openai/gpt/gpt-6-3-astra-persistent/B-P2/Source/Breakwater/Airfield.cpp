#include "District.h"
#include "Raid.h"
#include "../../Art/Motor/Tactical.inl"
#include "../../Art/Motor/Civilian.inl"

void FCivilWorks::Airfield(const FSite& S)
{
    FPlan P(S);
    auto* Lens=Raid.Equipment(TEXT("TWhite"));
    int32 Edge=Set.Batch(TEXT("PortLight"),Lens,29600,false);
    int32 Hold=Set.Batch(TEXT("PortRed"),Lens,34400,false);
    int32 Approach=Set.Batch(TEXT("PortPush"),Lens,34100,false);
    for(int Side:{-1,1})
    {
        for(int K=-13;K<=13;++K)
            Set.Place(FMath::Abs(K)>10?Hold:Edge,P.Pose(954*K,1017*Side));
        for(int K=-4;K<=4;++K)
            Set.Place(Approach,P.Pose(14154*Side,K*224));
        const int U=Side==1?-5800:1410;
        const int V=Side==1?3050:-3020;
        for(int K=0;K<12;++K)
            Set.Place(Approach,P.Pose(U+999*FMath::Cos(K*UE_PI/6.),V+999*FMath::Sin(K*UE_PI/6.)));
    }
    Flood(P.Child(-14462,-3954,0,35));
    Flood(P.Child(-8595,4060,0,-98));
    Flood(P.Child(5238,4351,0,-103));
    Flood(P.Child(-507,-4352,0,105));
    Flood(P.Child(12060,3732,0,-133));
    const FPlan Hangars[3]={P.Child(-11950,-3520,9,90),P.Child(-6940,-3520,9,90),P.Child(9390,3490,9,-90)};
    for(int K=0;K<3;++K)
    {
        const auto& H=Hangars[K];
        Monument(H,EMonument::Hangar,K+3);
        for(int Sign:{1,-1})
        {
            Stock(TEXT("Bollard"),H.Child(1468,Sign*1288));
            Stock(TEXT("Bollard"),H.Child(1468,Sign*1431));
            if(K!=1 || Sign==-1)
                Stock(TEXT("Cart"),H.Child(949,Sign*1451,0,Sign*6));
        }
        Stock(TEXT("Fuel"),H.Child(-890,-1611));
        Stock(TEXT("Fuel"),H.Child(-838,-1515));
        Stock(TEXT("Drum"),H.Child(-799,-1596));
        Stock(TEXT("Gen"),H.Child(-1256,-514));
        Stock(TEXT("Stack"),H.Child(-1182,982));
        if(K==0) Park(H.Child(75,-110),BWTactical::Fighter);
        if(K==1)
        {
            Park(H.Child(169,-241),BWTactical::Drone);
            Stock(TEXT("Green"),H.Child(-843,631,0,90));
            Stock(TEXT("Pallet"),H.Child(-678,-311,0,32));
            Stock(TEXT("Gen"),H.Child(-792,-780,0,-12));
        }
        if(K==2)
        {
            Park(H.Child(-315,-412,0,7),BWTactical::Scout);
            Park(H.Child(448,634,0,-23),BWTactical::Scout);
            Stock(TEXT("Red"),H.Child(-707,731,0,19));
            Motor(H.Child(631,-546,0,11),MotorJeep);
        }
    }
    Monument(P.Child(3000,3440,9,-90),EMonument::Tower);
    Park(P.Child(6900,-3000,0,90),BWTactical::Fighter);
    Park(P.Child(-11110,2810,0,-90),BWTactical::Fighter);
    Park(P.Child(-3540,3398,0,-90),BWTactical::Scout);
    Park(P.Child(-2020,-3410,0,5),BWTactical::Truck);
    Park(P.Child(4872,-3782,0,-4),BWTactical::TruckBurn);
    // A staggered holding pair. Each can roll with the other parked.
    Motor(P.Child(-11950,321,0,0),MotorWing);
    Motor(P.Child(-13250,-943,0,0),MotorWing);
    Motor(P.Child(-5800,3050,0,-12),MotorHeli);
    Motor(P.Child(1410,-3020,0,14),MotorHeli);
    Motor(P.Child(-2410,-2460),MotorAPC);
    Motor(P.Child(5340,2610,0,-90),MotorJeep);
    Motor(P.Child(4490,2461,0,-97),MotorQuad);
    Motor(P.Child(-1857,2838,0,-88),MotorJeep);
    House(P.Child(1145,3510,0,-90),4,2,2,4,true);
    House(P.Child(13437,-2543,0,90),4,3,1,4,false);
    Stock(TEXT("Tent"),P.Child(13397,2535,0,-90));
    Stock(TEXT("Desk"),P.Child(13501,2711));
    Stock(TEXT("Cot"),P.Child(13216,2518,0,12));
    Supply(P.Child(13612,2403),1);
    Stock(TEXT("Gen"),P.Child(12746,2592,0,91));
    Stock(TEXT("Green"),P.Child(12803,3303));
    Stock(TEXT("Barrier"),P.Child(12733,1456,0,90));
    Stock(TEXT("Barrier"),P.Child(12570,1663));
    Stock(TEXT("Light"),P.Child(12418,2273,0,-49));
    Stock(TEXT("Gate"),P.Child(14533,1565));
    Stock(TEXT("Cart"),P.Child(-12507,3468,0,14));
    Stock(TEXT("Light"),P.Child(-12691,2180,0,71));
    Stock(TEXT("Red"),P.Child(-13567,3210,0,89));
    Stock(TEXT("Blue"),P.Child(-13863,3193,0,90));
    Stock(TEXT("Timber"),P.Child(-13147,3048,0,13));
    Supply(P.Child(-13267,3181),1);
    Stock(TEXT("Light"),P.Child(-9698,-2238,0,83));
    Stock(TEXT("Light"),P.Child(-4618,-2477,0,32));
    Stock(TEXT("Light"),P.Child(7514,1945,0,-124));
    Stock(TEXT("Gen"),P.Child(2070,3100,0,-18));
    Stock(TEXT("Cart"),P.Child(3681,3831,0,33));
    Stock(TEXT("Bags"),P.Child(3699,2742,0,68));
    Stock(TEXT("Bags"),P.Child(3892,2651,0,68));
    Stock(TEXT("Light"),P.Child(4472,3081,0,-85));
    Stock(TEXT("Car"),P.Child(5940,2656,0,91));
    Abandoned(P.Child(-13093,-1735,0,5),BWCivil::Fire,0);
    Stock(TEXT("Bin"),P.Child(6120,2934,0,4));
    Stock(TEXT("Stack"),P.Child(5837,3241));
    Supply(P.Child(6002,3176),0,true);
    for(int K=0;K<6;++K)
        Stock(TEXT("Bastion"),P.Child(-9280,-3180-108*K));
    Stock(TEXT("Green"),P.Child(-9739,-3998,0,90));
    Stock(TEXT("Tent"),P.Child(-846,-3218,0,90));
    Stock(TEXT("Shelf"),P.Child(-631,-3370,0,89));
    Stock(TEXT("Cot"),P.Child(-1082,-3231));
    Stock(TEXT("Stack"),P.Child(-4114,-2968));
    Supply(P.Child(-851,-3160),2);
    Supply(P.Child(-9672,-3100),1);
    Supply(P.Child(-4051,-2799),1,true);
    Stock(TEXT("Red"),P.Child(3648,-2980,0,86));
    Stock(TEXT("Stack"),P.Child(3918,-2974));
    Stock(TEXT("Rebar"),P.Child(4230,-2873,0,28));
    Stock(TEXT("Wreck"),P.Child(4922,-2664,0,-11));
    Supply(P.Child(3823,-3242),1);
    Stock(TEXT("Fuel"),P.Child(8391,-2475));
    Stock(TEXT("Fuel"),P.Child(8361,-2411));
    Stock(TEXT("Cart"),P.Child(8270,-2584,0,-39));
    Stock(TEXT("Blue"),P.Child(9571,-2955,0,-16));
    int32 Lower=Stock(TEXT("Green"),P.Child(9618,-2585));
    int32 Upper=Stock(TEXT("Green"),P.Child(9618,-2585,259));
    if(Lower>=0 && Upper>=0) Set.Bear(Lower,Upper);
    Stock(TEXT("Light"),P.Child(10307,-2757,0,159));
    Supply(P.Child(9691,-2257),1);
}
