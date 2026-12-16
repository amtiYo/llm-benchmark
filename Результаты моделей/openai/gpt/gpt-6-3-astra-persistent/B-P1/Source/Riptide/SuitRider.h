#pragma once

#include "DartPoses.h"
#include "SuitLegs.h"

// DART rider in the bike's local metre frame. The same Mount transform must
// be applied to the vehicle and the rider, including for the pilot's view.
namespace SuitPoses
{
struct FRider
{
    int32 Variant = 0;
    double Time = 0.;
    double Distance = 0.;
    double Brake = 0.;     // zero to one
    double LookYaw = 0.;   // signed yaw relative to the chassis
    double LookPitch = 0.;
};

namespace Riding
{
struct FSeated
{
    FTransform Torso;
    double Turn, Pace, Brake, Look, Load, Wind;

    FSeated(const Tide::DartPoses::FState& Bike, const FRider& Pilot)
    {
        Turn = FMath::Clamp(Bike.Steer, -1., 1.);
        Pace = Detail::Ease(0., 40., FMath::Abs(Bike.Speed));
        Brake = Detail::Sat(Pilot.Brake);
        Look = FMath::Clamp(Pilot.LookYaw, -81., 81.);
        Load = FMath::Clamp((Bike.Front + 2. * Bike.Rear) / .315, -.57, 1.);
        Wind = FMath::Sin(2.42 * Pilot.Time + 1.728 * (Pilot.Variant & 7));
        const FVector Crouch(.023 * Brake + .022 * Pace, .018 * Turn, -.023 + .041 * Load);
        const FVector Hips = Tide::DartPoses::Hip().GetTranslation() + Crouch;
        const double Lean = -15. - 16. * Pace + 4. * Brake - 3. * Load + .67 * Wind;
        Torso = FTransform(FRotator(Lean, 7. * Turn + .094 * Look, 5.7 * Turn), Hips);
    }
};

template<typename FEmit>
inline void Vest(FEmit& Emit, const FTransform& Torso, int32 Variant)
{
    static const TCHAR* const Digits[] = {
        TEXT("suit_bib0"), TEXT("suit_bib1"), TEXT("suit_bib2"), TEXT("suit_bib3"), TEXT("suit_bib4"),
        TEXT("suit_bib5"), TEXT("suit_bib6"), TEXT("suit_bib7"), TEXT("suit_bib8"), TEXT("suit_bib9")
    };
    const int32 Bib = 1 + (17 * (FMath::Max(Variant, 0) % 97) + 6) % 97;
    for (int32 I = 0; I < 2; ++I)
    {
        const double Side = I == 0 ? 1. : -1.;
        const TCHAR* Digit = Digits[I == 0 ? Bib / 10 : Bib % 10];
        const FTransform Chest(FVector(.1863, .023 * Side, .403));
        const FTransform Pack(FRotator(0., 180., 0.), FVector(-.2765, -.026 * Side, .407),
                              FVector(1., 1.13, 1.17));
        Emit(Digit, Chest * Torso);
        Emit(Digit, Pack * Torso);
    }
}
} // namespace Riding

template<typename FEmit>
inline void Rider(const Tide::DartPoses::FState& Bike, const FRider& Pilot, FEmit&& Emit)
{
    using namespace Detail;
    if (!Bike.Cockpit && Pilot.Distance > 105.)
    {
        static const TCHAR* const Distant[] = {
            TEXT("suit_far_rider0"), TEXT("suit_far_rider1"),
            TEXT("suit_far_rider2"), TEXT("suit_far_rider3")
        };
        Emit(Distant[Pilot.Variant & 3], FTransform::Identity);
        return;
    }
    const bool bMid = !Bike.Cockpit && Pilot.Distance > 25.;
    const Riding::FSeated Body(Bike, Pilot);
    auto Piece = [&](int32 Id, const FTransform& Pose)
    {
        Emit(RunnerPart(Id, bMid, Pilot.Variant), Pose);
    };
    if (!Bike.Cockpit)
    {
        const FVector Neck = Body.Torso.TransformPosition(FVector(.012, 0., .595));
        const double Pitch = FMath::Clamp(Pilot.LookPitch, -47., 46.);
        const FRotator Gaze(.51 * Pitch - 4. - 4. * Body.Pace, .69 * Body.Look + 6. * Body.Turn,
                            2.2 * Body.Turn + .41 * Body.Wind);
        Piece(5, Body.Torso);
        Piece(9, FTransform(Gaze, Neck));
        if (!bMid) Riding::Vest(Emit, Body.Torso, Pilot.Variant);
    }
    else
    {
        const FRotator Facing(4., Body.Turn * 3., 0.);
        Emit(TEXT("suit_fp_belt"), FTransform(Facing, Body.Torso.GetTranslation()));
    }

    for (int32 I = 0; I < 2; ++I)
    {
        const bool bRight = I != 0;
        const double Side = bRight ? 1. : -1.;
        const FVector Hip = Body.Torso.GetTranslation() + FVector(0., .126 * Side, 0.);
        const FVector Peg = Tide::DartPoses::Peg(bRight).GetTranslation();
        const FRotator Boot(-5. + 2. * Body.Brake, Side * 6., 0.);
        const FVector Ankle = Peg - Boot.RotateVector(FVector(.045, 0., -.082));
        const FVector Pole(1., Side * .355, 0.);
        if (Bike.Cockpit)
        {
            Lower::Leg(Emit, FTransform::Identity, Hip, Ankle, Boot, Pole, bRight);
        }
        else
        {
            const FVector Knee = Joint(Hip, Ankle, Pole, .440, .414);
            Piece(2, Segment(Hip, Knee, .440));
            Piece(3, Segment(Knee, Ankle, .414));
            Piece(4, FTransform(Boot, Ankle));
        }

        const FVector Shoulder = Bike.Cockpit
            ? Tide::DartPoses::Eye() + FVector(-.077, .251 * Side, -.254)
            : Body.Torso.TransformPosition(FVector(.008, .213 * Side, .505));
        const FTransform Grip = Tide::DartPoses::Grip(bRight, Body.Turn);
        // Rotate around the handle itself. The wrist traces an arc as the
        // rider rolls on the throttle or braces under braking.
        const double Twist = bRight ? -16. * Body.Pace + 10. * Body.Brake : 3. * Body.Brake;
        const FRotator Curl(-9. + Twist + 1.8 * Body.Load, 0., -90. * Side);
        const FVector Socket(.080, -.061 * Side, 0.);
        const FTransform Hand = FTransform(Curl, -Curl.RotateVector(Socket)) * Grip;
        const FVector Wrist = Hand.GetTranslation();
        const FVector Bend(-.32, .94 * Side, -.59 + .23 * Body.Pace);
        const double Reach = Bike.Cockpit ? .346 : .292;
        // Blend towards extension before full lock. The elbow keeps a
        // small bend as the outside grip arcs away from the rider.
        const double Extension = ((Wrist - Shoulder).Size() + .015) / (.308 + Reach) - 1.;
        const double Stretch = FMath::Min(1.14, 1. + .5 * (Extension + FMath::Sqrt(Extension * Extension + .0004)));
        const FVector Elbow = Joint(Shoulder, Wrist, Bend, .308 * Stretch, Reach * Stretch);
        Piece(0, Segment(Shoulder, Elbow, .308));
        if (Bike.Cockpit)
        {
            FRotator Sleeve = (Wrist - Elbow).Rotation();
            Sleeve.Roll = -Side * 17.;
            const FVector Scale((Wrist - Elbow).Size() / .466, 1., 1.);
            Emit(bRight ? TEXT("suit_arm_r") : TEXT("suit_arm_l"), FTransform(Sleeve, Wrist, Scale));
            Emit(bRight ? TEXT("suit_drive_r") : TEXT("suit_drive_l"), Hand);
        }
        else
        {
            const TCHAR* Palm = bMid
                ? (bRight ? TEXT("suit_runner_palm_r_mid") : TEXT("suit_runner_palm_l_mid"))
                : (bRight ? TEXT("suit_runner_palm_r") : TEXT("suit_runner_palm_l"));
            Emit(bMid ? TEXT("suit_runner_wrist_mid") : TEXT("suit_runner_wrist"), Segment(Elbow, Wrist, .292));
            Emit(Palm, Hand);
        }
    }
}
} // namespace SuitPoses
