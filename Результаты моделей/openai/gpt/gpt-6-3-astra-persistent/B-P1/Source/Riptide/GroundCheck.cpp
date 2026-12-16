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
void FMatch::CheckGround(const FString& Root,double Stamp)
{
    static const TCHAR* Captions[]={
        TEXT("road"),TEXT("pulse"),TEXT("crater"),TEXT("ledge"),TEXT("cover"),
        TEXT("breach"),TEXT("chain"),TEXT("shoulder"),TEXT("floor"),TEXT("canopy"),
        TEXT("bole"),TEXT("clear"),TEXT("beach"),TEXT("pit"),TEXT("rim"),TEXT("lagoon")};
    const int I=TestIndex;
    static V Road,Heading,Tree,Shore;
    if(I>=UE_ARRAY_COUNT(Captions)){FPlatformMisc::RequestExit(false);return;}
    if(!Checks)
    {
        if(I==0)
        {
            double Best=-1.e6;
            for(const auto& Path:Roads)
            {
                for(int N=1;N<Path.Points.Num()-1;++N)
                {
                    V P=Ground(Path.Points[N]);
                    if(P.Z<16.||P.Z>83.||Normal(P).Z<.99)continue;
                    V D=(Path.Points[N+1]-Path.Points[N-1]).GetSafeNormal2D();
                    V P0=Ground(P-D*14.),P1=Ground(P+D*14.);
                    TArray<int32> Near;Collect(P,5.5,Near);
                    if(!Near.IsEmpty()||!Clear(P0+Z(1.71),P1+Z(1.73)))continue;
                    double Grade=Path.Width-FMath::Abs(P1.Z+P0.Z-2.*P.Z);
                    if(Grade>Best){Best=Grade;Road=P;Heading=D;}
                }
            }
            Best=-1.e6;
            double OceanBest=-1.e6;
            for(const auto& Piece:Parts)
            {
                if(Piece.Kind!=EPart::Tree)continue;
                V P=Piece.Pos;
                if(P.Z>6.&&Piece.Slot.Key==TEXT("leaf_palm0"))
                {
                    TArray<int32> Near;Collect(P,8.5,Near);
                    double Grade=Near.Num()+Normal(P).Z*9.+(Normal(P)|Scene.SunDirection);
                    if(Grade>Best&&Clear(Ground(P-Heading*12.)+Z(2.),P-Heading*.9+Z(1.7)))
                    {Best=Grade;Tree=P;}
                }
                if(P.Z>.4&&P.Z<1.6&&Piece.Slot.Key==TEXT("leaf_coastpandanus0"))
                {
                    double Grade=Normal(P).Z+.18*(Normal(P).GetSafeNormal2D()|Scene.SunDirection);
                    if(Grade>OceanBest){OceanBest=Grade;Shore=P;}
                }
            }
        }
        UI={};Look={};Focus=0;Alive=Pilots;
        Plane=V(-4000.,0.,0.); Armed=false; Time=31.;Intro=31.;
        auto& A=Player();
        A=FPilot{};A.State=EState::Out;
        UI.NoHUD=true;Toast={};Prompt.Reset();SubPrompt.Reset();
        for(int J=1;J<Agents.Num();++J)Agents[J].State=EState::Out;
        auto Eye=[&](V At,V Aim,double Fov)
        {
            A.P=At;Look.P=At;Look.Angles=(Aim-At).Rotation();Look.Fov=Fov;
        };
        auto Advance=[&](int Count)
        {
            Dt=1./60.;
            for(int J=0;J<Count;++J){Time+=Dt;Real+=Dt;UpdateWater(false);UpdateFX();UpdateDebris();}
        };
        V F=Heading,S=Side(F);
        if(I<9)
        {
            Eye(Ground(Road-F*12.)+Z(5.36),Road-Z(.31),83.);
            if(I==1){Blast(Road+Z(.29),-1,86.,7.14);Advance(9);}
            if(I==2)Advance(195);
            if(I==3)Eye(Ground(Road-F*6.86)+Z(1.58),Road-Z(.89),85.);
            if(I==4)Eye(Ground(Road)+Z(1.61),Road+F*5.87+Z(.15),86.);
            if(I==5)
            {
                for(int J=1;J<=3;++J)
                {
                    Blast(Ground(Road+F*(J*3.97)+S*(J%2?2.16:-1.64))+Z(.21),-1,83.,7.16);
                    Advance(15);
                }
            }
            if(I==6)Advance(212);
            if(I==5||I==6)Eye(Road-S*15.+F*6.+Z(14.),Road+F*5.-Z(.51),75.);
            if(I==7)Eye(Ground(Road-F*6.-S*3.)+Z(1.83),Road+F*6.-Z(1.7),74.);
            if(I==8)Eye(Ground(Road+F*4.)+Z(1.12),Road+F*10.-Z(.27),90.);
        }
        if(I>=9&&I<=11)
        {
            Eye(Ground(Tree-F*12.)+Z(4.23),Tree+Z(.96),96.);
            if(I==10){Blast(Tree+Z(.24),-1,83.,8.12);Advance(17);}
            if(I==11)Advance(184);
        }
        if(I>=12)
        {
            Eye(Shore-F*11.-S*6.+Z(10.3),Shore,76.);
            if(I==13){Crater(Shore,8.6);Advance(98);}
            if(I==14)
            {
                Advance(104);
                Eye(Ground(Shore-F*8.46)+Z(1.71),Ground(Shore)+Z(1.71),75.);
            }
            if(I==15){Advance(261);Eye(Shore+Z(17.7),Shore,78.);}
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
