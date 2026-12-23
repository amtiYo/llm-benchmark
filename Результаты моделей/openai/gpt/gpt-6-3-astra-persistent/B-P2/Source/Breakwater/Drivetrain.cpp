#include "Raid.h"
using namespace BW;

namespace MotionRig
{
    // Damped body response, independent of display frame rate. Each axle
    // sees its own suspension travel, while the combined hull carries inertia.
    static void Spring(double& Value,float& Rate,float Target,float Frequency,float Damping,float Dt)
    {
        float Omega=Frequency*6.283185f;
        double Error=Target-Value;
        Rate+=(Error*Omega*Omega-Rate*(2*Damping*Omega))*Dt;
        Value+=Rate*Dt;
    }
    static inline float Incline(double Rise,double Run)
    {
        return FMath::RadiansToDegrees(FMath::Atan2(Rise,Run));
    }
    static float Drive(const FFieldVehicle& V,float Target,float Accel,float Brake,float Friction,float Dt)
    {
        float Speed=V.Speed;
        bool Stop=Target*Speed<0 || FMath::Abs(Speed)>FMath::Abs(Target);
        float Rate=Stop?(Target*Speed<0?Brake:Friction):Accel;
        float Difference=FMath::Clamp(Target-Speed,-Rate*Dt,Rate*Dt);
        return Speed+Difference;
    }
    static float Direction(float V)
    {
        return FMath::Sign(V)*Ramp(10.f,420.f,FMath::Abs(V));
    }
}

