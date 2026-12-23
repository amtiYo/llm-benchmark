#pragma once
// Original runway and logistics set dressing. Use the Mot equipment sheet.
// Ground plane is Z = 0. In flight, omit Gear, include the Drone's propeller,
// and rotate the aircraft body around its Center if banking.
#include <cmath>

namespace BWTactical
{
    enum EKind : int { Fighter, Drone, Scout, Truck, TruckBurn, Count };
    struct FBlock
    {
        FVector Center = FVector(0,0,0);
        FVector Extent = FVector(0,0,0);
    };
    struct FData
    {
        const TCHAR* Body;
        const TCHAR* Low;
        const TCHAR* Gear;
        const TCHAR* Prop;
        FVector Size;
        FVector Center;
        int NumBoxes;
        FBlock Box[12];
    };
    // These simple shot blockers follow the parked silhouette, including tires.
    static inline const FData& Spec(int Kind)
    {
        static const FData Vehicles[Count] = {
            { TEXT("MotFighter"), TEXT("MotFighterLow"), TEXT("MotFighterGear"), nullptr,
                FVector(1830,1330,510), FVector(0,0,218), 12, {
                {FVector(546,0,204),FVector(300,65,56)},
                {FVector(347,0,305),FVector(156,55,52)},
                {FVector(-168,0,203),FVector(429,158,73)},
                {FVector(-691,0,197),FVector(131,137,53)},
                {FVector(-595,168,347),FVector(139,35,125)},
                {FVector(-595,-168,347),FVector(139,35,125)},
                {FVector(-157,0,227),FVector(232,477,22)},
                {FVector(-244,0,222),FVector(117,640,12)},
                {FVector(-629,0,191),FVector(137,311,18)},
                {FVector(477,0,73),FVector(28,21,73)},
                {FVector(-147,149,72),FVector(39,20,72)},
                {FVector(-147,-149,72),FVector(39,20,72)}
            }},
            { TEXT("MotDrone"), TEXT("MotDroneLow"), TEXT("MotDroneGear"), TEXT("MotDroneProp"),
                FVector(1120,2020,352), FVector(0,0,178), 9, {
                {FVector(-113,0,178),FVector(337,48,46)},
                {FVector(380,0,186),FVector(162,60,63)},
                {FVector(428,0,95),FVector(33,34,37)},
                {FVector(-9,0,184),FVector(104,541,17)},
                {FVector(-47,0,197),FVector(57,980,9)},
                {FVector(-357,0,199),FVector(78,141,56)},
                {FVector(286,0,62),FVector(18,9,62)},
                {FVector(-65,106,82),FVector(22,16,82)},
                {FVector(-65,-106,82),FVector(22,16,82)}
            }},
            { TEXT("MotScout"), TEXT("MotScoutLow"), TEXT("MotScoutGear"), nullptr,
                FVector(478,815,204), FVector(-24,0,110), 7, {
                {FVector(145,0,98),FVector(82,47,38)},
                {FVector(-36,0,112),FVector(154,72,37)},
                {FVector(-42,0,114),FVector(86,222,21)},
                {FVector(-121,0,120),FVector(42,336,11)},
                {FVector(118,0,35),FVector(12,9,35)},
                {FVector(-53,97,51),FVector(15,9,51)},
                {FVector(-53,-97,51),FVector(15,9,51)}
            }},
            { TEXT("MotTruck"), TEXT("MotTruckLow"), nullptr, nullptr,
                FVector(945,274,351), FVector(0,0,175), 8, {
                {FVector(327,0,185),FVector(143,123,128)},
                {FVector(-165,0,236),FVector(300,128,100)},
                {FVector(-162,0,101),FVector(303,72,39)},
                {FVector(101,0,91),FVector(100,111,42)},
                {FVector(328,104,61),FVector(62,23,61)},
                {FVector(328,-104,61),FVector(62,23,61)},
                {FVector(-265,104,61),FVector(132,23,61)},
                {FVector(-265,-104,61),FVector(132,23,61)}
            }},
            { TEXT("MotTruckBurn"), TEXT("MotTruckBurnLow"), nullptr, nullptr,
                FVector(945,274,308), FVector(0,0,134), 9, {
                {FVector(323,0,116),FVector(148,122,70)},
                {FVector(228,0,230),FVector(44,119,55)},
                {FVector(-165,0,143),FVector(300,128,41)},
                {FVector(-162,0,78),FVector(303,72,29)},
                {FVector(98,0,82),FVector(104,108,38)},
                {FVector(328,104,36),FVector(44,22,36)},
                {FVector(328,-104,36),FVector(44,22,36)},
                {FVector(-265,104,36),FVector(127,23,36)},
                {FVector(-265,-104,36),FVector(127,23,36)}
            }}
        };
        return Vehicles[Kind>=0 && Kind<Count ? Kind : 0];
    }
    static inline FTransform Prop(double AngleRadians)
    {
        const double A=AngleRadians*.5;
        return FTransform(FQuat(std::sin(A),0,0,std::cos(A)),FVector(-480,0,179));
    }
    inline const FVector FighterExhaust[2] = {FVector(-846,-84,194),FVector(-846,84,194)};
    inline const FVector ScoutExhaust = FVector(-227,0,113);
}
