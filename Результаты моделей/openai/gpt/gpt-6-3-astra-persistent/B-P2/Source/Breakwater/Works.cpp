#include "District.h"
#include "Raid.h"

void FCivilWorks::Works(const FSite& S)
{
    const FPlan P(S);
    switch(S.Type)
    {
        case EPort::Arsenal: Yard(P); break;
        case EPort::Refinery: Terminal(P); break;
        case EPort::Lighthouse: Cape(P); break;
        case EPort::Vineyard: Estate(P); break;
        case EPort::Citadel: Fort(P); break;
        case EPort::Quarry: Quarry(P); break;
        case EPort::Relay: Signals(P); break;
        default: break;
    }
}

void FCivilWorks::Container(const FPlan& Base,int32 Count,bool Stack)
{
    for(int K=0;K<Count;++K)
    {
        const FPlan C=Base.Child(320*(K*2-Count+1),Range(-9,9),0,Chance()?0:180);
        const int Tiers=(Stack && Chance(.72f))?(Chance(.33f)?3:2):1;
        int32 Last=-1;
        for(int Z=0;Z<Tiers;++Z)
        {
            static const TCHAR* Keys[]={TEXT("Green"),TEXT("Red"),TEXT("Blue")};
            int32 Next=Stock(Keys[Int(0,2)],C.Child(0,0,259*Z,Chance()?180:0));
            Set.Bear(Last,Next);
            Last=Next;
        }
    }
}

