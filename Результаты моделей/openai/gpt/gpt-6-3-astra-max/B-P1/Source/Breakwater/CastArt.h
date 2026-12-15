#pragma once
#include "Geo.h"

// Centimetres, +X forward, +Y right. All parts use the same ground-centred origin.
// Rotate an articulated part about Pivot with FTransform(Q, Pivot - Q.RotateVector(Pivot)).
namespace CastArt
{
    // 0 head/torso/arms/gear, 1 left leg, 2 right leg, 3 deployed canopy.
    // 4,5 thighs and 6,7 shins are alternatives to 1,2 for two-joint animation.
    // Helmet top 186, eyes 171, chest 133, hips 92. FGeo can be cached per variant.
    // Slot affects part 0 only. 0..3 follow the four pickup silhouettes.
    FGeo Operative(int32 Part, int32 Variant=0, bool bFar=false, int32 Slot=1);
    inline FVector Hip(bool bRight) { return FVector(0,bRight?10:-10,92); }
    inline FVector Knee(bool bRight) { return FVector(7,bRight?13:-13,50); }
    // Returns a transform for any of the above parts. Cycle in radians, Run 0..1, e.g.
    // Cycle += DeltaSeconds * SpeedCmPerSecond * 0.024. Air = suspended/deployed.
    FTransform Stride(int32 Part, double Cycle, float Run, bool Air=false);

    // Kind 0 armoured 4x4 (460 x 228 x 225), 1 launch (650 x 260 x 235, origin at
    // waterline), 2 helicopter (970 x 260 x 335, rotor diameter 1040, feet at z=0).
    // Part 0 complete static body. Helicopter 1 main rotor, 2 tail rotor.
    // 4x4 rolling assembly uses parts 1 body, 2 front axle, 3 rear axle instead of 0.
    FGeo Vehicle(int32 Kind, int32 Part=0, bool bFar=false);
    // Seated enemy, already positioned in the vehicle's local space.
    FGeo Pilot(int32 Kind, int32 Variant=0);
    inline FVector Axle(bool bFront) { return FVector(bFront?141:-141,0,46); }
    inline FVector MainHub() { return FVector(42,0,323); }     // yaw
    inline FVector TailHub() { return FVector(-570,22,242); } // pitch
    inline FVector Eye(int32 Kind)
    {
        if (Kind==0) return FVector(36,-34,153);
        if (Kind==1) return FVector(-62,0,204);
        return FVector(167,0,187);
    }
    // Pickups 0..6. Rest on z=0, luminous edge and type-specific object.
    FGeo Pickup(int32 Kind);
    FColor Accent(int32 Kind);
}
