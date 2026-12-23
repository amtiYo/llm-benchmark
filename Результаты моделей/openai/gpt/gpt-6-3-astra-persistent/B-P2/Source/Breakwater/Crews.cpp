#include "Raid.h"

using namespace BW;

void FRaid::FleetShot(FFieldVehicle& V,FTrooper& S)
{
    auto& Belt=V.Belt();
    const int32 Key=Belt.Kind;
    const auto& Data=RoundsFor(Key);
    const auto Pose=FleetPose(V.State);
    const FTransform T=V.Pose();
    FVector Origin=T.TransformPosition((Key==BWGun::Coax || (V.Wing() && Key==BWGun::MG && V.Shots%2))?Pose.Aux:Key==BWGun::Pod?Pose.Rockets[V.Shots%2]:Pose.Muzzle);
    FVector Direction=T.TransformVectorNoScale(Pose.Aim);
    FVector Sight=T.TransformPosition(V.Zoom>.42f || V.RemoteSight?Pose.Optic:Pose.Eye);
    if(V.Flying() && V.State.Pitch<-23) Sight=T.TransformPosition(Pose.Optic);
    FContact Aim=Trace(Sight,Sight+Direction*63800,0,S.Id,V.Id);
    if(V.Armored() || V.Jet())
    {
        const auto Root=V.World(V.Jet()?BWInterceptor::Turret()+Up(95):FVector(0,0,V.Tank()?224:253));
        auto Obstruction=Trace(Root,Origin,3.54,S.Id,V.Id);
        if(Obstruction.Blocked) Origin=Obstruction.Pos-Direction*6;
    }
    float Length=FMath::Max(897.f,FVector::Dist(Aim.Pos,Sight));
    FVector Target=Sight+Direction*Length;
    FVector Axis=(Target-Origin).GetSafeNormal();
    float Accuracy=FMath::Lerp(Data.Hip,Data.Tight,V.Zoom);
    Accuracy+=FMath::Abs(V.YawRate)*.002f+V.Slip*.16f;
    if(S.Id || League) Accuracy+=BWGun::Heavy(Key)?.31f:.23f;
    auto AimDir=Dice.VRandCone(Axis,FMath::DegreesToRadians(Accuracy));
    float Scale=(S.Id || League)?(BWGun::Heavy(Key)?.71f:.77f):1.f;
    Ballistic(S.Id,Key,Origin,AimDir,Scale,V.Id);
    V.Wait=FMath::Max(-.012f,V.Wait)+(V.Wing() && Key==BWGun::MG?.0495f:Key==BWGun::Tank?.34f:Data.Cadence);
    V.LastShot=Time;
    ++V.Shots;
    ++S.Shots;
    if(!V.Tank() || Key==BWGun::Tank) V.State.Fire=1;
    --Belt.Loaded;
    if(!Belt.Loaded) Belt.Load();
    if(BWGun::Shell(Key))
    {
        V.PitchRate+=(V.Tank()?32.8f:11.7f)*FMath::Cos(FMath::DegreesToRadians(V.State.Yaw));
        V.BankRate-=(V.Tank()?43.7f:13.8f)*FMath::Sin(FMath::DegreesToRadians(V.State.Yaw));
    }
    if(!S.Id)
    {
        Lens.Shake=V.Tank() && Key==BWGun::Tank?.436f:BWGun::Shell(Key)?.251f:Key==BWGun::Pod?.178f:.096f;
        Lens.ShakePower=BWGun::Shell(Key)?1.92f:Key==BWGun::Pod?1.24f:.87f;
        Lens.Roll=Dice.FRandRange(-.74f,.74f)*(BWGun::Shell(Key)?1.f:.48f);
    }
}

