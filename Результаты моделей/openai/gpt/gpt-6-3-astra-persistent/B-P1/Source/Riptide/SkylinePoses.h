#pragma once

#include "CoreMinimal.h"

// SKYLINE uses metres, X toward the far terminal, Y right and Z up.
// Attach each car to a yaw-only transform at the center of the cable.
// The trolley follows the local tangent while the cabin hangs under gravity.
namespace Tide::SkylinePoses
{
struct FState
{
    double Slope = 0.;     // Cable tangent pitch along positive local X, degrees.
    double Travel = 0.;    // Signed displacement along the line, metres.
    double Speed = 0.;     // Signed speed, m/s.
    double Open = 0.;      // Gate travel from zero (closed) to one (boarding).
    double Pitch = 0.;     // Cabin swing about the suspension pin, degrees.
    double Roll = 0.;      // Crosswind sway, degrees.
    double Progress = 0.;  // Trip progress from zero to one on the route displays.
    bool Passenger = false;
    bool Glass = false;    // Enable only when the translucent material is bound.
};

inline FVector Cable(bool Right)
{
    return FVector(0., Right ? 2.84 : -2.84, 9.60);
}

inline FVector Board(bool Right, bool Outside = false)
{
    return FVector(0., Outside ? (Right ? 5.39 : -5.39) : 0., 2.40);
}

inline FVector Eye() { return FVector(0., 0., 1.57); }

namespace Detail
{
inline FTransform Trolley(const FState& State)
{
    return FTransform(FRotator(State.Slope, 0., 0.), FVector::ZeroVector);
}

inline double Spin(double Travel, double Radius)
{
    return FMath::RadiansToDegrees(FMath::Fmod(-Travel / Radius, 6.283185307179586));
}

template <typename TEmit>
void Instruments(const FState& State, const FTransform& Floor, TEmit&& Emit)
{
    constexpr uint8 Digits[] = {0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f};
    const int32 Reading = FMath::Clamp(FMath::RoundToInt(FMath::Abs(State.Speed) * 3.6), 0, 999);
    for (int32 End : {-1, 1})
    {
        const FTransform Panel(FRotator(19., End > 0 ? 0. : 180., 0.), FVector(End * 1.62, 0., 2.166));
        const FTransform Screen = Panel * Floor;
        // Hold one slot per segment. Put dark segments behind the fascia.
        auto Segment = [&](double Y, double Z, bool Vertical, bool Lit)
        {
            const FTransform Pose(FRotator(0., 0., Vertical ? 90. : 0.), FVector(Lit ? -.004 : .019, Y, Z));
            Emit(TEXT("fleet_skyline_segment"), Pose * Screen);
        };
        for (int32 I = 0; I < 3; ++I)
        {
            const uint8 Bits = Digits[(Reading / (I == 0 ? 100 : I == 1 ? 10 : 1)) % 10];
            const double Y = -.598 + I * .080;
            Segment(Y,        .058, false, Bits & 0x01);
            Segment(Y + .029, .029, true,  Bits & 0x02);
            Segment(Y + .029,-.029, true,  Bits & 0x04);
            Segment(Y,       -.058, false, Bits & 0x08);
            Segment(Y - .029,-.029, true,  Bits & 0x10);
            Segment(Y - .029, .029, true,  Bits & 0x20);
            Segment(Y,        0.,   false, Bits & 0x40);
        }
        const double Position = .106 + .505 * FMath::Clamp(State.Progress, 0., 1.);
        const FTransform Marker(FQuat::Identity, FVector(-.006, Position, -.031));
        Emit(TEXT("fleet_skyline_cursor"), Marker * Screen);
    }
}
} // namespace Detail

inline FTransform Cabin(const FState& State)
{
    const FVector Pin = Detail::Trolley(State).TransformPosition(FVector(0., 0., -.64));
    const double Free = 1. - FMath::Clamp(State.Open, 0., 1.);
    const FRotator Swing(FMath::Clamp(State.Pitch, -9., 9.) * Free, 0., FMath::Clamp(State.Roll, -6., 6.) * Free);
    return FTransform(Swing, Pin - Swing.RotateVector(FVector(0., 0., 6.56)));
}

template <typename TEmit>
void Draw(const FState& State, TEmit&& Emit)
{
    const FTransform Car = Cabin(State);
    const FTransform Truck = Detail::Trolley(State);
    Emit(TEXT("fleet_skyline_car"), Car);
    Emit(TEXT("fleet_skyline_trolley"), Truck);
    const double Spin = Detail::Spin(State.Travel, .355);
    const double Slide = .349 + .697 * FMath::Clamp(State.Open, 0., 1.);
    for (int32 Side : {-1, 1})
    {
        const FTransform Wheel(FRotator(Spin, 0., 0.), FVector(Side * .751, 0., .401));
        Emit(TEXT("fleet_skyline_wheel"), Wheel * Truck);
        for (int32 End : {-1, 1})
        {
            const FTransform Gate(FRotator(0., Side > 0 ? 0. : 180., 0.), FVector(End * Slide, Side * 1.231, 0.));
            Emit(TEXT("fleet_skyline_gate"), Gate * Car);
        }
    }
    if (State.Glass)
        Emit(TEXT("fleet_skyline_glass"), Car);
    if (State.Passenger)
        Detail::Instruments(State, Car, Emit);
}

// Place fleet_skyline_terminal once, then emit the two powered return sheaves
// relative to its local origin. Travel is positive when the right car departs.
template <typename TEmit>
void Terminal(double Travel, TEmit&& Emit)
{
    const double Spin = Detail::Spin(Travel, 1.404);
    for (int32 Side : {-1, 1})
    {
        const FTransform Drive(FRotator(Side * Spin, 0., 0.), FVector(-4.85, Side * 2.84, 8.15));
        Emit(TEXT("fleet_skyline_drive"), Drive);
    }
}
} // namespace Tide::SkylinePoses
