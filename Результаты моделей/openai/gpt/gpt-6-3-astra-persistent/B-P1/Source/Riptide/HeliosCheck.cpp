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
void FMatch::CheckHelios(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("bow"),TEXT("beam"),TEXT("air"),TEXT("stern"),TEXT("waterline"),
        TEXT("jetwash"),TEXT("swim"),TEXT("ramp"),TEXT("runway"),TEXT("deck"),
        TEXT("hangar"),TEXT("bay"),TEXT("steps"),TEXT("bridge"),TEXT("bowdeck"),
        TEXT("radar"),TEXT("waterway"),TEXT("track"),TEXT("chart"),TEXT("glider"),
        TEXT("takeoff"),TEXT("hover"),TEXT("launch"),TEXT("foam")};
    const int I=TestIndex;
    auto& H=Helios;
    if(I>=UE_ARRAY_COUNT(Captions)||!H.Valid()){FPlatformMisc::RequestExit(false);return;}
    if(!Checks)
    {
        if(I==0)
        {
            Time=H.Start+23.;Intro=Real=Time;AdvanceHelios();
            for(auto& Person:Agents)Person.State=EState::Out;
        }
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();Armed=true;
        Plane=V(-4000.,0.,0.);Dt=1./60.;
        auto& A=Player();
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        auto Camera=[&](V At,V Aim,double Lens)
        {
            At=H.World(At);Aim=H.World(Aim);
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Lens;
        };
        auto Person=[&](V Point,V Face,double Pitch,bool Gun=true)
        {
            A.State=EState::Ground;A.P=H.World(Point);A.Standing=true;
            A.Yaw=R::NormalizeAxis(H.Bearing+AngleTo(Face));A.Wet=Point.Z<-.65;
            A.Join=Time-2.91;A.Eye=A.Wet?1.07:1.6;A.Shield=70.;A.Pitch=Pitch;
            if(Gun){A.Gear[0]={2,1,7};A.Energy=36;}
            UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
            Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevYaw=A.Yaw;Look.PrevPitch=A.Pitch;
            FindPrompt();View(.33);
        };
        if(I==0)Camera(V(89.,-56.,17.4),V(3.,.0,7.),72.);
        if(I==1)Camera(V(-8.,89.,6.6),V(.0,.0,8.2),68.);
        if(I==2)Camera(V(-132.,-53.,121.),V(-25.,.0,2.),61.);
        if(I==3)Camera(V(-77.,16.,12.),V(-26.,.0,7.3),83.);
        if(I==4)Camera(V(71.,-19.,.8),V(45.,-8.,3.4),82.);
        if(I==5)Camera(V(-63.,-21.,1.62),V(-44.,-12.,1.05),73.);
        if(I==6)Person(V(-49.12,-19.86,-.76),V(.0,1.,.0),5.,false);
        if(I==7)Person(V(-43.39,-17.25,1.52),V(1.,.0,.0),13.,false);
        if(I==8)Camera(V(-52.,-11.,8.5),V(-31.,-4.1,7.2),76.);
        if(I==9)Person(V(-22.8,1.1,5.6),V(1.,-.12,.0),.0);
        if(I==10)Camera(V(-12.2,-1.,7.1),V(4.5,.4,7.3),83.);
        if(I==11)Camera(V(2.6,-7.2,6.83),V(2.6,2.,7.21),91.);
        if(I==12)Person(V(23.,11.12,6.14),V(-1.,.0,.0),15.);
        if(I==13)Person(V(7.43,.34,11.36),V(1.,.19,.0),-7.);
        if(I==14)Camera(V(46.,2.,7.12),V(-17.,-3.,11.4),79.);
        if(I==15)Camera(V(-19.,-23.,28.),V(.0,.0,17.),69.);
        if(I==16)Camera(V(-36.,.58,1.68),V(19.,.0,1.21),85.);
        if(I==17||I==18)
        {
            Person(V(-38.6,1.56,5.6),V(-1.,.04,.0),-6.,false);
            UI.Map=I==18;
            UI.MapX=H.At.Y/SeaExtent;UI.MapY=-H.At.X/SeaExtent;
        }
        if(I==19)
        {
            A.P=H.World(V(-57.,37.,49.));A.State=EState::Chute;A.Yaw=H.Bearing-36.;
            A.Pitch=-34.;A.Chute=1.;A.Join=Time-6.7;A.Velocity=Dir(A.Yaw)*15.-Z(8.);
            UI.NoHUD=false;View(.33);
        }
        if(I>=20&&I<=22)
        {
            const bool Jet=I==20;
            int Id=Jet?H.Kite:H.Ray;
            auto& Unit=Rides[Id];
            if(I==22)
            {
                A.Vehicle=Id;A.State=EState::Ground;A.Yaw=Unit.Yaw;UI.FirstDrive=false;
            }
            else
            {
                Person(H.OnBoard(Unit.P)+V(.0,Jet?2.16:-2.27,.0),V(.0,Jet?-1.:1.,.0),-13.,false);
                Board(0,Id);Toast={};Prompt.Reset();UI.FirstDrive=!Jet;
            }
            UI.NoHUD=false;A.Pitch=Jet?-19.:-11.;
            int Ticks=Jet?81:I==21?41:73;
            for(int J=0;J<Ticks;++J)
            {
                Time+=Dt;Real=Time;AdvanceHelios();
                FInput Cmd;Cmd.Forward=1.;Cmd.Rise=Jet?1.:.0;
                Drive(0,Cmd);MoveRide(Id);View(Dt);UpdateFX();UpdateWater(false);
            }
            if(Jet)Exit(0);
        }
        if(I==23)Camera(V(-104.,-37.,85.),V(-48.,.0,1.),71.);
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
