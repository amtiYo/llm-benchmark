#pragma once

#include "CoreMinimal.h"

// HELIOS 62, in ship-local metres. Body position and yaw come from the caller.
namespace Tide::HeliosPoses
{
namespace Detail
{
inline double Visibility(double RangeSq, double Full, double Limit)
{
    const double A = FMath::Clamp((Limit * Limit - RangeSq) / (Limit * Limit - Full * Full), 0., 1.);
    return A * A * (3. - 2. * A);
}

inline double Pulse(double Phase)
{
    const double A = FMath::Clamp((FMath::Cos(Phase) - .56) / .44, 0., 1.);
    return A * A * (3. - 2. * A);
}
} // namespace Detail

// Time is elapsed seconds. RangeSq is the camera distance squared in m².
// The main assembly remains present at any range. Tiny moving details
// retract into their fixed housings before the last instance is culled.
template<typename TEmit>
void Draw(double Time, double RangeSq, TEmit&& Emit)
{
    Emit(TEXT("fleet_helios"), FTransform::Identity);
    Emit(TEXT("fleet_helios_aft"), FTransform::Identity);
    Emit(TEXT("fleet_helios_bay"), FTransform::Identity);
    Emit(TEXT("fleet_helios_bow"), FTransform::Identity);
    Emit(TEXT("fleet_helios_bridge"), FTransform::Identity);

    if (RangeSq >= 920. * 920.) return;
    const double Radar = FMath::Max(.003, Detail::Visibility(RangeSq, 750., 920.));
    const FRotator Main(0., FMath::Fmod(Time * 78. + 24., 360.), 0.);
    const FRotator Aft(0., FMath::Fmod(Time * -117. - 19., 360.), 0.);
    Emit(TEXT("fleet_helios_radar"), FTransform(Main, FVector(10.91, 0., 23.88), FVector(Radar)));
    Emit(TEXT("fleet_helios_radar"), FTransform(Aft, FVector(-5.85, 0., 17.56), FVector(.747 * Radar)));

    if (RangeSq >= 750. * 750.) return;
    const double Lights = Detail::Visibility(RangeSq, 625., 750.);
    const double Beat = 4.314 * Time;
    auto Beacon = [&](FVector P, double Phase)
    {
        const double Scale = FMath::Max(.003, Lights * (.113 + .887 * Detail::Pulse(Phase)));
        Emit(TEXT("fleet_helios_flash"), FTransform(FRotator::ZeroRotator, P, FVector(Scale)));
    };
    Beacon(FVector(10.23, -3.56, 26.48), Beat);
    Beacon(FVector(10.23, 3.56, 26.48), Beat);
    Beacon(FVector(-6.83, 6.05, 16.89), Beat + 3.14159265);

    if (RangeSq >= 330. * 330.) return;
    const double Approach = Detail::Visibility(RangeSq, 260., 330.);
    for (int32 I = 0; I < 5; ++I)
    {
        // Travel from the transom towards the landing disc. The paired
        // thresholds share one mesh, so each phase uses one instance.
        const double Current = Approach * Detail::Pulse(Time * 7.15 - I * 1.063);
        const FVector P(-46.55 + I * 1.54, -5.25, 5.548 + Current * .094);
        Emit(TEXT("fleet_helios_guide"), FTransform(P));
    }
    if (RangeSq >= 100. * 100.) return;
    const double Screen = Detail::Visibility(RangeSq, 80., 100.);
    const FRotator Sweep(0., FMath::Fmod(78. * Time + 24., 360.), 0.);
    const FVector Position(9.36, -3.71, 12.30 + .133 * Screen);
    Emit(TEXT("fleet_helios_echo"), FTransform(Sweep, Position));
}
} // namespace Tide::HeliosPoses
