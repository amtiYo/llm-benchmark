#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::Geothermal(int Site)
{
    auto& S=Sites[Site];
    S.Category=TEXT("GEOTHERMAL STATION");
    auto At=[&](double X,double Y){return S.Pos+Rot(V(X,Y,.0),S.Axis);};
    auto Put=[&](const TCHAR* Key,double X,double Y,double Yaw)
    {
        return PlaceBuilding(Key,At(X,Y),S.Direction+Yaw,false);
    };
    int Bowl=Put(TEXT("stack"),-15.,25.,90.);
    int Well=Put(TEXT("vent"),-15.,25.,90.);
    int Hall=Put(TEXT("dynamo"),19.5,25.,90.);
    int Deck=Put(TEXT("conduit"),2.5,25.,.0);
    int Pumps=Put(TEXT("wellhead"),-22.,-24.,-90.);
    if(Bowl<0||Well<0||Hall<0||Deck<0||Pumps<0)return;
    auto Point=[&](int Id,V Q)
    {
        const auto& B=Buildings[Id];
        return B.P+Rot(Q,Dir(B.Heading));
    };
    auto Part=[&](int Id,int K){return Buildings[Id].Parts[K];};
    auto Support=[&](int Id,int A,int B){Parts[Part(Id,A)].Dependents.Add(Part(Id,B));};
    for(int K:{2,4,5,6,7})Support(Bowl,1,K);
    Support(Bowl,2,3);
    Support(Hall,1,2);Support(Hall,2,3);
    Parts[Part(Bowl,1)].Dependents.Add(Part(Deck,0));
    Parts[Part(Hall,2)].Dependents.Add(Part(Deck,0));
    Parts[Part(Bowl,0)].HP=1448.;Parts[Part(Bowl,1)].HP=698.;
    Parts[Part(Bowl,2)].HP=512.;Parts[Part(Bowl,3)].HP=338.;
    Parts[Part(Hall,0)].HP=928.;Parts[Part(Hall,1)].HP=488.;Parts[Part(Hall,2)].HP=416.;
    Parts[Part(Deck,0)].HP=294.;
    SpringPart=Part(Well,0);Parts[SpringPart].HP=781.;
    SpringPoint=Point(Well,Z(.17));
    WheelPose=T(R(0,Buildings[Hall].Heading,.0),Point(Hall,V(-3.2,-6.2,2.65)));
    WheelPart=Part(Hall,8);
    auto Emit=[&](int Id,int K,V Q,double Size){Vents.Add({Point(Id,Q),Part(Id,K),Size});};
    Emit(Well,0,Z(.19),1.);
    Emit(Bowl,0,V(8.491,-5.474,1.746),.17);
    Emit(Hall,3,V(3.916,-7.921,17.42),.59);
    Emit(Pumps,1,V(3.83,5.26,15.48),.64);
    Emit(Pumps,2,V(-4.938,-7.26,13.58),.42);
    S.Entries.Add(At(-15.,8.9));S.Entries.Add(At(19.5,12.6));S.Entries.Add(At(-22.,-12.2));
    // Both halves of the intake ring lead to the same stairwell across the
    // service bridge. Losing any intermediate landing invalidates that route.
    for(double Q:{-1.,1.})
    {
        auto& Path=Stairs.AddDefaulted_GetRef();
        Path.Base=At(0.,25.);Path.Axis=S.Axis;Path.X=34.;Path.Y=15.4;
        auto Mark=[&](int Id,int K,double X,double Y,double H0)
        {
            Path.Landings.Add({Point(Id,V(X,Y,H0)),Part(Id,K)});
        };
        Mark(Hall,0,-12.4,.0,.0);Mark(Hall,0,-7.42,.0,.17);
        Mark(Hall,1,-7.42,6.54,.17);Mark(Hall,1,7.42,6.54,4.37);
        Mark(Hall,2,7.42,9.58,4.37);Mark(Hall,2,-7.42,9.58,8.57);
        Mark(Hall,2,-7.42,12.37,8.57);Mark(Hall,2,.0,12.37,8.57);
        Mark(Hall,2,.0,14.01,8.57);Mark(Deck,0,2.426,.0,8.57);
        Mark(Deck,0,-2.608,.0,8.57);
        for(int J=0;J<=12;++J)
        {
            V Offset=Dir(-90.+Q*J*15.)*13.18;
            Mark(Bowl,1,Offset.X,Offset.Y,8.57);
        }
    }
    for(int Id:{Bowl,Hall,Pumps})
    {
        const auto& Slots=Prefabs.FindChecked(Buildings[Id].Name).Loot;
        for(int K=0;K<Slots.Num();++K)
        {
            V P=Point(Id,Slots[K]);
            bool Closed=Id==Bowl?(K==0||K==5):Id==Hall?(K==2||K==5):K==1;
            if(Closed)
            {
                double Yaw=Buildings[Id].Heading+(Id==Bowl?90.:0.);
                int Box=PlaceBuilding(TEXT("chest"),P,Yaw,true);
                int Level=Slots[K].Z>7.?Id==Bowl?1:2:0;
                if(Box>=0)
                {
                    Parts[Part(Id,Level)].Dependents.Add(Part(Box,0));
                    if(Level>0)Items.Last().Quality=2;
                }
            }
            else
            {
                ELoot Type=K==0||K==3||K==6?ELoot::Blaster:K%3==2?ELoot::Power:K%3==1?ELoot::Armor:ELoot::Medical;
                int Gear=K==3?1:K==6?4:0;
                SpawnItem(Type,P+Z(.15),Gear,K==6?1:0,Type==ELoot::Armor?41:46);
            }
        }
    }
}

void FMatch::DrawWorks()
{
    if(!Parts.IsValidIndex(WheelPart)||!Parts[WheelPart].Active)return;
    double Spin=FMath::Fmod(Intro*93.,360.);
    Show(TEXT("town_flywheel"),T(R(.0,.0,Spin),V::ZeroVector)*WheelPose);
}

bool FMatch::RideSpring(FPilot& A,const FInput& Command,int Who)
{
    if(!Parts.IsValidIndex(SpringPart)||!Parts[SpringPart].Active||!A.Standing||A.Submerging||A.Ladder>=0||
       Time-A.LiftAt<8.||V::DistSquared2D(A.P,SpringPoint)>2.9*2.9||FMath::Abs(A.P.Z-SpringPoint.Z)>.47)return false;
    bool Human=Who==0&&!Automated;
    if(Human&&!Command.Action&&!Command.Jump)return false;
    if(!Human&&V::Dist2D(A.P,A.Goal)<106.)return false;
    A.State=EState::Dive;A.Join=A.LiftAt=Time;A.Launch=Time-3.1;A.Standing=false;A.Sprinting=false;
    A.Velocity=Z(62.1);A.AirTime=A.Slide=A.Load=A.Med=0.;A.Chute=0.;A.Wet=false;
    A.P.Z=SpringPoint.Z+.086;A.Eye=1.48;
    A.Stair=A.Boarding=A.WaitStop=A.WantStop=A.Interest=A.SeekVehicle=-1;
    A.OnStair=A.Leaving=A.Vault=false;A.PathAt=.0;A.Route.Reset();
    Sound(TEXT("geyser"),SpringPoint,1.23,1.,Human);
    Burst(SpringPoint+Z(.27),RGB(0xffcc79),3,1.9);
    if(Human)
    {
        Prompt.Reset();SubPrompt.Reset();Look.Land=.77;Look.Shake=.61;
        Look.FloorOffset=.0;Look.Aim=.0;
    }
    return true;
}
}
