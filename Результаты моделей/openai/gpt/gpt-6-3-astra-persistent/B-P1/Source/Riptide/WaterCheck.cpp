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
void FMatch::CheckWater(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("coast"),TEXT("sand"),TEXT("ramp"),TEXT("under"),TEXT("bed"),TEXT("harbour"),
        TEXT("ocean"),TEXT("channel"),TEXT("foam"),TEXT("mirror"),TEXT("ring"),TEXT("crest"),
        TEXT("ripples"),TEXT("wake"),TEXT("curve"),TEXT("shore"),TEXT("dry"),TEXT("cut"),TEXT("wet")};
    const int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        auto& A=Player();
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        const auto& Site=Sites[0];
        const V F=Site.Axis,S=Side(F);
        auto P=[&](double X,double Y,double Deck=.0){return Flat(Site.Pos)+Rot(V(Site.Size+X,Y,Deck),F);};
        auto Eye=[&](V At,V Aim,double Fov)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto Advance=[&](int Count)
        {
            Dt=1./60.;
            for(int J=0;J<Count;++J){Time+=Dt;Real+=Dt;UpdateWater(false);}
        };
        if(I==0)Eye(P(38.,32.,4.),P(-5.,3.,1.4),80.);
        if(I==1)Eye(P(8.,11.37,1.72),P(13.,6.4,.0),79.);
        if(I==2)Eye(P(30.,1.5,2.1),P(12.,8.,.0),76.);
        if(I==3)Eye(P(25.,.63,-1.34),P(16.,6.,.64),89.);
        if(I==4)Eye(P(27.,5.3,-1.36),P(19.,5.45,-1.26),77.);
        if(I==5)Eye(P(68.,84.,116.),P(18.,-3.,.0),80.);
        if(I==6)Eye(P(146.,.0,2.23),P(191.,-6.,-.73),83.);
        if(I==7)Eye(P(24.,12.,16.),P(12.,7.,.1),74.);
        if(I==8)Eye(P(11.,8.,.76),P(8.,11.,.09),72.);
        if(I==9)Eye(P(31.,-8.,.57),P(-8.,4.,.75),78.);
        if(I>=10&&I<=12)
        {
            Eye(P(39.,7.,4.),P(33.,8.,.0),61.);
            if(I==10)SurfaceRipple(P(33.,8.),1.92,-4.72,1.);
            Advance(I==10?8:I==11?23:41);
        }
        if(I==13||I==14)
        {
            if(I==14)Rides.Pop(EAllowShrinking::No);
            FVehicle& Boat=Rides.AddDefaulted_GetRef();
            Boat.Kind=EVehicle::Boat;Boat.Yaw=Site.Direction;
            Boat.P=P(30.,8.);Boat.Driver=0;Boat.Hull=281.;Boat.Thrust=.91;
            A.State=EState::Driving;A.Vehicle=Rides.Num()-1;
            for(int J=0;J<88;++J)
            {
                Dt=1./60.;
                Boat.Turn=I==14&&J>29?-.59:0.;
                MoveRide(A.Vehicle);
                Look.P=Boat.P+Z(1.7);
                UpdateFX();Advance(1);
            }
            if(I==13)Eye(Boat.P-F*13.-S*5.+Z(8.),Boat.P-F*4.,77.);
            else Eye(Boat.P-F*12.+Z(26.),Boat.P-F*10.,73.);
            A.P=Boat.P;UI.FirstDrive=false;
        }
        static V Hole;
        if(I==15)Rides.Pop(EAllowShrinking::No);
        if(I==15)Eye(P(58.,-2.,1.68),P(4.,-73.,3.2),68.);
        if(I>=16)
        {
            if(I==16)
            {
                double Best=-1.e6;
                for(auto& Piece:Parts)
                {
                    if(Piece.Slot.Key!=TEXT("leaf_coastpandanus0")||Piece.Pos.Z<.61||Piece.Pos.Z>1.82)continue;
                    double Grade=Normal(Piece.Pos).Z+.18*(Normal(Piece.Pos).GetSafeNormal2D()|Scene.SunDirection);
                    if(Grade>Best){Best=Grade;Hole=Piece.Pos;}
                }
            }
            Eye(Hole+F*14.61+S*4.21+Z(9.46),Hole,71.);
            if(I==17){Crater(Hole,8.44);Advance(3);}
            if(I==18)Advance(170);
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
