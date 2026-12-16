#include "TideWorld.h"
#include "UnrealClient.h"
#include "HAL/PlatformMisc.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif

namespace Tide
{
void FMatch::CheckWorks(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("station"),TEXT("stack"),TEXT("turbine"),TEXT("engine"),TEXT("stairs"),
        TEXT("apron"),TEXT("bridge"),TEXT("horizon"),TEXT("yard"),TEXT("inlet"),
        TEXT("vent"),TEXT("lift"),TEXT("shaft"),TEXT("lip"),TEXT("peak"),
        TEXT("canopy"),TEXT("crumble"),TEXT("fall"),TEXT("shell"),TEXT("active")};
    const int I=TestIndex;
    const auto* Site=Sites.FindByPredicate([](const FSite& S){return S.Type==7;});
    if(I>=UE_ARRAY_COUNT(Captions)||SpringPart<0||!Site){FPlatformMisc::RequestExit(false);return;}
    auto& A=Player();
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        V F=Site->Axis,S=Side(F),Base=Site->Pos;
        auto P=[&](double X,double Y,double Deck=.0){return Base+Rot(V(X,Y,Deck),F);};
        auto Eye=[&](V At,V Aim,double Fov)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto Advance=[&]()
        {
            Dt=1./60.;Time+=Dt;Real+=Dt;Intro+=Dt;
            UpdateDebris();UpdateFX();
        };
        if(I==0)Eye(P(-52.,-83.,56.),P(-4.,11.,14.),67.);
        if(I==1)Eye(P(-38.,-.76,1.76),P(-14.,26.,15.),92.);
        if(I==2)Eye(P(31.,-4.9,1.76),P(19.5,23.,5.94),76.);
        if(I==3)Eye(P(19.,17.9,1.77),WheelPose.GetLocation(),77.);
        if(I==4)Eye(P(12.96,15.87,1.91),P(12.96,29.,4.77),81.);
        if(I==5)Eye(P(-15.,11.91,10.22),P(-15.,29.,17.2),89.);
        if(I==6)Eye(P(7.21,25.,10.29),P(-15.,25.,11.89),83.);
        if(I==7)Eye(P(-27.94,25.,10.21),P(-40.,2.,9.2),77.);
        if(I==8)Eye(P(-9.,-.94,1.73),P(-22.,-24.,5.7),74.);
        if(I==9)Eye(P(-15.,6.15,1.76),SpringPoint+Z(1.94),71.);
        if((I>=10&&I<=15)||I==19)
        {
            A.State=EState::Ground;A.P=SpringPoint-S*2.35;A.Standing=true;
            A.Gear[0]={4,2,9};A.Shield=72.;A.Pitch=I==10?-14.:I==11?18.:I==12?75.:I==13?-46.:-71.;
            A.Yaw=Site->Direction+90.-(I>13?60.:.0);
            Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevYaw=A.Yaw;Look.PrevPitch=A.Pitch;
            UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
            FindPrompt();View(.31);
            if(I>10)
            {
                FInput Cmd;Cmd.Action=true;
                RideSpring(A,Cmd,0);
                Cmd.Action=false;Cmd.Forward=1.;
                int EndFrame=I==11?7:I==12?37:I==13?78:I==14?198:I==15?230:39;
                for(int J=0;J<EndFrame;++J)
                {
                    Advance();Cmd.Jump=I==15&&J==164;
                    Glide(0,Cmd);View(Dt);
                }
            }
        }
        if(I>=16&&I<=18)
        {
            const auto* Path=Stairs.FindByPredicate([](const FStaircase& R0){return R0.X==34.;});
            if(Path)
            {
                int Apron=Path->Landings.Last().Part;
                int Stack=Buildings[Parts[Apron].Structure].Parts[0];
                if(I==16)Shatter(Apron,SpringPoint-S*13.8+Z(8.57));
                if(I==17)Shatter(Stack,SpringPoint-S*13.8+Z(2.4));
            }
            int EndFrame=I==16?17:I==17?36:212;
            for(int J=0;J<EndFrame;++J)Advance();
            Eye(P(-43.,-20.,I==18?42.:13.),P(-10.,25.,I==18?4.:14.),76.);
        }
        TestAt=Stamp;
    }
#if WITH_EDITOR
    if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {TestAt=Stamp;return;}
#endif
    ++Checks;
    if(Checks<40||Stamp-TestAt<.49||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[I]);
    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Root/Title),false,false);
    UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*Look.P.ToString());
    ++TestIndex;Checks=0;
}
}
