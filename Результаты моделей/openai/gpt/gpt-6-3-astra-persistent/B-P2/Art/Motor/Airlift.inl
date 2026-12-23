#pragma once
// Local-space D-76 cargo bay. Attach parts 1..7 to the root at part 0.
// The last mesh switches at the green light. Other mesh names are constant.
#include <cmath>
namespace BWAirlift
{
    enum : int { Parts = 8, Signal = 7 };
    struct FPart
    {
        const TCHAR* Name = nullptr;
        FTransform Pose;
    };
    struct FPose
    {
        int Count = Parts;
        FPart Part[Parts];
        double Open = 0;
        bool Green = false;
        FVector Tip = FVector(0,0,0);
    };
    static inline double Slide(double T)
    {
        // Ease the pistons up to a constant speed and then back to rest.
        constexpr double Blend=.21;
        if (T<=0.) return 0.;
        if (T>=1.) return 1.;
        if (T<Blend) return .5*T*T/(Blend*(1.-Blend));
        if (T>1.-Blend) return 1.-.5*(1.-T)*(1.-T)/(Blend*(1.-Blend));
        return (T-.5*Blend)/(1.-Blend);
    }
    static inline FQuat Tilt(double Radians)
    {
        return FQuat(0,std::sin(.5*Radians),0,std::cos(.5*Radians));
    }
    static inline FPose Pose(double Clock,double Clear=5.8)
    {
        FPose P;
        const double T=1.+(Clock-Clear)/3.8;
        const double Deck=Slide(T);
        const double Fold=Slide((T-.085)/.87);
        const double Down=-std::atan2(80.,380.);
        constexpr double D=.017453292519943295769;
        const double Angle=24.*D+(Down-24.*D)*Deck;
        const FQuat Main=Tilt(Angle);
        const FQuat Leaf=Tilt(Angle+55.*D*(1.-Fold));
        const FVector Hinge(-670,0,0);
        const FVector Joint=Hinge+Main.RotateVector(FVector(-255,0,0));
        P.Tip=Joint+Leaf.RotateVector(FVector(255.-std::sqrt(380.*380.+80.*80.),0,0));
        const double Gap=(234.5-P.Tip.Z)/314.5;
        P.Open=Deck>=1. ? 1. : (Gap<0. ? 0. : (Gap>1. ? 1. : Gap));
        P.Green=Clock>=Clear;
        const FTransform Identity(FQuat(0,0,0,1),FVector(0,0,0));
        P.Part[0]={TEXT("MotBay"),Identity};
        P.Part[1]={TEXT("MotRamp"),FTransform(Main,Hinge)};
        P.Part[2]={TEXT("MotRampLip"),FTransform(Leaf,Joint)};
        for(int I=0;I<2;++I)
        {
            const double Y=I==0 ? -182. : 182.;
            const FVector A(-656,Y,217);
            const FVector B=Hinge+Main.RotateVector(FVector(-232,Y,13));
            const FQuat Axis=Tilt(std::atan2(B.Z-A.Z,A.X-B.X));
            P.Part[3+I*2]={TEXT("MotRampStrut"),FTransform(Axis,A)};
            P.Part[4+I*2]={TEXT("MotRampRod"),FTransform(Axis,B)};
        }
        P.Part[Signal]={P.Green ? TEXT("MotBayGreen") : TEXT("MotBayRed"),Identity};
        return P;
    }
}
