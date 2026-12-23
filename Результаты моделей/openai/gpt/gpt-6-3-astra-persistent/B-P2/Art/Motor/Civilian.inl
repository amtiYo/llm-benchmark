#pragma once
// Parked road vehicles, MotCivil equipment atlas. Each Body and Low mesh
// includes all wheels and glass. Ground contact is Z=0, forward is +X.
// Width is the body width without mirrors. Collision ignores thin aerials,
// roof racks and light bars. Boxes are in the same coordinates as the mesh.
namespace BWCivil
{
    enum EKind : int { Hatch, Saloon, Pickup, Van, Bus, Fire, Count };
    inline constexpr int Variants=3;
    struct FBlock
    {
        FVector Center = FVector(0,0,0);
        FVector Extent = FVector(0,0,0);
    };
    struct FData
    {
        const TCHAR* Body;
        const TCHAR* Low;
        const TCHAR* Wreck;
        const TCHAR* WreckLow;
        FVector Size;
        FVector Smoke;
        FVector Heat;
        int NumBoxes;
        FBlock Box[6];
    };
    // 0 and 1 are alternate liveries. 2 has prior body and glass damage.
    // Burnt swaps both LODs to the common wreck and lowers the shot blockers.
    static inline FData Spec(int Kind, int Variant=0, bool Burnt=false)
    {
        struct FChassis
        {
            const TCHAR* NearName[4];
            const TCHAR* FarName[4];
            FVector Size, Smoke, Heat;
            FBlock Belly, Cab;
            double RearX, FrontX, TrackY, Radius, Tread, Drop, Crush;
        };
        static const FChassis Data[Count]={
            {
                { TEXT("MotCivilHatch"), TEXT("MotCivilHatchB"), TEXT("MotCivilHatchC"), TEXT("MotCivilHatchBurn") },
                { TEXT("MotCivilHatchLow"), TEXT("MotCivilHatchBLow"), TEXT("MotCivilHatchCLow"), TEXT("MotCivilHatchBurnLow") },
                FVector(394,172,148), FVector(132,9,71), FVector(-42,-39,77),
                { FVector(0,0,51), FVector(191,83,36) }, { FVector(-36,0,113), FVector(117,72,30) },
                -120,124,73,30,11,11,13
            },
            {
                { TEXT("MotCivilSaloon"), TEXT("MotCivilSaloonB"), TEXT("MotCivilSaloonC"), TEXT("MotCivilSaloonBurn") },
                { TEXT("MotCivilSaloonLow"), TEXT("MotCivilSaloonBLow"), TEXT("MotCivilSaloonCLow"), TEXT("MotCivilSaloonBurnLow") },
                FVector(468,182,146), FVector(159,-28,68), FVector(-125,46,75),
                { FVector(0,0,52), FVector(228,87,36) }, { FVector(-28,0,111), FVector(124,76,30) },
                -138,135,77,33,12,12,11
            },
            {
                { TEXT("MotCivilPickup"), TEXT("MotCivilPickupB"), TEXT("MotCivilPickupC"), TEXT("MotCivilPickupBurn") },
                { TEXT("MotCivilPickupLow"), TEXT("MotCivilPickupBLow"), TEXT("MotCivilPickupCLow"), TEXT("MotCivilPickupBurnLow") },
                FVector(527,188,189), FVector(182,33,97), FVector(-103,-54,87),
                { FVector(0,0,69), FVector(256,91,46) }, { FVector(16,0,147), FVector(95,83,38) },
                -159,148,79,38,13,16,14
            },
            {
                { TEXT("MotCivilVan"), TEXT("MotCivilVanB"), TEXT("MotCivilVanC"), TEXT("MotCivilVanBurn") },
                { TEXT("MotCivilVanLow"), TEXT("MotCivilVanBLow"), TEXT("MotCivilVanCLow"), TEXT("MotCivilVanBurnLow") },
                FVector(581,207,254), FVector(209,-27,108), FVector(-69,76,147),
                { FVector(0,0,70), FVector(282,101,49) }, { FVector(-40,0,182), FVector(244,93,66) },
                -174,183,87,36,13,14,19
            },
            {
                { TEXT("MotCivilBus"), TEXT("MotCivilBusB"), TEXT("MotCivilBusC"), TEXT("MotCivilBusBurn") },
                { TEXT("MotCivilBusLow"), TEXT("MotCivilBusBLow"), TEXT("MotCivilBusCLow"), TEXT("MotCivilBusBurnLow") },
                FVector(942,246,312), FVector(-366,42,122), FVector(225,-74,135),
                { FVector(0,0,70), FVector(463,118,48) }, { FVector(-3,0,200), FVector(458,114,89) },
                -265,299,103,44,17,18,21
            },
            {
                { TEXT("MotCivilFire"), TEXT("MotCivilFireB"), TEXT("MotCivilFireC"), TEXT("MotCivilFireBurn") },
                { TEXT("MotCivilFireLow"), TEXT("MotCivilFireBLow"), TEXT("MotCivilFireCLow"), TEXT("MotCivilFireBurnLow") },
                FVector(770,246,295), FVector(262,-43,139), FVector(-144,83,157),
                { FVector(0,0,85), FVector(378,118,54) }, { FVector(-4,0,201), FVector(368,114,74) },
                -184,226,101,49,17,21,19
            }
        };
        const auto& A=Data[Kind>=0 && Kind<Count?Kind:0];
        int I=Burnt?3:(Variant>=0 && Variant<Variants?Variant:0);
        FData R={A.NearName[I],A.FarName[I],A.NearName[3],A.FarName[3],
                  A.Size,A.Smoke,A.Heat,2,{A.Belly,A.Cab}};
        const double Drop=Burnt?A.Drop:0.;
        if(Burnt)
        {
            R.Size.Z-=A.Drop+A.Crush;
            R.Box[0].Center.Z-=A.Drop;
            R.Box[1].Center.Z-=A.Drop+.5*A.Crush;
            R.Box[1].Extent.Z-=.5*A.Crush;
        }
        const double Radius=A.Radius-Drop;
        for(int Axle=0;Axle<2;++Axle)
            for(int Side=-1;Side<=1;Side+=2)
                R.Box[R.NumBoxes++]={FVector(Axle?A.FrontX:A.RearX,A.TrackY*Side,Radius),
                                     FVector(Radius*.87,A.Tread,Radius)};
        return R;
    }
    // Alternate contractor van. Uses the same collision and burnt replacement.
    static inline FData Utility(bool Burnt=false)
    {
        FData R=Spec(Van,1,Burnt);
        if(!Burnt)
        {
            R.Body=TEXT("MotCivilVanWorks");
            R.Low=TEXT("MotCivilVanWorksLow");
        }
        return R;
    }
}
