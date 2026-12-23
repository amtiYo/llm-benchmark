#include "BreakwaterGame.h"
#include "Raid.h"
#include "Engine/Canvas.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Kismet/GameplayStatics.h"
#include "UnrealClient.h"
#include "Components/SkyLightComponent.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#include "AssetCompilingManager.h"
#endif

ABreakwaterGame::ABreakwaterGame()
{
    DefaultPawnClass=AOperatorPawn::StaticClass();
    HUDClass=AFieldDisplay::StaticClass();
}

AOperatorPawn::AOperatorPawn()
{
    PrimaryActorTick.bCanEverTick=true;
    RootComponent=CreateDefaultSubobject<USceneComponent>(TEXT("Origin"));
    Eyes=CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    Eyes->SetupAttachment(RootComponent);
    Eyes->bUsePawnControlRotation=false;
    Eyes->bConstrainAspectRatio=false;
    Eyes->SetEnableFirstPersonFieldOfView(true);
    Eyes->SetEnableFirstPersonScale(true);
    Eyes->SetFirstPersonScale(.39f);
    Eyes->SetFirstPersonFieldOfView(77.f);
    Eyes->SetFieldOfView(90.f);
    SetCanBeDamaged(false);
}
void AOperatorPawn::BeginPlay()
{
    Super::BeginPlay();
    SetActorLocationAndRotation(FVector::ZeroVector,FRotator::ZeroRotator);
    Game=MakeShared<FRaid>(this);
    Game->Begin();
}
void AOperatorPawn::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Game) Game->End();
    Game.Reset();
    Super::EndPlay(Reason);
}
void AOperatorPawn::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if(Game) Game->Step(DeltaSeconds);
}

void AFieldDisplay::DrawHUD()
{
    Super::DrawHUD();
    AOperatorPawn* Player=PlayerOwner ? Cast<AOperatorPawn>(PlayerOwner->GetPawn()) : nullptr;
    if(Player && Player->Game && Canvas) Player->Game->Draw(Canvas);
}

void FRaid::Begin()
{
    PC=UGameplayStatics::GetPlayerController(Pawn,0);
    if(PC)
    {
        PC->bShowMouseCursor=false;
        FInputModeGameOnly Mode;
        Mode.SetConsumeCaptureMouseDown(false);
        PC->SetInputMode(Mode);
    }
    Seed=static_cast<int32>(FPlatformTime::Cycles()&0x7FFFFFFF);
    FParse::Value(FCommandLine::Get(),TEXT("BWSeed="),Seed);
    Testing=FParse::Value(FCommandLine::Get(),TEXT("BWTest="),Test);
    FParse::Value(FCommandLine::Get(),TEXT("BWFrame="),ShotFrame);
    CaptureDir=FPaths::ProjectDir()/TEXT("QA");
    if(Testing)
    {
        FParse::Value(FCommandLine::Get(),TEXT("BWQA="),CaptureDir);
        IFileManager::Get().MakeDirectory(*CaptureDir,true);
        Profiling=FParse::Param(FCommandLine::Get(),TEXT("BWProfile"));
        if(Profiling) Samples.Reserve(7100);
        FParse::Value(FCommandLine::Get(),TEXT("BWTrials="),Trials);
        Seed=(uint32(Seed)+uint32(Trial)*810914213u)&0x7fffffffu;
    }
    if(Test==TEXT("Roads"))
    {
        HighwayCheck();
        FPlatformMisc::RequestExit(false);
        return;
    }
    RefreshSettings();
    Dice.Initialize(Seed);
    Survey=Testing && (Test==TEXT("Midnight") || Test==TEXT("Hotel") || Test==TEXT("Alto") || Test==TEXT("Market") || Test==TEXT("Alba") || Test==TEXT("Canopy") || Test==TEXT("Survey") || Test==TEXT("Paving") || Test==TEXT("Signs") || Test==TEXT("Iris") || Test==TEXT("Hold") || Test==TEXT("Civic") || Test==TEXT("Bases") || Test==TEXT("Sites") || Test==TEXT("Relief"));
    int32 WeatherIndex=Testing?((Test==TEXT("Midnight") || Test==TEXT("Tern"))?4:0):Dice.RandRange(0,8);
    if(WeatherIndex>4) WeatherIndex=0;
    FParse::Value(FCommandLine::Get(),TEXT("BWSky="),WeatherIndex);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Begin seed %d case %s"),Seed,*Test);
    MakeWeather(WeatherIndex,Testing?154.f:Dice.FRandRange(-178.f,178.f));
    const double T=FPlatformTime::Seconds();
    Island.Generate(Seed);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Generated in %.3f seconds"),FPlatformTime::Seconds()-T);
    Field.Build(*this);
    Island.Draw(*this,{0,0,41000});
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Ground and sea in %.3f seconds"),FPlatformTime::Seconds()-T);
    for(const auto& S:Island.Sites)
        UE_LOG(LogTemp,Display,TEXT("Breakwater | %s %s %.1f"),*S.Name,*S.Center.ToCompactString(),S.Heading);
    if(!Survey) InitRound();
    MakeTransport();
    if(!Survey) { Preload(); Instruments(); }
    if(!League && Test!=TEXT("Route")) FX.Start(*this);
    ShowHands(0);
    ShowHands(-1);
#if WITH_EDITOR
    FAssetCompilingManager::Get().FinishAllCompilation();
    if(GShaderCompilingManager) GShaderCompilingManager->FinishAllCompilation();
    FlushRenderingCommands();
    Sky.Fill->RecaptureSky();
#endif

    if(!Survey && !League && Test!=TEXT("Route")) Sound.Begin(*this);
    Eye=Ship.Pose.TransformPosition(Ship.CabinPos);
    if(!Survey) Look=Player().Facing;
    View->SetWorldLocationAndRotation(Eye,Look);
}
void FRaid::End() { Sound.End(); if(Profiling) SaveMetrics(); }

