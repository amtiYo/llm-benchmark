#pragma once
#include "TideWorld.h"

namespace Tide::Boarding
{
// The first three pairs occupy the actual cushions. Further pilots approach
// around the shoulders of the forward bulkhead in two staggered files.
inline void Dispatch(TArray<FPilot>& Pilots0,double Deadline)
{
    TArray<int32,TInlineAllocator<40>> Queue;
    for(int I=1;I<Pilots0.Num();++I) Queue.Add(I);
    Queue.Sort([&](int A,int B){return Pilots0[A].JumpAt<Pilots0[B].JumpAt;});
    double Next=1.36;
    for(int N=0;N<Queue.Num();++N)
    {
        FPilot& A=Pilots0[Queue[N]];
        A.CabinSeat=N;
        A.JumpAt=FMath::Clamp(A.JumpAt,Next,Deadline-.23*(Queue.Num()-N));
        Next=A.JumpAt+(N<6?.36:.23);
    }
}
inline int Bench(int Seat){return Seat&1?1:-1;}
inline double Lane(int Seat){return Bench(Seat)*.673;}
inline double RampAge(double Age)
{
    // At 138 ms the first-person motion crosses the ramp hinge. Other
    // pilots approach it on foot and take the same 340 ms to clear the lip.
    return Age<.34?Mix(.1383470281,.34,Sat(Age/.34)):Age;
}
struct FRoute
{
    V P=V::ZeroVector;
    double Face=0.,Pace=0.,Progress=0.,Seat=0.,Start=0.;
    bool Visible=true;
    FRoute(int N,double Until)
    {
        const double S=Bench(N);
        V Tangent=-V::ForwardVector;
        if(N<6)
        {
            constexpr int Slots[]={0,0,2,1,3,3};
            const double X=-1.932+.717*Slots[N];
            const V A(X,S*1.456,.01),B(X,S*.673,.01),C0(-2.39,S*.673,.01);
            const double Length=(2.39+X)+.783-.306*FMath::Min(.783,2.39+X);
            Start=Length/3.91+.114;
            Seat=Sat((Until-Start)/.75);
            double T0=Sat(1.-Until/Start);
            double U=T0*T0*(1.97-.97*T0);
            P=FMath::Lerp(FMath::Lerp(A,B,U),FMath::Lerp(B,C0,U),U);
            Tangent=FMath::Lerp(B-A,C0-B,U);
            const V Mid=FMath::Lerp(FMath::Lerp(A,B,U*.5),FMath::Lerp(B,C0,U*.5),U*.5);
            Progress=(Mid-A).Size()+(P-Mid).Size();
            Pace=Step(.0,.37,T0)*Mix(.63,1.,T0);
        }
        else
        {
            const V A(7.65,S*1.91,.01),B(7.56,S*.56,.01),C0(6.48,S*.506,.01);
            constexpr double Travel=4.79;
            constexpr double Bend=2.06;
            Start=(Bend+8.87)/Travel;
            Visible=Until<=Start;
            Progress=FMath::Max(.0,(Start-Until)*Travel);
            Pace=1.;
            if(Progress<Bend)
            {
                double U=Progress/Bend;
                P=FMath::Lerp(FMath::Lerp(A,B,U),FMath::Lerp(B,C0,U),U);
                Tangent=FMath::Lerp(B-A,C0-B,U);
            }
            else
            {
                P=C0-V::ForwardVector*(Progress-Bend);
                P.Y+=S*.167*Step(3.43,.67,P.X);
            }
        }
        Face=AngleTo(Tangent);
    }
};
}
