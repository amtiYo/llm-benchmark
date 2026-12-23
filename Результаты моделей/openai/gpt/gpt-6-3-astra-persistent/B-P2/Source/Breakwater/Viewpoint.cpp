#include "Raid.h"
using namespace BW;

void FRaid::SetCamera(FVector P,FRotator A,float FOV,float NearFOV)
{
    Eye=P;
    Look=A;
    Lens.Position=Eye;
    Lens.Current=Look;
    View->SetFieldOfView(FOV);
    View->SetFirstPersonFieldOfView(NearFOV);
}

void FRaid::FirstPerson()
{
    auto& S=Subject();
    auto& H=S.Handling;
    const auto& C=S.Input;
    const float Dt=Frame;
    const float Time0=Time;
    const float Jitter=FMath::Sin(35.3f*Time0)+FMath::Sin(47.7f*Time0)*.62f;
    const float Buzz=FMath::Sin(27.4f*Time0)+FMath::Sin(35.2f*Time0)*.34f;
    float Shake=Lens.ShakePower*Lens.Shake;
    Lens.Shake=Dec(Lens.Shake,Dt);
    Lens.Landing=Approach(Lens.Landing,0,9,Dt);
    if(Fleet.Valid(S.Vehicle))
    {
        DriverView(Fleet[S.Vehicle],S);
        return;
    }
    float Punch=Lens.Landing;
    const float Left=FMath::Sin(S.Step);
    const float RightFoot=FMath::Cos(S.Step*2);
    FRotator Rotation=S.Facing;
    FVector Pos=S.Eye();
    float FOV=Options.FieldOfView;
    float Near=77.f;
    FGearState Gear;
    Gear.Time=Time;
    Gear.ShortThrow=H.Roll;
    Gear.ThrowHold=H.ThrowHold;
    Gear.Forward=C.Along;
    Gear.Side=C.Across;
    Gear.LookX=Lens.Turn;
    Gear.LookY=Lens.Tilt;
    Gear.Step=S.Step;
    const bool ReachVisor=S.FlippingVisor() && S.Visor<.806f && !S.Downed && S.Climb.Id<0 && !S.Water;
    if(S.Drop==EDescent::Cabin)
    {
        float Step=S.Speed;
        float T=Ship.ExitTime>=0?Sat((Time-Ship.ExitTime)/Ship.ExitLength):0;
        Pos=Ship.Pose.TransformPosition(Ship.CabinPos+
            FVector(.23f*Jitter,.46f*Buzz+Left*Step*2.7f,Step*RightFoot*2.9f+FMath::Sin(Time*1.7f)*.96f+.38*Jitter));
        Rotation.Roll=-Ship.Pose.Rotator().Roll*.7f+1.2f*Step*Left+.1f*Jitter;
        Rotation.Pitch+=.23f*Step*RightFoot+.06f*Buzz+.29f*FMath::Sin(Time*1.41f);
        Rotation.Yaw+=.088f*Jitter;
        FOV+=T*6.f;
        if(!ReachVisor) ShowHands(-1);
    }
    else if(S.Flying())
    {
        bool Chute=S.Drop==EDescent::Chute;
        float T=Chute?S.Deployment:0;
        float Open=Chute?Ramp(.02f,.43f,T)-Ramp(.47f,1.35f,T):0;
        float Speed=FMath::Clamp(float(-S.Motion.Z/5800.),0.f,1.f);
        Pos+=S.Facing.RotateVector(FVector(0,0,-12)) + Up(13*Open);
        Rotation.Roll+=FMath::Sin(Time*1.57)*1.6f-C.Across*3.f-Lens.Turn*5.f;
        Rotation.Pitch+=Open*11.4f+FMath::Cos(Time*2.51)*.65f;
        Rotation.Yaw+=FMath::Sin(Time*2.2)*.5f;
        FOV+=14.f*Speed-Open*3.1f;
        Shake+=Speed*.28f;
        Gear.Mode=Chute?EGearPose::Chute:EGearPose::Fall;
        Gear.Blend=Chute?Ramp(.04f,.46f,T):Ramp(.21f,.82f,S.AirTime);
        if(!ReachVisor) ShowGear(Gear);
    }
    else if(S.Climb.Id>=0)
    {
        const FVector Axis=Field.Ladders[S.Climb.Id].Face;
        float Bob=Sat(FMath::Abs(S.Climb.Speed)/168);
        Rotation.Roll=-Bob*Left*1.65f;
        Rotation.Pitch+=RightFoot*Bob*.83f;
        Pos+=Up(RightFoot*2.7*Bob)+Right(Axis)*(Left*Bob*3);
        ShowHands(-1);
    }
    else
    {
        const auto& Spec=ArmSpec(S.Bag.Key());
        float Aim=Ease(H.Shoulder);
        float Weight=(1-Aim*.88f);
        const auto& Stance=S.Posture;
        float Walk=S.Speed*(S.Grounded?1.f:0.f)*(1-Stance.Skid)*(1-Stance.Prone);
        Rotation.Pitch+=Lens.Pitch+Jitter*Shake*.6f+Punch*1.47f;
        Rotation.Yaw+=Lens.Yaw+Buzz*Shake*.43f;
        Rotation.Roll=-S.Lean*8.6f+Walk*Left*Weight*(.46f+.34f*S.Run)-Lens.Turn*.63f*Weight+Lens.Roll;
        Pos+=Up(S.VerticalBob-10*Punch+(1.6f+S.Run)*RightFoot*Walk*Weight);
        Pos+=Right(East(S.Facing.Yaw))*(Left*Walk*Weight*2.25f);
        if(Stance.Skid>0)
        {
            float Rattle=FMath::Sin(56.13f*Stance.Slide-.67f);
            Rotation.Roll+=Stance.Skid*(4.03f+.49f*Rattle)*Weight;
            Rotation.Pitch+=(Rattle*.174f+FMath::Cos(12.73f*Stance.Slide)*.76f)*Stance.Skid*Weight;
            FOV+=2.6f*Stance.Skid;
        }
        if(Stance.Prone>0)
        {
            float Elbow=Stance.Crawl*Stance.Prone*Weight;
            float Pull=FMath::Cos(2*Stance.Stride-.33f);
            Pos+=Up(1.71*Pull*Elbow)+Right(East(S.Facing.Yaw))*(FMath::Sin(Stance.Stride)*Elbow*1.93);
            Rotation.Roll+=Elbow*FMath::Sin(Stance.Stride)*2.1f;
            Rotation.Pitch+=.67f*Elbow*Pull;
        }
        const bool GlassSight=BWGun::Telescopic(S.Bag.Key());
        const auto& Mag=S.Bag.Hand();
        const bool Mounting=H.Action==EManipulation::Fitting;
        float Narrow=Mag.Flip>0?BWFit::Pose(Mag.Key,Mag.Parts,Mag.Flip,false).Fov:Spec.ADSFov;
        if(GlassSight)
        {
            const bool Bolt=S.Bag.Key()==BWGun::Bolt;
            Narrow=FMath::Lerp(Bolt?28.f:45.f,Narrow,Lens.Power);
        }
        // Keep the eye behind the ocular until the reticle is visible.
        float Zoom=GlassSight?Ramp(.366f,.973f,H.Shoulder):Aim;
        FOV=FMath::Lerp(FOV+S.Run*4.6f,Narrow,Zoom);
        Near=FMath::Lerp(77.f,GlassSight?34.f:FMath::Lerp(Spec.ADSFov,17.f,Ramp(.41f,.886f,Mag.Flip)),Aim);
        if(S.Water)
        {
            Pos.Z=FMath::Max(FIsland::Swell(S.Feet,Time)+16.,Pos.Z+4.4*FMath::Sin(S.Step));
            Gear.Mode=EGearPose::Swim;
            Gear.Blend=S.Swimming;
            ShowGear(Gear);
        }
        else if(ReachVisor)
        {
            FOV=Options.FieldOfView;
            Rotation.Pitch+=1.3f*FMath::Sin(S.Visor*4.18f);
        }
        else if(Lens.Glass>0 && !S.Id)
        {
            FOV=FMath::Lerp(FOV,17.f,Ramp(.661f,.98f,Lens.Glass));
            Near=77.f;
            Gear.Mode=EGearPose::Glasses;
            Gear.Blend=Lens.Glass;
            if(Lens.Glass<.83f) ShowGear(Gear);
            else ShowHands(-1);
        }
        else if(H.Action==EManipulation::Pack || (H.Action==EManipulation::Throw && H.Target==0))
        {
            Gear.Phase=H.Phase();
            Gear.Blend=1;
            const auto PropPose=BWSupport::Pose(BWSupport::EAction(H.Target),Gear);
            HoldProp(64+H.Target,PropPose.Mesh,PropPose.Local);
        }
        else if(H.Action==EManipulation::Vault || H.Action==EManipulation::Plate || H.Action==EManipulation::Throw ||
            H.Action==EManipulation::Heal || H.Action==EManipulation::Radio)
        {
            if(H.Action==EManipulation::Vault) Gear.Mode=EGearPose::Vault;
            if(H.Action==EManipulation::Plate) Gear.Mode=EGearPose::Plate;
            if(H.Action==EManipulation::Heal) Gear.Mode=EGearPose::Med;
            if(H.Action==EManipulation::Throw) Gear.Mode=EGearPose::Throw;
            if(H.Action==EManipulation::Radio) Gear.Mode=EGearPose::Radio;
            Gear.Phase=H.Phase();
            ShowGear(Gear);
        }
        else
        {
            Hands.Time=Time;
            Hands.Aim=Aim;
            Hands.Sprint=Mounting?0:S.Run;
            Hands.Shot=H.LastShot;
            Hands.Lower=FMath::Max(H.Raise,S.FlippingVisor()?1.f:0.f);
            Hands.Step=S.Step;
            Hands.Walk=S.Speed;
            Hands.Side=Approach(Hands.Side,C.Across,13,Dt);
            Hands.LookX=Lens.Turn;
            Hands.LookY=Lens.Tilt;
            Hands.Impact=Punch;
            Hands.Air=Approach(Hands.Air,S.Grounded?0.f:1.f,9,Dt);
            Hands.Inspect=H.Action==EManipulation::Inspect?H.Phase():0;
            Hands.Reload=H.Action==EManipulation::Reload?H.Phase():0;
            Hands.Kick=H.Bloom;
            Hands.bEmpty=S.Bag.Hand().Rounds==0;
            BodyAction.Bash=H.Action==EManipulation::Melee?H.Phase():0;
            BodyAction.bContact=H.Contact;
            BodyAction.Lean=Mounting?0:S.Lean;
            BodyAction.Prone=Stance.Prone;
            BodyAction.Crawl=Stance.Crawl;
            BodyAction.Slide=Stance.Slide;
            BodyAction.Stride=Stance.Stride;
            float Proximity=0;
            if(!Mounting && H.Free() && S.Ready() && Aim<.95f)
            {
                float Reach=(Mag.Quiet()?BWFit::Basis(Mag.Key).End:Spec.Muzzle.X)+33.f;
                FSurfaceHit Barrier;
                FVector P=S.Eye()-Up(10);
                if(Field.Sweep(P,P+Rotation.Vector()*Reach,Barrier,6.f))
                    Proximity=Ramp(.986f,.26f,Barrier.Fraction);
            }
            BodyAction.Wall=Approach(BodyAction.Wall,Proximity,Proximity>BodyAction.Wall?16:12,Dt);
            if(BodyAction.Wall<.001f || Mounting) BodyAction.Wall=0;
            bool Scoped=S.Ready() && H.Shoulder>BWGun::EyeRelief(S.Bag.Key()) && BWGun::Scoped(S.Bag.Key());
            ShowHands(Scoped?-1:S.Bag.Key());
        }
    }
    if(S.Flying() || S.Drop==EDescent::Cabin)
    {
        Rotation.Yaw+=Jitter*Shake*.76f;
        Rotation.Pitch+=Buzz*Shake*.62f;
    }
    if(ReachVisor)
    {
        const auto LensPose=BWNight::Pose(S.Visor);
        Near=LensPose.Fov;
        HoldProp(BWGun::HandheldCount+int(EGearPose::Glasses)+2,LensPose.Mesh,LensPose.Local);
    }
    SetCamera(Pos,Rotation,FOV,Near);
}

