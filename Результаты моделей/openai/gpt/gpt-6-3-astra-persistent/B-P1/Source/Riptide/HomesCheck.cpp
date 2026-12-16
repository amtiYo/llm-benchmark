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

void FMatch::CheckHomes(const FString& Root,double Stamp)
{
    struct FView
    {
        const TCHAR* Caption;
        const TCHAR* Name;
        V Eye,Aim;
        double Lens;
    };
    static const FView Frames[]={
        {TEXT("post"),TEXT("post"),{-15.,-4.9,2.1},{-2.8,0.,3.2},69.},
        {TEXT("counter"),TEXT("post"),{-2.95,.27,1.77},{2.,1.62,1.31},88.},
        {TEXT("run"),TEXT("post"),{-7.2,5.51,1.70},{1.37,5.75,4.2},87.},
        {TEXT("suite"),TEXT("post"),{2.69,3.98,5.28},{-.32,.38,4.88},88.},
        {TEXT("balcony"),TEXT("post"),{-4.17,-4.55,5.28},{-4.3,.57,4.94},85.},
        {TEXT("fisher"),TEXT("fisher"),{-12.45,5.92,1.74},{-2.,.09,2.01},67.},
        {TEXT("tide"),TEXT("fisher"),{-2.27,-.18,1.77},{.63,1.47,1.08},91.},
        {TEXT("net"),TEXT("fisher"),{3.,.18,1.77},{-.41,-1.92,1.28},91.},
        {TEXT("bakery"),TEXT("bakery"),{-16.82,5.54,1.72},{-2.8,-.4,2.82},63.},
        {TEXT("bread"),TEXT("bakery"),{-2.88,-.25,1.76},{1.7,-2.16,1.16},88.},
        {TEXT("table"),TEXT("bakery"),{2.71,-.79,1.78},{-1.,2.52,1.3},81.},
        {TEXT("clinic"),TEXT("clinic"),{-1.97,-.35,1.77},{2.25,3.03,1.07},81.},
        {TEXT("kitchen"),TEXT("villa"),{.96,-1.98,1.77},{4.25,-3.18,1.12},71.},
        {TEXT("chart"),TEXT("cabana"),{-1.05,-1.28,1.76},{.61,-3.50,1.05},72.},
        {TEXT("loss"),TEXT("cabana"),{-1.05,-1.28,1.76},{.61,-3.50,1.05},72.},
        {TEXT("opening"),TEXT("post"),{-8.36,3.02,2.1},{-.45,.21,2.44},87.},
        {TEXT("collapse"),TEXT("post"),{-15.,-4.9,4.2},{-2.8,0.,2.12},69.},
        {TEXT("library"),TEXT("library"),{-17.1,7.63,2.14},{-2.1,-.38,2.35},72.},
        {TEXT("foyer"),TEXT("library"),{-3.73,-1.34,1.77},{1.4,1.27,1.56},84.},
        {TEXT("reading"),TEXT("library"),{-1.58,5.57,1.77},{1.47,3.8,1.33},84.},
        {TEXT("stacks"),TEXT("library"),{1.318,-5.248,1.8},{-1.6,-2.16,1.37},78.},
        {TEXT("ferry"),TEXT("ferry"),{-17.54,-8.13,1.79},{-1.23,.25,2.3},69.},
        {TEXT("marina"),TEXT("ferry"),{-3.53,-1.42,1.8},{1.38,1.3,1.32},82.},
        {TEXT("seating"),TEXT("ferry"),{3.24,-1.42,1.8},{-.9,2.7,1.15},89.},
        {TEXT("citrus"),TEXT("citrus"),{-21.17,-9.6,2.48},{.25,.1,3.04},63.},
        {TEXT("packing"),TEXT("citrus"),{-4.64,-2.1,1.81},{1.21,-4.71,1.31},82.},
        {TEXT("yard"),TEXT("citrus"),{1.75,-1.83,1.75},{-4.92,1.2,1.21},84.},
        {TEXT("scale"),TEXT("citrus"),{.13,4.83,1.79},{-2.5,2.12,1.21},84.}
    };
    const int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Frames)){FPlatformMisc::RequestExit(false);return;}
    const auto& ShotView=Frames[I];
    if(!Checks)
    {
        int32 Id=Buildings.IndexOfByPredicate([&](const FStructure& B){return B.Name==ShotView.Name;});
        if(Id<0)
        {
            UE_LOG(LogTemp,Display,TEXT("CHECK unused plot %s"),ShotView.Name);
            ++TestIndex;return;
        }
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        auto& A=Player();A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        const V X=Dir(Buildings[Id].Heading),Base=Buildings[Id].P;
        Look.P=Base+Rot(ShotView.Eye,X);A.P=Look.P;
        Look.Angles=Rot(ShotView.Aim-ShotView.Eye,X).Rotation();Look.Fov=ShotView.Lens;
        if(I>=14&&I<=16)
        {
            const int32 Hit=Buildings[Id].Parts[I==14?3:I==15?1:0];
            HitPart(Hit,1350.,Base+Z(1.63));
            if(I==14&&Fixtures.Contains(Hit))UE_LOG(LogTemp,Error,TEXT("CHECK FAILED unsupported interior"));
            for(int J=0;J<(I==14?120:I==15?42:25);++J)
            {
                Dt=1./60.;Time+=Dt;Real+=Dt;Intro+=Dt;
                UpdateDebris();UpdateFX();
            }
        }
        TestAt=Stamp;
    }
#if WITH_EDITOR
    if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {TestAt=Stamp;return;}
#endif
    ++Checks;
    if(Checks<40||Stamp-TestAt<.49||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,ShotView.Caption);
    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Root/Title),false,false);
    UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*Look.P.ToString());
    ++TestIndex;Checks=0;
}
}
