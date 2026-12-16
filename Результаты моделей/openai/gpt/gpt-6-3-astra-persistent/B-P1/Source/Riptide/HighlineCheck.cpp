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
void FMatch::CheckTower(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("approach"),TEXT("taxi"),TEXT("pad"),TEXT("tower"),TEXT("door"),TEXT("steps"),TEXT("glass"),
        TEXT("view"),TEXT("beacon"),TEXT("mast"),TEXT("terminal"),TEXT("hall"),TEXT("luggage"),
        TEXT("sedan"),TEXT("crater"),TEXT("fracture"),TEXT("fall")};
    const int I=TestIndex;
    const auto* Site=Sites.FindByPredicate([](const FSite& S){return S.Type==5;});
    if(I>=UE_ARRAY_COUNT(Captions)||!Site||TowerCap<0){FPlatformMisc::RequestExit(false);return;}
    auto& A=Player();
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        V F=Site->Axis,P=Site->Pos;
        V Control=Parts[TowerCap].Pos;
        V In=-Side(F);
        auto LocalP=[&](double X,double Y,double H0){return P+Rot(V(X,Y,H0),F);};
        auto C0=[&](double X,double Y,double H0){return Control+Rot(V(X,Y,H0),In);};
        auto Eye=[&](V At,V Aim,double Fov)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        switch(I)
        {
        case 0:Eye(LocalP(-78.,-31.,39.),LocalP(4.,0.,1.4),65.);break;
        case 1:Eye(LocalP(-61.,0.,2.4),LocalP(-11.,.0,6.1),77.);break;
        case 2:Eye(LocalP(-13.,-24.,14.),LocalP(-1.,-21.,1.44),70.);break;
        case 3:Eye(C0(-25.,-18.,3.18),C0(0.,0.,11.8),80.);break;
        case 4:Eye(C0(-11.,0.,1.6),C0(0.,0.,2.14),89.);break;
        case 5:Eye(C0(-5.3,-1.28,1.8),C0(3.9,-1.28,5.47),91.);break;
        case 6:Eye(C0(-4.3,1.28,22.72),C0(2.28,-1.1,22.47),93.);break;
        case 7:Eye(C0(-7.31,0.,22.79),LocalP(-11.,3.,1.4),88.);break;
        case 8:Eye(C0(-6.43,7.67,28.76),C0(.0,.0,25.9),73.);break;
        case 9:Eye(LocalP(-61.,-15.,5.96),LocalP(-50.,-11.,6.05),72.);break;
        case 10:Eye(LocalP(11.,-2.,2.16),LocalP(20.,-22.,3.3),67.);break;
        case 11:Eye(LocalP(20.,-16.6,1.76),LocalP(19.2,-26.,1.67),90.);break;
        case 12:Eye(LocalP(13.,6.,1.63),LocalP(18.,11.,1.),77.);break;
        case 13:Eye(LocalP(24.,-5.,1.58),LocalP(31.2,-11.,1.49),73.);break;
        case 14:
            Eye(LocalP(-57.,6.,6.95),LocalP(-46.,0.,.0),73.);
            Blast(LocalP(-46.,0.,.0),0,100.,7.);
            for(int J=0;J<99;++J){Dt=1./60.;Time+=Dt;UpdateFX();}
            break;
        case 15:case 16:
            Eye(C0(-25.,-18.,3.18),C0(0.,0.,10.4),80.);
            if(I==15)HitPart(Buildings[Parts[TowerCap].Structure].Parts[1],1600.,Control+Z(2.83));
            for(int J=0;J<(I==15?34:87);++J){Dt=1./60.;Time+=Dt;UpdateFX();}
            break;
        default:break;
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
