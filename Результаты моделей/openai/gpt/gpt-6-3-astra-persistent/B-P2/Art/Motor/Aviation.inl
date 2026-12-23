#pragma once
// Skua T.9 tandem turboprop. Include after MotorPose.inl and Wreckage.inl.
// All positions are in centimetres, +X along the fuselage, +Y starboard.
// Z=0 at static tire contact. The hull transform supplies flight attitude.
namespace BWAviation
{
    static constexpr const TCHAR* Atlas=TEXT("MotWing");
    static constexpr double Span=1160.;
    static constexpr double PropRadius=142.5;
    static constexpr double MainRadius=31.5;
    static constexpr double NoseRadius=24.5;
    static constexpr double Dihedral=4.;
    static constexpr double PanelTilt=-18.5;
    static inline FVector Propeller(){return FVector(413.,0.,168.);}
    static inline FVector Eye(){return FVector(70.,0.,263.);}
    static inline FVector Hud(){return FVector(146.,0.,262.);}
    static inline FVector Engine(int Side){return FVector(255.,Side*56.,168.);}
    static inline FVector Tip(int Side){return FVector(31.,Side*578.,161.);}
    static inline FVector Main(int Side){return FVector(-56.,Side*187.,MainRadius);}
    static inline FVector Nose(){return FVector(239.,0.,NoseRadius);}
    static inline FVector Tail(){return FVector(-566.,0.,148.);}
    static inline FVector RootPilot(){return FVector(63.,0.,180.);}
    static inline FVector RootRear(){return FVector(-69.,0.,192.);}

    static inline const FMotorSpec& Spec()
    {
        static const FMotorSpec D={FVector(1090.,Span,398.),MainRadius,0.,0.,0.,8,{
            {FVector(295.,0.,159.),FVector(136.,49.,51.)},
            {FVector(8.,0.,186.),FVector(173.,59.,101.)},
            {FVector(-310.,0.,163.),FVector(161.,32.,41.)},
            {FVector(-511.,0.,260.),FVector(90.,17.,117.)},
            {FVector(-506.,0.,191.),FVector(62.,177.,13.)},
            {FVector(-12.,0.,135.),FVector(91.,497.,20.)},
            {FVector(-6.,0.,154.),FVector(64.,571.,12.)},
            {FVector(26.,0.,103.),FVector(71.,345.,14.)}
        }};
        return D;
    }

    static inline const BWWreck::FSpec& Wreck()
    {
        static const BWWreck::FSpec D={
            TEXT("MotWingWreck"),TEXT("MotWingWreckLow"),TEXT("MotWingTip"),
            FVector(-12.,490.,154.),FVector(102.,115.,36.),
            FVector(266.,-31.,95.),FVector(-92.,122.,63.)};
        return D;
    }

    static inline bool Turning(const FMotorState& S,double Power=-1.)
    {
        return S.Inside || (Power<0. ? S.Throttle : Power)>.12;
    }
    static inline FQuat Panel(int Side)
    {
        return BWMotor::Yaw(Side*12.)*BWMotor::Pitch(PanelTilt);
    }
    static inline FQuat Backup(int Side)
    {
        return BWMotor::Yaw(Side*25.7)*BWMotor::Pitch(-19.);
    }
    static inline FVector Screen(int Side)
    {
        return FVector(Side?147.:151.8,Side*23.2,Side?235.:236.);
    }
    static inline FVector Dial(int Side)
    {
        return FVector(135.,Side*41.,236.);
    }

    static inline void Exterior(FMotorPose& P,const FMotorState& S,double Gear,
                                double Flaps,double Rudder,bool Low)
    {
        using namespace BWMotor;
        const double Turn=Limit(S.Steer,-1.,1.);
        const double Climb=Limit(S.Lift,-1.,1.);
        if(!Low)
        {
            P.Add(TEXT("MotWingRudder"),FVector(-532.,0.,186.),Yaw(-Rudder*24.),Atlas);
            P.Add(TEXT("MotWingElevator"),FVector(-512.,0.,190.),Pitch(-Climb*25.),Atlas);
            for(int Side=-1;Side<=1;Side+=2)
            {
                const FQuat Wing=Spin(Side*Dihedral);
                const FVector Inboard(-69.5,Side*61.,124.);
                const FVector Outboard=Inboard+Wing.RotateVector(FVector(20.,Side*259.,0.));
                P.Add(Side<0?TEXT("MotWingFlapL"):TEXT("MotWingFlapR"),Inboard,
                      Wing*Pitch(38.*Flaps),Atlas);
                P.Add(Side<0?TEXT("MotWingAileronL"):TEXT("MotWingAileronR"),Outboard,
                      Wing*Pitch(-Side*23.*Turn),Atlas);
            }
        }
        const FVector Hinge(244.,0.,128.);
        const FQuat NoseFold=Pitch(-90.*(1.-Gear))*Yaw(20.*Turn*Gear);
        P.Add(Low?TEXT("MotWingNoseLow"):TEXT("MotWingNose"),Hinge,NoseFold,Atlas);
        if(!Low)
        {
            const FQuat Roll=Pitch(-std::remainder(S.Travel/(NoseRadius*Radians),360.));
            P.Add(TEXT("MotWingFront"),Hinge+NoseFold.RotateVector(Nose()-Hinge),NoseFold*Roll,Atlas);
            for(int Side=-1;Side<=1;Side+=2)
                P.Add(Side<0?TEXT("MotWingDoorL"):TEXT("MotWingDoorR"),
                      FVector(183.,Side*17.,86.),Spin(Side*84.*Gear),Atlas);
        }
        for(int Side=-1;Side<=1;Side+=2)
        {
            const FVector Pivot(-40.,Side*179.,129.8);
            const FQuat Fold=Spin(-Side*90.*(1.-Gear));
            // A short retracting link takes up the tire shoulder as the wheel
            // starts to tilt. The two terminal positions stay on their stops.
            const double G2=Gear*Gear;
            const FVector Pull(0.,0.,36.*(1.-Gear)*G2*G2*G2*Gear);
            const TCHAR* Name=Low?(Side<0?TEXT("MotWingGearLLow"):TEXT("MotWingGearRLow")):
                                (Side<0?TEXT("MotWingGearL"):TEXT("MotWingGearR"));
            P.Add(Name,Pivot+Pull,Fold,Atlas);
            if(!Low)
            {
                const FQuat Roll=Pitch(-std::remainder(S.Travel/(MainRadius*Radians),360.));
                const FVector Hub=Pivot+Pull+Fold.RotateVector(Main(Side)-Pivot);
                P.Add(TEXT("MotWingMain"),Hub,Fold*Roll,Atlas);
            }
        }
    }

