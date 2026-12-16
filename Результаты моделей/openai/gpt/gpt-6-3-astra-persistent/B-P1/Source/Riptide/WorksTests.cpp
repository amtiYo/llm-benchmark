#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::TestWorks(int& Passed,int& Failed)
{
    const FSite* Site=Sites.FindByPredicate([](const FSite& S){return S.Type==7;});
    if(!Site||!Prefabs.Contains(TEXT("stack")))return;
    auto& A=Player();
    V Base=Site->Pos,F=Site->Axis;
    auto At=[&](double X,double Y,double Deck=.0){return Base+Rot(V(X,Y,Deck),F);};
    auto Verify=[&](bool OK,const TCHAR* Label)
    {
        if(OK){++Passed;return;}
        ++Failed;UE_LOG(LogTemp,Display,TEXT("CHECK FAILED %d %s / pilot %s"),Seed,Label,*Local(A.P-Base,F).ToString());
    };
    Verify(SpringPart>=0&&WheelPart>=0&&Vents.Num()==5,TEXT("geothermal plant installed"));
    if(SpringPart<0)return;
    const auto* Route=Stairs.FindByPredicate([](const FStaircase& S){return S.X==34.;});
    Verify(Route&&Route->Landings.Num()==24,TEXT("service routes"));
    if(!Route)return;
    auto Reset=[&](V Pos)
    {
        A=FPilot{};A.State=EState::Ground;A.P=Pos;A.Yaw=Site->Direction+90.;
        Time+=.11;Dt=1./60.;
    };
    auto Go=[&](V Pos)
    {
        FInput DirInput;DirInput.Forward=1.;
        for(int I=0;I<258&&V::Dist2D(A.P,Pos)>.092;++I)
        {
            A.Yaw=AngleTo(Pos-A.P);Time+=Dt;Walk(0,DirInput);
        }
        for(int I=0;I<11&&A.P.Z>Pos.Z+.26;++I){Time+=Dt;Walk(0,FInput{});}
        return V::Dist2D(A.P,Pos)<.32&&FMath::Abs(A.P.Z-Pos.Z)<.33;
    };
    Reset(Route->Landings[1].P);
    A.Standing=true;
    V Next;
    Verify(!ViaStairs(A,At(50.,-50.,-25.),Next),TEXT("downhill route ignores ground floor stairs"));
    for(const auto& Path:Stairs)if(Path.X==34.)
    {
        Reset(Path.Landings[0].P);
        bool ClearPath=true;
        for(int J=1;J<Path.Landings.Num()&&ClearPath;++J)
            ClearPath=Go(Path.Landings[J].P);
        Verify(ClearPath,TEXT("turbine, service bridge and stack apron continuous"));
        for(int J=Path.Landings.Num()-2;J>=0&&ClearPath;--J)
            ClearPath=Go(Path.Landings[J].P);
        Verify(ClearPath,TEXT("return along the service bridge and stair"));
    }
    Reset(At(-15.,8.9));
    Verify(Go(SpringPoint),TEXT("intake to vent"));
    FindPrompt();Verify(Prompt==TEXT("RIDE THE UPDRAFT"),TEXT("launch prompt"));
    FInput Use;Use.Action=true;
    Verify(!RideSpring(A,FInput{},0),TEXT("crossing the vent is safe"));
    Verify(RideSpring(A,Use,0),TEXT("launch from Works"));
    FInput Up;Up.Jump=true;Up.Forward=1.;
    for(int I=0;I<58;++I){Time+=Dt;Glide(0,Up);}
    Verify(A.State==EState::Dive&&A.P.Z-SpringPoint.Z>49.&&
        V::Dist2D(SpringPoint,A.P)<2.9,TEXT("cannot open a canopy in the shaft"));
    for(int I=0;I<25;++I){Time+=Dt;Glide(0,Up);}
    Verify(A.State==EState::Chute&&A.P.Z-SpringPoint.Z>57.,TEXT("open canopy above the lip"));
    Reset(SpringPoint+F*2.68);
    Verify(RideSpring(A,Use,0),TEXT("launch near outside edge"));
    Up.Jump=false;
    for(int I=0;I<201;++I){Time+=Dt;Glide(0,Up);}
    Verify(A.P.Z-SpringPoint.Z>108.&&V::Dist2D(A.P,SpringPoint)>31.,TEXT("updraft altitude and steering"));
    int32 Apron=Route->Landings.Last().Part,Conduit=Route->Landings[10].Part;
    int32 Stack=Buildings[Parts[Apron].Structure].Parts[0];
    Shatter(Apron,SpringPoint+Z(8.57));
    Verify(!Parts[Conduit].Active&&Parts[SpringPart].Active,TEXT("apron removes the bridge"));
    Shatter(Stack,SpringPoint+F*11.);
    Reset(At(-15.,8.9));
    Verify(Go(SpringPoint)&&RideSpring(A,Use,0),TEXT("intake survives the stack"));
    Shatter(SpringPart,SpringPoint);
    Reset(SpringPoint);
    Verify(!RideSpring(A,Use,0),TEXT("broken updraft unavailable"));
}
}
