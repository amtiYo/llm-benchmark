#pragma once
// Tramontana Q7. Include after MotorPose.inl and Wreckage.inl.
// +X forward, +Y right, Z0 on the ground at nominal static ride height.
namespace BWQuad
{
    static constexpr const TCHAR* Atlas=TEXT("MotQuad");
    static constexpr double Radius=34.,TravelUp=12.,TravelDown=11.;
    struct FRide
    {
        double WheelZ[4]={0.,0.,0.,0.}; // cm of hub travel. Positive into the arch
        double Stand=0.;                  // 0 seated, 1 standing on the footboards
        double Landing=0.;                // 0..1 knee and shoulder compression
    };
    static inline const FMotorSpec& Spec()
    {
        static const FMotorSpec Data={FVector(226.,134.,133.),Radius,145.,-74.,68.,8,{
            {FVector(2.,0.,52.),FVector(99.,23.,31.)},
            {FVector(67.,0.,87.),FVector(37.,55.,9.)},
            {FVector(-73.,0.,90.),FVector(35.,56.,13.)},
            {FVector(69.,-53.,34.),FVector(30.,14.,33.)},
            {FVector(69.,53.,34.),FVector(30.,14.,33.)},
            {FVector(-69.,-53.,34.),FVector(30.,14.,33.)},
            {FVector(-69.,53.,34.),FVector(30.,14.,33.)},
            {FVector(51.,0.,112.),FVector(16.,17.,19.)}
        }};
        return Data;
    }
    static inline const BWWreck::FSpec& Wreck()
    {
        static const BWWreck::FSpec Burn={
            TEXT("MotQuadWreck"),TEXT("MotQuadWreckLow"),TEXT("MotQuadDebris"),
            FVector(69.,53.,34.),FVector(35.,19.,35.),
            FVector(17.,8.,53.),FVector(-43.,-21.,42.)};
        return Burn;
    }
    // Corner indices are front left, front right, rear left, rear right.
    static inline int Side(int I){ return (I&1)?1:-1; }
    static inline FVector Wheel(int I){ return FVector(I<2?69.:-69.,Side(I)*53.,34.); }
    static inline FVector Dismount(int S){ return FVector(-18.,S*112.,0.); }
    static inline FVector Exhaust(){ return FVector(-106.,28.,67.); }
    static inline FVector Smoke(){ return FVector(14.,-17.,67.); }
    static inline FVector Heat(){ return FVector(-43.,-22.,56.); }
    static inline FVector Light(int S){ return FVector(103.,S*31.,78.); }
    static inline FVector Rack(){ return FVector(-79.,0.,99.); }
    static inline FVector Peg(int S){ return FVector(-6.,S*39.,34.); }
    static inline FVector Stem(){ return FVector(42.,0.,116.); }
    static inline FVector Cluster(){ return FVector(55.,0.,125.5); }
    static inline FVector Grip(int S){ return FVector(-5.,S*34.,7.); }
    static inline FVector Pivot(int I){ return FVector(I<2?69.:-69.,Side(I)*17.,34.); }
    static inline FVector UpperPin(int I){ return FVector(I<2?69.:-69.,Side(I)*23.,74.); }
    static inline FVector LinkPin(){ return FVector(0.,22.5,-4.5); }
    static inline double Unit(double V){return BWMotor::Limit(V,0.,1.);}
    static inline double Turn(const FMotorState& S){return BWMotor::Limit(S.Steer,-1.,1.);}
    // The inclined steering column turns its two grips about the same axis.
    static inline FQuat Bars(const FMotorState& S)
    {
        using namespace BWMotor;
        return Pitch(13.)*Yaw(Turn(S)*26.)*Pitch(-13.);
    }
    static inline FVector Hand(int I,const FMotorState& S)
    {
        return Stem()+Bars(S).RotateVector(Grip(I));
    }
    static inline FQuat HandFrame(int I,const FMotorState& S)
    {
        using namespace BWMotor;
        const double Roll=I>0?Unit(S.Throttle)*16.:0.;
        return Bars(S)*Yaw(I*12.)*Spin(-I*4.)*Pitch(-4.+Roll);
    }
    static inline FQuat Swing(int I,const FRide& Ride)
    {
        using namespace BWMotor;
        const auto D=Limit(Ride.WheelZ[I],-TravelDown,TravelUp);
        return Spin(Side(I)*std::asin(D/36.)/Radians)*Yaw(Side(I)>0?0.:180.);
    }
    static inline FVector Hub(int I,const FRide& Ride)
    {
        return Pivot(I)+Swing(I,Ride).RotateVector(FVector(0.,36.,0.));
    }
    static inline FVector LowerPin(int I,const FRide& Ride)
    {
        return Pivot(I)+Swing(I,Ride).RotateVector(LinkPin());
    }
    static inline double Steering(int I,const FMotorState& S)
    {
        // The inside wheel sweeps a tighter circle than the outside wheel.
        using namespace BWMotor;
        const double T=Turn(S);
        const double Tan=std::tan(T*25.*Radians);
        return I>=2?0.:std::atan(Tan/(1.-Side(I)*(53./138.)*Tan))/Radians;
    }
    static inline double RPM(const FMotorState& S)
    {
        const double Thrust=Unit(std::abs(S.Throttle));
        const double V=Unit(std::abs(S.Speed)/3250.);
        return 1350.+5850.*Unit(Thrust*(.67-.28*V)+V*.61);
    }
    struct FSeat
    {
        FQuat Pelvis,Torso,Head;
        FVector Hips,Waist,Neck,Eye,Camera;
        FVector Shoulder(int S) const {return Waist+Torso.RotateVector(FVector(3.1,S*20.2,42.4));}
    };
    static inline FSeat Seat(const FMotorState& S,const FRide& Ride)
    {
        using namespace BWMotor;
        const double Lift=Unit(Ride.Stand),Drop=Unit(Ride.Landing);
        const double V=Unit(std::abs(S.Speed)/2250.);
        const double T=Turn(S),Lean=T*(.31+.69*V);
        const double Look=Limit(std::remainder(S.Yaw,360.),-145.,145.);
        FSeat R;
        R.Hips=FVector(-24.+8.*Lift+3.*Drop,1.8*Lean,96.+14.*Lift-2.7*Drop);
        R.Pelvis=Yaw(T*2.7)*Pitch(-5.-10.*Lift-6.*Drop)*Spin(-2.2*Lean);
        R.Waist=R.Hips+R.Pelvis.RotateVector(FVector(0,0,9));
        R.Torso=Yaw(7.*T+.031*Look)*Pitch(-14.-14.*Lift-5.*V-8.*Drop)*Spin(-10.*Lean);
        R.Neck=R.Waist+R.Torso.RotateVector(FVector(1.,0.,50.5));
        R.Head=Yaw(Limit(Look*.77+6.*T,-77.,77.))*Pitch(Limit(S.Pitch*.69,-41.,41.)-3.)*Spin(-5.*Lean);
        R.Eye=R.Neck+R.Head.RotateVector(FVector(10,0,14));
        // A small rearward camera offset keeps the physical handlebar and
        // readouts in frame. The visible helmet and impact centers use Eye.
        R.Camera=FVector(-25.+9.*Lift+3.*Drop,8.*Lean,153.+7.5*Lift-4.*Drop);
        return R;
    }
    struct FLeg {FVector Hip,Knee,Ankle;};
    static inline FLeg Leg(int I,const FSeat& Rider)
    {
        using namespace BWMotor;
        const auto Hip=Rider.Hips+Rider.Pelvis.RotateVector(FVector(0.,I*9.5,0.));
        const auto Ankle=Peg(I)+FVector(0.,0.,10.);
        const auto D=Ankle-Hip;
        const double Span=Limit(Length(D),.01,83.98);
        const auto Axis=D*(1./Span);
        const auto Pole=FVector(1.,I*.68,.04);
        const auto Out=Pole-Axis*Dot3(Axis,Pole);
        const auto Knee=Hip+D*.5+Out*(std::sqrt(42.*42.-Span*Span*.25)/Length(Out));
        return {Hip,Knee,Ankle};
    }
    static inline FQuat Panel()
    {
        return BWMotor::Pitch(-23.);
    }
    static inline void Instruments(FMotorPose& P,const FMotorState& S)
    {
        using namespace BWMotor;
        const auto Q=Panel();
        const auto At=[&](double X,double Y,double Z){return Cluster()+Q.RotateVector(FVector(X,Y,Z));};
        // One permanently bound drum per decimal place. A fixed aperture
        // exposes one luminous glyph. Speed changes need no material swaps.
        int N=int(Limit(std::abs(S.Speed)*.036+.5,0.,999.));
        for(int I=1;I>=-1;--I)
        {
            P.Add(TEXT("MotQuadDigit"),At(8.43,I*3.22,.84),Q*Pitch(36.*(N%10)),Atlas);
            N/=10;
        }
        P.Add(TEXT("MotQuadNeedle"),At(-.39,-11.66,.3),Q*Spin(133.-266.*RPM(S)/8500.),Atlas);
        P.Add(TEXT("MotQuadRose"),At(-.22,11.66,.3),Q*Spin(std::remainder(S.Course,360.)),Atlas);
        const double G=S.Speed< -40.?-1.:S.Speed>40.?1.:S.Throttle<-.12?-1.:S.Throttle>.12?1.:0.;
        P.Add(TEXT("MotQuadRange"),At(-.19,G*1.41,-4.39),Q,Atlas);
    }
    static inline FMotorPose Pose(const FMotorState& S,const FRide& Ride={},bool Damaged=false)
    {
        using namespace BWMotor;
        const auto& Data=Spec();
        FMotorPose P;
        const auto Rig=Seat(S,Ride);
        P.Eye=Rig.Camera;
        P.Optic=P.Muzzle=P.Aux=P.Eye;
        P.View=Yaw(Limit(std::remainder(S.Yaw,360.),-Data.MaxYaw,Data.MaxYaw))*
               Pitch(Limit(S.Pitch,Data.MinPitch,Data.MaxPitch));
        P.Aim=P.View.RotateVector(FVector(1,0,0));
        const bool Low=S.Low && !S.Inside;
        const auto I=Yaw(0.);
        P.Add(Low?TEXT("MotQuadLow"):Damaged?TEXT("MotQuadHit"):TEXT("MotQuad"),FVector(0,0,0),I,Atlas);
        P.Add(Low?TEXT("MotQuadBarsLow"):TEXT("MotQuadBars"),Stem(),Bars(S),Atlas);
        const double Travel=std::remainder(S.Travel,2.*3.14159265358979323846*Radius);
        const auto Roll=Pitch(-Travel/(Radius*Radians));
        // The tall inner foot guards obscure all four wheels in first
        // person. Spend those two front wheel slots on the visible vest
        // and waist so a shoulder check never reveals a hollow torso.
        for(int K=0;K<(S.Inside?0:4);++K)
        {
            const auto Axis=Yaw(Steering(K,S))*Roll*Yaw(Side(K)>0?0.:180.);
            P.Add(Low?TEXT("MotQuadTireLow"):TEXT("MotQuadTire"),Hub(K,Ride),Axis,Atlas);
        }
        if(Low)return P;
        if(!S.Inside)
        {
            for(int K=0;K<4;++K)
            {
                P.Add(TEXT("MotQuadLink"),Pivot(K),Swing(K,Ride),Atlas);
                const auto A=LowerPin(K,Ride),D=UpperPin(K)-A;
                P.Add(TEXT("MotQuadShock"),A,Along(D),Atlas);
                P.Part[P.Count-1].Pose=FTransform(Along(D),A,FVector(Length(D)/48.,1.,1.));
            }
        }
        Instruments(P,S);
        if(S.Inside)
        {
            P.Add(TEXT("MotQuadVest"),Rig.Camera,Yaw(Turn(S)*3.),TEXT("Arm"));
            P.Add(TEXT("MotQuadBelt"),Rig.Hips,Rig.Pelvis,TEXT("Arm"));
            for(int J=-1;J<=1;J+=2)
            {
                // Bring the shoulder back by the helmet camera offset so the
                // upper sleeve stays below the rider's peripheral vision.
                P.Eye=Rig.Camera+FVector(8.,0.,2.);
                OperatorArm(P,J,Hand(J,S),HandFrame(J,S)*Spin(J*90.),Yaw(Turn(S)*3.),.93);
                P.Part[P.Count-1].Name=J<0?TEXT("MotQuadArmL"):TEXT("MotQuadArmR");
            }
            P.Eye=Rig.Camera;
            for(int J=-1;J<=1;J+=2)
            {
                const auto L=Leg(J,Rig);
                P.Add(J<0?TEXT("MotQuadThighL"):TEXT("MotQuadThighR"),L.Hip,Along(L.Knee-L.Hip),TEXT("Arm"));
                P.Add(J<0?TEXT("MotQuadBootL"):TEXT("MotQuadBootR"),L.Ankle,Along(L.Knee-L.Ankle),TEXT("Arm"));
            }
        }
        return P;
    }
}

