#include "Effects.h"
#include "Raid.h"
#include "../../Art/Motor/Shipping.inl"
#include "../../Art/Motor/Frigate.inl"

using namespace BW;
void FCombatVisuals::Environment(float Dt)
{
    const bool Dim=R->Sky.Dim();
    const auto& Field=R->Field;
    if(Dim) HarborLights();
    for(const auto& Spin:Field.Rotors)
    {
        if(!Field.Sound(Spin.Piece)) continue;
        const auto& Segment=Field.Pieces[Spin.Piece];
        const auto& Base=Field.Pose(Segment.Stamp);
        const FVector Axis=Base.TransformVectorNoScale(FRotator(-2,Time*Spin.Speed,0).Vector());
        const FVector Lantern=Base.TransformPosition(FVector(0,0,2370))+Axis*73;
        const FVector Offset=Eye-Lantern;
        float Beam=Ramp(.965f,.9995f,Axis|Offset.GetSafeNormal());
        float Width=FMath::Clamp(float(Offset.Size()*.0041),158.f,632.f);
        if(Beam>0 || Dim)
        {
            Sprite(ESheet::Sparks,Lantern,Width*2.7f,Width*2.7f,0,3,FColor(255,235,184),
                (Dim?.23f:.041f)+.68f*Beam,(Dim?3.9f:1.04f)*(1.2f+1.6f*Beam));
            Sprite(ESheet::Sparks,Lantern,Width,Width,0,1,FColor(255,247,205),.14f+Beam,Dim?6:2);
            if(Dim)
                Ribbon(Lantern+Axis*4700,Lantern,680,0,FColor(255,226,149),.087f,.96f);
        }
    }

    // A rotating set of five coastal courses passes through the strait,
    // between the navigation limit and the first fold of distant headlands.
    for(int I=0;I<BWShipping::Count;++I)
    {
        const auto& Vessel=BWShipping::Fleet[I];
        float Course=(R->Seed%360)+I*72.f+Time*(I==2?.27f:.174f);
        float Heading=Course+90.f;
        const FVector Origin=East(Course)*(170000+(I%3)*14900);
        const FTransform Pose(FRotator(0,Heading,0),Origin);
        const auto Ahead=East(Heading);
        Place(Vessel.Body,R->Equipment(TEXT("MotFleet")),Pose);
        FVector Stern=Pose.TransformPosition(Vessel.Stern);
        Quad(ESheet::Wake,Stern+Up(34),Right(Ahead)*Vessel.Beam*4.4,-Ahead*Vessel.Beam*7.9,
            FMath::Fmod(Time*19+I*3,32.f),FColor(181,216,232),.61,.94,0,.5,.08);
        FVector Funnel=Pose.TransformPosition(Vessel.Stack);
        for(int K=0;K<5;++K)
        {
            float T=FMath::Fmod(K*.2f+Time*.124f+.17f*I,1.f);
            float Width=Vessel.Beam*(.56f+T);
            Sprite(ESheet::Fleck,Funnel+(FVector(1132,-360,1386)-Ahead*5300)*T,Width*1.6,Width,
                .37f*I+K+T,4+K%4,FColor(117,134,141),.33f*(1.f-T)*Ramp(0,.15f,T),.26f);
        }
    }
    const auto& Guard=Field.Escort;
    const float Since=Time-Guard.Fire;
    if(Since>=0 && Since<.34f && Guard.Barrel>=0 && Field.Sound(Guard.Barrel))
    {
        auto Weapon=BWFrigate::Pose(Guard.Yaw,Guard.Pitch,0);
        FVector P=Guard.Berth.TransformPosition(Weapon.Muzzle);
        FVector X=Guard.Berth.TransformVectorNoScale(Weapon.Aim);
        if(Since<Dt)
        {
            Pulse(P,.38f,33,3090);
            auto& BurstGas=Puff(ESheet::Fleck,P,526,2.1,.74);
            BurstGas.Expand=1457;
            BurstGas.Motion=X*880+Up(88);
            BurstGas.Damping=1.8;
            BurstGas.Light=.76f;
        }
        Sprite(ESheet::Sparks,P+X*242,1668,1462,.12,9,FColor(255,181,73),1-Ramp(0,.27,Since),17);
        FVector Normal=((P-Eye)^X).GetSafeNormal();
        Quad(ESheet::Jet,P,X*1461,Normal*951,4+FMath::FloorToInt(Since*11.74f),FColor::White,1,16,0,.13,.5);
    }
    if(R->Survey) return;
    Perimeter(Dt);
    AirPatrol(Dt);
    auto& Air=R->Ship;
    const bool Outside=!Air.Visible;
    if((Outside || Air.Open>.29f) && Time<Air.Limit+35)
    {
        FTransform T=Air.Pose;
        for(int Side:{-1,1})
        {
            auto Nav=T.TransformPosition(FVector(-250,Side*1940,310));
            float Peak=FMath::Fmod(Time,1.3f);
            float Blink=(Peak<.067f || (Peak>.13f && Peak<.194f))?1.f:.14f;
            Sprite(ESheet::Sparks,Nav,146,146,0,3,Side==1?FColor(126,255,158):FColor(255,62,33),Blink,Dim?9.f:6.f);
            for(int K=0;K<2;++K)
            {
                auto Engine=T.TransformPosition(K?FVector(100,Side*604,137):FVector(-143,Side*1186,126));
                auto To=Engine-T.GetUnitAxis(EAxis::X)*(8407+K*1610)+Up(113);
                Ribbon(Engine,To,351,0,FColor(79,98,113),.22f,.33f,false);
            }
        }
    }
    if(Time>=2.4 && Time<22)
    for(int I=0;I<2;++I)
    {
        FTransform T=Air.Escort[I];
        FVector Ax=T.GetUnitAxis(EAxis::X);
        for(int Sign:{-1,1})
        {
            auto Jet=T.TransformPosition(FVector(-821,Sign*62,202));
            float Heat=.76f+FMath::Sin(174.f*Time+I+Sign)*.18f;
            Ribbon(Jet-Ax*(223+178*Heat),Jet,182,0,FColor(255,141,69),Heat,3.8f);
            Sprite(ESheet::Sparks,Jet,257,257,0,1,FColor(255,175,102),Heat,7.3);
            auto Tip=T.TransformPosition(FVector(-240,Sign*637,211));
            Ribbon(Tip-Ax*10643+Up(165),Tip,173,0,FColor(235,243,250),.31f,.91f,false);
        }
    }
}
