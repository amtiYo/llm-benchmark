#pragma once
// C-74 littoral escort, local to the water surface. Both hull LODs exclude
// the trainable foregun and search antenna. Use the MotFleet marking sheet.
#include <cmath>

namespace BWFrigate
{
    constexpr double DeckZ = 420.;
    constexpr double Stern = -4750., Bow = 4750.;
    constexpr double PadX = -3600., PadRadius = 550.;
    constexpr double TurretX = 3050.;
    constexpr double MaxYaw = 122., MinPitch = -2., MaxPitch = 58.;
    constexpr double Stations[][2] = {
        {-4750,638},{-4570,680},{-2800,700},{-2430,708},{-1140,720},
        {1390,720},{2240,680},{2970,610},{3600,475},{4130,322},
        {4490,185},{4695,68},{4750,13}
    };
    static inline double HalfWidth(double X)
    {
        if (X<Stern || X>Bow) return 0.;
        for (int I=1;I<int(sizeof(Stations)/sizeof(Stations[0]));++I)
        {
            const auto& A = Stations[I-1];
            const auto& B = Stations[I];
            if (X<=B[0]) return A[1] + (X-A[0])*(B[1]-A[1])/(B[0]-A[0]);
        }
        return 0.;
    }
    static inline bool OnDeck(double X,double Y,double Inset=0.)
    {
        return X>=Stern+Inset && X<=Bow-Inset && std::abs(Y)+Inset<=HalfWidth(X);
    }
    struct FBlock { FVector Center, Extent; };
    // Chassis is the polygon bounded by Stations with top at DeckZ.
    // These are the deck obstructions above it, including an open hangar.
    inline const FBlock Solids[] = {
        {FVector(195,0,692.5),FVector(1435,460,272.5)},
        {FVector(210,0,1085),FVector(1330,386,120)},
        {FVector(955,0,1335),FVector(585,480,130)},
        {FVector(68,0,1742.5),FVector(281,247,537.5)},
        {FVector(-841,0,1377.5),FVector(289,280,172.5)},
        {FVector(-1860,393.5,703),FVector(620,86.5,283)},
        {FVector(-1860,-393.5,703),FVector(620,86.5,283)},
        {FVector(-1860,0,932),FVector(620,307,54)},
        {FVector(-1770,0,1106),FVector(302,243,120)},
        {FVector(-1460,205,486),FVector(121,85,66)},
        {FVector(-1500,-220,486),FVector(146,70,66)},
        {FVector(-2155,-234,474),FVector(92,56,54)},
        {FVector(-2670,558,497),FVector(137,63,77)},
        {FVector(-2670,-558,497),FVector(137,63,77)},
        {FVector(-720,504,523),FVector(401,44,103)},
        {FVector(-720,-504,523),FVector(401,44,103)},
        {FVector(2040,0,456),FVector(279,283,36)},
        {FVector(3050,0,574),FVector(225,201,154)},
        {FVector(3950,121,491),FVector(105,79,71)},
        {FVector(3950,-121,491),FVector(105,79,71)}
    };
    // Suggested pickup sites are on walkable decking. Add item-specific lift.
    inline const FVector Loot[] = {
        FVector(-4370,-391,DeckZ),FVector(-4090,533,DeckZ),
        FVector(-2740,-258,DeckZ),FVector(-2310,189,DeckZ),
        FVector(-1830,-166,DeckZ),FVector(-1350,13,DeckZ),
        FVector(-1550,581,DeckZ),FVector(209,-590,DeckZ),
        FVector(1250,589,DeckZ),FVector(2030,-407,DeckZ),
        FVector(2540,252,DeckZ),FVector(3240,-344,DeckZ),FVector(3710,23,DeckZ)
    };
    // Top steps on the waterline ladders. Shift 90 cm inward for final placement.
    inline const FVector Ladders[] = {
        FVector(-4737,0,DeckZ),
        FVector(-4040,674,DeckZ),FVector(-4040,-674,DeckZ),
        FVector(2220,671,DeckZ),FVector(2220,-671,DeckZ)
    };
    struct FPose
    {
        FTransform Turret,Gun,Radar;
        FVector Muzzle,Aim;
    };
    static inline FPose Pose(double Yaw,double Pitch,double RadarYaw,double Recoil=0.)
    {
        constexpr double H=0.00872664625997164788;
        auto Clamp=[](double V,double A,double B){return V<A?A:(V>B?B:V);};
        const double A=Clamp(std::remainder(Yaw,360.),-MaxYaw,MaxYaw)*H;
        const double B=Clamp(Pitch,MinPitch,MaxPitch)*H;
        const double C=RadarYaw*H;
        const FQuat Traverse(0,0,std::sin(A),std::cos(A));
        const FQuat Aim=Traverse*FQuat(0,-std::sin(B),0,std::cos(B));
        const FVector Base(TurretX,0,DeckZ);
        FPose P;
        P.Aim=Aim.RotateVector(FVector(1,0,0));
        const FVector Pivot=Base + Traverse.RotateVector(FVector(115,0,225)) - P.Aim*(29.*Clamp(Recoil,0.,1.));
        P.Turret=FTransform(Traverse,Base);
        P.Gun=FTransform(Aim,Pivot);
        P.Radar=FTransform(FQuat(0,0,std::sin(C),std::cos(C)),FVector(68,0,2350));
        P.Muzzle=Pivot+P.Aim*435.;
        return P;
    }
}