void FRaid::FireControl(FFieldVehicle& V,FTrooper& S,float Dt)
{
    const FActions& C=S.Input;
    bool Human=!S.Id && !League;
    bool Driver=!V.CanFire();
    if(C.Camera && Human) V.Chase=!V.Chase;
    if(C.Bash || C.Switch || C.Slot>=0)
    {
        bool Change=false;
        if(V.Kind()==MotorJeep)
        {
            bool Now=C.Slot>=0?C.Slot==1:!V.State.Gunner;
            Change=Now!=V.State.Gunner;
            V.State.Gunner=Now;
            Driver=!Now;
        }
        else if(V.Data().Second>=0)
        {
            int32 Next=C.Slot>=0?C.Slot:1-V.Weapon;
            Change=V.Weapon!=Next;
            V.Weapon=Next;
        }
        if(Change)
        {
            Cue(EBeat::Belt,V.Pos,V.Axis(),S.Id,V.Belt().Kind);
            V.Wait=FMath::Max(V.Wait,Driver?.29f:.49f);
            V.Zoom=0;
        }
    }
    V.Zoom=Approach(V.Zoom,C.Aim?1.f:0.f,18,Dt);
    if(C.Turn || C.Tilt) V.LastLook=Time;
    if(V.Boat() && C.Pan && Human)
    {
        S.Facing.Yaw=Turn(S.Facing.Yaw,V.Rotation.Yaw,266*Dt);
        S.Facing.Pitch=Approach(S.Facing.Pitch,V.Rotation.Pitch+2,12,Dt);
    }
    if(Driver && Human && Time-V.LastLook>.82 && !C.Aim && !C.Pan)
    {
        float Blend=Ramp(25,590,FMath::Abs(V.Speed));
        S.Facing.Yaw+=Angle(S.Facing.Yaw,V.Rotation.Yaw)*FMath::Min(1.f,Dt*3.1f*Blend);
        S.Facing.Pitch=Approach(S.Facing.Pitch,V.Rotation.Pitch-(V.Quad()?7.f:5.f),1.98f*Blend,Dt);
    }
    const auto& Spec=FleetSpec(V.Kind());
    FRotator Desired=V.Rotation.UnrotateVector(S.Facing.Vector()).Rotation();
    float MaxYaw=Driver && !V.Quad()?121:Spec.MaxYaw;
    float Yaw=FMath::Clamp(float(Desired.Yaw),-MaxYaw,MaxYaw);
    float MinPitch=Driver && !V.Quad()?-57:Spec.MinPitch,MaxPitch=Driver && !V.Quad()?42:Spec.MaxPitch;
    float Pitch=FMath::Clamp(float(Desired.Pitch),MinPitch,MaxPitch);
    float MaxTurn=V.Tank()?57.f:V.Armored()?133.f:V.Jet()?114.f:V.Boat()?201.f:V.Flying()?181.f:380.f;
    V.State.Yaw=FRotator::NormalizeAxis(Turn(V.State.Yaw,Yaw,MaxTurn*Dt));
    V.State.Pitch=Turn(V.State.Pitch,Pitch,(V.Tank()?32.f:MaxTurn)*Dt);
    V.Traverse=FMath::Abs(Angle(V.State.Yaw,Yaw))+FMath::Abs(Angle(V.State.Pitch,Pitch));
    if(V.Wing()) S.Facing=FRotator(V.Rotation.Pitch,V.Rotation.Yaw,0);
    else if(Human)
    {
        // Keep a little look-ahead in a helicopter to continue a turn.
        // On fixed arcs, shed excess mouse travel as soon as the stop is hit.
        float Limit=V.Flying()?86.f:MaxYaw;
        Desired.Yaw=FMath::Clamp(Desired.Yaw,-double(Limit),double(Limit));
        Desired.Pitch=Pitch;
        S.Facing=V.Rotation.RotateVector(Desired.Vector()).Rotation();
    }
    if(V.Jet())
    {
        // Keep the helm camera stable near a pillar. Slide to the remote
        // housing only once the sight line would actually be obscured.
        if(BWInterceptor::UseSight(V.State)) {V.RemoteSight=true;V.SeatAt=Time+.17f;}
        if(V.RemoteSight && V.State.Yaw>=-6 && V.State.Yaw<11.2 && V.State.Pitch>-.38 && V.State.Pitch<6 && Time>=V.SeatAt)
            V.RemoteSight=false;
    }
    else if(V.Kind()==MotorBoat || V.Kind()==MotorHeli)
    {
        const float LimitDown=V.Flying()?-15:-7;
        if((C.Fire || C.Trigger) && V.State.Pitch<LimitDown) { V.RemoteSight=true;V.SeatAt=Time+.35f; }
        else if(!C.Fire && Time>V.SeatAt && V.State.Pitch>LimitDown+2.3f) V.RemoteSight=false;
    }
    if(!V.CanFire()) return;
    if(C.Reload) V.Belt().Load();
    if(C.Trigger) V.TriggerUntil=Time+.084f;
    if(!(C.Fire || V.TriggerUntil>Time) || V.Wait>0 || V.Belt().Refit>0) return;
    V.TriggerUntil=0;
    if(V.Belt().Loaded<=0)
    {
        if(C.Trigger) Cue(EBeat::Dry,V.Center(),V.Axis(),S.Id,V.Belt().Kind);
        V.Belt().Load();
        return;
    }
    FleetShot(V,S);
}

