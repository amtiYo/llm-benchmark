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
void FMatch::CheckCrew(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("check"),TEXT("ready"),TEXT("lift"),TEXT("stand"),TEXT("line"),TEXT("run"),
        TEXT("leap"),TEXT("air"),TEXT("next"),TEXT("hall"),TEXT("lane"),TEXT("stream"),TEXT("jump")};
    int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    auto FindSeat=[&](int N)->const FPilot&
    {
        for(auto& Pilot:Agents)if(Pilot.CabinSeat==N)return Pilot;
        return Player();
    };
    const double Early=FindSeat(0).JumpAt, Mid=FindSeat(4).JumpAt, Late=FindSeat(9).JumpAt;
    const double At[]={0., Early-1., Early-.72,Early-.39, Early-.12, Early+.064,
        Early+.179,Early+.311,Mid-.4,Late-1.11,Late-.73,Late+.04,Late+.25};
    const double Facing[]={-89.,-107.,-107.,-119.,-156.,-170.,180.,180.,162.,0.,-33.,180.,180.};
    if(!Checks)
    {
        UI.NoHUD=true;Focus=0;Armed=true;UI.WaitingForInput=false;
        for(int J=0;J<1800&&Time<At[I]-1./120.;++J)
        {
            FInput Cmd;
            Cmd.Jump=I==12&&Time+1./60.>=Late+.05&&Player().State==EState::Flight;
            StepGame(1./60.,Cmd);
        }
        auto& A=Player();
        A.Yaw=R::NormalizeAxis(PlaneYaw+Facing[I]);A.Pitch=I==9?-6.:I<4?-18.:-23.;
        Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevPitch=A.Pitch;Look.PrevYaw=A.Yaw;
        Real=At[I]+.81;
        View(.32);
        TestAt=Stamp;
    }
#if WITH_EDITOR
    if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {TestAt=Stamp;return;}
#endif
    Real=At[I]+.81;
    ++Checks;
    if(Checks<40||Stamp-TestAt<.49||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Captions[I]);
    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Root/Title),false,false);
    UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*Look.P.ToString());
    ++TestIndex;Checks=0;
}
}
