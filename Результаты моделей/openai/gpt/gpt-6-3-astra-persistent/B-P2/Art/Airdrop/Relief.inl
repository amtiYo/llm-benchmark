#pragma once
// Cargo delivery rig. Coordinates in centimetres, +X forward, Z=0 at skid feet.
// Supply the same seed to each frame. All transforms are relative to the pallet
// datum and are composed as Part[I].Pose * Root in the scene.
#include <cmath>

namespace BWAirdrop
{
    enum EModel : int { Cargo, Opened, Bridle, Main, Drogue, Spent, Spill, Models };
    struct FSocket { FVector Center; float Yaw; };
    inline const FSocket Loot[] = {
        { FVector(150,0,0), -90.f },
        { FVector(0,145,0), 0.f },
        { FVector(0,-145,0), 180.f }
    };
    inline const FVector Smoke(73,-93,5);
    inline const FVector ClosedCenter(0,0,62.5), ClosedExtent(80,70,62.5);
    inline const FVector OpenCenter(0,0,11.5), OpenExtent(80,70,11.5);

    struct FDropPiece
    {
        const TCHAR* Name = nullptr;
        FTransform Pose;
    };
    struct FDropPose
    {
        int Num = 0;
        FDropPiece Part[8];
    };
    inline const TCHAR* Mesh(int Model,bool Low=false)
    {
        static const TCHAR* const NearNames[]={
            TEXT("ReliefCargo"), TEXT("ReliefOpen"), TEXT("ReliefBridle"),
            TEXT("ReliefMain"), TEXT("ReliefDrogue"), TEXT("ReliefSpent"), TEXT("ReliefSpill")
        };
        static const TCHAR* const FarNames[]={
            TEXT("ReliefCargoLow"), TEXT("ReliefOpenLow"), TEXT("ReliefBridleLow"),
            TEXT("ReliefMainLow"), TEXT("ReliefDrogueLow"), TEXT("ReliefSpentLow"), TEXT("ReliefSpillLow")
        };
        return (Low ? FarNames : NearNames)[Model];
    }
    namespace Detail
    {
        inline double Unit(double X) { return X<0 ? 0 : (X>1 ? 1 : X); }
        inline double Smooth(double X)
        {
            X=Unit(X);
            return X*X*(3.-2.*X);
        }
        inline double Mix(double A,double B,double T) { return A+(B-A)*T; }
        inline FQuat Rot(double Roll,double Pitch,double Yaw)
        {
            // Angles in radians, X then Y then Z.
            double SX=std::sin(.5*Roll),CX=std::cos(.5*Roll);
            double SY=std::sin(.5*Pitch),CY=std::cos(.5*Pitch);
            double SZ=std::sin(.5*Yaw),CZ=std::cos(.5*Yaw);
            return FQuat(SX*CY*CZ-CX*SY*SZ,CX*SY*CZ+SX*CY*SZ,
                         CX*CY*SZ-SX*SY*CZ,CX*CY*CZ+SX*SY*SZ);
        }
        inline FTransform Span(FVector A,FVector B)
        {
            const FVector D=B-A;
            const double R=std::sqrt(D.X*D.X+D.Y*D.Y);
            const double Length=std::sqrt(R*R+D.Z*D.Z);
            return FTransform(Rot(0,std::atan2(R,D.Z),std::atan2(D.Y,D.X)),A,FVector(1.,1.,.01*Length));
        }
    }

