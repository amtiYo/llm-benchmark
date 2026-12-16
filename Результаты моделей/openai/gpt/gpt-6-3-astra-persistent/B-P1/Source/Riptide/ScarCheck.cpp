#include "TideWorld.h"
#include "Tuning.h"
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
void FMatch::CheckScars(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("rolling"),TEXT("impact"),TEXT("split"),TEXT("embers"),TEXT("smoke"),TEXT("cover"),
        TEXT("sprint"),TEXT("tumble"),TEXT("bike"),
        TEXT("climb"),TEXT("blast"),TEXT("spin"),TEXT("crash"),TEXT("fans"),
        TEXT("sail"),TEXT("wake"),TEXT("flood"),TEXT("list"),TEXT("sink"),TEXT("below")};
    constexpr double Times[]={0.,.122,.38,1.94,4.92,12.58,0.,.52,5.02,0.,.19,.96,2.1,8.5,0.,.23,1.14,3.98,7.35,8.76};
    int I=TestIndex;
    const auto* Field=Sites.FindByPredicate([](const FSite& S){return S.Type==5;});
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    if(!Field||Scars[0].Shell.IsEmpty())
    {
        UE_LOG(LogTemp,Error,TEXT("CHECK FAILED / missing vehicles or Highline"));
        FPlatformMisc::RequestExit(false);return;
    }
    if(!Checks)
    {
        UI.NoHUD=true;Focus=0;Armed=false;Alive=Pilots;
        Plane=V(-4000.,0.,0.);Intro=21.;
        for(auto& Pilot:Agents)Pilot.State=EState::Out;
        int K=I<6?0:I<9?3:I<14?2:1;
        V F=K==1?Sites[0].Axis:Field->Axis,S=Side(F);
        V At=Field->Pos+F*(K==0?13.:K==3?-26.:-8.);
        if(K==2)At+=Z(22.5);
        if(K==1){At=Sites[0].Pos+F*(Sites[0].Size+42.);At.Z=.02;}
        if(Times[I]==0.)
        {
            Time=29.;FX.Reset();Falls.Reset();Debris.Reset();
            FVehicle& Unit=Rides.AddDefaulted_GetRef();
            Unit.P=At;Unit.Yaw=AngleTo(F);Unit.Hull=MaxHull(EVehicle(K));Unit.Kind=EVehicle(K);
            Unit.Vel=F*(K==2?10.:K==0?10.:K==3?6.:5.);
            if(K==2){Unit.Pitch=11.2;Unit.Roll=9.;}
        }
        else
        {
            if(Rides.Last().Active)
            {
                Look.P=At-S*12.+Z(1.86);
                HitVehicle(Rides.Num()-1,-1,610.,At+Z(.96));
            }
            Delta=Dt=1./120.;
            while(Time<29.+Times[I]-.0001)
            {
                Time+=Dt;UpdateDebris();UpdateFX();
                for(auto& L:Items)if(L.Active&&L.DropZ>=.0)DropItem(L);
            }
        }
        const FWreckage* Shell=Debris.FindByPredicate([&](const FWreckage& W){return W.Body&&W.Kind==K;});
        V Centre=Shell?Shell->P:At;
        V Viewpoint=Centre+F*6.37-S*6.22+Z(2.84);
        double Fov=64.;
        if(I==0)Viewpoint=At+F*6.12-S*5.15+Z(.88);
        if(I==1||I==2)Viewpoint=At+F*9.1-S*8.92+Z(2.49);
        if(I==3)Viewpoint=Centre+F*4.85+S*4.16+Z(3.21);
        if(I==4)Viewpoint=Centre-F*7.-S*8.84+Z(2.35);
        if(I==5)Viewpoint=Centre-F*3.1+S*4.65+Z(1.09);
        if(I==6||I==8)Viewpoint=Centre+F*2.35+S*2.49+Z(1.25);
        if(I==7)Viewpoint=At+F*6.87+S*5.12+Z(1.26);
        if(I>=9&&I<=13)Viewpoint=Centre+F*10.+S*9.6+Z(5.41);
        if(I==11)Viewpoint=Centre-F*11.-S*10.+Z(8.7);
        if(I==12)Viewpoint=Centre-F*8.6+S*9.91+Z(2.15);
        if(I>=14)Viewpoint=Centre-F*6.1+S*9.94+Z(2.41);
        if(I==16)Viewpoint=Centre+F*6.15-S*7.61+Z(2.6);
        if(I==17)Viewpoint=Centre-F*5.-S*6.+Z(1.17);
        if(I==18)Viewpoint=Centre+F*8.3-S*6.5+Z(2.24-Centre.Z);
        if(I==19)Viewpoint=Centre+F*6.82+S*5.81-Z(1.01);
        Viewpoint.Z=FMath::Max(Viewpoint.Z,Floor(Viewpoint,Viewpoint.Z+.4)+.94);
        Look.P=Viewpoint;Player().P=Viewpoint;
        Look.Angles=(Centre-Viewpoint+Z(I==4?2.54:K==3?.29:.77)).Rotation();Look.Fov=Fov;
        if(Shell)UE_LOG(LogTemp,Display,TEXT("SETTLED kind=%d W %s at %.2f grounded %d in water %d / coverage %d"),K,*Shell->P.ToString(),Shell->Age,Shell->Grounded,Shell->Splash,Shell->Support);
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
