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
void FMatch::CheckGestures(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("reach"),TEXT("pickup"),TEXT("low"),TEXT("slide"),TEXT("ladder"),
        TEXT("rungs"),TEXT("deck"),TEXT("surge"),TEXT("breaker"),TEXT("prism"),
        TEXT("vortex"),TEXT("turn"),TEXT("ease"),TEXT("interrupt")};
    const int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    const auto& Site=Sites[0];
    auto& A=Player();
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        A=FPilot{};A.State=EState::Ground;A.Standing=true;
        UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        A.P=Site.Pos+Side(Site.Axis)*2.59;A.Yaw=AngleTo(Site.Axis)+16.5;
        A.Pitch=-6.;A.Gear[0]={0,1,25};A.Gear[1]={3,2,4};A.Shield=56.;A.Kills=2;Alive=22;
        Dt=1./60.;
        if(I==0||I==1)
        {
            A.InteractAt=Time-(I==0?.219:.32);
            A.Pitch=I==0?-35.:-17.;
            A.ReachItem=A.P+Dir(A.Yaw+(I==0?-9.:22.))*1.81+Z(.41);
            if(I==0)A.Gear[0]={};
            else A.SwapTimer=.05;
        }
        else if(I<4)
        {
            A.Velocity=Dir(A.Yaw)*10.;A.Slide=I==2?.59:.32;A.Eye=.81;A.Pitch=I==2?-51.:-4.;
        }
        else if(I<7&&!Ladders.IsEmpty())
        {
            const auto& Ladder=Ladders[0];
            A.P=Ladder.Water;A.Eye=1.07;A.Yaw=AngleTo(Ladder.Deck-Ladder.Water);A.Pitch=I==4?16.:I==6?-42.:-6.;
            int Count=I==4?10:I==5?28:44;
            FInput Cmd;Cmd.Action=true;
            for(int J=0;J<Count;++J){Time+=Dt;Walk(0,Cmd);Cmd.Action=false;}
        }
        else
        {
            int Type=I<=10?I-7:0;
            A.Gear[0]={Type,2,Type==0?25:Type==1?7:4};
            A.InspectStart=Time-2.45*(I==11?.23:I==12?.84:.478);
            if(I==13){A.InspectCancel=Time-.076;A.Wish.X=1.;}
        }
        Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevPitch=A.Pitch;Look.PrevYaw=A.Yaw;
        View(.34);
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