    static inline void Cockpit(FMotorPose& P,const FMotorState& S,double Gear,double Flaps,
                               double BodyPitch,double Altitude,double Power)
    {
        using namespace BWMotor;
        const FQuat I=Yaw(0.);
        P.Add(TEXT("MotWingPit"),FVector(0,0,0),I,Atlas);
        const FVector Base(117.,13.,199.), Gate(112.,-41.,203.);
        const FQuat Stick=Pitch(Limit(S.Lift,-1.,1.)*10.)*Spin(-Limit(S.Steer,-1.,1.)*13.);
        const FQuat Lever=Pitch(13.-26.*Limit(S.Throttle,0.,1.));
        P.Add(TEXT("MotWingStick"),Base,Stick,Atlas);
        P.Add(TEXT("MotWingLever"),Gate,Lever,Atlas);
        OperatorArm(P,1,Base+Stick.RotateVector(FVector(0,0,34.)),Stick*Yaw(-13.),I);
        OperatorArm(P,-1,Gate+Lever.RotateVector(FVector(0,0,29.)),Lever*Yaw(12.),I);
        P.Add(TEXT("MotSeated"),FVector(63.,0.,208.8),I,TEXT("Arm"));
        const FQuat Attitude=Panel(0);
        const FVector Globe=Screen(0)+Attitude.RotateVector(FVector(5.82,0.,0.));
        P.Add(TEXT("MotWingGlobe"),Globe,Attitude*Spin(S.Bank)*Pitch(BodyPitch),Atlas);
        P.Add(TEXT("MotWingRose"),Screen(-1),Panel(-1)*Spin(S.Course),Atlas);
        const double Airspeed=Limit(std::abs(S.Speed)*.036,0.,720.);
        const double Height=Limit(Altitude*.01,0.,100000.);
        P.Add(TEXT("MotWingNeedle"),Dial(-1),Backup(-1)*Spin(138.-Airspeed*276./720.),Atlas);
        P.Add(TEXT("MotWingNeedle"),Dial(1),Backup(1)*Spin(-.36*Height),Atlas);
        P.Add(TEXT("MotWingShort"),Dial(1),Backup(1)*Spin(-.036*Height),Atlas);
        const double Tape[3]={Power,Gear,Flaps};
        for(int K=0;K<3;++K)
        {
            const FVector Center(-.22,(K-1)*5.48,10.4*Tape[K]-5.29);
            P.Add(TEXT("MotWingTape"),Screen(1)+Panel(1).RotateVector(Center),Panel(1),Atlas);
        }
    }

    // S.Speed in cm/s, S.Course and S.Bank in degrees, S.Rotor in radians.
    // S.Lift pulls the stick aft, S.Steer deflects it right. Gear and Flaps
    // are 0..1. Rudder is signed. BodyPitch is in degrees, Altitude in cm.
    // Power is normalized 0..1 and defaults to S.Throttle. Rebind slot 1 on
    // a Turning() change and slot 0 on a Damaged change.
    static inline FMotorPose Pose(const FMotorState& S,double Gear=1.,double Flaps=0.,
                                  double Rudder=0.,bool Damaged=false,double BodyPitch=0.,
                                  double Altitude=0.,double Power=-1.)
    {
        using namespace BWMotor;
        FMotorPose P;
        const bool Low=S.Low && !S.Inside;
        const double EnginePower=Limit(Power<0. ? S.Throttle : Power,0.,1.);
        P.View=Yaw(0.);
        P.Aim=FVector(1.,0.,0.);
        P.Eye=Eye();
        P.Optic=FVector(486.,0.,211.);
        P.Muzzle=FVector(193.,-235.,111.);
        P.Aux=FVector(193.,235.,111.);
        P.Rockets[0]=FVector(166.,-349.,103.);
        P.Rockets[1]=FVector(166.,349.,103.);
        P.Add(Low?TEXT("MotWingLow"):Damaged?TEXT("MotWingHit"):TEXT("MotWing"),
              FVector(0,0,0),Yaw(0.),Atlas);
        const bool SpinUp=Turning(S,EnginePower);
        const TCHAR* Disc=S.Inside?TEXT("MotWingSpin"):Low?(SpinUp?TEXT("MotWingBlurLow"):TEXT("MotWingPropLow")):
                             (SpinUp?TEXT("MotWingBlur"):TEXT("MotWingProp"));
        P.Add(Disc,Propeller(),Spin(S.Rotor/Radians),Atlas);
        Gear=Limit(Gear,0.,1.);
        Flaps=Limit(Flaps,0.,1.);
        if(S.Inside) Cockpit(P,S,Gear,Flaps,BodyPitch,Altitude,EnginePower);
        else Exterior(P,S,Gear,Flaps,Limit(Rudder,-1.,1.),Low);
        return P;
    }
}
