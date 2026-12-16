#pragma once

#include "CoreMinimal.h"

// Model space is metres with X forward, Y right and Z up. The cushion keeps
// contact with the ground frame while the rest of the assembly rides on it.
namespace Tide::RayPoses
{
struct FState
{
    double Steer = 0.;    // Positive turns right. Range -1 to 1.
    double Thrust = 0.;   // Reverse to forward. Range -1 to 1.
    double Spin = 0.;     // Fan phase in degrees.
    double Lift = 0.;     // -1 at maximum compression, +1 at hop launch.
    double Speed = 0.;    // Metres per second.
    double Charge = 1.;   // Remaining boost, zero to one.
    bool Cockpit = false;
    bool Boosting = false;
};

namespace Detail
{
inline double Swing(double Value) { return FMath::Clamp(Value, -1., 1.); }
inline double Height(double Lift) { return .076 * Swing(Lift); }

inline FTransform Lever(double Side, const FState& State)
{
    const double Deflection = 12.5 * Side * Swing(State.Steer) - 7.5 * Swing(State.Thrust);
    return FTransform(FRotator(Deflection, 0., 0.), FVector::ZeroVector) *
           FTransform(FRotator(0., 0., 8. * Side), FVector(.385, .312 * Side, 1.04));
}

template <typename TEmit>
void Instruments(const FState& State, TEmit&& Emit)
{
    const FTransform Display(FRotator(-25., 0., 0.), FVector(.589, 0., 1.323));
    const double Speed = FMath::Abs(State.Speed);
    const double Lift = Swing(State.Lift);
    const double Steer = Swing(State.Steer);
    const double Thrust = Swing(State.Thrust);
    const double Pressure = .42 + .29 * Speed / 55. + .066 * Thrust + .31 * Lift;
    for (double Side : {-1., 1.})
    {
        const double Fraction = FMath::Clamp(Side < 0. ? Pressure : State.Charge, 0., 1.);
        const FTransform Needle(FRotator(0., 0., -124. + 248. * Fraction),
                                FVector(-.0107, Side * .259, 0.), FVector(1.147));
        Emit(TEXT("fleet_needle"), Needle * Display);
    }

    // Keep a fixed instance count. Unlit cells retract behind the screen.
    auto Cell = [&](double Y, double Z, bool Vertical, bool Lit, double Width = 1., double HeightScale = 1.)
    {
        const FTransform Pixel(FRotator(0., 0., Vertical ? 90. : 0.),
                               FVector(Lit ? -.0031 : .009, Y, Z), FVector(1., Width, HeightScale));
        Emit(TEXT("fleet_ray_cell"), Pixel * Display);
    };
    constexpr uint8 Digits[] = {63, 6, 91, 79, 102, 109, 125, 7, 127, 111};
    const int32 Reading = FMath::Clamp(FMath::RoundToInt(Speed * 3.6), 0, 999);
    for (int32 I = 0; I < 3; ++I)
    {
        const uint8 Bits = Digits[(Reading / (I == 0 ? 100 : I == 1 ? 10 : 1)) % 10];
        const double Y = -.084 + .063 * I;
        Cell(Y,        .050, false, Bits & 1);
        Cell(Y + .022, .028, true,  Bits & 2);
        Cell(Y + .022,-.016, true,  Bits & 4);
        Cell(Y,       -.038, false, Bits & 8);
        Cell(Y - .022,-.016, true,  Bits & 16);
        Cell(Y - .022, .028, true,  Bits & 32);
        Cell(Y,        .006, false, Bits & 64);
    }
    Cell(.119 * Steer, .077, true, true, .321, .77);
    for (double Side : {-1., 1.})
    {
        const double Flow = .5 + .5 * Swing(.68 * Thrust - Side * .32 * Steer);
        Cell(Side * (.090 - .044 * Flow), -.078, false, true, .275 + 2.26 * Flow, 1.012);
    }
    Cell(.108, .003, false, State.Boosting, .801, 1.206);
}
} // namespace Detail

inline FTransform Mount(const FState& State, const FTransform& Body)
{
    return FTransform(FVector(0., 0., Detail::Height(State.Lift))) * Body;
}

inline FVector Eye() { return FVector(-.117, 0., 1.696); }

inline FTransform Hip()
{
    return FTransform(FRotator(3., 0., 0.), FVector(-.183, 0., 1.012));
}

inline FTransform Pedal(bool Right)
{
    const double Side = Right ? 1. : -1.;
    return FTransform(FRotator(11., Side * 4., 0.), FVector(.496, Side * .209, .583));
}

inline FTransform Grip(bool Right, const FState& State)
{
    const double Side = Right ? 1. : -1.;
    return FTransform(FRotator(17., 0., 0.), FVector(-.058, 0., .297)) * Detail::Lever(Side, State);
}

template <typename TEmit>
void Draw(const FState& State, TEmit&& Emit)
{
    const double Rise = Detail::Height(State.Lift);
    const double Tilt = 26. * Detail::Swing(State.Lift) + 4. * Detail::Swing(State.Thrust);
    Emit(TEXT("fleet_ray"), FTransform::Identity);
    Emit(TEXT("fleet_ray_skirt"), FTransform(FQuat::Identity, FVector(0., 0., -Rise),
                                             FVector(1., 1., 1. + Rise / .55)));
    Emit(TEXT("fleet_ray_lift"), FTransform(FRotator(Tilt, 0., 0.), FVector(-2.093, 0., 1.595)));
    for (double Side : {-1., 1.})
    {
        const double Phase = Side * State.Spin + (Side < 0. ? 16. : 0.);
        Emit(Side < 0. ? TEXT("fleet_ray_fan_l") : TEXT("fleet_ray_fan_r"),
             FTransform(FRotator(0., 0., Phase), FVector(-1.809, Side * .804, 1.595)));
        Emit(TEXT("fleet_ray_rudder"),
             FTransform(FRotator(0., -31. * Detail::Swing(State.Steer), 0.), FVector(-2.351, Side * .804, 1.595)));
        Emit(TEXT("fleet_ray_lever"), Detail::Lever(Side, State));
        if (State.Boosting)
            Emit(TEXT("fleet_ray_gain"),
                 FTransform(FRotator(0., 0., Side * State.Spin * .25), FVector(-2.136, Side * .804, 1.595)));
    }
    if (State.Cockpit)
    {
        Emit(TEXT("fleet_ray_cabin"), FTransform::Identity);
        Detail::Instruments(State, Emit);
    }
}
} // namespace Tide::RayPoses
