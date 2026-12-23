#include "StageSet.h"
#include "Raid.h"
#include "Effects.h"
#include "Components/SpotLightComponent.h"

// Local power has gone out in parts of town. Select lit fixtures using a
// separate stream so changing time of day never moves cars or supplies.
void FStageSet::ShoreLighting()
{
    FRandomStream Lights(Raid->Seed^0x26430a);
    const bool Night=Raid->Sky.Night();
    const float Work=Night?1.f:(Raid->Sky.SkyIndex==1?.46f:.29f);
    const float Energy=Raid->Sky.Radiance*Work;
    for(const auto& Lamp:Lamps)
    {
        if(Night)
        {
            Lamp.Bulb->SetIntensity(Lamp.Bulb->Intensity*4.68f);
            Lamp.Bulb->SetAttenuationRadius(Lamp.Bulb->AttenuationRadius*1.14f);
        }
    }
    for(int32 I=0;I<Pieces.Num();++I)
    {
        const auto& P=Pieces[I];
        if(!P.Stamp.Valid()) continue;
        const auto& Name=Groups[P.Stamp.Batch].Name;
        const bool Road=Name==TEXT("KitLamp");
        const bool Mobile=Name==TEXT("KitLight");
        const bool Flood=Name==TEXT("PortFlood");
        const bool Mast=Name==TEXT("DockMast");
        const bool Tall=Name==TEXT("DockCrane");
        if(!Road && !Mobile && !Flood && !Mast && !Tall)
        {
            if(!Night || (I%7!=2 && I%7!=6) || !Name.StartsWith(TEXT("CasaView"))) continue;
            if(Lights.FRand()>.346f) continue;
            const auto& Face=Pose(P.Stamp);
            const auto Point=Face.TransformPosition({-178,0,227});
            auto Tone=Lights.FRand()<.24f?FLinearColor(.61,.834,1):FLinearColor(1,.479,.173);
            auto* Bulb=Raid->Light(nullptr,Point,Tone,426,Energy*Lights.FRandRange(1.82f,4.1f));
            Lamps.Add({Bulb,I,-1,16630});
            continue;
        }
        const auto& Base=Pose(P.Stamp);
        if(Mast || Tall)
        {
            auto Top=Base.TransformPosition(Mast?FVector(0,0,13289):FVector(-475,0,2877));
            Beacons.Add({Top,FVector::UpVector,FColor(255,24,9),72,I,3});
            continue;
        }
        if(Lights.FRand()<(Road?.19f:.095f)) continue;
        const FVector Socket=Base.TransformPosition(Road?FVector(53,0,498):
            (Flood?FVector(36,0,1519):FVector(-22,0,551)));
        const auto Direction=Base.TransformVectorNoScale(FRotator(Road?-82:Flood?-44:-32,0,0).Vector());
        const FLinearColor Hue=Road?(Lights.FRand()<.896f?FLinearColor(1,.483,.184):FLinearColor(1,.818,.615)):
            (Flood?FLinearColor(.744,.867,1):FLinearColor(.911,.971,1));
        auto* Beam=Raid->MakePart<USpotLightComponent>();
        Beam->SetCastShadows(false);
        Beam->SetRelativeLocationAndRotation(Socket+Direction*7,Direction.Rotation());
        Beam->SetUseInverseSquaredFalloff(false);
        Beam->SetLightFalloffExponent(Road?2.54f:2.f);
        Beam->SetLightColor(Hue);
        Beam->SetAttenuationRadius(Road?1690:Flood?4290:2380);
        Beam->SetIntensity(Energy*(Road?11.2f:Flood?17.9f:13.9f));
        Beam->SetSourceRadius(Road?15:55);
        Beam->SetOuterConeAngle(Road?69:Flood?54:51);
        Beam->SetInnerConeAngle(Road?27:16);
        Beam->RegisterComponent();
        Lamps.Add({Beam,I,-1,Flood?39600.f:27100.f});
        Beacons.Add({Socket,Direction,Hue.ToFColor(false),Road?21.f:Flood?97.f:54.f,I,uint8(Road?0:Flood?2:1)});
    }
}
void FCombatVisuals::HarborLights()
{
    const bool Night=R->Sky.Night();
    const auto& Set=R->Field;
    for(const auto& Fixture:Set.Beacons)
    {
        FVector Delta=Eye-Fixture.Point;
        if(!Set.Sound(Fixture.Socket) || Delta.Dot(Forward)>798) continue;
        const float Dist=Delta.Size();
        if(Dist>158000 || Dist<4) continue;
        const FVector Aim=Delta.GetSafeNormal();
        const float Haze=1.f-BW::Ramp(92800,157000,Dist);
        const float Scale=Night?1.29f:.56f;
        const auto Loc=Fixture.Point+Aim*3.;
        const float Size=FMath::Max(Fixture.Size,Dist*.0031f);
        if(Fixture.Type==3)
        {
            const float Blink=FMath::Fmod(Time+float(Fixture.Socket%11)*.091f,1.93f);
            const float Glow=.13+.87f*(1.f-BW::Ramp(.31,.45,Blink));
            Sprite(ESheet::Sparks,Loc,Size*1.72,Size*1.72,0,3,Fixture.Color,Glow*Haze,Scale*8.f);
            Sprite(ESheet::Sparks,Loc,Size*.57,Size*.57,0,1,Fixture.Color,Glow*Haze,Scale*15.f);
            continue;
        }
        float Sight=BW::Ramp(-.51f,.69f,Aim.Dot(Fixture.Axis));
        float Glow=Scale*Haze*(.08f+.92f*Sight);
        auto Source=Loc+Fixture.Axis*3;
        float Width=Size*(7.6f+R->Squall.Wet*3.f);
        Sprite(ESheet::Sparks,Source,Width,Width,0,3,Fixture.Color,Glow*.73f,5.23f);
        Sprite(ESheet::Sparks,Source,Size*1.36,Size,0,1,Fixture.Color,Glow,8.64f);
        Sprite(ESheet::Sparks,Source,Width*2.17,Width*2.17,0,2,Fixture.Color,Glow*.078f,1.16f);
        if(Fixture.Type==0 || Dist>23100) continue;
        FVector V=Fixture.Axis*(Fixture.Type==2?1611:841);
        auto U=(Aim^Fixture.Axis).GetSafeNormal()*(Fixture.Type==2?483:237);
        Quad(ESheet::Sparks,Source+V*.47,U,V,2,Fixture.Color,
             (.031+.092*R->Squall.Wet)*(.27+.73*Sight),.78f,1.f);
    }
}
