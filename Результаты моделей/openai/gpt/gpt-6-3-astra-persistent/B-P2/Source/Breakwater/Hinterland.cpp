#include "District.h"
#include "Raid.h"

void FCivilWorks::Cape(const FPlan& P)
{
    Monument(P.Child(1130,-1850,9,161),EMonument::Light);
    House(P.Child(-1196,-1284,0,85),4,2,2,3);
    House(P.Child(-983,1782,0,-94),3,3,1,1);
    House(P.Child(607,2320,0,-84),2,3,1,0);
    Stock(TEXT("Bike"),P.Child(-876,-694,0,17));
    Stock(TEXT("Car"),P.Child(-187,938,0,-23));
    Stock(TEXT("Bench"),P.Child(1751,-1470,0,13));
    Stock(TEXT("Bench"),P.Child(1266,1033,0,13));
    Stock(TEXT("Lamp"),P.Child(1965,1532));
    Stock(TEXT("Pot"),P.Child(-229,-1321));
    Stock(TEXT("Pallet"),P.Child(-276,2259));
    Stock(TEXT("Fish"),P.Child(-486,2452));
    Stock(TEXT("Drum"),P.Child(-179,-2232));
    Industrial(TEXT("Skiff"),P.Child(-2114,-2713,0,93));
    Industrial(TEXT("Van"),P.Child(-1536,2815,0,-19));
    Boundary(P.Child(1425,-2781),4,4);
    Boundary(P.Child(-796,-1897),3,1);
    Boundary(P.Child(1416,2009,0,90),5,4);
    Plant(P.Child(-2092,1040),0,.81);
    Plant(P.Child(-1891,-1761),5,.79);
    Plant(P.Child(116,-918),3,.92);
    Plant(P.Child(-1204,-2459),1,.86);
    Plant(P.Child(-567,-2673),4,.89);
    Plant(P.Child(-1063,-3221),3,.84);
    Plant(P.Child(-105,1429),5,.93);
    Plant(P.Child(-303,3155),4,.86);
    Supply(P.Child(-1883,-2703),1);
    Supply(P.Child(1581,-2460),1,true);
    Supply(P.Child(-467,2118),0,true);
    Motor(P.Child(-2104,2148,0,-83),MotorJeep);
}

void FCivilWorks::Estate(const FPlan& P)
{
    // Cypress and orchard rows follow the contour of the graded fields.
    Monument(P.Child(1592,2183,10,-87),EMonument::Chapel);
    House(P.Child(-1125,1866,0,-90),4,3,3,3);
    House(P.Child(-2657,1847,0,-90),3,3,1,2);
    House(P.Child(12,-1321,0,90),4,3,2,1);
    House(P.Child(2011,-2722,0,24),3,3,1,3);
    House(P.Child(3381,-1228,0,89),2,2,1,0);
    House(P.Child(-1975,-1454,0,93),3,2,1,0);
    for(int K=-4;K<=4;++K)
    {
        if(K!=0 && K!=1) Plant(P.Child(831*K,605),5,Range(.66f,.96f));
        if(K!=2) Plant(P.Child(850*K,-577),5,Range(.72f,.97f));
    }
    for(int J=0;J<6;++J) for(int K=0;K<3;++K)
        if(Chance(.94)) Plant(P.Child(-3805+J*811,-3635+K*613),3,Range(.47,.72));
    for(int K=0;K<5;++K)
    {
        Plant(P.Child(-3894+K*1270,3523),K%2?1:2,.77);
        Stock(TEXT("Pot"),P.Child(2995,1126+430*K));
    }
    Boundary(P.Child(2030,3554),9,4);
    Boundary(P.Child(3149,2403,0,90),7,1);
    Boundary(P.Child(-3821,1906,0,90),5,4);
    Boundary(P.Child(159,-2203),10,1);
    Boundary(P.Child(-2650,-2126),4,1);
    Boundary(P.Child(2422,-1453),3,4);
    Stock(TEXT("Pot"),P.Child(2106,1463));
    Stock(TEXT("Pot"),P.Child(1892,1145));
    Stock(TEXT("Car"),P.Child(2469,1089,0,12));
    Stock(TEXT("Cafe"),P.Child(-228,1214,0,74));
    Stock(TEXT("Bench"),P.Child(2618,2048,0,-4));
    Stock(TEXT("Bench"),P.Child(2788,2961,0,8));
    Stock(TEXT("Bike"),P.Child(-674,2689,0,-16));
    Stock(TEXT("Stack"),P.Child(3291,-2164));
    Stock(TEXT("Timber"),P.Child(3441,-2321,0,14));
    Supply(P.Child(3522,-2166),1);
    Supply(P.Child(2337,3138),0,true);
    Supply(P.Child(-289,842),0);
    Industrial(TEXT("Van"),P.Child(-825,2988,0,-3));
    Motor(P.Child(1502,-923,0,171),MotorJeep);
    PowerLine({P.At(-4417,857),P.At(-1804,850),P.At(427,869),P.At(2479,695)});
}

