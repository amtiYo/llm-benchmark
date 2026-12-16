#include "TideMode.h"
#include "TideWorld.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "Camera/CameraTypes.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "HAL/IConsoleManager.h"
#include "UnrealClient.h"

ATideMode::ATideMode()
{
    DefaultPawnClass=ATidePawn::StaticClass();
    HUDClass=ATideHUD::StaticClass();
}
ATidePawn::ATidePawn()
{
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Origin"));
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PrePhysics;
}
void ATidePawn::BeginPlay()
{
    Super::BeginPlay();
    if(GetWorld()->IsGameWorld() && !Game)
    {
        Game=new Tide::FMatch(this);
        Game->Init();
    }
}
void ATidePawn::Tick(float Seconds)
{
    Super::Tick(Seconds);
    if(Game) Game->Tick(Seconds);
}
void ATidePawn::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Game) {Game->Destroy();delete Game;Game=nullptr;}
    Super::EndPlay(Reason);
}
void ATidePawn::CalcCamera(float DeltaTime,FMinimalViewInfo& Out)
{
    if(!Game){Super::CalcCamera(DeltaTime,Out);return;}
    auto& L=Game->Look;
    Out.Location=L.P*100.;
    Out.Rotation=L.Angles;
    Out.FOV=L.Fov;
    Out.DesiredFOV=L.Fov;
    Out.AspectRatio=L.Aspect;
    Out.bConstrainAspectRatio=false;
    Out.ProjectionMode=ECameraProjectionMode::Perspective;
    Out.PostProcessBlendWeight=1;
    auto& P=Out.PostProcessSettings;
    P.bOverride_AutoExposureMethod=true;
    P.AutoExposureMethod=AEM_Manual;
    P.bOverride_AutoExposureApplyPhysicalCameraExposure=true;
    P.AutoExposureApplyPhysicalCameraExposure=false;
    P.bOverride_AutoExposureBias=true;
    P.AutoExposureBias=0;
    P.bOverride_VignetteIntensity=true;
    P.VignetteIntensity=.255f+L.Hurt*.23f;
    P.bOverride_BloomIntensity=true;
    P.BloomIntensity=.37f+L.Bloom;
    P.bOverride_ColorSaturation=true;
    P.ColorSaturation=FVector4(1.,1.,1.,1.08);
    P.bOverride_ColorContrast=true;
    P.ColorContrast=FVector4(1.,1.,1.,1.025);
    P.bOverride_AmbientOcclusionIntensity=true;
    P.AmbientOcclusionIntensity=.89;
    P.bOverride_AmbientOcclusionRadius=true;
    P.AmbientOcclusionRadius=82;
    P.bOverride_MotionBlurAmount=true;
    P.MotionBlurAmount=0;
    P.bOverride_SceneColorTint=true;
    const double Immersion=Tide::Step(.055,-.23,L.P.Z);
    const double Deep=Tide::Step(1.,17.,-L.P.Z);
    P.SceneColorTint=FMath::Lerp(FLinearColor(1.f,.998f,.976f),FLinearColor(.51-.27*Deep,.97-.21*Deep,1.11),float(Immersion));
    P.VignetteIntensity+=float(Immersion*.132);
    P.BloomIntensity+=float(Immersion*.16);
    if(Game->Photo.Open)
    {
        const auto& Photo=Game->Photo;
        P.AutoExposureBias=Photo.Exposure;
        P.VignetteIntensity=.23;
        if(Photo.Filter==1)
        {
            P.SceneColorTint*=FLinearColor(.83,.988,1.14);
            P.ColorSaturation=FVector4(1.,1.,1.,1.15);
            P.ColorContrast=FVector4(1.,1.,1.,1.058);
        }
        else if(Photo.Filter==2)
        {
            P.SceneColorTint*=FLinearColor(1.3,1.009,.714);
            P.ColorSaturation=FVector4(1.,1.,1.,.89);
            P.ColorContrast=FVector4(1.,1.,1.,1.035);
            P.BloomIntensity=.67;
        }
        else if(Photo.Filter==3)
        {
            P.ColorSaturation=FVector4(1.,1.,1.,.0);
            P.ColorContrast=FVector4(1.,1.,1.,1.142);
            P.VignetteIntensity=.46;
        }
        else if(Photo.Filter==4)
        {
            P.ColorSaturation=FVector4(1.,1.,1.,1.06);
            P.ColorContrast=FVector4(.99,.97,1.08,1.02);
            P.bOverride_ColorGainShadows=P.bOverride_ColorGainHighlights=true;
            P.ColorGainShadows=FVector4(.893,1.035,1.21,.84);
            P.ColorGainHighlights=FVector4(1.23,.99,.885,1.1);
        }
        if(Photo.Focused)
        {
            P.bOverride_DepthOfFieldFocalDistance=true;
            P.bOverride_DepthOfFieldSensorWidth=true;
            P.bOverride_DepthOfFieldFstop=true;
            P.bOverride_DepthOfFieldMinFstop=true;
            P.DepthOfFieldSensorWidth=41.f;
            P.DepthOfFieldFocalDistance=Photo.Distance*100.;
            P.DepthOfFieldMinFstop=1.1f;
            P.DepthOfFieldFstop=1.48f;
        }
    }
}
void ATideHUD::DrawHUD()
{
    Super::DrawHUD();
    if(!Canvas||!PlayerOwner)return;
    auto* P=Cast<ATidePawn>(PlayerOwner->GetPawn());
    if(P&&P->Game&&!P->Game->UI.NoHUD) P->Game->Draw(this);
}

