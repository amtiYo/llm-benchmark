#include "TideWorld.h"
#include "Signage.h"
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
void FMatch::CheckRoads(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("cross"),TEXT("merge"),TEXT("guide"),TEXT("curve"),
        TEXT("slope"),TEXT("fork"),TEXT("crest"),TEXT("approach"),TEXT("hill")};
    const int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)||Roads.IsEmpty()){FPlatformMisc::RequestExit(false);return;}
    auto& A=Player();
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        auto Eye=[&](V At,V Aim,double Fov)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto Joins=Street::Junctions(*this);
        if((I==0||I==1||I==5)&&!Joins.IsEmpty())
        {
            auto& Turn=Joins[I==5?Joins.Num()-1:0];
            V P=Turn.P,F=Turn.Direction[I==5?1:0];
            if(I==0)Eye(P-F*26.+Z(41.),P,69.);
            if(I==1)
            {
                V Origin=P;
                double Best=1.e10;
                for(auto& Road:Roads)for(auto& Q:Road.Points)
                {
                    double Dist=V::Dist2D(Q,P);
                    if(Dist<10.||Dist>28.)continue;
                    double Error=FMath::Square(Dist-20.)+(1.-FMath::Abs((Q-P).GetSafeNormal2D()|F))*24.;
                    if(Error<Best){Origin=Q;Best=Error;}
                }
                Eye(Ground(Origin)+Z(1.73),P+Z(1.26),78.);
            }
            if(I==5)Eye(P-F*29.+Side(F)*13.+Z(16.),P+Z(1.37),73.);
        }
        else if(I>=2&&I<=3)
        {
            auto* Sign=Buildings.FindByPredicate([&](const FStructure& B){return B.Name.StartsWith(I==2?TEXT("guide_"):TEXT("turn"));});
            if(!Sign)Sign=Buildings.FindByPredicate([](const FStructure& B){return B.Name==TEXT("give_way");});
            if(!Sign)Sign=&Buildings[0];
            V F=Dir(Sign->Heading);
            Eye(Ground(Sign->P-F*9.-Side(F)*3.81)+Z(1.77),Sign->P+Z(1.91),70.);
        }
        else
        {
            const FRoad* Lane=&Roads[0];
            for(auto& Road:Roads)if(Road.Points.Num()>Lane->Points.Num())Lane=&Road;
            const auto& P=Lane->Points;
            int K=(I==4?.37:I==6?.6:I==7?.77:.24)*(P.Num()-1);
            V F=(P[K+1]-P[K-1]).GetSafeNormal2D();
            if(I==4||I==6)Eye(Ground(P[K])+Z(I==4?1.39:3.27),P[FMath::Min(P.Num()-1,K+9)]+Z(1.75),83.);
            else Eye(P[K]+Side(F)*47.-F*58.+Z(32.),P[K]+Z(1.38),69.);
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
