#include "TideWorld.h"

namespace Tide
{
void FMatch::TestApex(int& Passed,int& Failed)
{
    auto& A=Player();
    V Base=Apex.Panel-Z(19.77);
    V Axis=Dir(Apex.Yaw);
    auto Expect=[&](bool OK,const TCHAR* Caption)
    {
        if(OK){++Passed;return;}
        ++Failed;
        UE_LOG(LogTemp,Display,TEXT("CHECK FAILED %d APEX / %s / @%s pos %s step %d/%d/%d"),Seed,Caption,
            *Local(A.P-Base,Axis).ToString(),*A.P.ToString(),A.Stair,A.StairStep,A.StairEnd);
    };
    if(!Sites.ContainsByPredicate([](const FSite& S){return S.Type==3;}))return;
    Expect(Apex.Radar>=0&&Apex.Cups>=0&&Apex.Shed>=0,TEXT("site instruments"));
    if(Apex.Radar<0)return;
    auto At=[&](V Q){return Base+Rot(Q,Axis);};
    auto Pose=[&](V From,V Toward)
    {
        A=FPilot{};A.State=EState::Ground;A.P=From;A.Standing=true;
        A.Yaw=AngleTo(Toward-From);
        A.Think=Time+76.;A.Progress=From;A.LastP=From;A.ProgressAt=Time;
        A.Gear[0]={2,1,6};
    };
    Dt=1./60.;
    auto Go=[&](V Where,bool Auto=false)
    {
        A.Goal=Where;A.Route.Reset();A.PathAt=.0;A.Think=Time+47.;
        double GoalDistance=Auto?.67:.146;
        for(int I=0;I<(Auto?1710:320)&&V::Dist(A.P,Where)>.16;++I)
        {
            FInput Cmd;
            if(Auto)
            {
                if(V::Dist(A.P,Where)<GoalDistance)break;
                Cmd=Bot(0);
                A.Yaw=R::NormalizeAxis(A.Yaw+Cmd.MouseX);
                A.Pitch+=Cmd.MouseY;
            }
            else
            {
                if(V::Dist2D(A.P,Where)<GoalDistance)break;
                Cmd.Forward=1.;A.Yaw=AngleTo(Where-A.P);
            }
            Time+=Dt;Real+=Dt;Walk(0,Cmd);
        }
        for(int I=0;I<16&&A.P.Z>Where.Z+.29;++I){Time+=Dt;Real+=Dt;Walk(0,FInput{});}
        return V::Dist2D(A.P,Where)<GoalDistance+.19&&FMath::Abs(A.P.Z-Where.Z)<.39;
    };
    int Flights=0;
    const auto& Pod=Buildings[Parts[Apex.Radar].Structure];
    const auto Slots=Pod.Parts;
    int Hall=-1;
    for(const auto& Path:Stairs)
    {
        if(Path.Landings.IsEmpty())continue;
        int Index=Parts[Path.Landings[0].Part].Structure;
        if(!Buildings.IsValidIndex(Index))continue;
        bool Tower=Buildings[Index].Name==TEXT("apex");
        if(!Tower&&Buildings[Index].Name!=TEXT("forecast"))continue;
        ++Flights;
        if(!Tower)Hall=Index;
        const auto& Route=Path.Landings;
        auto StartP=Route[0].P;
        Pose(StartP,Route[1].P);
        bool Clear0=true;
        for(int I=1;I<Route.Num()&&Clear0;++I)Clear0=Go(Route[I].P);
        Expect(Clear0,Tower?TEXT("tower from ground to observation deck"):TEXT("chart room from entry"));
        for(int I=Route.Num()-2;I>=0&&Clear0;--I)Clear0=Go(Route[I].P);
        Expect(Clear0,Tower?TEXT("tower descent"):TEXT("archives descent"));
        if(Tower||Flights==2)
        {
            Pose(StartP,Route[1].P);
            bool Reached=Go(Route.Last().P,true);
            Expect(Reached,Tower?TEXT("bot climbs four flights"):TEXT("bot reaches forecast chart table"));
            if(Reached)Expect(Go(StartP,true),Tower?TEXT("bot descends tower"):TEXT("bot descends hall"));
        }
    }
    Expect(Flights==3,TEXT("tower and two independent staircases"));
    Pose(At(V(-3.39,.07,18.65)),Apex.Panel);
    A.Pitch=-10.;Phase=0;TargetRadius=789.;PlanNextEye();
    FindPrompt();
    Expect(ForecastPanel(A)&&Prompt==TEXT("DOWNLOAD FORECAST"),TEXT("weather console accessible"));
    ReadForecast(0);
    Expect(A.ForecastFor==1&&!ForecastPanel(A),TEXT("bind once per phase"));
    bool Valid=true;
    for(int I=0;I<5;++I)
    {
        V Future=Apex.Projected;
        double Size=Apex.NextRadius;
        Time=ZoneEnd+Dt;Zone();
        Valid&=V::Distance(Target,Future)<.01&&FMath::Abs(Size-TargetRadius)<.01;
    }
    Expect(Valid,TEXT("all projected eyes match actual closures"));
    if(Hall>=0)
    {
        auto Structure=Buildings[Hall].Parts;
        HitPart(Structure[2],1002.,Buildings[Hall].P+Z(1.3));
        Expect(!Parts[Structure[2]].Active&&Parts[Structure[3]].Active&&Parts[Structure[1]].Active,TEXT("one wing remains"));
    }
    HitPart(Slots[2],1431.,Base+Z(7.23));
    Expect(Parts[Slots[1]].Active&&!Parts[Slots[4]].Active&&!Parts[Slots[5]].Active&&!Parts[Slots[10]].Active,TEXT("loss of the upper station and radar"));
    for(auto& L:Items)
        if(L.Active&&L.Type==ELoot::Case&&V::DistSquared2D(L.P,Base)<144.&&L.P.Z>Base.Z+7.)Valid=false;
    Expect(Valid,TEXT("no unsupported cases"));
}
}