void FCivilWorks::Staging(const FPlan& Base,int32 Style)
{
    Stock(TEXT("Tent"),Base);
    if(Style==0)
    {
        Stock(TEXT("Cot"),Base.Child(-16,-211,0,-80));
        Stock(TEXT("Stack"),Base.Child(-156,153,0,14));
        Stock(TEXT("Drum"),Base.Child(-170,253));
        Stock(TEXT("Gen"),Base.Child(95,437,0,90));
    }
    else
    {
        Stock(TEXT("Desk"),Base.Child(-147,-165));
        Stock(TEXT("Kiosk"),Base.Child(-163,177));
        Stock(TEXT("Timber"),Base.Child(118,227));
    }
    Stock(TEXT("Bags"),Base.Child(-379,-82));
    Stock(TEXT("Bags"),Base.Child(-379,160));
    Stock(TEXT("Light"),Base.Child(-438,-418,0,9));
    Supply(Base.Child(-62,24,0,7),1);
}
void FCivilWorks::Flood(const FPlan& P)
{
    int32 Id=Part(TEXT("PortFlood"),P,EStuff::Metal,537,-1,false,122000);
    Set.Box(Id,P.At(0,0,72),{103,111,72},P.Angle);
    Set.Box(Id,P.At(0,0,864),{19,19,724},P.Angle);
    Set.Box(Id,P.At(0,0,1521),{16,198,79},P.Angle);
    Set.CastShade(P.O,145,1510);
}
void FCivilWorks::Yard(const FPlan& P)
{
    // Service garage, portal cranes, an open tank lane and stacked freight
    // with three crosscuts make separate routes to the landing stage.
    Monument(P.Child(-3100,-3550,9,90),EMonument::Hangar);
    Park(P.Child(-3840,-3790,9,90),BWTactical::Truck);
    Motor(P.Child(-2450,-3472,9,90),MotorJeep);
    Stock(TEXT("Stack"),P.Child(-2986,-2603,9,-14));
    Stock(TEXT("Fuel"),P.Child(-3213,-2651,9));
    Stock(TEXT("Gen"),P.Child(-3124,-4239,9));
    House(P.Child(-3383,1810,0,-90),4,3,2,4,true);
    House(P.Child(-1384,1722,0,-90),3,3,1,4,true);
    Staging(P.Child(-2373,3480,0,10));
    Park(P.Child(-3873,3675,0,-95),BWTactical::TruckBurn);
    Industrial(TEXT("Mast"),P.Child(-4277,4987,0,6));
    Industrial(TEXT("Rescue"),P.Child(-819,4916,0,-147));
    Flood(P.Child(-4417,928,0,16));
    Boundary(P.Child(-4762,3370,0,90),13,2);
    Boundary(P.Child(-2614,5648),12,2);
    Boundary(P.Child(-2546,-5230),14,2);
    Motor(P.Child(-2260,773,0,9),MotorAPC);
    Motor(P.Child(1815,-844,0,180),MotorTank);
    Industrial(TEXT("Crane"),P.Child(3930,2501,0,12));
    Industrial(TEXT("Crane"),P.Child(3951,-1960,0,-8));
    Industrial(TEXT("Reel"),P.Child(2893,-2525,0,13));
    Industrial(TEXT("Reel"),P.Child(2698,-2510,0,-3));
    Industrial(TEXT("Pipes"),P.Child(3746,4552,0,-13));
    Industrial(TEXT("Pipes"),P.Child(3886,4992));
    Flood(P.Child(3007,5105,0,202));
    Flood(P.Child(2428,-5311,0,141));
    for(int K=0;K<4;++K)
    {
        Container(P.Child(1515,1176+1024*K,0,K%2==0?180:0),4,K!=0);
        if(K!=1) Container(P.Child(1165,1460+1024*K),3);
        if(K%2)
        {
            Supply(P.Child(2111,966+1024*K),1);
            Stock(TEXT("Stack"),P.Child(1103,963+1024*K));
        }
    }
    Container(P.Child(870,-1580),3);
    Container(P.Child(511,-1910),4);
    Container(P.Child(-143,-2913,0,88),2);
    Container(P.Child(878,-3573),2);
    Container(P.Child(916,-3888),2);
    Container(P.Child(-33,-4845),3);
    Industrial(TEXT("Van"),P.Child(1195,-2714,0,171));
    Park(P.Child(1792,-4711,0,89),BWTactical::Truck);
    Stock(TEXT("Light"),P.Child(2919,-1109,0,152));
    for(int K=0;K<5;++K)
    {
        FPlan C=P.Child(2773+K*296,-3350,0,88);
        if(K!=2) Stock(K==3?TEXT("Rebar"):TEXT("Barrier"),C);
    }
    Stock(TEXT("Barrier"),P.Child(-574,-871,0,109));
    Stock(TEXT("Fuel"),P.Child(1779,-2407));
    Stock(TEXT("Drum"),P.Child(1703,-2391));
    Stock(TEXT("Pallet"),P.Child(3377,3762));
    Stock(TEXT("Cross"),P.Child(-4576,634));
    Supply(P.Child(2164,-1421),1);
    Supply(P.Child(3225,3534),1,true);
    Supply(P.Child(335,-3156),1);
    Supply(P.Child(682,-4644),2);
    Supply(P.Child(-3960,4142),1,true);
    Supply(P.Child(-173,4538),1,true);
    Supply(P.Child(4086,2192),3);
    Supply(P.Child(3808,-1841),1);
    TArray<FVector> Grid={P.At(-4907,-833),P.At(-2541,-863),P.At(296,-800),P.At(2522,-552)};
    PowerLine(Grid);
}
void FCivilWorks::Terminal(const FPlan& P)
{
    // Containment berms around six oil tanks. Leave through-cuts for operators
    // between adjacent ranks and face the stairs towards different lanes.
    for(int Row=0;Row<2;++Row)
    {
        for(int K=0;K<3;++K)
        {
            const FPlan T=P.Child(-3765+2308*K,1958+2547*Row,0,(Row?-139:37)+K*25);
            Industrial(TEXT("Tank"),T);
            if(K<2)
            {
                Industrial(TEXT("Pipes"),P.Child(-2613+2308*K,1817+2547*Row));
                Stock(TEXT("Fuel"),P.Child(-2735+2308*K,2046+2547*Row));
                Stock(TEXT("Drum"),P.Child(-2793+2308*K,2141+2547*Row));
                Supply(P.Child(-2577+2308*K,2260+2547*Row),1,K==1);
            }
        }
        Boundary(P.Child(-4879,1973+2538*Row,0,90),6,1);
        Boundary(P.Child(1984,1950+2538*Row,0,90),5,1);
        for(int K=0;K<2;++K)
            Boundary(P.Child(-3036+3070*K,925+2513*Row),7,1);
    }
    Flood(P.Child(-3759,3081,0,55));
    Flood(P.Child(2542,1063,0,156));
    Boundary(P.Child(-1647,5592),20,1);
    Industrial(TEXT("Crane"),P.Child(3738,3496,0,21));
    Industrial(TEXT("Pipes"),P.Child(3038,5209,0,0));
    Industrial(TEXT("Tower"),P.Child(-3851,-1730));
    Industrial(TEXT("Tower"),P.Child(-3837,-3640,0,180));
    Industrial(TEXT("Tower"),P.Child(-2083,-1680,0,180));
    Industrial(TEXT("Pipes"),P.Child(-2931,-1614));
    Industrial(TEXT("Pipes"),P.Child(-2963,-3544));
    Industrial(TEXT("Pipes"),P.Child(-3889,-2672,0,90));
    Industrial(TEXT("Flare"),P.Child(-1841,-3892,0,180));
    Industrial(TEXT("Flare"),P.Child(-2429,-4770));
    for(int K=0;K<4;++K) Industrial(TEXT("Pipes"),P.Child(-1075,-2011-599*K,0,90));
    Industrial(TEXT("Van"),P.Child(-3162,-2621,0,-73));
    House(P.Child(630,-1904,0,90),4,3,2,4,true);
    House(P.Child(834,-4434,0,90),3,3,1,4,true);
    Motor(P.Child(1943,-2702,0,82),MotorJeep);
    Industrial(TEXT("Rescue"),P.Child(1996,-4778,0,85));
    Staging(P.Child(3732,-1786,0,167),1);
    Container(P.Child(3444,-3422,0,13),2);
    Container(P.Child(3561,-4711),3);
    Motor(P.Child(-2781,602,0,183),MotorAPC);
    Stock(TEXT("Light"),P.Child(-4751,-1239,0,-7));
    Stock(TEXT("Stack"),P.Child(-259,-1002,0,12));
    Stock(TEXT("Blue"),P.Child(-41,-3378));
    Stock(TEXT("Red"),P.Child(-3752,-4957));
    Stock(TEXT("Timber"),P.Child(-2613,-3242));
    Supply(P.Child(-3395,-2323),0);
    Supply(P.Child(-2513,-1213),1);
    Supply(P.Child(-512,-3277),0,true);
    Supply(P.Child(-3453,-4515),1);
    Supply(P.Child(-1882,-3312),1);
    Supply(P.Child(2862,-3217),1);
    Boundary(P.Child(-4635,-3479,0,90),11,2);
    Boundary(P.Child(-1896,-5330),14,2);
    Park(P.Child(2903,1843,0,18),BWTactical::Truck);
    Supply(P.Child(3522,1574),1,true);
    Flood(P.Child(4243,-5182,0,145));
    TArray<FVector> Line={P.At(-4763,-843),P.At(-2097,-768),P.At(189,-867),P.At(2967,-854)};
    PowerLine(Line);
}
