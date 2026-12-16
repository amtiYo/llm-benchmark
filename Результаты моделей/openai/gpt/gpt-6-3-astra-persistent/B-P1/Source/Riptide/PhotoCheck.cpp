#include "TideWorld.h"
#include "UnrealClient.h"
#include "GameFramework/PlayerController.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "InputKeyEventArgs.h"
#include "InputCoreTypes.h"
#include "HAL/PlatformMisc.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif

namespace Tide
{
void FMatch::CheckPhoto(const FString& Root,double Stamp)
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
    auto Capture=[&](int T0,const TCHAR* Caption)
    {
        if(At!=T0)return;
        FString Name=FString::Printf(TEXT("Saved/Tests/photo_%d_%s.png"),Seed,Caption);
        FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Root/Name),false,false);
    };
    auto Expect=[&](bool OK,const TCHAR* Caption)
    {
        ++Audit.Inputs;
        if(!OK)++Audit.Invalid;
        UE_LOG(LogTemp,Display,TEXT("PHOTO TEST %03d %s %s / fov %.1f, time %.3f"),At,OK?TEXT("PASS"):TEXT("CHECK FAILED"),Caption,Look.Fov,Time);
    };
    if(At==1){Audit={};Audit.Start=Stamp;}
    Tap(EKeys::F2,28);
    if(At==34)
    {
        auto* Client=Owner->GetWorld()->GetGameViewport();
        Expect(Photo.Open&&UI.Paused&&!Photo.Free,TEXT("first person pause"));
        Expect(Client&&Client->GetEngineShowFlags()->Lighting&&!Client->GetEngineShowFlags()->Wireframe,TEXT("lit viewport"));
        Audit.Stop=Time;
    }
    Capture(49,TEXT("cabin"));
    Tap(EKeys::V,54);Tap(EKeys::T,61);Tap(EKeys::G,65);
    if(At==70)Expect(Photo.Free&&Photo.Grid&&Photo.Filter==1&&Time==Audit.Stop,TEXT("exterior, grade, grid"));
    Capture(99,TEXT("plane"));
    Tap(EKeys::Enter,106);
    if(At==121)Expect(Photo.Written&&!Photo.Pending&&Time==Audit.Stop,TEXT("PNG saved while paused"));
    Tap(EKeys::R,122);Tap(EKeys::Escape,129);
    if(At==138)
    {
        Expect(!Photo.Open&&!UI.Paused&&!Armed&&Time==Audit.Stop,TEXT("restored original view"));
        A=FPilot{};A.State=EState::Ground;A.P=Sites[0].Pos+Side(Sites[0].Axis)*2.21;
        A.Gear[0]={4,2,9};A.Yaw=Sites[0].Direction;A.Pitch=-7.;
        Armed=true;UI.WaitingForInput=false;Look.LastEye=-1;
        for(int J=1;J<Agents.Num();++J)Agents[J].JumpAt=31.;
    }
    Tap(EKeys::F2,158);
    if(At==164)Audit.Stop=Time;
    Tap(EKeys::V,165);Tap(EKeys::T,171);Tap(EKeys::T,176);
    Tap(EKeys::Up,182);Tap(EKeys::T,186);
    for(int K=0;K<5;++K)Tap(EKeys::Equals,187+K*5);
    Tap(EKeys::F,218);
    if(At==221)Key(EKeys::Q,true);
    if(At==233)Key(EKeys::Q,false);
    if(At==242)
    {
        Expect(Photo.Free&&Look.Fov<45.&&Photo.Filter==3&&Photo.Exposure>0.,TEXT("focal length, exposure and silver filter"));
        Expect(Photo.Focused&&Look.Angles.Roll<-1.&&Photo.Distance>1.,TEXT("lock focus and roll"));
        Expect(Time==Audit.Stop&&A.Boost==.0&&A.Shots==0,TEXT("no gameplay leak"));
    }
    Capture(249,TEXT("portrait"));
    Tap(EKeys::LeftMouseButton,255);
    if(At==269)Expect(Photo.Written&&Photo.Flash>0.,TEXT("second saved file"));
    Tap(EKeys::T,273);
    if(At==277)Key(EKeys::S,true);
    if(At==291)Key(EKeys::S,false);
    if(At==296)PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::MouseX,IE_Axis,-49.f,1));
    Tap(EKeys::F,297);Tap(EKeys::H,302);
    Capture(340,TEXT("hidden"));
    if(At==342)Expect(Photo.Clean&&Photo.Filter==4&&Time==Audit.Stop&&!Photo.Focused,TEXT("clean free camera"));
    Tap(EKeys::R,345);Tap(EKeys::H,349);Tap(EKeys::F2,356);
    if(At==367)Expect(!Photo.Open&&Time>Audit.Stop&&A.Shots==0&&A.Held().Id==4,TEXT("resume on foot"));
    Tap(EKeys::Escape,370);
    Capture(390,TEXT("menu"));
    Tap(EKeys::F2,402);Tap(EKeys::F2,427);
    if(At==434)
    {
        Expect(!Photo.Open&&UI.Paused&&!UI.Instructions,TEXT("return to menu"));
        UE_LOG(LogTemp,Display,TEXT("REPORT photo %d passed / %d failed / %.2f sec"),Audit.Inputs-Audit.Invalid,Audit.Invalid,Stamp-Audit.Start);
        FPlatformMisc::RequestExit(false);
    }
}
}
