#pragma once
// Cairn 74. Include after MotorPose.inl and Wreckage.inl. Geometry, optics,
// tracks and wreckage use MotTank. Only the operator's arms use Arm.
// All quantities are local centimetres, +X forward and ground at Z=0.
namespace BWTank
{
    static constexpr double HalfTrack=141.;
    // An integer number of shoe pitches per full pivot prevents a pop when
    // the chassis heading rolls over between -180 and +180 degrees.
    static constexpr double Shoe=HalfTrack*360.*BWMotor::Radians/56.;
    static constexpr double AxleStep=5.*Shoe;
    static constexpr double Curve=HalfTrack*16./56.;
    static constexpr double Rise=4.285714285714286;
    static constexpr double AxleHeight=Curve+Rise;
    static constexpr double Ramp=22.5;
    static constexpr double PivotSetback=-9.;
    static constexpr double RingHeight=160.;
    static constexpr double BarrelLength=545.;
    static constexpr double Stroke=32.;
    static constexpr const TCHAR* Atlas=TEXT("MotTank");

    static inline const FMotorSpec& Spec()
    {
        static const FMotorSpec D={ FVector(772.,364.,276.), Curve-Rise, 180.,-10.,22., 7, {
            {FVector(-69.,0.,98.),FVector(303.,115.,55.)},
            {FVector(300.,0.,106.),FVector(79.,145.,32.)},
            {FVector(-38.,0.,126.),FVector(320.,174.,29.)},
            {FVector(0.,-HalfTrack,57.),FVector(340.,33.,57.)},
            {FVector(0.,HalfTrack,57.),FVector(340.,33.,57.)},
            {FVector(PivotSetback,0.,209.),FVector(145.,128.,48.)},
            {FVector(-19.,0.,262.),FVector(71.,86.,13.)}
        }};
        return D;
    }

    static inline const BWWreck::FSpec& Wreck()
    {
        static const BWWreck::FSpec D={
            TEXT("MotTankWreck"),TEXT("MotTankWreckLow"),TEXT("MotTankApron"),
            FVector(-208.,176.,98.),FVector(43.,10.,50.),
            FVector(-231.,-39.,160.),FVector(38.,64.,207.)};
        return D;
    }

    static inline void RunningGear(FMotorPose& P,const FMotorState& S)
    {
        using namespace BWMotor;
        const double C=std::cos(Ramp*Radians), H=std::sin(Ramp*Radians);
        const double Turn=std::remainder(S.Course,360.)*Radians;
        const FQuat Roll=Pitch(-std::remainder(S.Travel/(Curve*Radians),360.));
        const FQuat Road=Pitch(-std::remainder(S.Travel/(Spec().WheelRadius*Radians),360.));
        for(int Axle=-3;Axle<=3;++Axle)
            P.Add(TEXT("MotTankRoad"),FVector(Axle*AxleStep,0.,AxleHeight),Road,Atlas);
        for(int D=-1;D<=1;D+=2)
        {
            const FVector Hub(D*(3.+C)*AxleStep,0.,AxleHeight+H*AxleStep);
            P.Add(D<0 ? TEXT("MotTankDrive") : TEXT("MotTankIdler"),Hub,Roll,Atlas);
        }
        for(int Side=-1;Side<=1;Side+=2)
        {
            const double Delta=std::remainder(S.Travel-HalfTrack*Side*Turn,Shoe);
            P.Add(TEXT("MotTankRun"),FVector(-Delta,Side*HalfTrack,Rise),Yaw(0.),Atlas);
            for(int D=-1;D<=1;D+=2)
            {
                const FQuat A=Pitch(Ramp*D);
                const FVector Start(D*(3.*AxleStep+Curve*H),Side*HalfTrack,AxleHeight-Curve*C);
                const FVector Offset=A.RotateVector(FVector(D*.5*AxleStep-Delta,0.,0.));
                P.Add(TEXT("MotTankRamp"),Start+Offset,A,Atlas);
            }
        }
    }

    // Damaged selects a still-drivable version with broken skirt panels and
    // impact scoring. When this flag changes, rebind the affected mesh slots.
    static inline FMotorPose Pose(const FMotorState& S,bool Damaged=false)
    {
        using namespace BWMotor;
        FMotorPose P;
        const double Heading=std::remainder(S.Yaw,360.);
        const double Elevation=Limit(S.Pitch,Spec().MinPitch,Spec().MaxPitch);
        const double Fire=Limit(S.Fire,0.,1.);
        const FQuat Traverse=Yaw(Heading);
        const FVector Ring(PivotSetback,0.,RingHeight);
        const FVector Axis=Ring+Traverse.RotateVector(FVector(142.,0.,61.));
        P.View=Traverse*Pitch(Elevation);
        P.Aim=P.View.RotateVector(FVector(1.,0.,0.));
        const FVector Slide=Axis-P.Aim*(Stroke*Fire);
        P.Muzzle=Slide+P.Aim*BarrelLength;
        P.Aux=Axis+P.View.RotateVector(FVector(88.,31.,-6.));
        P.Eye=Ring+Traverse.RotateVector(FVector(115.,-62.,142.));
        P.Optic=Ring+Traverse.RotateVector(FVector(107.,-55.,130.));
        if(S.Low && !S.Inside)
        {
            P.Add(TEXT("MotTankLow"),FVector(0.,0.,0.),Yaw(0.),Atlas);
            P.Add(TEXT("MotTankHeadLow"),Ring,Traverse,Atlas);
            P.Add(TEXT("MotTankGunLow"),Slide,P.View,Atlas);
            return P;
        }
        P.Add(Damaged ? TEXT("MotTankHit") : TEXT("MotTank"),FVector(0.,0.,0.),Yaw(0.),Atlas);
        P.Add(Damaged ? TEXT("MotTankHeadHit") : TEXT("MotTankHead"),Ring,Traverse,Atlas);
        P.Add(TEXT("MotTankMantlet"),Axis,P.View,Atlas);
        P.Add(TEXT("MotTankBarrel"),Slide,P.View,Atlas);
        if(!S.Inside)
        {
            RunningGear(P,S);
            return P;
        }
        P.Add(TEXT("MotTankGear"),FVector(0.,0.,0.),Yaw(0.),Atlas);
        P.Add(TEXT("MotTankPit"),P.Eye,P.View,Atlas);
        for(int Side=-1;Side<=1;Side+=2)
        {
            const FVector Grip=P.Eye+P.View.RotateVector(FVector(26.,Side*19.1,-15.86));
            OperatorArm(P,Side,Grip,P.View*Yaw(-Side*23.),P.View,1.28);
        }
        const FVector Dial=P.Eye+P.View.RotateVector(FVector(31.7,22.9,11.1));
        const FQuat Base=P.View*Yaw(31.)*Pitch(16.);
        P.Add(TEXT("MotTankCompass"),Dial,Base*Spin(S.Course+Heading),Atlas);
        P.Add(TEXT("MotTankBearing"),Dial,Base*Spin(Heading),Atlas);
        const FVector Scale=P.Eye+P.View.RotateVector(FVector(31.7,-22.9,11.1));
        const FQuat Clock=P.View*Yaw(-31.)*Pitch(16.);
        const double Speed=Limit(std::abs(S.Speed)*.036,0.,80.);
        P.Add(TEXT("MotTankNeedle"),Scale,Clock*Spin(115.-2.875*Speed),Atlas);
        return P;
    }
}
