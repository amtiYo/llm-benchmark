#include "TideWorld.h"
#include "Tuning.h"
#include "MenuLayout.h"
#include "GameFramework/PlayerController.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "InputKeyEventArgs.h"
#include "InputCoreTypes.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformMemory.h"
#include "RenderTimer.h"
#include "RHIStats.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "HAL/IConsoleManager.h"
#include "DynamicRHI.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/Texture2D.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif

namespace Tide
{
void FMatch::CheckInput()
{
    if(!PC)return;
    const int At=++TestIndex;
    auto& A=Player();
    auto Key=[&](FKey K,bool Held)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(K,Held?IE_Pressed:IE_Released,Held?1.f:0.f));
    };
    auto Tap=[&](FKey K,int T0)
    {
        if(At==T0)Key(K,true);
        if(At==T0+2)Key(K,false);
    };
    auto Drag=[&](float DX,float DY)
    {
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,DX,1));
        PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseY,IE_Axis,DY,1));
    };
    auto Confirm=[&](bool Good,const TCHAR* Caption)
    {
        ++Audit.Inputs;
        if(!Good)++Audit.Invalid;
        UE_LOG(LogTemp,Display,TEXT("INPUT %03d %s %s / state %d / yaw %.2f pitch %.2f / time %.2f"),At,Good?TEXT("PASS"):TEXT("FAIL"),Caption,int(A.State),A.Yaw,A.Pitch,Time);
    };
    if(At==1)
    {
        Audit={};Audit.FirstSeed=Seed;Options.Sensitivity=1.;Options.Invert=false;
        for(int I=1;I<Agents.Num();++I)Agents[I].JumpAt=31.;
    }
    if(At==26)
    {
        Confirm(!Armed&&Time==0.&&A.State==EState::Flight,TEXT("ready"));
        Confirm(FMath::Abs(R::NormalizeAxis(A.Yaw-PlaneYaw-180.))<.32&&FMath::Abs(A.Pitch+10.)<.31,TEXT("unmoved cabin camera"));
        Audit.Yaw=A.Yaw;Audit.Pitch=A.Pitch;
    }
    if(At==28)Drag(80.f,45.f);
    if(At==33)
    {
        Confirm(R::NormalizeAxis(A.Yaw-Audit.Yaw)>4.,TEXT("mouse X"));
        Confirm(A.Pitch-Audit.Pitch>2.,TEXT("mouse Y"));
        Confirm(!Armed,TEXT("look around before drop"));
    }
    Tap(EKeys::M,35);
    if(At==40){Confirm(UI.Map,TEXT("open map"));Audit.CursorX=UI.MapX;Audit.CursorY=UI.MapY;}
    if(At==42)Drag(80.f,-38.f);
    if(At==47)Confirm(UI.MapX>Audit.CursorX+.1&&UI.MapY>Audit.CursorY+.05,TEXT("map cursor"));
    Tap(EKeys::LeftMouseButton,48);
    if(At==53)Confirm(UI.Pinged&&!Armed,TEXT("map ping does not jump"));
    Tap(EKeys::RightMouseButton,55);
    if(At==60)Confirm(!UI.Pinged,TEXT("clear map ping"));
    Tap(EKeys::M,62);
    if(At==67)Confirm(!UI.Map,TEXT("close map"));
    Tap(EKeys::F1,69);
    if(At==74)Confirm(UI.Paused&&UI.Instructions,TEXT("guide"));
    Tap(EKeys::Escape,76);
    if(At==81)
    {
        Confirm(!UI.Paused&&!UI.Instructions,TEXT("leave guide"));
        auto* Client=Owner->GetWorld()->GetGameViewport();
        Confirm(Client&&Client->GetEngineShowFlags()->Lighting&&!Client->GetEngineShowFlags()->Wireframe,TEXT("guide preserves lit rendering"));
    }
    Tap(EKeys::W,83);
    if(At==89)Confirm(Armed&&Time>0.&&A.State==EState::Flight,TEXT("begin crossing"));
    Tap(EKeys::Escape,91);
    if(At==96){Confirm(UI.Paused,TEXT("pause"));Audit.Stop=Time;}
    Tap(EKeys::Down,98);
    if(At==103)Confirm(UI.Menu==1&&Time==Audit.Stop,TEXT("paused clock and menu"));
    Tap(EKeys::Escape,105);
    if(At==111)Confirm(!UI.Paused&&Time>Audit.Stop,TEXT("resume"));
    Tap(EKeys::SpaceBar,114);
    if(At==119){Confirm(A.State==EState::Dive,TEXT("drop"));Key(EKeys::W,true);Key(EKeys::LeftShift,true);}
    if(At==162)
    {
        Confirm(A.Velocity.Size2D()>12.&&A.Velocity.Z< -45.,TEXT("steer and dive"));
        Key(EKeys::W,false);Key(EKeys::LeftShift,false);
    }
    Tap(EKeys::SpaceBar,163);
    if(At==168)Confirm(A.State==EState::Chute,TEXT("open canopy"));
    if(At==171)
    {
        // Put a real pickup within reach in a quiet, level street. The
        // standalone systems run covers the entire glide down to touchdown.
        auto& S=Sites[0];
        A.State=EState::Ground;A.P=S.Pos;A.Eye=1.61;A.Yaw=S.Direction;A.Pitch=-36.;
        A.Standing=true;A.Velocity=V::ZeroVector;A.Chute=0.;A.Think=0.;
        SpawnItem(ELoot::Blaster,A.P+S.Axis*1.95+Z(.29),0,1);
    }
    if(At==176)Confirm(NextItem>=0,TEXT("pickup in sight"));
    Tap(EKeys::E,177);
    if(At==182)Confirm(A.Held().Id==0,TEXT("take SURGE"));
    if(At==189)Key(EKeys::RightMouseButton,true);
    if(At==207)
    {
        Confirm(Look.Aim>.74,TEXT("aim"));
        Key(EKeys::LeftMouseButton,true);
    }
    if(At==222)
    {
        Confirm(A.Shots>=2&&A.Held().Charges<30,TEXT("sustained fire"));
        Key(EKeys::LeftMouseButton,false);Key(EKeys::RightMouseButton,false);
    }
    Tap(EKeys::R,228);
    if(At==234)Confirm(A.Load>.5,TEXT("recharge"));
    Tap(EKeys::Q,238);
    if(At==244)Confirm(A.Boost>12.,TEXT("pulse"));
    if(At==252)
    {
        int Unit=Rides.IndexOfByPredicate([](const FVehicle& R0){return R0.Kind==EVehicle::Rover&&R0.Active;});
        Audit.Ride=Unit;
        if(Unit>=0)
        {
            auto& U=Rides[Unit];
            A.P=U.P-Side(Dir(U.Yaw))*2.92; A.Yaw=U.Yaw+90.;A.Pitch=-11.;
            A.Velocity=V::ZeroVector;A.Standing=true;
        }
    }
    if(At==259)Confirm(NextRide>=0&&NextRide==Audit.Ride,TEXT("vehicle prompt"));
    Tap(EKeys::F,262);
    if(At==268)
    {
        Confirm(A.Vehicle>=0&&A.State==EState::Driving,TEXT("board rover"));
        Audit.First=UI.FirstDrive;
        Key(EKeys::W,true);
    }
    Tap(EKeys::V,270);
    if(At==279)Confirm(A.Vehicle>=0&&UI.FirstDrive!=Audit.First,TEXT("change camera"));
    if(At==302)
    {
        Confirm(A.Vehicle>=0&&Rides[A.Vehicle].Speed>3.,TEXT("drive forward"));
        Key(EKeys::W,false);
    }
    Tap(EKeys::E,305);
    if(At==313)Confirm(A.Vehicle<0&&A.State==EState::Ground,TEXT("leave rover"));
    Tap(EKeys::P,315);
    if(At==321)Confirm(UI.Paused,TEXT("pause shortcut"));
    Tap(EKeys::Up,324);Tap(EKeys::Up,329);
    Tap(EKeys::Enter,335);
    if(At==341)Confirm(UI.Submenu==1,TEXT("request new island"));
    if(At==344&&UI.Submenu==1)Key(EKeys::Enter,true);
    if(At==346)Key(EKeys::Enter,false);
    if(At==370)
    {
        Confirm(Seed!=Audit.FirstSeed&&Time==0.&&Player().State==EState::Flight&&Alive==Pilots,TEXT("rematch resets match"));
    }
    Tap(EKeys::Escape,372);
    if(At==378)Drag(0.f,-40.f);
    if(At==382)Confirm(UI.Paused&&UI.Pointing&&UI.Menu==1,TEXT("mouse hover controls"));
    Tap(EKeys::LeftMouseButton,383);
    if(At==388)Confirm(UI.Paused&&UI.Instructions,TEXT("mouse opens guide"));
    Tap(EKeys::Escape,390);
    if(At==395)Confirm(UI.Paused&&!UI.Instructions,TEXT("return to settings"));
    if(At==397)Drag(164.f,-57.f);
    Tap(EKeys::LeftMouseButton,401);
    if(At==406)Confirm(UI.Menu==2&&Options.Sensitivity>1.08,TEXT("adjust with mouse"));
    Tap(EKeys::RightMouseButton,408);
    if(At==413)Confirm(UI.Menu==2&&Options.Sensitivity<1.01,TEXT("adjust back"));
    if(At==414)Drag(-167.f,97.f);
    Tap(EKeys::LeftMouseButton,419);
    if(At==424)
    {
        Confirm(!UI.Paused&&!Armed,TEXT("resume without triggering a jump"));
        Confirm(History.Frames.Num()==1&&History.Out.IsEmpty()&&!History.Open,TEXT("rematch resets review"));
    }
    if(At==425)
    {
        Armed=Automated=true;UI.WaitingForInput=false;
        for(int J=0;!Ended&&J<28000;++J)
        {
            Dt=1./60.;Real+=Dt;
            auto DriveBot=Bot(0);
            StepGame(Dt,DriveBot);
        }
        Automated=false;
        Confirm(Ended&&Alive==1&&Winner>=0&&History.Out.Num()==Pilots-1,TEXT("match ready for review"));
    }
    Tap(EKeys::M,429);
    if(At==435)Confirm(History.Open&&History.Running&&History.Cursor>0.,TEXT("map opens review"));
    Tap(EKeys::SpaceBar,436);
    if(At==442){Audit.Stop=History.Cursor;Confirm(!History.Running,TEXT("pause replay"));}
    Tap(EKeys::D,444);
    if(At==449)Confirm(FMath::Abs(History.Cursor-Audit.Stop-5.)<.08,TEXT("seek replay"));
    Tap(EKeys::S,451);
    if(At==456)Confirm(History.Selected==1,TEXT("follow pilot"));
    Tap(EKeys::Q,458);
    if(At==463)Confirm(History.Selected==0,TEXT("follow own route"));
    Tap(EKeys::F,465);
    if(At==470)
    {
        Confirm(History.Rate()==8.,TEXT("toggle playback speed"));
        int Width=1440,Height0=900;PC->GetViewportSize(Width,Height0);
        double Scale0=UIScale(Width,Height0);
        FReviewLayout Box(Width/Scale0,Height0/Scale0);
        UI.Cursor=V2(Mix(Box.From,Box.To,.73),Box.Bar);UI.Pointing=true;
    }
    Tap(EKeys::LeftMouseButton,472);
    if(At==478)Confirm(FMath::Abs(History.Cursor/Finish-.73)<.02,TEXT("mouse timeline seek"));
    Tap(EKeys::End,480);
    if(At==485)Confirm(History.Cursor==Finish,TEXT("replay end"));
    Tap(EKeys::Escape,487);
    if(At==492)Confirm(!History.Open&&Ended&&!UI.Paused,TEXT("return to results"));
    Tap(EKeys::Enter,494);
    if(At==512)
    {
        Confirm(!Ended&&Alive==Pilots&&!History.Open&&History.Frames.Num()==1,TEXT("play again"));
        Audit.Stop=Options.Detail;
    }
    Tap(EKeys::Escape,514);
    for(int K=0;K<4;++K)Tap(EKeys::Up,520+K*5);
    for(int K=0;K<3;++K)
    {
        Tap(EKeys::Right,540+K*7);
        if(At==545+K*7)
        {
            Confirm(UI.Paused&&UI.Menu==9&&Options.Detail==(int32(Audit.Stop)+K+1)%3,TEXT("detail preset"));
            bool Full=Options.Detail!=0;
            Confirm(Scene.Refraction==Full&&Scene.Ocean==(Full?Scene.FullWater:Scene.CalmWater)&&
                Scene.Sea->GetMaterial(0)==Scene.Ocean,TEXT("switch sea optics"));
            Confirm(Scene.Ocean->K2_GetTextureParameterValue(TEXT("DepthMap"))==Scene.Water.Depth&&
                Scene.Ocean->K2_GetTextureParameterValue(TEXT("MotionMap"))==Scene.Water.Motion&&
                Scene.Ocean->K2_GetTextureParameterValue(TEXT("DensityMap"))==Scene.Density,TEXT("live water textures preserved"));
        }
    }
    Tap(EKeys::Escape,562);
    if(At==569)
    {
        Confirm(!UI.Paused&&!Armed,TEXT("resume after graphics settings"));
        UE_LOG(LogTemp,Display,TEXT("REPORT input %d / %d checks passed"),Audit.Inputs-Audit.Invalid,Audit.Inputs);
        FPlatformMisc::RequestExit(false);
    }
}

