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
void FMatch::CheckDiscs(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("idle"),TEXT("aim"),TEXT("spin"),TEXT("gate"),TEXT("cell"),
        TEXT("turn"),TEXT("view"),TEXT("out"),TEXT("hit"),TEXT("back"),
        TEXT("catch"),TEXT("opponent"),TEXT("device"),TEXT("glove"),TEXT("bank")};
    const int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    auto& A=Player();
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();Discs.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        A=FPilot{};A.State=EState::Ground;A.Standing=true;
        UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        const auto& Site=Sites[0];
        V F=Site.Axis,S=Side(F);
        A.P=Site.Pos-F*3.47+S*1.52;A.Yaw=AngleTo(F);
        A.Pitch=-3.6;A.Gear[0]={4,2,9};A.Gear[1]={3,1,4};A.Shield=56.;A.Kills=2;Alive=22;
        Dt=1./60.;
        int Rival=15;
        auto& B=Agents[Rival];B=FPilot{};B.P=A.P+F*14.19;
        B.Yaw=A.Yaw+174.;B.Shield=100.;B.State=EState::Ground;B.Gear[0]={4,2,9};B.Wish.X=.83;
        auto Eye=[&](V At,V Aim,double Fov)
        {
            A.State=EState::Out;UI.NoHUD=true;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        if(I==1)A.Wish.X=1.;
        if(I==2||I==3||I==4)
        {
            A.Gear[0].Charges=2;A.Load=1.71*(I==2?.76:I==3?.47:.19);A.Recharge=1.71;
        }
        if(I==5||I==6)A.InspectStart=Time-2.45*(I==5?.259:.52);
        if(I==13){A.ReturnAt=Time-.09;A.Pitch=-13.;}
        if(I>=7&&I<=10)A.Pitch=-1.1;
        if(I==14){A.Pitch=-18.;B.State=EState::Out;}
        Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevPitch=A.Pitch;Look.PrevYaw=A.Yaw;
        View(.36);
        if((I>=7&&I<=10)||I==14)
        {
            Shoot(0,false);
            int Steps=I==7?4:I==8?10:I==9?72:I==14?5:89;
            for(int J=0;J<Steps;++J)
            {
                Dt=1./60.;Time+=Dt;Real+=Dt;Intro+=Dt;
                StepDiscs();UpdateFX();
                A.Kick=Damp(A.Kick,.0,18.,Dt);View(Dt);
                if(I==10&&Time-A.ReturnAt>.067&&A.ReturnAt>.0)break;
            }
            if(I==9&&!Discs.IsEmpty())
            {
                V P=Discs[0].P;
                Eye(P+S*1.42+F*.37+Z(.41),P,43.);
            }
        }
        if(I==11)Eye(B.P+F*(-1.56)+S*1.25+Z(1.46),B.P+Z(1.31)-F*.31,61.);
        if(I==12)
        {
            V P=Site.Pos+F*3.41+S*1.94;
            SpawnItem(ELoot::Blaster,P+Z(.19),4,2,1);
            Eye(P-S*.73+F*.26+Z(.53),P+Z(.364),60.);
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
