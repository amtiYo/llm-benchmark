#include "District.h"
#include "Raid.h"
#include "../../Art/Motor/Civilian.inl"

void FCivilWorks::Post(const FPlan& P,int32 Mode)
{
    for(int Side:{1,-1})
    {
        for(int I0=-1;I0<=1;++I0)
            Stock(Mode==0?TEXT("Bags"):TEXT("Barrier"),P.Child(149*I0,570*Side,0,90));
        for(int Y=0;Y<3;Y++)
            Stock(TEXT("Bastion"),P.Child(482*Side,(400+108*Y)*Side));
        Stock(TEXT("Light"),P.Child(725*Side,629*Side,0,Side>0?15:178));
        Stock(TEXT("Gate"),P.Child(962*Side,448*Side,0,Side>0?0:180));
    }
    Stock(TEXT("Tent"),P.Child(-170,1043));
    Stock(TEXT("Stack"),P.Child(-287,1184));
    Stock(TEXT("Timber"),P.Child(-96,971,0,-12));
    Stock(TEXT("Fuel"),P.Child(230,982));
    Stock(TEXT("Drum"),P.Child(186,1047));
    Supply(P.Child(-360,897,0,19),1);
    Supply(P.Child(-329,-734,0,74),0,true);
}
void FCivilWorks::Rural(const FSite& S)
{
    const FPlan P(S);
    if(S.Type==EPort::Hospital)
    {
        Monument(P.Child(0,0,4.5),EMonument::Hospital);
        Boundary(P.Child(-2110,-846,0,90),5,2);
        Boundary(P.Child(-2110,1207,0,90),3,2);
        Boundary(P.Child(85,1930),7,2);
        Boundary(P.Child(-1063,-1860),5,2);
        Boundary(P.Child(2370,-2010),3,1);
        Stock(TEXT("Gate"),P.Child(2660,-512));
        Stock(TEXT("Light"),P.Child(2134,667,0,142));
        Stock(TEXT("Bags"),P.Child(2660,798,0,24));
        Stock(TEXT("Bags"),P.Child(2660,976,0,-12));
        Stock(TEXT("Stack"),P.Child(1453,1696));
        Stock(TEXT("Fuel"),P.Child(-1701,-962));
        Stock(TEXT("Drum"),P.Child(-1745,-891));
        Stock(TEXT("Bike"),P.Child(-1773,901,0,115));
        Stock(TEXT("Timber"),P.Child(1892,-1528,0,82));
        Motor(P.Child(2310,1441,0,-67),MotorJeep);
        Motor(P.Child(-1765,374,0,167),MotorQuad);
        Abandoned(P.Child(2326,-1160,0,-82),BWCivil::Van,1);
        Plant(P.Child(-1970,1718),3,.92);
        Plant(P.Child(739,-1692),2,.77);
        Plant(P.Child(-1944,-1624),5,.88);
    }
    else if(S.Type==EPort::Checkpoint)
    {
        Post(P);
        Stock(TEXT("Blue"),P.Child(490,-1176,0,3));
        Motor(P.Child(-619,-1070),Site%2?MotorJeep:MotorQuad);
        Plant(P.Child(-1132,1057),2,.93f);
        Plant(P.Child(1361,-934),0,.87f);
    }
    else
    {
        House(P.Child(-884,410,0,0),3,2,1,Int(0,3));
        if(Chance()) House(P.Child(786,-839,0,90),2,2,1,3);
        else
        {
            Stock(TEXT("Red"),P.Child(920,-1157));
            Stock(TEXT("Blue"),P.Child(853,-851));
            Stock(TEXT("Timber"),P.Child(657,-563,0,-4));
            Supply(P.Child(862,-570),0);
        }
        Stock(TEXT("Bags"),P.Child(-233,-851,0,127));
        Stock(TEXT("Bike"),P.Child(-450,807,0,90));
        Stock(TEXT("Drum"),P.Child(-229,891));
        Stock(TEXT("Pallet"),P.Child(-307,1023));
        if(Chance(.62f)) Motor(P.Child(935,268,0,-12),Site%3?MotorQuad:MotorJeep);
        else Stock(TEXT("Car"),P.Child(935,268,0,-12));
        Plant(P.Child(280,934),3,1.04f);
        Plant(P.Child(1350,1090),4,1.07f);
        for(int K=-4;K<=4;++K) Plant(P.Child(306*K,1378),Int(0,3)?5:3,Range(.58f,.91f));
    }
}
void FCivilWorks::Town(const FSite& S)
{
    const FPlan P(S);
    bool Quay=S.Coastal();
    const float Begin=Quay?-5000:-6500;
    const int32 Count=Quay?5:7;
    // Lay out blocks on both sides of the through-road. Leave two generous
    // crossings to the rear courts and alleys between individual houses.
    for(int Side:{1,-1})
    {
        Street(P,Quay,Side,Count);
        for(int K=0;K<Count;++K)
        {
            float U=Begin+840+K*1770;
            bool Court=K==(Side==1?2:Count-2);
            if(!Court)
            {
                // Each trading row retains the same rear utility rooms,
                // balconies and upper storeys as its neighbours.
                int Key=-1;
                if(Side>0 && K==1) Key=Quay?2:1;
                if(Side<0 && K==2) Key=Quay?5:3;
                if(Side<0 && K==0) Key=Quay?4:0;
                bool Double=Chance(.76f) || Key>=0;
                int32 Depth=Chance(.54f)?3:2;
                float V=840+170*Depth+Range(0,168);
                if(Key>=0) V=862+170*Depth;
                float Ahead=U+Range(-109,106);
                House(P.Child(Ahead,V*Side,0,-Side*90),Double?4:3,Depth,Double?Int(2,3):1,Int(0,3),Chance(.2),Key);
                if(Key<0 && Chance(.63)) Stock(TEXT("Awning"),P.Child(Ahead-371*Side,(V-170*Depth-92)*Side,236,-Side*90));
                if(Key<0) Stock(Chance()?TEXT("Bin"):TEXT("Pot"),P.Child(Ahead-444,655*Side,4,-Side*90));
                if(Key<0 && Chance(.63)) Stock(TEXT("Bike"),P.Child(Ahead+485,693*Side,4,Range(-15,15)));
                const int Face=Side>0?0:180;
                bool Good=Chance(.51f);
                bool Burnt=!Good && Chance(.45f);
                if(Side<0 && K==1)
                    Abandoned(P.Child(U+23,446*Side,0,Face),BWCivil::Bus,Quay?1:(I.Seed%7==0?2:0));
                else if(Side>0 && K==Count-1)
                    Abandoned(P.Child(U-24,448*Side,0,Face),BWCivil::Van,Quay?3:0);
                else if(Good) Stock(TEXT("Car"),P.Child(U+23,473*Side,0,Face));
                else if(Burnt) Stock(TEXT("Wreck"),P.Child(U+70,458*Side,0,Face+7));
                if(K%2)
                    Plant(P.Child(U+807,970*Side),5,Range(.66,1.07));
                else Stock(TEXT("Lamp"),P.Child(U+716,623*Side,4,-Side*90));
            }
            else
            {
                Motor(P.Child(U,1244*Side,0,Range(-18,8)),3);
                Stock(TEXT("Cafe"),P.Child(U-522,736*Side,4,-Side*90));
                Stock(TEXT("Kiosk"),P.Child(U-679,1218*Side,0,-Side*90));
                Stock(TEXT("Bags"),P.Child(U+492,679*Side,4,90));
                Stock(TEXT("Barrier"),P.Child(U+575,1084*Side,0,16));
                Stock(TEXT("Bin"),P.Child(U+587,1514*Side,0,12));
                Plant(P.Child(U-581,1643*Side),2,1.f);
                Supply(P.Child(U+541,1491*Side),0,true);
            }
            if(K%3==0)
            {
                Stock(TEXT("Blue"),P.Child(U,3247*Side,0,Range(-9,9)));
                Stock(TEXT("Stack"),P.Child(U-176,3502*Side,0,Range(-13,10)));
                Stock(TEXT("Timber"),P.Child(U-418,3312*Side,0,Range(-13,10)));
                Stock(TEXT("Fuel"),P.Child(U-87,3473*Side));
                Plant(P.Child(U-675,3562*Side),3,.92);
                Supply(P.Child(U-416,3475*Side),1);
            }
            else
                House(P.Child(U,3510*Side,0,Range(-5,5)-90*Side),3,2,1,Int(0,3));
            Plant(P.Child(U+720,2788*Side),K%2?3:2,Range(.71f,.94f));
            Plant(P.Child(U-461,4503*Side),4,Range(.69f,1.18f));
            Plant(P.Child(U+184,4612*Side),3,Range(.69f,.99f));
        }
    }
    if(!Quay) Stock(TEXT("Barrier"),P.Child(Begin-51,414,0,93));

}
