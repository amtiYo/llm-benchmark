#pragma once

#include "SuitRider.h"
#include "RayPoses.h"

// The pilot and both controls live in RAY's sprung hull frame in metres.
// Pass the same emitter to Tide::RayPoses::Draw and RayDriver. It applies
// Tide::RayPoses::Mount once, including to the cockpit sleeves and boots.
namespace SuitPoses
{
namespace RayRiding
{
struct FSeated
{
    FTransform Hips;
    FTransform Torso;
    FRotator Gaze;
    double Pace, Corner, Brace, Rise, Sink, Steer, Thrust, Breath;

    FSeated(const Tide::RayPoses::FState& State, const FRider& Pilot)
    {
        const double Speed = FMath::Abs(State.Speed);
        Thrust = FMath::Clamp(State.Thrust, -1., 1.);
        const double Lift = FMath::Clamp(State.Lift, -1., 1.);
        const double Look = FMath::Clamp(Pilot.LookYaw, -91., 91.);
        const double LookUp = FMath::Clamp(Pilot.LookPitch, -52., 43.);
        const double Phase = (Pilot.Variant & 7) * 1.3249;
        Steer = FMath::Clamp(State.Steer, -1., 1.);
        Pace = Detail::Ease(0., 46., Speed);
        Corner = Steer * (.12 + .88 * Detail::Ease(2., 29., Speed));
        Brace = FMath::Max(Detail::Sat(Pilot.Brake), Pace * Detail::Ease(.14, .98, -Thrust));
        Rise = FMath::Max(0., Lift);
        Sink = FMath::Max(0., -Lift);
        Breath = FMath::Sin(2.23 * Pilot.Time + Phase);
        const double Ripple = Pace * FMath::Sin(13.71 * Pilot.Time + Phase);
        const double Drive = FMath::Max(Thrust, 0.) * (.49 + .51 * Pace);

        // Stay in the cushion. The legs absorb the vertical travel, and the
        // arms counter the differential throw of the twin tillers.
        const FVector Shift(.002 + .013 * Brace + .009 * Sink, .011 * Corner,
                            .010 * Rise - .015 * Sink + .0013 * Breath + .001 * Ripple);
        Hips = FTransform(FRotator(-1.6 * Brace, 1.8 * Corner, 0.), Shift) * Tide::RayPoses::Hip();
        const double Pitch = -2.3 - 6.8 * Pace - 3.2 * Drive - 5.9 * Brace - 7.5 * Sink
                             + 2.5 * Rise + .64 * Breath + .17 * Ripple;
        const double Yaw = 8.6 * Steer + .092 * Look;
        const double Roll = 6.2 * Corner + .37 * Breath + .24 * Ripple;
        Torso = FTransform(FRotator(Pitch, Yaw, Roll), Hips.GetTranslation());
        // The helmet levels towards the horizon while the shoulders roll.
        Gaze = FRotator(.66 * LookUp - 3.1 - 2. * Pace - 3. * Sink + .66 * Rise + .42 * Breath,
                        .72 * Look + 8.9 * Steer, 2.1 * Corner + .26 * Ripple);
    }

    FVector LegPole(double Side) const
    {
        return FVector(1., .017 * Side + .014 * Corner, .31 - .044 * Brace);
    }

    double Pull(double Side) const
    {
        return Detail::Ease(.09, .95, .625 * Side * Steer - .375 * Thrust);
    }

    FVector Shoulder(double Side, bool bCockpit) const
    {
        const double Load = Pull(Side);
        if (!bCockpit)
            return Torso.TransformPosition(FVector(.008 + .017 * Load,
                (.213 + .009 * Load) * Side, .505 - .029 * Load));
        // The close harness curves behind the eye. Follow that seam through
        // a turn, keeping the shoulder plates clear of the dashboard view.
        return Hips.TransformPosition(FVector(-.115 + .021 * Pace - .011 * Side * Steer,
            .186 * Side + .014 * Corner, .38 - .019 * Sink + .012 * Rise - .015 * Load));
    }

