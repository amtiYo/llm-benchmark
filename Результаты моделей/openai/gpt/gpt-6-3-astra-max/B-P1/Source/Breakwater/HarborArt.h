#pragma once
#include "Geo.h"

// Local cm, Z0 ground. Buildings face +X. Bounds are for hit tests and movement.
// Every mesh uses the building origin, even after an individual piece breaks.
struct FHarborPart
{
    FGeo Geo;
    FBox Bounds;
    float HP = 120.f;
    bool bFloor = false;  // top at Z10 in buildings. Can be left intact.
    bool bRoof = false;   // drop if walls give way
};

namespace HarborArt
{
    enum EType : int32
    {
        Villa=0,      // 800 x 1050, doors centered on +/-X, width 174
        Taverna=1,    // 950 x 1300, doors centered on +/-X, width 240
        Depot=2,      // 1240 x 1440, doors centered on +/-X, width 480
        Station=3,    // 880 x 1120, doors centered on +/-X, width 200
        Beacon=4,     // solid lighthouse 680 x 680, 25 m tall
        Mast=5,       // steel radio mast 540 x 540, 33 m tall
        Container=6,  // closed shipping container 610 x 245 x 260
        Barrier=7,    // road barricade 80 x 440 x 115
        Pier=8,       // pier along X 1420 x 550, surface at Z0 above 400cm piles
        Crates=9,     // supplies on pallet 165 x 125 x 140
        Tank=10,      // industrial storage tank 670 x 670 x 770
        Count
    };

    // Sized for collision. Allow ~65cm extra for eaves. Spawn loot at (0,0,10)
    // or within X +/-210 and Y +/-340 for all four buildings.
    FVector2D Size(int32 Type);
    void Make(int32 Type, int32 Seed, TArray<FHarborPart>& Out);
}
