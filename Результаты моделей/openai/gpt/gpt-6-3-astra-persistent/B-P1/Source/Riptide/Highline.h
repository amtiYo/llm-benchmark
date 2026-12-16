#pragma once
#include "TideWorld.h"
#include "Street.h"
namespace Tide::Airfield
{
inline void Campus(FMatch& M,const FSite& S)
{
    auto At=[&](double X,double Y){return S.Pos+Rot(V(X,Y,.0),S.Axis);};
    auto Put=[&](const TCHAR* Name,double X,double Y,double Yaw,bool Supply=false)
    {
        return M.PlaceBuilding(Name,At(X,Y),S.Direction+Yaw,Supply);
    };
    int Id=Put(TEXT("tower"),40.,-22.,-90.);
    if(Id>=0)
    {
        const auto Order=M.Buildings[Id].Parts;
        auto Tie=[&](int Support,int Index){M.Parts[Order[Support]].Dependents.Add(Order[Index]);};
        for(int Child:{2,5,6,7})Tie(1,Child);
        for(int Child:{3,8,9})Tie(2,Child);
        for(int Child:{4,10,11})Tie(3,Child);
        M.TowerCap=Order[4];
        M.Parts[Order[0]].HP=970.;
        M.Parts[Order[1]].HP=514.;
        M.Parts[Order[2]].HP=464.;
        M.Parts[Order[3]].HP=414.;
        int I=0;
        for(V Q:M.Prefabs.FindChecked(TEXT("tower")).Loot)
        {
            V P=At(40.,-22.)+Rot(Q,-Side(S.Axis));
            if(I==0||I==3||I==7)
            {
                int Box=M.PlaceBuilding(TEXT("chest"),P,S.Direction-90.,true);
                int Support=Q.Z<1.?0:Q.Z<10.?1:Q.Z<19.?2:3;
                if(Box>=0)
                {
                    M.Parts[Order[Support]].Dependents.Add(M.Buildings[Box].Parts[0]);
                    if(I==7)M.Items.Last().Quality=2;
                }
            }
            else if(I==6||I==1)M.SpawnItem(ELoot::Blaster,P+Z(.141),I==6?2:0,I==6?1:0);
            else M.SpawnItem(I==4?ELoot::Medical:I==5?ELoot::Armor:ELoot::Power,P+Z(.16),0,1,44);
            ++I;
        }
    }
    Put(TEXT("terminal"),20.,-22.,-90.,true);
    int Pole=Put(TEXT("mast"),-51.,-11.,0.);
    if(Pole>=0)M.WindMount=M.Buildings[Pole].Parts[0];
    for(int Side0:{-1,1})
        for(double X:{-54.,-38.,-23.,-9.,9.,23.,38.,54.})
            Put(TEXT("lights"),X,Side0*7.52,X>0.?180.:0.);
    Put(TEXT("tug"),21.,11.,7.);
    for(double Gap:{3.4,6.8})
        Put(TEXT("cart"),21.-Dir(7.).X*Gap,11.-Dir(7.).Y*Gap,7.);
    Put(TEXT("sedan"),-20.,-12.,-21.);
    Put(TEXT("sedan"),31.2,-11.,13.);
    Put(TEXT("barrier"),-44.,-12.,-7.);
    Put(TEXT("chest"),-44.39,-12.97,13.,true);
    Put(TEXT("crate"),-47.6,14.,64.);
    Put(TEXT("chest"),-46.1,14.4,41.,true);
    Put(TEXT("barrier"),-46.,13.,5.);
    for(int K=0;K<3;++K)Put(TEXT("barrier"),-6.+K*4.1,-32.,2.);
}

inline void Draw(FMatch& M)
{
    if(M.Parts.IsValidIndex(M.TowerCap)&&M.Parts[M.TowerCap].Active)
    {
        V Base=M.Parts[M.TowerCap].Pos+Z(26.28);
        M.Show(TEXT("town_beacon"),T(R(.0,FMath::Fmod(M.Intro*71.,360.),.0),Base));
    }
    if(M.Parts.IsValidIndex(M.WindMount)&&M.Parts[M.WindMount].Active)
    {
        V At=M.Parts[M.WindMount].Pos+Z(7.36);
        double Wind=M.Intro;
        double Yaw=AngleTo(M.Scene.SunDirection)+47.+9.28*FMath::Sin(Wind*.72)+2.96*FMath::Sin(2.48*Wind);
        double Flap=FMath::Sin(Wind*6.4)+FMath::Cos(Wind*7.83);
        double Tilt=-7.6+M.Scene.Squall*7.+2.67*Flap;
        M.Show(TEXT("town_sock"),T(R(Tilt,Yaw,3.8*Flap),At));
    }
}
}
