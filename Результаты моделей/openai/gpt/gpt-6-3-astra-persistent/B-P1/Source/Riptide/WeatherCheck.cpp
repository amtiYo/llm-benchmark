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

void FMatch::CheckWeather(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("whitecap"),TEXT("onset"),TEXT("funnel"),TEXT("storm"),TEXT("horizon"),
        TEXT("body"),TEXT("skirt"),TEXT("swirl"),TEXT("shadow"),TEXT("pier"),TEXT("shore"),
        TEXT("shelter"),TEXT("air"),TEXT("eye"),TEXT("crown"),TEXT("release")};
    static const TCHAR* Ride[]={
        TEXT("signal"),TEXT("map"),TEXT("swell"),TEXT("lift"),TEXT("spray"),
        TEXT("updraft"),TEXT("ride"),TEXT("break"),TEXT("canopy"),TEXT("coast"),
        TEXT("landfall"),TEXT("strip"),TEXT("street"),TEXT("wake"),TEXT("aftermath")};
    const int I=TestIndex;
    bool Riding=Test==TEXT("windride");
    int Total=Riding?int(UE_ARRAY_COUNT(Ride)):int(UE_ARRAY_COUNT(Captions));
    if(I>=Total||(Riding&&!Spout.Scheduled)){FPlatformMisc::RequestExit(false);return;}
    auto& A=Player();
    if(!Checks&&Riding)
    {
        auto& G=Spout;
        const auto& Site=Sites[G.Port];
        const V Tangent=Side(G.Axis);
        constexpr double StartAge=10.4;
        if(!I)
        {
            UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
            Armed=true;Time=G.Arrival-13.25;Intro=Real=Time;
            A=FPilot{};A.State=EState::Ground;
            A.P=G.Point(StartAge/G.Duration)+Tangent*26.-Z(.77);
            A.Wet=true;A.Eye=1.07;A.Yaw=AngleTo(-Tangent);A.Pitch=11.;
            A.Shield=37.;Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevYaw=A.Yaw;Look.PrevPitch=A.Pitch;
            for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        }
        UI.Map=I==1;
        double Hit=G.Duration*V::Dist2D(G.Origin,Site.Pos)/G.Run;
        double Age[]={-12.1,-11.,StartAge,StartAge+.17,StartAge+.84,
            StartAge+1.53,StartAge+2.42,StartAge+3.46,StartAge+4.41,StartAge+7.86,
            Hit-2.6,Hit-.65,Hit+2.31,Hit+8.1,G.Duration+7.};
        bool Jump=I==3||I==8;
        constexpr double TickStep=1./60.;
        int Steps=0;
        while(Time+TickStep*.5<G.Arrival+Age[I]&&Steps<5120)
        {
            if(I<10)
            {
                FInput Cmd;
                Cmd.Jump=Jump&&Steps==0;
                Cmd.Forward=I>=6?1.:.0;
                if(I>=3)
                {
                    A.Yaw+=R::NormalizeAxis(AngleTo(G.Axis)-A.Yaw)*.029;
                    A.Pitch=Damp(A.Pitch,I==3?11.:I==4?-8.:I==5?-54.:I==6?-19.:I==7?-47.:-26.,4.,TickStep);
                }
                StepGame(TickStep,Cmd);
                View(TickStep);
            }
            else
            {
                Time+=TickStep;Dt=TickStep;
                AdvanceGale();UpdateDebris();UpdateFX();
            }
            Real+=TickStep;
            ++Steps;
        }
        if(I==2&&!CanRideGale(A))UE_LOG(LogTemp,Error,TEXT("CHECK FAILED sea launch %s / %s"),*Prompt,*A.P.ToString());
        if(I==7&&(A.P.Z<105.||A.State!=EState::Dive))UE_LOG(LogTemp,Error,TEXT("CHECK FAILED wind height"));
        if(I==8&&A.State!=EState::Chute)UE_LOG(LogTemp,Error,TEXT("CHECK FAILED wind chute"));
        UI.NoHUD=I>=10||FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
        if(I>=10)
        {
            A.State=EState::Out;V Summit=Site.Pos+Z(6.);
            V Point=Summit+Tangent*76.-G.Axis*21.+Z(27.);
            if(I==11)Point=Summit-Tangent*54.+G.Axis*47.+Z(18.);
            if(I==12)Point=Site.Pos+Z(1.69)+G.Axis*25.;
            if(I>=13)Point=Summit-Tangent*81.+G.Axis*48.+Z(59.);
            Look.P=A.P=Point;Look.Angles=(Summit-Point).Rotation();Look.Fov=I==12?75.:56.;
            if(I==14&&G.Broken<1)UE_LOG(LogTemp,Error,TEXT("CHECK FAILED funnel damage"));
        }
        UE_LOG(LogTemp,Display,TEXT("RIDE %s %.2f / %.1f / %d broken / %s"),Ride[I],Time-G.Arrival,A.P.Z,G.Broken,*Prompt);
        TestAt=Stamp;
    }
    else if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=82.;Intro=82.;Real=82.;
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        const auto& Site=Sites[0];
        V F=Site.Axis,D=Side(F);
        V At=Flat(Site.Pos)+F*(Site.Size+105.)-D*31.;
        auto Camera=[&](V Eye,V Aim,double Lens)
        {
            A.P=Eye;Look.P=Eye;Look.Angles=(Aim-Eye).Rotation();Look.Fov=Lens;
        };
        auto& G=Spout;
        G.Active=G.Scheduled=true;G.At=At;G.Shear=-F*43.+D*16.;G.Strength=1.;
        G.Axis=-F;G.Clock=27.22;G.Flash=.0;G.Haze=.33;
        if(I<=3)
        {
            G.Strength=I==0?.23:I==1?.56:1.;
            G.Clock=I==3?27.69:19.32+I*3.35;
            G.Flash=I==3?.76:.0;
            Camera(At+D*484.+Z(93.),At+Z(184.),77.);
        }
        if(I==4)Camera(At-F*831.+D*136.+Z(254.),At+Z(165.),54.);
        if(I==5)Camera(At+D*126.+Z(81.),At+Z(74.),73.);
        if(I==6)Camera(At+F*96.+Z(6.),At+Z(11.),68.);
        if(I==7)Camera(At+D*44.+Z(11.),At+Z(26.),81.);
        if(I==8)Camera(At+D*81.+Z(.22),At+Z(11.),82.);
        if(I==9)Camera(Site.Pos+F*(Site.Size+15.)+Z(1.67),At+Z(24.),83.);
        if(I==10)Camera(Site.Pos+F*(Site.Size-12.)+D*27.+Z(6.7),At+Z(38.),88.);
        if(I==11)Camera(Site.Pos+Z(1.69),At+Z(21.),76.);
        if(I==12)Camera(At+D*188.+F*47.+Z(289.),At+Z(96.),80.);
        if(I==13)Camera(At-D*14.+Z(1.62),At+Z(4.1),94.);
        if(I==14)Camera(At+F*284.+Z(213.),At+G.Shear+Z(329.),80.);
        if(I==15){G.Strength=.31;G.Clock=47.;Camera(At-D*286.+Z(21.),At+Z(149.),78.);}
        TestAt=Stamp;
    }
#if WITH_EDITOR
    if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {TestAt=Stamp;return;}
#endif
    ++Checks;
    if(Checks<40||Stamp-TestAt<.49||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Riding?Ride[I]:Captions[I]);
    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Root/Title),false,false);
    UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*Look.P.ToString());
    ++TestIndex;Checks=0;
}
}

