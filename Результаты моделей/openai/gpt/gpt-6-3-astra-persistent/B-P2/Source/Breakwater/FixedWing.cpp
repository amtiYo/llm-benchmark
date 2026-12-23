#include "Raid.h"

using namespace BW;

// A coordinated, assisted flight model for an island with a very short
// runway. Integrate kinetic energy along the flight path. A turn diverts
// lift sideways, raises the stall speed, and costs induced drag. Inputs
// drive trimmed nose/heading set points, never a camera or position warp.
void FRaid::WingDrive(FFieldVehicle& V,const FActions& C,float Dt)
{
    auto& A=V.WingState;
    const bool Powered=V.Active() && !V.Wreck;
    const bool Human=Powered && !V.Driver && !League;
    bool Down=V.Grounded;
    auto& Motor=V.Data();
    float Speed=FMath::Max(0.f,V.Speed);
    const float Factor=Speed/Motor.Max;
    const float Load=Sat(V.Hull/(.57f*Motor.Integrity));
    const bool LookOut=Human && C.Pan && !C.Aim && !V.Chase;
    if(LookOut)
    {
        A.ScanYaw=FMath::Clamp(A.ScanYaw+C.Turn,-125.f,125.f);
        A.ScanPitch=FMath::Clamp(A.ScanPitch+C.Tilt,-59.f,77.f);
    }
    else
    {
        A.ScanYaw=Approach(A.ScanYaw,0,13,Dt);
        A.ScanPitch=Approach(A.ScanPitch,0,13,Dt);
    }
    if(!Powered)
    {
        A.DeadStick=true;
        V.Throttle=0;
        A.Nose=V.Wreck?-57:-13;
        A.Course=V.Rotation.Yaw+(V.Wreck?64.f:8.f);
    }
    else if(Human)
    {
        // With no input hold the throttle. Holding S at the idle stop
        // puts the aircraft onto its wheel brakes or opens the air brake.
        V.Throttle=Sat(V.Throttle+C.Along*1.04f*Dt);
        if(!LookOut)
        {
            A.Nose+=C.Tilt*.82f;
            A.Course+=C.Turn*.81f;
        }
        A.Nose+=C.Raise*Dt*37.f;
        if(FMath::Abs(C.Across)>.05f || FMath::Abs(C.Lean)>.05f)
            A.Course=V.Rotation.Yaw;
        A.Course=FRotator::NormalizeAxis(V.Rotation.Yaw+FMath::Clamp(Angle(V.Rotation.Yaw,A.Course),-77.f,77.f));
        A.Nose=FMath::Clamp(A.Nose,-62.f,63.f);
        if(Down && Speed<1890 && !C.Raise) A.Nose=Approach(A.Nose,0,3.8,Dt);
    }
    const float Hydraulic=V.Engine*Ramp(.08f,.867f,V.Engine);
    A.Output=Approach(A.Output,V.Throttle*Hydraulic,Powered?2.36f:.98f,Dt);
    V.State.Rotor=FMath::Fmod(V.State.Rotor+Dt*(72.256*V.Engine+121.476*A.Output),UE_TWO_PI);
    if(Down) A.TireSpeed=Speed;
    else A.TireSpeed=Approach(A.TireSpeed,0,.54f,Dt);
    V.State.Travel+=Dt*A.TireSpeed;
    bool Deploy=A.SetDown;
    if(Human && C.Toss && !Down && Time>A.GearAt+1.15f)
    {
        A.AutoGear=false;
        Deploy=!Deploy;
    }
    if(A.AutoGear)
    {
        if(Down || (V.Height<3320 && Speed<4910 && V.Vertical< -51 && Time-A.SinceLift>3.5f)) Deploy=true;
        else if(V.Height>1290 && Speed>3510 && V.Vertical>0) Deploy=false;
    }
    if(Deploy!=A.SetDown)
    {
        A.GearAt=Time;
        A.SetDown=Deploy;
        Cue(EBeat::Undercarriage,V.Pos,V.Axis(),V.Driver,Deploy?1:0);
    }
    if(!V.Wreck)
    {
        A.Gear=FMath::Clamp(A.Gear+(Deploy?1.f:-1.f)*Dt/1.15f,0.f,1.f);
        float TargetFlaps=Deploy?.84f*(1.f-Ramp(3950.f,6210.f,Speed)):0.f;
        A.Flaps=Approach(A.Flaps,TargetFlaps,2.64f,Dt);
    }
    A.Drag=Approach(A.Drag,(C.Along<0 && V.Throttle<.11f)?1.f:0.f,4.52f,Dt);
    float Power=A.Output*Motor.Power*(.77f+.23f*Load)*(1.f-.32f*Factor);
    float Dynamic=Factor*Factor;
    float Drag=(32.f+Dynamic*(324.f+A.Gear*371.f+A.Flaps*195.f+A.Drag*1360.f))*(1.f+(1.f-Load)*.26f);
    Drag+=V.Wreck?166.f:28.f*FMath::Square(FMath::Min(3.43f,FMath::Max(0.f,A.GForce-1.f)));
    if(Down)
    {
        const float Wet=Squall.Curtain(V.Pos,Time);
        float Brake=Powered?A.Drag:1.f;
        if(C.Raise<0 && Speed<1780) Brake=1;
        Drag+=40.f+Motor.Brakes*Brake*(1.f-.24f*Wet);
        if(Island.Sample(V.Pos).Road>1611 && Island.Nearest(V.Pos)!=9) Drag+=193;
    }
    // Energy lost to a climb is recovered in a dive.
    Speed+=Dt*(Power-Drag-981.f*FMath::Sin(FMath::DegreesToRadians(A.Path)));
    Speed=FMath::Clamp(Speed,0.f,14470.f);

    const float RollStick=Powered?C.Across:0;
    const float Pedal=Powered?C.Lean:0;
    const float Error=Angle(V.Rotation.Yaw,A.Course);
    float Yaw=V.Rotation.Yaw,DesiredPitch=A.Nose;
    const float BaseStall=FMath::Lerp(3410.f,2820.f,A.Flaps)*(1.f+.094f*(1-Load));
    A.Rudder=Approach(A.Rudder,Down?FMath::Clamp(RollStick+Pedal+Error*.16f,-1.f,1.f):Pedal,8,Dt);
    if(Down)
    {
        const float Wheel=Ramp(6,351,Speed)*(1.f-.91f*Ramp(495,2970,Speed));
        V.YawRate=Approach(V.YawRate,A.Rudder*Wheel*45,5.3f,Dt);
        Yaw=FRotator::NormalizeAxis(Yaw+V.YawRate*Dt);
        V.Steering=A.Rudder;
        if(RollStick || Pedal) A.Course=Yaw;
        V.Climb=Approach(V.Climb,C.Raise,7.f,Dt);
        V.Vertical=V.Lateral=0;
        A.Stall=A.Incidence=A.Bank=0;
        A.Path=0;
        A.GForce=1;
        const float Rotation=Ramp(BaseStall*.844f,BaseStall*1.108f,Speed);
        const bool Lift=Powered && V.Throttle>.67f && C.Raise>=0 && Speed>BaseStall*1.04f;
        const float Pitch=V.Wreck?0:Rotation*FMath::Clamp(FMath::Max(A.Nose,V.Throttle*10.8f),0.f,11.3f);
        V.Rotation.Pitch=Approach(V.Rotation.Pitch,Pitch,7.f,Dt);
        V.Rotation.Roll=Approach(V.Rotation.Roll,0,V.Wreck?3.58f:6.f,Dt);
        if(Lift)
        {
            A.SinceLift=Time;
            A.HasFlown=true;
            A.Nose=FMath::Clamp(FMath::Max(A.Nose,15.f),9.f,28.f);
            V.Grounded=false;
            A.Path=3.2;
            if(Testing) UE_LOG(LogTemp,Display,TEXT("Breakwater | %.2fs Skua %d rotated after %.1f m, airspeed %.1f km/h"),
                    Time,V.Id,FVector::Dist2D(V.Pos,V.Pilot.Departure)*.01f,Speed*.036f);
        }
    }
    else
    {
        // In the outer firing area bank back into the sector. This gives
        // overflying pilots room to turn instead of clipping the coastline.
        const float Radial=V.Pos.Size2D();
        if(Powered && Radial>137000) A.Return=true;
        if(Radial<126000 || !Powered) A.Return=false;
        float HeadingError=Error;
        if(A.Return)
        {
            A.Course=(-V.Pos).Rotation().Yaw;
            HeadingError=Angle(Yaw,A.Course);
            DesiredPitch=FMath::Clamp(A.Nose,0.f,12.f);
        }
        float Control=Ramp(1360,3360,Speed);
        float TargetRoll=FMath::Clamp(HeadingError*3.46f,-71.f,71.f);
        if(RollStick && !A.Return) TargetRoll=RollStick*73.f;
        if(Pedal && !RollStick && !A.Return) TargetRoll=Pedal*8.f;
        if(RollStick && !A.Return) A.HandOff=.69f;
        else if(A.HandOff>0)
        {
            A.HandOff=Dec(A.HandOff,Dt);
            if(!C.Turn)
            {
                A.Course=Yaw+V.YawRate*.15;
                HeadingError=0;
                TargetRoll=Pedal*8.f;
            }
            else A.HandOff=0;
        }
        if(V.Wreck) TargetRoll=62;
        const float Clear=V.Height<1330?Ramp(96,1330,V.Height):1;
        const float Authority=Control*(.18f+.82f*Clear);
        TargetRoll*=Authority;
        // The assisted stick trades away steep turns at takeoff speed.
        // Pulling the nose up or cutting the throttle can still stall it.
        const float Available=1.f+FMath::Max(0.f,FMath::Square(Speed/BaseStall)-1.f)/.57f;
        const float BankLimit=FMath::RadiansToDegrees(FMath::Acos(1.f/FMath::Max(1.055f,Available)));
        if(Powered) TargetRoll=FMath::Clamp(TargetRoll,-BankLimit,BankLimit);
        float RollRate=FMath::Clamp(4.34f*float(TargetRoll-V.Rotation.Roll),-107.f,107.f);
        V.BankRate=Approach(V.BankRate,RollRate,8.5f,Dt);
        V.Rotation.Roll=FMath::Clamp(V.Rotation.Roll+V.BankRate*Dt,-78.,78.);
        V.Steering=Approach(V.Steering,RollRate/107.f,8,Dt);
        const float Roll=FMath::DegreesToRadians(V.Rotation.Roll);
        const float GRequired=1.f/FMath::Max(.245f,FMath::Cos(Roll));
        // Reserve some lift for turns, lose speed well before departure.
        const float Level=BaseStall*FMath::Sqrt(1.f+(GRequired-1.f)*.57f);
        A.Stall=1.f-Ramp(Level*.71f,Level*.978f,Speed);
        const float TurnRate=FMath::RadiansToDegrees(981.f*FMath::Tan(Roll)/FMath::Max(Speed,2640.f));
        float YawCommand=FMath::Clamp(TurnRate,-35.f,35.f)+A.Rudder*10.3f;
        if(!RollStick && !Pedal) YawCommand+=FMath::Clamp(HeadingError*1.46f,-6.f,6.f);
        V.YawRate=Approach(V.YawRate,YawCommand*(.71f+.29f*Control),9.2,Dt);
        Yaw=FRotator::NormalizeAxis(Yaw+V.YawRate*Dt);
        if(V.Pos.Z>34100)
        {
            DesiredPitch=FMath::Lerp(DesiredPitch,-16.f,Ramp(34100,41100,V.Pos.Z));
            if(V.Pos.Z>38300) A.Nose=FMath::Min(A.Nose,0.f);
        }
        if(A.Stall>.11f) A.Nose=FMath::Min(A.Nose,19.f*(1.f-A.Stall));
        const float Sink=FMath::Lerp(0.f,-32.f,A.Stall);
        DesiredPitch=FMath::Lerp(DesiredPitch,Sink,A.Stall);
        const float Stiff=18.f+Control*14.1f;
        float Rate=FMath::Clamp(float(DesiredPitch-V.Rotation.Pitch)*4.41f,-Stiff,Stiff);
        V.PitchRate=Approach(V.PitchRate,Rate,10.38f,Dt);
        V.Rotation.Pitch=FMath::Clamp(V.Rotation.Pitch+V.PitchRate*Dt,-67.,67.);
        V.Climb=Approach(V.Climb,Rate/Stiff,9,Dt);
        float Alpha=FMath::Max(0.f,BaseStall/FMath::Max(2360.f,Speed)-.36f);
        float Incidence=FMath::Clamp(Alpha*Alpha*10.9f+V.PitchRate*.093f+.76f*(GRequired-1.f)+A.Stall*9.4f,-4.f,18.f);
        A.Incidence=Approach(A.Incidence,Incidence,5.f,Dt);
        float TargetPath=V.Rotation.Pitch-A.Incidence;
        if(!Powered) TargetPath=FMath::Min(TargetPath,V.Wreck?-47.f:-21.f);
        float PriorPath=A.Path;
        A.Path=Approach(PriorPath,TargetPath,Powered?4.65f:1.75f,Dt);
        A.GForce=Approach(A.GForce,GRequired+Speed*.00001779f*(A.Path-PriorPath)/Dt,4.35f,Dt);
        // Use the projected flight path over moving terrain. A shallow,
        // wheels-down approach is expected to intersect the runway.
        if(Human && Time>=A.SweepAt && Time-A.SinceLift>.69f)
        {
            A.SweepAt=Time+.093f;
            bool Risk=false;
            const bool Landing=A.Gear>.89f && Speed<5160 && V.Vertical>-540 && FMath::Abs(Roll)<.19;
            for(float Seconds:{.34f,.78f,1.26f,1.73f,2.24f,2.7f})
            {
                auto Q=V.Pos+FRotator(A.Path,Yaw+V.YawRate*Seconds*.45f,0).Vector()*(Seconds*Speed);
                float Earth=FMath::Max(0.,Field.Floor(Q,335,48000));
                if(Earth+(Landing?-47.f:538.f)+FMath::Min(26.f,V.Speed*.0024f)<Q.Z) continue;
                if(Landing && Earth<V.Pos.Z+127 && Island.Nearest(Q)==9) continue;
                Risk=true;
                break;
            }
            if(Risk) A.PullUp=Time+.284f;
            const bool Stall=A.Stall>.29f;
            if((Stall || Risk) && Time>=A.AudioAt)
            {
                A.AudioAt=Time+(Stall?.93f:1.04f);
                Cue(EBeat::Warning,V.Pos,Up(1),V.Driver,Stall?5:6);
            }
        }
    }

    V.Rotation.Yaw=Yaw;
    const auto Before=V.Pos;
    const FVector Direction=FRotator(A.Path,Yaw,0).Vector();
    V.Speed=Speed;
    V.Velocity=Direction*Speed;
    if(!Down)
    {
        V.Velocity.Z-=A.Stall*(1.f-Ramp(0,2270,Speed))*2170;
        if(!Powered) V.Velocity.Z-=521;
    }
    V.Vertical=V.Velocity.Z;
    FVector Q=Before+V.Velocity*Dt;
    const double Land=Island.Ground(Q);
    const double Ground=FMath::Max(0.,Field.Floor(Q,58,FMath::Max(Q.Z,Before.Z)+46));
    const bool OpenSea=Ground<=.81 && Land< -34;
    V.Ground=Ground;
    const bool Contact=V.Grounded || Q.Z<=Ground;
    if(Contact)
    {
        V.Grounded=true;
        Q.Z=OpenSea?-73:Ground+.81;
        if(!Down)
        {
            const float Swat=FMath::Abs(V.Vertical);
            const float Bank=FMath::Abs(V.Rotation.Roll);
            const float Level=V.Rotation.Pitch;
            bool Belly=A.Gear<.871f;
            float Shock=Swat*1.81f+FMath::Max(0.f,Bank-4.f)*107.f+
                 FMath::Max(0.f,-Level-4.f)*132.f+FMath::Max(0.f,Speed-5360.f)*.69f;
            if(Belly) Shock+=Speed*.46f;
            if(OpenSea || !Powered) Shock=FMath::Max(2420.f,Shock);
            A.Touch=Time;
            bool WasWreck=V.Wreck;
            if(Testing) UE_LOG(LogTemp,Display,TEXT("Breakwater | %.2fs Skua %d landed, AGL %.1f m, sink %.2f m/s, speed %.1f km/h, bank %.1f, gear %.2f shock %.1f"),
                    Time,V.Id,V.Height*.01f,Swat*.01f,Speed*.036f,Bank,A.Gear,Shock);
            if(Shock>315) Crash(V,Up(1),Shock,Q);
            if(WasWreck && Time-V.LostAt>1.f)
                Combat.Pending.Add(FExplosion{Q+Up(93),Up(1),663,292,124,153,V.LastDriver,EDeath::Crash});
            A.Nose=A.Path=V.Vertical=0;
            A.Course=Yaw;
            A.AutoGear=true;
            if(V.Wreck || Belly) V.Speed*=.36f;
            V.Velocity=V.Axis()*V.Speed;
        }
        if(OpenSea)
        {
            if(!V.Wreck) HurtHull(V.Id,1200,-1,Q,EDeath::Crash);
            V.Sinking=V.Sleep=true;
            V.Velocity=FVector::ZeroVector;
            V.Speed=0;
        }
        if(!V.Active() && Speed<3.6 && V.Engine<.023f)
        {
            V.Sleep=true;
            V.Velocity=FVector::ZeroVector;
            V.Speed=0;
        }
    }
    V.Pos=Q;
    V.Height=FMath::Max(0.,Q.Z-Ground);
    V.Isolated=FVector(.098*FMath::Sin(Time*33),.086*FMath::Cos(Time*36),.15*FMath::Sin(Time*47))*V.Engine;
    V.Isolated.Z+=FMath::Clamp((1.f-A.GForce)*.358f,-1.7f,.63f)+A.Stall*.87f*FMath::Sin(Time*38.1f);
}