void FRaid::GroundDrive(FFieldVehicle& V,const FActions& C,float Dt)
{
    using namespace MotionRig;
    const auto& Data=V.Data();
    const bool Heavy=V.Armored(),Power=V.Active() && !V.Wreck && !V.State.Gunner;
    const bool Brake=Power?C.Brake:!V.Wreck;
    const auto& Cell=Island.Sample(V.Pos);
    float Road=FMath::Max(1-Ramp(278,452,Cell.Road),.89f*Cell.Reserved/255.f);
    float Target=Power?C.Along:0;
    float Top=Data.Max*(.81f+.19f*Road)*(C.Sprint?1.07f:.933f);
    if(Target<0) Top=Data.Reverse;
    if(V.Condition()<.28f) Top*=.72f;
    float Traction=V.Grounded?(.78f+.22f*Road):.046f;
    const bool Tracks=V.Tank(),Quad=V.Quad();
    if(Quad)
    {
        if(Target>=0) Top=Data.Max*(.935f+.065f*Road)*(C.Sprint?1.043f:.895f);
        if(V.Condition()<.28f) Top*=.78f;
        Traction=V.Grounded?.881f+.119f*Road:0.f;
    }
    const float Fault=Ramp(0,.68f,V.TrackFault);
    if(Tracks)
    {
        Traction=V.Grounded?.96f+.04f*Road:0.f;
        Top*=(.957f+.043f*Road)*(1.f-.57f*Fault);
    }
    const float Rain=Squall.Curtain(V.Pos,Time);
    Traction*=1.f-Rain*(Tracks?.046f:Heavy?.085f:.126f);
    float Speed=V.Speed;
    float Ratio=FMath::Abs(Speed)/Data.Max;
    float Drag=62+191*Ratio;
    float Accel=Data.Power*(1.f-.42f*Ratio*Ratio)*Traction*(C.Sprint?1.14f:1.f);
    float Pitch=V.Rotation.Pitch;
    float Hill=FMath::Sin(FMath::DegreesToRadians(Pitch));
    if(V.Grounded && (FMath::Abs(Target)>.02f || FMath::Abs(Speed)>38))
        V.Speed-=(Tracks?516:Heavy?588:697)*Hill*Dt;
    if(Brake)
        V.Speed=FMath::FInterpConstantTo(V.Speed,0.f,Dt,Data.Brakes*Traction);
    else
        V.Speed=Drive(V,V.Throttle*Top,FMath::Max(12.f,Accel),Data.Brakes*Traction,Drag*Traction,Dt);
    if(Brake && FMath::Abs(V.Speed)<6) V.Speed=0;
    V.Speed=FMath::Clamp(V.Speed,-Data.Reverse*1.35f,Data.Max*1.22f);
    // Ackermann-style curvature at low speed. At high speed, cap yaw rate
    // and retain a little lateral inertia, especially on loose shoulders.
    float TurnRate=Quad?108.f:Heavy?56.f:72.f;
    float Wheelbase=Quad?138.f:Heavy?504.f:314.f;
    float Radius=FMath::Tan(FMath::DegreesToRadians(V.Steering*(Quad?25.f:Heavy?27.f:33.f)))/Wheelbase;
    float Yaw=FMath::RadiansToDegrees(V.Speed*Radius);
    float Cap=TurnRate*(1.f-.38f*Ratio)+(Brake?24.f:0);
    if(Quad)
    {
        Cap=TurnRate/(1.f+.000000357f*Speed*Speed)+(Brake?38.f:0.f);
        // Keep useful partial steering even where the speed-dependent
        // slip limit is below the available steering lock.
        Yaw=Cap*FMath::Tanh(Yaw/Cap)*FMath::Lerp(1.f,.26f+.74f*FMath::Abs(V.Steering),Ramp(421,1170,FMath::Abs(Speed)));
        if(C.Brake && Ratio>.36f) V.Slip=FMath::Max(V.Slip,.3f);
    }
    Yaw=FMath::Clamp(Yaw,-Cap,Cap)*Traction;
    if(Tracks)
    {
        // Independent track drive lets the hull counter-rotate from rest.
        // Lateral scrub loads both tracks, including during a neutral turn.
        const float Pivot=1.f-Ramp(46,390,FMath::Abs(V.Speed));
        const float TurnDirection=FMath::Lerp(V.Speed<0?-1.f:1.f,1.f,Pivot);
        const float Command=FMath::Lerp(43.f,32.f,Pivot)*V.Steering*TurnDirection;
        Yaw=Traction*(Command*(1.f-.44f*Ratio)*(1-.67f*Fault)+Fault*V.FaultSide*Direction(V.Speed)*11.f);
        if(Brake || !Power) Yaw=0;
        V.Speed*=1.f-.18f*FMath::Abs(V.Steering)*Dt;
    }
    else if(Heavy && Power && FMath::Abs(Target)<.15f && !Brake)
        Yaw+=V.Steering*(1-Ramp(15,240,FMath::Abs(V.Speed)))*29.f;
    V.YawRate=Approach(V.YawRate,Yaw,Quad?9.12f:Heavy?5.4f:7.8f,Dt);
    V.Rotation.Yaw=FRotator::NormalizeAxis(V.Rotation.Yaw+V.YawRate*Dt);
    FVector X=V.Axis(),Y=Right(X);
    float Drift=V.Velocity|Y;
    float Lateral=FMath::Lerp(6.7f,11.4f,Road)*(Brake?(.34f+.34f*(1.f-Ratio)):1.f);
    V.Lateral=Approach(Drift,0,Lateral*Traction*(1-.18f*Rain),Dt);
    V.Slip=Sat(FMath::Abs(Drift)/500.f+(Brake?Ratio*.84f:0.f));
    V.Velocity=X*V.Speed+Y*V.Lateral;
    FVector Proposed=V.Pos+V.Velocity*Dt;
    Proposed.X=FMath::Clamp(Proposed.X,-113400.,113400.);
    Proposed.Y=FMath::Clamp(Proposed.Y,-113400.,113400.);
    double Length=Quad?69.:Tracks?237.3:(Heavy?252:157);
    double Width=Quad?53.:Tracks?141:(Heavy?122:91);
    float Z[2][2];
    float Highest=-MAX_flt;
    for(int A=0;A<2;++A)
    for(int B=0;B<2;++B)
    {
        FVector Foot(X*(A?Length:-Length)+Y*(B?Width:-Width));
        FVector Q=Proposed+Foot;
        double Current=V.Pos.Z+Hill*(A?Length:-Length)-FMath::Sin(FMath::DegreesToRadians(V.Rotation.Roll))*(B?Width:-Width);
        Z[A][B]=Field.Floor(Q,Quad?16.f:Heavy?32.f:24.f,Current+(Quad?32:Heavy?53:39));
        Highest=FMath::Max(Highest,Z[A][B]);
    }
    float Front=(Z[1][0]+Z[1][1])*.5f,Rear=(Z[0][0]+Z[0][1])*.5f;
    float Left=(Z[0][0]+Z[1][0])*.5f,RightSide=(Z[0][1]+Z[1][1])*.5f;
    float TargetPitch=Incline(Front-Rear,2*Length);
    float Bank=Incline(Left-RightSide,2*Width);
    float Center=Field.Floor(Proposed,51,V.Pos.Z+43);
    float Floor=FMath::Max(Center-(Quad?15:Heavy?37:21),(Front+Rear)*.5f+.18f*FMath::Abs(Z[1][1]+Z[0][0]-Z[1][0]-Z[0][1]));
    if((FMath::Abs(TargetPitch)>37.f && V.Speed*TargetPitch>0) || Floor>V.Pos.Z+65.f)
    {
        FVector N=Island.Normal(Proposed+X*(V.Speed>0?Length:-Length)).GetSafeNormal2D();
        if(N.IsNearlyZero()) N=-X*FMath::Sign(V.Speed);
        Crash(V,N,FMath::Abs(V.Speed)*.59f,Proposed);
        V.Speed*=.1f;
        V.Velocity*=.13;
        V.Pos+=N*FMath::Max(1.f,Dt*85);
        return;
    }
    V.Ground=Floor;
    V.SpeedUp=Approach(V.SpeedUp,(V.Speed-Speed)/Dt,4.7f,Dt);
    float Acceleration=FMath::Clamp(V.SpeedUp/Data.Power,-1.7f,1.05f);
    float Sway=FMath::Clamp(V.YawRate*V.Speed/80000.f,-1.f,1.f);
    if(Tracks) Sway*=.41f;
    float TargetBank=FMath::Clamp(Bank-(Quad?5.2f:Heavy?3.1f:6.4f)*Sway,-38.f,38.f);
    TargetPitch=FMath::Clamp(TargetPitch+(Quad?3.33f:Heavy?1.1f:2.86f)*Acceleration,-38.f,38.f);
    if(V.Grounded || V.Pos.Z-Floor<52)
    {
        Spring(V.Rotation.Pitch,V.PitchRate,TargetPitch,Quad?3.98f:2.77f,Quad?.66f:.81f,Dt);
        Spring(V.Rotation.Roll,V.BankRate,TargetBank,Quad?4.6f:3.83f,.73f,Dt);
    }
    else
    {
        V.Rotation.Pitch-=Dt*(Quad?9.17:6.7);
        V.Rotation.Roll+=Dt*V.BankRate*.2;
    }
    V.Vertical-=(Quad?981:1310)*Dt;
    float Gap=V.Pos.Z-Floor;
    bool Follow=Gap<24 && V.Grounded;
    if(Quad)
    {
        // A light sprung frame can carry its uphill speed past a crest.
        // Match the arm travel before declaring all four wheels airborne.
        Follow=V.Grounded && Gap+V.Vertical*Dt<9.5f;
    }
    if(Follow || V.Pos.Z+V.Vertical*Dt<=Floor)
    {
        if(!V.Grounded && V.Vertical<-401)
        {
            V.Impact=Sat(-V.Vertical/1150);
            if(Quad) V.Ride.Landing=Sat(-V.Vertical/786.f);
            if(V.Vertical<-997) Crash(V,Up(1),-V.Vertical*1.16f,Proposed);
        }
        float Velocity=FMath::Clamp((Floor-float(V.Pos.Z))/Dt,-790.f,780.f);
        if(Quad)
        {
            // Compress around static ride height. Angular response is
            // spring-damped above, the four links take up the remainder.
            const float Recovery=FMath::Clamp((Floor-float(V.Pos.Z))*13.5f,-132.f,158.f);
            const float GradeRate=FMath::Clamp((Front-Rear)*V.Speed/138.f+(RightSide-Left)*V.Lateral/106.f,-1050.f,1050.f);
            V.Vertical=Approach(V.Vertical,GradeRate+Recovery+22.5f,35.f,Dt);
            Proposed.Z=FMath::Clamp(V.Pos.Z+V.Vertical*Dt,double(Floor)-10.5,double(Floor)+9.);
            V.Bob=FMath::Clamp(V.Bob+(Floor-float(Proposed.Z))*.089f,-4.f,4.f);
        }
        else
        {
            V.Vertical=Approach(V.Vertical,Velocity,21,Dt);
            V.Bob=FMath::Clamp(V.Bob+(float(V.Pos.Z)-Floor)*.68f,-16.f,16.f);
            Proposed.Z=Floor;
        }
        V.Grounded=true;
    }
    else
    {
        V.Grounded=false;
        Proposed.Z=V.Pos.Z+V.Vertical*Dt;
    }
    V.Pos=Proposed;
    V.Velocity.Z=V.Vertical;
    V.State.Travel+=V.Speed*Dt;
    float Rugged=(1.f-Road*.73f)*FMath::Min(1.f,Ratio*1.7f);
    V.Bob=Approach(V.Bob,0,13.4f,Dt);
    if(Tracks)
    {
        V.Bob=FMath::Clamp(V.Bob,-3.f,3.f);
        V.Bob+=FMath::Sin(V.State.Travel*(2*UE_PI/BWTank::Shoe))*.26*Ramp(20,433,FMath::Abs(V.Speed));
    }
    if(Quad)
    {
        V.Height=FMath::Max(0.f,float(V.Pos.Z)-Floor);
        auto& Ride=V.Ride;
        float Airborne=V.Grounded?0.f:.95f;
        float Lift=FMath::Max(Airborne,Ramp(345,1640,FMath::Abs(V.Speed))*(C.Sprint?.91f:.49f)*(.96f-.32f*Road));
        Ride.Stand=Approach(Ride.Stand,Power?Lift:0.f,Power?6.7f:10.8f,Dt);
        Ride.Landing=Approach(Ride.Landing,0,9.25f,Dt);
        for(int Corner=0;Corner<4;++Corner)
        {
            double Height=Z[Corner<2?1:0][Corner&1];
            double Hub=V.World(BWQuad::Wheel(Corner)).Z;
            Ride.WheelZ[Corner]=FMath::Clamp(Height+BWQuad::Radius-Hub,-BWQuad::TravelDown,BWQuad::TravelUp);
        }
    }
    V.Isolated={0,Rugged*.55*FMath::Sin(V.State.Travel*.041),V.Bob+Rugged*.67*FMath::Sin(V.State.Travel*.078)};
    if(Quad) V.Isolated*=.47;
    if(V.Pos.Z<-96)
    {
        V.Sinking=true;
        if(V.Active()) Leave(Troops[V.Driver]);
        V.Speed=Approach(V.Speed,0,2.5f,Dt);
    }
    if(!V.Active() && V.Grounded && V.Engine<.01f && FMath::Abs(V.Speed)<2.f && FMath::Abs(V.Lateral)<1.f && V.Impact<.02f)
    {
        V.Sleep=true;
        V.Speed=V.Lateral=V.Vertical=0;
        V.Velocity=FVector::ZeroVector;
    }
}

