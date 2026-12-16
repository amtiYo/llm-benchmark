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
void FMatch::CheckTransit(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("station"),TEXT("steps"),TEXT("ticket"),TEXT("board"),TEXT("depart"),
        TEXT("valley"),TEXT("cabin"),TEXT("through"),TEXT("controls"),TEXT("leap"),
        TEXT("glider"),TEXT("arrival"),TEXT("map"),TEXT("damage")};
    int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)||Cables.IsEmpty())
    {
        if(Cables.IsEmpty())UE_LOG(LogTemp,Error,TEXT("CHECK FAILED / no tram routes"));
        FPlatformMisc::RequestExit(false);return;
    }
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=2.;Intro=3.;
        auto& A=Player();A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        auto& Line=Cables[0];
        for(auto& Car:Line.Car)Car.Passenger=-1;
        Line.Offset=0.;
        auto Camera=[&](V At,V Aim,double Fov)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto PilotCamera=[&](double Yaw,double Pitch)
        {
            A.Yaw=Yaw;A.Pitch=Pitch;A.Gear[0]={0,1,25};A.Shield=56.;A.Kills=2;Alive=21;
            Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevPitch=A.Pitch;Look.PrevYaw=A.Yaw;
            UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
            View(.32);FindPrompt();
        };
        V F=Line.Axis,Side0=Side(F),P=Line.Pier[0];
        double Mid=Line.Dwell+Line.Duration*.5;
        auto LocalP=[&](double X,double Y,double H0){return P+Rot(V(X,Y,H0),F);};
        Time=I==2?Mid:I==4?Line.Dwell+1.6:I>=5&&I<=10?Mid-.15:I==11?Mid+Line.Duration*.5+1.:2.;
        Line.Advance(Time);
        V CarP=Line.Car[0].Body.GetTranslation();
        if(I==0)Camera(LocalP(-20.,-17.,8.77),LocalP(0,0,5.94),58.);
        if(I==1)Camera(LocalP(-12.2,0.,1.61),LocalP(0.,0.,5.24),90.);
        if(I==2||I==3||I==11||I==12)
        {
            int End=I==11?1:0;
            A.State=EState::Ground;A.P=Line.Landing(End);
            PilotCamera(AngleTo(F)+(I==11?-125.:78.),-4.1);
            if(I==12)
            {
                UI.Map=true;UI.MapX=Line.Pier[1].Y/SeaExtent;UI.MapY=-Line.Pier[1].X/SeaExtent;
            }
        }
        if(I==4)Camera(LocalP(12.,12.,6.15),CarP+Z(2.),75.);
        if(I==5)Camera(CarP+F*12.+Side0*16.+Z(4.27),CarP-Side0*3.+Z(1.38),61.);
        if(I>=6&&I<=10)
        {
            A.State=EState::Ground;A.P=CarP;A.Tram=0;A.Origin=0;A.Join=0.;
            Line.Car[0].Passenger=0;TravelTransit(0,{});
            if(I==9||I==10)
            {
                A.Yaw=AngleTo(Side0);A.Pitch=-10.;LeaveTransit(0,true);
                if(I==10)
                {
                    A.P+=Side0*5.+F*6.-Z(4.21);
                    A.Chute=1.;A.State=EState::Chute;
                }
            }
            PilotCamera(AngleTo(F)+(I==7?84.:I==9?95.:I==10?-112.:0.),I==8?21.:I==7?-16.:I==10?16.:-5.);
        }
        if(I==13)
        {
            Camera(LocalP(-20.,-17.,8.77),LocalP(0,0,4.12),58.);
            HitPart(Line.Part[0],1600.,P);UpdateTransit();
            for(int J=0;J<31;++J){Dt=1./60.;Time+=Dt;UpdateFX();}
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
