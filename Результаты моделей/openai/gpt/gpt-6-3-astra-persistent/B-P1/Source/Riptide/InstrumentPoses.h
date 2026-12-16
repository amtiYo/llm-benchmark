#pragma once

#include "CoreMinimal.h"

// First-person controls and instrument faces. Use vehicle-local metres.
namespace Tide::InstrumentPoses
{
struct FState
{
    int32 Kind = 0;      // 0 JACKAL, 1 MANTA, 2 KITE
    double Steer = 0.;   // -1 left, +1 right
    double Thrust = 0.;  // -1 reverse, +1 forward
    double Speed = 0.;   // m/s
    double Charge = 1.;  // Remaining boost, 0 to 1
    double Hull = 1.;    // Remaining hull, 0 to 1
    double Pitch = 0.;   // degrees
    double Roll = 0.;    // degrees
    double Climb = 0.;   // m/s along world Z
    double Altitude = 0.; // metres above sea level
    bool Boosting = false;
    double Heading = 0.; // degrees, zero north
};

namespace Detail
{
inline double Swing(double X) { return FMath::Clamp(X, -1., 1.); }
inline double Unit(double X) { return FMath::Clamp(X, 0., 1.); }

inline FTransform Control(bool Right, const FState& State)
{
    const double Turn = Swing(State.Steer);
    if (State.Kind == 2)
    {
        const double Tilt = Right ? 4.5 * Swing(State.Pitch / 22.) : -5. * Swing(State.Thrust);
        const double Bank = (Right ? 6. : 1.5) * Turn;
        return FTransform(FRotator(Tilt, 0., Bank), FVector(2.672, Right ? .387 : -.387, 1.267));
    }
    const bool Boat = State.Kind == 1;
    return FTransform(FRotator(0., 0., (Boat ? 60. : 35.) * Turn),
                      Boat ? FVector(-.326, 0., 1.266) : FVector(.334, 0., 1.169));
}
} // namespace Detail

inline FVector Eye(int32 Kind)
{
    return Kind == 2 ? FVector(2.234, 0., 2.021)
         : Kind == 1 ? FVector(-.864, 0., 1.751) : FVector(-.165, 0., 1.603);
}

inline FTransform Pedal(bool Right, const FState& State)
{
    const double Side = Right ? 1. : -1.;
    return FTransform(FRotator(18., 5. * Side, 0.), Eye(State.Kind) + FVector(.525, .174 * Side, -1.112));
}

inline FTransform Grip(bool Right, const FState& State)
{
    const double Side = Right ? 1. : -1.;
    const FTransform Control = Detail::Control(Right, State);
    if (State.Kind == 2)
        return FTransform(FRotator(26., -6. * Side, 10. * Side), FVector(-.035, 0., .346)) * Control;
    if (State.Kind == 1)
        return FTransform(FRotator(2., 0., -19. * Side), FVector(-.008, .173 * Side, .059)) * Control;
    return FTransform(FRotator(7., 0., -10. * Side), FVector(-.011, .183 * Side, .052)) * Control;
}

namespace Detail
{
inline FTransform MainScreen(int32 Kind)
{
    if (Kind == 2) return FTransform(FRotator(-34., 0., 0.), FVector(2.899, 0., 1.536));
    if (Kind == 1) return FTransform(FRotator(-17., 0., 0.), FVector(-.247, 0., 1.533));
    return FTransform(FRotator(-17., 0., 0.), FVector(.425, 0., 1.354));
}

inline FTransform StatusScreen(int32 Kind, double Side)
{
    if (Kind == 2)
    {
        const FTransform Pod(FRotator(0., 21.6 * Side, 0.), FVector(2.964, .451 * Side, 1.555));
        return FTransform(FRotator(-19., 0., 0.), FVector(-.158, .106 * Side, .165)) * Pod;
    }
    if (Kind == 1)
        return FTransform(FRotator(-15., 21. * Side, 0.), FVector(-.239, .441 * Side, 1.387));
    return FTransform(FRotator(-14., 24. * Side, 0.), FVector(.382, .366 * Side, 1.293));
}

inline FTransform Cell(bool Lit, double Y, double Z, double Width, double Height, bool Vertical = false)
{
    // Keep the batch size constant. Dark segments retract behind the screen.
    return FTransform(FRotator(0., 0., Vertical ? 90. : 0.), FVector(Lit ? -.0029 : .010, Y, Z),
                      FVector(1., Width, Height));
}

template<typename TEmit>
void Number(const FTransform& Frame, const TCHAR* Name, double Value, double Size, TEmit&& Emit)
{
    constexpr uint8 Digits[] = {63, 6, 91, 79, 102, 109, 125, 7, 127, 111};
    constexpr int32 Places[] = {100, 10, 1};
    const int32 Reading = FMath::Clamp(FMath::RoundToInt(Value), 0, 999);
    for (int32 I = 0; I < 3; ++I)
    {
        const int32 Factor = Places[I];
        const uint8 Bits = (Reading >= Factor || I == 2) ? Digits[(Reading / Factor) % 10] : 0;
        const double Y = (I - 1) * .063 * Size;
        auto Bar = [&](int32 Bit, int32 A, int32 B)
        {
            Emit(Name, Cell((Bits & Bit) != 0, Y + .022 * Size * A, .022 * Size * B, Size, Size, A != 0) * Frame);
        };
        Bar(1,    0,  2);
        Bar(2,    1,  1);
        Bar(4,    1, -1);
        Bar(8,    0, -2);
        Bar(16,  -1, -1);
        Bar(32,  -1,  1);
        Bar(64,   0,  0);
    }
}
} // namespace Detail

// Draw a cockpit in place of its exterior. Wheels and lift rotors stay with
// the caller in either view. Each emitted local pose shares the vehicle frame.
template<typename TEmit>
void Draw(const FState& State, TEmit&& Emit)
{
    const bool Air = State.Kind == 2;
    const bool Sea = State.Kind == 1;
    const TCHAR* Cool = TEXT("fleet_ray_cell");
    const TCHAR* Warm = TEXT("fleet_panel_amber");
    const FTransform Main = Detail::MainScreen(State.Kind);
    Emit(Air ? TEXT("fleet_vtol_cabin") : Sea ? TEXT("fleet_boat_cabin") : TEXT("fleet_rover_cabin"),
         FTransform::Identity);
    Emit(Air ? TEXT("fleet_vfx_vtol") : Sea ? TEXT("fleet_vfx_boat") : TEXT("fleet_vfx_rover"), FTransform::Identity);
    if (Air)
    {
        Emit(TEXT("fleet_panel_stick_l"), Detail::Control(false, State));
        Emit(TEXT("fleet_panel_stick_r"), Detail::Control(true, State));
    }
    else
    {
        Emit(Sea ? TEXT("fleet_boat_yoke") : TEXT("fleet_rover_yoke"), Detail::Control(true, State));
    }
    if (Air || Sea)
    {
        const FTransform Compass = Air ? FTransform(FVector(.081, 0., .119)) * Main
            : FTransform(FRotator(-15., 20., 0.), FVector(-.123, .287, 1.518));
        Emit(TEXT("fleet_panel_heading"), FTransform(FRotator(0., State.Heading, 0.), FVector::ZeroVector) * Compass);
    }

    const double Speed = FMath::Abs(State.Speed);
    const double Travel = Detail::Unit(Speed / (Air ? 68.62 : Sea ? 51.392 : 40.88));
    const double DialScale = Air ? 1.1125 : Sea ? 1.025 : .8;
    const double Small = Air ? .581 : Sea ? .57 : .48;
    for (double Side : {-1., 1.})
    {
        const FVector Dial = Air ? FVector(2.892945, .337901 * Side, 1.581)
                           : Sea ? FVector(-.2177, .248 * Side, 1.357) : FVector(.4133, .179 * Side, 1.25);
        const double Value = Air ? .39 + .41 * Travel + State.Climb * .009 - Side * State.Steer * .116
                           : Side < 0. ? Travel : State.Charge;
        const FRotator Needle(0., Air ? Side * 21.6 : 0., -124. + 248. * Detail::Unit(Value));
        Emit(TEXT("fleet_needle"), FTransform(Needle, Dial, FVector(DialScale)));
        if (Sea)
        {
            const double Deflection = 7.5 - 12. * Detail::Swing(State.Thrust) + 2.5 * Side * State.Steer;
            Emit(TEXT("fleet_panel_trim"),
                 FTransform(FRotator(Deflection, 0., 0.), FVector(-.311, .590 * Side, 1.213)));
        }

        const FTransform Status = Detail::StatusScreen(State.Kind, Side);
        const double Fraction = Detail::Unit(Side < 0. ? State.Hull : State.Charge);
        const TCHAR* Tint = Side < 0. ? Cool : Warm;
        Detail::Number(FTransform(FVector(0., -.006, -.002)) * Status, Tint, Fraction * 100., Small, Emit);
        const double Length = FMath::Max(.01, 4.8 * Small * Fraction);
        Emit(Tint, Detail::Cell(Fraction > .001, -.093 * Small * (1. - Fraction), -.071 * Small,
                                Length, 1.23 * Small) * Status);
        const bool Warn = Side > 0. ? State.Boosting : State.Hull <= .25;
        Emit(Warm, Detail::Cell(Warn, .074 * Small, .070 * Small, .702 * Small, 1.25 * Small) * Status);
    }

    const FVector SpeedOffset = Air ? FVector(0., -.158, -.002) : FVector(0., Sea ? -.023 : -.005, -.008);
    Detail::Number(FTransform(SpeedOffset) * Main, Cool, Speed * 3.6, Air ? .75 : Sea ? .662 : .648, Emit);
    if (Air)
    {
        Detail::Number(FTransform(FVector(0., .158, -.002)) * Main, Cool, State.Altitude, .75, Emit);
        // The aircraft index is fixed. The sphere pitches then counter-rolls
        // within its bezel. The bank index only follows the latter motion.
        const FRotator Bank(0., 0., -State.Roll);
        const FTransform Attitude(FRotator(State.Pitch, 0., 0.), FVector::ZeroVector);
        Emit(TEXT("fleet_panel_horizon"), Attitude * FTransform(Bank, FVector(.025, 0., 0.)) * Main);
        Emit(TEXT("fleet_panel_bank"), FTransform(Bank, FVector(-.025, 0., 0.)) * Main);
        Emit(Cool, Detail::Cell(true, .246, .066 * Detail::Swing(State.Climb / 18.), .323, .884) * Main);
    }
    else
    {
        Emit(Cool, Detail::Cell(true, .097 * Detail::Swing(State.Steer), .032, .325, .727, true) * Main);
    }
}

// Exterior only. Include parked vehicles so their bearings and control
// surfaces stay attached through boarding changes. Pass squared range in
// metres to tuck the exposed profiles inside the hull between 86 and 110 m.
template<typename TEmit>
void Trim(const FState& State, TEmit&& Emit, double RangeSq = 0.)
{
    constexpr double Full = 86. * 86., Limit = 110. * 110.;
    if (RangeSq >= Limit) return;
    const double Alpha = Detail::Unit((Limit - RangeSq) / (Limit - Full));
    const double Fraction = FMath::Max(.0001, Alpha * Alpha * (3. - 2. * Alpha));
    auto Place = [&](const TCHAR* Name, const FTransform& Pose, bool Vane = false)
    {
        if (RangeSq <= Full)
        {
            Emit(Name, Pose);
            return;
        }
        FVector P = Pose.GetTranslation();
        FVector Size(Fraction);
        if (State.Kind == 2)
        {
            // Carriages stay centred on their rings while the vanes retract.
            P.Z = 1.695 + (P.Z - 1.695) * Fraction;
            Size = FVector(Vane ? Fraction : 1., 1., Fraction);
        }
        else
        {
            const FVector Seat = State.Kind == 0 ? FVector(-2.048, 0., 1.278) : FVector(-2.98, 0., .217);
            P = Seat + (P - Seat) * Fraction;
        }
        Emit(Name, FTransform(Pose.GetRotation(), P, Size));
    };
    const double Turn = Detail::Swing(State.Steer);
    const double Pitch = Detail::Swing(State.Pitch / 18.);
    if (State.Kind == 0)
    {
        const double U = Detail::Unit((FMath::Abs(State.Speed) - 3.8) / 30.4);
        const double Lift = U * U * (3. - 2. * U);
        const double Flap = -2.75 - Lift * (5.5 + 14. * FMath::Abs(Turn) + 12. * FMath::Max(0., -Pitch));
        const FTransform Arm(FRotator(24. + 56. * Lift, 0., 0.), FVector(-2.064, 0., 1.381));
        Place(TEXT("fleet_trim_link"), Arm);
        Place(TEXT("fleet_trim_wing"), FTransform(FRotator(Flap, 0., 0.), Arm.TransformPosition(FVector(.239, 0., 0.))));
    }
    else if (State.Kind == 1)
    {
        const double Travel = Detail::Unit(FMath::Abs(State.Speed) / 40.);
        Place(TEXT("fleet_trim_hinge"), FTransform::Identity);
        for (double Side : {-1., 1.})
        {
            const double Tilt = 3.5 + Travel * (13. + 13. * Turn * Side - 4.5 * Pitch);
            Place(TEXT("fleet_trim_tab"), FTransform(FRotator(Tilt, 0., 0.), FVector(-3.148, 1.186 * Side, .232)));
        }
    }
    else if (State.Kind == 2)
    {
        const double Flow = Detail::Swing(State.Speed / 58.);
        const double Climb = Detail::Swing(State.Climb / 18.) - Pitch;
        Place(TEXT("fleet_trim_duct"), FTransform::Identity);
        for (double Side : {-1., 1.})
        {
            const double Lateral = -23.5 * Flow + 11.5 * Side * Turn;
            for (double Axle : {-1., 1.})
            {
                const double Tilt = Lateral + Axle * (3.25 + 4. * Climb);
                Place(TEXT("fleet_trim_vane"), FTransform(FRotator(Tilt, 0., 0.), FVector(.756 * Axle, 3.05 * Side, 1.31)), true);
            }
        }
    }
}
} // namespace Tide::InstrumentPoses
