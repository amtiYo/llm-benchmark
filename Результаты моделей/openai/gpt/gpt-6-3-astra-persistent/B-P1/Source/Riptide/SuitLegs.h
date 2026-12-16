#pragma once

#include "SuitPoses.h"

// The first-person lower body lives at the feet in the same yaw frame as
// the competitors. Its scale is independent of the close hand projection.
namespace SuitPoses
{
struct FLegs
{
    FVector Velocity = FVector::ZeroVector; // meters per second in the feet frame
    double Eye = 1.61;      // current smoothed eye height above the foot origin
    double Slide = 0.;      // seconds remaining in the .78 second slide
    double AirTime = 0.;    // zero when supported, otherwise jump / fall time
    double Pitch = -89.;    // current camera elevation for visibility
    double Climb = -1.;     // normalized ladder traversal, negative when inactive
    double LadderYaw = 0.;  // signed direction from the view to the ladder
};

namespace Lower
{
struct FStep
{
    FVector Ankle;
    double Pitch, Yaw, Roll;
    double Ground = 0.;

    FStep(const FVector& Point, double Tilt, double Turn, double Lean)
        : Ankle(Point), Pitch(Tilt), Yaw(Turn), Roll(Lean) {}

    void Blend(const FStep& Other, double Weight)
    {
        Ankle = Detail::BlendPoint(Ankle, Other.Ankle, Weight);
        Pitch = Detail::Mix(Pitch, Other.Pitch, Weight);
        Yaw = Detail::Mix(Yaw, Other.Yaw, Weight);
        Roll = Detail::Mix(Roll, Other.Roll, Weight);
    }

    // The projected ankle clearance follows the heel and toe lugs. For
    // raised stair edges, the higher support wins over a steep foot angle.
    template<typename FGround>
    void Plant(FGround& Surface, double Lift)
    {
        const FRotator Facing(0., Yaw, 0.);
        const FVector Axis = Facing.RotateVector(FVector::ForwardVector);
        const FVector Toe = Ankle + Axis * .184;
        const FVector Heel = Ankle - Axis * .090;
        const double A = FMath::Clamp(double(Surface(Heel)), -.23, .42);
        const double B = FMath::Clamp(double(Surface(Toe)), -.23, .42);
        Ground = Detail::Mix(A, B, .090 / .274);
        const double Along = FMath::Clamp((B - A) / .274, -.56, .56);
        const double Load = 1. - Detail::Ease(.02, .156, Lift);
        Pitch += FMath::RadiansToDegrees(FMath::Atan2(Along, 1.)) * Load;
        const double Tilt = FMath::DegreesToRadians(Pitch);
        const double S = FMath::Sin(Tilt);
        const double C = FMath::Cos(Tilt);
        double Across = 0.;
        if (Load > .001)
        {
            const FVector Side = Ankle + Facing.RotateVector(FVector(0., .062, 0.));
            const double Delta = FMath::Clamp(double(Surface(Side)) - Ground, -.23, .42);
            Across = FMath::Clamp(Delta / .062, -.42, .42) * (1. - Detail::Ease(.045, .12, FMath::Abs(Delta)));
            Roll -= FMath::RadiansToDegrees(FMath::Atan2(Across * C, 1.)) * Load;
        }
        // Project the whole tread onto the fitted plane, including changes
        // to the contact point when the heel lifts or the boot rolls.
        const double R = FMath::DegreesToRadians(Roll);
        const double ForwardEdge = Along * C - S;
        const double Flat = Along * S + C;
        const double Outside = Across * FMath::Cos(R) + Flat * FMath::Sin(R);
        const double HeelLift = .083 * (Flat * FMath::Cos(R) - Across * FMath::Sin(R));
        const double Sole = Ground + FMath::Max(-.090 * ForwardEdge, .184 * ForwardEdge)
                          + .057 * FMath::Abs(Outside) + HeelLift;
        const double Stair = FMath::Max(A + .090 * S, B - .184 * S) + .083 * C;
        Ankle.Z = FMath::Max(Sole, Stair) + Lift;
    }
};

struct FGait
{
    double Phase, Slide, Duck, Run, Pace, Jump, Swim, Climbing, Glide, Dive;
    double Wave, Sideways, Forward, Landing;
    FVector Hips;
    FTransform Turn;

