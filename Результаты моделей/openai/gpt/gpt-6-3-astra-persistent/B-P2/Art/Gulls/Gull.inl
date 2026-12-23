#pragma once
#include <cmath>

// Each bird faces +X on a perch whose surface is at local Z=0.
// Compose Part[i].Pose * Flock(Time,LaunchAge,Seed) * PerchRoot.
namespace BWGull
{
    enum EModel : int
    {
        Body, Head, Feet, Fold, ArmL, ArmR, HandL, HandR,
        PerchLow, SpreadLow, GlideLow, Beat0Low, Beat1Low, Beat2Low, Beat3Low,
        Beat4Low, Beat5Low, Beat6Low, Beat7Low, Models
    };
    inline const TCHAR* Mesh(int I)
    {
        static const TCHAR* const Names[]={
            TEXT("GullBody"), TEXT("GullHead"), TEXT("GullFeet"), TEXT("GullFold"),
            TEXT("GullArmL"), TEXT("GullArmR"), TEXT("GullHandL"), TEXT("GullHandR"),
            TEXT("GullPerchLow"), TEXT("GullSpreadLow"), TEXT("GullGlideLow"),
            TEXT("GullBeat0Low"), TEXT("GullBeat1Low"), TEXT("GullBeat2Low"),
            TEXT("GullBeat3Low"), TEXT("GullBeat4Low"), TEXT("GullBeat5Low"),
            TEXT("GullBeat6Low"), TEXT("GullBeat7Low")
        };
        return Names[I];
    }
    struct FGullPart
    {
        const TCHAR* Name = nullptr;
        FTransform Pose;
    };
    struct FGullPose
    {
        int Num = 0;
        FGullPart Part[7];
    };
    namespace Detail
    {
        constexpr double Tau = 6.283185307179586;
        inline double Unit(double X) { return X<0 ? 0 : (X>1 ? 1 : X); }
        inline double Smooth(double X)
        {
            X=Unit(X);
            return X*X*(3.-2.*X);
        }
        inline double Mix(double A,double B,double T) { return A+(B-A)*T; }
        inline FQuat Rot(double Roll,double Pitch,double Yaw)
        {
            const double SX=std::sin(.5*Roll),CX=std::cos(.5*Roll);
            const double SY=std::sin(.5*Pitch),CY=std::cos(.5*Pitch);
            const double SZ=std::sin(.5*Yaw),CZ=std::cos(.5*Yaw);
            return FQuat(SX*CY*CZ-CX*SY*SZ,CX*SY*CZ+SX*CY*SZ,
                         CX*CY*SZ-SX*SY*CZ,CX*CY*CZ+SX*SY*SZ);
        }
        inline FQuat Compose(FQuat A,FQuat B)
        {
            return FQuat(A.W*B.X+A.X*B.W+A.Y*B.Z-A.Z*B.Y,
                         A.W*B.Y-A.X*B.Z+A.Y*B.W+A.Z*B.X,
                         A.W*B.Z+A.X*B.Y-A.Y*B.X+A.Z*B.W,
                         A.W*B.W-A.X*B.X-A.Y*B.Y-A.Z*B.Z);
        }
        inline double Hash(double Seed,double K)
        {
            const double A=std::sin(Seed*31.719+K*9.137)*1671.31;
            return A-std::floor(A);
        }
        inline double Phase(double Age,double Time,double Seed)
        {
            const double Frequency=2.634+.41*Hash(Seed,1.);
            return Tau*(.25+Frequency*(Age-.292))+.357*std::sin(Time*1.83+Seed)*Smooth((Age-.5)/1.8);
        }
        inline double Amplitude(double Age,double Time,double Seed)
        {
            const double Air=std::sin(1.37*Time+Seed)+.65*std::sin(.74*Time+Seed*3.1);
            const double Pulse=Smooth(.63+1.23*Air);
            return Mix(1.26,Mix(.044,.94,Pulse),Smooth((Age-.47)/1.84));
        }
        inline FGullPose Assemble(double Time,double Age,double Seed,double Bank,
                                  double Cycle,double Effort)
        {
            FGullPose Rig;
            auto Put=[&](int Key,FQuat Q,FVector P,FVector Scale=FVector(1.,1.,1.))
            {
                Rig.Part[Rig.Num++]={Mesh(Key),FTransform(Q,P,Scale)};
            };
            const double T=Time+Seed*3.174;
            const double Air=Smooth((Age-.166)/.283);
            const double Alert=Smooth(Age/.113);
            const double Push=std::sin(.5*Tau*Smooth(Age/.182));
            const double Bound=Smooth((Age-.112)/.067)*(1.-Smooth((Age-.18)/.225));
            const double Launch=Smooth((Age-.122)/.171);
            const double FoldLeg=Smooth((Age-.237)/.429);
            const double Flap=std::sin(Cycle);
            const double Recover=std::cos(Cycle);
            const double Breath=.023*std::sin(2.94*T)+.011*std::cos(T*.91);
            const double Pitch=Mix(.227+Breath-.123*Push+.172*Bound,
                                   .064-.037*Effort*Flap+.018*std::sin(T*.89),Air);
            const double Roll=Mix(.034*std::sin(T*1.37),.049*std::cos(T*1.21),Air)+Bank*Air;
            const FQuat Tilt=Rot(Roll,-Pitch,0.);
            const double Toe=1.-.196*Push+.112*Bound;
            const FVector Hip(-1.5,0,-4.32);
            const FVector Ankle(0,0,14.01*Toe);
            const FVector Stand=Ankle-Tilt.RotateVector(Hip);
            const FVector Flight(0,0,20.23-.91*Effort*Flap+.47*std::sin(T*2.47));
            const FVector Center=Stand+(Flight-Stand)*Air;
            Put(Body,Tilt,Center);
            const double Gaze=.83*std::sin(.74*T+1.43)+.58*std::sin(T*1.88);
            const double Scan=(Smooth(.51+Gaze)-.5)*1.84+.16*std::sin(1.36*T);
            const double Nod=Smooth(4.7*(std::sin(T*1.31+.8)+.31*std::sin(T*3.17)-.941));
            const double Turn=Mix(Scan,.084*std::sin(T*.94),Alert);
            const double Look=Mix(.052+.079*std::cos(1.71*T)+.42*Nod,.015+.052*std::sin(T*1.41),Alert);
            const FVector HeadPoint(Mix(12.94,16.57,Air)+.41*Nod*(1.-Alert),
                                    1.53*std::sin(Turn)*(1.-Alert),
                                    Mix(8.27-1.6*Nod*(1.-Alert)-1.9*Push,5.69,Air));
            Put(Head,Rot(.28*Roll,Look,Turn),Center+Tilt.RotateVector(HeadPoint));
            const FVector HipPoint=Center+Tilt.RotateVector(Hip);
            Put(Feet,Rot(Roll*Air,2.087*FoldLeg-.324*Bound,0.),HipPoint,
                FVector(Mix(1.,.51,FoldLeg),Mix(1.,.66,FoldLeg),Mix(Toe,.867,FoldLeg)));
            if(Age<.122)
            {
                Put(Fold,Tilt,Center,FVector(1.,1.+.082*Alert,1.));
                return Rig;
            }
            // The humerus/forearm panel opens first. The wrist lags on each
            // power stroke and sweeps back more strongly on recovery.
            const double Upstroke=Smooth(.5+Recover*.5)*Effort*Launch;
            const double RollArm=Mix(.113,.149+.619*Effort*Flap,Launch);
            const double RollHand=Mix(-.042,-.082+.798*Effort*std::sin(Cycle-.52),Launch);
            const double Sweep=Mix(1.274,.035*std::sin(Cycle+.18)*Effort,Launch);
            const double Foldback=Mix(1.538,.042+.217*Upstroke,Launch);
            const double Twist=Mix(-.043,.061*Effort*Recover,Launch);
            const FVector SizeA(Mix(.33,1.,Launch),Mix(.487,1.,Launch),1.);
            const FVector SizeB(Mix(.42,1.,Launch),Mix(.666,1.,Launch),1.);
            for(int I=0;I<2;++I)
            {
                const double S=I?1.:-1.;
                const FVector Socket(5.7,S*4.7,3.8);
                const FVector Shoulder=Center+Tilt.RotateVector(Socket);
                const FQuat Upper=Compose(Tilt,Rot(S*RollArm,Twist,S*Sweep));
                const FQuat Lower=Compose(Tilt,Rot(S*RollHand,Twist-.134*Upstroke,S*Foldback));
                const FVector Wrist=Shoulder+Upper.RotateVector(FVector(1.7*SizeA.X,28.3*S*SizeA.Y,-1.));
                Put(I?ArmR:ArmL,Upper,Shoulder,SizeA);
                Put(I?HandR:HandL,Lower,Wrist,SizeB);
            }
            return Rig;
        }
        // Fixed poses used to build the single-piece distant silhouettes.
        inline FGullPose Reference(int Key)
        {
            const double A=Key==PerchLow ? -1. : (Key==SpreadLow ? .204 : 5.);
            const double P=Key==SpreadLow ? Phase(A,0.,0.) : (Key-Beat0Low)*Tau/8.;
            return Assemble(1.92,A,0.,0.,P,Key==GlideLow ? .0 : .911);
        }
    }

