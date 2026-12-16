#pragma once

#include "CoreMinimal.h"

// DART local coordinates use metres, X forward, Y right, Z up. All visible
// parts and the rider share Mount(). Pass their local transforms to Show().
namespace Tide::DartPoses
{
struct FState
{
    double Steer = 0.;    // Normalized visual steering. Positive turns right.
    double Spin = 0.;     // Degrees. Forward travel decreases this angle.
    double Front = 0.;    // Fork displacement along the stanchions in metres.
    double Rear = 0.;     // Vertical displacement of the rear axle in metres.
    double Speed = 0.;    // Metres per second.
    double Charge = 1.;   // Remaining boost, zero to one.
    bool Cockpit = false;
    bool Boosting = false;
    bool Parked = false;
};

namespace Detail
{
inline FVector FrontAxle() { return FVector(.792, 0., .364); }
inline FVector RearAxle() { return FVector(-.764, 0., .347); }
inline FVector ForkAxis() { return FVector(-.45399049974, 0., .89100652419); }

inline FTransform Pivot(const FVector& Center, const FQuat& Turn)
{
    return FTransform(Turn, Center - Turn.RotateVector(Center));
}

inline FTransform Steering(double Steer)
{
    const double Angle = FMath::DegreesToRadians(28. * FMath::Clamp(Steer, -1., 1.));
    return Pivot(FVector(.414, 0., 1.049), FQuat(ForkAxis(), Angle));
}

inline FTransform Slider(const FState& State)
{
    FTransform Result = Steering(State.Steer);
    Result.AddToTranslation(ForkAxis() * FMath::Clamp(State.Front, -.06, .105));
    return Result;
}

inline FTransform Swingarm(double Rear)
{
    const FVector Axle(-.097, 0., .437);
    const FVector Sweep = RearAxle() - Axle;
    const double Height = Sweep.Z + FMath::Clamp(Rear, -.06, .105);
    const double Length = Sweep.Size();
    const double Angle = FMath::Asin(Height / Length) - FMath::Asin(Sweep.Z / Length);
    return Pivot(Axle, FQuat(FVector::RightVector, Angle));
}

inline FTransform Damper(const FTransform& Arm)
{
    const FVector Bottom = Arm.TransformPosition(FVector(-.342, 0., .509));
    const FVector Link = FVector(-.211, 0., .816) - Bottom;
    const FQuat Turn = FQuat::FindBetweenNormals(FVector::UpVector, Link.GetSafeNormal());
    return FTransform(Turn, Bottom, FVector(1., 1., Link.Size() / .34));
}

inline double TireHeight(double Radius, double WidthRadius, double Camber)
{
    // Contact height of a rounded tread along the local road normal.
    const double Radial = FMath::Sqrt(FMath::Max(0., 1. - Camber * Camber));
    return WidthRadius + (Radius - WidthRadius) * Radial;
}

inline FTransform Dashboard()
{
    return FTransform(FRotator(-31., 0., 0.), FVector(.511, 0., 1.302));
}

template <typename TEmit>
void Instruments(const FState& State, const FTransform& Head, TEmit&& Emit)
{
    const FTransform Screen = Dashboard() * Head;
    const double Kmh = FMath::Abs(State.Speed) * 3.6;
    const double Sweep = -124. + 248. * FMath::Clamp(Kmh / 180., 0., 1.);
    const FTransform Needle(FRotator(0., 0., Sweep), FVector(-.0047, -.076, .003), FVector(.86));
    Emit(TEXT("fleet_needle"), Needle * Screen);

    // Every LCD segment has a fixed instance slot. Switch unused ones behind
    // the opaque backing so a speed change never reallocates the batch.
    auto Segment = [&](double Y, double Z, bool Vertical, bool Lit, double Length = 1.)
    {
        const FTransform Pose(FRotator(0., 0., Vertical ? 90. : 0.),
                              FVector(Lit ? -.0021 : .005, Y, Z), FVector(1., Length, 1.));
        Emit(TEXT("fleet_dart_segment"), Pose * Screen);
    };
    constexpr uint8 Digits[] = {0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f};
    const int32 Reading = FMath::Clamp(FMath::RoundToInt(Kmh), 0, 999);
    for (int32 I = 0; I < 3; ++I)
    {
        const uint8 Bits = Digits[(Reading / (I == 0 ? 100 : I == 1 ? 10 : 1)) % 10];
        const double Y = .036 + I * .039;
        Segment(Y,          .0510, false, Bits & 0x01);
        Segment(Y + .0135,  .0375, true,  Bits & 0x02);
        Segment(Y + .0135,  .0105, true,  Bits & 0x04);
        Segment(Y,         -.0030, false, Bits & 0x08);
        Segment(Y - .0135,  .0105, true,  Bits & 0x10);
        Segment(Y - .0135,  .0375, true,  Bits & 0x20);
        Segment(Y,          .0240, false, Bits & 0x40);
    }
    for (int32 I = 0; I < 10; ++I)
        Segment(.022 + I * .012, -.047, true, State.Charge * 10. > I, .73);
}
} // namespace Detail

inline FTransform Grip(bool Right, double Steer)
{
    const FTransform Hand(FQuat::Identity, FVector(.187, Right ? .404 : -.404, 1.189));
    return Hand * Detail::Steering(Steer);
}

inline FTransform Peg(bool Right)
{
    return FTransform(FQuat::Identity, FVector(-.121, Right ? .216 : -.216, .382));
}

inline FTransform Hip()
{
    return FTransform(FQuat::Identity, FVector(-.319, 0., 1.036));
}

inline FVector Eye()
{
    return FVector(-.276, 0., 1.659);
}

inline FTransform Lamp(double Steer)
{
    return FTransform(FRotator(-7., 0., 0.), FVector(.691, 0., 1.127)) * Detail::Steering(Steer);
}

inline FTransform Mount(const FState& State, const FTransform& Body)
{
    // The chassis pitches between the two sprung axle centers. Keep both
    // tires on the slope given by Body's pitch while leaning into a turn.
    const FTransform Fork = Detail::Slider(State);
    const FVector Front = Fork.TransformPosition(Detail::FrontAxle());
    const FVector Rear = Detail::Swingarm(State.Rear).TransformPosition(Detail::RearAxle());
    const double Roll = FMath::DegreesToRadians(FMath::Clamp(Body.Rotator().Roll, -60., 60.));
    const FVector Normal(0., -FMath::Sin(Roll), FMath::Cos(Roll));
    const FVector WheelAxis = Fork.GetRotation().RotateVector(FVector::RightVector);
    const double RearH = Detail::TireHeight(.347, .071, Normal.Y);
    double Pitch = 0.;
    FQuat Swing = FQuat::Identity;
    // At full lock the inclined steering stem changes front wheel camber.
    // Re-evaluate the contact after each pitch correction to account for it.
    for (int32 I = 0; I < 3; ++I)
    {
        const double FrontLean = Normal | Swing.RotateVector(WheelAxis);
        const double FrontH = Detail::TireHeight(.364, .056, FrontLean);
        const FVector Delta = Swing.RotateVector(Front - Rear);
        Pitch += (FrontH - RearH - (Normal | Delta)) / (Delta.X * Normal.Z);
        Swing = FQuat(-FVector::RightVector, Pitch);
    }
    const double Height = (RearH - (Normal | Swing.RotateVector(Rear))) / Normal.Z;
    return FTransform(Swing, FVector(0., 0., Height)) * Body;
}

template <typename TEmit>
void Draw(const FState& State, TEmit&& Emit)
{
    const FTransform Head = Detail::Steering(State.Steer);
    const FTransform Lower = Detail::Slider(State);
    const FTransform Arm = Detail::Swingarm(State.Rear);
    const FRotator Spin(State.Spin, 0., 0.);
    Emit(TEXT("fleet_dart"), FTransform::Identity);
    Emit(TEXT("fleet_dart_fork"), Head);
    Emit(TEXT("fleet_dart_axle"), Lower);
    Emit(TEXT("fleet_dart_arm"), Arm);
    Emit(TEXT("fleet_dart_shock"), Detail::Damper(Arm));
    Emit(TEXT("fleet_dart_front"), FTransform(Spin, Detail::FrontAxle()) * Lower);
    Emit(TEXT("fleet_dart_rear"), FTransform(Spin, Detail::RearAxle()) * Arm);
    if (State.Parked)
        Emit(TEXT("fleet_dart_stand"), FTransform::Identity);
    if (State.Cockpit)
        Detail::Instruments(State, Head, Emit);
    else
        Emit(TEXT("fleet_vfx_dart"), Head);
    if (State.Boosting && !State.Cockpit)
        for (int32 S : {-1, 1})
            Emit(TEXT("fleet_vfx_plume"), FTransform(FQuat::Identity, FVector(-.894, S * .128, .899),
                                                    FVector(.217, .277, .238)));
}
} // namespace Tide::DartPoses
