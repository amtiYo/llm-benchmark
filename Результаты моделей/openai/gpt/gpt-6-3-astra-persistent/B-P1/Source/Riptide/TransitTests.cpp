#include "TideWorld.h"

namespace Tide
{
void FMatch::TestTransit(int& Passed,int& Failed)
{
    auto& A=Player();
    auto Expect=[&](bool Ok,const TCHAR* Caption)
    {
        if(Ok){++Passed;return;}
        ++Failed;
        UE_LOG(LogTemp,Display,TEXT("CHECK FAILED %d SKYLINE %s / pilot %s  H %.2f"),Seed,Caption,*A.P.ToString(),Height(A.P));
    };
    Expect(!Cables.IsEmpty(),TEXT("route surveyed"));
    constexpr double StepSize=1./60.;
    Dt=StepSize;
    for(int I=0;I<Cables.Num();++I)
    {
        auto& Line=Cables[I];
        bool Active=Line.Working&&Parts.IsValidIndex(Line.Part[0])&&Parts.IsValidIndex(Line.Part[1]);
        Expect(Active,TEXT("two live platforms"));
        if(!Active)continue;
        V F=Line.Axis;
        double MaxGap=-1.,At=0.,Low=1000.;
        V NearSpot;
        for(int J=0;J<2;++J)
        {
            for(double D=11.2;D<Line.Length-11.2;D+=1.46)
            {
                V GroundCheck=Line.Cable(D,J)-Z(7.2);
                double Gap=GroundCheck.Z-FMath::Max(0.,Floor(GroundCheck,408.,2.15));
                if(Gap<Low){Low=Gap;NearSpot=GroundCheck;}
                if(!J&&Gap>MaxGap){MaxGap=Gap;At=D;}
            }
        }
        if(Low<.49)UE_LOG(LogTemp,Display,TEXT("CHECK cable seed=%d gap %.3f point %s from %s to %s"),Seed,Low,*NearSpot.ToString(),*Line.Pier[0].ToString(),*Line.Pier[1].ToString());
        Expect(Low>.49,TEXT("underfloor clearance"));
        for(int End=0;End<2;++End)
        {
            V In=End?-F:F;
            A=FPilot{};A.State=EState::Ground;A.Yaw=AngleTo(In);
            A.P=Line.Pier[End]-In*11.41;
            FInput Input0;Input0.Forward=1.;
            for(int J=0;J<310;++J)
            {
                Time+=StepSize;Walk(0,Input0);
                if(V::Dist2D(A.P,Line.Landing(End))<.61)break;
            }
            bool OK=V::Distance(A.P,Line.Landing(End))<.75;
            if(!OK)UE_LOG(LogTemp,Display,TEXT("CHECK SKYLINE steps seed %d end %d local %s"),Seed,End,*Local(A.P-Line.Pier[End],In).ToString());
            Expect(OK,TEXT("walk the terminal steps"));
        }
        Line.Offset=0.;
        {
            double Keep=TargetRadius;V Saved=Target;
            Target=Flat(Line.Pier[1]);TargetRadius=329.;Time=.24;Line.Advance(Time);
            A=FPilot{};A.State=EState::Ground;A.Yaw=AngleTo(F);
            A.Goal=Line.Pier[1];A.P=Line.Pier[0]-F*11.72;A.WantStop=I*2;
            A.Think=Time+16.;A.Gear[0]={0,1,18};
            for(int J=0;J<364&&A.Tram<0;++J)
            {
                Dt=StepSize;Time+=StepSize;Line.Advance(Time);
                auto Input0=Bot(0);
                A.Yaw=R::NormalizeAxis(A.Yaw+Input0.MouseX);
                A.Pitch+=Input0.MouseY;
                if(Input0.Action)BoardTransit(0,A.WantStop);
                if(A.Tram<0)Walk(0,Input0);
            }
            Expect(A.Tram>=0,TEXT("bot walks up and boards"));
            if(A.Tram>=0)LeaveTransit(0,false);
            TargetRadius=Keep;Target=Saved;
        }
        Time=Line.Dwell+Line.Duration*.5; Line.Advance(Time);
        A=FPilot{};A.State=EState::Ground;A.P=Line.Landing(1);A.Yaw=AngleTo(-F);
        A.Gear[0]={0,1,18};A.Gear[1]={1,1,4};
        FindPrompt();Expect(NextStop==I*2+1,TEXT("terminal prompt"));
        BoardTransit(0,I*2+1);Expect(A.WaitStop==I*2+1&&A.Tram<0,TEXT("wait for a moving cabin"));
        BoardTransit(0,I*2+1);Expect(A.WaitStop<0,TEXT("cancel request"));
        BoardTransit(0,I*2+1);
        for(int J=0;J<1680&&A.Tram<0;++J)
        {
            Time+=StepSize;UpdateTransit();
        }
        Expect(A.Tram==I*2&&A.WaitStop==-1,TEXT("boarding on door opening"));
        if(A.Tram>=0)
        {
            FInput Switch;Switch.Swap=1;
            TravelTransit(0,Switch);
            Expect(A.Slot==1,TEXT("access gear in transit"));
            for(int J=0;J<1900&&A.Tram>=0;++J)
            {
                Time+=StepSize;UpdateTransit();
                TravelTransit(0,{});
            }
            Expect(A.Tram<0&&V::Distance(A.P,Line.Landing(0))<.24&&Line.Car[0].Passenger<0,TEXT("complete trip"));
        }
        Time=2.;Line.Advance(Time);A.P=Line.Landing(0);BoardTransit(0,I*2);
        // Select the time of greatest clearance independent of acceleration.
        double Lo=Line.Dwell,Hi=Lo+Line.Duration;
        for(int J=0;J<19;++J)
        {
            Time=(Lo+Hi)*.5;Line.Advance(Time);
            if(Line.Car[0].Distance<At)Lo=Time;else Hi=Time;
        }
        if(A.Tram>=0)
        {
            FInput Jump;Jump.Jump=true;TravelTransit(0,Jump);
            Expect(A.Tram<0,TEXT("leap clear of a moving cabin"));
            if(MaxGap>11.)Expect(A.State==EState::Chute&&A.Chute==1.,TEXT("midair canopy redeploy"));
        }
        Time=2.;Line.Advance(Time);A=FPilot{};A.P=Line.Landing(0);A.State=EState::Ground;
        BoardTransit(0,I*2);Time=(Lo+Hi)*.5;Line.Advance(Time);
        if(A.Tram>=0)TravelTransit(0,{});
        HitPart(Line.Part[1],1600.,Line.Pier[1]);UpdateTransit();
        Expect(!Line.Working&&Line.Car[0].Passenger<0&&A.Tram<0,TEXT("destroyed terminal releases passengers"));
    }
}
}
