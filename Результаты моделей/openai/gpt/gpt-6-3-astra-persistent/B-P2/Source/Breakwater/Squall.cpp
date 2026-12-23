#include "Squall.h"
#include "Raid.h"
#include "Components/SkyLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"

using namespace BW;

void FRaid::BeginStorm()
{
    auto& AirMass=Squall;
    auto& Rand=AirMass.Stream;
    Rand.Initialize(Seed^0x36C6B67);
    AirMass.Demo=Test==TEXT("Monsoon");
    // Most matches keep the initial light. A passing front can arrive
    // mid-game, reach the island during the drop, or trail the last circle.
    bool Develop=Rand.FRand()<.453f;
    AirMass.Active=Develop && (!Testing || Test==TEXT("League"));
    int32 Option=-1;
    if(FParse::Value(FCommandLine::Get(),TEXT("BWStorm="),Option))
    {
        AirMass.Active=Option!=0;
        AirMass.Override=Option;
    }
    if(AirMass.Demo) AirMass.Active=true;
    AirMass.Peak=Rand.FRandRange(86.f,345.f);
    if(Rand.FRand()<.135f) AirMass.Peak=Rand.FRandRange(32.f,106.f);
    FParse::Value(FCommandLine::Get(),TEXT("BWPeak="),AirMass.Peak);
    AirMass.Wind=Rand.FRandRange(.0097f,.0156f);
    AirMass.Axis=East(Rand.FRandRange(-180.f,180.f));
    AirMass.NextFlash=Rand.FRandRange(3.21f,10.36f);
    if(!AirMass.Active) return;
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Squall at %.1fs heading %.0f, speed %.1f m/s"),
         AirMass.Peak,AirMass.Axis.Rotation().Yaw,AirMass.Wind*1000);
}
void FRaid::WeatherStep()
{
    auto& W=Squall;
    if(!W.Active || Time==W.Last) return;
    const float Dt=FMath::Clamp(Time-W.Last,0.f,.1f);
    W.Last=Time;
    W.Position=(Time-W.Peak)*W.Wind;
    const auto Offset=(Eye|W.Axis)*.00001f;
    if(W.Override>=2)
    {
        const float Shift=W.Override==2?0.f:W.Override==3?1.09f:-1.07f;
        W.Position=Offset-Shift;
    }
    if(W.Demo)
    {
        auto Progress=Ramp(50,257,TestFrame);
        W.Axis=East(Island.Sites[6].Heading+151);
        const float Stage=(1-Progress)*2.65f-Ramp(577,864,TestFrame)*2.48f;
        W.Position=(Eye|W.Axis)*.00001-Stage;
    }
    const float D=(Eye|W.Axis)*.00001-W.Position;
    W.Cloud=1.f-Ramp(.291f,1.321f,FMath::Abs(D));
    W.Downpour=W.Curtain(Eye,Time);
    W.Wet=(1.f-Ramp(.13f,.695f,D))*Ramp(-2.87f,-.39f,D);
    W.Strength=Sat((.57f*W.Cloud+.538f*W.Downpour)*(.92f+.092f*FMath::Sin(Time*1.35f)+.067f*FMath::Cos(Time*2.7f)));
    if(Time>=W.CheckAt)
    {
        W.CheckAt=Time+.093f;
        bool Shell=false;
        if(!Survey)
        {
            auto& ViewOp=Subject();
            Shell=ViewOp.Drop==EDescent::Cabin ||
                (Fleet.Valid(ViewOp.Vehicle) && !Fleet[ViewOp.Vehicle].Exposed() && !Fleet[ViewOp.Vehicle].Chase);
        }
        else Shell=Test==TEXT("Hold");
        W.UnderCover=Shell;
        if(!Shell && Eye.Z<Island.Ground(Eye)+4400)
        {
            FSurfaceHit Barrier;
            W.UnderCover=Field.Sweep(Eye,Eye+Up(2560),Barrier) && Barrier.Type!=EStuff::Tree;
        }
    }
    W.Open=Approach(W.Open,W.UnderCover?0.f:1.f,9,Dt);
    if(W.Demo?(TestFrame==269 || TestFrame==428 || TestFrame==543):(Time>=W.NextFlash && W.Cloud>.153f))
    {
        auto& Rand=W.Stream;
        // A single, tapered return stroke with an afterglow. No repeated
        // full-screen flash. The sound travels from the actual impact.
        W.Lightning=Time;
        W.NextFlash=Time+Rand.FRandRange(9.8f,23.2f);
        W.ArcSeed=Rand.RandRange(501,965446);
        W.Charge=Rand.FRandRange(.65f,1.f);
        const float Range=W.Demo?66400.f:Rand.FRandRange(51200.f,148000.f);
        const auto Toward=W.Axis*(D<-.24f?1.f:-1.f);
        float Heading=Toward.Rotation().Yaw+Rand.FRandRange(-76.f,76.f);
        if(W.Demo) Heading=Look.Yaw+(TestFrame==269?8.f:-15.f);
        W.Strike=Eye+East(Heading)*Range;
        W.Strike.Z=FMath::Max(0.f,Island.Ground(W.Strike));
        ++W.Serial;
        if(Testing) UE_LOG(LogTemp,Display,TEXT("Breakwater | Flash %d at %.3f, thunder at %.3f"),W.Serial,Time,Time+Range/34300);
    }
    const float FlashAge=Time-W.Lightning;
    W.Light=W.Charge*Ramp(0,.067f,FlashAge)*FMath::Exp(-5.84f*FlashAge);
    if(W.Light<.002f) W.Light=0;
    W.Exposure=W.Cloud*(Sky.Night()?.583f:Sky.SkyIndex==1?.784f:1.04f)+.19f*W.Downpour;
    if(Time<W.UpdateAt && W.Light==W.LastLight) return;
    W.LastLight=W.Light;
    W.UpdateAt=Time+(W.Cloud>.01f?.043f:.073f);
    const float Cover=W.Cloud;
    const float Rain=W.Downpour;
    const FLinearColor Profile(W.Wet,Rain,Cover);
    const FLinearColor Gale(W.Axis.X,W.Axis.Y,W.Strength);
    const FLinearColor Band(W.Axis.X,W.Axis.Y,W.Position);
    Sky.Sky->SetVectorParameterValue(TEXT("Shower"),Profile);
    Sky.Sky->SetVectorParameterValue(TEXT("Front"),Band);
    Sky.Sky->SetScalarParameterValue(TEXT("Flash"),W.Light);
    if(W.Light>0)
    {
        auto StrikeDir=(W.Strike+Up(37600)-Eye).GetSafeNormal();
        Sky.Sky->SetVectorParameterValue(TEXT("FlareDir"),FLinearColor(StrikeDir));
    }
    Surface(TEXT("CloudShadow"))->SetVectorParameterValue(TEXT("Front"),Band);
    Island.Terrain->SetVectorParameterValue(TEXT("Front"),Band);
    Island.Terrain->SetVectorParameterValue(TEXT("Shower"),Profile);
    Island.Water->SetVectorParameterValue(TEXT("Front"),Band);
    Island.Water->SetVectorParameterValue(TEXT("Shower"),Profile);
    for(auto& SurfacePair:Finishes)
    {
        const auto& Face=SurfacePair.Key;
        const bool Moving=Face.StartsWith(TEXT("Grove:")) || Face.StartsWith(TEXT("Herb:"));
        if(Face.StartsWith(TEXT("Equipment:")) || Face.StartsWith(TEXT("Building:")) || Face.StartsWith(TEXT("Karst:"))
             || Face.StartsWith(TEXT("Masonry:")) || Moving)
        {
            auto Values=Profile;
            if(Face==TEXT("Equipment:Arm")) Values.G=Rain*W.Open;
            SurfacePair.Value->SetVectorParameterValue(TEXT("Shower"),Values);
            if(Moving) SurfacePair.Value->SetVectorParameterValue(TEXT("Gust"),Gale);
        }
    }
    const float Grey=Sat(Cover*.86f+Rain*.164f);
    const auto SunTone=FMath::Lerp(Sky.Hue,FLinearColor(.691f,.787f,.98f),Grey);
    Sky.Key->SetLightColor(SunTone);
    Sky.Key->SetIntensity(Sky.Lux*(1.f-Grey*.923f+W.Light*.098f));
    Sky.Key->SetShadowAmount(1.f-.72f*Cover);
    Sky.Fill->SetIntensity(W.FillFactor*(1.f-Cover*.247f+W.Light*.97f));
    const auto Fill=FMath::Lerp(FLinearColor::White,FLinearColor(.73,.872,1.),Cover*.78f);
    Sky.Fill->SetLightColor(Fill);
    const float Haze=(Sky.Night()?.0055f:.0048f)+.0077f*Cover+.0264f*Rain;
    auto Hue=FMath::Lerp(FLinearColor(.55,.704,.84),FLinearColor(.136,.172,.216),Grey);
    if(Sky.Night()) Hue=FMath::Lerp(FLinearColor(.138,.213,.331),FLinearColor(.036,.073,.131),Grey);
    Sky.Haze->SetFogDensity(Haze);
    Sky.Haze->SetFogInscatteringColor((Hue+FLinearColor(.206,.331,.487)*W.Light)*Sky.Radiance);
    Sky.Haze->SetStartDistance(2200.f-Grey*1730.f);
}
