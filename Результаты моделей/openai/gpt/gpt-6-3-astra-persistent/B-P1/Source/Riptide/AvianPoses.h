#pragma once

#include "CoreMinimal.h"

namespace AvianPoses
{
// All coordinates in meters, origin at the shoulders, +X along the beak.
struct FState
{
    int32 Variant = 0;
    float Phase = 0.f;     // radians, typically 14 to 17 per second
    float Beat = 0.f;      // 0 coasts, 1 climbs
    float Tuck = 0.f;      // 0 in free flight, 1 standing with wings closed
    float Distance = 0.f;
};

namespace Detail
{
inline double Smooth(double Start, double End, double Value)
{
    const double P = FMath::Clamp((Value - Start) / (End - Start), 0., 1.);
    return P * P * (3. - 2. * P);
}

inline const TCHAR* Part(int32 Variant, int32 Section)
{
    static const TCHAR* const Silver[] = {
        TEXT("avian_body0"), TEXT("avian_arm_l0"), TEXT("avian_arm_r0"),
        TEXT("avian_tip_l0"), TEXT("avian_tip_r0"), TEXT("avian_glide0"),
        TEXT("avian_roost0")
    };
    static const TCHAR* const Slate[] = {
        TEXT("avian_body1"), TEXT("avian_arm_l1"), TEXT("avian_arm_r1"),
        TEXT("avian_tip_l1"), TEXT("avian_tip_r1"), TEXT("avian_glide1"),
        TEXT("avian_roost1")
    };
    return (Variant & 1) ? Slate[Section] : Silver[Section];
}
} // namespace Detail

template<typename FEmit>
inline void Bird(const FState& State, FEmit&& Emit)
{
    const double T = FMath::Clamp(double(State.Tuck), 0., 1.);
    const double Beat = FMath::Clamp(double(State.Beat), 0., 1.)
                      * (1. - Detail::Smooth(44., 58., State.Distance));
    const double P = State.Phase;
    const double Stroke = FMath::Sin(P - .16 * FMath::Cos(P));
    const double Climb = FMath::Cos(P);
    const double Rest = T * T;
    const double Drift = FMath::Sin(P * .17 + State.Variant);
    const double Pitch = Rest * (2. * Drift + 5.3) + 10. * T * (1. - T) - 2.1 * Beat * Stroke * (1. - T);
    const double Yaw = Rest * 6. * Drift;
    const double Roll = .9 * Drift;
    const FVector Bob(0., 0., -.012 * Beat * Stroke * (1. - T));
    const FTransform Body(FRotator(Pitch, Yaw, Roll), Bob);

    if (State.Distance > 58.f)
    {
        Emit(Detail::Part(State.Variant, T > .62 ? 6 : 5), Body);
        return;
    }
    Emit(Detail::Part(State.Variant, 0), Body);

    // Webbed feet rotate behind the tail for cruise. On the beach the toes
    // are fixed relative to the sand while the body looks around.
    if (T > .02 || State.Distance < 18.f)
    {
        const double Retract = 1. - Detail::Smooth(.03, .76, T);
        const FTransform Feet(FRotator(-83. * Retract, 0., 0.), FVector(-.01, 0., -.052),
                              FVector(1., 1., 1. - .18 * Retract));
        const double Follow = 1. - Detail::Smooth(.24, .80, T);
        const FTransform Hip(FRotator(Pitch * Follow, Yaw * Follow, Roll * Follow), Bob * Follow);
        Emit(TEXT("avian_feet"), Feet * Hip);
    }

    // The wrist trails the elbow on the power stroke and folds back on
    // recovery. Separate twists keep the fan of primaries from moving rigidly.
    const double Fold = Detail::Smooth(.08, .95, T);
    const double Power = Beat * (1. - Fold);
    const double Recovery = FMath::Max(0., Climb);
    const double Lift = (4. + 2.5 * Drift) * (1. - Fold) + Power * (7. + 40. * Stroke)
                      + 35. * FMath::Sin(Fold * 3.14159265358979);
    const double Curl = -7. * (1. - Fold) - Power * (21. * Climb + 5. * Stroke) + 2. * Fold;
    const double Sweep = 3. * Power * Climb + 89. * Fold;
    const double Wrist = Power * (4. + 13. * Recovery) - 13. * Fold;
    const double Twist = Power * (2. - 6. * Climb) - 34. * Fold;
    const FVector Scale(1. - .62 * Fold, 1. - .51 * Fold, 1. - .28 * Fold);
    for (int32 I = 0; I < 2; ++I)
    {
        const double S = I == 0 ? -1. : 1.;
        const FTransform Shoulder(FRotator(Twist, S * Sweep, -S * Lift),
                                  FVector(.034 + .028 * Fold, S * (.047 + .013 * Fold), .019 + .003 * Fold));
        const FTransform Inner(FRotator::ZeroRotator, FVector::ZeroVector, Scale);
        Emit(Detail::Part(State.Variant, 1 + I), Inner * Shoulder * Body);
        const FVector Hinge = FVector(.024, .287 * S, .005) * Scale;
        const FTransform Outer(FRotator(-7. * Power * Climb + 13. * Fold, S * Wrist, -S * Curl), Hinge,
                               FVector(1. - .61 * Fold, 1. - .46 * Fold, 1. - .31 * Fold));
        Emit(Detail::Part(State.Variant, 3 + I), Outer * Shoulder * Body);
    }
}
} // namespace AvianPoses
