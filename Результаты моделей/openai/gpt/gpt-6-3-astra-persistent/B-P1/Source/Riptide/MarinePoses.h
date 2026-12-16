#pragma once

#include "CoreMinimal.h"

// All transforms and event points are in local metres. The course origin
// is the water surface below the adult's breach, +X along the passage.
namespace Tide::MarinePoses
{
struct FWhale
{
    FVector Position = FVector::ZeroVector;
    double Pitch = 0., Yaw = 0., Roll = 0.; // degrees
    double Phase = 0.;                      // tail beat in radians
    double Beat = .48;                      // relative swimming effort
    double Spread = 0.;                    // extend both pectoral fins
    double Curl = 0.;                      // arch for a fluke-up dive
    double Exhale = 0.;                    // blowhole pulse
    double Scale = 1.;
    double Distance = 0.;
    bool Calf = false;
};

struct FPoints
{
    FVector Nose, Blowhole, Back, Tail;
    FVector LeftTip, RightTip;              // pectoral fins
    FVector LeftFluke, RightFluke;
};

namespace Detail
{
inline double Ease(double A, double B, double T)
{
    const double P = FMath::Clamp((T - A) / (B - A), 0., 1.);
    return P * P * (3. - 2. * P);
}

// Integral of Ease. A temporary acceleration can now be added to stroke
// frequency without jumping back to another point in the stroke cycle.
inline double Ramp(double A, double B, double T)
{
    const double P = FMath::Clamp((T - A) / (B - A), 0., 1.);
    return FMath::Max(0., T - B) + (B - A) * P * P * P * (1. - .5 * P);
}

struct FStation
{
    double T, X, Z, Pitch, Roll;
};

inline double Tangent(double A, double B)
{
    return A * B > 0. ? 2. * A * B / (A + B) : 0.;
}

template<int32 N>
inline void Follow(FWhale& W, double T, const FStation (&Path)[N])
{
    int32 I = 0;
    while (I + 2 < N && Path[I + 1].T < T) ++I;
    const auto& A = Path[I];
    const auto& B = Path[I + 1];
    const double H = B.T - A.T;
    const double U = FMath::Clamp((T - A.T) / H, 0., 1.);
    const double V = 1. - U;
    auto Interpolate = [&](double FStation::* Key)
    {
        const double D = (B.*Key - A.*Key) / H;
        const double L = I > 0 ? Tangent((A.*Key - Path[I - 1].*Key) / (A.T - Path[I - 1].T), D) : D;
        const double R = I + 2 < N ? Tangent(D, (Path[I + 2].*Key - B.*Key) / (Path[I + 2].T - B.T)) : D;
        return A.*Key + U * U * (3. - 2. * U) * (B.*Key - A.*Key) + H * U * V * (V * L - U * R);
    };
    W.Position = FVector(Interpolate(&FStation::X), 0., Interpolate(&FStation::Z));
    W.Pitch = Interpolate(&FStation::Pitch);
    W.Roll = Interpolate(&FStation::Roll);
}

inline void Adult(FWhale& W, double T)
{
    // Build speed below the surface, then roll onto the shoulder. Around
    // the apex the centre follows z = 1.78 - 4.905 * (t - 8.09)^2.
    static constexpr FStation Track[] = {
        { 0., -42., -8.0, -4., -2.},    { 2.5, -30.5, -9.2, -6.4, -7.},
        { 4.5, -19.4, -10.3, -2., -3.}, { 5.4, -13.3, -9.9, 14., 2.},
        { 6.3, -7.75, -7.9, 43., 11.},  { 6.8, -5.0, -5.02, 56., 26.},
        { 7.15, -3.67, -2.56, 62., 40.},{ 7.4, -2.70, -.555, 65., 50.},
        { 7.6, -1.92, .602, 64., 61.},  { 7.8, -1.14, 1.367, 62., 73.},
        { 8., -.35, 1.74, 57., 85.},    { 8.09, 0., 1.78, 54., 91.},
        { 8.2, .43, 1.721, 48., 98.},   { 8.4, 1.22, 1.309, 36., 110.},
        { 8.6, 2., .504, 22., 122.},    { 8.8, 2.79, -.69, 7., 132.},
        { 9.02, 3.64, -1.72, -4., 139.},{ 9.38, 4.99, -2.81, -12., 144.},
        {10.4, 8.57, -4.58, -18., 131.},{11.6, 12.62, -5.48, -9., 84.},
        {13.1, 17.4, -5.56, 4., 31.},   {15.1, 23.8, -4.23, 15., 6.},
        {16.2, 27.1, -3.1, 17., -3.},   {18.37, 34.03, -1.18, 7., -4.},
        {18.92, 36.1, -.76, 4.4, -3.},  {19.44, 38., -.68, 1.1, -2.},
        {20.18, 40.43, -.71, -3.1, 0.}, {21.18, 43.9, -.93, -8.6, 3.},
        {22., 46.25, -1.31, -17., 4.},  {23.08, 49.3, -2.81, -37., 2.},
        {24.1, 51.66, -5.16, -51., -2.},{25., 53.1, -7.18, -45., -8.},
        {26.5, 56., -8.78, -21., -11.}, {28., 60., -9.1, -4., -3.}
    };
    Follow(W, T, Track);
    const double Drive = Ease(2.7, 6.4, T) - Ease(7.36, 8.52, T);
    const double Coast = Ease(7.4, 8.21, T) - Ease(9.26, 12.4, T);
    const double Float = Ease(16.1, 18.44, T) - Ease(23.8, 26.3, T);
    W.Phase = T * 1.37 + 1.17 * (Ramp(2.7, 6.4, T) - Ramp(7.42, 8.87, T)) - .64;
    W.Beat = .49 + .50 * Drive - .40 * Coast - .396 * Float;
    W.Spread = .07 + .88 * (Ease(6.32, 7.87, T) - Ease(8.43, 10.36, T)) + .29 * Float;
    W.Curl = Ease(20.37, 23.17, T) - Ease(23.67, 25.72, T);
    W.Exhale = Ease(18.47, 18.69, T) - Ease(18.75, 19.82, T);
}

inline void Young(FWhale& W, double T)
{
    // An independent surfacing, a lower leap in the wake of the adult,
    // a breath and a shallow roll back into open water.
    static constexpr FStation Track[] = {
        { 0., -41., -5., 0., -7.},       { 2.8, -31.3, -3.3, 18., 4.},
        { 4.4, -25.8, -1.0, 14., 11.},   { 5.1, -23.6, -.42, 4., 7.},
        { 6.1, -20.6, -.61, -12., 2.},   { 7.6, -14.9, -3., -22., -8.},
        { 8.52, -10.72, -3.62, -4., -6.},{ 9.38, -6.71, -2.48, 34., 1.},
        { 9.83, -4.64, -.75, 43., 14.},  {10.08, -3.49, .177, 42., 26.},
        {10.29, -2.53, .69, 31., 36.},   {10.54, -1.38, .814, 13., 44.},
        {10.74, -.47, .471, -2., 42.},   {11.02, .78, -.57, -25., 34.},
        {11.44, 2.5, -1.77, -31., 26.},  {12.61, 7.1, -3.42, -13., 5.},
        {14.04, 12.57, -3.56, 6., -8.},  {15.6, 18.55, -1.61, 18., -4.},
        {16.62, 22.67, -.48, 9.4, -3.},  {17.35, 25.4, -.34, .6, -1.},
        {18.52, 30.22, -.71, -8., 4.},   {19.72, 34.79, -1.48, -11., 6.},
        {21.53, 41.55, -1.25, 5., 0.},   {22.71, 45.7, -.53, 2., -6.},
        {23.37, 48.21, -.56, -8., -3.},  {24.42, 51.44, -1.67, -26., 6.},
        {26.17, 55.8, -4.28, -24., 13.}, {28., 61.3, -5.03, -5., 4.}
    };
    Follow(W, T, Track);
    const double Leap = Ease(8.36, 10.38, T) - Ease(10.73, 12.51, T);
    W.Scale = .54;
    W.Phase = T * 2.33 + 1.22 * (Ramp(7.6, 9.3, T) - Ramp(10.13, 11., T));
    W.Beat = .62 + .28 * Leap - .32 * (Ease(15.6, 16.6, T) - Ease(17.7, 19.8, T));
    W.Spread = .39 + .54 * Leap;
    W.Curl = .60 * (Ease(22.84, 24.36, T) - Ease(24.68, 26.62, T));
    W.Exhale = Ease(16.63, 16.83, T) - Ease(16.94, 17.66, T);
}
} // namespace Detail

// T is elapsed seconds in one 28 s passage. Mount the calf on a parallel
// lane 9 to 13 m away. A positive Side exposes the belly towards -Y.
inline FWhale Passage(double Seconds, bool Calf, double Side, double Distance)
{
    const double T = FMath::Clamp(Seconds, 0., 28.);
    FWhale W;
    W.Calf = Calf;
    W.Distance = Distance;
    if (Calf) Detail::Young(W, T);
    else Detail::Adult(W, T);
    const double Sign = Side < 0. ? -1. : 1.;
    W.Position.Y = Sign * (Calf ? 1.16 : .86) * FMath::Sin(T * .31 + (Calf ? .46 : .23));
    W.Yaw = Sign * (Calf ? 5.8 : 3.6) * FMath::Cos(T * .31 + (Calf ? .46 : .23));
    W.Roll *= Sign;
    return W;
}

template<typename FEmit>
inline FPoints Whale(const FWhale& W, FEmit&& Emit)
{
    const double P = W.Phase;
    const double Beat = FMath::Clamp(W.Beat, 0., 1.);
    const double Fins = FMath::Clamp(W.Spread, 0., 1.);
    const double Dive = FMath::Clamp(W.Curl, 0., 1.);
    const double Stroke = Beat * FMath::Sin(P);
    const FRotator Facing(W.Pitch + 1.65 * Stroke, W.Yaw, W.Roll + 1.86 * Beat * FMath::Cos(P * .53));
    const FTransform Body(Facing, W.Position, FVector(W.Scale));
    Emit(W.Calf ? TEXT("marine_calf") : TEXT("marine_humpback"), Body);
    // Each posterior hinge lies on the centre of a rounded sleeve of skin.
    // The pressure wave reaches the trailing edge after the tailstock.
    const FTransform Root(FRotator(14.3 * Stroke - 12.8 * Dive, 0., 0.), FVector(-2.836, 0., .043));
    const FTransform Joint(FRotator(18.4 * Beat * FMath::Sin(P - .67) - 13.9 * Dive, 0., 0.),
                           FVector(-1.653, 0., -.030));
    const FTransform Rudder(FRotator(-21.7 * Beat * FMath::Cos(P - .86) - 15.1 * Dive, 0., 0.),
                             FVector(-1.38, 0., -.016));
    const FTransform Peduncle = Root * Body;
    const FTransform Stock = Joint * Peduncle;
    const FTransform Flukes = Rudder * Stock;
    Emit(TEXT("marine_peduncle"), Peduncle);
    Emit(TEXT("marine_stock"), Stock);
    Emit(TEXT("marine_flukes"), Flukes);

    FPoints Points;
    Points.Nose = Body.TransformPosition(FVector(6.81, 0., .037));
    Points.Blowhole = Body.TransformPosition(FVector(3.12, 0., 1.07));
    Points.Back = Body.TransformPosition(FVector(-1.66, 0., 1.30));
    Points.Tail = Flukes.TransformPosition(FVector(-.876, 0., .018));
    Points.LeftFluke = Flukes.TransformPosition(FVector(-.833, -2.56, .123));
    Points.RightFluke = Flukes.TransformPosition(FVector(-.833, 2.56, .123));
    for (int32 I = 0; I < 2; ++I)
    {
        const double S = I == 0 ? -1. : 1.;
        const double Drift = FMath::Sin(.48 * P + S * 1.25);
        const double Sweep = 55. - 43. * Fins + 3.8 * Drift;
        const double Lift = -19. + 24. * Fins + 5.6 * Drift + 6. * Stroke;
        const double Twist = 11. + 5. * Drift - 32. * Fins;
        const FTransform Shoulder(FRotator(Twist, Sweep * S, -Lift * S), FVector(1.32, 1.005 * S, -.492));
        const FTransform Flipper = Shoulder * Body;
        Emit(I == 0 ? TEXT("marine_flipper_l") : TEXT("marine_flipper_r"), Flipper);
        const FVector Tip = Flipper.TransformPosition(FVector(-.804, 4.218 * S, -.236));
        if (I == 0) Points.LeftTip = Tip;
        else Points.RightTip = Tip;
    }
    return Points;
}

// Moorish idol, blue tang, flame angelfish and yellowtail fusilier.
// Phase is in radians. A cruising school advances at 9 to 14 rad/s.
template<typename FEmit>
inline void Fish(int32 Species, double Phase, double Distance, FEmit&& Emit)
{
    static const TCHAR* const Bodies[] = {
        TEXT("marine_fish0"), TEXT("marine_fish1"), TEXT("marine_fish2"), TEXT("marine_fish3")
    };
    static const TCHAR* const Fins[] = {
        TEXT("marine_fish0_tail"), TEXT("marine_fish1_tail"),
        TEXT("marine_fish2_tail"), TEXT("marine_fish3_tail")
    };
    static const TCHAR* const Distant[] = {
        TEXT("marine_shoal0"), TEXT("marine_shoal1"), TEXT("marine_shoal2"), TEXT("marine_shoal3")
    };
    static constexpr double Span[] = { .116, .111, .071, .124 };
    static constexpr double Depth[] = { .006, .002, .004, .002 };
    const int32 K = Species & 3;
    const double P = Phase - .24 * FMath::Cos(Phase * .5);
    const double S = FMath::Sin(P);
    const double Bank = 3.8 * FMath::Sin(P * .39 - .88);
    const double Yaw = S * (K == 3 ? 5.2 : 3.6);
    const FTransform Head(FRotator(1.7 * FMath::Cos(.38 * P), Yaw, Bank),
                          FVector(0., -.056 * Span[K] * S, .019 * Span[K] * Bank));
    if (Distance > 11.)
    {
        Emit(Distant[K], Head);
        return;
    }
    const double Flick = (K == 2 ? 19. : 26.) * FMath::Sin(P - .89);
    const FTransform Tail(FRotator(0., Flick, .73 * Bank), FVector(-Span[K], 0., Depth[K]));
    Emit(Bodies[K], Head);
    Emit(Fins[K], Tail * Head);
}

// The reef origins lie at the seafloor. The bottom of each footing is
// buried slightly so it can accommodate a slope without a visible gap.
inline const TCHAR* Reef(int32 Variant)
{
    static const TCHAR* const Names[] = {
        TEXT("marine_coral0"), TEXT("marine_coral1"), TEXT("marine_coral2"),
        TEXT("marine_coral3"), TEXT("marine_kelp0"), TEXT("marine_kelp1")
    };
    return Names[FMath::Clamp(Variant, 0, 5)];
}
} // namespace Tide::MarinePoses