void FCivilWorks::Fort(const FPlan& P)
{
    // Breachable perimeter walls leave two opposed motor entrances and
    // narrower pedestrian cuts between the batteries and command offices.
    Boundary(P.Child(534,3890),21,0);
    Boundary(P.Child(-435,-3823),20,0);
    for(int Side:{-1,1})
    {
        Boundary(P.Child(4152,Side*2490,0,90),8,0);
        Boundary(P.Child(-4152,Side*2260,0,90),8,0);
        Stock(TEXT("Gate"),P.Child(-4114,Side*842,0,Side==1?180:0));
        Stock(TEXT("Gate"),P.Child(4114,Side*1044,0,Side==1?0:180));
        Stock(TEXT("Light"),P.Child(-3775,Side*729,0,179));
        for(int K=0;K<5;++K)
        {
            int32 Lower=Stock(TEXT("Bastion"),P.Child(-2924+K*108,728*Side));
            if(K<2) Set.Bear(Lower,Stock(TEXT("Bastion"),P.Child(-2924+K*108,728*Side,138)));
            Stock(TEXT("Bastion"),P.Child(3031+K*108,827*Side));
        }
        Stock(TEXT("Cross"),P.Child(3876,Side*617,0,35));
    }
    House(P.Child(-2684,-1644,0,90),4,2,1,4,true);
    Monument(P.Child(-1420,2350,8,-90),EMonument::Fort);
    House(P.Child(174,-1757,0,90),4,3,1,4,true);
    House(P.Child(2976,1873,0,-90),4,2,2,4,true);
    Industrial(TEXT("Dish"),P.Child(1061,2703,0,77));
    Industrial(TEXT("Mast"),P.Child(-756,-2994));
    Motor(P.Child(2543,-2248,0,125),MotorHeli);
    Motor(P.Child(1110,712,0,183),MotorAPC);
    Motor(P.Child(-1417,-1712,0,80),MotorJeep);
    Container(P.Child(2981,3150),2);
    Container(P.Child(-2407,-2916),2);
    Container(P.Child(-2461,-3258),2,false);
    Staging(P.Child(543,-2917,0,165),1);
    Park(P.Child(-3636,2682,0,-88),BWTactical::Truck);
    Flood(P.Child(3661,-3515,0,147));
    Flood(P.Child(-3778,-3355,0,39));
    Flood(P.Child(3703,3524,0,-135));
    Stock(TEXT("Bags"),P.Child(1691,1956,0,82));
    Stock(TEXT("Gen"),P.Child(1921,3016,0,38));
    Stock(TEXT("Wreck"),P.Child(-710,-660,0,22));
    Stock(TEXT("Barrier"),P.Child(1081,-673,0,79));
    Stock(TEXT("Rebar"),P.Child(-3386,-1030,0,-13));
    Stock(TEXT("Timber"),P.Child(2393,2624,0,18));
    Supply(P.Child(-3198,-2722),1);
    Supply(P.Child(1875,2247),1);
    Supply(P.Child(2726,2880),1);
    Supply(P.Child(798,-1210),2);
    Supply(P.Child(-1081,-1109),1,true);
}
void FCivilWorks::Signals(const FPlan& P)
{
    Industrial(TEXT("Mast"),P.Child(1816,-1443));
    Industrial(TEXT("Dish"),P.Child(-2231,-1354,0,-138));
    Industrial(TEXT("Dish"),P.Child(-1291,-1458,0,-98));
    Industrial(TEXT("Dish"),P.Child(-323,-1395,0,-37));
    Industrial(TEXT("Radar"),P.Child(886,1443,0,124));
    House(P.Child(-1381,1349,0,-90),4,2,2,4,true);
    Stock(TEXT("Gen"),P.Child(743,-1592,0,88));
    Stock(TEXT("Fuel"),P.Child(744,-1403));
    Stock(TEXT("Fuel"),P.Child(654,-1377));
    Stock(TEXT("Light"),P.Child(2047,1760,0,-133));
    Stock(TEXT("Green"),P.Child(2354,1189,0,95));
    Stock(TEXT("Bags"),P.Child(-1994,-709,0,88));
    Stock(TEXT("Bags"),P.Child(-1752,-716,0,88));
    Boundary(P.Child(-224,-2119),14,2);
    Boundary(P.Child(17,2236),13,2);
    Stock(TEXT("Gate"),P.Child(-2490,575,0,180));
    Supply(P.Child(1690,-1016),1);
    Supply(P.Child(2128,1047),1,true);
    Supply(P.Child(-764,-933),1);
    Supply(P.Child(-444,1824),1,true);
    Motor(P.Child(-2477,1428,0,-93),MotorQuad);
    Motor(P.Child(-152,506,0,186),MotorAPC);
}
void FCivilWorks::Quarry(const FPlan& P)
{
    Industrial(TEXT("Digger"),P.Child(-2532,-1728,0,-16));
    Industrial(TEXT("Digger"),P.Child(2998,-2887,0,149));
    Industrial(TEXT("Haul"),P.Child(525,-1210,0,184));
    Industrial(TEXT("Haul"),P.Child(-1765,-3368,0,38));
    Industrial(TEXT("Haul"),P.Child(3058,2410,0,103));
    Industrial(TEXT("Pipes"),P.Child(-67,-3209,0,5));
    Industrial(TEXT("Pipes"),P.Child(-25,-2853,0,5));
    Industrial(TEXT("Reel"),P.Child(-1291,-853,0,92));
    Park(P.Child(1634,1670,0,85),BWTactical::TruckBurn);
    House(P.Child(-2471,1789,0,-90),4,3,2,4,true);
    House(P.Child(-884,1747,0,-90),3,3,1,3,true);
    Staging(P.Child(461,3032,0,21),1);
    Container(P.Child(-1267,3137),3);
    Container(P.Child(-3314,-3130,0,86),2);
    Stock(TEXT("Rebar"),P.Child(-1708,-1554,0,14));
    Stock(TEXT("Light"),P.Child(3317,-1232,0,177));
    Stock(TEXT("Wreck"),P.Child(-235,-694,0,-13));
    Stock(TEXT("Kiosk"),P.Child(-3243,-886));
    Stock(TEXT("Timber"),P.Child(-2964,-2215));
    Stock(TEXT("Pallet"),P.Child(-2853,-2113));
    Stock(TEXT("Drum"),P.Child(2164,-1277));
    Stock(TEXT("Fuel"),P.Child(2080,-1314));
    Flood(P.Child(3699,-3371,0,142));
    Flood(P.Child(-3512,3498,0,-61));
    Motor(P.Child(2871,933,0,189),MotorJeep);
    Motor(P.Child(1164,-2667,0,94),MotorTank);
    Supply(P.Child(-3046,-1917),0,true);
    Supply(P.Child(1763,2765),1);
    Supply(P.Child(-968,-2789),1);
    Supply(P.Child(3144,-1968),0,true);
    Supply(P.Child(-1702,2822),0);
    Supply(P.Child(-189,-1494),1);
    Supply(P.Child(2264,-954),0);
    // Exposed benches follow the long axis of the cut. The lower quarry
    // floor is broad enough to manoeuvre an armored vehicle past the excavators.
    auto* Karst=Raid.Surface(TEXT("Karst"));
    for(int Side:{1,-1})
    for(int K=0;K<18;++K)
    {
        if(K>6 && K<10 && Side==1) continue;
        float X=-4480+526*K;
        int Variant=Int(0,5);
        int Group=Set.Batch(FString::Printf(TEXT("Rock%d"),Variant),Karst);
        FPlan Rock=P.Child(X,Side*Range(4326,4899),-Range(56,115),Range(-9,9));
        FVector Stretch(Range(2.4,4.6),Range(1.34,2.1),Range(1.6,4.9));
        int32 Piece=Set.Piece(Set.Place(Group,Rock.Pose(0,0,0,0,Stretch)),EStuff::Rock,1330);
        Set.Box(Piece,Rock.At(0,0,29*Stretch.Z),FVector(134,93,87)*Stretch,Rock.Angle);
        Set.CastShade(Rock.O,375,Stretch.Z*125);
        for(int J=0;J<6;++J)
        {
            FPlan Chip=Rock.Child(Range(-244,244),-Side*Range(218,382),0,Range(-53,46));
            Chip.O=I.Snap(Chip.O);
            float Width=Range(.11,.41);
            Set.Place(Group,Chip.Pose(0,0,-9,0,FVector(Width,Width,.56*Width)));
        }
    }
}
