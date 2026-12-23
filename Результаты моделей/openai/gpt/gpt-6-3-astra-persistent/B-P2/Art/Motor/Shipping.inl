#pragma once
// Static long-range ship silhouettes. Use only one mesh per ship, with
// the MotFleet atlas. Centimetres, forward +X, surface Z=0, centred on deck.
namespace BWShipping
{
    struct FShip
    {
        const TCHAR* Body;
        double Length, Beam, Height;
        FVector Stack;  // Exhaust plume centre above the funnel
        FVector Stern;  // Centreline water contact for the wake
        FVector Bow;    // Centreline water contact for bow waves
    };
    inline const FShip Fleet[] = {
        { TEXT("MotCoaster"), 8800,1580,2371,
          FVector(-3877,0,1703), FVector(-4300,0,0), FVector(4055,0,0) },
        { TEXT("MotBulk"), 15400,2480,3357,
          FVector(-6811.5,0,2513), FVector(-7583,0,0), FVector(7296,0,0) },
        { TEXT("MotPatrol"), 6400,1160,2179,
          FVector(-754,0,1330), FVector(-3117,0,0), FVector(2914,0,0) },
        { TEXT("MotBoxship"), 24700,3520,4557,
          FVector(-8654,0,3713), FVector(-12122,0,0), FVector(11565,0,0) },
        { TEXT("MotTanker"), 18400,2950,3517,
          FVector(-7806,0,2673), FVector(-9088,0,0), FVector(8814,0,0) }
    };
    inline constexpr int Count=int(sizeof(Fleet)/sizeof(Fleet[0]));
}