void FRaid::MarineDrive(FFieldVehicle& V,const FActions& C,float Dt)
{
    using namespace MotionRig;
    const auto& Data=V.Data();
    const FVector P=V.Pos;
    bool Power=V.Active() && !V.Wreck;
    float Speed=V.Speed;
    float Top=(V.Throttle>=0?Data.Max:Data.Reverse)*(C.Sprint?1.13f:1.f);
    if(V.Condition()<.24f) Top*=.6f;
    float Target=(Power && !C.Brake)?V.Throttle*Top:0;
    float Drag=(C.Brake?640.f:85.f)+FMath::Abs(Speed)*.213f;
    V.Speed=Drive(V,Target,Data.Power,Data.Brakes,Drag,Dt);
    float Fraction=FMath::Clamp(FMath::Abs(V.Speed)/Data.Max,0.f,1.13f);
    float Rudder=V.Steering*(46.f*Direction(V.Speed)*(1.f-.31f*Fraction)+(FMath::Abs(V.Speed)<200.f?7.f:0.f));
    if(V.Jet())
    {
        Rudder*=.746f;
        // A small differential thrust still turns the bow in reverse.
        Rudder+=V.Steering*V.Engine*14.1f*Ramp(325,0,FMath::Abs(V.Speed));
        V.State.Rotor=FMath::Fmod(V.State.Rotor+V.Engine*Dt*2.503,2.*PI);
    }
    V.YawRate=Approach(V.YawRate,Rudder,V.Jet()?2.64f:3.57f,Dt);
    V.Rotation.Yaw=FRotator::NormalizeAxis(V.Rotation.Yaw+Dt*V.YawRate);
    auto X=V.Axis(),Y=Right(X);
    V.Lateral=Approach(V.Velocity|Y,0,2.86f,Dt);
    V.Velocity=X*V.Speed+Y*V.Lateral;
    auto Q=V.Pos+V.Velocity*Dt;
    const float Waterline=V.Jet()?534:336;
    const float Chine=V.Jet()?176:114;
    auto Bow=Q+X*Waterline;
    auto Stern=Q-X*Waterline;
    float Z1=FIsland::Swell(Bow,Time),Z2=FIsland::Swell(Stern,Time);
    float Z3=FIsland::Swell(Q-Y*Chine,Time),Z4=FIsland::Swell(Q+Y*Chine,Time);
    float Planing=Ramp(369,1680,FMath::Abs(V.Speed));
    float Lift=Planing*(V.Jet()?25:22);
    float Z=FIsland::Swell(Q,Time)*.44f+(Z1+Z2)*.28f+Lift;
    float Depth=FMath::Max3(Island.Ground(Bow),Island.Ground(Stern),Island.Ground(Q));
    V.Ground=Depth;
    if(Depth>(V.Jet()?-77:-41) && !V.Wreck && V.Velocity.SizeSquared2D()>1)
    {
        float Before=FMath::Max3(Island.Ground(P+X*Waterline),Island.Ground(P-X*Waterline),Island.Ground(P));
        if(Depth>Before+.01f)
        {
            Crash(V,-V.Velocity.GetSafeNormal2D(),FMath::Abs(V.Speed)*.68f,Q);
            Q=V.Pos;
            V.Speed*=-.074f;
            V.Velocity*=-.074f;
        }
    }
    if(V.Wreck)
    {
        float Sink=Ramp(.45f,V.Jet()?32.f:18.f,Time-V.LostAt);
        Z=FMath::Max(Z-Sink*(V.Jet()?738.f:374.f),Depth+23);
        if(Sink>=1) {V.Sleep=true;V.Sinking=true;}
    }
    float SpeedRise=(V.Speed-Speed)/Dt;
    float Pitch=Incline(Z1-Z2,2*Waterline)+Planing*(V.Jet()?2.97f:4.f)+FMath::Clamp(SpeedRise*.0038f,-2.f,4.f);
    float Roll=Incline(Z3-Z4,2*Chine)+V.YawRate*V.Speed*(V.Jet()?.000109f:.00016f)+FMath::Sin(Time*.88+V.Id)*1.3;
    if(V.Wreck) Roll+=Ramp(0,9,Time-V.LostAt)*(V.Jet()?9.f:27.f);
    Spring(V.Rotation.Pitch,V.PitchRate,Pitch,2.51f,.72f,Dt);
    Spring(V.Rotation.Roll,V.BankRate,Roll,2.29f,.83f,Dt);
    double Level=V.Pos.Z;
    Spring(Level,V.Vertical,Z,2.56f,.71f,Dt);
    V.Pos=FVector(Q.X,Q.Y,Level);
    V.Velocity.Z=V.Vertical;
    V.Isolated={0,0,Fraction*1.16*FMath::Sin(Time*23)};
}