void FRaid::FleetStep(float Dt)
{
    for(auto& V:Fleet.List)
    {
        if(V.Sleep && !V.Active()) continue;
        if(!V.Active() && V.Boat() && !V.Wreck && FMath::Abs(V.Speed)<1 && Time<V.NextStep) continue;
        float Step=Dt;
        if(!V.Active() && V.Boat() && !V.Wreck && FMath::Abs(V.Speed)<1 && FVector::DistSquared(Eye,V.Pos)>12100.*12100.)
        {
            Step=.062f;
            V.NextStep=Time+Step;
        }
        FActions C;
        if(V.Active())
        {
            FTrooper& S=Troops[V.Driver];
            if(S.Dead) { Leave(S,true); continue; }
            if(S.Id || League) Pilot(S,V,Dt);
            if(S.Input.Use && Time-V.LastUsed>.23f) Leave(S);
            if(V.Active()) C=S.Input;
            S.Stun=Dec(S.Stun,Dt);
            S.Suppress=Dec(S.Suppress,Dt);
        }
        V.Impact=Dec(V.Impact,Step*3.5);
        V.TrackFault=Dec(V.TrackFault,Step);
        V.Wait=FMath::Max(-.015f,V.Wait-Step);
        for(auto& Belt:V.Belts) Belt.Step(Step);
        bool Running=V.Active() && !V.Wreck;
        V.Engine=Approach(V.Engine,Running?1.f:0.f,V.Flying()?(Running?1.73f:1.04f):(Running?6.6f:3.71f),Step);
        bool Drive=Running && !V.State.Gunner;
        if(!V.Wing()) V.Steering=Approach(V.Steering,Drive?C.Across:0.f,V.Flying()?4.33f:(C.Across?5.8f:9.41f),Step);
        if(!V.Wing()) V.Throttle=Approach(V.Throttle,Drive?C.Along:0.f,V.Flying()?4.57f:8.3f,Step);
        V.State.Fire=Dec(V.State.Fire,Step*(V.Tank()?2.14f:BWGun::Shell(V.Belt().Kind)?5.f:10.1f));
        double Previous=V.Rotation.Yaw;
        FVector Location=V.Pos;
        if(V.Wing())
        {
            FTransform Origin=V.Pose();
            WingDrive(V,C,Step);
            WingContact(V,Origin,Step);
        }
        else if(V.Flying()) RotorDrive(V,C,Step);
        else if(V.Boat()) MarineDrive(V,C,Step);
        else GroundDrive(V,C,Step);
        if(!V.Wing())
        {
            V.Pos.X=FMath::Clamp(V.Pos.X,-113400.,113400.);
            V.Pos.Y=FMath::Clamp(V.Pos.Y,-113400.,113400.);
        }
        if(Running || V.Velocity.SizeSquared2D()>6 || V.Flying()) ContactHull(V,Location,Step);
        V.State.Steer=V.Quad()?V.Steering*FMath::Lerp(1.f,.49f,Ramp(479.f,1775.f,FMath::Abs(V.Speed))):V.Steering;
        V.State.Speed=V.Speed;
        V.State.Throttle=V.Throttle;
        V.State.Lift=V.Climb;
        V.State.Bank=V.Rotation.Roll;
        V.State.Course=V.Rotation.Yaw;
        if(V.Active())
        {
            auto& S=Troops[V.Driver];
            if(!S.Id && !League && (V.Boat() || !V.CanFire()))
                S.Facing.Yaw=FRotator::NormalizeAxis(S.Facing.Yaw+Angle(Previous,V.Rotation.Yaw));
            FireControl(V,S,Dt);
            if(League)
            {
                auto& N=V.Pilot;
                N.Odometer+=FVector::Dist2D(Location,V.Pos);
                if(Island.Sample(V.Pos).Road<=355) N.OnRoad+=Dt;
                if(S.Brain.Sees) N.EngagedSeconds+=Dt;
                if(V.State.Gunner) N.TurretSeconds+=Dt;
                if(C.Along<0) N.ReverseSeconds+=Dt;
                if(FMath::Abs(V.Speed)<95 && !V.State.Gunner) N.IdleSeconds+=Dt;
            }
            if(V.Quad()) S.Feet=V.Sight()-Up(163);
            else if(V.Exposed())
            {
                auto ViewRig=FleetPose(V.State);
                S.Feet=V.World(ViewRig.Eye)-Up(163);
            }
            else S.Feet=V.Center()-Up(97);
            S.Motion=V.Velocity;
            if(Time>V.ReportAt)
            {
                V.ReportAt=Time+1.23f;
                Report(V.Center(),S.Id,V.Flying()?31900.f:(7100.f+FMath::Abs(V.Speed)*5.8f));
            }
        }
    }
}
