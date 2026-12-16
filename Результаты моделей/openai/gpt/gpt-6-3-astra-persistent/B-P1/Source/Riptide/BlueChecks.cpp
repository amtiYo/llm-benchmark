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
void FMatch::CheckBlue(const FString& Root,double Now)
{
    const TCHAR* Ocean[]={
        TEXT("crest"),TEXT("impact"),TEXT("calf"),TEXT("blow"),TEXT("flukes"),
        TEXT("beneath"),TEXT("buoy"),TEXT("swimmer"),TEXT("dive"),TEXT("chest"),
        TEXT("window"),TEXT("floor"),TEXT("lagoon"),TEXT("return")};
    const TCHAR* Delivery[]={
        TEXT("inbound"),TEXT("tilt"),TEXT("sling"),TEXT("release"),TEXT("pullaway"),
        TEXT("opening"),TEXT("descent"),TEXT("landed"),TEXT("tactical"),TEXT("shore")};
    bool Marine=Test==TEXT("ocean")||Test==TEXT("reef");
    int I=TestIndex;
    if(Test==TEXT("reef"))I+=6;
    if((Marine&&(I>=UE_ARRAY_COUNT(Ocean)||Whales.IsEmpty()||Moorings.IsEmpty()))||
        (!Marine&&I>=UE_ARRAY_COUNT(Delivery))){FPlatformMisc::RequestExit(false);return;}
    if(Checks==0)
    {
        UI={};Look={};Focus=0;Time=0.;Alive=Pilots;
        Plane=V(-4000.,0.,0.); Armed=false;
        auto& A=Player();A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        auto Camera=[&](V At,V Aim,double Fov)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto PilotCamera=[&](V At,V Aim,bool Below)
        {
            A.P=At-Z(1.07);A.Eye=1.07;A.Wet=true;A.Submerging=Below;A.AirSupply=Below?.76:1.;
            A.State=EState::Ground; A.Standing=true;
            R Angles=(Aim-At).Rotation();A.Yaw=Angles.Yaw;A.Pitch=Angles.Pitch;
            A.Gear[0]={2,1,6};A.Shield=56.;A.Kills=2;Alive=21;
            Look.LastEye=0;Look.PrevHeight=A.P.Z;Look.PrevPitch=A.Pitch;Look.PrevYaw=A.Yaw;
            UI.NoHUD=FParse::Param(FCommandLine::Get(),TEXT("TideClean"));
            View(.32);FindPrompt();
        };
        if(Marine)
        {
            auto& Pod=Whales[0];
            V Mid=Pod.Mid,F=Pod.Axis,G=-Side(F)*Pod.Side;
            Time=Pod.Start;
            if(I==0){Time+=7.94;Camera(Mid+G*18.+F*4.6+Z(1.72),Mid+Z(3.),60.);}
            if(I==1){Time+=9.02;Camera(Mid+G*25.-F*11.+Z(3.12),Mid+F*3.+Z(2.84),55.);}
            if(I==2){Time+=10.24;Camera(Mid+G*27.-F*5.+Z(.76),Mid-F*2.+G*10.7+Z(1.07),61.);}
            if(I==3){Time+=18.93;Camera(Mid+G*18.+F*39.+Z(.95),Mid+F*38.+Z(1.62),69.);}
            if(I==4){Time+=23.21;Camera(Mid+G*21.+F*53.+Z(.91),Mid+F*44.+Z(.81),61.);}
            if(I==5){Time+=5.84;Camera(Mid+G*14.-F*5.-Z(6.7),Mid-F*7.-Z(6.31),76.);}
            V Box=Items[Moorings[0]].P;
            V Toward=(-Box).GetSafeNormal2D();V Right=Side(Toward);
            Time=I<6?Time:37.;
            if(I==6)Camera(Flat(Box)-Toward*3.1+Z(.96),Flat(Box)+Z(.44),62.);
            if(I==7)PilotCamera(Flat(Box)-Toward*8.46+Z(.31),Flat(Box)+Z(.04),false);
            if(I==8)PilotCamera(Flat(Box)-Toward*3.24-Z(1.66),Box+Z(.18),true);
            if(I==9)PilotCamera(Box-Toward*2.08+Z(.79),Box,true);
            if(I==10)Camera(Box+Right*.89+Z(.84),Flat(Box)+Right*2.42+Z(.98),99.);
            if(I==11)Camera(Box+Right*4.7+Z(2.12),Box+Z(.33),74.);
            if(I==12)Camera(Box-Right*6.+Z(2.21),Box+Toward*5.+Z(1.31),82.);
            if(I==13){PilotCamera(Flat(Box)-Toward*1.81+Z(.31),Flat(Box)+Z(.47),false);Look.Spray=.87;}
        }
        else
        {
            const double Times[]={-12.8,-4.41,-.43,.37,1.31,1.98,5.91,31.,-4.9,-1.62};
            V P=Sites[0].Pos-Sites[0].Axis*1.75+Z(.4);
            V F=Sites[0].Axis,G=Side(F);
            if(I==0)
            {
                Freight={};Freight.Destination=P;Freight.Axis=F;Freight.Release=68.;
                Freight.Altitude=174.;Freight.Bank=1.;Freight.Released=false;Freight.Announced=true;
                SupplyAt=68.;
            }
            double U=Times[I];Time=68.+U;
            T Carrier=Freight.Pose(Time);
            auto PlaceCamera=[&](V At,V TargetP,double Fov)
            {
                Camera(Carrier.TransformPosition(At),Carrier.TransformPosition(TargetP),Fov);
            };
            if(I==0)PlaceCamera(V(65.,32.,23.),V(0.,0.,-7.),66.);
            if(I==1)PlaceCamera(V(34.,-32.,-16.),V(0.,0.,0.),76.);
            if(I==2)PlaceCamera(V(-8.,7.,-17.),V(1.,0.,-1.),88.);
            if(I==3)
            {
                Resupply();
                PlaceCamera(V(2.,-27.,-10.),V(2.,0.,-3.),79.);
            }
            if(I>=3&&I<=7)FallSupply(Items.Last());
            if(I==4)PlaceCamera(V(-39.,27.,-23.),V(-13.,0.,-9.),78.);
            if(I==5)Camera(Items.Last().P+G*10.-F*7.+Z(1.88),Items.Last().P+Z(4.1),69.);
            if(I==6)Camera(Items.Last().P-G*17.+F*2.+Z(7.92),Items.Last().P+Z(1.51),63.);
            if(I==7)Camera(P-F*6.43+Z(1.23),P+Z(.97),80.);
            if(I>=8)
            {
                Items.Last().Active=false;Freight.Released=false;UI.NoHUD=false;
                A.P=P-F*12.;A.P.Z=P.Z-.4;A.State=EState::Ground;R ToShip=(Carrier.GetTranslation()-(A.P+Z(1.61))).Rotation();
                A.Yaw=I==9?ToShip.Yaw:AngleTo(F);A.Pitch=I==9?ToShip.Pitch-6.:0.;
                A.Eye=1.61;View(.34);UI.Map=I==8;UI.MapX=P.Y/SeaExtent;UI.MapY=-P.X/SeaExtent;
            }
        }
        TestAt=Now;
    }
#if WITH_EDITOR
    if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {TestAt=Now;return;}
#endif
    ++Checks;
    if(Checks<36||Now-TestAt<.46||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*Test,Seed,Marine?Ocean[I]:Delivery[I]);
    FString Path=FPaths::ConvertRelativePathToFull(Root/Title);
    FScreenshotRequest::RequestScreenshot(Path,false,false);
    UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*Look.P.ToString());
    ++TestIndex;Checks=0;
}
}
