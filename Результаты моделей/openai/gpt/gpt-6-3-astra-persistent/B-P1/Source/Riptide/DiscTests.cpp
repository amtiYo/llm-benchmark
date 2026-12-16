#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::TestDiscs(int& Passed,int& Failed)
{
    auto Verify=[&](bool OK,const TCHAR* Label)
    {
        if(OK){++Passed;return;}
        ++Failed;UE_LOG(LogTemp,Display,TEXT("CHECK FAILED %d %s / time %.2f"),Seed,Label,Time);
    };
    V StartP=V(736.,-819.,242.),Axis=Dir(Seed%358);
    auto& A=Player();auto& OtherPilot=Agents[1];
    bool OldAuto=Automated;Automated=false;
    for(int I=1;I<Agents.Num();++I)Agents[I].State=EState::Out;
    auto Set=[&](bool Opponent=true)
    {
        Discs.Reset();
        A=FPilot{};A.State=EState::Ground;A.P=StartP;A.Gear[0]={4,0,9};
        OtherPilot=FPilot{};OtherPilot.State=Opponent?EState::Ground:EState::Out;
        OtherPilot.P=StartP+Axis*17.18;OtherPilot.Shield=100.;
        A.Yaw=AngleTo(Axis);A.Wish.X=1.;Look={};Look.P=A.Eyes();Look.Angles=Axis.Rotation();
        FInput Fire;Fire.Fire=true;ProcessGear(0,Fire);
        Verify(Discs.Num()==1&&A.Held().Charges==8,TEXT("LOOP launch"));
    };
    auto Run=[&](int Count,double Step)
    {
        for(int I=0;I<Count&&!Discs.IsEmpty();++I){Dt=Step;Time+=Dt;StepDiscs();}
    };
    Dt=1./60.;
    Alive=3;
    Set();Run(15,1./60.);
    Verify(A.Hits==1&&FMath::IsNearlyEqual(OtherPilot.Shield,53.),TEXT("outbound contact"));
    Run(90,1./60.);
    Verify(Discs.IsEmpty()&&A.Hits==2&&A.Held().Charges==9&&Time-A.ReturnAt<.07,TEXT("return pass and catch"));
    Set();Run(28,1./120.);
    OtherPilot.P+=Side(Axis)*2.1;A.P+=Side(Axis)*3.;
    Run(321,1./120.);
    Verify(A.Hits==2&&A.Held().Charges==9&&Discs.IsEmpty(),TEXT("steer return arc across moving pilot"));
    Set();Run(28,1./120.);
    OtherPilot.P-=Side(Axis)*2.1;A.P+=Side(Axis)*3.;
    Run(321,1./120.);
    Verify(A.Hits==1&&A.Held().Charges==9&&Discs.IsEmpty(),TEXT("sidestep return arc"));
    Set(false);Run(265,1./90.);
    Verify(A.Hits==0&&A.Held().Charges==8&&Discs.IsEmpty(),TEXT("empty catch has no refund"));
    Set();Run(26,1./60.);
    int Wall=Parts.AddDefaulted();
    Parts[Wall].Kind=EPart::Rock;Parts[Wall].HP=910.;
    AddShape({StartP+Axis*8.,V(.21,6.,7.),Axis,Wall},Wall);
    Run(170,1./60.);
    Verify(A.Held().Charges==8&&Discs.IsEmpty()&&Parts[Wall].HP<910.,TEXT("cover cancels a returning disc"));
    Set(false);Run(8,1./60.);
    Verify(!Discs.IsEmpty()&&Discs[0].Bounces==1&&(Discs[0].Velocity|Axis)<-92.,TEXT("solid surface reflection"));
    Parts[Wall].Active=false;
    Set();Run(22,1./60.);A.Gear[0]={1,1,1};Run(180,1./60.);
    Verify(A.Held().Charges==1&&A.ReturnAt<.0&&Discs.IsEmpty(),TEXT("swapping devices cancels refund"));
    Automated=OldAuto;Dt=1./60.;
}
}