// Sweep the wing and nose through the actual change of attitude, including
// the roll arc of the tips. Keep the wheels on their own contact model.
void FRaid::WingContact(FFieldVehicle& V,FTransform Origin,float Dt)
{
    if(V.Sleep || V.Wreck || V.Speed<14 || V.Height>9000) return;
    static const FVector Points[]={
        {404,0,131},{184,0,151},{-155,0,181},{-508,0,179},
        {37,-137,130},{37,137,130},{27,-259,124},{27,259,124},
        {28,-379,138},{28,379,138},{22,-477,147},{22,477,147},
        {31,-556,161},{31,556,161}};
    for(int K=0;K<UE_ARRAY_COUNT(Points);++K)
    {
        const auto Point=Points[K];
        const float Size=K<3?48:K<8?34:27;
        auto B=V.World(Point);
        auto A=Origin.TransformPosition(Point);
        if(K<2) B+=V.Forward()*37;
        FSurfaceHit Barrier;
        if(!Field.Sweep(A,B,Barrier,Size)) continue;
        if(Barrier.Type==EStuff::Shrub || Barrier.Type==EStuff::Cloth) continue;
        const int32 Driver=V.Driver;
        if(Barrier.Piece>=0 && V.Speed>165)
        {
            DamageStructure(Barrier.Piece,V.Speed*.187f,Barrier.Point,V.Forward(),Driver,true);
            if(Field.Pieces[Barrier.Piece].Broken &&
               (Barrier.Type==EStuff::Glass || Barrier.Type==EStuff::Plank))
            {
                V.Speed*=.969f;
                continue;
            }
        }
        if(Testing && V.Speed>560)
        {
            FString Part=TEXT("land");
            if(Barrier.Piece>=0 && Field.Pieces[Barrier.Piece].Stamp.Valid())
                Part=Field.Groups[Field.Pieces[Barrier.Piece].Stamp.Batch].Name;
            UE_LOG(LogTemp,Display,TEXT("Breakwater | %.2fs Skua %d hit piece %d %s, probe %d at %.1f m/s"),
                    Time,V.Id,Barrier.Piece,*Part,K,V.Speed*.01);
        }
        Crash(V,Barrier.Normal,V.Speed*(K<4?1.f:.77f),Barrier.Point);
        V.Pos=Origin.GetLocation();
        V.Speed*=V.Wreck?.31f:.18f;
        V.Velocity=V.Forward()*V.Speed;
        V.BankRate=(Point.Y>0?-1:1)*FMath::Min(91.f,V.Speed*.162f);
        break;
    }
    // A wing can hit the cabin of a helicopter or the upper body of
    // a vehicle even when the centreline is completely clear.
    for(auto& Peer:Fleet.List)
    {
        if(Peer.Id==V.Id || V.Wreck || FVector::DistSquared(V.Pos,Peer.Pos)>1610.*1610.) continue;
        for(int K=4;K<UE_ARRAY_COUNT(Points);++K)
        {
            FVector P=V.World(Points[K]);
            if(Peer.Distance(P)>36) continue;
            const auto Driver=V.Driver;
            const auto Driver2=Peer.Driver;
            const float Hit=(Peer.Velocity-V.Velocity).Size();
            if(Hit<40) break;
            auto Direction=(Peer.Center()-V.Center()).GetSafeNormal();
            Crash(V,-Direction,Hit*.81f,P,Driver2);
            Crash(Peer,Direction,Hit*.74f,P,Driver);
            V.Pos=Origin.GetLocation()-Direction*(20.f+V.Speed*Dt);
            V.Speed*=.3f;
            V.Velocity*=.3;
            break;
        }
    }
}