    explicit FGait(const FView& View, const FLegs& Legs)
    {
        using namespace Detail;
        Phase = View.Stride < 0.f ? View.Time * 10.1 : View.Stride;
        Wave = FMath::Sin(Phase);
        Climbing = Ease(.008, .22, Legs.Climb) - Ease(.76, 1., Legs.Climb);
        Slide = Ease(.034, .19, Legs.Slide) - Ease(.598, .781, Legs.Slide);
        Glide = Ease(.03, .97, View.Canopy);
        Dive = Sat(View.Air) * (1. - Glide);
        Swim = Sat(View.Wet) * (1. - Ease(.10, .38, Legs.Climb));
        const double Supported = (1. - Sat(View.Air)) * (1. - Swim) * (1. - Climbing);
        Duck = Sat((1.61 - Legs.Eye) / .56) * Supported;
        Jump = Ease(.145, .283, Legs.AirTime) * Supported;
        Run = Sat(View.Run) * (1. - Slide) * Supported;
        Pace = Sat(View.Movement) * (1. - Slide) * Supported;
        Landing = Sat(View.Landing) * Supported;
        const FVector Planar(Legs.Velocity.X, Legs.Velocity.Y, 0.);
        const FVector Dir = Planar.GetSafeNormal();
        Sideways = Dir.Y;
        Forward = Dir.X;
        const double Bob = Pace * (.052 + .021 * FMath::Cos(2. * Phase + .64));
        const double Breath = .004 * FMath::Sin(View.Time * 2.42);
        Hips = FVector(-.334 + .041 * Duck + .068 * Pace,
                       .016 * Wave * Pace - .012 * Sideways * Pace,
                       .898 - .405 * Duck - Bob - .097 * Landing + Breath);
        Hips = BlendPoint(Hips, FVector(-.236, .061, .259 + .008 * Wave), Slide);
        Hips = BlendPoint(Hips, FVector(-.264 - .074 * View.Movement, .034 * Wave,
                          .404 + .076 * View.Movement + .034 * FMath::Cos(View.Time * 2.64)), Swim);
        Hips = BlendPoint(Hips, FVector(-.265, .023 * FMath::Sin(12.57 * Legs.Climb),
                              .615 + .148 * Ease(.58, .92, Legs.Climb)), Climbing);
        const FVector Hanging(-.295 + .037 * FMath::Sin(View.Time * 2.15),
                              .035 * FMath::Sin(View.Time * 1.77), .849 + .021 * FMath::Sin(View.Time * 2.8));
        Hips = BlendPoint(Hips, BlendPoint(FVector(-.61, 0., .447), Hanging, Glide), Sat(View.Air));
        const double Facing = 49. * Climbing * FMath::Sin(FMath::DegreesToRadians(Legs.LadderYaw));
        Turn = FTransform(FRotator(0., Facing, 0.), FVector::ZeroVector);
    }

