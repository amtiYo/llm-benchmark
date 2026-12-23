#pragma once
// Lucerna 13. Include after MotorPose.inl and Wreckage.inl.
// All positions in cm, +X bow, +Y starboard, zero at the static waterline.
// Use -1 for port, +1 for starboard on paired fittings.
namespace BWInterceptor
{
    static constexpr const TCHAR* Atlas=TEXT("MotJet");
    static constexpr double LengthOverall=1330.,Beam=420.,Draft=74.,HouseTop=330.;
    static inline FVector Eye()             { return FVector(-131.,-46.,261.); }
    static inline FVector RootPilot()       { return FVector(-136.,-46.,178.); }
    static inline FVector Turret()          { return FVector(353.,0.,119.); }
    static inline FVector Trunnion()        { return FVector(18.,0.,95.); }
    static inline FVector Jet(int Side)     { return FVector(-595.,Side*84.,-4.); }
    static inline FVector Wake(int Side)    { return FVector(-666.,Side*84.,3.); }
    static inline FVector Spray(int Side)   { return FVector(385.,Side*150.,4.); }
    static inline FVector Exhaust(int Side) { return FVector(-603.,Side*150.,37.); }
    static inline FVector NavLight(int Side){ return FVector(77.,Side*174.,322.); }
    static inline FVector Searchlight()     { return FVector(121.,-99.,373.); }
    static inline FVector Beacon()          { return FVector(-248.,0.,562.); }
    static inline FVector Smoke()           { return FVector(-456.,31.,115.); }
    static inline FVector Heat()            { return FVector(294.,-98.,126.); }
    static inline FVector Boarding(int Side){ return FVector(-515.,Side*218.,26.); }
    static inline FVector Radar()           { return FVector(-208.,0.,468.); }

    static inline const FMotorSpec& Spec()
    {
        static const FMotorSpec D={FVector(LengthOverall,Beam,HouseTop+Draft),0.,124.,-12.,53.,8,{
            {FVector(-191.,0.,34.),FVector(405.,193.,73.)},
            {FVector(-180.,0.,-50.),FVector(426.,128.,24.)},
            {FVector(304.,0.,42.),FVector(91.,173.,71.)},
            {FVector(463.,0.,49.),FVector(73.,126.,72.)},
            {FVector(584.,0.,66.),FVector(56.,65.,72.)},
            {FVector(-109.,0.,214.),FVector(231.,148.,113.)},
            {FVector(352.,0.,182.),FVector(75.,63.,61.)},
            {FVector(-216.,0.,405.),FVector(53.,43.,81.)}
        }};
        return D;
    }

    // Both wrecks are complete, with damage and their final lists baked in.
    // The local launch point corresponds to the detached radar on the intact roof.
    static inline const BWWreck::FSpec& Wreck(bool Tipped=false)
    {
        static const BWWreck::FSpec Burn={
            TEXT("MotJetWreck"),TEXT("MotJetWreckLow"),TEXT("MotJetDebris"),
            Radar(),FVector(28.,94.,31.), FVector(-442.,68.,113.),FVector(293.,-72.,105.)};
        static const BWWreck::FSpec List={
            TEXT("MotJetList"),TEXT("MotJetListLow"),TEXT("MotJetDebris"),
            Radar(),FVector(28.,94.,31.), FVector(-474.,59.,82.),FVector(26.,-106.,260.)};
        return Tipped?List:Burn;
    }

    static inline FVector Hub()          { return FVector(-74.,-46.,223.); }
    static inline FVector Lever()        { return FVector(-84.,-9.,196.); }
    static inline FVector Screen(int I)  { return FVector(I?-40.:-33.,-46.+I*41.,219.); }
    static inline FQuat Panel(int I)     { return BWMotor::Yaw(19.*I)*BWMotor::Pitch(-19.); }
    static inline FVector Card()
    {
        return Screen(0)+Panel(0).RotateVector(FVector(-2.01,0.,.75));
    }
    static inline FVector Dial(int I)
    {
        return Screen(-1)+Panel(-1).RotateVector(FVector(-2.42,9.3*I,I?-8.8:6.44));
    }
    static inline bool UseSight(const FMotorState& S)
    {
        const double H=std::remainder(S.Yaw,360.);
        // Keep a margin around the low optic pod, wipers and swept screen pillars.
        return H< -8.5 || H>14.5 || S.Pitch< -1.3 || S.Pitch>7.;
    }