namespace Tide
{
void FMatch::Init()
{
    PC=Owner->GetWorld()->GetFirstPlayerController();
    UE_LOG(LogTemp,Display,TEXT("TIDE origin %s"),*Owner->GetActorTransform().ToString());
    Owner->SetActorTransform(T::Identity,false,nullptr,ETeleportType::TeleportPhysics);
    if(PC)
    {
        PC->bShowMouseCursor=false;
        PC->SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
        PC->SetViewTarget(Owner);
    }
    const TCHAR* Args=FCommandLine::Get();
    FParse::Value(Args,TEXT("TideCheck="),Test);
    FParse::Value(Args,TEXT("TideSeed="),Seed);
    SkipDraw=FParse::Param(Args,TEXT("TideSim"));
    Automated=FParse::Param(Args,TEXT("TideBot"))||SkipDraw;
    Start=FPlatformTime::Seconds();
    LoadSettings();
    if(!Test.IsEmpty())
    {
        FParse::Value(Args,TEXT("TideScale="),Options.Scale);
        FParse::Value(Args,TEXT("TideDetail="),Options.Detail);
        Options.Scale=FMath::Clamp(Options.Scale,55.,100.);
        Options.Detail=FMath::Clamp(Options.Detail,0,2);
    }
    if(!SkipDraw)AudioInit();
    NewRound(Seed);
}
void FMatch::NewRound(int32 InSeed)
{
    Seed=InSeed?InSeed:int32(FPlatformTime::Cycles()&0x7fffffffu);
    RNG.Initialize(Seed);
    SimRNG.Initialize(Seed^0x7a41195);
    VisualRNG.Initialize(Seed^0x5ecea15);
    UI={}; Look={}; Photo={}; Spout={};
    Time=0; Intro=0; Ended=false; Armed=false; Winner=-1; Alive=0; Frame=0;
    Focus=0;NextItem=NextRide=NextStop=-1;Phase=0; Finish=-1;
    Center=OldCenter=Target=Final=V::ZeroVector;Radius=1250.;OldRadius=Radius;TargetRadius=Radius;
    Grid.Reset();Relief.Reset();Sites.Reset();Roads.Reset();Bridges.Reset();Wires.Reset();Ladders.Reset();Stairs.Reset();Rookeries.Reset();Peaks.Reset();Buildings.Reset();Fixtures.Reset();Parts.Reset();Falls.Reset();
    Loose.Reset();if(!SkipDraw)Loose.SetNum(Buckets*Buckets);
    Boxes.Reset();Spatial.Reset();Spatial.SetNum(Buckets*Buckets);Rotors.Reset();Gangways.Reset();TowerCap=WindMount=-1;
    Agents.Reset();Rides.Reset();Items.Reset();Events.Reset();FX.Reset();Orbs.Reset();
    Toast={};Feed={};Prompt.Reset();SubPrompt.Reset();
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE  /  new crossing  %d"),Seed);
    double Began=FPlatformTime::Seconds();
    Generate();
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE island %.3fs  /  %d regions"),FPlatformTime::Seconds()-Began,Sites.Num());
    const double Azimuth=-36.+Hash(Seed+8401)*298.;
    double Season=Hash(Seed+97163);
    Scene.Weather=Season<.25?1:Season<.46?2:0;
    FParse::Value(FCommandLine::Get(),TEXT("TideWeather="),Scene.Weather);
    Scene.Weather=FMath::Clamp(Scene.Weather,0,2);
    double Elevation=Hash(Seed+3907);
    Elevation=Scene.Weather==1?13.+Elevation*6.:Scene.Weather==2?44.+Elevation*10.:29.+Elevation*13.;
    Scene.SunDirection=R(Elevation,Azimuth,0.).Vector();
    if(!SkipDraw) CreateScene();
    ReadTowns();
    Discs.Reset();Vents.Reset();SpringPart=WheelPart=-1;SpringPoint=V::ZeroVector;
    Debris.Reset();
    if(!ReadScars())UE_LOG(LogTemp,Error,TEXT("RIPTIDE missing vehicle destruction manifest"));
    BuildCrossings();
    BuildTowns();
    Offshore(false);
    SunGate();
    Offshore(true);
    Resort();
    PlanTransit();
    SpawnRay();
    GroundCover();
    Inlets();
    LaunchHelios();
    BuildDriveGraph();
    if(!SkipDraw)SeedBirds();
    Begin();
    if(!SkipDraw)
    {
        View(.016);
        PrepareShades();StreamTiles(true); SeaMesh(); Horizon(); MakeMap();
        SubmitWorld();
        Render();
    }
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE ready %.3fs | %d pilots | %d rides | %d buildings | %d items | %d collision volumes"),
       FPlatformTime::Seconds()-Began,Agents.Num(),Rides.Num(),Buildings.Num(),Items.Num(),Boxes.Num());
}
void FMatch::Destroy()
{
    AudioStop();
}
void FMatch::Tick(double Seconds)
{
    Frame++;
    Delta=(Test==TEXT("input")||Test==TEXT("launch"))?1./60.:FMath::Clamp(Seconds,.0001,.075);
    Smoothed=Damp(Smoothed,Delta,3.,Delta);
    if(!Photo.Open)Real+=Delta;
    if(Restart)
    {
        Restart=false;
        ClearScene();
        NewRound(0);
        return;
    }
    if(!PC) PC=Owner->GetWorld()->GetFirstPlayerController();
    int32 W=0,H=0;
    if(PC) PC->GetViewportSize(W,H);
    if(W>0&&H>0) Look.Aspect=double(W)/H;
    if(!Test.IsEmpty()||SkipDraw) Diagnose();
    if(SkipDraw)return;
    FInput Cmd;
    bool Live=Test.IsEmpty()||Test==TEXT("play")||Test==TEXT("perf")||Test==TEXT("input")||Test==TEXT("soak")||Test==TEXT("launch")||Test==TEXT("photo");
    bool WasPhoto=Photo.Open;
    if(Live)Cmd=Input();
    if(Photo.Open||WasPhoto)
    {
        StreamTiles();Render();AudioTick();return;
    }
    if(!UI.Paused||!Live)
    {
        if(Live)
        {
            if(Automated)Cmd=Bot(0);
            int32 Steps=FMath::Clamp(FMath::CeilToInt(Delta*60.),1,5);
            for(int32 i=0;i<Steps;++i)
            {
                StepGame(Delta/Steps,Cmd);
                Cmd.Jump=Cmd.Action=Cmd.Fired=Cmd.Reload=Cmd.Heal=Cmd.Ability=Cmd.Ping=Cmd.View=Cmd.Inspect=false;
                Cmd.Swap=-1;Cmd.MouseX=Cmd.MouseY=0;
            }
            View(Delta);
        }
        StreamTiles();
        Render();
    }
    AudioTick();
}
}
