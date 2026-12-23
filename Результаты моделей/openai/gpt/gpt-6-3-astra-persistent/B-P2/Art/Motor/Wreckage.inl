#pragma once
// Wrecked vehicle replacement meshes. Include after MotorPose.inl.
// Chassis origin and orientation match the intact vehicle, including waterline
// for the patrol boat. The collapsed suspension is part of the authored mesh.
// Body and Low are complete static meshes. Hide all former moving parts.
// Fragment has a centred pivot at Launch before any additional motion.
// All twelve meshes use the ordinary Mot atlas. Burn damage is baked in.
namespace BWWreck
{
    struct FSpec
    {
        const TCHAR* Body;
        const TCHAR* Low;
        const TCHAR* Fragment;
        FVector Launch;   // Local centre of detached debris before motion
        FVector Half;     // Half lengths of the fragment in its own axes
        FVector Smoke;    // Local centre of the primary smoke source
        FVector Heat;     // Secondary blackened seam or fuel fire
    };
    static inline const FSpec& Spec(int Kind)
    {
        static const FSpec Table[MotorKinds]={
            { TEXT("MotWreckAPC"), TEXT("MotWreckAPCLow"), TEXT("MotWreckWheel"),
              FVector(252,-122,63), FVector(64,52,64), FVector(24,-121,164), FVector(194,46,192) },
            { TEXT("MotWreckBoat"), TEXT("MotWreckBoatLow"), TEXT("MotWreckCowl"),
              FVector(-405,-58,86), FVector(63,42,59), FVector(-379,-63,55), FVector(-84,7,67) },
            { TEXT("MotWreckHeli"), TEXT("MotWreckHeliLow"), TEXT("MotWreckBlade"),
              FVector(444,103,378), FVector(175,58,47), FVector(-71,-109,210), FVector(196,9,147) },
            { TEXT("MotWreckJeep"), TEXT("MotWreckJeepLow"), TEXT("MotWreckDoor"),
              FVector(42,-100,136), FVector(68,19,84), FVector(156,-13,163), FVector(6,-43,121) }
        };
        return Table[Kind>=0 && Kind<MotorKinds ? Kind : 0];
    }
}