    // P.Eye is the bridge camera. Use P.Optic for zoom and optional remote
    // aiming beyond the armoured windscreen. S.Rotor turns the radar in radians.
    // Switch the full mesh set on Low or Inside changes, slot 0 on Damage.
    static inline FMotorPose Pose(const FMotorState& S,bool Damaged=false)
    {
        using namespace BWMotor;
        FMotorPose P;
        const auto& Data=Spec();
        const bool Low=S.Low && !S.Inside;
        const double Y=Limit(std::remainder(S.Yaw,360.),-Data.MaxYaw,Data.MaxYaw);
        const double E=Limit(S.Pitch,Data.MinPitch,Data.MaxPitch);
        const double Fire=Limit(S.Fire,0.,1.);
        const auto Traverse=Yaw(Y),I=Yaw(0.);
        const auto Pivot=Turret()+Traverse.RotateVector(Trunnion());
        P.View=Traverse*Pitch(E);
        P.Aim=P.View.RotateVector(FVector(1.,0.,0.));
        P.Eye=Eye();
        P.Optic=Pivot+P.View.RotateVector(FVector(67.,-25.,13.));
        P.Muzzle=Pivot+P.Aim*(232.-9.*Fire);
        P.Aux=Pivot+P.View.RotateVector(FVector(109.,23.,-2.));
        P.Add(Low?TEXT("MotJetLow"):(Damaged?TEXT("MotJetHit"):TEXT("MotJet")),FVector(0,0,0),I,Atlas);
        P.Add(Low?TEXT("MotJetMountLow"):TEXT("MotJetMount"),Turret(),Traverse,Atlas);
        P.Add(Low?TEXT("MotJetGunLow"):TEXT("MotJetGun"),Pivot,P.View,Atlas);
        if(Low)return P;
        P.Add(TEXT("MotJetBarrel"),Pivot-P.Aim*(9.*Fire),P.View,Atlas);
        const double Turn=Limit(S.Steer,-1.,1.);
        const double Shift=Limit(S.Throttle,-1.,1.);
        const FQuat Nozzle=Yaw(-Turn*20.);
        if(S.Inside)
        {
            P.Add(TEXT("MotJetSweep"),Screen(1)+Panel(1).RotateVector(FVector(-1.57,0.,0.)),
                  Panel(1)*Spin(-S.Rotor/Radians),Atlas);
            P.Add(TEXT("MotJetElevation"),Screen(0)+Panel(0).RotateVector(FVector(-1.91,16.55,E*.26-4.48)),
                  Panel(0),Atlas);
        }
        else
        {
            for(int Side=-1;Side<=1;Side+=2)
                P.Add(TEXT("MotJetDrive"),Jet(Side),Nozzle,Atlas);
        }
        const FQuat Helm=Pitch(-27.)*Spin(-Turn*47.);
        const FQuat Gate=Pitch(6.-19.*Shift);
        P.Add(TEXT("MotJetWheel"),Hub(),Helm,Atlas);
        P.Add(TEXT("MotJetThrottle"),Lever(),Gate,Atlas);
        if(!S.Inside)
        {
            P.Add(TEXT("MotJetRadar"),Radar(),Yaw(S.Rotor/Radians),Atlas);
            const FQuat Brake=Nozzle*Pitch(68.*Limit(-Shift,0.,1.));
            for(int Side=-1;Side<=1;Side+=2)
                P.Add(TEXT("MotJetHood"),Jet(Side)+Nozzle.RotateVector(FVector(-27.,0.,14.)),Brake,Atlas);
            return P;
        }
        P.Add(TEXT("MotSeated"),FVector(-132.,-46.,187.3),I,TEXT("Arm"));
        WheelHand(P,Hub(),Helm,-1,17.42,34.,-21.*Turn+8.*Turn*Turn);
        OperatorArm(P,1,Lever()+Gate.RotateVector(FVector(0.,0.,24.)),Gate*Spin(90.)*Yaw(19.),I);
        P.Add(TEXT("MotJetRose"),Card(),Panel(0)*Spin(std::remainder(S.Course,360.)),Atlas);
        P.Add(TEXT("MotJetBearing"),Card(),Panel(0)*Spin(-Y),Atlas);
        for(int Side=-1;Side<=1;++Side)
        {
            const double RPM=Limit(630.+1650.*std::abs(Shift)+Side*Turn*84.,0.,2500.);
            const double Indication=Side?RPM/2500.:Limit(std::abs(S.Speed)*.0194384449/60.,0.,1.);
            P.Add(Side?TEXT("MotJetShort"):TEXT("MotJetNeedle"),Dial(Side),
                  Panel(-1)*Spin(134.-268.*Indication),Atlas);
        }
        return P;
    }
}
