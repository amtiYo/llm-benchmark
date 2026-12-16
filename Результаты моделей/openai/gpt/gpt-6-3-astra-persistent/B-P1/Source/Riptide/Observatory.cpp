#include "TideWorld.h"

namespace Tide
{
void FMatch::WeatherStation(FSite& S)
{
    auto At=[&](double X,double Y){return S.Pos+Rot(V(X,Y,.0),S.Axis);};
    auto Put=[&](const TCHAR* Name,double X,double Y,double Turn)
    {
        V Base=At(X,Y);
        double Bearing=S.Direction+Turn;
        int Key=PlaceBuilding(Name,Base,Bearing,false);
        if(Key<0)return;
        // Placing a chest may relocate Buildings and Parts. Keep indices.
        const auto Slots=Buildings[Key].Parts;
        auto Tie=[&](int Support,int Index){Parts[Slots[Support]].Dependents.Add(Slots[Index]);};
        V Forward=Dir(Bearing);
        const auto& Plot=Prefabs.FindChecked(Name);
        S.Entries.Add(Base-Forward*(Plot.Size.X*.5+1.81));
        bool Tower=Name==FString(TEXT("apex"));
        bool Hall=Name==FString(TEXT("forecast"));
        bool Lab=Name==FString(TEXT("sonde"));
        if(Tower)
        {
            for(int J=1;J<4;++J)Tie(J,J+1);
            for(int Child:{5,10,11,12})Tie(4,Child);
            Parts[Slots[0]].HP=998.;
            for(int J=1;J<5;++J)Parts[Slots[J]].HP=627.-J*49.;
            Apex.Radar=Slots[5];Apex.Yaw=Bearing;
            Apex.Panel=Base+Z(19.77);
        }
        else if(Hall)
        {
            for(int Child:{4,9,10,11})Tie(1,Child);
            Parts[Slots[0]].HP=651.;Parts[Slots[1]].HP=443.;
            Parts[Slots[2]].HP=Parts[Slots[3]].HP=296.;
        }
        else if(Lab)
        {
            Apex.Shed=Slots[0];
            Apex.Pad=Base+Rot(V(.0,3.744,1.553),Forward);
        }
        else
        {
            Apex.Cups=Slots[1];
            Apex.Sensor=Base+Rot(V(2.823,3.713,15.08),Forward);
            Parts[Apex.Cups].HP=238.;
        }
        int I=-1;
        for(V Socket:Plot.Loot)
        {
            ++I;
            V Point=Base+Rot(Socket,Forward);
            bool Case=Tower?(I==2||I==5||I==9):Hall?(I==1||I==8):Lab?I==2:I==1;
            uint32 Code=NoiseBits(uint32(Seed)+I*341u+Key*1943u);
            int Gear=int(Code%5u);
            if(Case)
            {
                int Support=!Tower?(Socket.Z<2.?0:1):Socket.Z<2.?0:Socket.Z<7.?1:Socket.Z<11.?2:Socket.Z<16.?3:4;
                int Box=PlaceBuilding(TEXT("chest"),Point,Bearing+double(I*91),true);
                if(Box<0)continue;
                Parts[Slots[Support]].Dependents.Add(Buildings[Box].Parts[0]);
                Items.Last().Gear=Gear;
                if(Tower&&I==9)Items.Last().Quality=2;
            }
            else if(I==0||I==3||I==6||I==7)
                SpawnItem(ELoot::Blaster,Point+Z(.15),Gear,I>4?1:0);
            else SpawnItem(I==4||I==8?ELoot::Medical:I==1||I==9?ELoot::Armor:ELoot::Power,Point+Z(.15),0,1,46);
        }
    };
    Put(TEXT("apex"),-8.5,20.5,90.);
    Put(TEXT("forecast"),5.5,-19.25,-90.);
    Put(TEXT("sonde"),-22.5,-18.75,-90.);
    Put(TEXT("gauge"),19.5,18.5,90.);
    for(int K:{-3,-1,1,3})
    {
        V Pole=At(K*10.,(K==3||K==-1)?-7.64:7.64);
        PlaceBuilding(TEXT("lamp"),Pole,S.Direction+(K==3||K==-1?90.:-90.),false);
    }
    SpawnItem(ELoot::Blaster,At(-24.,3.3)+Z(.18),0,0,1);
    SpawnItem(ELoot::Armor,At(-15.,-3.78)+Z(.17),0,0,47);
}

void FMatch::Balloon()
{
    auto& O=Apex;
    if(O.Disabled||O.Released||!Parts.IsValidIndex(O.Shed))return;
    if(!Parts[O.Shed].Active){O.Disabled=true;return;}
    if(Time-O.Ascent>=4.21)O.Released=true;
    if(Time>=O.Ascent&&Time-Dt<O.Ascent)Sound(TEXT("canopy"),O.Pad,.72,.68);
}

void FMatch::DrawObservatory()
{
    const auto& O=Apex;
    if(Parts.IsValidIndex(O.Radar)&&Parts[O.Radar].Active)
    {
        V Base=Parts[O.Radar].Pos+Z(24.86);
        double Scan=O.Yaw+Time*19.+FMath::Sin(Time*.47)*4.;
        Show(TEXT("town_radar"),T(R(0.,Scan,.0),Base));
    }
    if(Parts.IsValidIndex(O.Cups)&&Parts[O.Cups].Active)
    {
        double Spin=Time*127.+127.*FMath::Sin(Time*.57);
        Show(TEXT("town_cups"),T(R(0.,O.Yaw+Spin,.0),O.Sensor));
    }
    if(O.Disabled||(!O.Released&&(!Parts.IsValidIndex(O.Shed)||!Parts[O.Shed].Active)))return;
    double Age=Time-O.Ascent;
    if(Age>99.)return;
    double Climb=FMath::Max(.0,Age);
    double Height0=4.26*(Climb-.87+.87*FMath::Exp(-Climb/.87));
    double DriftTime=FMath::Max(.0,Age-4.1);
    V Direction=Spout.Scheduled?Spout.Axis:Dir(O.Yaw+55.);
    V Drift0=Direction*(2.84*DriftTime*Step(.0,4.35,DriftTime));
    V Swing=Side(Direction)*(FMath::Sin(Time*1.14)*(.082+Step(2.,21.,DriftTime)*2.97));
    V P=O.Pad+Z(Height0+.058*FMath::Sin(Time*1.77))+Swing+Drift0;
    double Roll0=FMath::Sin(Climb*1.39)*Step(12.,38.,Height0)*4.6;
    Show(TEXT("town_aerostat"),T(R(.0,O.Yaw+180.+7.3*FMath::Sin(Time*.392)+Climb*7.,Roll0),P));
}

bool FMatch::ForecastPanel(const FPilot& A,bool AutoRead)const
{
    if(!Parts.IsValidIndex(Apex.Radar)||!Parts[Apex.Radar].Active||Apex.NextRadius<1.||
       A.ForecastFor==Phase+1||A.State!=EState::Ground||A.Vehicle>=0||A.Tram>=0)return false;
    V To=Apex.Panel-A.Eyes();
    if(FMath::Abs(To.Z)>1.73||To.SizeSquared2D()>4.67*4.67)return false;
    return AutoRead||(R(A.Pitch,A.Yaw,.0).Vector()|To.GetSafeNormal())>.56;
}

void FMatch::ReadForecast(int Who)
{
    auto& A=Agents[Who];
    A.ForecastFor=Phase+1;
    Apex.LastScan=Time;
    Sound(TEXT("mark"),Apex.Panel,.88,.67,Who==0);
    if(Who==0&&!Automated)
        Tell(TEXT("APEX  /  FORECAST"),TEXT("M  /  The next eye is marked in amber"),4.27,RGB(0xffcc75));
}
}
