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
void FMatch::CheckApex(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("site"),TEXT("arrival"),TEXT("tower"),TEXT("approach"),TEXT("passage"),
        TEXT("stair"),TEXT("gallery"),TEXT("console"),TEXT("download"),TEXT("prediction"),
        TEXT("room"),TEXT("dish"),TEXT("forecast"),TEXT("desk"),TEXT("terrace"),
        TEXT("mast"),TEXT("cups"),TEXT("shed"),TEXT("lab"),TEXT("launch"),
        TEXT("strato"),TEXT("collapse"),TEXT("falling"),TEXT("rubble")};
    const int I=TestIndex;
    const auto* Site=Sites.FindByPredicate([](const FSite& S){return S.Type==3;});
    if(I>=UE_ARRAY_COUNT(Captions)||!Site||Apex.Radar<0){FPlatformMisc::RequestExit(false);return;}
    if(!Checks)
    {
        auto& A=Player();
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=true;Time=Real=Intro=31.;
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        V F=Site->Axis,D=Side(F),Base=Site->Pos;
        V Tower=Parts[Apex.Radar].Pos;
        auto Point=[&](V At){return Base+Rot(At,F);};
        auto P0=[&](V At){return Tower+Rot(At,D);};
        auto P1=[&](V At){return Point(V(5.5,-19.25,.0))+Rot(At,-D);};
        auto P2=[&](V At){return Point(V(-22.5,-18.75,.0))+Rot(At,-D);};
        auto Camera=[&](V At,V Aim,double Lens)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Lens;
        };
        auto Person=[&](V At,V To)
        {
            A.P=At;A.Yaw=AngleTo(To-At);A.Pitch=(To-At-Z(1.61)).Rotation().Pitch;
            A.State=EState::Ground;A.Shield=56.;A.Gear[0]={0,1,29};
            UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
            Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevYaw=A.Yaw;Look.PrevPitch=A.Pitch;
            FindPrompt();View(.33);
        };
        if(I==0)Camera(Point(V(-77.,-61.,72.)),Base+Z(8.),68.);
        if(I==1)Camera(Point(V(-57.,.0,12.)),Point(V(-6.,3.,7.)),82.);
        if(I==2||I>=21)
        {
            Camera(P0(V(-33.,31.,16.22)),Tower+Z(15.),68.);
            if(I>=21)
            {
                auto Slots=Buildings[Parts[Apex.Radar].Structure].Parts;
                if(I==21)HitPart(Slots[2],1499.,Tower+Z(8.7));
                Dt=1./60.;
                for(int StepId=0;StepId<(I==21?9:I==22?32:143);++StepId)
                {
                    Time+=Dt;Real+=Dt;
                    UpdateFX();
                }
            }
        }
        if(I==3)Person(P0(V(-16.41,.63,.0)),P0(V(.0,.0,8.52)));
        if(I==4)Camera(P0(V(-8.37,.11,1.76)),P0(V(4.,.23,1.9)),85.);
        if(I==5)Person(P0(V(-1.5,-6.18,1.93)),P0(V(6.18,-6.18,6.6)));
        if(I==6)Camera(P0(V(-9.83,-7.23,20.18)),P0(V(5.,-12.61,19.94)),78.);
        if(I>=7&&I<=9)
        {
            Person(P0(V(-3.39,.07,18.65)),Apex.Panel);
            if(I>=8)
            {
                FInput Cmd;Cmd.Action=true;
                Automated=false;
                StepGame(1./60.,Cmd);
                if(A.ForecastFor!=Phase+1)UE_LOG(LogTemp,Error,TEXT("CHECK FAILED / APEX forecast prompt %s"),*Prompt);
                FindPrompt();View(.31);
            }
            if(I==9){UI.Map=true;UI.MapX=A.P.Y/SeaExtent;UI.MapY=-A.P.X/SeaExtent;}
        }
        if(I==10)Camera(P0(V(4.23,3.8,20.41)),P0(V(-.44,.0,19.9)),82.);
        if(I==11)
        {
            V Aim=Tower+Z(34.);
            Camera(Aim-Dir(Apex.Yaw+Time*19.+33.)*28.+Z(4.),Aim,63.);
        }
        if(I==12)Camera(P1(V(-25.,11.74,7.4)),P1(V(1.,.0,5.8)),89.);
        if(I==13)Camera(P1(V(-5.,.04,1.78)),P1(V(3.,.14,2.1)),84.);
        if(I==14)Camera(P1(V(6.18,-10.7,6.45)),P1(V(1.4,-1.47,6.54)),84.);
        if(I==15)Camera(Point(V(13.,4.7,4.35)),Apex.Sensor-Z(6.1),73.);
        if(I==16)Camera(Apex.Sensor+F*3.1-D*1.6+Z(1.77),Apex.Sensor,53.);
        if(I>=17&&I<=20)
        {
            Time=Real=Apex.Ascent+(I<19?-1.35:I==19?2.16:11.37);
            Balloon();
            if(I==17)Camera(P2(V(-19.,-5.,6.4)),P2(V(2.,2.,5.6)),74.);
            if(I==18)Camera(P2(V(-4.37,-1.,2.11)),Apex.Pad+Z(3.),94.);
            if(I==19)Camera(P2(V(-13.,-11.,14.77)),Apex.Pad+Z(9.54),78.);
            if(I==20)
            {
                V P=Apex.Pad+Z(49.8)+(Spout.Scheduled?Spout.Axis:Dir(Apex.Yaw+55.))*20.68;
                Camera(P-D*19.+Z(10.),P-Z(3.21),54.);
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
