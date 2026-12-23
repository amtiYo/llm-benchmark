#include "Effects.h"
#include "Raid.h"
#include "Components/SpotLightComponent.h"
#include "../../Art/Arms/ArmEject.inl"

using namespace BW;
namespace GunLight
{
FVector ToWorld(FRaid& R,FVector Offset)
{
    // Match FViewMatrices::WorldToFirstPerson. Muzzle anchors and shell
    // ejection ports are given in camera space before this projection.
    const float Ratio=FMath::Tan(FMath::DegreesToRadians(R.View->FieldOfView*.5f))/
        FMath::Tan(FMath::DegreesToRadians(R.View->FirstPersonFieldOfView*.5f));
    return R.Eye+R.Look.RotateVector(Offset*FVector(1,Ratio,Ratio)*R.View->FirstPersonScale);
}
}
FVector FCombatVisuals::Muzzle(int32 Who,int32 Kind,FVector Location,FVector Direction) const
{
    if(Kind<0 || Kind>=BWGun::HandheldCount || !R->Troops.IsValidIndex(Who)) return Location;
    if(Who==R->Watching)
    {
        if(R->HeldModel==Kind)
            return GunLight::ToWorld(*R,R->Grip.Muzzle);
        return Location+Direction*98-Up(9);
    }
    const auto& Rig=R->Troops[Who].Visual;
    if(Rig.LOD<2 && Rig.Kind==Kind && Rig.Weapon && Rig.Visible && Rig.Weapon->IsVisible())
        return Rig.Weapon->GetComponentTransform().TransformPosition(R->Troops[Who].Bag.Hand().Quiet()?
            FVector(BWFit::Basis(Kind).End,0,0):ArmSpec(Kind).Muzzle);
    return Location+Direction*82-Up(10);
}

void FCombatVisuals::Shot(const FImpulse& Event)
{
    int Who=Event.Who, Kind=Event.Type;
    if(Kind<0 || Kind>=BWGun::Count || FVector::DistSquared(Eye,Event.Pos)>89500.*89500.) return;
    bool InHand=Kind<BWGun::HandheldCount;
    bool Mine=R->Watching==Who && InHand;
    FVector Mouth=Muzzle(Who,Kind,Event.Pos,Event.Normal);
    const auto Aim=Event.Normal;
    const bool Hidden=Mine && R->HeldModel!=Kind;
    bool Large=BWGun::Heavy(Kind);
    static const float FlashSize[]={45,67,39,34,103,63,84,102,109,245,188,82,0,439};
    static_assert(UE_ARRAY_COUNT(FlashSize)==BWGun::Count);
    float Length=FlashSize[Kind]*Range(.84f,1.14f);
    const bool Quiet=InHand && Event.Surface==1;
    if(!Hidden && !Quiet)
        Flashes.Add({Mouth,Aim,Kind,Who,Pick(0,3),Time,Length,Range(0,2*UE_PI),Mine});
    if(FVector::DistSquared(Eye,Mouth)>14500.*14500.) return;
    if(!Quiet) Pulse(Mouth+Aim*(Mine?44:17),Large?.168f:.077f,Mine?3.4f:(Large?13.f:6.f),Mine?204:Length*5.36f+133);
    if(!Hidden)
    {
        const float Size=Length*(Mine?.20f:(Large?.65f:.51f))*(Quiet?.41f:1.f);
        auto& Gas=Puff(ESheet::Fleck,Mouth+Aim*(Size*.48f),Size,Range(.236,.51)*(Large?1.8:1.),Mine?.13f:.26f);
        Gas.Expand=Size*4.1f;
        Gas.Motion=(Aim*Range(114,245)+Toss()*39+Up(93))*(Mine?.45:Large?1.5:1);
        Gas.Soft=Mine?33:5;
        Gas.Damping=4.2;
        Gas.Light=.85f;
        Gas.Hue=FColor(202,204,205);
    }
    if(!InHand || !ArmCaseModel(Kind) || (Hidden && Kind!=BWGun::Bolt) || Brass.Num()>=69 ||
       !R->Troops.IsValidIndex(Who) || FVector::DistSquared(Mouth,Eye)>3280.*3280.) return;
    auto& Shell=Brass.AddDefaulted_GetRef();
    Shell.Model=ArmCaseModel(Kind);
    Shell.Start=Time+ArmEject(Kind,FTransform::Identity).Delay;
    Shell.Life=Range(2.44f,4.35f);
    Shell.Who=Who;
    Shell.Kind=Kind;
}