    FVector Elbow(const FVector& Shoulder, const FVector& Wrist, double Side, bool bCockpit) const
    {
        // Extend progressively as an outside tiller approaches full throw.
        const double Load = Pull(Side);
        const double UpperArm = .308 + (bCockpit ? .009 : .023) * Load;
        const double LowerArm = bCockpit ? .354 : .292;
        const double Extra = ((Wrist - Shoulder).Size() + .018) / (UpperArm + LowerArm) - 1.;
        const double Scale = FMath::Min(1.14, 1. + .5 * (Extra + FMath::Sqrt(Extra * Extra + .0004)));
        const FVector Bend(-.21 - .19 * Brace,
                           Side * (.56 + .09 * Pace + .12 * Sink - .22 * Load) + .062 * Corner,
                           -1. + .16 * Rise + .045 * Breath);
        return Detail::Joint(Shoulder, Wrist, Bend, UpperArm * Scale, LowerArm * Scale);
    }
};
} // namespace RayRiding

template<typename FEmit>
inline void RayDriver(const Tide::RayPoses::FState& State, const FRider& Pilot, FEmit&& Emit)
{
    const bool bOutside = !State.Cockpit;
    const bool bMid = bOutside && Pilot.Distance > 25.;
    const bool bFar = bOutside && Pilot.Distance > 96.;
    const RayRiding::FSeated Body(State, Pilot);
    auto Piece = [&](int32 Id, const FTransform& Pose)
    {
        Emit(Detail::RunnerPart(Id, bMid, Pilot.Variant), Pose);
    };
    if (bOutside)
    {
        const FVector Neck = Body.Torso.TransformPosition(FVector(.012, 0., .595));
        Piece(5, Body.Torso);
        Piece(9, FTransform(Body.Gaze, Neck));
        if (Pilot.Distance > 156.) return;
        if (!bMid) Riding::Vest(Emit, Body.Torso, Pilot.Variant);
    }
    else
    {
        Emit(TEXT("suit_fp_belt"), Body.Hips);
    }

    for (int32 I = 0; I < 2; ++I)
    {
        const bool bRight = I != 0;
        const double Side = bRight ? 1. : -1.;
        if (!bFar)
        {
            const FVector Hip = Body.Hips.TransformPosition(FVector(.003, .104 * Side, .004));
            // The simplified soles lose the final two millimetres of tread.
            const FTransform Foot = FTransform(FVector(-.047, 0., bMid ? .080 : .082))
                                    * Tide::RayPoses::Pedal(bRight);
            const FVector Ankle = Foot.GetTranslation();
            const FVector Knee = Detail::Joint(Hip, Ankle, Body.LegPole(Side), .440, .414);
            const FTransform Upper = Detail::Segment(Hip, Knee, .440);
            const FTransform LowerLeg = Detail::Segment(Knee, Ankle, .414);
            if (bOutside)
            {
                Piece(2, Upper);
                Piece(3, LowerLeg);
                Piece(4, Foot);
            }
            else
            {
                Emit(Lower::Thigh(bRight), Upper);
                Emit(TEXT("suit_fp_shin"), LowerLeg);
                Emit(Lower::Boot(bRight), Foot);
            }
        }

        const FVector Shoulder = Body.Shoulder(Side, State.Cockpit);
        const FTransform Hand = FTransform(FVector(-.080, .061 * Side, 0.)) * Tide::RayPoses::Grip(bRight, State);
        const FVector Wrist = Hand.GetTranslation();
        const FVector Elbow = Body.Elbow(Shoulder, Wrist, Side, State.Cockpit);
        const FTransform UpperArm = Detail::Segment(Shoulder, Elbow, .308);
        if (bOutside) Piece(0, UpperArm);
        if (State.Cockpit)
        {
            Piece(0, FTransform(FRotator::ZeroRotator, FVector::ZeroVector, FVector(.918, .918, 1.)) * UpperArm);
            FRotator Sleeve = (Wrist - Elbow).Rotation();
            Sleeve.Roll = -Side * (12. + 4. * Body.Brace + 3. * Body.Rise) - 5. * Body.Steer;
            const FVector Scale((Wrist - Elbow).Size() / .451, .925, .925);
            Emit(bRight ? TEXT("suit_arm_r") : TEXT("suit_arm_l"), FTransform(Sleeve, Wrist, Scale));
            Emit(bRight ? TEXT("suit_drive_r") : TEXT("suit_drive_l"), Hand);
        }
        else if (bFar)
        {
            Piece(1, Detail::Segment(Elbow, Wrist, .292));
        }
        else
        {
            const TCHAR* Palm = bMid
                ? (bRight ? TEXT("suit_runner_palm_r_mid") : TEXT("suit_runner_palm_l_mid"))
                : (bRight ? TEXT("suit_runner_palm_r") : TEXT("suit_runner_palm_l"));
            Emit(bMid ? TEXT("suit_runner_wrist_mid") : TEXT("suit_runner_wrist"),
                 Detail::Segment(Elbow, Wrist, .292));
            Emit(Palm, Hand);
        }
    }
}
} // namespace SuitPoses