    template<typename FGround>
    FStep Foot(const FView& View, const FLegs& Legs, double Side, FGround& Surface) const
    {
        using namespace Detail;
        // The stride phase advances with distance. Around contact, the
        // derivative of the arc cancels almost all motion of the body.
        const double Swing = -Side * Wave;
        const double Arc = FMath::Abs(FMath::Atan2(Swing, -Side * FMath::Cos(Phase)));
        const double Swing2 = Swing * Swing;
        const double Travel = -Swing * (1. + Swing2 * (.2 - .41 * Swing2))
                            * Pace * (1. - .31 * Duck) / Mix(2.03, 1.74, Run);
        const double Plant = Ease(.46, 2.63, Arc);
        const double Trail = FMath::Max(0., Swing);
        const double SwingBack = Ease(1.47, 2.92, Arc);
        const double Lift = Pace * Plant * (.134 + .049 * Run + .088 * Swing) * (1. - .52 * Duck);
        const double Toe = Pace * (-(11. + 24. * Trail) * Swing
                          - SwingBack * (17. + 9. * Run)) * (.44 + .56 * FMath::Abs(Forward));
        const double Width = .163 + .045 * Duck - .032 * Pace;
        const double Offset = (.054 - .037 * Pace) * Side;
        const double Strafe = FMath::Clamp(.71 * Travel * Sideways * Side, -.046, .233);
        const FVector Base(.006 - .181 * Duck - .119 * Pace * (1. - Duck) - Offset + Travel * Forward,
                           (Width + Strafe) * Side, 0.);
        FStep Step(Base, Toe, Side * (6. + 11. * Duck) + Sideways * Pace * 22.,
                   -4.1 * Trail * Side * Pace);

        const double Line = .054 * FMath::Sin(View.Time * 4.26);
        const FStep Skid(FVector(.516 - .075 * Side + .48 * Line, .181 * Side + .019, 0.),
                          43. - 13. * Side, Side * 8. + 4., -2. * Side);
        Step.Blend(Skid, Slide);
        if (View.Air < .5f && Swim < .96 && Climbing < .96 && Jump < .92)
        {
            Step.Plant(Surface, Lift + .013 * Slide);
        }
        else
        {
            Step.Ankle.Z = .083 + Lift;
        }

        const double Rise = Ease(-3.6, 4.8, Legs.Velocity.Z);
        const FStep Tuck(Hips + FVector(-.074 - .175 * Side + .082 * Rise, Side * .184,
                                         -.694 + .135 * Rise + .051 * Side),
                         -19. - 12. * Side - 9. * Rise, Side * 12., -Side * 7.);
        Step.Blend(Tuck, Jump);
        const double Cycle = .48 * Phase + View.Time * (2.18 + .78 * View.Movement);
        const double Scull = Side * FMath::Sin(2. * Cycle + .47);
        const FStep Flutter(Hips + FVector(-.231 - .434 * View.Movement - .136 * Side * FMath::Cos(Cycle),
                                            (.178 + .043 * Scull) * Side, -.565 + .231 * View.Movement + .159 * Scull),
                            -28. - 28. * View.Movement - 14. * Scull, Side * 12., -Side * 10.);
        Step.Blend(Flutter, Swim);

        const double StepPhase = 12.56637061436 * Legs.Climb;
        const double Rung = .5 + .5 * Side * FMath::Cos(StepPhase);
        const double Pass = FMath::Max(0., Side * FMath::Sin(StepPhase));
        const FStep Climb(FVector(.061 - .097 * Pass + .131 * Ease(.55, .83, Legs.Climb),
                                   Side * .165, -.064 + .39 * Rung),
                          -14. * Pass, Side * 4., 0.);
        Step.Blend(Climb, Climbing);
        if (View.Air > 0.f)
        {
            const double Fluttering = FMath::Sin(2.87 * View.Time + Side * 1.81);
            FStep Airborne(FVector(-1.26, Side * .293, .383 + .116 * Fluttering), -58., Side * 18., 5.);
            const FStep Chute(FVector(.161 + .092 * Side + .085 * Fluttering,
                                      Side * (.204 - .029 * Fluttering), .151 + .032 * Side + .046 * Fluttering),
                              -5. + 7. * Fluttering, Side * 11., Side * 4.);
            Airborne.Blend(Chute, Glide);
            Step.Blend(Airborne, Sat(View.Air));
        }
        return Step;
    }
};

inline const TCHAR* Thigh(bool bRight)
{
    return bRight ? TEXT("suit_fp_thigh_r") : TEXT("suit_fp_thigh_l");
}

inline const TCHAR* Boot(bool bRight)
{
    return bRight ? TEXT("suit_fp_boot_r") : TEXT("suit_fp_boot_l");
}

// Knee hinges stay oriented along the foot direction during a lateral step.
template<typename FEmit>
inline void Leg(FEmit& Emit, const FTransform& Frame, const FVector& Hip, const FVector& Ankle,
                const FRotator& Shoe, const FVector& Pole, bool bRight)
{
    const double Stretch = FMath::Clamp(((Ankle - Hip).Size() + .002) / .854, 1., 1.142);
    const FVector Knee = Detail::Joint(Hip, Ankle, Pole, .440 * Stretch, .414 * Stretch);
    Emit(Thigh(bRight), Detail::Segment(Hip, Knee, .440) * Frame);
    Emit(TEXT("suit_fp_shin"), Detail::Segment(Knee, Ankle, .414) * Frame);
    Emit(Boot(bRight), FTransform(Shoe, Ankle) * Frame);
}
} // namespace Lower

// Surface receives a point in the feet frame and returns the floor Z in that
// same frame. The callback runs no more than six times per rendered frame.
template<typename FGround, typename FEmit>
inline void Legs(const FView& View, const FLegs& State, FGround&& Surface, FEmit&& Emit)
{
    using namespace Detail;
    const double HalfWidth = FMath::Tan(FMath::Clamp(double(View.Fov), 26., 128.) * .00872664625997165);
    const double HalfHeight = FMath::RadiansToDegrees(FMath::Atan2(HalfWidth, FMath::Max(1., double(View.Aspect))));
    const double Cone = HalfHeight - State.Pitch;
    if (Cone < 12. || (View.Air > .5f && View.Canopy < .04f)) return;
    const Lower::FGait Body(View, State);
    const double Threshold = 47. - Body.Duck * 21. - Body.Slide * 16. - Body.Climbing * 24.;
    if (Cone < Threshold && View.Wet < .1f && View.Canopy < .05f) return;
    Lower::FStep Steps[2] = { Body.Foot(View, State, -1., Surface), Body.Foot(View, State, 1., Surface) };
    const double Support = FMath::Clamp(.43 * (Steps[0].Ground + Steps[1].Ground), -.153, .102);
    const FVector Hips = Body.Hips + FVector(0., 0., Support * (1. - Body.Jump) * (1. - Body.Climbing));
    const double Twist = 6. * Body.Pace * FMath::Sin(Body.Phase) - 13. * Body.Slide;
    const double Sway = 2.6 * Body.Pace * FMath::Cos(Body.Phase) - 8. * Body.Slide;
    const FRotator Belt(2. * Body.Pace + 9. * Body.Slide - 28. * Body.Dive - 7. * Body.Swim, Twist, Sway);
    Emit(TEXT("suit_fp_belt"), FTransform(Belt, Hips) * Body.Turn);
    for (int32 I = 0; I != 2; ++I)
    {
        const double Side = I == 0 ? -1. : 1.;
        const FVector Hip = Hips + Belt.RotateVector(FVector(0., .101 * Side, 0.));
        const auto& Step = Steps[I];
        FVector Ankle = Step.Ankle;
        const FVector Delta = Ankle - Hip;
        if (Delta.Size() > .971) Ankle = Hip + Delta.GetSafeNormal() * .971;
        const FVector Pole(1. - .67 * Body.Slide,
                           Side * (.163 + .34 * Body.Duck - .39 * Body.Slide) + Body.Sideways * .19 * Body.Pace,
                           Body.Slide - .21 * Body.Dive);
        Lower::Leg(Emit, Body.Turn, Hip, Ankle, FRotator(Step.Pitch, Step.Yaw, Step.Roll), Pole, I != 0);
    }
}
} // namespace SuitPoses
