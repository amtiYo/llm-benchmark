#pragma once
#include "TideWorld.h"
namespace Tide
{
inline void CheckAthletes(FMatch& M,const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("entry"),TEXT("race"),TEXT("black"),TEXT("cadet"),TEXT("mist"),TEXT("gold"),
        TEXT("green"),TEXT("bronze"),TEXT("polar"),TEXT("orange"),TEXT("kneel"),TEXT("sprint"),
        TEXT("slide"),TEXT("reload"),TEXT("vault"),TEXT("landing"),TEXT("mid"),TEXT("far"),
        TEXT("float"),TEXT("drop"),TEXT("vapor"),TEXT("surf")};
    const int I=M.TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    if(!M.Checks)
    {
        M.Photo.Free=true;M.UI.NoHUD=true;M.Look={};M.Plane=V(-4000.,0.,0.);
        M.Time=M.Real=M.Intro=17.;
        for(auto& Pilot:M.Agents){Pilot=FPilot{};Pilot.State=EState::Out;}
        const auto& Port=M.Sites[0];
        V P=Port.Pos+Port.Axis*3.,F=Port.Axis,D=Side(F);
        auto Unit=[&](int Id,V Point,double Angle,int Device,double Pace=.0,double Phase=.0)->FPilot&
        {
            auto& A=M.Agents[Id];
            A.P=Point;A.State=EState::Ground;A.Yaw=Port.Direction+Angle;
            A.Gear[0]={Device,1,7};A.Velocity=Dir(A.Yaw)*Pace;
            A.SuitStride=Phase;A.SuitReady=.9;
            A.Pitch=-3.;A.Eye=1.61;A.Standing=true;return A;
        };
        auto Eye=[&](V At,V Aim,double Lens)
        {
            M.Look.P=At;M.Look.Angles=(Aim-At).Rotation();M.Look.Fov=Lens;
        };
        if(I==0||I==1)
        {
            for(int J=1;J<=8;++J)
            {
                V Origin=P+D*((J-1)%4-1.5)*1.44+F*(J<=4?.0:2.1);
                auto& A=Unit(J,Origin,180.+FMath::Sin(3.21*J)*15.,J%5,I?8.45:.0,J*2.7+.82);
                if(I==0&&J<=4)A.Eye=1.04;
            }
            Eye(P-F*(I?4.71:5.98)+D*(I?2.36:.16)+Z(I?.69:1.55),P+Z(1.01),69.);
        }
        else if(I>=2&&I<=9)
        {
            Unit(I-1,P,146.+I*8.,(I-2)%5);
            Eye(P-F*1.52+D*.16+Z(1.51),P+Z(1.43),44.);
        }
        else if(I<=17)
        {
            auto& A=Unit(8,P,180.,I%5,0.,1.24);
            if(I==10)A.Eye=1.04;
            if(I==11||I>=16){A.Velocity=-F*8.6;A.SuitReady=.17;}
            if(I==12){A.Slide=.47;A.Eye=.95;A.Velocity=-F*11.1;}
            if(I==13){A.Load=.62;A.Recharge=1.44;}
            if(I==14){A.Standing=false;A.P+=Z(.88);A.Velocity=-F*6.+Z(3.5);A.AirTime=.31;}
            if(I==15){A.ImpactTime=M.Time-.08;A.LandingForce=.88;}
            if(I>=16)
            {
                // A long view over the runway uses the production distance LOD.
                for(const auto& S:M.Sites)if(S.Type==5)
                {
                    P=S.Pos;F=S.Axis;D=Side(F);A.P=P+F*53.;
                    A.Yaw=S.Direction+180.;A.Velocity=-F*7.9;
                }
                Eye(A.P-F*(I==16?56.:112.)+Z(2.24),A.P+Z(1.10),95.);
            }
            else Eye(P-F*1.41+D*2.27+Z(.96),A.P+Z(I==10||I==12?.58:.93),76.);
        }
        else
        {
            bool Land=I>=20;
            V At=Land?Flat(P)+F*92.-D*7.:P+Z(120.);
            if(Land)At-=Z(I==21?1.39:1.10);
            auto& A=Unit(1,At,180.,2,4.7,1.27);
            if(Land){A.Wet=true;A.Standing=false;A.Submerging=I==21;}
            else {A.State=I==18?EState::Chute:EState::Dive;A.Chute=I==18?1.:0.;}
            Eye(At-F*(I==18?7.2:3.3)+D*1.36+Z(I==18?2.2:Land?1.73:1.02),At+Z(I==18?3.5:Land?1.42:.93),72.);
        }
        M.TestAt=Stamp;
    }
#if WITH_EDITOR
    if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {M.TestAt=Stamp;return;}
#endif
    ++M.Checks;
    if(M.Checks<43||Stamp-M.TestAt<.56||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*M.Test,M.Seed,Captions[I]);
    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Root/Title),false,false);
    UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*M.Look.P.ToString());
    ++M.TestIndex;M.Checks=0;
}
}
