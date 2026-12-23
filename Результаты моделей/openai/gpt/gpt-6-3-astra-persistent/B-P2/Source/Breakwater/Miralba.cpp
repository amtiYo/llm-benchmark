#include "District.h"
#include "Raid.h"
#include "../../Art/Hotel/Hotel.inl"
#include "../../Art/Motor/Civilian.inl"

// The main lane follows the contour in front of the hotel. A separate
// slip road passes underneath the cantilever at reception.
void FIsland::LinkResort()
{
    const FSite& S=Sites[12];
    constexpr float RoadX=4290.f;
    float EndY=S.ExtentY+711.f;
    int Existing=Roads.Num();
    Route(S.At(RoadX,-EndY),S.At(RoadX,EndY),true);
    Route(S.At(2480,-1570),S.At(2480,1570),true);
    for(int Side:{-1,1})
    {
        Route(S.At(2480,1570*Side),S.At(2920,2220*Side),true);
        Route(S.At(2920,2220*Side),S.At(RoadX,3210*Side),true);
        const auto Start=S.At(RoadX,EndY*Side);
        double Best=MAX_dbl;
        FVector Goal=Start;
        for(int J=TownRoadCount;J<Existing;++J)
        {
            for(const auto& P:Roads[J].Path)
            {
                const auto D=(P-Start).GetSafeNormal2D();
                double Dot=(D|S.Y)*Side;
                if(Dot<-.26 || Sample(P).Urban>73 || ((D|S.X)<-.17 && Dot<.44)) continue;
                double Span=FVector::Dist2D(P,Start);
                double Z=FMath::Abs(P.Z-Start.Z);
                double Score=Span+Z*2+FMath::Max(0.,Z-Span*.17)*11+4160*(1.-Dot);
                if(Score<Best) {Best=Score; Goal=P;}
            }
        }
        if(Best<MAX_dbl && FVector::DistSquared2D(Start,Goal)>440*440) Route(Start,Goal);
    }
}

void FCivilWorks::Miralba(const FSite& S)
{
    const FPlan P(S);
    const FPlan Block=P.Child(0,0,FSite::HotelSill);
    Monument(Block,EMonument::Hotel);
    const auto Pad=BWHotel::HotelHelipad;
    Motor(Block.Child(Pad.X,Pad.Y,Pad.Z,2),MotorHeli);
    // Covered lane, two parking aprons and screening at the rear court.
    Motor(P.Child(1440,-3247,0,9),MotorJeep);
    Motor(P.Child(1425,-3891,0,-9),MotorQuad);
    Abandoned(P.Child(1372,3538,0,178),BWCivil::Saloon,1);
    Abandoned(P.Child(1351,3902,0,185),BWCivil::Van,2);
    Abandoned(P.Child(1378,4457,0,166),BWCivil::Hatch,1,true);
    Abandoned(P.Child(1307,-4273,0,-8),BWCivil::Pickup,0);
    Abandoned(P.Child(3131,4031,0,89),BWCivil::Bus,1);
    auto Garden=[&](const FPlan& B,int Shape)
    {
        const int Bed=Part(TEXT("RoadBed"),B,EStuff::Concrete,259,-1,false,39700);
        Set.Box(Bed,B.At(0,0,18),{256,99,29},B.Angle);
        Plant(B,Shape,Shape<6?Range(.82f,1.08f):Range(.74f,.99f));
        for(int Side:{-1,1})
            Plant(B.Child(Side*88,Side*28),7,Range(.49f,.74f));
    };
    Stock(TEXT("Barrier"),P.Child(3232,-304,0,-4));
    Stock(TEXT("Bags"),P.Child(3218,302,0,8));
    Stock(TEXT("Light"),P.Child(1811,-2231,0,224));
    Stock(TEXT("Timber"),P.Child(1562,3130,0,76));
    Stock(TEXT("Stack"),P.Child(1688,3166,0,94));
    Stock(TEXT("Bin"),P.Child(-3831,-2077,0,-4));
    Stock(TEXT("Trash"),P.Child(-3811,-1951,0,-15));
    Stock(TEXT("Bike"),P.Child(1044,-2619,0,15));
    Supply(P.Child(1513,2997,0,15),1);
    Supply(P.Child(-3795,-1595,0,65),0,true);
    for(int Side:{-1,1})
    {
        for(int K=0;K<4;++K)
        {
            FPlan Bay=P.Child(1343,Side*(3194+K*350));
            int32 Slot=Part(TEXT("RoadBay"),Bay,EStuff::Pavement,112,-1,false,27300,false);
            Set.Box(Slot,Bay.At(0,0,-4),{288,174,5.4},Bay.Angle);
            Set.Box(Slot,Bay.At(-189,0,8),{13,76,8},Bay.Angle);
        }
        for(int K=0;K<7;++K)
        {
            FPlan Along=P.Child(-4181+590*K,Side*3143);
            int32 Walk=Part(TEXT("RoadLido"),Along,EStuff::Pavement,329,-1,false,32300);
            Set.Box(Walk,Along.At(0,0,-13),{295,163,19},Along.Angle);
        }
        for(float X:{2173.f,2791.f,3891.f})
        {
            FPlan Drain=P.Child(X,Side*(X>3000?809:1472));
            int32 Gate=Part(TEXT("RoadStorm"),Drain,EStuff::Pavement,77,-1,false,18500,false);
            Set.Box(Gate,Drain.At(0,0,-6),{36,62,8},P.Angle);
        }
        Garden(P.Child(-4195,Side*427,0,90),6);
        Garden(P.Child(-4225,Side*2078,0,90),7);
        Garden(P.Child(2107,Side*3744,0,90),5);
        Garden(P.Child(3447,Side*1078,0,90),6);
        Stock(TEXT("Lamp"),P.Child(4803,Side*2884,0,178));
        Stock(TEXT("Lamp"),P.Child(3752,Side*1671,0,2));
        Stock(TEXT("Lamp"),P.Child(1907,Side*4282,0,-Side*69));
        Stock(TEXT("Bench"),P.Child(-4198,Side*1110,0,180));
        Stock(TEXT("Bench"),P.Child(-1465,Side*3097,6,-Side*90));
        Stock(TEXT("Pot"),P.Child(-4171,Side*1289));
        Stock(TEXT("Pot"),P.Child(1817,Side*1467));
        Stock(TEXT("Pot"),P.Child(-1637,Side*3108,6));
        Boundary(P.Child(-2334,Side*4459),9,4);
        Boundary(P.Child(-4697,Side*1650,0,90),8,3);
        Boundary(P.Child(4981,Side*1350,0,90),6,1);
        Boundary(P.Child(879,Side*4808),6,1);
        for(int K=0;K<5;++K)
        {
            FPlan Bed=P.Child(-3217+K*741,Side*(3984+Range(-77,81)));
            Garden(Bed,K%3==0?1:5);
        }
        for(int K=0;K<3;++K)
            Plant(P.Child(5167,Side*(667+K*1098)),K==1?1:5,Range(.71f,.938f));
        Plant(P.Child(-3916,Side*3028),2,1.12f);
        Plant(P.Child(-4471,Side*3712),5,.79f);
        Plant(P.Child(-2513,Side*3305),3,.77f);
    }
}