// Bias the manual outdoor exposure after moving under cover. Several rays
// over a small solid angle prevent narrow rafters from pumping brightness.
void FRaid::AdaptEyes(float Delta)
{
    if(Time>=Lens.ExposureAt)
    {
        Lens.ExposureAt=Time+.093f;
        const bool InHold=Survey?Test==TEXT("Hold"):Subject().Drop==EDescent::Cabin;
        float Target=InHold?.149f:0;
        if(!InHold && Eye.Z<Island.Ground(Eye)+4390)
        {
            float Roof=0;
            const FVector Ahead=East(Look.Yaw);
            for(int32 I=-1;I<=1;++I)
            {
                if(!Field.Sight(Eye,Eye+Ahead*282+Right(Ahead)*(298*I)+Up(854))) Roof+=.22f;
            }
            if(!Field.Sight(Eye,Eye+Sky.Sun*2610)) Roof+=.16f;
            Target=Roof;
        }
        Lens.ExposureTarget=Target;
    }
    Lens.Adapt=Approach(Lens.Adapt,Lens.ExposureTarget,Lens.ExposureTarget>Lens.Adapt?3.7f:5.7f,Delta);
    auto& PP=View->PostProcessSettings;
    const bool NV=!Survey && Troops.IsValidIndex(Watching) && Subject().Visor>=.806f &&
        Outcome!=EEnding::Win && Outcome!=EEnding::Out;
    const float Grey=Sat(Squall.Cloud*.86f+Squall.Downpour*.164f);
    PP.ColorSaturation=FVector4(1,1,1,NV?0:.92-.056*Grey);
    PP.ColorContrast=FVector4(1,1,1,NV?1.074:1.055-.044*Grey);
    PP.bOverride_ColorGain=PP.bOverride_ColorGamma=NV;
    PP.VignetteIntensity=NV?.53f:.35f;
    if(NV)
    {
        const auto& Operator=Subject();
        const bool Light=Operator.Ready() && Operator.Bag.Hand().Illuminated;
        // White phosphor with a short gain recovery after nearby light.
        const float Clamp=FMath::Max(Squall.Light,Ramp(.284f,.024f,Operator.Handling.LastShot));
        Lens.Intensifier=Approach(Lens.Intensifier,(Light?.72f:0.f)+Clamp*.582f,Clamp>.1f?17.f:6.7f,Delta);
        PP.ColorGain=FVector4(.586,1.197,1.024,1);
        PP.ColorGamma=FVector4(1.068,1.11,1.074,1);
    }
    else Lens.Intensifier=0;
    const float Boost=NV?((Sky.Night()?2.41f:Sky.Dim()?1.51f:1.27f)-Lens.Intensifier):0;
    PP.AutoExposureBias=-Sky.EV+Lens.Adapt+Squall.Exposure+Boost;
}
