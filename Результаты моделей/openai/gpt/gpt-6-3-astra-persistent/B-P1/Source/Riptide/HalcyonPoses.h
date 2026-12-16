#pragma once

#include "CoreMinimal.h"

// HALCYON local coordinates use metres, X forward, Y right, Z up.
// The airframe origin follows the flight path. Compose each emitted
// local transform with the same airframe transform.
namespace Tide::HalcyonPoses
{
struct FState
{
    double Time = 0.;       // Monotonic simulation time, seconds.
    double Relative = 0.;   // Seconds relative to cargo release.
    double Bank = 0.;       // Airframe roll in degrees, positive right.
    FVector Target = FVector(0., 0., -170.);  // Local searchlight target.
};

inline FVector Release() { return FVector(0., 0., -4.96); }

inline FVector Tip(bool Right)
{
    return FVector(-10.59, Right ? 14.89 : -14.89, 3.23);
}

namespace Detail
{
inline double Window(double Time, double A, double B, double C, double D)
{
    return FMath::SmoothStep(A, B, Time) * (1. - FMath::SmoothStep(C, D, Time));
}

inline FTransform Projector(const FState& State)
{
    const FVector Origin(13.05, 0., -2.61);
    FRotator Aim = (State.Target - Origin).Rotation();
    Aim.Pitch = FMath::Clamp(Aim.Pitch, -90., -18.);
    return FTransform(Aim, Origin);
}

inline double Beacon(double Time)
{
    // One amber doublet per 1.68 seconds. Dim the lens between sweeps.
    const double Cycle = FMath::Fmod(Time + 1.68, 1.68);
    return .08 + .92 * (Window(Cycle, .01, .10, .19, .29) +
                         .82 * Window(Cycle, .32, .39, .46, .56));
}

template <typename TEmit>
void Cargo(double Relative, TEmit&& Emit)
{
    const double Open = Window(Relative, -3.2, -1.85, 1.73, 3.19);
    for (int32 Side : {-1, 1})
    {
        const FRotator Hinge(0., Side > 0 ? 0. : 180., -147. * Open);
        Emit(TEXT("fleet_halcyon_door"), FTransform(Hinge, FVector(0., 2.19 * Side, -3.18)));
    }

    // The hoist, cables and cargo are fully enclosed during cruise.
    if (Open <= 0.) return;
    const double Lower = Window(Relative, -1.59, -.12, .17, 1.62);
    const double Height = FMath::Lerp(-1.69, Release().Z, Lower);
    const FVector Carrier(0., 0., Height + .64);
    Emit(TEXT("fleet_halcyon_hoist"), FTransform(FQuat::Identity, Carrier));
    const FVector Sling = Carrier + FVector(0., 0., .18);
    Emit(TEXT("fleet_halcyon_cables"), FTransform(FQuat::Identity, Sling, FVector(1., 1., .89 - Sling.Z)));
    if (Relative < 0.)
    {
        const FVector Crate(0., 0., Height - .32);
        Emit(TEXT("town_chest"), FTransform(FQuat::Identity, Crate, FVector(1.44)));
    }
}

template <typename TEmit>
void Flight(const FState& State, TEmit&& Emit)
{
    const double Lift = Window(State.Relative, -8., -1., .3, 5.9);
    const double Bank = FMath::Clamp(State.Bank / 38., -1., 1.);
    for (int32 Side : {-1, 1})
    {
        for (int32 Aft = 0; Aft < 2; ++Aft)
        {
            const FVector Pivot = Aft ? FVector(-8.92, Side * 16.49, 3.36)
                                       : FVector(7.94, Side * 11.92, 2.14);
            const double Pitch = 20.5 + 44. * Lift + 2. * Aft - 3.5 * Side * Bank;
            const FTransform Pod(FRotator(Pitch, 0., 0.), Pivot);
            Emit(TEXT("fleet_halcyon_pod"), Pod);
            const int32 Hand = Aft ? -Side : Side;
            const double Spin = State.Time * (Aft ? 843. : 864.) + (Aft ? 47. : 0.) +
                                3. * FMath::Sin(State.Time * 2.7 + Side * 1.3);
            const FTransform Prop(FRotator(0., 0., Hand * Spin), FVector(3.841, 0., 0.));
            Emit(Hand > 0 ? TEXT("fleet_halcyon_right") : TEXT("fleet_halcyon_left"), Prop * Pod);
        }
        const double Down = 2. + 21. * Lift - 16. * Side * Bank;
        const FTransform Flap(FRotator(Down, 0., 0.), FVector(-11.68, Side * 8.48, 2.94));
        Emit(TEXT("fleet_halcyon_flap"), Flap);
    }
}
} // namespace Detail

// The lamp's positive X axis follows the point of interest, with the
// transform located just forward of the convex lens.
inline FTransform Lamp(const FState& State)
{
    return FTransform(FQuat::Identity, FVector(.81, 0., 0.)) * Detail::Projector(State);
}

template <typename TEmit>
void Draw(const FState& State, TEmit&& Emit)
{
    Emit(TEXT("fleet_halcyon"), FTransform::Identity);
    Detail::Flight(State, Emit);
    Detail::Cargo(State.Relative, Emit);
    Emit(TEXT("fleet_halcyon_lamp"), Detail::Projector(State));
    for (int32 Side : {-1, 1})
    {
        const double Pulse = Detail::Beacon(State.Time + (Side > 0 ? 0. : .84));
        const FVector Site(3.75, Side * 4.012, -2.95);
        Emit(TEXT("fleet_halcyon_beacon"), FTransform(FQuat::Identity, Site, FVector(Pulse)));
    }
}
} // namespace Tide::HalcyonPoses
