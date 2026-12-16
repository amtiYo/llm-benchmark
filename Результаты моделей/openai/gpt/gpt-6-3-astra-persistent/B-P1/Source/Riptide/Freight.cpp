#include "TideWorld.h"
#include "HalcyonPoses.h"

namespace Tide
{
namespace
{
constexpr double Carry=19.2;
constexpr double Cruise=68.;
constexpr double Approach=23.;
constexpr double Settle=1.48;
constexpr double CanopySpeed=10.6;
constexpr double DropAtSettle=Settle*(1.15+Settle*4.905);
}

T FFreight::Pose(double Now)const
{
    double U=Now-Release;
    // Integral of a smooth speed ramp with a level pass over the drop zone.
    // The approach has a shallow yaw correction, the exit is a climbing turn.
    double D=U*Cruise-(Cruise-Approach)*FMath::Atan(U*.34)/.34-Carry;
    double E=FMath::Max(U-1.6,0.);
    double Turn=(E-4.9*FMath::Atan(E/4.9))*Bank*37.;
    double Greater=FMath::Max(0.,-U-2.8);
    Turn+=(Greater-5.3*FMath::Atan(Greater/5.3))*Bank*19.;
    double Speed=Cruise-(Cruise-Approach)/(1.+U*U*.34*.34);
    double Lateral=Bank*(37.*E*E/(24.01+E*E)-19.*Greater*Greater/(28.09+Greater*Greater));
    double Roll=(Step(1.2,4.1,U)*Step(14.,6.,U)*29.+Step(-13.,-7.,U)*Step(-2.,-6.,U)*15.)*Bank;
    double Lift=Step(2.,21.,U)*169.+Step(-2.8,-19.,U)*96.;
    double Climb=Step(1.7,8.,U)*Step(21.,14.,U)*11.-Step(-19.,-13.,U)*Step(-2.,-9.,U)*6.;
    V P=Flat(Destination)+Axis*D+Side(Axis)*Turn+Z(Altitude+Lift);
    return T(R(Climb,AngleTo(Axis*Speed+Side(Axis)*Lateral),Roll),P);
}

V FFreight::Cargo(double Now)const
{
    double U=FMath::Max(0.,Now-Release);
    double S=FMath::Max(0.,U-Settle);
    double Fall=U<Settle?U*(1.15+U*4.905):DropAtSettle+CanopySpeed*S+1.93*(1.-FMath::Exp(-2.61*S));
    V P=Flat(Destination)-Axis*(Carry*FMath::Exp(-U*Approach/Carry));
    P.Z=Altitude+HalcyonPoses::Release().Z-Fall;
    double Sway=Step(.2,2.,S)*Step(0.,13.,P.Z-Destination.Z);
    P+=Side(Axis)*(FMath::Sin(S*1.358)*.69*Sway);
    return P;
}

void FMatch::Resupply()
{
    if(Time>=SupplyAt-29.&&Radius>98.&&Freight.Released)
    {
        V Chosen=Target;
        double Best=-1.e6;
        FRandomStream Survey(NoiseBits(Seed+uint32(SupplyAt*13.4)));
        TArray<int32> Close;
        for(int K=0;K<39;++K)
        {
            V P=Ground(Target+Dir(Survey.FRand()*360.)*((.106+.61*Survey.FRand())*TargetRadius));
            double Grade=Normal(P).Z;
            double Below=Floor(P,270.);
            Collect(P,2.4,Close);
            double Score=Survey.FRand()*4.-FMath::Abs(V::Dist2D(Target,P)-TargetRadius*.47)*.009;
            if(P.Z<1.3)Score-=50.;
            if(Grade<.951)Score-=21.;
            if(!Close.IsEmpty()||Below-P.Z>.3)Score-=32.;
            for(const auto& U:Rides)if(U.Active&&V::DistSquared2D(P,U.P)<30.)Score-=17.;
            if(Score>Best){Chosen=P;Best=Score;}
        }
        Freight={};
        Freight.Release=SupplyAt;
        Freight.Released=false;
        Freight.Destination=Chosen;
        Freight.Destination.Z=FMath::Max(.0,Floor(Chosen,270.,.21))+.4;
        Freight.Axis=Dir(Survey.FRand()*360.);
        Freight.Bank=Survey.FRand()>.5?1.:-1.;
        Freight.Altitude=FMath::Max(166.+Survey.FRand()*19.,Freight.Destination.Z+115.);
        // Leave clearance for mountains and the turbines on their crests.
        for(int I=-60;I<=60;++I)
        {
            T FramePose=Freight.Pose(SupplyAt+I*.26);
            V P=FramePose.GetTranslation();
            for(int J=-1;J<=1;++J)
            {
                V GroundP=P+Side(Freight.Axis)*(J*18.);
                double Extra=Floor(GroundP,346.,.5)+28.-P.Z;
                if(Extra>0.)Freight.Altitude+=Extra;
            }
        }
    }
    if(Freight.Released)return;
    if(!Freight.Announced&&Time>=Freight.Release-8.3)
    {
        Freight.Announced=true;
        Tell(TEXT("HALCYON INBOUND"),TEXT("Cache landing marked in amber"),2.53,RGB(0xffcd6b));
        Sound(TEXT("supply"),Freight.Destination,.92,.89,true);
    }
    if(Time<Freight.Release)return;
    Freight.Released=true;
    SupplyAt=Time+Roll(65.,83.);
    SpawnItem(ELoot::Supply,Freight.Cargo(Time),SimRNG.RandRange(0,4),2,1);
    auto& Box=Items.Last();
    Box.Fall=Freight.Destination.Z;Box.Beacon=true;Box.Release=Freight.Release;Box.Yaw=AngleTo(Freight.Axis);
    Tell(TEXT("CACHE RELEASED"),TEXT("Follow the amber canopy"),2.33,RGB(0xffcd6b));
    Sound(TEXT("canopy"),Box.P,.73,.68);
}

void FMatch::FallSupply(FItem& Box)
{
    if(Box.Release<0.)Box.P.Z-=Dt*12.7;
    else
    {
        Box.P=Freight.Cargo(Time);
        if(Box.P.Z<Box.Fall+2.)Box.Fall=FMath::Max(0.,Floor(Box.P,Box.P.Z+.77,.21))+.4;
    }
    if(Box.P.Z>Box.Fall)return;
    Box.P.Z=Box.Fall;Box.Fall=0.;
    // A cushion of dust vents out under the pod on contact.
    Burst(Box.P,RGB(0xd0a76e),1,1.38);
    Burst(Box.P,RGB(0xffb345),3,.64);
    Sound(TEXT("land"),Box.P,1.25,.84);
}
}