    // Negative LaunchAge holds the perch. Zero starts a short crouch and a
    // push off. For a permanent flyer start LaunchAge at 3 or higher.
    inline FGullPose Pose(double Time,double LaunchAge,double Seed,bool Low=false,double BankDegrees=0.)
    {
        using namespace Detail;
        const double A=LaunchAge<0 ? 0. : LaunchAge;
        const double P=Phase(A,Time,Seed);
        const double E=Amplitude(A,Time,Seed);
        const double Bank=BankDegrees*Tau/360.;
        if(!Low)return Assemble(Time,A,Seed,Bank,P,E);
        const int Frame=static_cast<int>(std::floor(8.*std::fmod(P/Tau+4.,1.)+.5))%8;
        const int Key=A<.122 ? PerchLow : (A<.231 ? SpreadLow : (E<.325 ? GlideLow : Beat0Low+Frame));
        FGullPose Rig;
        const double D=Smooth((A-.16)/.37);
        const FQuat Q=Rot((Bank+.044*std::cos(Time+Seed))*D,0,0);
        const FVector H(0,0,20.23);
        Rig.Part[Rig.Num++]={Mesh(Key),FTransform(Q,H-Q.RotateVector(H))};
        return Rig;
    }

    // An optional unobstructed, local departure path. It starts along +X,
    // fans left or right, then crosses the wind in a broad drifting orbit.
    // The returned root includes flight bank, so leave Pose's bank at zero.
    inline FTransform Flock(double Time,double LaunchAge,double Seed)
    {
        using namespace Detail;
        (void)Time;
        const double T=LaunchAge-.166;
        if(T<=0)return FTransform(FQuat(0,0,0,1),FVector(0,0,0));
        const double V=941.+243.*Hash(Seed,2.);
        const double R=2031.+1447.*Hash(Seed,3.);
        const double Run=2198.+1683.*Hash(Seed,4.);
        const double Sign=Hash(Seed,5.)>.5 ? 1. : -1.;
        const double H=1380.+1124.*Hash(Seed,6.);
        const double W=.153+.116*Hash(Seed,7.);
        const double Fan=(Hash(Seed,8.)-.5)*.84;
        const double Pulse=std::exp(-T/.467);
        const double S=(T-.341*(1.-Pulse))*V;
        const double Speed=(1.-(.341/.467)*Pulse)*V;
        const double Over=S>Run ? S-Run : 0.;
        const double Arc=Over/R;
        const double Bend=Smooth(.5+(S-Run)/(.96*V));
        const double Spin=Sign*Arc;
        const double Wave=1.-std::exp(-T*.61);
        const double DW=.61*(1.-Wave);
        const double P=Seed+T*W;
        const double X=S-Over+R*std::sin(Arc);
        const double Y=R*Sign*(1.-std::cos(Arc));
        const double DX=Speed*std::cos(Spin);
        const double DY=Speed*std::sin(Spin);
        const double U=Fan*Wave;
        const double C=std::cos(U),D=std::sin(U);
        const double RX=X*C-Y*D,RY=X*D+Y*C;
        const double LX=711.*Wave*Wave*std::sin(P);
        const double LY=523.*Wave*Wave*std::cos(.87*P);
        const double VX=DX*C-DY*D-Fan*DW*RY+711.*Wave*(2.*DW*std::sin(P)+W*Wave*std::cos(P));
        const double VY=DX*D+DY*C+Fan*DW*RX+523.*Wave*(2.*DW*std::cos(.87*P)-.87*W*Wave*std::sin(.87*P));
        const double Crest=std::exp(-428.*T/H);
        const double Height=H*(1.-Crest)+153.*Wave*Wave*std::sin(2.11*P);
        const double Yaw=std::atan2(VY,VX);
        const double Roll=-Sign*std::atan2(V*V,981.*R)*Bend-.151*Fan*Wave-.071*Wave*std::sin(P);
        const double Climb=Wave*(.376*Crest+.026*std::cos(2.11*P));
        return FTransform(Rot(Roll,-Climb,Yaw),FVector(RX+LX,RY+LY,Height));
    }
}
