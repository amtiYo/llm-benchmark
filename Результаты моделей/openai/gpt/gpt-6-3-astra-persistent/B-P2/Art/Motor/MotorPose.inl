#pragma once
// Breakwater vehicle kinematics. All distances in centimetres, +X forward,
// +Y starboard, +Z up. Mesh transforms and camera/weapon anchors are local
// to the same chassis. Compose each Part[i].Pose * VehicleTransform in UE.
#include <cmath>

enum EMotorKind : int { MotorAPC, MotorBoat, MotorHeli, MotorJeep, MotorKinds };
enum : int { MotorParts = 20, MotorBoxes = 8 };

struct FMotorBox
{
    FVector Center = FVector(0,0,0);
    FVector Extent = FVector(0,0,0);   // Half lengths. Ignore antennae and rotor tips.
};

struct FMotorSpec
{
    FVector Size;                      // Approximate body dimensions
    double WheelRadius;                // 0 for aircraft and boat
    double MaxYaw, MinPitch, MaxPitch; // Gun limits about vehicle-local axes, degrees
    int NumBoxes;
    FMotorBox Box[MotorBoxes];
};

static inline const FMotorSpec& MotorSpec(int Kind)
{
    static const FMotorSpec Fleet[MotorKinds] = {
        { FVector(790,304,300), 63, 180,-12,40, 5, {
            {FVector(-72,0,136),FVector(323,142,78)},
            {FVector(320,0,124),FVector(71,132,42)},
            {FVector(0,122,61),FVector(317,25,60)},
            {FVector(0,-122,61),FVector(317,25,60)},
            {FVector(-24,0,256),FVector(118,93,42)}
        }},
        { FVector(915,310,293), 0, 80,-16,50, 7, {
            {FVector(-62,0,18),FVector(302,150,62)},
            {FVector(292,0,39),FVector(82,121,54)},
            {FVector(411,0,54),FVector(46,71,47)},
            {FVector(0,0,105),FVector(48,85,54)},
            {FVector(-404,58,27),FVector(49,31,66)},
            {FVector(-404,-58,27),FVector(49,31,66)},
            {FVector(311,31,117),FVector(22,21,41)}
        }},
        { FVector(1370,282,394), 0, 49,-42,17, 7, {
            {FVector(33,0,168),FVector(220,95,118)},
            {FVector(310,0,164),FVector(92,75,92)},
            {FVector(417,0,119),FVector(61,56,49)},
            {FVector(-379,0,179),FVector(211,43,43)},
            {FVector(-722,0,206),FVector(138,29,60)},
            {FVector(3,0,276),FVector(134,126,37)},
            {FVector(45,0,139),FVector(68,230,21)}
        }},
        { FVector(505,227,260), 48, 180,-14,64, 5, {
            {FVector(0,0,89),FVector(247,102,57)},
            {FVector(-20,0,171),FVector(135,99,49)},
            {FVector(0,91,46),FVector(209,24,46)},
            {FVector(0,-91,46),FVector(209,24,46)},
            {FVector(-56,0,239),FVector(56,43,29)}
        }}
    };
    return Fleet[Kind>=0 && Kind<MotorKinds ? Kind : 0];
}

struct FMotorState
{
    int Kind = MotorAPC;
    double Yaw = 0, Pitch = 0;    // Aim relative to hull in degrees. Positive pitch up.
    double Travel = 0;            // Integrated signed distance driven, cm
    double Steer = 0;             // -1 left, +1 right
    double Rotor = 0;             // Continuous main rotor angle in radians
    double Fire = 0;              // Recoil pulse 1 on shot, fades towards 0
    bool Gunner = false;           // Jeep only, stand at the roof mount
    bool Inside = false;           // Driver's camera, enables detailed cockpit components
    bool Low = false;              // Distant single body, plus rotating blades in flight
    double Speed = 0;              // Signed forward cm/s, for the helm and dash
    double Throttle = 0;           // -1 reverse to +1 forward
    double Lift = 0;               // -1 descend to +1 climb for the collective
    double Bank = 0;               // Helicopter body roll in degrees
    double Course = 0;             // Vehicle yaw in world degrees, north = 0
};

struct FMotorPart
{
    const TCHAR* Name = nullptr;
    FTransform Pose;
    const TCHAR* Atlas = TEXT("Mot");
};