void FCombatVisuals::Weapons(float Dt)
{
    for(int I=Flashes.Num()-1;I>=0;--I)
    {
        auto& F=Flashes[I];
        bool Large=BWGun::Heavy(F.Kind);
        float Age=Time-F.Born;
        const float K=Age/(Large?.108f:.073f);
        if(K>=1 || (F.Local && R->HeldModel!=F.Kind))
        {
            Flashes.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        FVector P=F.Local?Muzzle(F.Who,F.Kind,F.Point,F.Direction):F.Point;
        FVector Aim=F.Direction;
        float Size=F.Scale;
        if(F.Local)
        {
            Size*=R->View->FirstPersonScale*FMath::Lerp(.84f,1.12f,R->Hands.Aim);
            Aim=R->Look.RotateVector(R->Grip.Body.GetUnitAxis(EAxis::X));
            P+=Aim*.86f;
        }
        FVector To=P-Eye;
        float Distance=To.Size();
        if(!F.Local) Size+=FMath::Min(149.f,Distance*.0021f);
        const float Energy=Large?7.3f:F.Local?3.13f:5.68f;
        float Facing=FMath::Abs(To.GetSafeNormal()|Aim);
        float Flash=FMath::Max(F.Local?.59f:.17f,Ramp(.22f,.97f,Facing));
        float Side=FMath::Max(F.Local?.29f:.13f,1-Ramp(.65f,.995f,Facing));
        float Cell=F.Row*4+FMath::FloorToInt(K*4);
        FVector Normal=(To^Aim).GetSafeNormal();
        if(Normal.IsNearlyZero()) Normal=Above;
        Sprite(ESheet::Muzzle,P+Aim*(.15f*Size),Size,Size,F.Angle,Cell,FColor::White,Flash,Energy);
        Quad(ESheet::Jet,P,Aim*(Size*1.41),Normal*Size,Cell,FColor::White,Side,Energy,0,.13,.5);
        if(F.Local && R->Hands.Aim>.1f && K<.53f)
        {
            const float FlameEffect=R->Hands.Aim*(1-Ramp(.0f,.52f,K));
            Sprite(ESheet::Sparks,P+Aim*3,Size*2.7f,Size*1.67f,.06f,9,
                FColor(255,131,47),.15f*FlameEffect,2.1);
        }
        if(K<.57f)
            Sprite(ESheet::Sparks,P+Aim*.11f*Size,Size*1.38f,Size*1.38f,F.Angle,1,
                FColor(255,154,57),.47f*(1-Ramp(.02f,.57f,K)),F.Local?.73f:2.16f);
    }
    for(const auto& Round:R->Combat.Shots)
    {
        auto* Name=Round.Smoke?BWSupport::World(BWSupport::EAction::Smoke):ArmRoundModel(Round.Kind);
        if(!Name) continue;
        float D=FVector::Dist(Eye,Round.Pos);
        bool Thrown=Round.Kind==BWGun::Frag;
        auto Rotation=Round.Velocity.Rotation();
        if(Thrown)
        {
            Rotation=FRotator(FMath::Min(Round.Life,1.67f)*451,Round.From*117,36+Round.Bounces*17);
            if(Round.Bounces>=6) Rotation.Pitch=82;
        }
        if(D<(Thrown?14200:24700))
            Place(Name,R->Equipment(TEXT("Arm")),FTransform(Rotation,Round.Pos),Thrown);
        if(BWGun::Rocket(Round.Kind))
        {
            FVector Start=Round.Pos-Rotation.Vector()*43;
            Ribbon(Start-Rotation.Vector()*121,Start,31,0,FColor(255,167,51),.83f,6.6f);
            Sprite(ESheet::Sparks,Start,86,86,0,9,FColor(255,211,137),.98f,9);
        }
    }
    for(int I=Brass.Num()-1;I>=0;--I)
    {
        auto& B=Brass[I];
        const float Age=Time-B.Start;
        if(Age<0) continue;
        if(B.Who>=0)
        {
            // Resolve the moving port at the instant of extraction. This keeps
            // the brass on the rifle even when leaving magnification mid-cycle.
            const auto& S=R->Troops[B.Who];
            const auto& Rig=S.Visual;
            const bool Mine=R->Watching==B.Who;
            if(S.Dead || (Mine?R->HeldModel!=B.Kind:!Rig.Weapon || !Rig.Visible || Rig.Kind!=B.Kind || Rig.LOD>=2))
            {
                Brass.RemoveAtSwap(I,1,EAllowShrinking::No);
                continue;
            }
            auto Exit=ArmEject(B.Kind,Mine?R->Grip.Body:Rig.Weapon->GetComponentTransform(),Range(-1,1));
            const FQuat Q=Mine?R->Look.Quaternion():FQuat::Identity;
            B.Point=Mine?GunLight::ToWorld(*R,Exit.Start.GetTranslation()):Exit.Start.GetTranslation();
            B.Spin=Q*Exit.Start.GetRotation();
            B.Motion=S.Motion+Q.RotateVector(Exit.Out)*Range(183,312);
            B.Twist=Toss()*Range(24.f,55.f);
            B.Who=-1;
        }
        if(Age>=B.Life || B.Point.Z< -6 || FVector::DistSquared(Eye,B.Point)>3700*3700)
        {
            Brass.RemoveAtSwap(I,1,EAllowShrinking::No);
            continue;
        }
        if(!B.Rest)
        {
            float Step=FMath::Min(Dt,Age);
            FVector To=B.Point+B.Motion*Step-Up(490*Step*Step);
            B.Motion.Z-=980*Step;
            B.Spin=FQuat(B.Twist.GetSafeNormal(),B.Twist.Size()*Step)*B.Spin;
            FSurfaceHit Hit;
            if(Step>0 && R->Field.Sweep(B.Point,To,Hit,.7f))
            {
                To=Hit.Point+Hit.Normal*.35;
                if(B.Motion.Size()>318 && Hit.Normal.Z>.21 && Age<1.37f)
                    R->Cue(EBeat::Casing,To,Hit.Normal,0,int(Hit.Type),.9f,B.Kind);
                B.Motion=(B.Motion-1.42*(B.Motion|Hit.Normal)*Hit.Normal)*.63;
                B.Twist*=.54f;
                if(B.Motion.Size()<49 || Age>1.49)
                {
                    B.Rest=true;
                    B.Spin=FRotator(0,B.Spin.Rotator().Yaw,0).Quaternion();
                }
            }
            B.Point=To;
        }
        float Reveal=.42f+.58f*Ramp(0,.18f,Age);
        float Fade=1-Ramp(B.Life-.13f,B.Life,Age);
        if(((B.Point-Eye)|Forward) > 0)
            Place(B.Model,R->Equipment(TEXT("Arm")),FTransform(B.Spin,B.Point,FVector(Reveal*Fade)));
    }
}

// The player has one shadow-casting lamp. Nearby operators share three
// further beams. This keeps the cost bounded even on a night drop.
void FRaid::LightsOnWeapons()
{
    const FLinearColor Phosphor(.864f,.956f,1.f);
    struct FBeam { int32 Id=-1; float Dist=MAX_flt; } Beams[4];
    bool Bounce=false;
    for(const auto& S:Troops)
    {
        if(!S.Ready() || !S.Bag.Hand().Illuminated || !(S.Bag.Hand().Parts&BWFit::Light)) continue;
        if(S.Id==Watching && Outcome!=EEnding::Win && Outcome!=EEnding::Out)
        {
            if(HeldModel==S.Bag.Key() || (BWGun::Scoped(S.Bag.Key()) && S.Handling.Shoulder>.6f))
                if(!(S.Handling.Action==EManipulation::Fitting && S.Handling.Target==-4))
                    Beams[0].Id=S.Id;
            continue;
        }
        float D2=FVector::DistSquared(Eye,S.Feet);
        if(D2>6320*6320) continue;
        FBeam Next{S.Id,D2};
        for(int I=1;I<=3;++I) if(Next.Dist<Beams[I].Dist) Swap(Next,Beams[I]);
    }
    for(int I=0;I<4;++I)
    {
        auto*& Lamp=LampRig[I];
        if(Beams[I].Id<0)
        {
            if(Lamp && Lamp->IsVisible()) Lamp->SetVisibility(false);
            continue;
        }
        auto& Op=Troops[Beams[I].Id];
        const auto& Mag=Op.Bag.Hand();
        FVector Dir=Op.Facing.Vector(), P=Op.Eye()+Dir*51-Up(14);
        if(!I)
        {
            Dir=Look.Vector();
            if(HeldModel==Mag.Key)
            {
                P=GunLight::ToWorld(*this,Grip.Body.TransformPosition(PartsPose.Light));
                Dir=Look.RotateVector(Grip.Body.GetUnitAxis(EAxis::X));
            }
            else P=Eye+Dir*36-Up(5);
        }
        else if(Op.Visual.LOD<2 && Op.Visual.Weapon && Op.Visual.Visible)
        {
            auto Pose=BWFit::Pose(Mag.Key,Mag.Parts,Mag.Flip,true);
            auto Basis=Op.Visual.Weapon->GetComponentTransform();
            P=Basis.TransformPosition(Pose.Light);
            Dir=Basis.GetUnitAxis(EAxis::X);
        }
        const float Intensity=FMath::Max(2280.f,Sky.Radiance*3.1f);
        const float Length=2470;
        FSurfaceHit Barrier;
        const FVector Origin=I?Op.Eye():Eye;
        if(Field.Sweep(Origin,P+Dir*9,Barrier,2.1))
            P=Barrier.Point+Barrier.Normal*9;
        if(!Lamp)
        {
            Lamp=MakePart<USpotLightComponent>();
            Lamp->SetLightColor(Phosphor);
            Lamp->SetCastShadows(I==0);
            Lamp->SetAttenuationRadius(Length);
            Lamp->SetInnerConeAngle(6.f);
            Lamp->SetOuterConeAngle(20.f);
            Lamp->SetSourceRadius(1.7f);
            Lamp->SetUseInverseSquaredFalloff(false);
            Lamp->SetLightFalloffExponent(6);
            Lamp->SetIntensity(Intensity);
            Lamp->RegisterComponent();
        }
        const bool Hit=Field.Sweep(P,P+Dir*Length,Barrier,2.f);
        if(!I && Hit && Barrier.Fraction<.41f)
        {
            const auto Scatter=Barrier.Point+Barrier.Normal*35;
            if(!LampBounce) LampBounce=Light(nullptr,Scatter,Phosphor,242,0);
            LampBounce->SetWorldLocation(Scatter);
            LampBounce->SetVisibility(true);
            LampBounce->SetIntensity(.083f*Intensity*(1-Ramp(.17f,.41f,Barrier.Fraction)));
            Bounce=true;
        }
        if(I) Lamp->SetAttenuationRadius(Hit?FMath::Min(Length,Length*Barrier.Fraction+103):Length);
        Lamp->SetWorldLocationAndRotation(P+Dir*2,Dir.Rotation());
        if(!Lamp->IsVisible()) Lamp->SetVisibility(true);
    }
    if(!Bounce && LampBounce && LampBounce->IsVisible()) LampBounce->SetVisibility(false);
}
