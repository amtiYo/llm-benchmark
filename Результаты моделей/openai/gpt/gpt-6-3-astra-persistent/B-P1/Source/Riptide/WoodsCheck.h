#pragma once
#include "TideWorld.h"
namespace Tide
{
inline void CheckWoods(FMatch& M,const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("island"),TEXT("bay"),TEXT("inland"),TEXT("landing"),TEXT("stand"),TEXT("near"),
        TEXT("path"),TEXT("palm"),TEXT("oak"),TEXT("banyan"),TEXT("mangrove"),TEXT("pandanus"),TEXT("top"),TEXT("shadows")};
    const int I=M.TestIndex;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    if(!M.Checks)
    {
        M.Photo.Free=true;M.UI.NoHUD=true;M.Look={};M.Plane=V(-4000.,0.,0.);
        M.Time=M.Real=M.Intro=17.;
        for(auto& Pilot:M.Agents)Pilot.State=EState::Out;
        const auto& Port=M.Sites[0];
        auto P=[&](double X,double Y,double Deck=.0){return Flat(Port.Pos)+Rot(V(Port.Size+X,Y,Deck),Port.Axis);};
        auto Eye=[&](V At,V Aim,double Lens=89.)
        {
            M.Look.P=At;M.Look.Angles=(Aim-At).Rotation();M.Look.Fov=Lens;
        };
        if(I==0)Eye(V(54.,-173.,307.),V(319.,243.,9.));
        if(I==1)Eye(P(32.,25.,7.92),P(-9.,4.,2.6));
        if(I==2)Eye(V(-519.,-317.,184.),V(175.,181.,84.),54.);
        if(I==3)Eye(P(124.,36.,338.),P(-151.,4.,.9));
        if(I==4)Eye(V(8.,29.,264.),V(323.,-72.,23.),36.);
        if(I==5)Eye(V(-57.,119.,194.),V(-99.,19.,25.),64.);
        if(I==6)Eye(Port.Pos-Port.Axis*21.+Z(1.71),Port.Pos+Port.Axis*24.+Z(1.49));
        if(I>=7)
        {
            const FName Key=I==7?TEXT("leaf_palm1"):I==9?TEXT("leaf_banyan1"):I==10?TEXT("leaf_coastmangrove1"):
                I==11?TEXT("leaf_coastpandanus0"):TEXT("leaf_crown0");
            const auto* Found=M.Scene.InstanceData.Find(Key);
            if(!Found||!Found->Num()){++M.TestIndex;return;}
            double Best=-1.e8;
            V Base,Back;
            for(const auto& Tr:*Found)
            {
                V Ground=Tr.GetTranslation()*.01;
                const V D=Flat(M.Scene.SunDirection).GetSafeNormal();
                double Rank=44.*Tr.GetScale3D().X-M.Height(Ground+D*23.)+Ground.Z-V::Dist2D(Ground,V::ZeroVector)*.011;
                if(Rank>Best){Best=Rank;Base=Ground;Back=D;}
            }
            double Height=I==7?5.:I==9?9.5:I==10?4.7:I==11?3.2:6.;
            const V Aim=Base+Z(Height);
            if(I==12)Eye(Aim+Z(62.)+Back*11.,Aim,41.);
            else if(I==13)Eye(Aim+Back*281.+Z(105.),Aim,12.);
            else Eye(Aim+Back*Height*4.+Z(Height*.45),Aim,54.);
            UE_LOG(LogTemp,Display,TEXT("CHECK tree %s at %s"),*Key.ToString(),*Base.ToString());
        }
        M.TestAt=Stamp;
    }
#if WITH_EDITOR
    if(GShaderCompilingManager&&GShaderCompilingManager->GetNumRemainingJobs()>0)
    {M.TestAt=Stamp;return;}
#endif
    ++M.Checks;
    if(M.Checks<43||Stamp-M.TestAt<.56||FScreenshotRequest::IsScreenshotRequested())return;
    const FString Title=FString::Printf(TEXT("Saved/Tests/%s_%d_%s.png"),*M.Test,M.Seed,Captions[I]);
    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Root/Title),false,false);
    UE_LOG(LogTemp,Display,TEXT("CAPTURE %s / %s"),*Title,*M.Look.P.ToString());
    ++M.TestIndex;M.Checks=0;
}
}