struct FMotorPose
{
    int Count = 0;
    FMotorPart Part[MotorParts];
    FVector Eye = FVector(0,0,0);
    FQuat View = FQuat(0,0,0,1);
    FVector Aim = FVector(1,0,0);
    FVector Optic = FVector(0,0,0); // External sight for a magnified view
    FVector Muzzle = FVector(0,0,0);
    FVector Aux = FVector(0,0,0);   // APC coax, otherwise primary or first rocket
    FVector Rockets[2] = {FVector(0,0,0), FVector(0,0,0)};

    void Add(const TCHAR* Mesh, const FVector& Position = FVector(0,0,0),
             const FQuat& Orientation = FQuat(0,0,0,1), const TCHAR* Atlas = TEXT("Mot"))
    {
        Part[Count].Name = Mesh;
        Part[Count].Pose = FTransform(Orientation, Position);
        Part[Count].Atlas = Atlas;
        ++Count;
    }
};

namespace BWMotor
{
    constexpr double Radians = 0.017453292519943295769;
    static inline double Limit(double V,double A,double B) { return V<A ? A : (V>B ? B : V); }
    static inline FQuat Yaw(double D)
    {
        const double A=D*Radians*.5;
        return FQuat(0,0,std::sin(A),std::cos(A));
    }
    static inline FQuat Pitch(double D)
    {
        const double A=D*Radians*.5;
        return FQuat(0,-std::sin(A),0,std::cos(A));
    }
    static inline FQuat Spin(double D)
    {
        const double A=D*Radians*.5;
        return FQuat(std::sin(A),0,0,std::cos(A));
    }
    static inline double Dot3(const FVector& A,const FVector& B)
    {
        return A.X*B.X+A.Y*B.Y+A.Z*B.Z;
    }
    static inline double Length(const FVector& A) { return std::sqrt(Dot3(A,A)); }
    static inline FQuat Along(const FVector& Direction)
    {
        const auto& A=Direction;
        return Yaw(std::atan2(A.Y,A.X)/Radians)*Pitch(std::atan2(A.Z,std::sqrt(A.X*A.X+A.Y*A.Y))/Radians);
    }
    static inline void OperatorArm(FMotorPose& P,int Side,const FVector& Grasp,
                                   const FQuat& Grip,const FQuat& Torso,double Flare=.64)
    {
        // The hand is fixed to a physical control. Solve the elbow from the shoulder
        // and the cuff socket, bending outwards and down as the wheel turns.
        constexpr double Humerus=33., Forearm=30.3;
        const FVector Wrist=Grasp+Grip.RotateVector(FVector(-6.83,Side*3.54,-1.23));
        const FVector Rest=P.Eye+Torso.RotateVector(FVector(-6,Side*17.6,-21));
        // Let the shoulder slide forward as a hand crosses the top of the wheel.
        const double Reach=Length(Wrist-Rest);
        const FVector Shoulder=Rest+(Wrist-Rest)*(Limit(.84*(Reach-58.25),0.,11.)/Limit(Reach,1.,1000.));
        const FVector Delta=Wrist-Shoulder;
        const double Span=Limit(Length(Delta),.01,1000.);
        const FVector Line=Delta*(1./Span);
        const double D=Limit(Span,Humerus-Forearm+.1,Humerus+Forearm-.01);
        const double C=(D*D+Humerus*Humerus-Forearm*Forearm)/(2*D);
        const double Height=std::sqrt(Limit(Humerus*Humerus-C*C,0.,Humerus*Humerus));
        const FVector Out=Torso.RotateVector(FVector(.04,Flare*Side,-1));
        const FVector Pole=Out-Line*Dot3(Out,Line);
        const FVector Bend=Pole*(Height/Limit(Length(Pole),.001,2.));
        const FVector Elbow=Shoulder+Line*C+Bend;
        P.Add(Side<0 ? TEXT("MotGripL") : TEXT("MotGripR"),Grasp,Grip,TEXT("Arm"));
        P.Add(Side<0 ? TEXT("MotSleeveL") : TEXT("MotSleeveR"),Wrist,Along(Wrist-Elbow),TEXT("Arm"));
        P.Add(TEXT("MotUpperArm"),Shoulder,Along(Elbow-Shoulder),TEXT("Arm"));
    }
    static inline void WheelHand(FMotorPose& P,const FVector& Hub,const FQuat& Wheel,
                                 int Side,double Radius,double Degrees,double Twist)
    {
        const FQuat Rim=Wheel*Spin(Side*Degrees);
        const FVector Hold=Hub+Rim.RotateVector(FVector(0,Side*Radius,0));
        OperatorArm(P,Side,Hold,Rim*Yaw(Side*18.+Twist),Yaw(0.));
    }
}