    // Age is continuous seconds since release. Use Age >= 3 to start under a
    // fully open canopy. Until impact use Landed = -1, then advance it in seconds
    // since touchdown. The descent path and root heading belong to gameplay.
    inline FDropPose Pose(double Age,double Landed=-1.,bool Open=false,bool Low=false,double Seed=0.)
    {
        using namespace Detail;
        FDropPose Out;
        auto Put=[&](int Model,const FTransform& Relative)
        {
            Out.Part[Out.Num++]={Mesh(Model,Low),Relative};
        };
        const bool Ground=Landed>=0;
        const double G=Ground?Landed:0.;
        const FQuat Identity(0,0,0,1);
        const FVector Origin(0,0,0);
        if(Ground && G>=2.06)
        {
            Put(Open?Opened:Cargo,FTransform(Identity,Origin));
            Put(Spent,FTransform(Identity,Origin));
            return Out;
        }
        const double A=Age<0?0.:Age;
        const double T=A+Seed*.762;
        const double Snatch=Smooth((A-.09)/.46);
        const double Lift=Smooth((A-.34)/.86);
        const double Inflate=Smooth((A-.84)/1.01);
        const double Bloom=Inflate+.097*std::sin(3.14159265359*Smooth((A-1.6)/.93));
        const double Yaw=.043*std::sin(.91*T)+.032*std::sin(2.07*T);
        const double Hit=Smooth(G/.34);
        const double Rock=Ground?1.-Hit:1.;
        const double Bump=Ground?std::sin(3.14159265359*Unit(G/.29)):0.;
        const double Pitch=Rock*(-.178*(1.-Snatch)+.092*std::sin(T*1.72)+.041*std::sin(3.37*T))+.033*Bump;
        const double Roll=Rock*(.067*std::sin(1.97*T+.34)+.051*std::cos(T*.96))-.064*Bump;
        const FQuat Attitude=Rot(Roll,Pitch,Yaw*Rock);
        const FVector Pivot(0,0,61.5);
        const double Rest=80.*std::abs(std::sin(Pitch))+70.*std::abs(std::cos(Pitch)*std::sin(Roll))
                           +61.5*std::cos(Pitch)*std::cos(Roll)-61.5;
        const FVector Base=Pivot-Attitude.RotateVector(Pivot)+FVector(0,0,Rest+5.4*Bump);
        Put(Ground && Open?Opened:Cargo,FTransform(Attitude,Base));

        // The round wing fills after line stretch. As pressure bleeds away, the
        // skirt drifts behind the pallet and the release hardware drops clear.
        const double Fall=Smooth((G-.17)/1.59);
        const double HookFall=Smooth((G-.11)/1.27);
        const double Snag=Smooth((G-.57)/.63);
        const double Drift=Smooth((G-.20)/1.47);
        const double Fold=Smooth((G-.17)/1.37);
        const double Flatten=Smooth((G-.96)/.73);
        const double Gather=Smooth((G-1.49)/.29);
        const double Hang=Lift*(1.-Fall);
        const double Breeze=std::sin(1.41*T+.93);
        const FVector Launch=Base+Attitude.RotateVector(FVector(-11.,0,123.));
        const double Extraction=Smooth((A-.275)/.19);
        const FVector Pulled(
            -27.*(1.-Snatch)+Hang*(12.7*Breeze-9.)-308.*Drift,
            Hang*(9.*std::sin(1.71*T)-2.)+13.*Drift,
            Mix(147.+183.*Lift,4.4,HookFall));
        const FVector Hook=Launch+(Pulled-Launch)*Extraction;
        const double Bank=.033*std::cos(1.37*T)*Hang;
        const double Tilt=Hang*(-.063+.038*Breeze)-.54*Drift*(1.-Flatten);
        const FQuat Wing=Rot(Bank,Tilt,Yaw*(1.-Fall));
        const double SX=Mix(.019+.981*Bloom,.274,Fold)*(1.-.68*Gather);
        const double SY=Mix(.019+.981*Bloom,.291,Fold)*(1.-.69*Gather);
        const double SZ=Mix(.002+.998*Lift,.017,Fall);
        const FVector Scale(SX,SY,SZ);

        if(A>.275 && G<1.78)
        {
            Put(G>1.09?Spill:Main,FTransform(Wing,Hook,Scale));
            // Four independently articulated corner slings remain pinned to
            // both ends during extraction, sway, impact and release.
            if(G<1.45)
            {
                for(int I=0;I<4;++I)
                {
                    const double X=(I&1)?1.:-1.,Y=(I&2)?1.:-1.;
                    const FVector Anchor=Base+Attitude.RotateVector(FVector(64.*X,53.*Y,121.));
                    const FVector Free(-124.+18.*X,17.*Y,5.7+1.4*Y);
                    const FVector Start=Anchor+(Free-Anchor)*Snag+FVector(0,0,(204.+47.*X)*Snag*(1.-Snag));
                    const FVector End=Hook+Wing.RotateVector(FVector(6.5*X*SX,6.5*Y*SY,2.*SZ));
                    Put(Bridle,Span(Start,End));
                }
            }
        }
        const double Pilot=Smooth(A/.37)*(1.-Smooth((G-.36)/.93));
        if(Pilot>.007)
        {
            const FVector Vent=A>.275 ? Hook+Wing.RotateVector(FVector(0,0,1170.*SZ)):Launch;
            const FQuat Pull=Rot(.056*std::cos(T*6.4),-.19-.72*(1.-Inflate)+.071*std::sin(3.*T),Yaw);
            Put(Drogue,FTransform(Pull,Vent,FVector(Pilot,Pilot,Pilot)));
        }
        if(G>1.54)
        {
            const double Silk=Smooth((G-1.54)/.15);
            const double Pile=.018+.982*Silk+.193*std::sin(3.14159265359*Smooth((G-1.57)/.49));
            Put(Spent,FTransform(Identity,Origin,FVector(1.,1.,Pile)));
        }
        return Out;
    }
}