void FRaid::Step(float Delta)
{
    if(!PC || Test==TEXT("Roads")) return;
    const double Start=Profiling?FPlatformTime::Seconds():0;
    if(Survey) Preview(Delta);
    else Play(Delta);
    const double Played=Profiling?FPlatformTime::Seconds():0;
    Island.Detail(Eye);
    Field.StreamCover(Eye);
    Field.Animate(Eye,Time);
    Field.Flush();
    if(!League)
    {
        WeatherStep();
        AdaptEyes(Delta);
    }
    View->SetWorldLocationAndRotation(Eye,Look);
    const double Streamed=Profiling?FPlatformTime::Seconds():0;
    FX.Tick();
    const double LastFX=Profiling?FPlatformTime::Seconds():0;
    Sound.Update(Delta);
    if(Profiling) CaptureFrame(Start,Played,Streamed,LastFX,Delta);
    if(Testing) Checkpoint(Delta);
}

void FRaid::Preview(float Delta)
{
    Frame=FMath::Min(Delta,.05f);
    Time+=Frame;
    float Dx,Dy;
    PC->GetInputMouseDelta(Dx,Dy);
    Look.Yaw+=Dx*.105f;
    Look.Pitch=FMath::Clamp(Look.Pitch+Dy*.105f,-87.f,87.f);
    FVector2D Axis(float(PC->IsInputKeyDown(EKeys::W))-float(PC->IsInputKeyDown(EKeys::S)),
        float(PC->IsInputKeyDown(EKeys::D))-float(PC->IsInputKeyDown(EKeys::A)));
    Ship.CabinPos+=FRotator(0,Look.Yaw,0).RotateVector(FVector(Axis.X,Axis.Y,0))*Frame*320;
    Ship.CabinPos.X=FMath::Clamp(Ship.CabinPos.X,-710.,580.);
    Ship.CabinPos.Y=FMath::Clamp(Ship.CabinPos.Y,-103.,103.);
    Eye=Ship.Pose.TransformPosition(Ship.CabinPos);
    if(Testing && Test==TEXT("Midnight")) NightCheck();
    if(Testing && (Test==TEXT("Alba") || Test==TEXT("Market") || Test==TEXT("Hotel") || Test==TEXT("Alto"))) VisitPort();
    if(Testing && Test==TEXT("Canopy"))
    {
        const auto& Site=Island.Sites[9];
        int K=FMath::Clamp(TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90,0,6);
        Eye=Site.At(-11950+70,321,264);
        if(K==0) Look=FRotator(0,Site.Heading,0);
        else if(K<4) Look=FRotator(16.74,Site.Heading+40.75,0);
        else Look=FRotator(10.21,Site.Heading+27.05,0);
        const float Zoom[]={91,33,14,7,33,14,7};
        View->SetFieldOfView(Zoom[K]);
        ShowHands(-1);
        if(TestFrame==0)
        {
            for(const auto& Group:Field.Groups)
            {
                if(!Group.Name.StartsWith(TEXT("Grove"))) continue;
                for(auto& Tree:Group.Instances)
                {
                    auto P=Tree.GetTranslation();
                    auto D=Look.UnrotateVector(P-Eye);
                    if(D.X<50 || D.X>64000) continue;
                    float ScreenX=720+707.f*D.Y/D.X;
                    float ScreenY=405-707.f*D.Z/D.X;
                    if(ScreenX>989 && ScreenX<1490 && ScreenY<333)
                        UE_LOG(LogTemp,Display,TEXT("Breakwater | Trunk %s u %.1f v %.1f range %.1f base agl %.1f at %s"),
                            *Group.Name,ScreenX,ScreenY,D.X*.01f,P.Z-Island.Ground(P),*Tree.ToString());
                }
            }
        }
    }
    if(Testing && Test==TEXT("Iris"))
    {
        auto& S=Island.Sites[4];
        int32 Shot=FMath::Clamp(TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90,0,13);
        const FVector Station[]={
            {5130,1240,3010},{2238,420,163},{1610,-650,163},{1015,31,168},{65,-56,167},{-396,626,174},
            {-156,-1003,170},{-641,528,168},{240,1306,597},{463,-1340,597},{-693,-1284,601},{-801,744,593},{853,-279,601},{3067,-2841,1510}};
        const FVector Target[]={
            {50,0,180},{0,0,292},{705,-903,285},{122,2,158},{245,528,186},{-658,1162,165},
            {-353,-1294,162},{211,345,233},{-687,1080,569},{435,-16,540},{-522,354,516},{-592,1342,563},{2110,-2033,275},{0,0,230}};
        auto W=[&](FVector Q){return S.At(-1420+Q.Y,2350-Q.X,8+Q.Z);};
        Eye=W(Station[Shot]);
        Look=(W(Target[Shot])-Eye).Rotation();
        Hands.Time=Time;
        ShowHands(Shot==0 || Shot==13?-1:0);
    }
    if(Testing && Test==TEXT("Signs"))
    {
        int32 Shot=FMath::Clamp(TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90,0,9);
        const int IDs[]={0,1,2,4,6,7,9,10,12,17};
        for(const auto& Group:Field.Groups)
        {
            if(Group.Name!=FString::Printf(TEXT("Sign%d"),IDs[Shot]) || Group.Instances.Num()==0) continue;
            const auto Sign=Group.Instances[0];
            Eye=Island.Snap(Sign.TransformPosition({-927,-318,0}),164);
            Look=(Sign.TransformPosition({0,0,184})-Eye).Rotation();
            break;
        }
        Hands.Time=Time;
        ShowHands(0);
    }
    if(Testing && Test==TEXT("Paving"))
    {
        int32 Shot=FMath::Clamp(TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90,0,15);
        const int IDs[]={10,11,12,13,14,15,16,17,18,19,20,21,23,9,6,9};
        auto& Path=Island.Roads[FMath::Min(IDs[Shot],Island.Roads.Num()-1)].Path;
        int32 Mark=FMath::Clamp(int32(.42f*Path.Num()),1,Path.Num()-1);
        if(Shot==0 || Shot==3 || Shot==6 || Shot==14) Mark=1;
        if(Shot==7 || Shot==10 || Shot==12 || Shot==13 || Shot==15) Mark=Path.Num()-2;
        if(Shot==12 || Shot==15) Mark=1;
        const auto Point=Path[Mark];
        FVector RoadVector=(Path[FMath::Min(Mark+1,Path.Num()-1)]-Path[Mark-1]).GetSafeNormal2D();
        if(Shot==10 || Shot==13) RoadVector=-RoadVector;
        const bool Elevated=Shot==1 || Shot==6 || Shot==7 || Shot==9 || Shot==12 || Shot==15;
        if(Elevated)
        {
            Eye=Point+FVector(0,0,6270)-RoadVector*7210+BW::Right(RoadVector)*1535;
            Eye.Z=FMath::Max(Eye.Z,Island.Ground(Eye)+4400.);
            Look=(Point-Eye).Rotation();
        }
        else
        {
            Eye=Island.Snap(Point+BW::Right(RoadVector)*127,174);
            Look=(Island.Snap(Eye+RoadVector*1450,57)-Eye).Rotation();
        }
        Hands.Time=Time;
        ShowHands(Elevated?-1:0);
    }
    if(Testing && Test==TEXT("Survey"))
    {
        const auto& S=Island.Sites[0];
        const auto& T=Island.Sites[5];
        int32 Shot=TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90;
        Hands.Time=Time;
        Hands.Aim=Shot==4?1.f:0.f;
        ShowHands(Shot==3 || Shot==4 || Shot==2 ? 0:-1);
        View->SetFieldOfView(Shot==4?64.f:90.f);
        View->SetFirstPersonFieldOfView(Shot==4?64.f:77.f);
        if(Shot==1)
        {
            Eye=FVector(-75900,15000,52800);
            Look=FRotator(-31,-12,0);
        }
        else if(Shot==2)
        {
            Eye=S.At(19600,-21700,5470);
            Look=(S.Center-Eye).Rotation();
        }
        else if(Shot==3)
        {
            Eye=T.At(-3370,170,170);
            Look=FRotator(-6,T.Heading,0);
        }
        else if(Shot==4)
        {
            Eye=Island.Snap(FVector(-13111,40552,0),185);
            Eye.Z=FMath::Max(Eye.Z,127.);
            Look=FRotator(3,-135,0);
        }
        else if(Shot==5)
        {
            Eye=FVector(35000,-66000,22200);
            Look=FRotator(-15,153,0);
        }
        else if(Shot==6)
        {
            Eye=Island.Snap(FVector(-13111,40552,0),166);
            Look=FRotator(-16,110,0);
        }
        else if(Shot==7)
        {
            Eye=Island.Snap(S.At(650,-8523),164);
            Eye.Z=FMath::Max(Eye.Z,115.);
            Look=FRotator(-7,S.Heading-145,0);
        }
        else if(Shot>=8)
        {
            Eye=Island.Snap(FVector(27363,15906,0),175);
            Look=FRotator(-6,165,0);
        }
    }
    if(Testing && Test==TEXT("Sites"))
    {
        struct FPlace {EPort Port;FVector From,To;bool Armed=false;};
        static const FPlace Marks[]={
            {EPort::Arsenal,{14200,4053,7181},{3530,0,290}},
            {EPort::Arsenal,{8201,-4579,345},{8335,853,611},true},
            {EPort::Arsenal,{6334,-3584,392},{8139,-3475,560}},
            {EPort::Arsenal,{120,-66,164},{4241,1405,447},true},
            {EPort::Arsenal,{1936,2507,167},{4027,2254,1236}},
            {EPort::Refinery,{-5352,-6450,6711},{0,10,676}},
            {EPort::Refinery,{429,690,163},{-1428,2390,271},true},
            {EPort::Refinery,{-392,-795,167},{-2650,-2002,604}},
            {EPort::Lighthouse,{4954,-3876,1466},{450,-747,935}},
            {EPort::Lighthouse,{-373,-633,178},{1152,-1853,788},true},
            {EPort::Lighthouse,{838,-1588,2318},{2249,-2071,2308}},
            {EPort::Vineyard,{-7232,7081,5822},{435,89,241}},
            {EPort::Vineyard,{1044,247,162},{1593,2261,619},true},
            {EPort::Vineyard,{1660,1723,196},{1571,3011,170}},
            {EPort::Relay,{-3767,108,301},{803,82,921}},
            {EPort::Citadel,{-5197,-3586,4552},{191,63,179}},
            {EPort::Citadel,{-3931,-87,165},{-810,1019,183},true},
            {EPort::Quarry,{4336,-913,679},{-1933,-946,123}},
            {EPort::Marina,{6281,1226,-176},{4942,421,120}},
            {EPort::Marina,{6567,-6369,1858},{3462,0,224}}};
        const int32 Shot=TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90;
        const auto& Mark=Marks[FMath::Clamp(Shot,0,19)];
        for(const auto& Site:Island.Sites) if(Site.Type==Mark.Port)
        {
            Eye=Site.At(Mark.From.X,Mark.From.Y,Mark.From.Z);
            Look=(Site.At(Mark.To.X,Mark.To.Y,Mark.To.Z)-Eye).Rotation();
            break;
        }
        Hands.Time=Time;
        ShowHands(Mark.Armed?0:-1);
    }
    if(Testing && Test==TEXT("Relief"))
    {
        const int32 Shot=FMath::Clamp(TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90,0,7);
        struct FPlace { FVector From,To; bool Armed=false; };
        static const FPlace Marks[]={
            {{3553,2527,2050},{43,195,40}},
            {{2534,97,165},{663,111,203},true},
            {{873,12,164},{-867,16,134},true},
            {{-325,36,163},{818,-192,112},true},
            {{1357,971,162},{101,743,132},true},
            {{-1728,42,164},{525,0,118}},
            {{-504,-1467,172},{744,-763,176}},
            {{2022,253,176},{2080,-943,125}}};
        const auto& Mark=Marks[Shot];
        for(const auto& Site:Island.Sites) if(Site.Type==EPort::Hospital)
        {
            Eye=Site.At(Mark.From.X,Mark.From.Y,Mark.From.Z);
            Look=(Site.At(Mark.To.X,Mark.To.Y,Mark.To.Z)-Eye).Rotation();
            break;
        }
        Hands.Time=Time;
        ShowHands(Mark.Armed?0:-1);
    }
    if(Testing && Test==TEXT("Bases"))
    {
        const auto& Site=Island.Sites[9];
        int32 Shot=TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90;
        Shot=FMath::Clamp(Shot,0,9);
        const FVector Cameras[]={
            {-14200,-6000,11900},{-8881,600,166},{-11820,-1290,167},{-8130,-3080,171},
            {-6760,555,400},{2843,2355,164},{3112,3406,1124},{1300,-2080,166},
            {-15400,0,533},{11290,925,201}};
        const FVector Targets[]={
            {-442,0,0},{-10610,-2450,300},{-11800,-3063,320},{-6240,-3999,98},
            {-5110,3050,207},{3011,3330,610},{2880,574,761},{1280,-3011,201},
            {-9791,0,15},{8730,3140,345}};
        Eye=Site.At(Cameras[Shot].X,Cameras[Shot].Y,Cameras[Shot].Z);
        Look=(Site.At(Targets[Shot].X,Targets[Shot].Y,Targets[Shot].Z)-Eye).Rotation();
        Hands.Time=Time;
        ShowHands(Shot==1 || Shot==3 || Shot==6 || Shot==7?0:-1);
    }
    if(Testing && Test==TEXT("Civic"))
    {
        const auto& Site=Island.Sites[6];
        int32 Shot=TestFrame<ShotFrame?0:1+(TestFrame-ShotFrame)/90;
        Hands.Time=Time;
        ShowHands(Shot==1 || Shot==2 || Shot==6?0:-1);
        if(Shot==0)
        {
            Eye=Site.At(-6900,-6600,4400);
            Look=(Site.Center-Eye).Rotation();
        }
        else if(Shot==1 || Shot==2)
        {
            Eye=Site.At(Shot==1?-3557:1696,Shot==1?5:-175,165);
            Look=FRotator(-1.5,Site.Heading+(Shot==1?14:168),0);
        }
        else if(Shot==3)
        {
            Eye=Site.At(-5650,309,212);
            Look=FRotator(10,Site.Heading+88,0);
        }
        else if(Shot<=5)
        {
            const FStructure* House=nullptr;
            for(auto& B:Field.Buildings)
                if(FVector::Dist2D(B.Center,Site.Center)<7300 && B.Half.Z>351) { House=&B; break; }
            if(House)
            {
                FRotator Yaw(0,House->Yaw,0);
                Eye=House->Center+Yaw.RotateVector(FVector(Shot==4?124:-House->Half.X+158,-House->Half.Y+160,179-House->Half.Z));
                Look=FRotator(Shot==4?-9:9,House->Yaw+(Shot==4?107:90),0);
            }
        }
        else if(Shot==6)
        {
            Eye=Island.Sites[4].At(2160,116,166);
            Look=FRotator(1,Island.Sites[4].Heading+194,0);
        }
        else
        {
            Eye=Island.Sites[1].At(9900,-7205,1732);
            Look=(Island.Sites[1].Center-Eye).Rotation();
        }
    }
}