static inline FMotorPose MotorPose(const FMotorState& S)
{
    using namespace BWMotor;
    FMotorPose P;
    const int K = (S.Kind>=0 && S.Kind<MotorKinds) ? S.Kind : MotorAPC;
    const auto& Spec = MotorSpec(K);
    const bool Low = S.Low && !S.Inside;
    const bool Driver = K==MotorJeep && !S.Gunner;
    const double Heading = Limit(std::remainder(S.Yaw,360.),-Spec.MaxYaw,Spec.MaxYaw);
    const double Elevation = Limit(S.Pitch,Driver ? -63. : Spec.MinPitch,Spec.MaxPitch);
    const double Turn = Limit(S.Steer,-1.,1.);
    const double Throttle = Limit(S.Throttle,-1.,1.);
    const double Lift = Limit(S.Lift,-1.,1.);
    const double Speed = std::abs(S.Speed);
    const double Course = std::remainder(S.Course,360.);
    const double Fire = Limit(S.Fire,0.,1.);
    const FQuat Traverse = Yaw(Heading);
    P.View = Traverse * Pitch(Elevation);
    P.Aim = P.View.RotateVector(FVector(1,0,0));

    if (K==MotorAPC)
    {
        const FVector Ring(-24,0,218);
        const FVector Gun = Ring + Traverse.RotateVector(FVector(78,6,57)) - P.Aim*(5.*Fire);
        P.Eye = Ring + Traverse.RotateVector(FVector(47,-42,102));
        P.Optic = Ring + Traverse.RotateVector(FVector(22,42,109));
        P.Muzzle = Gun + P.View.RotateVector(FVector(232,0,0));
        P.Aux = Gun + P.View.RotateVector(FVector(100,19,-4));
        P.Add(Low ? TEXT("MotAPCLow") : TEXT("MotAPC"));
        if (!Low)
        {
            P.Add(TEXT("MotAPCTurret"),Ring,Traverse);
            P.Add(TEXT("MotAPCGun"),Gun,P.View);
            const FQuat Roll = Pitch(-S.Travel/(Spec.WheelRadius*Radians));
            constexpr double SteerDegrees[4] = {-3.,0.,11.,22.};
            for (int I=0;I<4;++I)
            {
                const FQuat Wheel = Yaw(Turn*SteerDegrees[I])*Roll;
                P.Add(TEXT("MotAPCWheel"),FVector(-252+168*I,122,63),Wheel);
                P.Add(TEXT("MotAPCWheel"),FVector(-252+168*I,-122,63),Wheel*Yaw(180));
            }
            if(S.Inside)
            {
                P.Add(TEXT("MotAPCPit"),P.Eye,P.View);
                for(int Side=-1;Side<=1;Side+=2)
                {
                    FVector Grasp=P.Eye+P.View.RotateVector(FVector(27,Side*19.,-16.5));
                    OperatorArm(P,Side,Grasp,P.View*Yaw(-Side*28.),P.View,1.31);
                }
                // In the periscope the sight line is always up. The amber mark
                // indicates turret azimuth and the cyan hull indicates the road.
                const FVector Socket=P.Eye+P.View.RotateVector(FVector(29.6,-19.35,11.39));
                const FQuat Dial=P.View*Yaw(-26.)*Pitch(17.);
                P.Add(TEXT("MotAPCCard"),Socket,Dial*Spin(Course+Heading));
                P.Add(TEXT("MotAPCSilhouette"),Socket,Dial*Spin(Heading));
            }
        }
    }
    else if (K==MotorBoat)
    {
        const FVector Base(311,31,137);
        const FVector Gun = Base + Traverse.RotateVector(FVector(13,0,28)) - P.Aim*(3.1*Fire);
        P.Eye = FVector(-103,-29,187);
        P.Optic = Gun + P.View.RotateVector(FVector(42,0,18));
        P.Muzzle = Gun + P.Aim*142.;
        P.Aux = P.Muzzle;
        P.Add(Low ? TEXT("MotBoatLow") : TEXT("MotBoat"));
        if (!Low)
        {
            P.Add(TEXT("MotBoatMount"),Base,Traverse);
            P.Add(TEXT("MotBoatGun"),Gun,P.View);
            const FVector Hub(-44,-29,151);
            const FQuat Helm=Pitch(-31)*Spin(-Turn*49.);
            P.Add(TEXT("MotBoatWheel"),Hub,Helm);
            P.Add(TEXT("MotBoatDrive"),FVector(-356,58,43),Yaw(Turn*17));
            P.Add(TEXT("MotBoatDrive"),FVector(-356,-58,43),Yaw(Turn*17));
            const FVector Lever(-55,5,121);
            const FQuat Gate=Pitch(3.-Throttle*14.);
            P.Add(TEXT("MotBoatThrottle"),Lever,Gate);
            if(S.Inside)
            {
                P.Add(TEXT("MotSeated"),FVector(-102,-29,113.3),Yaw(0.),TEXT("Arm"));
                WheelHand(P,Hub,Helm,-1,17.6,35.,-24.*Turn+8.*Turn*Turn);
                OperatorArm(P,1,Lever+Gate.RotateVector(FVector(0,0,25)),
                            Gate*Spin(90)*Yaw(19.),Yaw(0.));
                const FVector Dash(-11,-29,142);
                const FQuat Panel=Pitch(-20);
                const double Knots=Speed*.0194384449;
                for(int I=-1;I<=1;++I)
                {
                    const double KiloRPM=Limit(.76+std::abs(Throttle)*2.7+Knots*.052+I*Turn*.077,0.,8.);
                    const double Read=I==0?137.+2.625*Limit(Knots,0.,100.):130.+32.5*KiloRPM;
                    P.Add(TEXT("MotNeedle"),Dash+Panel.RotateVector(FVector(-4.78,I*20,5)),Panel*Spin(-Read));
                }
                const FQuat Console=Yaw(-9.);
                const FQuat Face=Console*Pitch(-16.);
                const FVector Chart=FVector(-8,24,148)+Console.RotateVector(FVector(-6.7,0,2))+
                                    Face.RotateVector(FVector(-1.571,0,0));
                P.Add(TEXT("MotBoatCard"),Chart,Face*Spin(Course));
                P.Add(TEXT("MotBowMark"),Chart,Face*Spin(-Heading));
            }
        }
    }
    else if (K==MotorHeli)
    {
        const FVector Gun(376,0,64);
        P.Eye = FVector(241,0,222);
        P.Optic = FVector(485,-6,143) + P.Aim*3.;
        P.Muzzle = Gun + P.Aim*(122.-2.*Fire);
        P.Rockets[0] = FVector(157,-206,133);
        P.Rockets[1] = FVector(157,206,133);
        P.Aux = P.Rockets[0];
        P.Add(Low ? TEXT("MotHeliLow") : TEXT("MotHeli"));
        P.Add(Low ? TEXT("MotHeliRotorLow") : TEXT("MotHeliRotor"),FVector(0,0,372),Yaw(S.Rotor/Radians));
        P.Add(Low ? TEXT("MotHeliTailLow") : TEXT("MotHeliTail"),FVector(-769,-39,230),Pitch(S.Rotor*4.65/Radians));
        if (!Low)
        {
            P.Add(TEXT("MotHeliGun"),Gun - P.Aim*(2.*Fire),P.View);
            if (S.Inside)
            {
                P.Add(TEXT("MotHeliPit"));
                P.Add(TEXT("MotSeated"),FVector(234,0,167.8),Yaw(0.),TEXT("Arm"));
                const FVector Stick(286,10,156), Lever(239,-35,169);
                const FQuat Cyclic=Pitch(5.-Throttle*8.)*Spin(-Turn*10.);
                const FQuat Collective=Pitch(Lift*12.);
                P.Add(TEXT("MotHeliCyclic"),Stick,Cyclic);
                P.Add(TEXT("MotHeliLever"),Lever,Collective);
                OperatorArm(P,1,Stick+Cyclic.RotateVector(FVector(0,0,31)),Cyclic*Yaw(-12.),Yaw(0.));
                OperatorArm(P,-1,Lever+Collective.RotateVector(FVector(34,0,13)),Collective*Yaw(7.),Yaw(0.));
                const FQuat Panel=Pitch(-23.);
                P.Add(TEXT("MotHorizon"),FVector(332,0,176)+Panel.RotateVector(FVector(-4.81,0,3)),
                      Panel*Spin(S.Bank));
                P.Add(TEXT("MotHeliCard"),FVector(330,-27,178)+Panel.RotateVector(FVector(-1.571,0,0)),
                      Panel*Spin(Course));
                // Approximate twin-engine load and temperature trends. RPM is
                // governed while airborne. Neither tape drives flight physics.
                const double Load=Limit(.39+.27*std::abs(Throttle)+.23*Lift+.08*std::abs(Turn)+
                                        Limit(Speed*.00002,0.,.08),.13,1.);
                for(int I=0;I<2;++I)
                {
                    const double Value=I==0?Load:.47+.41*Load;
                    const double Y=(I*123.-124.5)*26.7/377.;
                    const double Z=(116.*Value-41.5)*25.3/377.;
                    P.Add(TEXT("MotTorque"),FVector(330,27,178)+Panel.RotateVector(FVector(-1.571,Y,Z)),Panel);
                }
            }
        }
    }
    else
    {
        const FVector Base(-56,0,224);
        const FQuat Ring = Driver ? Yaw(0.) : Traverse;
        const FQuat Barrel = Driver ? Pitch(0.) : P.View;
        const FVector Gun = Base + Ring.RotateVector(FVector(24,0,29)) -
                            Barrel.RotateVector(FVector(3.1*Fire,0,0));
        // The standing gunner shifts forward as the grips swing down under a high shot.
        const double Up=Limit(Elevation/64.,0.,1.), Dip=Limit(-Elevation/14.,0.,1.);
        P.Eye = Driver ? FVector(8,-46,178)
                       : Base + Ring.RotateVector(FVector(-38.+19.*Up,-5.,57.+7.*Dip-13.*Up));
        P.Optic = Driver ? P.Eye : Gun + P.View.RotateVector(FVector(41,0,17));
        P.Muzzle = Gun + Barrel.RotateVector(FVector(140,0,0));
        P.Aux = P.Muzzle;
        P.Add(Low ? TEXT("MotJeepLow") : TEXT("MotJeep"));
        if (!Low)
        {
            P.Add(TEXT("MotJeepMount"),Base,Ring);
            P.Add(TEXT("MotJeepGun"),Gun,Barrel);
            const FQuat Roll = Pitch(-S.Travel/(Spec.WheelRadius*Radians));
            for (int I=0;I<2;++I)
            {
                const FQuat Wheel = Yaw(I ? Turn*28. : 0.)*Roll;
                P.Add(TEXT("MotJeepWheel"),FVector(I ? 157 : -157,91,48),Wheel);
                P.Add(TEXT("MotJeepWheel"),FVector(I ? 157 : -157,-91,48),Wheel*Yaw(180));
            }
            const FVector Hub(58,-46,145);
            const FQuat Helm=Pitch(-24)*Spin(-Turn*51.);
            P.Add(TEXT("MotJeepSteer"),Hub,Helm);
            if (S.Inside && Driver)
            {
                P.Add(TEXT("MotJeepPit"));
                P.Add(TEXT("MotSeated"),FVector(0,-46,116.4),Yaw(0.),TEXT("Arm"));
                WheelHand(P,Hub,Helm,-1,18.3,36.,-34.*Turn);
                WheelHand(P,Hub,Helm,1,18.3,36.,-34.*Turn);
                const FVector Dash(84,-46,145);
                const FQuat Panel=Pitch(-16);
                const double Road=Limit(Speed*.036,0.,160.);
                const double Motor=Limit(.83+std::abs(Throttle)*2.45+Road*.024,0.,8.);
                P.Add(TEXT("MotNeedle"),Dash+Panel.RotateVector(FVector(-5.98,-13,0)),Panel*Spin(-138.-1.65*Road));
                P.Add(TEXT("MotNeedle"),Dash+Panel.RotateVector(FVector(-5.98,5,0)),Panel*Spin(-130.-32.5*Motor));
                const FQuat Console=Yaw(-12.);
                const FQuat Face=Console*Pitch(-13.);
                const FVector Chart=FVector(76,1,147)+Console.RotateVector(FVector(-6,0,0))+
                                    Face.RotateVector(FVector(-1.571,0,0));
                P.Add(TEXT("MotJeepCard"),Chart,Face*Spin(Course));
                P.Add(TEXT("MotSteerMark"),Chart,Face*Spin(-Turn*28.));
            }
            else if(S.Inside)
            {
                for(int Side=-1;Side<=1;Side+=2)
                {
                    const FVector Grasp=Gun+Barrel.RotateVector(FVector(-31,11*Side,0));
                    OperatorArm(P,Side,Grasp,Barrel*Yaw(-Side*27.),Ring);
                }
            }
        }
    }
    return P;
}