void FRaid::RotorDrive(FFieldVehicle& V,const FActions& C,float Dt)
{
    using namespace MotionRig;
    bool Power=V.Active() && !V.Wreck;
    FVector X=V.Axis(),Y=Right(X);
    V.State.Rotor+=Dt*V.Engine*35.1;
    double Alt=V.Pos.Z;
    double Ground=FMath::Max(0.,Field.Floor(V.Pos,65,Alt+49));
    V.Ground=Ground;
    V.Height=FMath::Max(0.,Alt-Ground);
    bool AtRest=V.Height<2 && V.Vertical<=0;
    double Yaw=Power?Troops[V.Driver].Facing.Yaw:V.Rotation.Yaw;
    float Error=Angle(V.Rotation.Yaw,Yaw);
    float TargetYaw=FMath::Clamp(Error*3.1f,-81.f,81.f)*(AtRest?.48f:1.f);
    V.YawRate=Approach(V.YawRate,Power?TargetYaw:V.Wreck?87.f:0.f,6.52f,Dt);
    V.Rotation.Yaw=FRotator::NormalizeAxis(V.Rotation.Yaw+V.YawRate*Dt);
    V.Climb=Approach(V.Climb,Power?C.Raise:0,4.95f,Dt);
    float Lift=Ramp(.44f,.98f,V.Engine);
    float Thrust=Power?FMath::Lerp(V.Climb*(V.Climb>0?1112.f:813.f),-438.f,Ramp(26600,30000,Alt)):0;
    if(AtRest && Thrust<0) Thrust=0;
    if(Power)
    {
        if(Thrust<0 && V.Height<560) Thrust=FMath::Max(Thrust,-167.f-V.Height*.71f);
        V.Vertical=FMath::FInterpConstantTo(V.Vertical,Thrust,Dt,1080*Lift);
        V.Vertical-=982.f*Dt*(1.f-Lift);
    }
    else V.Vertical=FMath::Max(V.Vertical-Dt*(V.Wreck?985.f:751.f),-4640.f);
    V.Vertical=FMath::Clamp(V.Vertical,-4640.f,1320.f);
    bool Lifting=AtRest && Thrust>0 && V.Vertical>0;
    bool Moving=Power && (!AtRest || Lifting);
    float Forward=Moving?V.Throttle:0;
    float Lateral=Moving?V.Steering:0;
    float Cap=C.Sprint?1.f:.82f;
    FVector Desired=X*(Forward*(Forward>0?V.Data().Max*Cap:V.Data().Reverse))+Y*(Lateral*1510);
    float Response=AtRest?6.7:(Power?1.08:.29);
    FVector Flat(V.Velocity.X,V.Velocity.Y,0);
    FVector Change=(Desired-Flat)*Response;
    Change=Change.GetClampedToMaxSize(AtRest?2300:Power?1140:585);
    Flat+=Change*Dt;
    V.Velocity=Flat+Up(V.Vertical);
    V.Speed=Flat|X;
    V.Lateral=Flat|Y;
    float Pitch=-Forward*10.4f-FMath::Clamp(float(Change|X)*.0046f,-6.f,6.f);
    float Roll=Lateral*15.2f+FMath::Clamp(float(Change|Y)*.0085f,-8.f,8.f)+V.YawRate*.09f;
    if(AtRest && !Lifting)
    {
        auto FloorN=Island.Normal(V.Pos);
        if(Alt-Island.Ground(V.Pos)<47)
        {
            Pitch=Incline(-(FloorN|X),FloorN.Z);
            Roll=Incline(FloorN|Y,FloorN.Z);
        }
        else Pitch=Roll=0;
        if(V.Wreck) {Roll=17;Pitch=-5;}
    }
    else if(!Power){ Roll=V.Wreck?39:19; Pitch=V.Wreck?-28:-12; }
    Spring(V.Rotation.Pitch,V.PitchRate,Pitch,1.37f,.87f,Dt);
    Spring(V.Rotation.Roll,V.BankRate,Roll,1.83f,.82f,Dt);
    FVector Q=V.Pos+V.Velocity*Dt;
    Ground=FMath::Max(0.,Field.Floor(Q,85,Alt+32));
    V.Grounded=Q.Z<=Ground && V.Vertical<=0;
    if(V.Grounded)
    {
        Q.Z=Ground;
        float VerticalImpact=-V.Vertical;
        V.Vertical=V.Velocity.Z=0;
        if(!AtRest && (VerticalImpact>276 || Flat.Size2D()>1210))
            Crash(V,Up(1),FMath::Max(VerticalImpact*1.71f,float(Flat.Size2D()*.8f)),Q);
        if(Ground<=1 && Island.Ground(Q)<-113)
        {
            V.Sinking=true;
            if(!V.Wreck) HurtHull(V.Id,914,-1,Q,EDeath::Crash);
            Q.Z=-76;
        }
        if(!V.Active() && V.Engine<.02f && Flat.Size2D()<7)
        {
            V.Sleep=true;
            V.Velocity=FVector::ZeroVector;
        }
    }
    V.Pos=Q;
    V.Height=FMath::Max(0.,Q.Z-Ground);
    V.Isolated=FVector(.188*FMath::Sin(Time*37),.19*FMath::Cos(Time*39),.37*FMath::Sin(Time*54))*V.Engine;
}
