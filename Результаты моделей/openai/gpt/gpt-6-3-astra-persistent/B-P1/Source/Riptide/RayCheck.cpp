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
void FMatch::CheckRay(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("bow"),TEXT("stern"),TEXT("side"),TEXT("board"),TEXT("driver"),TEXT("console"),
        TEXT("throttle"),TEXT("helm"),TEXT("chase"),TEXT("air"),TEXT("hop"),TEXT("splash"),
        TEXT("turn"),TEXT("lift"),TEXT("wake"),TEXT("salute"),TEXT("blast"),TEXT("flood"),
        TEXT("sink"),TEXT("sand"),TEXT("map")};
    const int I=TestIndex;
    static FVehicle Launch;
    static int Id=-1;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    if(!Checks)
    {
        if(I==0)
        {
            double Best=-1.e6;
            for(int J=0;J<Rides.Num();++J)
            {
                auto& U=Rides[J];
                if(U.Kind!=EVehicle::Ray)continue;
                double Grade=0.;
                for(int N=1;N<=13;++N)
                {
                    V P=U.P+Dir(U.Yaw)*double(7*N);
                    if(Height(P)>1.2)break;
                    TArray<int32> Near;
                    Collect(P,3.,Near);
                    if(!Near.IsEmpty())break;
                    Grade+=1.;
                }
                if(U.P.Z>.12)Grade+=.51;
                if(Grade>Best){Id=J;Best=Grade;}
            }
            if(Id<0){UE_LOG(LogTemp,Error,TEXT("CHECK FAILED / no Ray"));FPlatformMisc::RequestExit(false);return;}
            Launch=Rides[Id];
        }
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();Debris.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        auto& A=Player();
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        auto& U=Rides[Id];U=Launch;
        V F=Dir(U.Yaw),S=Side(F);
        auto Eye=[&](V At,V Aim,double Fov)
        {
            At.Z=FMath::Max(At.Z,Height(At)+.24);
            Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto Pose=[&](double X,double Y,double Up,V Offset,double Fov)
        {
            V D=Dir(U.Yaw),Cross=Side(D);
            Eye(U.P+X*D+Y*Cross+Z(Up),U.P+Rot(Offset,D),Fov);
        };
        Dt=1./60.;
        if(I<3||I==20)
        {
            if(I==0)Pose(6.71,4.14,2.01,Z(1.11),62.);
            if(I==1)Pose(-5.71,-3.69,1.67,Z(1.08),69.);
            if(I==2)Pose(-.584,8.75,3.8,Z(.95),56.);
            if(I==20)
            {
                A.State=EState::Ground;A.P=Ground(U.P-S*4.44);
                UI.NoHUD=false;UI.Map=true;A.Yaw=U.Yaw+90.;Armed=true;View(.31);
            }
        }
        else
        {
            if(I==19)
            {
                auto* Field=Sites.FindByPredicate([](const FSite& C0){return C0.Type==5;});
                if(Field)U.P=Field->Pos;
                U.Pitch=U.Roll=.0;
            }
            A.P=U.P-S*3.47;A.Yaw=U.Yaw+90.;A.State=EState::Ground;
            A.P.Z=FMath::Max(.0,Height(A.P));A.Shield=100.;
            A.Gear[0]={0,2,30};A.Pitch=-10.;
            UI.FirstDrive=I!=8;
            bool Interface=I==3||I==4||I==6||I==8||I==10||I==12;
            UI.NoHUD=!Interface||FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
            if(I==3)
            {
                FindPrompt();View(.33);
            }
            else
            {
                Board(0,Id);
                if(A.Vehicle!=Id)UE_LOG(LogTemp,Error,TEXT("CHECK FAILED / Ray pilot failed to board"));
                Toast={};A.Pitch=I==5?-29.:I==6?-17.:I==8?-11.:-12.;
                View(.33);
                int Run=I<=5||I==19?0:I==6?43:I==7?56:I==8?91:I==9?95:I==10?102:I==11?138:I==12?122:I==13?71:I==14?135:107;
                for(int J=0;J<Run;++J)
                {
                    FInput Cmd;Cmd.Forward=1.;Cmd.Run=J<50||J>98;
                    Cmd.Jump=(I==9||I==10||I==11||I==13)&&J==61;
                    Cmd.Right=(I==6||I==7)?(J>23?.72:.0):(I==12||I==15)?(J>58?-.55:.0):.0;
                    Time+=Dt;Real+=Dt;A.Cool=FMath::Max(.0,A.Cool-Dt);
                    Drive(0,Cmd);MoveRide(Id);View(Dt);UpdateFX();UpdateWater(false);
                }
                if(I==7)Pose(2.89,-3.6,2.4,V(.0,.0,1.34),61.);
                if(I==9)Pose(-5.14,9.78,.6,Z(.47),63.);
                if(I==11)Pose(-7.74,-4.21,1.66,Z(1.03),68.);
                if(I==13)Pose(-4.67,1.83,1.44,V(-1.,0.,1.24),71.);
                if(I==14)Pose(-6.19,-3.37,2.13,Z(.72),78.);
                if(I==15)Pose(4.62,-1.69,1.91,Z(1.47),61.);
                if(I>=16&&I<=19)
                {
                    HitVehicle(Id,-1,997.,U.P);
                    A.State=EState::Out;
                    int Length=I==16?16:I==17?133:I==18?437:198;
                    for(int J=0;J<Length;++J){Time+=Dt;Real+=Dt;UpdateDebris();UpdateFX();}
                    V W=Debris.IsEmpty()?U.P:Debris[0].P;
                    Eye(W-F*6.28-S*6.27+Z(3.21),W+Z(.96),67.);
                }
                UE_LOG(LogTemp,Display,TEXT("RAY view %s z %.2f speed %.1f boost %.2f airborne %.2f drift %.2f"),
                    Captions[I],U.P.Z,U.Speed,U.Boost,U.Airborne,U.Drift);
            }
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