namespace
{
struct FSweepStats
{
    TArray<float> FrameTimes;
    double GT=0.,RT=0.,RHI=0.,GPU=0.,Idle=0.,Worst=0.;
    int32 Late=0;
    void Add(double Ms)
    {
        auto ToMs=[](uint32 Cycles){return FPlatformTime::ToMilliseconds(Cycles);};
        GT+=ToMs(GGameThreadTime);
        RT+=ToMs(GRenderThreadTime);
        GPU+=ToMs(RHIGetGPUFrameCycles());
        RHI+=ToMs(GRHIThreadTime);
        Idle+=ToMs(GGameThreadWaitTime);
        Worst=FMath::Max(Worst,Ms);
        if(Ms>33.3334)++Late;
        FrameTimes.Add(float(Ms));
    }
    void Report(const TCHAR* Label)
    {
        if(FrameTimes.IsEmpty())return;
        FrameTimes.Sort();
        const int32 Count=FrameTimes.Num();
        double Total=0.;
        for(float Value:FrameTimes)Total+=Value;
        UE_LOG(LogTemp,Display,TEXT("COURSE %s frames=%d FPS=%.1f p50=%.2f p95=%.2f p99=%.2f max=%.2f late=%d game=%.2f render=%.2f rhi=%.2f gpu=%.2f idle=%.2f"),
            Label,Count,Count*1000./Total,FrameTimes[Count/2],FrameTimes[int((Count-1)*.95)],FrameTimes[int((Count-1)*.99)],
            Worst,Late,GT/Count,RT/Count,RHI/Count,GPU/Count,Idle/Count);
    }
};

// Cost attribution at a fixed busy view. Hide exactly one group per pass,
// restoring it before measuring the next one. This is purely a test capture.
void RunLayerCheck(FMatch& M,double Stamp)
{
    static FSweepStats Stats;
    static const TCHAR* Labels[]={
        TEXT("all"),TEXT("noTrees"),TEXT("noSmall"),TEXT("noRock"),TEXT("noTowns"),
        TEXT("noVehicles"),TEXT("noMovers"),TEXT("noSea"),TEXT("noTerrain"),
        TEXT("noShadow"),TEXT("noFoliage"),TEXT("noStatic"),TEXT("lowResolution"),TEXT("noCrown"),TEXT("noPalm"),
        TEXT("noBanyan"),TEXT("noCoast"),TEXT("still"),TEXT("cut500"),TEXT("cut225"),TEXT("cut105"),TEXT("allAgain")};
    constexpr int Frames=119,Discard=35;
#if WITH_EDITOR
    if(M.TestIndex==0&&GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {M.Checks=0;return;}
#endif
    if(++M.Checks<358)return;
    const int32 I=M.TestIndex/Frames,N=M.TestIndex%Frames;
    const double Ms=(Stamp-M.Audit.Last)*1000.;M.Audit.Last=Stamp;
    if(M.TestIndex>0&&(N>Discard||N==0))
    {
        Stats.Add(Ms);
        if(N==0)
        {
            Stats.Report(Labels[I-1]);Stats={};
            if(I>=UE_ARRAY_COUNT(Labels)){FPlatformMisc::RequestExit(false);return;}
        }
    }
    const auto& Port=M.Sites[0];
    auto P=[&](double X,double Y,double Deck=.0){return Flat(Port.Pos)+Rot(V(Port.Size+X,Y,Deck),Port.Axis);};
    M.Real=14.+N/60.;M.Time=14.;M.Photo.Free=true;M.UI.NoHUD=false;
    M.Look.P=P(32.,25.,7.92);M.Look.Angles=(P(-9.,4.,2.6)-M.Look.P).Rotation();M.Look.Fov=89.;
    if(N==0)
    {
        for(auto& KV:M.Scene.Permanent)
        {
            const FString Mesh=KV.Key.ToString();
            const bool Plant=Mesh.StartsWith(TEXT("leaf_"));
            const bool Small=Plant&&(Mesh.Contains(TEXT("shrub"))||Mesh.Contains(TEXT("grass"))||Mesh.Contains(TEXT("dune")));
            const bool Hide=(I==1&&Plant&&!Small)||(I==2&&Small)||(I==3&&Mesh.StartsWith(TEXT("wild_")))||
                (I==4&&Mesh.StartsWith(TEXT("town_")))||(I==5&&Mesh.StartsWith(TEXT("fleet_")))||
                (I==10&&Plant)||I==11||(I==13&&Mesh.StartsWith(TEXT("leaf_crown")))||
                (I==14&&Mesh.StartsWith(TEXT("leaf_palm")))||(I==15&&Mesh.StartsWith(TEXT("leaf_banyan")))||
                (I==16&&Mesh.StartsWith(TEXT("leaf_coast")));
            if(Plant&&!Small)
            {
                if(I==17||I==18)KV.Value->SetWorldPositionOffsetDisableDistance(I==17?3800:0);
                if(I>17)KV.Value->SetCullDistances(0,I==18?50000:I==19?22500:I==20?10500:0);
            }
            KV.Value->SetVisibility(!Hide);
        }
        for(auto& KV:M.Scene.Actors)KV.Value->SetVisibility(I!=6&&(I!=5||!KV.Key.ToString().StartsWith(TEXT("fleet_"))));
        M.Scene.Sea->SetVisibility(I!=7);
        for(auto& Tile:M.Scene.Tileset)if(Tile.Geo)Tile.Geo->SetVisibility(I!=8);
        M.Scene.Sun->SetCastShadows(I!=9);
        if(auto* Cvar=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage")))
            Cvar->Set(I==12?55.f:float(M.Options.Scale),ECVF_SetByCode);
    }
    ++M.TestIndex;
}

// A repeatable set of moving viewpoints for comparing quality and GPU cost.
// The real game runs throughout. Settle after each camera cut and exclude
// those transitions from the statistics. This path never requests a screenshot.
void RunCameraCourse(FMatch& M,double Stamp)
{
    static FSweepStats Leg,Total;
    static const bool Weather=FParse::Param(FCommandLine::Get(),TEXT("TideFunnelTest"));
    static const TCHAR* FrontNames[]={TEXT("distance"),TEXT("anvil"),TEXT("base"),TEXT("boardwalk"),TEXT("waterside"),TEXT("mouth"),
        TEXT("channel"),TEXT("spray"),TEXT("interior"),TEXT("inflow"),TEXT("ascent")};
    static const TCHAR* Labels[]={
        TEXT("cabin"),TEXT("island"),TEXT("pier"),TEXT("ocean"),TEXT("beach"),
        TEXT("street"),TEXT("works"),TEXT("destruction"),TEXT("tower"),TEXT("coast"),TEXT("pilot")};
    constexpr int Frames=202,Discard=49;
    if(M.Frame==1)
    {
        M.Audit={};M.Armed=true;M.Automated=true;M.UI.WaitingForInput=false;
        Total={};Leg={};
        UE_LOG(LogTemp,Display,TEXT("COURSE config seed=%d scale=%.0f detail=%d"),M.Seed,M.Options.Scale,M.Options.Detail);
    }
#if WITH_EDITOR
    if(M.TestIndex==0&&GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {M.Checks=0;return;}
#endif
    if(++M.Checks<358)return;
    const int32 I=M.TestIndex/Frames,N=M.TestIndex%Frames;
    const double Ms=(Stamp-M.Audit.Last)*1000.;M.Audit.Last=Stamp;
    if(M.TestIndex>0&&(N>Discard||N==0))
    {
        Leg.Add(Ms);Total.Add(Ms);
        if(N==0)
        {
            Leg.Report(Weather?FrontNames[I-1]:Labels[I-1]);Leg={};
            if(I>=UE_ARRAY_COUNT(Labels))
            {
                Total.Report(TEXT("all"));
                UE_LOG(LogTemp,Display,TEXT("REPORT course %.2f GiB resident, match t=%.1f pilots=%d"),
                    FPlatformMemory::GetStats().UsedPhysical/1073741824.,M.Time,M.Alive);
                FPlatformMisc::RequestExit(false);
                return;
            }
        }
    }
    constexpr double Dt=1./60.;
    M.Real=1.6+Dt*M.TestIndex;
    M.Delta=Dt;
    M.StepGame(Dt,M.Bot(0));
    const auto& Port=M.Sites[0];
    const V F=Port.Axis;
    const double U=double(N)/(Frames-1);
    auto P=[&](double X,double Y,double Deck=.0){return Flat(Port.Pos)+Rot(V(Port.Size+X,Y,Deck),F);};
    auto Eye=[&](V At,V Aim,double Lens=89.)
    {
        M.Look.P=At;M.Look.Angles=(Aim-At).Rotation();M.Look.Fov=Lens;
        M.Look.Aim=M.Look.Hurt=M.Look.Bloom=0.;
    };
    if(Weather)
    {
        M.Photo.Free=true;
        auto& G=M.Spout;
        G.At=P(105.,-31.);G.Active=true;G.Clock=19.417+M.Real;
        G.Strength=1.;G.Haze=.46;G.Shear=-F*43.+Side(F)*16.;
        V At=G.At;
        V D=Side(F);
        if(I==0)Eye(At+D*(552.-61.*U)+Z(101.),At+Z(188.),77.);
        if(I==1)Eye(At+F*(326.-50.*U)+Z(202.),At+G.Shear+Z(329.),80.);
        if(I==2)Eye(At+D*(156.-26.*U)+Z(81.),At+Z(77.),72.);
        if(I==3)Eye(P(17.+U*4.,1.4,4.),At+Z(24.),83.);
        if(I==4)Eye(P(-12.,26.-U*28.,6.7),At+Z(38.),88.);
        if(I==5)Eye(At+F*(123.-29.*U)+Z(3.),At+Z(11.),68.);
        if(I==6)Eye(At+D*(81.-21.*U)+Z(.23),At+Z(11.),82.);
        if(I==7)Eye(At+D*(44.-22.*U)+Z(11.),At+Z(26.),81.);
        if(I==8)Eye(At-D*(22.-11.*U)+Z(1.69),At+Z(4.1),94.);
        if(I==9)Eye(At+D*23.+Z(3.+U*56.),At+Z(31.+U*56.),93.);
        if(I==10)Eye(At+D*71.+Z(60.+129.*U),At+Z(65.+129.*U),88.);
        ++M.TestIndex;return;
    }
    M.Photo.Free=I>0&&I<10;
    if(I==0||I==10)M.View(Dt);
    if(I==1)Eye(V(54.,-173.+180.*U,307.),V(319.,243.,9.));
    if(I==2)Eye(P(43.-18.*U,37.-16.*U,7.92),P(-9.,4.,2.6));
    if(I==3)Eye(P(116.+87.*U,-14.,5.06),P(166.+87.*U,-23.+41.*U,-21.));
    if(I==4)Eye(P(11.+7.*U,-11.-4.*U,1.87),P(6.,19.,.22));
    if(I==5)Eye(Port.Pos+F*(-21.+23.*U)+Z(1.71),Port.Pos+F*24.+Z(1.49));
    if(I==6||I==8)
    {
        const FSite* Site=M.Sites.FindByPredicate([&](const FSite& S){return S.Type==(I==6?7:5);});
        if(!Site)Site=&Port;
        V Pivot=Site->Pos+Z(8.);
        Eye(Pivot+Dir(Site->Direction-122.+48.*U)*(I==6?57.:79.)+Z(8.+9.*U),Pivot,73.);
    }
    if(I==7)
    {
        V Base=Port.Pos+F*6.;
        Eye(Base+Dir(Port.Direction+124.+24.*U)*22.+Z(8.7),Base+Z(1.75));
        if(N==60||N==101||N==134)
        {
            V Epicentre=Base+Side(F)*(N==60?15.:N==101?-14.:1.);
            M.Blast(Epicentre,-1,415.,8.21);
        }
    }
    if(I==9)Eye(P(37.-6.*U,49.-20.*U,4.6),P(-8.,3.,1.02));
    ++M.TestIndex;
}
}
void FMatch::CheckPerformance()
{
    const double Stamp=FPlatformTime::Seconds();
    if(Test==TEXT("course")){RunCameraCourse(*this,Stamp);return;}
    if(Test==TEXT("layers")){RunLayerCheck(*this,Stamp);return;}
    if(Frame==1){Audit={};Audit.Last=Stamp;Audit.Start=Stamp;Audit.Stop=Stamp;}
    double Ms=(Stamp-Audit.Last)*1000.;Audit.Last=Stamp;
    if(Frame>90&&Ms>0.)
    {
        Audit.Ms.Add(float(Ms));
        if(Ms>29.)UE_LOG(LogTemp,Display,TEXT("CHECK slow frame=%d t=%.2f %.2fms focus=%d state=%d forms=%d moving=%d camera=%s gt=%.1f rt=%.1f rhi=%.1f gpu=%.1f wait=%.1f"),
            Frame,Time,Ms,Focus,int(Watch().State),Scene.Models.Num(),Scene.Actors.Num(),*Look.P.ToString(),
            FPlatformTime::ToMilliseconds(GGameThreadTime),FPlatformTime::ToMilliseconds(GRenderThreadTime),
            FPlatformTime::ToMilliseconds(GRHIThreadTime),FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()),
            FPlatformTime::ToMilliseconds(GGameThreadWaitTime));
        int PhaseId=Watch().State==EState::Flight?0:Watch().State==EState::Driving?3:
          Watch().State==EState::Ground?2:1;
        Audit.ByActivity[PhaseId].Add(float(Ms));
    }
    bool End=Ended||Stamp-Audit.Start>660.;
    if(End||Stamp-Audit.Stop>10.)
    {
        double Mem=FPlatformMemory::GetStats().UsedPhysical/1073741824.;
        Audit.Peak=FMath::Max(Mem,Audit.Peak);
        UE_LOG(LogTemp,Display,TEXT("CHECK live t=%.1f frame=%d FPS=%.1f pilots=%d phase=%d eye=%.0f memory=%.2f GiB"),Time,Frame,
            (Frame-Audit.Previous)/FMath::Max(.001,Stamp-Audit.Stop),Alive,Phase,Radius,Mem);
        Audit.Previous=Frame;Audit.Stop=Stamp;
    }
    if(!End)return;
    auto Stats=[](const TCHAR* Name,TArray<float>& Measurements)
    {
        if(Measurements.IsEmpty())return;
        int N=Measurements.Num();
        Measurements.Sort();
        double Total=0.;int Slow=0;
        for(float V0:Measurements){Total+=V0;if(V0>33.3334)++Slow;}
        UE_LOG(LogTemp,Display,TEXT("REPORT timing %s frames=%d avg=%.2f fps p50=%.2fms p95=%.2fms p99=%.2fms max=%.2fms over33=%d"),
            Name,N,N*1000./Total,Measurements[N/2],Measurements[int((N-1)*.95)],Measurements[int((N-1)*.99)],Measurements.Last(),Slow);
    };
    const TCHAR* Activities[]={TEXT("hold"),TEXT("air"),TEXT("foot"),TEXT("vehicle")};
    for(int I=0;I<4;++I)Stats(Activities[I],Audit.ByActivity[I]);
    Stats(TEXT("all"),Audit.Ms);
    UE_LOG(LogTemp,Display,TEXT("REPORT rendered %s duration=%.1f alive=%d rank=%d winner=%d peak=%.2fGiB"),
        Ended&&Alive==1&&Winner>=0?TEXT("PASS"):TEXT("FAIL"),Time,Alive,Player().Rank,Winner,Audit.Peak);
    FPlatformMisc::RequestExit(false);
}
}
