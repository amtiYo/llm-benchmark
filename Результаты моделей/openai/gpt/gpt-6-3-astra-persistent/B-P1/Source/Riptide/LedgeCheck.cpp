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
void FMatch::CheckLedge(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("crate"),TEXT("reach"),TEXT("touch"),TEXT("rise"),TEXT("plant"),TEXT("pull"),
        TEXT("atop"),TEXT("box"),TEXT("jump"),TEXT("catch"),TEXT("hang"),TEXT("knee"),
        TEXT("crest"),TEXT("clear"),TEXT("draw"),TEXT("barrier"),TEXT("press"),
        TEXT("swing"),TEXT("vault"),TEXT("landing"),TEXT("outside"),TEXT("runner"),
        TEXT("high"),TEXT("boot"),TEXT("release")};
    const int I=TestIndex;
    auto* Site=Sites.FindByPredicate([](const FSite& S){return S.Type==5;});
    if(I>=UE_ARRAY_COUNT(Captions)||!Site){FPlatformMisc::RequestExit(false);return;}
    if(!Checks)
    {
        auto& A=Player();
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();Photo={};
        Plane=V(-4000.,0.,0.); Armed=true;Time=Real=Intro=41.;
        for(auto& Person:Agents)Person.State=EState::Out;
        V F=Site->Axis,Rt=Side(F);
        auto At=[&](double X){return Site->Pos+F*X;};
        if(!I)
        {
            PlaceBuilding(TEXT("crate"),At(-12.),Site->Direction,false);
            PlaceBuilding(TEXT("container_red"),At(11.),Site->Direction+90.,false);
            PlaceBuilding(TEXT("barrier"),At(29.),Site->Direction+90.,false);
        }
        bool Big=(I>=7&&I<15)||I==22||I==23;
        bool Thin=(I>=15&&!Big);
        V Here=Thin?At(29.):Big?At(11.):At(-12.);
        double ToFace=Thin?.3045:Big?1.22:.654;
        double Times[]={-.0,.128,.202,.293,.471,.689,1.01,-.0,-.07,.171,.23,.39,.572,.71,.926,
            -.0,.205,.486,.683,.902,.273,.674,.264,.571,.377};
        A=FPilot{};A.State=EState::Ground;A.Shield=61.;A.Gear[0]={0,1,29};A.Energy=76;
        A.P=Here-F*(ToFace+(Times[I]==.0?2.54:.616));
        A.P.Z=Floor(A.P,A.P.Z+.43,.321);
        A.Yaw=Site->Direction+(Big?-7.:6.3);A.Pitch=Big?5.:-12.;
        A.Standing=true;A.Velocity=F*6.92;
        UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"))||I>=20;
        Toast={};Prompt.Reset();SubPrompt.Reset();
        Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevYaw=A.Yaw;Look.PrevPitch=A.Pitch;
        View(.33);
        Dt=1./120.;
        if(Times[I]!=.0)
        {
            FInput Cmd;Cmd.Forward=1.;Cmd.JumpHeld=Cmd.Jump=Cmd.Run=true;
            auto Advance=[&]()
            {
                A.Wish=V(.0,.0,1.);
                Time+=Dt;Real+=Dt;Walk(0,Cmd);View(Dt);
                Cmd.Jump=false;
            };
            for(int J=0;J<69&&!A.Mantle.Active();++J)
            {
                Advance();
                if(I==8&&J==6)break;
            }
            if(I!=8)
            {
                if(!A.Mantle.Active())UE_LOG(LogTemp,Error,TEXT("CHECK FAILED ledge / %d / %s"),I,*Local(A.P-Here,F).ToString());
                int N=FMath::CeilToInt(A.Mantle.Duration*Times[I]/Dt);
                for(int J=0;J<N;++J)Advance();
                if(I==24)
                {
                    Cmd.Crouch=true;Advance();Cmd.JumpHeld=Cmd.Run=false;
                    for(int J=0;J<11;++J)Advance();
                }
            }
        }
        FindPrompt();
        if(I>=20&&I<24)
        {
            Photo.Free=true;
            V Aim=Here-F*(ToFace+.03)+Z(Big?2.57:1.15);
            Look.P=Aim+Rt*(I%2?3.7:-3.24)-F*(I%2?1.32:1.62)+Z(Big?.79:.69);
            Look.Angles=(Aim-Look.P).Rotation();Look.Fov=56.;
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
