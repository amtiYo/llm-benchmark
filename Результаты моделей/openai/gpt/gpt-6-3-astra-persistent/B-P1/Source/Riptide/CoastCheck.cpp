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
void FMatch::CheckCoast(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("fringe"),TEXT("mud"),TEXT("shelter"),TEXT("roots"),TEXT("pandanus"),TEXT("crown"),
        TEXT("branch"),TEXT("fruit"),TEXT("drift"),TEXT("tangle"),TEXT("dune"),TEXT("glories"),
        TEXT("grove"),TEXT("wash"),TEXT("before"),TEXT("breach"),TEXT("after")};
    const int I=TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    auto& A=Player();
    if(!Checks)
    {
        UI={};Look={};Focus=0;Alive=Pilots;FX.Reset();
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        auto Choose=[&](FName Name,bool Group,bool Sunny)
        {
            auto* Poses=Scene.InstanceData.Find(Name);
            if(!Poses||Poses->IsEmpty())return T::Identity;
            double Best=-1.e6;
            T Pick=T::Identity;
            for(int J=0;J<Poses->Num();++J)
            {
                T Here=(*Poses)[J];
                V Base=Here.GetLocation()*.01;
                if(Base.Z< -1.||Base.SizeSquared2D()>1060.*1060.)continue;
                V Down=Normal(Base).GetSafeNormal2D();
                double Score=.37*Hash(J+17)+.25*Here.GetScale3D().Z;
                if(Group)
                {
                    for(auto& Peer:*Poses)
                        if(V::DistSquared2D(Base,Peer.GetLocation()*.01)<23.*23.)Score+=.39;
                }
                else Score+=Normal(Base).Z*.94;
                Score+=(Sunny?1.31:-.86)*(Scene.SunDirection|Down);
                if(Base.Z<.3&&Base.Z>-.1)Score+=.31;
                if(Score>Best){Best=Score;Pick=Here;}
            }
            Pick.ScaleTranslation(.01);
            return Pick;
        };
        auto Eye=[&](V At,V Aim,double Fov)
        {
            At.Z=FMath::Max(At.Z,Height(At)+.24);
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto Position=[&](const T& Pose,double Far,double Up,double Aim,double Yaw,double Fov)
        {
            V Base=Pose.GetLocation();
            V Direct=Dir(AngleTo(Normal(Base))+Yaw);
            V From=Base+Direct*Far;
            From.Z=FMath::Max(.0,Height(From))+Up;
            Eye(From,Base+Z(Aim),Fov);
        };
        if(I==0)Position(Choose(TEXT("leaf_coastmangrove0"),true,true),33.,14.,2.,17.,75.);
        if(I==1)Position(Choose(TEXT("leaf_coastmangrove0"),true,true),19.6,1.56,2.1,17.,54.);
        if(I==2)Position(Choose(TEXT("leaf_coastmangrove1"),true,false),12.8,.75,2.,-29.,71.);
        if(I==3)Position(Choose(TEXT("leaf_coastmangrove0"),false,true),2.71,.66,.82,25.,77.);
        if(I==4)Position(Choose(TEXT("leaf_coastpandanus0"),false,true),9.2,1.61,1.87,33.,74.);
        if(I==5)Position(Choose(TEXT("leaf_coastpandanus1"),false,false),5.72,1.12,2.34,18.,81.);
        if(I==6)Position(Choose(TEXT("leaf_coastpandanus1"),false,true),3.7,1.57,1.59,83.,81.);
        if(I==7)
        {
            T Pose=Choose(TEXT("leaf_coastpandanus0"),false,true);
            Eye(Pose.TransformPosition(V(1.81,-3.5,2.71)),Pose.TransformPosition(V(1.04,.0,2.58)),62.);
        }
        if(I==8)Position(Choose(TEXT("wild_coastwood0"),false,true),4.21,.95,.37,12.,73.);
        if(I==9)Position(Choose(TEXT("wild_coastwood1"),false,false),2.85,.61,.41,18.,78.);
        if(I==10)Position(Choose(TEXT("leaf_coastdune0"),true,true),6.1,1.06,.53,52.,78.);
        if(I==11)Position(Choose(TEXT("leaf_coastdune1"),false,true),1.63,.37,.31,0.,71.);
        if(I==12)Position(Choose(TEXT("leaf_coastpandanus1"),true,true),24.,8.21,2.1,-32.,74.);
        if(I==13)Position(Choose(TEXT("wild_coastwood0"),true,false),8.12,.67,.91,-33.,75.);
        if(I>=14)
        {
            // Fixed site across all three frames even after the slot is erased.
            static T Saved=T::Identity;
            if(I==14)Saved=Choose(TEXT("leaf_coastpandanus0"),true,true);
            if(I==15)Crater(Saved.GetLocation(),8.7);
            Position(Saved,20.,10.3,1.12,12.,69.);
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
