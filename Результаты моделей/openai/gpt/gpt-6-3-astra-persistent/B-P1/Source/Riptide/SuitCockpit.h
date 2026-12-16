#pragma once

#include "SuitLegs.h"
#include "InstrumentPoses.h"

// Driver-local poses, in the same metre frame as the moving instrument parts.
// SuitPoses::Cockpit(int32, double, Emit) remains available for older cabins.
namespace SuitPoses
{
template<typename FEmit>
inline void Cockpit(const Tide::InstrumentPoses::FState& State, FEmit&& Emit)
{
    const bool bSea = State.Kind == 1;
    const bool bAir = State.Kind == 2;
    const FVector Eye = Tide::InstrumentPoses::Eye(State.Kind);
    const double Turn = FMath::Clamp(State.Steer, -1., 1.);
    const double Thrust = FMath::Clamp(State.Thrust, -1., 1.);
    const double Travel = Detail::Ease(.0, bAir ? 65. : bSea ? 39. : 31., FMath::Abs(State.Speed));
    const double Climb = FMath::Clamp(State.Climb / (bAir ? 21. : 8.), -1., 1.);
    const double Roll = FMath::Clamp(State.Roll / (bAir ? 38. : 16.), -1., 1.);
    const double Corner = Travel * Turn - .43 * Roll;
    const double Brace = Detail::Sat(-Thrust * Travel);
    const double Press = Detail::Sat(-Climb) + .36 * Brace;
    const double Tilt = bAir ? -4. : bSea ? -8. : -6.;
    const FTransform Hips(FRotator(Tilt - 2. * Press, 3. * Turn, 1.8 * Corner),
                          Eye + FVector(-.105 + .008 * Brace, .009 * Corner, -.677 - .011 * Press));
    Emit(TEXT("suit_fp_belt"), Hips);
    for (int32 I = 0; I < 2; ++I)
    {
        const bool bRight = I != 0;
        const double Side = bRight ? 1. : -1.;
        const FTransform Foot = FTransform(FVector(-.047, 0., .082))
                              * Tide::InstrumentPoses::Pedal(bRight, State);
        const FVector Hip = Hips.TransformPosition(FVector(.0, .106 * Side, .002));
        const FVector Ankle = Foot.GetTranslation();
        // The inside knee tucks in to clear the low hand on a tight turn.
        const double Tuck = Detail::Ease(.048, .932, Side * Turn);
        const double BendY = (bAir ? .18 : bSea ? .14 - .399 * Tuck : .11 - .116 * Tuck);
        const FVector Bend(1., Side * BendY + .021 * Corner, .27);
        const FVector Knee = Detail::Joint(Hip, Ankle, Bend, .440, .414);
        Emit(Lower::Thigh(bRight), Detail::Segment(Hip, Knee, .440));
        Emit(TEXT("suit_fp_shin"), Detail::Segment(Knee, Ankle, .414));
        Emit(Lower::Boot(bRight), Foot);

        const FVector Palm(-.080, (bAir ? .082 : .061) * Side, 0.);
        const auto Grip = Tide::InstrumentPoses::Grip(bRight, State);
        const FTransform Hand = FTransform(Palm) * Grip;
        const FVector Wrist = Hand.GetTranslation();
        const double Low = Detail::Ease(-.44, -.649, Wrist.Z - Eye.Z);
        const double Reach = bAir ? .015 * (bRight ? -Climb : Thrust) : .014 * Side * Turn;
        const FVector Shoulder = Eye + FVector(
            (bAir ? -.196 : bSea ? -.154 : -.176) + .026 * Low + .008 * Brace + Reach,
            (bAir ? .217 : .204) * Side + .014 * Corner,
            -.298 - .043 * Low - .014 * Press - .013 * Side * Corner);
        const double Extra = ((Wrist - Shoulder).Size() + .015) / .666 - 1.;
        const double Scale = FMath::Min(1.14, 1. + .5 * (Extra + FMath::Sqrt(Extra * Extra + .0004)));
        const FVector Pole(-.18 - .14 * Brace, Side * (bAir ? .51 : .73 + .33 * Low + (bSea ? 1.53 : .22) * Tuck), -1. + .11 * Low);
        const FVector Elbow = Detail::Joint(Shoulder, Wrist, Pole, .308 * Scale, .358 * Scale);
        const FTransform Upper = Detail::Segment(Shoulder, Elbow, .308);
        const FTransform Cuff(FRotator::ZeroRotator, FVector::ZeroVector, FVector(.92, .92, 1.));
        Emit(Detail::RunnerPart(0, false, 0), Cuff * Upper);
        FRotator Sleeve = (Wrist - Elbow).Rotation();
        Sleeve.Roll = -(bAir ? 11. : bSea ? 17. : 13.) * Side - (bAir ? -2. : bSea ? 18. : 9.) * Turn;
        Emit(bRight ? TEXT("suit_arm_r") : TEXT("suit_arm_l"),
             FTransform(Sleeve, Wrist, FVector((Wrist - Elbow).Size() / .451, .925, .925)));
        const TCHAR* Glove = bAir
            ? (bRight ? TEXT("suit_stick_r") : TEXT("suit_stick_l"))
            : (bRight ? TEXT("suit_drive_r") : TEXT("suit_drive_l"));
        Emit(Glove, Hand);
    }
}
} // namespace SuitPoses