void FRaid::Checkpoint(float Delta)
{
    ++TestFrame;
    if(League) return;
    if(Test==TEXT("Route")) {if(TestFrame>3) FPlatformMisc::RequestExit(false);return;}
    if(Test==TEXT("Map") && TestFrame>=ShotFrame-2)
    {
        Panel=EPanel::Map;
        Mark(Island.Sites[4].Center);
    }
    if(Test==TEXT("Kits"))
    {
        bool Inventory=(TestFrame>=192 && TestFrame<=196) || (TestFrame>=561 && TestFrame<=566);
        Panel=Inventory?EPanel::Inventory:EPanel::Play;
        if(Inventory) UI.Row=TestFrame>240?2:3;
    }
    if(Test==TEXT("Panels"))
    {
        int32 Index=FMath::Max(0,(TestFrame-ShotFrame+27)/90);
        if(Index==0) Panel=EPanel::Pause;
        if(Index==1) Panel=EPanel::Settings;
        if(Index==2) Panel=EPanel::Guide;
        if(Index==3) Panel=EPanel::Inventory;
        if(Index==4)
        {
            Panel=EPanel::Map;
            UI.Zoom=2.16f;
            UI.MapCenter=FVector2D(Player().Feet.Y,-Player().Feet.X);
            UI.Constrain();
        }
        if(Index>4)
        {
            Panel=EPanel::Play;
            auto& S=Player();
            if(Index==7 && !S.Dead) Kill(S,1,EDeath::Round,0);
            if(Index==8)
            {
                Outcome=EEnding::Win;
                S.Dead=false;
                Champion=0;
                Living=1;
                S.KillCount=FMath::Min(12,Troops.Num()-1);
                S.DamageGiven=117*S.KillCount;
                S.Headshots=S.KillCount/2;
                S.Place=1;
                EndTime=Time-3;
            }
        }
    }
    if(TestFrame%40==0)
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Frame %d dt %.2f cam %s"),TestFrame,Delta*1000,*Eye.ToCompactString());
    if(Test==TEXT("Breach"))
    {
        const int Frames[]={68,69,92,95,96,98,101,167,174,181,196,221,297,344,360,382,404,420,453,486,509,565,634,725,804};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>847 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Pins"))
    {
        const int Frames[]={76,85,96,109,125,141,148,151,154,192,223,285,308,316,322,379,398,439,454,491,514};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>531 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Monsoon"))
    {
        const int Frames[]={50,91,117,131,150,164,188,216,239,250,265,270,271,272,274,277,284,303,319,333,355,369,377,388,418,429,430,432,439,454,480,501,532,544,568,593,624,664,702,744,784,816,858};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>884 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Wing"))
    {
        const int Frames[]={68,86,121,174,218,292,331,356,389,433,467,494,530,571,614,647,676,695,726,751,813,859,941,992,1013,1115};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("BWLanding")))
        {
            if(TestFrame==196 || TestFrame==205 || TestFrame==209 || TestFrame==219 || TestFrame==274 || TestFrame==410 || TestFrame==434)
            {
                FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(TestFrame)+TEXT(".png")));
                if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
            }
            if(TestFrame>446 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        }
        if(TestFrame>1146 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Kits"))
    {
        const int Frames[]={68,87,111,118,125,155,168,181,194,225,238,257,281,294,317,325,332,349,355,369,390,409,443,471,486,521,564,614,652,711,723,761,779,783,824,935};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>995 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Passage"))
    {
        const int Frames[]={67,87,135,174,197,208,223,236,255,269,290,304,349,415,486,581,628,657,684,705,764,805,834,866,914,989,1037,1065,1074,1104};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>1131 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Tern"))
    {
        const int Frames[]={68,86,92,95,98,101,103,105,106,108,109,110,115,131,150,167,194,228,251,282,290,295,299,301,309,332,377,415,424,429,431,441,461};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>484 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Quad"))
    {
        const int Frames[]={54,77,82,96,109,120,139,145,151,166,178,186,192,201,206,212,220,230,242,253,261,274,299,307,314,337,349,362,396,427,470,490,522,543,560,580,590,593,611,641,687};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>740 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Lift"))
    {
        if(TestFrame%71==65)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(TestFrame)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>2762 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Support"))
    {
        const int Frames[]={64,82,87,104,121,125,133,141,148,155,162,183,200,211,216,240,254,272,283,304,327,344,383,426,478,505,586,642,685,724,740,
            753,771,780,785,792,809,858,882,887,893,905,938,984,993,998,1013,1030,1047,1067,1072,1077,1094,1114,1162,1198,1263,1330,1379,1393};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>1430 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Stance"))
    {
        const int Frames[]={60,78,83,86,88,91,93,95,98,101,104,108,116,132,142,146,153,168,173,179,187,209,221,243,259,268,283,303,333,348,396,406,411,416,423,434,451,460,472,493,514,535,576,616,676,708,727,758};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>783 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Jet"))
    {
        const int Frames[]={66,86,105,143,199,223,236,255,269,274,275,290,305,331,362,396,427,470,490,522,543,560,580,609,667,704,708,713,729,767};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>784 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Ponte"))
    {
        const int Frames[]={68,131,197,225,254,286,310,337,349,365,404,438,466,488,506,552,608,640,684,735,777,808,874,962,1030,1081,1140,1161,1164,1171,1200,1260,1287,1332,1379,1413};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>1436 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Signals"))
    {
        const int Frames[]={66,79,82,84,86,88,89,90,91,92,93,97,124,145,179,187,190,195,211,240,246,251,260,271,281,292,302,325,398};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>433 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Roost"))
    {
        const int Frames[]={59,77,93,105,117,129,135,140,145,151,154,158,161,167,174,184,199,217,243,302,417};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>433 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Armour"))
    {
        const int Frames[]={61,88,121,139,166,205,247,261,274,279,280,282,285,294,322,368,405,429,465,482,529,583,588,598,612,647,714,772,812,852,881,921,926,937,943,956,977,1008,1045,1110};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>1117 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Armory"))
    {
        const int Frames[]={63,94,100,101,103,114,142,146,153,170,193,241,266,280,312,395,414,417,419,421,425,432,441,452,459,463,469,478,481,486,497,513,529,546,553,584,611,629,696,721,768,792,893,974};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>981 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Freight"))
    {
        const int Frames[]={76,106,119,124,127,131,136,157,174,196,233,419,547,613,651,663,667,675,685,694,712,727,793,825,846,862,894,924,972};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>981 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Broadside"))
    {
        const int Frames[]={54,84,86,89,92,111,135,174,217,264,321,384,420,453,486,509,546,585,610,645,698,725,804,864,918,952};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        }
        if(TestFrame>981 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    if(Test==TEXT("Volley"))
    {
        const int Frames[]={219,220,221,222,223,227,234,242,250,258,541,544,546,548,551,557,564,571,583,597,616,664,727,785,857};
        for(int I:Frames) if(I==TestFrame)
        {
            FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+FString::FromInt(I)+TEXT(".png")));
            if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Volley frame %d  flashes %d  airborne %d  traces %d"),I,FX.Flashes.Num(),FX.Particles.Num(),FX.Lines.Num());
        }
        if(TestFrame>874 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        return;
    }
    const int32 Count=Test==TEXT("Midnight")?22:Test==TEXT("Hotel")?22:Test==TEXT("Alto")?22:Test==TEXT("Alba")?22:Test==TEXT("Market")?18:Test==TEXT("Canopy")?7:Test==TEXT("Iris")?14:Test==TEXT("Boots")?15:Test==TEXT("Signs")?10:Test==TEXT("Paving")?16:Test==TEXT("Recon")?15:Test==TEXT("Traffic")?12:Test==TEXT("Relief")?8:Test==TEXT("Sites")?20:Test==TEXT("Ascent")?11:Test==TEXT("Bases")?10:Test==TEXT("Motors")?26:Test==TEXT("Embark")?12:Test==TEXT("Survey") || Test==TEXT("Panels")?9:(Test==TEXT("Civic")?8:(Test==TEXT("Flight")?21:(Test==TEXT("Combat")?10:1)));
    const int32 Interval=Test==TEXT("Boots")?37:Test==TEXT("Recon")?46:Test==TEXT("Motors")?60:Test==TEXT("Embark")?41:Test==TEXT("Flight")?94:90;
    const int32 Last=ShotFrame+(Count-1)*Interval;
    if(TestFrame>=ShotFrame && TestFrame<=Last && (TestFrame-ShotFrame)%Interval==0)
    {
        FString Name=FPaths::ConvertRelativePathToFull(CaptureDir/(Test+(Count>1?FString::FromInt((TestFrame-ShotFrame)/Interval):FString())+TEXT(".png")));
        if(!Profiling) FScreenshotRequest::RequestScreenshot(Name,false,false);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Request %s"),*Name);
    }
    if(TestFrame>Last+16 && !FScreenshotRequest::IsScreenshotRequested())
        FPlatformMisc::RequestExit(false);
}
