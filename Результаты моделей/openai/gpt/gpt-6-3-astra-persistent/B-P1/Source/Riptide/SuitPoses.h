#pragma once

#include "CoreMinimal.h"

// Mesh transforms are in meters. Compose with the view (first person)
// or a yaw-only transform at the feet (competitors) before converting to cm.
namespace SuitPoses
{
struct FView
{
    int32 Gear = -1;
    float Time = 0.f;
    float Movement = 0.f;
    float Run = 0.f;
    float Aim = 0.f;
    float Kick = 0.f;
    float Recharge = 0.f;
    float Swap = 0.f;
    float Air = 0.f;
    float SwayYaw = 0.f;
    float SwayPitch = 0.f;
    float Fov = 95.f;
    float Aspect = 16.f / 9.f;
    float Canopy = 0.f;
    float Charge = 1.f;
    float Stride = -1.f;
    float Aid = 0.f;
    float Wet = 0.f;
    float Landing = 0.f;
    float Pulse = 0.f;
    int32 Level = 0;
    float RechargeTarget = 1.f; // fraction after transferring the available cells
    float Interact = 0.f;       // complete E gesture, 0 to 1 in .54 seconds
    float ReachYaw = 0.f;       // target angles in camera space, degrees
    float ReachPitch = 0.f;
    float ReachDistance = 0.f;  // optional distance in metres
    float Slide = 0.f;          // seconds left in the .78 second slide
    float Inspect = 0.f;        // complete inspection, 0 to 1 in 2.45 seconds
    float InspectWeight = 1.f;  // fade quickly if another action interrupts
    float Climb = 0.f;          // ladder traversal fraction
    float ViewPitch = 0.f;      // camera pitch in degrees
    float LadderYaw = 0.f;      // signed yaw from the camera to the ladder
    float LadderTop = -100.f;   // deck height relative to the eye in metres
    float LadderForward = .562f;
    float LadderSide = 0.f;
    float ReturnAge = -1.f;     // seconds since LOOP caught a returning disc
    int32 Reserve = -1;        // spare energy. Negative hides this register.
    float ShotAge = -1.f;      // seconds since the last discharge
    float Health = 1.f;        // fractions for the wrist computer
    float Shield = 1.f;
};

struct FRunner
{
    int32 Gear = -1;
    int32 Variant = 0;
    float Time = 0.f;
    float Stride = 0.f;
    float Movement = 0.f;
    float AimPitch = 0.f;
    float Kick = 0.f;
    float Air = 0.f;
    float Crouch = 0.f;
    float Distance = 0.f;
    float Canopy = 0.f;
    float Eliminated = 0.f;
    float TravelYaw = 0.f;
    float Seat = 0.f;
    float Wet = 0.f;
    float Recharge = 0.f;
    float Cabin = 0.f;         // 1 for the active flight crew
    float RampSide = 0.f;      // sign of the ramp in the seated pilot's right axis
    float ExitAge = -1.f;      // seconds since leaving the boarding position
    float Slide = 0.f;         // seconds remaining in a .78 second slide
    float Flinch = -1.f;       // seconds since the last impact
    float Land = -1.f;         // seconds since ground contact
    float LandForce = 1.f;     // impact weight, 0 to 1
    float AirTime = 0.f;       // ordinary ground jump, independent of freefall
    float Speed = -1.f;        // m/s in the horizontal plane, negative keeps the legacy stride
    float Rise = 0.f;          // vertical velocity in m/s
    float Ready = 1.f;         // blend between carrying equipment and looking along it
};

inline const TCHAR* GearMesh(int32 Gear)
{
    switch (Gear)
    {
        case 1: return TEXT("suit_breaker_world");
        case 2: return TEXT("suit_prism_world");
        case 3: return TEXT("suit_vortex_world");
        case 4: return TEXT("suit_loop_world");
        default: return TEXT("suit_surge_world");
    }
}

inline const TCHAR* TrimMesh(int32 Level)
{
    return Level > 1 ? TEXT("suit_solar") : Level == 1 ? TEXT("suit_ion") : nullptr;
}

namespace Detail
{
inline double Sat(double Value)
{
    return FMath::Clamp(Value, 0., 1.);
}

inline double Ease(double A, double B, double Value)
{
    const double P = Sat((Value - A) / (B - A));
    return P * P * (3. - 2. * P);
}

inline double Mix(double A, double B, double Blend)
{
    return A + (B - A) * Blend;
}

inline const TCHAR* Instrument(int32 Gear, int32 Section)
{
    static const TCHAR* const Models[][3] = {
        {TEXT("suit_surge"), TEXT("suit_surge_core"), TEXT("suit_surge_cell")},
        {TEXT("suit_breaker"), TEXT("suit_breaker_core"), TEXT("suit_breaker_cell")},
        {TEXT("suit_prism"), TEXT("suit_prism_core"), TEXT("suit_prism_cell")},
        {TEXT("suit_vortex"), TEXT("suit_vortex_core"), TEXT("suit_vortex_cell")},
        {TEXT("suit_loop"), TEXT("suit_loop_seed"), TEXT("suit_loop_digit9")}
    };
    return Models[FMath::Clamp(Gear, 0, 4)][Section];
}

inline FVector Outlet(int32 Gear)
{
    constexpr double Distances[] = {.528, .426, .698, .520, .143};
    return FVector(Distances[FMath::Clamp(Gear, 0, 4)], 0., 0.);
}

// Framing uses the unzoomed field of view. Aiming remains exactly on axis.
struct FFraming
{
    double Width;
    double Height;
    double SwayY;
    double SwayZ;
    double Phase;

    explicit FFraming(const FView& View)
    {
        const double Base = View.Fov + (View.Gear == 2 ? 53. : 27.) * Sat(View.Aim);
        Width = FMath::Clamp(FMath::Tan(FMath::Clamp(Base, 65., 119.) * .00872664625997165) / 1.0913085, .82, 1.28);
        Height = FMath::Clamp(Width * (16. / 9.) / FMath::Clamp(double(View.Aspect), 1.2, 2.7), .74, 1.25);
        SwayY = FMath::Clamp(double(View.SwayYaw), -7., 7.);
        SwayZ = FMath::Clamp(double(View.SwayPitch), -7., 7.);
        Phase = View.Stride < 0.f ? View.Time * 10.1 : View.Stride;
    }
};

inline FTransform FloatingHand(const FView& View, const FFraming& Frame, bool bLeft)
{
    const double Side = bLeft ? 1. : -1.;
    const double T = View.Time;
    const double Gust = (1. - .43 * Sat(View.Canopy)) * (FMath::Sin(T * 4.7 + Side * 1.04) + .42 * FMath::Sin(T * 9.6 + Side));
    const double Flutter = FMath::Sin(T * 14.7 - Side * .56);
    const double Pull = Ease(.04, .94, View.Canopy);
    const double Scoop = FMath::Sin(Pull * 3.14159265358979);
    const double SideShift = .002 * Frame.SwayY;
    const FVector Position(
        Mix(.294, .264, Pull) + .018 * Gust,
        -Side * ((Mix(.322, .334, Pull) + .009 * Flutter + .044 * Scoop) * Frame.Width) + SideShift,
        (Mix(-.119, -.027, Pull) + .016 * Gust - .14 * Scoop) * Frame.Height + .002 * Frame.SwayZ);
    const FRotator Rotation(
        Mix(9., 21., Pull) + 3.1 * Gust + .8 * Frame.SwayZ,
        Side * (Mix(21., -12., Pull) + 2.5 * Gust) + .3 * Frame.SwayY,
        Side * (Mix(37., 10., Pull) + 5. * Flutter + 9. * Scoop));
    return FTransform(Rotation, Position);
}

inline FTransform EmptyHand(const FView& View, const FFraming& Frame, bool bLeft)
{
    const double Side = bLeft ? 1. : -1.;
    const double Pace = Sat(View.Movement);
    const double Drive = .42 * Pace + .58 * Sat(View.Run);
    const double Step = FMath::Sin(Frame.Phase) * Side;
    const double Lift = FMath::Cos(Frame.Phase) * Side;
    const double Rest = FMath::Sin(View.Time * 2.43 + Side * .55);
    const double Height = -.241 + .023 * Drive + .043 * Drive * Step + .013 * Drive * Lift;
    return FTransform(
        FRotator(19. + 10. * Drive * Lift + Frame.SwayZ,
                 Side * (24. + 6. * Drive * Step) + .6 * Frame.SwayY,
                 Side * (93. + 14. * Drive * Step)),
        FVector(.273 + .071 * Drive * Step,
                -Side * (.245 - .038 * Drive * Step) * Frame.Width,
                (Height + .006 * Rest - .22 * Sat(View.Swap) - .056 * Sat(View.Landing)) * Frame.Height));
}

inline FTransform SwimHand(const FView& View, const FFraming& Frame, bool bLeft)
{
    const double Side = bLeft ? 1. : -1.;
    const double Pace = Sat(View.Movement);
    const double Cycle = (View.Stride >= 0.f ? Frame.Phase * .48 : 0.) + View.Time * (2.18 + .78 * Pace);
    const double Reach = .5 + .5 * Side * FMath::Cos(Cycle);
    const double Sweep = Side * FMath::Sin(Cycle);
    const double Bob = FMath::Sin(View.Time * 2.64 + Side * 1.57);
    const double Extend = (.56 * Pace + .44) * Reach;
    return FTransform(
        FRotator(14. - 19. * Extend - 8. * Sweep + 4. * Bob,
                 Side * (33. - 10. * Extend + 23. * Sweep) + Frame.SwayY,
                 Side * (31. + 24. * Extend - 31. * Sweep)),
        FVector(.199 + .149 * Extend + .017 * Bob,
                -Side * (.338 - .073 * Extend - .055 * Sweep) * Frame.Width,
                (-.175 + .057 * Extend + .031 * Sweep + .016 * Bob - .28 * Sat(View.Swap)) * Frame.Height));
}

template<typename FEmit>
inline void Forearm(FEmit& Emit, bool bLeft, const FTransform& Sleeve, const FView& View)
{
    Emit(bLeft ? TEXT("suit_arm_l") : TEXT("suit_arm_r"), Sleeve);
    if (!bLeft) return;
    // The upper row on the dive computer is shield, the lower row health.
    // These are also their exact positions during a vehicle dismount,
    // a ladder stroke and a reaching action. Patch mode owns this screen.
    const FRotator Screen(-8.86431, 1.42986, -9.20111);
    const double Guard = Sat(View.Shield);
    const double Health = Sat(View.Health);
    if (Guard > .004)
    {
        const FTransform Bar(Screen, FVector(-.06345817, -.01621043, .05501449), FVector(1., Guard, 1.));
        Emit(TEXT("suit_watch_shield"), Bar * Sleeve);
    }
    if (Health > .004)
    {
        const FTransform Bar(Screen, FVector(-.07853122, -.01658667, .05736598), FVector(1., Health, 1.));
        Emit(Health <= .25 ? TEXT("suit_watch_low") : TEXT("suit_watch_hp"), Bar * Sleeve);
    }
}

template<typename FEmit>
inline void Limb(FEmit& Emit, const FTransform& Wrist, bool bLeft, const TCHAR* Name, double Twist,
                 double Reach = 0., const FView& Vitals = FView{})
{
    Emit(Name, Wrist);
    const FVector Anchor(.045 - .17 * Reach, bLeft ? -.321 + .128 * Reach : .321, -.414 + .103 * Reach);
    FRotator Direction = (Wrist.GetTranslation() - Anchor).Rotation();
    Direction.Roll = Twist;
    Forearm(Emit, bLeft, FTransform(Direction, Wrist.GetTranslation()), Vitals);
}

template<typename FEmit>
inline void ApplyPatch(const FView& View, const FFraming& Frame, FEmit& Emit)
{
    const double T = View.Aid;
    const double Raise = Ease(.13, .293, T) - Ease(.721, .87, T);
    const double Tap = Ease(.205, .345, T) - Ease(.397, .605, T);
    const double Click = Ease(.317, .345, T) - Ease(.366, .425, T);
    const double Settle = Ease(.198, .273, T) - Ease(.316, .393, T);
    const double Walk = Sat(View.Movement);
    const double H = (.006 * FMath::Sin(2.6 * View.Time) + .008 * Walk * FMath::Cos(Frame.Phase)) * Raise;
    const FVector Position(.312 + .056 * (1. - Raise) + .006 * Click, -.013 - .041 * (1. - Raise),
                           (-.055 - .397 * (1. - Raise) + H) * Frame.Height - .005 * Click);
    const FTransform Sleeve(FRotator(30. + 7. * Raise + 2.2 * Settle - 2.8 * Click,
                                      46. + 6. * Raise - 2.1 * Settle, 18. + 29. * Raise + 5.3 * Settle), Position);
    Emit(TEXT("suit_arm_l"), Sleeve);
    Emit(TEXT("suit_idle_l"), FTransform(FRotator(30. + 7. * Raise, 53., 109. + 25. * Raise), Position));

    // The projected panel stays aligned with the casing on the dive computer.
    const FTransform Panel = FTransform(FRotator(-8.86431, 1.42986, -9.20111), FVector(-.07089, -.00811, .05818)) * Sleeve;
    Emit(TEXT("suit_aid"), Panel);
    const double Fill = Ease(.351, .716, T);
    const double Check = (Ease(.34,.394,T) - Ease(.407,.514,T))
                       + .86 * (Ease(.56,.618,T) - Ease(.643,.718,T));
    if (Check > .024)
    {
        const double Radius = .624 + .376 * Check;
        const FTransform Beat(FRotator::ZeroRotator, FVector(.0038, .0, .00117), FVector(Radius, Radius, 1.));
        Emit(TEXT("suit_confirmation"), Beat * Panel);
    }
    if (Fill > .004)
    {
        const FTransform Bar(FRotator::ZeroRotator, FVector(-.0121, -.017, .001), FVector(1., Fill, 1.));
        Emit(TEXT("suit_aidbar"), Bar * Panel);
    }
    // Move the index fingertip to the switch and withdraw along a curved path.
    const FRotator Point(12. + 3. * Tap, -51. + 5. * Tap, -21. - 5. * Tap);
    const FVector Contact = Panel.TransformPosition(FVector(.003, .005, .006 - .004 * Click));
    const double Lift = FMath::Sin(3.14159265358979 * Tap);
    const FVector Offset(.042 * (1. - Tap) - .046 * Lift,
                         .205 * (1. - Tap) * Frame.Width, -.176 * (1. - Tap) + .045 * Lift);
    const FVector Wrist = Contact + Offset - Point.RotateVector(FVector(.172, -.031, .047));
    Limb(Emit, FTransform(Point, Wrist), false, TEXT("suit_tap_r"), -23.);
}

template<typename FEmit>
inline void PulseHand(const FView& View, const FFraming& Frame, FEmit& Emit, const FTransform* Origin = nullptr)
{
    const double T = Sat(View.Pulse);
    const double Extend = Ease(.04, .62, T);
    const double Surge = Ease(.58, .98, T);
    const double Arc = FMath::Sin(3.14159265358979 * Extend);
    const FVector Position(.307 + .107 * Extend + .04 * Surge,
                           (-.24 + .128 * Extend + .04 * Surge - .043 * Arc) * Frame.Width,
                           (-.377 + .238 * Extend + .017 * Surge + .059 * Arc) * Frame.Height);
    const FTransform Palm(FRotator(36. + 28. * Extend + 9. * Surge, 33. - 17. * Extend,
                                    -17. + 16. * Extend - 17. * Surge), Position);
    // The command is immediate. The arm leaves its previous support,
    // fans left of the field and rolls into extension over the first .11 s.
    const double Raise = Ease(1., .759, T);
    const double Fan = FMath::Sin(3.14159265358979 * Raise);
    FTransform Hand = Palm;
    if (Raise < 1.)
    {
        const FTransform Rest = Origin ? *Origin : EmptyHand(View, Frame, true);
        Hand.Blend(Rest, Palm, Raise);
        Hand = Hand * FTransform(FVector(-.034, -.119 * Frame.Width, -.037) * Fan);
    }
    const TCHAR* Glove = Raise < .28 ? (Origin ? TEXT("suit_grip_l") : TEXT("suit_idle_l")) : TEXT("suit_fall_l");
    Limb(Emit, Hand, true, Glove, 11. * Raise + 14. * Fan, .0, View);
    if (Raise < .31) return;
    const FTransform Badge = FTransform(FRotator(-9., 0., 0.), FVector(.034, 0., .035)) * Hand;
    const double V = (.63 + .37 * Extend + .11 * Surge) * Ease(.25,.91,Raise);
    const FTransform ArcLight(FRotator(0., -295. * T, 0.), FVector(0., 0., .014 * Surge), FVector(V));
    Emit(TEXT("suit_pulse"), ArcLight * Badge);
}

// Time-domain motion is evaluated once per device. The pulse happens
// immediately. The body, suspended field and hand each follow it with
// a different amount of travel and a small, timed counter-movement.
struct FResponse
{
    double Lift = 0.;
    double Twist = 0.;
    double Stroke = 0.;
    double Drift = 0.;
    double Ready = 1.;
    double Ring = 0.;
    double Draw = 0.;
    double Grip = 0.;

    static double Beat(double T, double Start, double Peak, double End)
    {
        return Ease(Start, Peak, T) - Ease(Peak, End, T);
    }

    FResponse(const FView& View, int32 Gear)
    {
        const double T = View.ShotAge;
        const double Kick = Sat(View.Kick);
        const double Load = View.Recharge;
        const double Switch = Sat(View.Swap);
        if (Switch > 0.)
        {
            // Light handling noise at .072 s, seat at .156 and firm grip
            // at .227 for the .37 s equip cue. Keep every socket together.
            const double U = .37 * (1. - Switch);
            Draw = Beat(U,.015,.072,.155) - .56 * Beat(U,.155,.227,.322);
            Grip = Beat(U,.114,.156,.195) + .4 * Beat(U,.196,.227,.279);
        }
        constexpr double Period[] = {.088, .53, .81, .87, .385};
        const double Interval = Period[Gear] * (View.Level >= 2 ? .94 : 1.);
        const bool Timed = T >= 0. && T < Interval;
        if (Timed)
        {
            Ready = Sat(T / Interval);
            const double Gate = (1. - Ease(.013, .133, Load)) * (1. - Ease(.04, .71, Switch));
            const double Strike = .63 + .37 * Ease(.0, Gear == 0 ? .010 : .021, T);
            if (Gear == 0)
            {
                const double Snap = Beat(T,.021,.036,.058);
                const double Flex = Beat(T,.043,.058,.081);
                const double Side = int32(View.Charge * 30. + .5) % 2 ? 1. : -1.;
                Lift = Strike * (1. - Ease(.011,.051,T)) - .117 * Flex;
                Twist = Side * (.68 * Lift + .47 * Snap - .34 * Flex);
                Stroke = 1. - Ease(.022,.055,T) + .127 * Flex;
                Drift = Side * (.81 * Snap - .37 * Flex);
                Ring = 22. * Snap - 9. * Flex;
            }
            else if (Gear == 1)
            {
                const double Rebound = Beat(T,.028,.067,.111);
                const double Shut = Beat(T,.211,.249,.319);
                const double Flex = Beat(T,.097,.171,.259);
                Lift = Strike * (1. - Ease(.026,.154,T)) + .154 * Rebound - .213 * Flex + .146 * Shut;
                Twist = .71 * Lift + .54 * Rebound - .77 * Flex + .44 * Shut;
                Stroke = .37 + .63 * Ease(.0,.049,T) - Ease(.079,.247,T) + .221 * Shut;
                Drift = .62 * Rebound - 1.02 * Flex + .29 * Shut;
                Ring = 49. * Rebound - 24. * Flex + 13. * Shut;
            }
            else if (Gear == 2)
            {
                const double Echo = Beat(T,.055,.093,.149);
                const double Chime = Beat(T,.119,.164,.241);
                const double Drawback = Beat(T,.136,.223,.348);
                Lift = Strike * (1. - Ease(.023,.132,T)) + .091 * Echo + .064 * Chime - .112 * Drawback;
                Twist = -.62 * Lift + .77 * Echo - .49 * Chime + .26 * Drawback;
                Stroke = .29 + .71 * Ease(.0,.068,T) - Ease(.092,.405,T);
                Drift = -.56 * Echo + .4 * Chime;
                Ring = 14. * Echo - 8. * Chime;
            }
            else if (Gear == 3)
            {
                const double Pull = Beat(T,.055,.11,.203);
                const double Drawback = Beat(T,.138,.26,.401);
                const double Shut = Beat(T,.319,.38,.541);
                Lift = Strike * (1. - Ease(.033,.21,T)) - .137 * Pull - .236 * Drawback + .112 * Shut;
                Twist = -.59 * Lift - .83 * Pull + .64 * Drawback - .31 * Shut;
                Stroke = .34 + .66 * Ease(.0,.11,T) - Ease(.128,.381,T) + .183 * Shut;
                Drift = -.66 * Pull + .62 * Drawback - .21 * Shut;
                Ring = 120. * Ease(.0,.521,T) + Gate * (32. * Pull - 18. * Drawback + 11. * Shut);
            }
            else
            {
                const double Spin = Beat(T,.036,.12,.197);
                const double Flex = Beat(T,.116,.193,.292);
                Lift = Strike * (1. - Ease(.026,.134,T)) - .21 * Flex + .041 * Spin;
                Twist = .84 * Lift + .51 * Spin - .39 * Flex;
                Stroke = Sat(1. - Ease(.026,.167,T) + .13 * Spin);
                Drift = .67 * Spin - .28 * Flex;
                Ring = 360. * (1. - Ease(.0,.343,T)) + Gate * 15. * Spin;
            }
            Lift *= Gate;
            Twist *= Gate;
            Drift *= Gate;
            Stroke = Sat(Stroke * Gate);
            // Ease the phase deviation without unwinding a completed turn.
            if (Gear < 3) Ring *= Gate;
        }
        else if (Kick > .002 && (T < 0. || Kick > .41))
        {
            // Legacy callers may supply a single exponentially decaying kick.
            Lift = Kick - .19 * Beat(Kick, .029,.104,.29);
            Twist = Lift;
            Stroke = Ease(Gear == 0 ? .24 : .095,.90,Kick);
            Ready = 1. - Stroke;
            Ring = Gear == 4 ? 360. * Ease(.228,1., FMath::Sqrt(FMath::Sqrt(Kick))) : 26. * Stroke;
        }
    }

    template<typename FEmit>
    void Field(const FView& View, int32 Gear, const FTransform& Root,
               double Preview, double Fill, FEmit& Emit) const
    {
        if (Gear == 2) return;
        const double R = View.Recharge;
        const double Charge = Ease(.074,.312,R) - Ease(.603,.774,R);
        const double Snap = Beat(R,.635,.671,.727);
        const double Flex = Sat(Stroke + .73 * Charge + .13 * Snap + .81 * Preview + .39 * Grip);
        if (Gear == 0)
        {
            Emit(TEXT("suit_surge_runner"), FTransform(FVector(-.0127, .0, .0898 + .0104 * Flex)) * Root);
        }
        else if (Gear == 1)
        {
            const double Angle = 24.8 * Flex;
            for (int32 I = 0; I < 2; ++I)
            {
                const double Side = I ? 1. : -1.;
                const FTransform Wing(FRotator(.0,.0,Side * Angle),FVector(-.0122,.0523 * Side,.0785));
                Emit(I ? TEXT("suit_breaker_wing_r") : TEXT("suit_breaker_wing_l"), Wing * Root);
            }
        }
        else
        {
            const double Angle = Ring + 5.2 * FMath::Sin(View.Time * .83) + 91. * Preview
                               + 360. * Ease(.12,.728,R) + 8.1 * Snap + 13. * Grip;
            Emit(TEXT("suit_vortex_tide"),FTransform(FRotator(.0,.0,Angle),FVector(-.011,0.,.117)) * Root);
        }
        if (Fill > .004)
        {
            const double Progress = Ready * (1. - Ease(.0,.093,R)) + Ease(.445,.944,R);
            const double Amount = .054 + .946 * Progress;
            const FTransform Meter(FRotator::ZeroRotator, FVector(-.01996,-.0168,Gear == 3 ? .075 : .067),
                                   FVector(1.,Amount,1.));
            Emit(TEXT("suit_indicator"), Meter * Root);
        }
    }
};

inline FTransform HeldPose(const FView& View, const FFraming& Frame, int32 Gear, const FResponse& Motion)
{
    constexpr double AxisHeight[] = {.095, .094, .110, .117};
    constexpr double Impulse[] = {1., 1.32, .91, 1.47};
    constexpr double RestDrop[] = {.112, .116, .120, .121};
    const double T = View.Time;
    const double Aim = Sat(View.Aim);
    const double Hip = 1. - Aim;
    const double Lower = Ease(0., 1., View.Swap);
    const double Scan = Ease(.012, .218, View.Recharge) - Ease(.73, .975, View.Recharge);
    const double Lock = Ease(.617, .669, View.Recharge) - Ease(.674, .726, View.Recharge)
                      + .79 * (Ease(.739, .772, View.Recharge) - Ease(.778, .843, View.Recharge));
    const double Power = Impulse[Gear] * Motion.Lift;
    const double Rotate = Impulse[Gear] * Motion.Twist;
    const double Twist = Motion.Drift;
    const double Raise = Motion.Draw;
    const double Touch = Motion.Grip;
    const double Run = Sat(View.Run) * Hip * (1. - Scan);
    const double Walk = Sat(View.Movement) * Hip;
    const double Stride = FMath::Sin(Frame.Phase);
    const double Bounce = FMath::Cos(2. * Frame.Phase - .24);
    const double Slow = FMath::Sin(T * 1.86);
    const double Drift = .8 * Slow + .25 * FMath::Sin(T * 2.81);
    const double Wet = Sat(View.Wet) * Hip;
    const double Pulse = Ease(.04, .69, View.Pulse) * Ease(1., .797, View.Pulse);
    const double Landing = Sat(View.Landing) * (1. - .68 * Aim);
    // On wide monitors with the narrowest camera setting, VORTEX's
    // thicker shell otherwise crops the readout. Preserve sight alignment
    // by moving only along the sight line. PRISM has its own observer dial.
    const double VerticalSpan = FMath::Tan(FMath::Clamp(double(View.Fov), 26., 128.) * .00872664625997165)
                              / FMath::Clamp(double(View.Aspect), 1.2, 2.7);
    const double Narrow = .036 * Hip * Ease(.968, .778, Frame.Width);
    const double Clearance = Gear == 2 ? .0 : Aim * FMath::Clamp(
        (AxisHeight[Gear] - .038) / VerticalSpan - .205, .0, .179);
    const double BobX = Walk * (.008 + .008 * Run) * Stride;
    const double BobZ = Walk * (.005 + .009 * Run) * Bounce;
    const double Horizontal = .158 * Frame.Width + BobX + .002 * Frame.SwayY + .0027 * Drift;
    const double Vertical = -RestDrop[Gear] * Frame.Height + BobZ + .002 * Frame.SwayZ + .0036 * Slow;
    const FVector Position(
        .401 + Narrow + Clearance - .011 * Aim + .025 * Scan - (Power * (.025 - .013 * Aim)) - .052 * Lower - .009 * Lock + .017 * Raise - .012 * Touch,
        Horizontal * Hip - .042 * Run + .055 * Lower - .018 * Scan + .015 * Lock + .0024 * Power + .058 * Pulse
            + Hip * (.0053 * Twist - .033 * Raise + .006 * Touch),
        Mix(Vertical, -AxisHeight[Gear], Aim) - .041 * Run - .319 * Lower - .004 * Scan + .0045 * Power
            + Wet * (.019 + .008 * Slow) - .054 * Pulse - .057 * Landing + .009 * Touch + .012 * Raise);
    const double Pitch = Hip * (1. + .43 * Frame.SwayZ + .24 * Drift + .9 * Walk * Bounce)
        + (3.1 - 2.1 * Aim) * Power - 10. * Run - 20. * Lower + 6. * Scan + 2.2 * Lock - 8. * Landing
        + 2.9 * Touch - 1.6 * Raise;
    const double Yaw = Hip * (-5. + .49 * Frame.SwayY + 1.25 * Walk * Stride) - 17. * Run
        + 17. * Lower - 21. * Scan - .36 * Power + 2.2 * Lock + Hip * (1.53 * Twist - 4.12 * Raise);
    const double Roll = Hip * (-4. + .6 * Slow - .41 * Frame.SwayY + 1.8 * Walk * Stride)
        + 13. * Run + 28. * Lower + 41. * Scan + 5.5 * Lock + (2.47 - 1.42 * Aim) * Rotate + 9.17 * Raise - 3.64 * Touch
        + 6. * Wet * Drift + 11. * Pulse + 3. * Landing;
    return FTransform(FRotator(Pitch, Yaw, Roll), Position);
}

inline FTransform HeldPose(const FView& View, const FFraming& Frame, int32 Gear)
{
    return HeldPose(View, Frame, Gear, FResponse(View, Gear));
}

// Both registers attach to the same glass as the physical energy meter.
// The secondary register subtracts charge already shown in the induction
// animation. In gameplay the inventory only changes at the very last beat.
struct FReadout
{
    int32 Loaded;
    int32 Spare;

    FReadout(const FView& View, int32 Gear, double Fill)
    {
        constexpr int32 Capacity[] = {30, 8, 6, 4, 9};
        const int32 Size = Capacity[Gear];
        Loaded = int32(Sat(Fill) * Size + .5);
        const int32 Before = int32(Sat(View.Charge) * Size + .5);
        Spare = View.Reserve < 0 ? -1 : FMath::Clamp(View.Reserve - (Loaded - Before), 0, 999);
    }

    template<typename FEmit>
    static void Register(FEmit& Emit, const FTransform& Plane, int32 Value, const FVector& Origin, double Scale)
    {
        if (Value < 0) return;
        static const TCHAR* const Figures[] = {
            TEXT("suit_value0"), TEXT("suit_value1"), TEXT("suit_value2"), TEXT("suit_value3"),
            TEXT("suit_value4"), TEXT("suit_value5"), TEXT("suit_value6"), TEXT("suit_value7"),
            TEXT("suit_value8"), TEXT("suit_value9")
        };
        const int32 Digits = Value < 10 ? 1 : (Value < 100 ? 2 : 3);
        int32 Left = Value;
        for (int32 I = 0; I < Digits; ++I)
        {
            const double Offset = (.5 * (Digits - 1) - I) * .01374 * Scale;
            const FTransform Number(FRotator::ZeroRotator, Origin + FVector(0., Offset, 0.), FVector(Scale));
            Emit(Value == 0 ? TEXT("suit_value_low") : Figures[Left % 10], Number * Plane);
            Left /= 10;
        }
    }

    template<typename FEmit>
    void Energy(const FTransform& Root, int32 Gear, double Fill, FEmit& Emit) const
    {
        const FTransform LCD = FTransform(FRotator(-57.994617, .0, .0), FVector(-.149, 0., .049)) * Root;
        Register(Emit, LCD, Loaded, FVector(-.00473, -.00936, -.00102), 1.);
        Register(Emit, LCD, Spare, FVector(-.00473, .01431, -.00369), .42);
        if (Gear == 2)
        {
            // PRISM crops the main register when magnified.
            Register(Emit, Root, Loaded, FVector(-.08612, .04741, .09534), .445);
        }
        if (Loaded > 0)
        {
            const FTransform Gauge(FRotator::ZeroRotator, FVector(-.1654554, -.0216, .0443286),
                                   FVector(1., Fill, 1.));
            const TCHAR* Cell = Fill <= .201 || Loaded == 1 ? TEXT("suit_cell_low") : Instrument(Gear, 2);
            Emit(Cell, Gauge * Root);
        }
        else
        {
            Emit(TEXT("suit_cell_empty"), Root);
        }
    }

    template<typename FEmit>
    void Disc(const FTransform& Root, FEmit& Emit) const
    {
        const FRotator Screen = FVector(.872, .178, -.457).Rotation();
        const FTransform LCD = FTransform(Screen, FVector(-.140, -.098, -.090)) * Root;
        Register(Emit, LCD, Spare, FVector(-.00175, .01881, -.00349), .483);
    }
};

struct FChargePose
{
    double Reach, Turn, Travel, Energy, Contact, Target;
    FVector Center;
    FRotator Rotation;

    explicit FChargePose(const FView& View)
    {
        const double T = View.Recharge;
        // Match the detents, pickup, induction and lock beats in the cell cue.
        const double Open = Ease(.033, .097, T) - Ease(.709, .773, T);
        const double Catch = Ease(.141, .176, T) - Ease(.18, .202, T);
        const double Insert = Ease(.614, .668, T) - Ease(.671, .721, T);
        Reach = Ease(.007, .176, T) - Ease(.685, .935, T);
        Travel = Ease(.18, .322, T) - Ease(.556, .671, T);
        Turn = Ease(.265, .418, T) - Ease(.501, .619, T);
        Contact = Ease(.246, .312, T) - Ease(.56, .616, T);
        Energy = Ease(.279, .601, T);
        Target = FMath::Max(Sat(View.Charge), Sat(View.RechargeTarget));
        const double Flip = FMath::Sin(3.14159265358979 * Turn);
        const double Drop = Ease(.227, .335, T) - Ease(.546, .622, T);
        const double Drift = FMath::Sin(16. * T + .22) * Turn;
        Center = FVector(.023 + .018 * Turn - .005 * Flip - .013 * Drift,
                         -.054 - .038 * Open - .168 * Travel - .007 * Flip
                             + .004 * Catch + .006 * Insert - .004 * Sat(View.Kick),
                         -.006 - .112 * Drop - .078 * Turn - .011 * Flip + .011 * Drift);
        Rotation = FRotator(4. * Turn - 7. * Flip + 5. * Drift, 49. * Turn + 4. * Flip + 3. * Drift,
                            -77. * Turn - 12. * Flip - 13. * Drift);
    }

    FTransform Support(const FView& View) const
    {
        const double Returning = Ease(0., .15, View.Pulse) * Ease(.53, .24, View.Pulse);
        const double Loose = Ease(.0,.166,Reach) - Ease(.224,.551,Reach);
        const double Roll = Ease(.22,.824,Reach);
        const double Sweep = Ease(.15,.769,Reach);
        const double Drop = Ease(.093,.357,Reach) - Ease(.465,.785,Reach);
        const double Clear = Ease(.084,.344,Reach) - Ease(.706,1.,Reach);
        const double Release = Ease(.674, .753, View.Recharge) - Ease(.759, .842, View.Recharge);
        const FVector Rest(.139 - .101 * Returning, -.075 - .128 * Returning, -.09 - .205 * Returning);
        const FRotator Bend(34. * Roll - 14. * Turn, 0., 0.);
        const FVector Grip = Center - Rotation.RotateVector(Bend.RotateVector(FVector(.080, .067, 0.)));
        // Peel off the leading edge and turn below the device. The final
        // approach is coaxial with the pod, keeping the fingertips clear.
        const FVector Bow(.048 * Loose - .011 * Drop, -.077 * Clear - .022 * Release, -.108 * Drop);
        return FTransform(Bend, FVector::ZeroVector) * FTransform(
            FRotator(Rotation.Pitch + 8. * Drop, Rotation.Yaw + 12. * Drop + 11. * Returning,
                     Rotation.Roll - 17. * Drop), Rest + (Grip - Rest) * Sweep + Bow);
    }

    template<typename FEmit>
    void Cooling(const FView& View, int32 Gear, const FTransform& Root, FEmit& Emit,
                 const FResponse& Motion, double Preview) const
    {
        static const TCHAR* const Vent[] = {
            TEXT("suit_surge_vent"), TEXT("suit_breaker_vent"),
            TEXT("suit_prism_vent"), TEXT("suit_vortex_vent")
        };
        const double Kick = Motion.Stroke;
        const double Settle = Motion.Drift;
        const double VentOpen = Ease(.094, .273, View.Recharge) - Ease(.681, .774, View.Recharge);
        if (Gear == 2)
        {
            const double Roll = 48. * Ease(.03, .76, View.Aim) + 51. * Kick + Motion.Ring
                              + 125. * VentOpen + 62. * Preview + 15. * Motion.Grip;
            const FTransform PhaseRing(FRotator(0., 0., Roll), FVector(0., 0., .110));
            Emit(Vent[Gear], PhaseRing * Root);
            return;
        }
        constexpr double Pivots[] = {.179, .166, 0., .128};
        constexpr double Heights[] = {.055, .061, 0., .060};
        constexpr double TravelX[] = {.023, .034, 0., .028};
        constexpr double Arc[] = {2.35, 3.65, 0., 4.77};
        const double Displacement = FMath::Clamp(Kick - .12 * Settle + .81 * VentOpen + .48 * Preview
                                                  + .16 * Motion.Grip, -.131, 1.11);
        const FVector Rear(Pivots[Gear] - TravelX[Gear] * Displacement, 0.,
                           Heights[Gear] + .006 * Displacement);
        const FTransform Vane(FRotator(Arc[Gear] * Displacement, 0., 0.), Rear);
        Emit(Vent[Gear], Vane * Root);
    }

    template<typename FEmit>
    void Cooling(const FView& View, int32 Gear, const FTransform& Root, FEmit& Emit, double Preview = 0.) const
    {
        Cooling(View, Gear, Root, Emit, FResponse(View, Gear), Preview);
    }

    FTransform PodPose(const FView& View, const FResponse& Motion, double Preview, double Touch) const
    {
        const double Spin = (1. - Reach) * (29. * FMath::Sin(View.Time * .93) + 58. * Motion.Stroke + 41. * Motion.Drift)
                          + 56. * Preview + 33. * (Ease(.073, .16, View.Recharge) - Ease(.681, .778, View.Recharge));
        const FTransform Hand(Rotation, Center + FVector(.0,.0036 * Touch,.0));
        return FTransform(FRotator(0., -90., Spin), FVector::ZeroVector) * Hand;
    }

    template<typename FEmit>
    void Capsule(const FView& View, int32 Gear, const FTransform& Root, FEmit& Emit, double Preview = 0.) const
    {
        const FResponse Motion(View, Gear);
        Capsule(View, Gear, Root, Emit, Motion, Preview, PodPose(View, Motion, Preview, .0));
    }

    template<typename FEmit>
    void Capsule(const FView& View, int32 Gear, const FTransform& Root, FEmit& Emit,
                 const FResponse& Motion, double Preview, const FTransform& Pod) const
    {
        const double Kick = Motion.Stroke;
        Emit(Gear == 3 ? TEXT("suit_vortex_pod") : Instrument(Gear, 1), Pod * Root);
        if (Gear == 3)
        {
            const FTransform Dynamo(FRotator(0., 0., 73. * View.Time + 720. * Energy + 52. * Kick + 149. * Preview),
                                     FVector(.398 - .009 * Kick, 0., 0.));
            Emit(Instrument(Gear, 1), Dynamo * Root);
        }
        const double Fill = Energy * Target;
        if (Travel > .001 && Fill > .006)
        {
            const FTransform Lit(FRotator::ZeroRotator, FVector(-.016, 0., 0.), FVector(Fill, 1., 1.));
            Emit(TEXT("suit_capacity"), Lit * Pod * Root);
        }
        if (Contact > .12)
        {
            // The arc mesh spans 10 cm along X in its rest pose.
            const FVector Socket(.023, -.048, -.006);
            const FVector Tip = Pod.TransformPosition(FVector(-.083, 0., 0.));
            const FVector Direction = Tip - Socket;
            FRotator Roll = Direction.Rotation();
            Roll.Roll = 810. * View.Recharge + 95. * Energy;
            const double Width = Contact * (1. + .14 * FMath::Sin(View.Time * 64.));
            const FTransform Link(Roll, Socket, FVector(10. * Direction.Size(), Width, Width));
            Emit(TEXT("suit_flux"), Link * Root);
        }
    }
};

inline FTransform Between(const FTransform& A, const FTransform& B, double Weight)
{
    if (Weight <= 0.) return A;
    if (Weight >= 1.) return B;
    FTransform Result;
    Result.Blend(A, B, Weight);
    return Result;
}

// These overlays all return to the original hand and instrument sockets.
// Weight transfer starts with the wrist. The rest of the arm follows a
// separate arc and is never detached from the cuff.
struct FGesture
{
    double Reach = 0., Skid = 0., Inspect = 0.;

    explicit FGesture(const FView& View)
    {
        if (View.Interact <= 0.f && View.Slide <= 0.f && View.Inspect <= 0.f) return;
        if (View.Air > .5f || View.Canopy > .05f || View.Climb > 0.f || View.Aid > 0.f) return;
        const double Free = (1. - Ease(.0, .56, View.Aim)) * (1. - Ease(.0, .095, View.Pulse))
            * (1. - Ease(.0, .061, View.Recharge) + Ease(.94, 1., View.Recharge));
        const double T = Sat(View.Interact);
        Reach = Free * (Ease(.0, .231, T) - Ease(.751, 1., T));
        const double U = .78 - View.Slide;
        Skid = Free * (Ease(.0, .173, U) - Ease(.553, .78, U)) * (1. - Reach);
        const double Look = Sat(View.Inspect);
        Inspect = Free * Sat(View.InspectWeight) * (1. - Ease(.0, .36, View.Swap))
            * (Ease(.0, .213, Look) - Ease(.783, 1., Look)) * (1. - Reach) * (1. - Skid);
    }

    double Preview(const FView& View, int32 Gear) const
    {
        if (Inspect <= 0.) return 0.;
        const double T = View.Inspect;
        // A short diagnostic cycle is visible while the casing faces the
        // player. No energy is transferred and the gauge stays accurate.
        if (Gear == 1)
        {
            return Inspect * ((Ease(.249, .324, T) - Ease(.343, .431, T))
                         + .69 * (Ease(.411, .473, T) - Ease(.489, .573, T)));
        }
        constexpr double Start[] = {.276, .0, .312, .404};
        return Inspect * (Ease(Start[Gear], Start[Gear] + .173, T) - Ease(.619, .754, T));
    }

    FTransform Device(const FView& View, const FFraming& Frame, int32 Gear, FTransform Rest) const
    {
        if (Inspect > 0.)
        {
            // Present the shell first. Turn the illuminated flank toward the
            // eye, hesitate at the balance point, then let its weight settle.
            constexpr double Cant[] = {-64., -72., -56., -63.};
            constexpr double Lift[] = {7.1, 10.2, 4.77, 7.8};
            constexpr double Twist[] = {51., 61., 43., 50.};
            constexpr double Timing[] = {0., -.024, .027, .048};
            const double T = View.Inspect;
            const double V = T - Timing[Gear];
            const double Roll = Ease(.343, .587, V) - Ease(.684, .919, V);
            const double Catch = Ease(.117, .214, T) - Ease(.217, .323, T);
            const double Settle = Ease(.451, .589, V) - Ease(.589, .666, V);
            const double Pass = FMath::Sin(3.14159265358979 * Roll);
            const double Air = FMath::Sin(View.Time * 2.71);
            const double Unfold = FMath::Sin(3.14159265358979 * Inspect);
            const FRotator Rotation(Lift[Gear] + 4. * Roll - 3.8 * Pass + 1.7 * Catch - 1.26 * Settle + .46 * Air,
                                    Cant[Gear] + 18. * Roll - 4.1 * Catch + 6. * Pass + .3 * Frame.SwayY,
                                    -16. - 6. * Catch + (Twist[Gear] + 16.) * Roll + 4. * Settle);
            const double Width = FMath::Tan(FMath::Clamp(double(View.Fov), 67., 122.) * .00872664625997165);
            const double Height = Width / FMath::Clamp(double(View.Aspect), 1.2, 2.7);
            const double Extra = FMath::Clamp(.647 / Height - 1., 0., 1.);
            const double Side = Ease(1.11, .77, Width);
            const FVector Position(.444 + .023 * Roll - .024 * Unfold - .009 * Catch + .151 * Extra + .025 * Side,
                                   (.105 - .036 * Roll - .009 * Catch) * Frame.Width + .0013 * Frame.SwayY - .025 * Side,
                                   (-.068 - .004 * Roll - .024 * Pass + .004 * Air - .047 * Unfold) * Frame.Height
                                     + .047 * Extra);
            Rest = Between(Rest, FTransform(Rotation, Position), Inspect);
        }
        if (Reach > 0.)
        {
            const double Touch = Ease(.14, .405, View.Interact) - Ease(.441, .769, View.Interact);
            const FTransform Lower(FRotator(-14. - 6. * Touch, -2. + 5. * Touch, 24. + 7. * Touch),
                FVector(.376 - .017 * Touch, (.237 + .037 * Touch) * Frame.Width,
                        (-.198 - .041 * Touch) * Frame.Height));
            Rest = Between(Rest, Lower, Reach * (1. - Ease(.0, .52, View.Swap)));
        }
        if (Skid > 0.)
        {
            const double T = .78 - View.Slide;
            const double Drop = Ease(.0, .125, T) - Ease(.132, .282, T);
            const double Lean = Ease(.077, .353, T) - Ease(.487, .78, T);
            const double Rattle = (.64 * FMath::Sin(43.7 * T) + .36 * FMath::Sin(67.3 * T)) * (1. - T);
            const FTransform Tuck(FRotator(-3. + 7.3 * Lean - 5. * Drop + 1.13 * Rattle,
                                             -24. + 9. * Lean + .37 * Frame.SwayY,
                                             -27. - 8. * Drop + 6.3 * Lean + 1.43 * Rattle),
                FVector(.384 + .014 * Lean, (.209 + .011 * Lean) * Frame.Width,
                        (-.141 - .037 * Drop + .031 * Lean + .009 * Rattle) * Frame.Height));
            Rest = Between(Rest, Tuck, Skid * (1. - Ease(.0, .52, View.Swap)));
        }
        if (View.Kick > 0.f && Reach + Skid > 0.)
        {
            const double Power = Sat(View.Kick) * (Reach + Skid) * (1. - Ease(.0, .52, View.Swap));
            const FTransform Impulse(FRotator(2.94 * Power, -.37 * Power, 1.15 * Power),
                                     FVector(-.023 * Power, .002 * Power, .003 * Power));
            Rest = Impulse * Rest;
        }
        return Rest;
    }

    template<typename FEmit>
    void GuidedHand(FEmit& Emit, const FTransform& Wrist, bool bLeft, const TCHAR* Glove, double Twist,
                    const FView& View) const
    {
        const double Side = bLeft ? -1. : 1.;
        const double Weight = Sat(Reach + Skid + Inspect);
        const FVector P = Wrist.GetTranslation();
        const FVector Original(.045, Side * .321, -.414);
        const FVector Elbow(-.102, .31 * Side + .306 * P.Y, -.321 + .53 * P.Z);
        const FVector Arm = P - Original - (Elbow - Original) * Weight;
        FRotator Rotation = Arm.Rotation();
        Rotation.Roll = Twist;
        const double Extension = FMath::Clamp((Arm.Size() - .615) * 2.22, 0., .54);
        const FTransform Sleeve(Rotation, P, FVector(1. + Weight * Extension, 1., 1.));
        Emit(Glove, Wrist);
        Forearm(Emit, bLeft, Sleeve, View);
    }

    // The operator touches the coloured generator hub during a check.
    // The finger follows the mark on the rotating surface itself. Each
    // pressure cycle is shorter than its visible light/rotation response.
    double Check(const FView& View, int32 Gear) const
    {
        if (Inspect <= 0.) return 0.;
        const double T = View.Inspect;
        if (Gear == 1)
        {
            return Inspect * ((Ease(.238,.283,T) - Ease(.32,.377,T))
                             + (Ease(.388,.43,T) - Ease(.466,.526,T)));
        }
        constexpr double Start[] = {.294,0.,.331,.373};
        constexpr double End[] = {.45,0.,.484,.523};
        return Inspect * (Ease(Start[Gear], Start[Gear]+.05,T) - Ease(End[Gear],End[Gear]+.061,T));
    }

    template<typename FEmit>
    void TestHand(const FView& View, int32 Gear, const FTransform& Root,
                  const FTransform& Front, const FTransform& Pod, FEmit& Emit) const
    {
        const double T = View.Inspect;
        constexpr double Begin[] = {.126,.087,.151,.169};
        constexpr double End[] = {.478,.502,.522,.566};
        const double Lift = Inspect * (Ease(Begin[Gear], Begin[Gear] + .15, T) - Ease(End[Gear], End[Gear] + .192, T));
        const double Touch = Check(View, Gear);
        const double Arc = FMath::Sin(3.14159265358979 * Lift);
        const bool Rim = Gear == 0 || Gear == 2;
        const FVector Bead = Rim ? FVector(.0083, .021, 0.) : FVector(.0093, .0, .0);
        const FVector Contact = Pod.TransformPosition(Bead);
        const FRotator Pointing(22. - 4.7 * Touch, 118. - 5.3 * Touch, 14. + 13. * Touch);
        const FVector Tip(.172, .028, .0465);
        const FVector Point = Contact + FVector(.0,-.021 * (1.-Touch),.0);
        const FTransform Finger(Pointing, Point - Pointing.RotateVector(Tip));
        // Open the contact first, lift the fingers clear, then turn the
        // hand. Returning along the inverse path keeps the knuckles free.
        const double Open = Ease(.0,.176,Lift) - Ease(.331,.762,Lift);
        const double Lower = Ease(.09,.456,Lift) - Ease(.52,.96,Lift);
        const FVector Bow(.061 * Open, -.1 * Lower, -.074 * Lower);
        const FTransform Move = Between(Front, Finger * Root, Ease(.216,.948,Lift))
                              * FTransform(Root.TransformVector(Bow));
        const bool Probe = Lift > .234;
        const TCHAR* Glove = Probe ? TEXT("suit_probe_l") : TEXT("suit_grip_l");
        GuidedHand(Emit, Move, true, Glove, -8. * Lift + 11. * Arc + 18. * Touch, View);
        if (Probe)
        {
            // Uncurl the proximal and distal sections in succession.
            // At full extension the pad lands on its exact authored mark.
            const double Roll = 1. - Ease(.243, .788, Lift);
            const double Curl = 1. - Ease(.362, .934, Lift);
            const FVector Base(.084, .028, .032);
            const FVector Joint(.117, .024, .037);
            const FRotator Knuckle(-12.4 * Roll, 44.2 * Roll, .0);
            const FRotator Bend(-7.3 * Curl, 77. * Curl, .0);
            const FTransform FingerRoot = FTransform(Knuckle, Base - Knuckle.RotateVector(Base)) * Move;
            Emit(TEXT("suit_probe_index"), FingerRoot);
            Emit(TEXT("suit_probe_tip"), FTransform(Bend, Joint - Bend.RotateVector(Joint)) * FingerRoot);
        }
    }

    template<typename FEmit>
    void LeftHand(const FView& View, const FFraming& Frame, const FTransform& Grip,
                  const TCHAR* RestGlove, double Twist, FEmit& Emit) const
    {
        FTransform Wrist = Grip;
        double Turn = Twist;
        if (Skid > 0.)
        {
            // Skim the surface beside the forward boot. The initial heel
            // impact jars the palm before it rises for the recovery.
            const double T = .78 - View.Slide;
            const double Plant = Ease(.056, .182, T) - Ease(.317, .736, T);
            const double Grit = (.7 * FMath::Sin(51.2 * T) + .3 * FMath::Sin(81. * T)) * Plant;
            const double Down = Ease(-24., -74., View.ViewPitch);
            const FRotator Angle(-6. - 5. * Plant + 16. * Down + 2. * Grit,
                                  17. - 14. * Plant - 11. * Down, -26. + 17. * Plant + 6. * Grit);
            const FVector Position(.337 + .076 * Plant + .023 * Down,
                (-.227 - .032 * Plant - .014 * Grit) * Frame.Width,
                (-.153 - .055 * Plant + .012 * Grit + .079 * Down) * Frame.Height);
            const double Arc = FMath::Sin(3.14159265358979 * Skid);
            Wrist = Between(Wrist, FTransform(Angle, Position), Skid)
                  * FTransform(FVector(-.034, -.049, -.161) * Arc);
            Turn = Mix(Turn, 14. - 21. * Plant, Skid);
        }
        if (Reach > 0.)
        {
            const double T = View.Interact;
            const double Extend = Ease(.096, .406, T) - Ease(.472, .878, T);
            const double Catch = Ease(.291, .414, T) - Ease(.426, .528, T);
            const double Pull = Ease(.423, .637, T) - Ease(.639, .915, T);
            const double Distance = View.ReachDistance > 0.f ? Ease(.24, 2.27, View.ReachDistance) : .59;
            const double Yaw = FMath::Clamp(double(View.ReachYaw), -31., 12.);
            // The hand is still visible when activating an object at the
            // player's feet on a wide display.
            const double Pitch = FMath::Clamp(double(View.ReachPitch),
                                              -20.4 * Frame.Height, 16.8 * Frame.Height);
            const double ReachX = .603 + .101 * Distance + .017 * Catch;
            const double OffsetY = ReachX * FMath::Tan(FMath::DegreesToRadians(Yaw));
            const double OffsetZ = ReachX * FMath::Tan(FMath::DegreesToRadians(Pitch));
            const FRotator Aim(8. + .69 * Pitch - 6. * Catch + 5. * Pull,
                               14. + .48 * Yaw - 6. * Pull, 7. + 14. * Catch + 49. * Pull);
            const FVector Target(ReachX, OffsetY - .025, OffsetZ - .012);
            const FVector Contact = Target - Aim.RotateVector(FVector(.173, .037, -.031));
            const double Arc = FMath::Sin(3.14159265358979 * Extend);
            const FTransform Low(FRotator(24., 26., 28.),
                FVector(.336, -.179 * Frame.Width, -.239 * Frame.Height));
            const FTransform Hand = Between(Low, FTransform(Aim, Contact), Extend)
                * FTransform(FVector(.013 * Arc - .045 * Pull, -.081 * Arc - .043 * Pull,
                                     .074 * Arc - .018 * Pull));
            const double Bend = FMath::Sin(3.14159265358979 * Reach);
            Wrist = Between(Wrist, Hand, Reach) * FTransform(FVector(-.034, -.056, -.123) * Bend);
            Turn = Mix(Turn, 14. + 17. * Catch + 31. * Pull, Reach);
        }
        const TCHAR* Glove = Skid + Reach > .39 ? TEXT("suit_fall_l") : RestGlove;
        GuidedHand(Emit, Wrist, true, Glove, Turn, View);
    }

    FTransform FreeRight(const FView& View, const FFraming& Frame, FTransform Rest) const
    {
        if (Skid > 0.)
        {
            const double Down = Ease(-26., -73., View.ViewPitch);
            Rest = Between(Rest, FTransform(FRotator(23., -31., -73.),
                FVector(.245, .235 * Frame.Width, (-.157 - .061 * Down) * Frame.Height)), Skid);
        }
        if (Reach > 0.)
        {
            Rest = Between(Rest, FTransform(FRotator(21., -16., -73.),
                FVector(.239, .281 * Frame.Width, -.237 * Frame.Height)), Reach);
        }
        return Rest;
    }
};

// LOOP rides above the open palm. Its two crescent arms hinge outwards
// independently of the floating orbits and the small disc inside them.
struct FLoopPose
{
    FTransform Root, Outer, Inner, Disc;
    FTransform Gate[2];
    FVector Marker;
    double Inspect, Transfer, Visibility, Contact, Fill, Aperture;

    static double Window(double Time, double A, double B, double C, double D)
    {
        return Ease(A, B, Time) - Ease(C, D, Time);
    }

    explicit FLoopPose(const FView& View, const FFraming& Frame, const FGesture& Gesture)
    {
        const double Time = View.Time;
        const double T = View.Inspect;
        const double R = View.Recharge;
        Inspect = Gesture.Inspect;
        Transfer = Window(R, .018, .19, .698, .973);
        Contact = Window(R, .271, .359, .491, .577);
        const double Draw = Window(R, .126, .248, .569, .714);
        const double Catch = Window(R, .201, .373, .477, .623);
        const double Insert = Window(R, .604, .672, .688, .759);
        const double Return = View.ReturnAge;
        const double Home = Return < 0. ? 0. : Window(Return, .0, .098, .103, .24)
            * (1. - Transfer) * (1. - Inspect);
        const double Arrival = Return < 0. ? 0. : (1. - Ease(.0, .117, Return))
            * (1. - Transfer) * (1. - Inspect);
        const double Aim = Sat(View.Aim);
        const double Hip = 1. - Aim;
        const FResponse Motion(View, 4);
        const double Kick = Sat(View.Kick);
        const double Cast = Motion.Stroke;
        const double Power = Motion.Lift;
        const double Lower = Ease(.0, 1., View.Swap);
        const double Walk = Sat(View.Movement) * Hip;
        const double Run = Sat(View.Run) * Hip;
        const double Land = Sat(View.Landing) * (1. - .76 * Aim);
        const double Pulse = Ease(.0, .68, View.Pulse) * Ease(1., .797, View.Pulse);
        const double Drift = FMath::Sin(2.31 * Time);
        const double Sail = FMath::Cos(1.47 * Time);
        const double Step = FMath::Sin(Frame.Phase);
        const double Bob = FMath::Cos(2. * Frame.Phase - .18);
        const double Width = FMath::Tan(FMath::Clamp(double(View.Fov), 38., 122.) * .00872664625997165);
        const double HalfHeight = Width / FMath::Clamp(double(View.Aspect), 1.2, 2.7);
        const double Narrow = FMath::Clamp(.603 / HalfHeight - 1., 0., 1.);
        const double Focus = FMath::Clamp(.428 / HalfHeight - 1., 0., 1.43);
        const double Margin = Ease(1.088, .807, Width);

        const FVector Rise(
            Mix(.548 + .172 * Narrow + .046 * Margin + .011 * Walk * Step, .619 + .193 * Focus, Aim)
                - .049 * Lower - .039 * Power + .015 * Home,
            (.231 * Frame.Width + .013 * Margin + .012 * Step * Walk + .0034 * Drift + .0021 * Frame.SwayY
                - .024 * Run + .012 * Power + .053 * Pulse) * Hip + .149 * Lower,
            (-.056 * Frame.Height + .047 * Narrow + .0039 * Sail + .013 * Bob * Walk
                - .056 * Run + .0021 * Frame.SwayZ - .039 * Pulse + .018 * Sat(View.Wet)) * Hip
                - .433 * Lower - .042 * Land + .006 * Power - .01 * Home * Hip);
        const FRotator Face(
            (6. + .8 * Drift + .61 * Frame.SwayZ + 1.07 * Walk * Bob - 9. * Run) * Hip
                + 6.7 * Power - 3.2 * Home * Hip - 9. * Land - 27. * Lower,
            (-13. + 5. * Margin + .52 * Frame.SwayY + 1.7 * Walk * Step - 13. * Run - .7 * Sail) * Hip
                - 1.1 * Power + 15. * Lower,
            (-7. + .84 * Drift - .41 * Frame.SwayY + 2.9 * Walk * Step + 21. * Run) * Hip
                + 6.8 * Motion.Twist + 4.1 * Home + 23. * Lower + 8.6 * Motion.Draw - 4.3 * Motion.Grip);
        Root = FTransform(Face, Rise);
        if (Transfer > 0.)
        {
            const FTransform Service(FRotator(9. + 5. * Catch - 3. * Insert, -6. - 6. * Draw + 1.1 * Insert,
                                               -8. + 13. * Catch + 3.4 * Insert),
                FVector(.591 + .129 * Narrow - .023 * Insert, (.144 + .017 * Draw) * Frame.Width,
                        (.011 + .028 * Draw - .012 * Insert) * Frame.Height + .013 * Narrow));
            Root = Between(Root, Service, Transfer);
        }
        if (Inspect > 0.)
        {
            const double Roll = Window(T, .273, .537, .571, .863);
            const double Tip = Window(T, .569, .693, .721, .917);
            const double Jolt = Window(T, .151, .213, .216, .307) + .42 * Window(T, .63, .695, .709, .753);
            const FTransform Check(FRotator(13. - 8. * Roll + 4. * Tip + 2.3 * Jolt + .39 * Sail,
                                             -32. + 31. * Roll + 19. * Tip - 3.7 * Jolt,
                                             11. - 19. * Roll - 37. * Tip - 2.6 * Jolt),
                FVector(.484 + .028 * Roll + .05 * Tip - .011 * Jolt + .168 * Narrow,
                        (.082 + .036 * Roll - .051 * Tip) * Frame.Width + .0013 * Frame.SwayY,
                        (.058 - .037 * Roll + .025 * Tip + .003 * Drift) * Frame.Height + .013 * Narrow));
            Root = Between(Root, Check, Inspect);
        }
        if (Gesture.Reach > 0.)
        {
            const FTransform Clear(FRotator(-7., -3., -24.),
                FVector(.465, .371 * Frame.Width, -.208 * Frame.Height));
            Root = Between(Root, Clear, Gesture.Reach * (1. - Lower));
        }
        if (Gesture.Skid > 0.)
        {
            const double Bounce = FMath::Sin(View.Slide * 51.3);
            const FTransform Guard(FRotator(-5. + 1.3 * Bounce, -24., -19. + 2.2 * Bounce),
                FVector(.542, .258 * Frame.Width, (-.076 + .009 * Bounce) * Frame.Height));
            Root = Between(Root, Guard, Gesture.Skid * (1. - Lower));
        }

        // Separate hinge pins are modelled in the common rest frame.
        const double Flick = Ease(.437, .554, T) * Inspect;
        const double Trace = Window(T, .164, .394, .634, .81) * Inspect;
        const double Manual = Window(T, .401, .579, .628, .78) * Inspect;
        const double Open = Sat(.91 * Cast + .79 * Transfer + .48 * Home + .57 * Trace + .24 * Flick);
        for (int32 I = 0; I < 2; ++I)
        {
            const double Side = I == 0 ? -1. : 1.;
            const FVector Pivot(0., .098 * Side, -.092);
            const double Angle = (13.7 * Open + .87 * Hip * FMath::Sin(2.1 * Time + .61 * Side)
                                  + 2.7 * Insert + .94 * Home) * Side;
            const FRotator Turn(0., 0., Angle);
            Gate[I] = FTransform(Turn, Pivot - Turn.RotateVector(Pivot)) * Root;
        }

        // During inspection the tip of the left glove pulls a bright bead
        // around the outer track. Only after release does the ring run free.
        const double ServiceLock = Window(R, .071, .149, .665, .786);
        const double Lock = Sat(Aim + ServiceLock - .85 * Contact + 3.2 * Arrival);
        const double DriftPitch = FMath::Sin(1.78 * Time);
        const double DriftYaw = FMath::Sin(1.13 * Time);
        const double Loose = Hip * (1. - Trace);
        const double HandSpin = Mix(-28. + 43. * DriftYaw, 76. + 49. * Flick, Trace);
        const double Spin = Motion.Ring + 89. * Home + 720. * Ease(.161, .684, R);
        const double OuterRoll = HandSpin + Spin;
        const double InnerRoll = 34. + 52. * DriftPitch - Motion.Ring - 109. * Home
                               - 1080. * Ease(.137, .733, R);
        const double A = (1. - Lock) * (-19. + 9. * DriftPitch - 17. * Cast + 37. * Contact);
        const double B = (1. - Lock) * (14. + 8. * Sail - 23. * Home);
        const FTransform Axis(FRotator(A, B, .0), FVector::ZeroVector);
        const FVector Origin(0., 0., .006 * Cast + .0026 * Loose * (1. + DriftPitch));
        const FTransform Center = FTransform(Origin) * Root;
        Outer = FTransform(FRotator(0., 0., OuterRoll), FVector::ZeroVector) * Axis * Center;
        const FTransform Aligned = FTransform(FRotator(0., 0., HandSpin), FVector::ZeroVector) * Axis * Center;
        Marker = Aligned.TransformPosition(FVector(-.014, -.03982, -.08238));
        const FRotator Tilt((1. - Lock) * (27. - 14. * Sail + 38. * Manual + 17. * Contact),
                            (1. - Lock) * (-13. + 12. * DriftYaw + 27. * Cast), .0);
        Inner = FTransform(FRotator(0., 0., InnerRoll), FVector::ZeroVector)
              * FTransform(Tilt, FVector::ZeroVector) * Center;
        // Blend the released rims as rotations so a finished turn cannot
        // unwind when the pilot lowers the wrist or cancels an inspection.
        if (Inspect > 0. && T > .568 && T < .782)
        {
            const FTransform Push(FRotator(0., 0., 360. * Ease(.586, .782, T)), FVector::ZeroVector);
            const FTransform Drag(FRotator(0., 0., -720. * Ease(.568, .782, T)), FVector::ZeroVector);
            Outer = Between(Outer, Push * Outer, Inspect);
            Inner = Between(Inner, Drag * Inner, Inspect);
        }

        // The small disc leaves through the empty centre of the rings,
        // rides over the left palm and returns along the same clear axis.
        const double Orient = Sat(Aim + ServiceLock - .91 * Catch + 2.7 * Arrival);
        const double Bank = Mix(34. + 7. * Drift + 18. * Manual, 90., Orient);
        const FVector Offset(-.166 * Draw + .257 * Arrival, -.274 * Catch, .043 * Draw - .05 * Catch);
        const FTransform Dancer(FRotator(Bank, -7. * Hip * (1. - Orient), -8. * Hip + 15. * Catch), Offset);
        const FTransform Rotor(FRotator(0., 137. * Time + Spin + 630. * Draw + 176. * Arrival, .0),
                               FVector::ZeroVector);
        Disc = Rotor * Dancer * Center;
        Aperture = Sat(Ease(.093, .964, Aim) + .38 * Window(T, .587, .665, .713, .787) * Inspect
                       + .31 * Contact + .23 * Home);
        const double Remaining = Sat(View.Charge);
        const double Target = FMath::Max(Remaining, Sat(View.RechargeTarget));
        Fill = Mix(Remaining, Target, Ease(.323, .679, R));
        const double Active = Remaining > .008 ? 1. : Ease(.109, .217, R) * Sat(9. * Target);
        Visibility = Sat(Active + Home + Arrival) * (1. - Ease(.084, .793, Kick));
    }

    template<typename FEmit>
    void Machine(const FView& View, FEmit& Emit) const
    {
        Emit(TEXT("suit_loop"), Root);
        Emit(TEXT("suit_loop_gate_l"), Gate[0]);
        Emit(TEXT("suit_loop_gate_r"), Gate[1]);
        Emit(TEXT("suit_loop_orbit"), Outer);
        Emit(TEXT("suit_loop_orbit_in"), Inner);
        if (Visibility > .065)
        {
            // Three petals part radially to give an unobstructed view
            // through the centre. They share a single source mesh.
            const FVector Offset = FVector(-.8660254037844386, .5, .0) * (.030 * Aperture * Visibility);
            const FVector Size((1. - .51 * Aperture) * Visibility);
            for (int32 Leaf = 0; Leaf < 3; ++Leaf)
            {
                const FRotator Turn(.0, 120. * Leaf, .0);
                Emit(TEXT("suit_loop_seed"), FTransform(Turn, Turn.RotateVector(Offset), Size) * Disc);
            }
        }
        if (View.Level > 0) Emit(View.Level == 1 ? TEXT("suit_loop_ion") : TEXT("suit_loop_solar"), Root);
        static const TCHAR* const Display[] = {
            TEXT("suit_loop_digit0"), TEXT("suit_loop_digit1"), TEXT("suit_loop_digit2"),
            TEXT("suit_loop_digit3"), TEXT("suit_loop_digit4"), TEXT("suit_loop_digit5"),
            TEXT("suit_loop_digit6"), TEXT("suit_loop_digit7"), TEXT("suit_loop_digit8"), TEXT("suit_loop_digit9")
        };
        Emit(Display[FMath::Clamp(int32(9. * Fill + .5), 0, 9)], Root);
        FReadout(View, 4, Fill).Disc(Root, Emit);
        if (Contact > .126)
        {
            const FVector Socket = Root.TransformPosition(FVector(-.13073, -.15633, -.08867));
            const FVector Path = Disc.GetTranslation() - Socket;
            FRotator Direction = Path.Rotation();
            Direction.Roll = 983. * View.Recharge;
            Emit(TEXT("suit_flux"), FTransform(Direction, Socket, FVector(10. * Path.Size(), Contact, Contact)));
        }
    }

    template<typename FEmit>
    static void Arm(FEmit& Emit, const FTransform& Wrist, bool Left, const TCHAR* Glove, double Roll, const FView& View)
    {
        const FVector P = Wrist.GetTranslation();
        const double Side = Left ? -1. : 1.;
        const FVector Anchor(-.063, .324 * Side + .23 * P.Y, -.276 + .45 * P.Z);
        const FVector Axis = P - Anchor;
        FRotator Facing = Axis.Rotation();
        Facing.Roll = Roll;
        const double Length = FMath::Clamp((Axis.Size() + .014) / .485, 1., 1.98);
        Emit(Glove, Wrist);
        Forearm(Emit, Left, FTransform(Facing, P, FVector(Length, 1., 1.)), View);
    }

    template<typename FEmit>
    void Hands(const FView& View, const FFraming& Frame, const FGesture& Gesture, FEmit& Emit) const
    {
        const FTransform Cuff(FRotator(2., -4., 168.), FVector(-.17, .011, -.149));
        Arm(Emit, Cuff * Root, false, TEXT("suit_fall_r"), -14. - 7. * Inspect, View);
        if (View.Pulse > .15f)
        {
            PulseHand(View, Frame, Emit);
            return;
        }

        const double Walk = Sat(View.Movement);
        const double Run = Sat(View.Run);
        const double Stride = FMath::Cos(Frame.Phase);
        const double Lift = FMath::Sin(Frame.Phase);
        const double Lower = Sat(View.Swap) + .76 * Sat(View.Aim);
        const double Wave = FMath::Sin(2.54 * View.Time);
        FTransform Wrist(FRotator(19. + 6. * Lift * Walk, 22. + 2. * Stride * Walk, 72. - 11. * Run * Lift),
            FVector(.289 + .058 * Run * Stride, (-.274 + .028 * Walk * Lift) * Frame.Width,
                    (-.216 + .038 * Run * Stride + .012 * Walk * Lift + .004 * Wave - .326 * Lower)
                        * Frame.Height));
        const TCHAR* Glove = TEXT("suit_idle_l");
        double Roll = 13.;
        if (Transfer > 0.)
        {
            const double Hold = Window(View.Recharge, .118, .314, .531, .78);
            const double Bow = FMath::Sin(3.14159265358979 * Hold);
            const FRotator Pose(7. + 4. * Contact + 2. * Wave, 16. + 6. * Contact, -169. + 4. * Wave);
            const FVector P = Disc.GetTranslation() - Pose.RotateVector(FVector(.102, .004, -.086));
            const FVector Arc(-.057 * Bow, -.106 * Bow, -.293 * Bow);
            Wrist = Between(Wrist, FTransform(Pose, P), Hold) * FTransform(Arc);
            Roll = Mix(Roll, 144., Hold);
            if (Hold > .32) Glove = TEXT("suit_fall_l");
        }
        if (Inspect > 0.)
        {
            const double T = View.Inspect;
            const double LiftHand = Window(T, .079, .246, .565, .792) * Inspect;
            const double Arc = FMath::Sin(3.14159265358979 * LiftHand);
            const double Guide = Ease(.291, .431, T);
            const double Sweep = FMath::Sin(3.14159265358979 * Guide);
            const double Pull = Ease(.434, .578, T);
            const FVector Screen = Root.TransformPosition(FVector(-.143, -.100, -.088));
            const FVector Point = Screen + (Marker - Screen) * Guide + FVector(-.098, -.035, .063) * Sweep;
            const FRotator Angle(9. + 6. * Guide - 7. * Pull, 22. + 12. * Guide - 6. * Pull, 71. - 22. * Guide);
            const FVector Tip = Point - Angle.RotateVector(FVector(.172, .028, .0465));
            Wrist = Between(Wrist, FTransform(Angle, Tip), LiftHand)
                  * FTransform(FVector(-.031, -.062, -.107) * Arc);
            Roll = Mix(Roll, 21. - 25. * Guide, LiftHand);
            if (LiftHand > .28) Glove = TEXT("suit_loop_touch_l");
        }
        if (Gesture.Reach > 0. || Gesture.Skid > 0.)
        {
            Gesture.LeftHand(View, Frame, Wrist, Glove, Roll, Emit);
        }
        else
        {
            Arm(Emit, Wrist, true, Glove, Roll, View);
        }
    }
};

inline FVector LoopElbow()
{
    return FVector(-.4136, .011, -.20085);
}

// Climb the authored pier. The first pulls are on three horizontal
// rungs, then transfer each grip separately to the upright rail.
template<typename FEmit>
inline void LadderHands(const FView& View, const FFraming& Frame, FEmit& Emit)
{
    const double T = Sat(View.Climb);
    const double Deck = View.LadderTop > -90.f ? double(View.LadderTop)
        : 3.04 * (1. - Ease(0., 1. / 1.29, T)) - 1.28 - .106 * FMath::Sin(3.14159265358979 * T);
    const double X = FMath::Clamp(double(View.LadderForward), .237, .829);
    const double Y = FMath::Clamp(double(View.LadderSide), -.29, .29);
    const FTransform Heading(FRotator(0., View.LadderYaw, 0.), FVector::ZeroVector);
    const FTransform Level(FRotator(-View.ViewPitch, 0., 0.), FVector::ZeroVector);
    const FTransform Basis = Heading * Level;
    // The usual close-up rig is shrunk around the eye. A planted glove
    // needs true world depth while it is wrapped around a metal rung.
    const FTransform Scale(FRotator::ZeroRotator, FVector::ZeroVector, FVector(1. / .352));
    for (int32 I = 0; I < 2; ++I)
    {
        const bool bLeft = I == 0;
        const double S = bLeft ? 1. : -1.;
        const double Raise = bLeft ? Ease(.078, .153, T) : Ease(.113, .242, T);
        const double Release = bLeft ? Ease(.648, .855, T) : Ease(.604, .794, T);
        const double Step = bLeft ? Ease(.193, .354, T) : 0.;
        const double Rail = bLeft ? Ease(.414, .589, T) : Ease(.293, .491, T);
        const double Swing = FMath::Sin(3.14159265358979 * Step) + FMath::Sin(3.14159265358979 * Rail);
        const double Wind = FMath::Sin(3.14159265358979 * Raise);
        const double Rung = bLeft ? Mix(-1.398, -.118, Step) : -.758;
        const double Height = Mix(Rung, bLeft ? .576 : .521, Rail);
        const FVector Grab(X - .157 * Swing - .103 * Wind,
                           Y - S * (Mix(.203, .349, Rail) + .032 * Swing + .061 * Wind),
                           Deck + Height + .076 * Swing + .029 * Wind);
        const FRotator Rotation(-14. + 24. * Swing + 13. * Rail,
                                 S * (13. * Swing + 4. * Rail), S * (90. - 89. * Rail + 11. * Swing));
        const bool bUpright = Rail > .52;
        const FVector Palm(.080, S * Mix(.061, .082, Rail), 0.);
        const FTransform Grip = FTransform(Rotation, Grab - Rotation.RotateVector(Palm)) * Basis;
        // When looking away from the pier, enter along the nearest screen
        // edge. Interpolating directly across the eye clips the fingers.
        const FVector Hold = Grip.GetTranslation();
        const double Away = 1. - Ease(.126, .328, Hold.X);
        const FVector Low(.207, -S * .279 * Frame.Width, -.548 * Frame.Height);
        const FVector Edge(-.303, 1.31 * Hold.Y - S * .078, FMath::Min(-.381, 1.31 * Hold.Z - .074));
        const FTransform Hidden(FRotator(19., S * 17., S * 64.), Low + (Edge - Low) * Away);
        FTransform Wrist = Between(Hidden, Grip, Raise * (1. - Release));
        if (Raise > 0. && Raise < 1.)
        {
            // Swing around the visor when the initial approach is oblique.
            const FVector Offset = Wrist.GetTranslation();
            const double Room = FMath::Max(.001, Offset.Size());
            if (Room < .257)
            {
                const double Arc = FMath::Min(1., 2.74 * Wind) * (.257 / Room - 1.);
                Wrist = Wrist * FTransform(Offset * Arc);
            }
        }
        const TCHAR* Glove = bUpright ? (bLeft ? TEXT("suit_stick_l") : TEXT("suit_stick_r"))
                                     : (bLeft ? TEXT("suit_drive_l") : TEXT("suit_drive_r"));
        Emit(Glove, Wrist * Scale);
        const FVector P = Wrist.GetTranslation();
        const FVector Below(.047, -.271 * S + .31 * P.Y, -.356 + .21 * P.Z);
        const FVector Outside(P.X - .406, -.179 * S + P.Y, -.22 + P.Z);
        FVector Arm = P - Below - (Outside - Below) * Away;
        // Steer only the elbow clear of the eye if a look over one's
        // shoulder would otherwise swing a sleeve across the near plane.
        const double Radius = .131;
        const double Depth = P.Size();
        if (Depth > Radius)
        {
            const FVector Sight = P / Depth;
            const double Along = FVector::DotProduct(Arm, Sight);
            if (Along > 0.)
            {
                const FVector Across = Arm - Sight * Along;
                const double Width = Across.Size();
                const double Limit = Along * Radius / FMath::Sqrt(Depth * Depth - Radius * Radius);
                if (Width < Limit && Width > 1.e-6)
                    Arm += Across * ((Limit - Width) / Width);
            }
        }
        FRotator Direction = Arm.Rotation();
        Direction.Roll = S * (14. + 33. * Rail - 17. * Swing);
        const double Length = FMath::Clamp((Arm.Size() + .053) / .481, .92, 2.24);
        Forearm(Emit, bLeft, FTransform(Direction, P, FVector(Length, 1., 1.)) * Scale, View);
    }
}

inline FTransform SupportWrist(const FView& View)
{
    return FChargePose(View).Support(View);
}
} // namespace Detail

// Socket in camera-local meters at the top of the left or right chute toggle.
inline FVector CanopyLine(const FView& View, bool bLeft)
{
    const FTransform Wrist = Detail::FloatingHand(View, Detail::FFraming(View), bLeft);
    return Wrist.TransformPosition(FVector(.080, bLeft ? .056 : -.056, .098));
}

template<typename FEmit>
inline FVector FirstPerson(const FView& State, FEmit&& Emit)
{
    FView View = State;
    if (State.Aid > 0.f)
    {
        if (State.Aid >= .13f && State.Aid <= .87f)
        {
            Detail::ApplyPatch(State, Detail::FFraming(State), Emit);
            return FVector(.4, 0., 0.);
        }
        const double Lower = Detail::Sat(Detail::Ease(0., .13, State.Aid) - Detail::Ease(.87, 1., State.Aid));
        View.Swap = FMath::Max(View.Swap, float(Lower));
        View.Aim *= float(1. - Lower);
    }
    // A very low cell can start a refill on the same frame as the pulse.
    // Bring the hand back before it has to catch the induction pod.
    View.Pulse *= float(1. - Detail::Ease(0., .091, View.Recharge));
    if (State.Climb > 0.f && State.Climb < 1.f && State.Air < .5f && State.Canopy <= .05f)
    {
        if (State.Climb >= .078f && State.Climb <= .855f)
        {
            Detail::LadderHands(State, Detail::FFraming(State), Emit);
            return FVector(.4, 0., 0.);
        }
        const double Lower = Detail::Ease(0., .078, State.Climb) - Detail::Ease(.855, 1., State.Climb);
        View.Swap = FMath::Max(View.Swap, float(Lower));
        View.Aim *= float(1. - Lower);
    }
    const Detail::FFraming Frame(View);
    const Detail::FGesture Gesture(View);
    if (View.Gear < 0 || View.Air > .5f || View.Canopy > .05f)
    {
        const bool bAir = View.Air > .5f || View.Canopy > .05f;
        const bool bChute = View.Canopy > .42f;
        for (int32 Side = 0; Side != 2; ++Side)
        {
            const bool bLeft = Side == 0;
            if (bLeft && !bAir && View.Pulse > .04f)
            {
                Detail::PulseHand(View, Frame, Emit);
                continue;
            }
            if (Gesture.Reach > 0. || Gesture.Skid > 0.)
            {
                const bool Swimming = View.Wet > .5f;
                const FTransform Rest = Swimming ? Detail::SwimHand(View, Frame, bLeft)
                                                 : Detail::EmptyHand(View, Frame, bLeft);
                if (bLeft)
                {
                    Gesture.LeftHand(View, Frame, Rest, Swimming ? TEXT("suit_fall_l") : TEXT("suit_idle_l"),
                                     Swimming ? 17. : -8., Emit);
                }
                else
                {
                    Detail::Limb(Emit, Gesture.FreeRight(View, Frame, Rest), false,
                                 Swimming ? TEXT("suit_fall_r") : TEXT("suit_idle_r"), Swimming ? -17. : 8.);
                }
                continue;
            }
            if (!bAir && View.Wet > .5f)
            {
                Detail::Limb(Emit, Detail::SwimHand(View, Frame, bLeft), bLeft,
                             bLeft ? TEXT("suit_fall_l") : TEXT("suit_fall_r"), bLeft ? 17. : -17., 0., View);
                continue;
            }
            const FTransform Wrist = bAir ? Detail::FloatingHand(View, Frame, bLeft)
                                        : Detail::EmptyHand(View, Frame, bLeft);
            const TCHAR* Name = !bAir ? (bLeft ? TEXT("suit_idle_l") : TEXT("suit_idle_r"))
                : (bChute ? (bLeft ? TEXT("suit_line_l") : TEXT("suit_line_r"))
                          : (bLeft ? TEXT("suit_fall_l") : TEXT("suit_fall_r")));
            Detail::Limb(Emit, Wrist, bLeft, Name, (bLeft ? 1. : -1.) * (bAir ? 11. : -8.), 0., View);
        }
        return FVector(.4, 0., 0.);
    }

    if (View.Gear == 4)
    {
        const Detail::FLoopPose Loop(View, Frame, Gesture);
        Loop.Machine(View, Emit);
        Loop.Hands(View, Frame, Gesture, Emit);
        return Loop.Root.TransformPosition(Detail::Outlet(4));
    }
    const int32 Gear = FMath::Clamp(View.Gear, 0, 3);
    const Detail::FResponse Motion(View, Gear);
    const FTransform Root = Gesture.Device(View, Frame, Gear, Detail::HeldPose(View, Frame, Gear, Motion));
    Emit(Detail::Instrument(Gear, 0), Root);
    if (const TCHAR* Trim = TrimMesh(View.Level))
    {
        Emit(Trim, Root);
    }

    const double Preview = Gesture.Preview(View, Gear);
    if (Gear == 2 && View.Aim < .69f)
    {
        // A radial shutter stows in PRISM's bezel as the view opens.
        const double Open = FMath::Max(Detail::Ease(.035, .69, View.Aim),
                                       FMath::Max(.47 * Preview, .256 * Motion.Stroke));
        const FTransform Retraction(FRotator::ZeroRotator, FVector(0., .0435 * Open, 0.),
                                    FVector(1., 1. - .99 * Open, 1. - .63 * Open));
        for (int32 Leaf = 0; Leaf < 8; ++Leaf)
        {
            const FTransform Slot(FRotator(0., 0., 45. * Leaf + 18. * Open), FVector(-.061, 0., .110));
            Emit(TEXT("suit_prism_iris"), Retraction * Slot * Root);
        }
    }

    const Detail::FChargePose Charging(View);
    const FTransform Pod = Charging.PodPose(View, Motion, Preview, Gesture.Check(View, Gear));
    Charging.Capsule(View, Gear, Root, Emit, Motion, Preview, Pod);
    Charging.Cooling(View, Gear, Root, Emit, Motion, Preview);
    const double Fill = Detail::Mix(Detail::Sat(View.Charge), Charging.Target,
                                    Detail::Ease(.617, .773, View.Recharge));
    Detail::FReadout(View, Gear, Fill).Energy(Root, Gear, Fill, Emit);
    Motion.Field(View, Gear, Root, Preview, Fill, Emit);
    const FTransform Rear = FTransform(FVector(-.062, .065, -.099)) * Root;
    if (View.Pulse > .15f)
    {
        const FTransform Front = Charging.Support(View) * Root;
        Detail::PulseHand(View, Frame, Emit, &Front);
    }
    else
    {
        const FTransform Front = Charging.Support(View) * Root;
        const TCHAR* Glove = Charging.Reach > .5 ? TEXT("suit_charge_l") : TEXT("suit_grip_l");
        if (Gesture.Reach > 0. || Gesture.Skid > 0.)
        {
            Gesture.LeftHand(View, Frame, Front, Glove, 0., Emit);
        }
        else if (Gesture.Inspect > 0.)
        {
            Gesture.TestHand(View, Gear, Root, Front, Pod, Emit);
        }
        else
        {
            const double Roll = 7. * Charging.Reach - 37. * Charging.Turn
                              + (1. - Charging.Reach) * (3.8 * Motion.Twist + 8. * Motion.Draw);
            Detail::Limb(Emit, Front, true, Glove, Roll, Charging.Reach, View);
        }
    }
    if (Gesture.Inspect > 0. || Gesture.Reach > 0. || Gesture.Skid > 0.)
    {
        Gesture.GuidedHand(Emit, Rear, false, TEXT("suit_grip_r"), -12., View);
    }
    else
    {
        Detail::Limb(Emit, Rear, false, TEXT("suit_grip_r"), -12. - 2.9 * Motion.Twist + 10. * Motion.Draw);
    }
    return Root.TransformPosition(Detail::Outlet(Gear));
}

namespace Detail
{
inline FVector BlendPoint(const FVector& A, const FVector& B, double Weight)
{
    return A + (B - A) * Weight;
}

// Every limb was modeled down the local negative Z axis. Decomposing
// pitch and roll separately keeps knee pads facing forward through a stride.
inline FTransform Segment(const FVector& From, const FVector& To, double Length)
{
    const FVector D = To - From;
    const double Pitch = FMath::RadiansToDegrees(FMath::Atan2(D.X, -D.Z));
    const double Roll = FMath::RadiansToDegrees(FMath::Atan2(-D.Y, FMath::Sqrt(D.X * D.X + D.Z * D.Z)));
    const double Stretch = FMath::Clamp(D.Size() / Length, .86, 1.15);
    return FTransform(FRotator(Pitch, 0., Roll), From, FVector(1., 1., Stretch));
}

inline FVector Joint(const FVector& From, const FVector& To, const FVector& Hint, double Upper, double Lower)
{
    const FVector Axis = (To - From).GetSafeNormal();
    const double Reach = FMath::Clamp((To - From).Size(), FMath::Abs(Upper - Lower) + .002, Upper + Lower - .002);
    const double Advance = (Upper * Upper + Reach * Reach - Lower * Lower) / (2. * Reach);
    const double Bend = FMath::Sqrt(FMath::Max(0., Upper * Upper - Advance * Advance));
    const FVector Plane = (Hint - Axis * FVector::DotProduct(Hint, Axis)).GetSafeNormal();
    return From + Axis * Advance + Plane * Bend;
}

// Short third-person weight shifts. The feet stay planted under the
// impact while the helmet reacts slightly later than the vest.
struct FAction
{
    double Skid = 0., Drift = 0., Airborne = 0., Hit = 0., Nod = 0., Absorb = 0., Side = 0.;

    explicit FAction(const FRunner& Runner)
    {
        if (Runner.Air > 0.f || Runner.Seat > 0.f || Runner.Cabin > 0.f ||
            Runner.Canopy > 0.f || Runner.Wet > 0.f || Runner.Eliminated > 0.f) return;
        Side = Runner.Variant % 2 == 0 ? 1. : -1.;
        if (Runner.Slide > 0.f)
        {
            Skid = Ease(.034, .19, Runner.Slide) - Ease(.598, .781, Runner.Slide);
            Drift = .02592 * FMath::Sin(Runner.Time * 4.26);
        }
        if (Runner.Flinch >= 0.f && Runner.Flinch < .315f)
        {
            const double T = Runner.Flinch;
            Hit = Ease(.0, .047, T) - Ease(.054, .184, T)
                - .22 * (Ease(.131, .201, T) - Ease(.205, .296, T));
            Nod = Ease(.016, .076, T) - Ease(.084, .224, T)
                - .21 * (Ease(.162, .229, T) - Ease(.231, .315, T));
        }
        if (Runner.AirTime > 0.f)
        {
            // A commanded jump consumes the .15 s ledge grace period.
            const double Grace = Runner.Speed < 0.f ? 0. : .143 * Ease(3., 5.2, Runner.Rise);
            Airborne = Ease(.0, .178, Runner.AirTime - Grace);
        }
        else if (Runner.Land >= 0.f && Runner.Land < .49f)
        {
            const double T = Runner.Land;
            const double Force = Sat(Runner.LandForce);
            Absorb = Force * (Ease(.0, .096, T) - Ease(.101, .341, T)
                - .094 * (Ease(.247, .330, T) - Ease(.352, .49, T)));
            Nod -= Force * (Ease(.026, .126, T) - Ease(.136, .411, T));
        }
    }

    void Foot(double Sign, FVector& Ankle, double& Pitch, double& Yaw, double& Roll) const
    {
        if (Airborne > 0.)
        {
            const bool Leading = Side == Sign;
            const FVector Aim(Leading ? .192 : -.356, Sign * .151, Leading ? .258 : .318);
            Ankle = BlendPoint(Ankle, Aim, Airborne);
            Pitch = Mix(Pitch, Leading ? -11. : -51., Airborne);
        }
        if (Skid > 0.)
        {
            // Match the near-field boots, with the left heel in front.
            const FVector Aim(.516 - .075 * Sign + Drift, .181 * Sign + .019, Sign > 0. ? .118 : .126);
            Ankle = BlendPoint(Ankle, Aim, Skid);
            Ankle.Z += .012 * FMath::Sin(3.14159265358979 * Skid);
            Pitch = Mix(Pitch, 43. - 13. * Sign, Skid);
            Yaw = Mix(Yaw, 8. * Sign + 4., Skid);
            Roll = -2. * Sign * Skid;
        }
    }
};

// Travel is measured at the feet. A complete cycle spans two actual step
// lengths, so a supported boot travels backwards at precisely ground speed.
struct FGait
{
    bool Active = false;
    double Length = .53, Move = 0., Run = 0., Sprint = 0., Across = 0., Forward = 1.;
    double Relax = 0., Hop = 0., Hang = 0., Plant = 0., Swing = 0., Roll = 0.;
    double Lead = 0., Watch = 0., Settle = 0., Focus = 0., Weight = 0.;

    static bool Eligible(const FRunner& Runner)
    {
        return Runner.Speed >= 0.f && Runner.Air <= 0.f && Runner.Seat <= 0.f &&
               Runner.Cabin <= 0.f && Runner.Canopy <= 0.f && Runner.Wet <= 0.f && Runner.Eliminated <= 0.f;
    }

    FGait(const FRunner& Runner, const FAction& Action)
    {
        Active = Eligible(Runner);
        if (!Active) return;
        const double Speed = Runner.Speed;
        const double Angle = FMath::DegreesToRadians(Runner.TravelYaw);
        Across = FMath::Sin(Angle);
        Forward = FMath::Cos(Angle);
        Length = FMath::Clamp(.50 + .196 * Speed, .53, 1.81);
        Move = Ease(.025, .81, Speed) * (1. - Action.Skid);
        Run = Ease(1.43, 5.52, Speed);
        Sprint = Ease(4.75, 8.29, Speed);
        const double Handled = Ease(.01, .17, Runner.Recharge) - Ease(.79, .98, Runner.Recharge);
        Relax = (1. - Sat(Runner.Ready)) * (1. - Handled) * (1. - Sat(Runner.Kick));
        if (Runner.Gear >= 0)
        {
            Focus = Sat(Runner.Ready) * (1. - Handled) * (1. - .48 * Action.Skid);
            Weight = Runner.Gear == 3 ? 1. : Runner.Gear == 1 ? .73 : Runner.Gear == 4 ? .08 : .38;
        }
        Hop = Action.Airborne * (1. - Action.Skid);
        if (Runner.Land >= 0.f && Runner.AirTime <= 0.f)
            Settle = Sat(Runner.LandForce) * (1. - Ease(.074, .251, Runner.Land));
        Hang = Hop * (1. - Ease(1.7, 6.8, FMath::Abs(Runner.Rise)));
        Plant = FMath::Sin(Runner.Stride) * Move * (1. - .76 * Hop);
        Swing = FMath::Cos(Runner.Stride) * Move * (1. - .76 * Hop);
        Roll = (.5 - .5 * FMath::Cos(2. * Runner.Stride)) * Move * (1. - Hop);
        Lead = Runner.Variant % 3 == 1 ? -1. : 1.;
        const double T = Runner.Time + 1.383 * Runner.Variant;
        Watch = (6.2 * FMath::Sin(1.2 * T) + 2.8 * FMath::Sin(2.13 * T)) * Relax;
    }

    FVector Pelvis(double Duck, double Lift) const
    {
        const double Sway = Plant * (.034 - .017 * Run);
        const double Compression = Move * (.036 + .035 * Run) + (.062 * Run - .017) * Roll;
        return FVector(-.076 * Duck + .012 * Forward * Run - .012 * Across * Plant,
                       Sway + .023 * Across * Run,
                       .909 + Lift - Compression * (1. - .53 * Duck) - .427 * Duck
                       - .059 * Hang - .037 * Hop
                       - (.029 * Focus + .013 * Weight) * (1. - .62 * Duck));
    }
};

struct FBody
{
    FAction Action;
    FGait Motion;
    double Pace, Duck, Flight, Chute, Dive, Fall, Seat, Wet;
    FVector Hips;
    FTransform Torso, Head, Device, Knockdown;
    bool bHolding;

    explicit FBody(const FRunner& Runner) : Action(Runner), Motion(Runner, Action)
    {
        Flight = FMath::Max(Sat(Runner.Air), Sat(Runner.Canopy));
        Chute = Sat(Runner.Canopy);
        Dive = Flight - Chute;
        Fall = Ease(.03, 1., Runner.Eliminated);
        Seat = Sat(Runner.Seat);
        const double Ground = (1. - Flight) * (1. - Fall) * (1. - Seat);
        Wet = Sat(Runner.Wet) * Ground;
        Pace = Sat(Runner.Movement) * Ground * (1. - Action.Skid);
        Duck = Sat(Runner.Crouch) * Ground * (1. - Wet);
        bHolding = Runner.Gear >= 0 && Flight < .5 && Seat < .5;
        const double Gait = Runner.Stride;
        const double Breath = FMath::Sin(2.51 * Runner.Time + .59 * Runner.Variant);
        const double Pitch = FMath::Clamp(double(Runner.AimPitch), -66., 71.);
        const double Recoil = Sat(Runner.Kick);
        const double Bob = Pace * (.081 + .027 * FMath::Cos(2. * Gait));
        const double Lift = .0032 * Breath + .022 * Flight * FMath::Sin(3.21 * Runner.Time);
        Hips = FVector(-.076 * Duck, .022 * Pace * FMath::Sin(Gait),
                       .924 + Lift - Bob * (1. - .67 * Wet) - .459 * Duck - .54 * Wet);
        if (Motion.Active)
        {
            Hips = Motion.Pelvis(Duck, Lift);
            Pace = Motion.Move * (.43 + .57 * Motion.Run);
        }
        Hips = BlendPoint(Hips, FVector(.017, 0., .666 + .0013 * Breath), Seat);
        Hips.Z -= .141 * Action.Absorb * (1. - .64 * Duck) + .023 * Action.Hit;
        Hips.Y += Action.Side * (.021 * Action.Hit - .011 * Action.Absorb);
        if (Action.Skid > 0.)
        {
            Hips = BlendPoint(Hips, FVector(-.215, .042, (Motion.Active ? .164 : .268) + .008 * Breath), Action.Skid);
        }
        double Lean = -4.6 - 8. * Pace - 20. * Duck + 2. * Recoil + .11 * Pitch
            - Wet * (bHolding ? 2. : 17.) - Seat * (4. + (Runner.Variant & 3) * 2. + 1.3 * Breath);
        Lean = Mix(Lean - 13. * Action.Absorb + 6.1 * Action.Hit, -16. + .11 * Pitch, Action.Skid);
        double Twist = Action.Side * 6.8 * Action.Hit - 19. * Action.Skid + (bHolding ? 11. : 0.) + (bHolding ? 4. : 11.) * Pace * FMath::Cos(Gait);
        double Sway = -Action.Side * 4.9 * Action.Hit - 16. * Action.Skid
                          + 3.2 * Pace * FMath::Sin(Gait) + 5.3 * Flight * FMath::Sin(Runner.Time * 2.3);
        if (Motion.Active)
        {
            const double Free = 1. - Action.Skid;
            Lean += Free * (3.4 * (1. - Motion.Forward) * Pace - 5.8 * Motion.Sprint
                            - 8.9 * Motion.Hang - 2.7 * Motion.Hop + .49 * Breath);
            Twist += 6.8 * Motion.Across * Pace + Motion.Relax * (4.6 * Motion.Swing - 8.1 * Free);
            Sway += 6.9 * Motion.Across * Pace - 3.6 * Motion.Plant + .76 * Motion.Lead * Free;
            Lean -= (6.7 * Motion.Focus + 2.8 * Motion.Weight) * Free * (1. - .54 * Duck);
            Sway += (1.6 * Motion.Focus - 1.9 * Motion.Relax) * Motion.Weight * Free;
        }
        const double Tilt = Lean * (1. - Flight) - 65. * Dive + 13. * Chute;
        Torso = FTransform(FRotator(Tilt, Twist, Sway), Hips);
        const double Watch = Seat > 0. ? FMath::Sin(.82 * Runner.Time + 1.87 * Runner.Variant) : 0.;
        const double Nod = Seat * (4.6 * Breath - 2. - 4. * (Runner.Variant & 3));
        const double Focus = Motion.Focus * (Runner.Gear == 4 ? .39 : 1.);
        const double Flinch = Motion.Active ? Action.Nod * Action.Side : 0.;
        Head = FTransform(FRotator(.69 * Pitch * (1. - Flight) - 30. * Dive - 6. * Chute
                                   + .75 * Breath + Nod + 6.4 * Action.Nod - 4.2 * Focus,
                                   .14 * Twist + Seat * (20. * Watch + 5. * Breath) + Motion.Watch
                                   - 3.4 * Flinch - 1.2 * Focus,
                                   .37 * Sway - Seat * 3.5 * Breath + 3.7 * Focus - 2.1 * Flinch),
                          Torso.TransformPosition(FVector(.012 + .011 * Focus, .024 * Focus,
                                                         .595 - .014 * Focus)));
        const double Charge = Ease(.03, .31, Runner.Recharge) - Ease(.68, .97, Runner.Recharge);
        const double Carry = Motion.Relax * (1. - .7 * Action.Skid);
        const double Aim = Mix(Pitch, .27 * Pitch - 17. + 2.4 * Motion.Swing, Carry);
        const FRotator Sight(Aim + 4.3 * Recoil + 13. * Charge + 3.1 * Action.Hit - 5. * Action.Absorb,
                             -11. * Charge + 3. * Action.Hit * Action.Side - (28. + 7. * Motion.Run) * Carry,
                             29. * Charge - 11. * Action.Skid + 16. * Carry);
        const double Dip = .118 + .022 * Motion.Plant + .019 * Motion.Weight
                           - .045 * Duck + .032 * Motion.Sprint;
        FVector Support(.044 + .042 * Carry + .016 * Focus, .124 + .041 * Carry - .012 * Focus,
                        .494 - Carry * Dip + .059 * Focus);
        if (Motion.Active && bHolding && Runner.Gear != 4)
        {
            // Clear the visor on upward glances and the flotation vest
            // when looking down. PRISM has the tallest adapter.
            const double Sky = Ease(-4., 58., Sight.Pitch);
            const double Low = Ease(-11., -59., Sight.Pitch);
            const double Lens = Runner.Gear == 2 ? 1. - .68 * Low : 0.;
            Support += FVector(.018 + .093 * Sky + .109 * Low + .032 * Lens,
                               .020 + .081 * Sky + .052 * Low + .029 * Lens,
                              -.011 - .027 * Sky);
        }
        const FVector Mount = Torso.TransformPosition(Support);
        Device = FTransform(Sight, Mount + Sight.RotateVector(FVector(.233 - Recoil * .031, 0., -.023)));
        if (bHolding && Runner.Gear == 4)
        {
            // The gauntlet slides over the right forearm. The elbow, cuff
            // and palm are collinear even during the sweep to the left.
            const FVector Shoulder = Torso.TransformPosition(FVector(.008, .213, .505));
            const FRotator Bend(.59 * Aim + 14. * Charge + 3.8 * Recoil - 7. * Action.Absorb
                                - Carry * (5. + 11. * Motion.Swing), 0., 0.);
            const double Extend = .041 + .019 * Ease(-37., -66., Pitch);
            const FVector Elbow = Shoulder + Bend.RotateVector(FVector(.113, Extend, -.284));
            const FRotator Orbit(Sight.Pitch + 2.6 * Recoil, Sight.Yaw - 6. * Charge,
                                 Sight.Roll - 4.1 + 6.4 * Recoil);
            Device = FTransform(Orbit, Elbow - Orbit.RotateVector(LoopElbow()));
        }
        const double Drop = .20 * FMath::Sin(Fall * 3.14159265358979);
        const FVector Center = BlendPoint(Hips, FVector(-.42, 0., .209), Fall) + FVector(-Drop, 0., .21 * Drop);
        const double Spin = Runner.Variant % 2 ? 1. : -1.;
        Knockdown = FTransform(-Hips) * FTransform(FRotator(92. * Fall, Spin * 22. * Fall, Spin * 8. * Fall), Center);
    }

    FVector Riser(const FRunner& Runner, double Side) const
    {
        const double Wind = FMath::Sin(Runner.Time * 3.15 + 1.2 * Side);
        return Hips + FVector(.207 + .025 * Wind, (.373 + .013 * Wind) * Side, .943 + .041 * Wind);
    }

    FVector Hand(const FRunner& Runner, double Side) const
    {
        const double Wind = FMath::Sin(Runner.Time * 4.2 + 1.8 * Side);
        FVector P;
        if (bHolding && Runner.Gear == 4)
        {
            if (Side > 0.)
            {
                P = Device.TransformPosition(FVector(-.078, .011, -.130));
                if (Fall <= 0.) return P;
            }
            else
            {
                const double Reach = Ease(.126, .327, Runner.Recharge) - Ease(.527, .764, Runner.Recharge);
                const FVector Rest = Torso.TransformPosition(FVector(.233 + .172 * Pace * FMath::Cos(Runner.Stride),
                                                                     -.268, .076 + .126 * Pace));
                P = BlendPoint(Rest, Device.TransformPosition(FVector(-.186, -.154, -.075)), Reach);
            }
        }
        else if (bHolding)
        {
            if (Side > 0.)
            {
                P = Device.TransformPosition(FVector(-.004, .011, -.091));
            }
            else
            {
                const double Reach = Ease(.05, .37, Runner.Recharge) - Ease(.62, .92, Runner.Recharge);
                P = Device.TransformPosition(FVector(.207 - Reach * .178, -.023 - .09 * Reach, -.087 + Reach * .054));
                if (Motion.Active)
                {
                    // The support glove slides along the chassis when
                    // the outer housing clears the vest at steep angles.
                    const FVector Arm = P - Torso.TransformPosition(FVector(.008, -.213, .505));
                    const double Extra = FVector::DotProduct(Arm, Arm) - .651 * .651;
                    if (Extra > 0.)
                    {
                        const FVector Axis = Device.TransformPosition(FVector::ForwardVector) - Device.GetTranslation();
                        const double Along = FVector::DotProduct(Arm, Axis);
                        const double Trim = Along - FMath::Sqrt(FMath::Max(0., Along * Along - Extra));
                        P += Axis * -FMath::Clamp(Trim, .0, .107);
                    }
                }
            }
        }
        else
        {
            const double Wave = Pace * Side * FMath::Cos(Runner.Stride);
            P = Torso.TransformPosition(FVector(.106 + .128 * Pace - .304 * Wave, .277 * Side,
                                                  -.073 + .186 * Pace - .157 * Wave));
            if (Motion.Active)
            {
                const double Lead = Motion.Lead * Side;
                const double Rest = 1. - Motion.Move;
                const double Open = Motion.Hop * (Lead > 0. ? -.053 : .136);
                const FVector Counter(
                    Rest * (.029 * Lead + .012 * Wind) + Open + .054 * Action.Hit,
                    Side * (.096 * Motion.Hop + .064 * Action.Absorb + .019 * Motion.Across * Wave),
                    .121 * Motion.Sprint - .095 * Wave + .184 * Motion.Hop + .039 * Lead * Rest);
                P += Torso.TransformPosition(Counter) - Hips;
            }
            if (Wet > 0.)
            {
                const double Reach = Side * FMath::Cos(2.61 * Runner.Time + .45 * Runner.Stride);
                P = BlendPoint(P, Hips + FVector(.508 + .198 * Reach, (.35 - .124 * Reach) * Side,
                                                  .34 + .088 * Wind), Wet);
            }
            if (Seat > 0.)
            {
                const int32 Style = Runner.Variant & 3;
                const double Span = Style == 0 ? .061 : .152;
                FVector Rest(.397 + Side * .012, Span * Side, .663 + .004 * Wind);
                if (Style == 2 && Side < 0.)
                {
                    Rest = FVector(.342, -.037, .954 + .008 * Wind);
                }
                if (Style == 3 && Side > 0.)
                {
                    Rest = FVector(.302, .182, .719 + .009 * Wind);
                }
                P = BlendPoint(P, Rest, Seat);
            }
        }
        if (Action.Skid > 0. && Side < 0.)
        {
            P = BlendPoint(P, FVector(.014, -.456, FMath::Max(Motion.Active ? .076 : .106, Hips.Z - .161 + .008 * Wind)), Action.Skid);
        }
        const FVector Gliding = Hips + FVector(.226 + .036 * Wind, .782 * Side, .406 + .065 * Wind);
        P = BlendPoint(P, Gliding, Dive);
        P = BlendPoint(P, Riser(Runner, Side), Chute);
        return BlendPoint(P, Hips + FVector(.085, .616 * Side, .223), Fall);
    }
};

struct FFieldFoot
{
    FVector Ankle;
    double Pitch = 0., Yaw = 0., Roll = 0.;
    double Clearance = 0., Grade = 0.;

    FFieldFoot(const FRunner& Runner, const FBody& Body, double Side)
    {
        const auto& M = Body.Motion;
        const double Lateral = FMath::Abs(M.Across);
        const double Duck = Body.Duck;
        constexpr double Cycle = 6.283185307179586;
        const double Raw = FMath::Fmod(Runner.Stride / Cycle + (Side > 0. ? .25 : .75), 1.);
        const double Phase = (Raw < 0. ? Raw + 1. : Raw) - .5;
        const double Span = FMath::Min(M.Length * .548,
            (.316 + .037 * M.Sprint - .103 * Duck) * (1. - .518 * Lateral));
        const double Hold = .5 * Span / M.Length;
        double Advance = -2. * M.Length * Phase;
        if (FMath::Abs(Phase) > Hold)
        {
            const double T = ((Phase < 0. ? Phase + 1. : Phase) - Hold) / (1. - 2. * Hold);
            const double S = Ease(.0, 1., T);
            // A cubic recovery meets both contact edges at the planted
            // velocity. Limit only the airborne overshoot when sidestepping.
            const double Return = 2. * (M.Length - Span) / (1. + (24. + 47. * Lateral) * T * (1. - T));
            Advance = Mix(-Span, Span, S) + Return * (S - T);
            const double Arc = FMath::Sin(3.14159265358979 * T);
            const double Heel = 1. - Ease(.19, .69, T);
            const double Lift = .084 + .117 * M.Run + .033 * M.Sprint;
            Clearance = Lift * Arc * Arc * (.68 + .99 * Heel)
                        * M.Move * (1. - .36 * Lateral - .39 * Duck);
            Pitch = Arc * M.Move * (12. - Heel * (31. + 33. * M.Run)) * (1. - .72 * Lateral);
        }
        Advance *= M.Move;
        const double Bias = Mix(.071 * M.Lead, .018 * M.Lead - .072 * M.Across, M.Move);
        const double Splay = .142 + .064 * Duck + .146 * Lateral * M.Move
                            + .031 * M.Focus * (1. - M.Move);
        Ankle = FVector(Side * Bias + M.Forward * Advance, Side * Splay + M.Across * Advance, 0.);
        Yaw = Side * (6. + 11. * Duck + 4. * (1. - M.Move)) + 16. * M.Across * M.Move;
        if (M.Hop > 0.)
        {
            const bool Leading = M.Lead == Side;
            const double Down = Ease(.5, -6.3, Runner.Rise);
            const double Fold = Ease(6.6, 1.2, Runner.Rise) * (1. - .85 * Down);
            const double Reach = Leading ? .176 + .134 * Fold : -.307 - .106 * Fold;
            const double X = Mix(Reach, Leading ? .192 : -.059, Down);
            const FVector Goal(X * (.62 + .38 * M.Forward), .151 * Side + X * .49 * M.Across, 0.);
            Ankle = BlendPoint(Ankle, Goal, M.Hop);
            Clearance = Mix(Clearance, (.081 + (Leading ? .178 : .244) * Fold)
                              * (1. - .77 * Down), M.Hop);
            Pitch = Mix(Pitch, Mix(Leading ? -12. : -49., Leading ? 11. : -12., Down), M.Hop);
        }
        if (M.Settle > 0.)
        {
            const bool Leading = M.Lead == Side;
            Ankle = BlendPoint(Ankle, FVector(Leading ? .144 : -.093, .184 * Side, 0.), M.Settle);
            Clearance *= 1. - M.Settle;
            Pitch *= 1. - M.Settle;
        }
        if (Body.Action.Skid > 0.)
        {
            const double W = Body.Action.Skid;
            Ankle = BlendPoint(Ankle, FVector(.516 - .075 * Side + Body.Action.Drift,
                                              .181 * Side + .019, 0.), W);
            Pitch = Mix(Pitch, 43. - 13. * Side, W);
            Yaw = Mix(Yaw, 8. * Side + 4., W);
            Roll = -2. * Side * W;
            Clearance = Mix(Clearance, .002, W);
        }
    }

    template<typename FGround>
    FTransform Plant(const FRunner& Runner, const FBody& Body, bool bMid, FGround& Ground)
    {
        const double Depth = bMid ? .080 : .082;
        double Height = 0., Along = 0., Across = 0.;
        if (Runner.Distance < 76.f && Body.Motion.Hop < .98)
        {
            const double Weight = 1. - Ease(.12, .98, Body.Motion.Hop);
            auto Sample = [&](const FVector& Offset)
            {
                return Weight * FMath::Clamp(double(Ground(Ankle + Offset)), -.317, .37);
            };
            if (bMid)
            {
                Height = Sample(FVector::ZeroVector);
            }
            else
            {
                const FRotator Facing(0., Yaw, 0.);
                const FVector Front = Facing.RotateVector(FVector::ForwardVector);
                const FVector Side = Facing.RotateVector(FVector::RightVector);
                const double Heel = Sample(-Front * .083);
                const double Toe = Sample(Front * .177);
                const double Edge = Sample(Side * .060);
                Height = Mix(Heel, Toe, .083 / .260);
                Along = FMath::Clamp((Toe - Heel) / .260, -.59, .59);
                Across = FMath::Clamp((Edge - Height) / .060, -.437, .437)
                         * (1. - Ease(.046, .105, FMath::Abs(Edge - Height)));
                const double Inclination = FMath::Atan2(Along, 1.);
                Grade = FMath::Max(FMath::Abs(Along), FMath::Abs(Across));
                const double Grip = 1. - Ease(.006, .153, Clearance);
                Pitch += Grip * FMath::RadiansToDegrees(Inclination);
                Roll -= Grip * FMath::RadiansToDegrees(FMath::Atan2(Across * FMath::Cos(Inclination), 1.));
                Height += FMath::Max(0., .177 * ((Toe - Heel) / .260 - Along))
                        + FMath::Max(0., .083 * (Along - (Toe - Heel) / .260));
            }
        }

        // Project both ends of the sole onto the support plane. The heel
        // remains planted as a boot rotates upward during a slide.
        const double P = FMath::DegreesToRadians(Pitch);
        const double R = FMath::DegreesToRadians(Roll);
        const double S = FMath::Sin(P), C = FMath::Cos(P);
        const double SR = FMath::Sin(R), CR = FMath::Cos(R);
        const double X = S - C * Along;
        const double Y = -SR * (C + S * Along) - CR * Across;
        const double Z = CR * (C + S * Along) - SR * Across;
        // A swinging knee clears a downward step rather than following
        // its surface. Blend away its influence until the next contact.
        if (Height < 0.) Height *= 1. - Ease(.0, .079, Clearance);
        Ankle.Z = Height + Clearance + Depth * Z + (bMid ? .070 : .061) * FMath::Abs(Y)
                  + FMath::Max((bMid ? .094 : .087) * X, (bMid ? -.194 : -.182) * X);
        return FTransform(FRotator(Pitch, Yaw, Roll), Ankle);
    }
};

// Ground is relative to the pilot's root and local facing. Sampling
// before emitting any part allows the hips to settle over a downslope
// foot without stretching the shin or detaching the boot.
struct FField
{
    FTransform Boot[2];

    template<typename FGround>
    void Pose(const FRunner& Runner, FBody& Body, bool bMid, FGround& Ground)
    {
        if (!Body.Motion.Active) return;
        constexpr double Reach = .948;
        double Drop = 0.;
        for (int32 I = 0; I < 2; ++I)
        {
            const double Side = I == 0 ? -1. : 1.;
            FFieldFoot Contact(Runner, Body, Side);
            Boot[I] = Contact.Plant(Runner, Body, bMid, Ground);
            const double Grade = Contact.Grade * (.047 + .124 * Body.Motion.Run);
            Drop = FMath::Max(Drop, Grade * Body.Motion.Move * (1. - Body.Duck));
            const FVector Hip = Body.Hips + FVector(0., .097 * Side, 0.);
            const FVector D = Hip - Contact.Ankle;
            if (FVector::DotProduct(D, D) > Reach * Reach && D.Z > 0.)
            {
                const double Depth = FMath::Sqrt(FMath::Max(.0, Reach * Reach - D.X * D.X - D.Y * D.Y));
                const double Gap = D.Z - Depth;
                Drop = FMath::Max(Drop, Gap * Ease(.0, .036, Gap));
            }
        }
        if (Drop > 0.)
        {
            const FVector Shift(.0, .0, -Drop);
            Body.Hips += Shift;
            const FTransform Down(Shift);
            Body.Torso = Body.Torso * Down;
            Body.Device = Body.Device * Down;
            Body.Head = Body.Head * Down;
        }
    }
};

// Six retractable jump seats, at 717 mm centres. Keep the elbow line
// narrow until the shoulders have cleared the neighbouring seat.
struct FCabin
{
    FTransform Boot[2];
    FVector Palm[2], Pole[2];
    double Weight, Tuck;

    FVector ShoulderSocket(double Side) const
    {
        return FVector(.008 + .013 * Tuck, (.213 - .022 * Tuck) * Side, .505 - .009 * Tuck);
    }

    static double Travel(double Seat)
    {
        return .408 * Ease(.143, .854, 1. - Seat);
    }

    static double Window(double Time, double Start, double Raised, double Lower, double End)
    {
        return Ease(Start, Raised, Time) - Ease(Lower, End, Time);
    }

    void Pose(const FRunner& Runner, FBody& Body)
    {
        const double Time = Runner.Time;
        const double Age = Runner.ExitAge;
        const int32 Id = FMath::Max(0, Runner.Variant);
        const int32 Style = Id & 3;
        const double Ramp = Runner.RampSide < 0.f ? -1. : 1.;
        const double Up = 1. - Sat(Runner.Seat);
        const double Stand = Ease(.305, .872, Up);
        const double Ready = Ease(.602, 1., Up);
        Tuck = 1. - Ready;
        const double Pace = Sat(Runner.Movement) * Ready;
        const double Run = FMath::Cos(Runner.Stride);
        const double Pass = FMath::Sin(Runner.Stride);
        const double Duck = Sat(Runner.Crouch) * Ready;
        const double Alert = Window(Up, .0, .231, .673, 1.);
        const double Push = Window(Up, .074, .373, .465, .877);
        const double EaseOut = Window(Up, .616, .811, .829, 1.);
        const double ReadyHands = Ease(.438, .9, Up);

        // Independent, repeatable sequences break up the rows without
        // requiring a state machine, animation assets or a random stream.
        const double Phase = 2.393 * Id;
        const double Breath = FMath::Sin((2.02 + .09 * (Id % 7)) * Time + Phase);
        const double Drift = FMath::Sin(.807 * Time + Phase);
        const double CabinShake = .22 * FMath::Sin(18.9 * Time + .37 * Id) + .34 * FMath::Cos(6.6 * Time);
        const double Cycle = FMath::Fmod(Time + 1.537 * Id + .36, 6.46 + .41 * (Id % 5));
        const double Wait = 1. - Ease(0., .396, Up);
        const double Check = Window(Cycle, .386, .931, 1.802, 2.376) * Wait;
        const double Look = Window(Cycle, .181, .634, 1.931, 2.338) * Wait;
        const double Scan = Window(Cycle, 2.997, 3.343, 4.314, 4.882) * Wait;
        const double Nod = Window(Cycle, 3.707, 3.853, 3.872, 4.103) * Wait;
        const double Across = Window(Cycle, 5.16, 5.448, 5.826, 6.267) * Wait;
        const double Touch = Window(Cycle, 1.121, 1.21, 1.243, 1.367)
                           + Window(Cycle, 1.413, 1.526, 1.553, 1.704);

        // The visual feet follow the actual hinged apron. The pilot root
        // follows the smoother trajectory used by the flight camera.
        const double X = Sat(Age / .34);
        const double Aft = 1.05 + 5.16 * X * (.39 + .61 * X);
        const double CameraDrop = 1.58 * Ease(2.34, 6.6, Aft);
        const double Apron = 1.69 / 3.21;
        const double RootZ = CameraDrop - Apron * FMath::Clamp(Aft - 2.39, 0., 3.21);
        const double Bend = Window(Age, .132, .241, .251, .335);
        const double Jump = Ease(.237, .361, Age);
        const double Spread = Ease(.205, .473, Age);
        const double Wind = Ease(.313, .481, Age);
        Weight = 1. - Ease(.366, .62, Age);

        const double Bounce = Pace * (.038 * (Run * Run - Pass * Pass) - .049);
        FVector Hips(.039 * (1. - Stand) + .039 * Push - .047 * Duck + .032 * Jump,
                     .008 * Drift * Wait + .028 * Pass * Pace - .009 * Ramp * Push,
                     .666 + .0013 * Breath - .012 * Push + .018 * EaseOut
                     + .237 * Stand + Bounce - .175 * Duck - .096 * Bend);
        Hips.Z += RootZ * (1. - Jump) + .081 * Jump;
        for (int32 I = 0; I < 2; ++I)
        {
            const bool Left = I == 0;
            const double S = Left ? -1. : 1.;
            const double Lead = S * Run;
            const double Lift = FMath::Max(.0, -S * Pass) * Pace;
            const double Rock = Ease(.079 + .068 * S, .334 + .061 * S, Up);
            const double Heel = FMath::Sin(3.14159265358979 * Rock);
            const double Reach = .331 * Lead * Pace;
            const double StepX = Mix(.462 + .038 * S, .408 + .065 * S, Rock) - Travel(Runner.Seat) + Reach;
            const double StepY = S * (.176 - .037 * Ready + .024 * Duck);
            const double Floor = CameraDrop - Apron * FMath::Clamp(Aft + StepX - 2.39, 0., 3.21);
            const double Slope = Ease(2.113, 2.666, Aft + StepX);
            const double StepZ = Floor + .082 + .012 * Slope + .028 * Heel + Lift * (.201 - .094 * Lead);
            const double Point = Lift * (-29. + 37. * Lead) - 6. * Heel - 27.77 * Slope;
            const FVector Toe(StepX, StepY, StepZ);
            const FVector Kick = S == Ramp ? FVector(-.524, .184 * S, .342) : FVector(.054, .243 * S, .454);
            const FRotator Angle(Mix(Point, S == Ramp ? -49. : -21., Jump), S * (8. - 5. * Pace), 0.);
            Boot[I] = FTransform(Angle, BlendPoint(Toe, Kick, Jump));

            // Keep a finite knee bend on the leading foot as the apron
            // falls away. A smooth bound avoids a snap at full extension.
            const FVector Offset = Boot[I].GetTranslation() - Hips - FVector(.0, .097 * S, .0);
            const double Arc = FMath::Sqrt(FMath::Max(.01, .839 * .839 - Offset.X * Offset.X - Offset.Y * Offset.Y));
            const double Limit = Boot[I].GetTranslation().Z + Arc;
            const double Gap = Hips.Z - Limit;
            Hips.Z -= .5 * (Gap + FMath::Sqrt(Gap * Gap + .00049));
        }
        const double BendSeat = -15. - 1.54 * Style - 1.2 * Breath - 4.3 * Check;
        const double BendRun = -11. - 13. * Pace - 15. * Duck + 2.4 * Pass * Pace;
        const double Lean = Mix(Mix(BendSeat, BendRun, Stand) - 24.7 * Push + 3.5 * EaseOut - 8. * Bend,
                                -48. - 9. * Wind, Jump);
        const double Twist = (Ramp * (5.3 * Scan - 3. * Across + 6. * Alert) + 1.7 * Drift * Wait)
                           + (10.4 * Pace * Run + 1.17 * (Style - 1.5) * Check) * (1. - Jump);
        const double Sway = .79 * Breath + .6 * CabinShake + 1.9 * Ramp * Push + 4.1 * Pass * Pace;
        const FTransform Torso(FRotator(Lean, Twist, Sway), Hips);

        constexpr double Gaze[] = {-27., -18., 3., -7.};
        constexpr double Turn[] = {-11., 9., -5., 8.};
        const double Pitch = -3.2 + 1.3 * Breath + 1.11 * CabinShake - 7.7 * Nod
                           + Gaze[Style] * Look - 9. * Push - 4. * Duck - 18. * Jump;
        const double Yaw = Ramp * (39. * Scan - 24. * Across + 36. * Alert)
                         + 7.2 * Drift * Wait + Turn[Style] * Check + .16 * Twist;
        const double Tilt = .31 * Sway - 2.4 * Drift * Wait + Check * Turn[Style] * .61;
        const FTransform Head(FRotator(Pitch, Yaw, Tilt), Torso.TransformPosition(FVector(.012, 0., .595)));

        for (int32 I = 0; I < 2; ++I)
        {
            const bool Left = I == 0;
            const double S = Left ? -1. : 1.;
            const double Lead = S * Run;
            const FVector Toe = Boot[I].GetTranslation();

            const FVector Pump = Torso.TransformPosition(FVector(.145 + .065 * Pace - .286 * Lead * Pace,
                S * (.274 - .055 * Pace * Lead), -.044 + .259 * Pace - .151 * Lead * Pace));
            FVector Hand = Pump;
            double Read = 0.;
            if (ReadyHands < 1.)
            {
                // First plant the glove on the knee, then drive the opposite
                // arm forward as the weight passes over the leading shoe.
                const FVector Hip = Hips + FVector(0., .097 * S, 0.);
                const FVector Knee = Joint(Hip, Toe, FVector(1., S * .165, 0.), .44, .414);
                const FVector Press = Knee + FVector(-.054, -.012 * S, .142);
                Hand = Press + FVector(.017 * S + .009 * Drift, -.017 * S + .009 * Breath,
                                       .016 + .005 * Breath + .007 * Drift * S);

                const double Arc = FMath::Sin(3.14159265358979 * Check);
                if (Check > 0.)
                {
                    if (Style == 0)
                    {
                        if (Left)
                        {
                            const FVector Cuff = Torso.TransformPosition(FVector(.424, -.012, .359 + .007 * Breath));
                            Hand = BlendPoint(Hand, Cuff, Check) + FVector(.079 * Arc, 0., 0.);
                            Read = Check;
                        }
                        else
                        {
                            // Test the left cuff screen twice, accounting for
                            // the current elbow position and forearm direction.
                            const FVector Shoulder = Torso.TransformPosition(ShoulderSocket(-1.));
                            const FVector JointL = Joint(Shoulder, Palm[0], Pole[0], .308, .343);
                            const FTransform Cuff = Segment(JointL, Palm[0], .343);
                            const FVector Key = Cuff.TransformPosition(FVector(.163 - .033 * Touch, .009, -.238));
                            const double Tap = Window(Cycle, .748, 1.105, 1.698, 2.053) * Wait;
                            Hand = BlendPoint(Hand, Key, Tap) + FVector(.105 * FMath::Sin(3.14159265358979 * Tap), 0., 0.);
                            Read = Tap;
                        }
                    }
                    else if (Style == 1 && !Left)
                    {
                        Hand = BlendPoint(Hand, Torso.TransformPosition(FVector(.262 + .022 * Touch, .131,
                                                                               .427 - .063 * Touch)), Check)
                             + FVector(.076 * Arc, .003 * Check, 0.);
                    }
                    else if (Style == 2 && Left)
                    {
                        const double Sweep = Ease(.911, 1.751, Cycle);
                        Hand = BlendPoint(Hand, Head.TransformPosition(FVector(.221, .044 - .159 * Sweep, .142)), Check)
                             + FVector(.174, -.019, .025) * Arc;
                    }
                    else if (Style == 3 && !Left)
                    {
                        Hand = BlendPoint(Hand, Head.TransformPosition(FVector(.048, .216 - .013 * Touch, .129)), Check)
                             + FVector(.192, .012, .024) * Arc;
                    }
                }
                Hand = BlendPoint(Hand, Press, Ease(.0, .391, Up) * (1. - .83 * Check));
                Hand = BlendPoint(Hand, Pump, ReadyHands);
            }
            const FVector ReachOut(.274 + .098 * S * Ramp - .091 * Wind, S * (.449 + .255 * Wind), .485 + .054 * S);
            Hand = BlendPoint(Hand, Hips + ReachOut, Spread)
                 + FVector(.303, .149 * S, -.064) * FMath::Sin(3.14159265358979 * Spread);
            Palm[I] = Weight >= 1. ? Hand : BlendPoint(Body.Hand(Runner, S), Hand, Weight);
            // In the sagittal plane this hint is perpendicular to the
            // shoulder-hand line, including when a hand crosses the visor.
            const FVector D = Hand - Torso.TransformPosition(ShoulderSocket(S));
            const double Width = .013 + .92 * FMath::Max(.0, -S * D.Y) - (Style == 3 ? .011 * Check : 0.);
            const double Fan = Ease(.217, .872, Spread);
            Pole[I] = FVector::CrossProduct(FVector(-S * Fan, 1. - Fan, .38 * S * Fan), D);
            Pole[I].Y += S * Width * (1. - Fan);
            if (Read > 0.)
            {
                const FVector CuffBend(Left ? .202 : .177, .044 * S, -.239);
                Pole[I] = BlendPoint(Pole[I], Torso.TransformVector(CuffBend), Read);
            }
        }
        Body.bHolding = false;
        Body.Hips = BlendPoint(Body.Hips, Hips, Weight);
        Body.Torso = Between(Body.Torso, Torso, Weight);
        Body.Head = Between(Body.Head, Head, Weight);
    }
};

inline const TCHAR* RunnerPart(int32 Part, bool bMid, int32 Variant)
{
    static const TCHAR* const Parts[][2] = {
        { TEXT("suit_runner_upper"), TEXT("suit_runner_upper_mid") },
        { TEXT("suit_runner_arm"), TEXT("suit_runner_arm_mid") },
        { TEXT("suit_runner_thigh"), TEXT("suit_runner_thigh_mid") },
        { TEXT("suit_runner_shin"), TEXT("suit_runner_shin_mid") },
        { TEXT("suit_runner_boot"), TEXT("suit_runner_boot_mid") },
        { TEXT("suit_runner_torso0"), TEXT("suit_runner_torso0_mid") },
        { TEXT("suit_runner_torso1"), TEXT("suit_runner_torso1_mid") },
        { TEXT("suit_runner_torso2"), TEXT("suit_runner_torso2_mid") },
        { TEXT("suit_runner_torso3"), TEXT("suit_runner_torso3_mid") },
        { TEXT("suit_runner_torso4"), TEXT("suit_runner_torso4_mid") },
        { TEXT("suit_runner_torso5"), TEXT("suit_runner_torso5_mid") },
        { TEXT("suit_runner_torso6"), TEXT("suit_runner_torso6_mid") },
        { TEXT("suit_runner_torso7"), TEXT("suit_runner_torso7_mid") },
        { TEXT("suit_runner_helmet0"), TEXT("suit_runner_helmet0_mid") },
        { TEXT("suit_runner_helmet1"), TEXT("suit_runner_helmet1_mid") },
        { TEXT("suit_runner_helmet2"), TEXT("suit_runner_helmet2_mid") },
        { TEXT("suit_runner_helmet3"), TEXT("suit_runner_helmet3_mid") },
        { TEXT("suit_runner_helmet4"), TEXT("suit_runner_helmet4_mid") },
        { TEXT("suit_runner_helmet5"), TEXT("suit_runner_helmet5_mid") },
        { TEXT("suit_runner_helmet6"), TEXT("suit_runner_helmet6_mid") },
        { TEXT("suit_runner_helmet7"), TEXT("suit_runner_helmet7_mid") },
        { TEXT("suit_runner_upper1"), TEXT("suit_runner_upper1_mid") },
        { TEXT("suit_runner_arm1"), TEXT("suit_runner_arm1_mid") },
        { TEXT("suit_runner_upper2"), TEXT("suit_runner_upper2_mid") },
        { TEXT("suit_runner_arm2"), TEXT("suit_runner_arm2_mid") },
        { TEXT("suit_runner_upper3"), TEXT("suit_runner_upper3_mid") },
        { TEXT("suit_runner_arm3"), TEXT("suit_runner_arm3_mid") },
        { TEXT("suit_runner_thigh1"), TEXT("suit_runner_thigh1_mid") },
        { TEXT("suit_runner_shin1"), TEXT("suit_runner_shin1_mid") }
    };
    // A shuffled helmet index gives every pilot in a 64-person roster
    // a distinct pairing, without creating any extra mesh instances.
    const int32 Kit = Variant & 7;
    const int32 Family = Variant & 3;
    int32 Index = Part;
    if (Part == 5)
        Index = 5 + Kit;
    else if (Part == 9)
        Index = 13 + ((3 * Kit + ((Variant & 63) >> 3)) & 7);
    else if (Part < 2 && Family > 0)
        Index = 21 + 2 * (Family - 1) + Part;
    else if ((Part == 2 || Part == 3) && ((Kit + 2) & 4))
        Index = 27 + (Part - 2);
    return Parts[Index][bMid ? 1 : 0];
}
} // namespace Detail

// With Seat running linearly from 1 to 0 in .75 s, move the seated
// origin this many metres along its original forward axis. The feet
// counter that movement while the hips rise away from the cushion.
inline double SeatTravel(double Seat)
{
    return Detail::FCabin::Travel(Seat);
}

inline FVector RunnerLine(const FRunner& Runner, bool bLeft)
{
    return Detail::FBody(Runner).Riser(Runner, bLeft ? -1. : 1.);
}

template<typename FGround>
inline FVector RunnerOutlet(const FRunner& Runner, FGround&& Ground)
{
    Detail::FBody Body(Runner);
    Detail::FField Field;
    Field.Pose(Runner, Body, Runner.Distance > 25.f, Ground);
    return Body.Device.TransformPosition(Detail::Outlet(Runner.Gear));
}

inline FVector RunnerOutlet(const FRunner& Runner)
{
    return RunnerOutlet(Runner, [](const FVector&) { return 0.; });
}

// Vehicle-local meters. The grips share the vehicle's animated yoke pivot.
// The shoulders stay fixed to the seat as the wrists follow the steering.
template<typename FEmit>
inline void Cockpit(int32 Kind, double Steer, FEmit&& Emit)
{
    const bool bBoat = Kind == 1;
    const bool bJet = Kind == 2;
    const FVector Eye = bJet ? FVector(2.234, 0., 2.021)
                      : bBoat ? FVector(-.864, 0., 1.751) : FVector(-.165, 0., 1.603);
    const FVector Pivot = bJet ? FVector::ZeroVector
                        : bBoat ? FVector(-.326, 0., 1.266) : FVector(.334, 0., 1.169);
    const double Roll = FMath::Clamp(Steer, -1., 1.) * (bJet ? 0. : bBoat ? 60. : 35.);
    const FTransform Control(FRotator(0., 0., Roll), Pivot);
    for (int32 I = 0; I < 2; ++I)
    {
        const double Side = I == 0 ? -1. : 1.;
        const FVector Center = bJet ? FVector(2.461, .465 * Side, 1.440)
                             : bBoat ? FVector(-.008, .173 * Side, .059)
                                     : FVector(-.011, .183 * Side, .052);
        const FRotator Grip = bJet ? FRotator(28., -6. * Side, 12. * Side + 4. * Steer)
                            : bBoat ? FRotator(2., 0., -19. * Side)
                                    : FRotator(7., 0., -10. * Side);
        const FVector Palm(.080, (bJet ? -.082 : -.061) * Side, 0.);
        const FTransform Hand = FTransform(Grip, Center - Grip.RotateVector(Palm)) * Control;
        const FVector Wrist = Hand.GetTranslation();
        const FVector Shoulder = Eye + FVector(bJet ? -.174 : -.129, .235 * Side, -.216);
        const FVector Elbow = Detail::Joint(Shoulder, Wrist, FVector(-.32, .56 * Side, -1.), .308, .354);
        FRotator Sleeve = (Wrist - Elbow).Rotation();
        Sleeve.Roll = -.18 * Roll - Side * 11.;
        const double Stretch = FMath::Clamp((Wrist - Elbow).Size() / .466, .74, 1.);
        Emit(Detail::RunnerPart(0, false, 0), Detail::Segment(Shoulder, Elbow, .308));
        Emit(I == 0 ? TEXT("suit_arm_l") : TEXT("suit_arm_r"),
             FTransform(Sleeve, Wrist, FVector(Stretch, 1., 1.)));
        const TCHAR* Glove = bJet ? (I == 0 ? TEXT("suit_stick_l") : TEXT("suit_stick_r"))
                                  : (I == 0 ? TEXT("suit_drive_l") : TEXT("suit_drive_r"));
        Emit(Glove, Hand);

        const double Depth = bBoat ? .783 : bJet ? .831 : .743;
        const FVector Hip = Eye + FVector(bJet ? -.124 : -.093, .102 * Side, -.677);
        const FVector Knee = Eye + FVector((bJet ? .276 : .329) - .016 * Steer * Side,
                                            (bJet ? .216 : .138) * Side, -Depth - .012 * Side * Steer);
        Emit(Detail::RunnerPart(2, false, 0), Detail::Segment(Hip, Knee, .440));
        Emit(Detail::RunnerPart(3, false, 0), Detail::Segment(Knee, Knee + FVector(.184, 0., -.373), .414));
    }
}

template<typename FGround, typename FEmit>
inline void Competitor(const FRunner& Runner, FGround&& Ground, FEmit&& Emit)
{
    using namespace Detail;
    const bool bMid = Runner.Distance > 25.f;
    const bool bGlide = Runner.Canopy > .05f;
    const bool bTravel = Runner.Distance > 105.f && Runner.Distance <= 180.f && FGait::Eligible(Runner);
    if (!bTravel && Runner.Distance > (bGlide ? 145.f : 105.f) && Runner.Eliminated <= 0.f)
    {
        // The airborne silhouettes stay distinct after line rendering ends.
        // Each far competitor takes a single transform and one mesh instance.
        static const TCHAR* const Distant[] = {
            TEXT("suit_far"), TEXT("suit_far1"), TEXT("suit_far2"), TEXT("suit_far3")
        };
        const bool bDive = Runner.Air > .5f && !bGlide;
        const TCHAR* Name = bGlide ? TEXT("suit_far_glide") :
                            bDive ? TEXT("suit_far_dive") : Distant[Runner.Variant & 3];
        const double Pace = Sat(Runner.Movement) * (1. - Sat(Runner.Air));
        const double Dip = .043 * Pace * (1. + FMath::Cos(2. * Runner.Stride));
        const double Tilt = bDive ? -58. : 0.;
        const double Height = 1. - Sat(Runner.Crouch) * .295;
        const double Z = .925 * Height - Dip - .532 * Sat(Runner.Wet);
        const FTransform Pivot(FVector(0., 0., -.925));
        Emit(Name, Pivot * FTransform(FRotator(Tilt, 0., 3. * Pace * FMath::Sin(Runner.Stride)),
                                      FVector(0., 0., Z), FVector(1., 1., Height)));
        return;
    }
    FBody Body(Runner);
    const bool bCabin = Runner.Cabin > .5f && Runner.Canopy <= 0.f &&
                        Runner.Eliminated <= 0.f && Runner.ExitAge < .62f;
    FCabin Cabin;
    if (bCabin)
    {
        Cabin.Pose(Runner, Body);
    }
    FField Field;
    Field.Pose(Runner, Body, bMid, Ground);
    if (bTravel)
    {
        // Keep the cadence, lean and foot timing when the kneepads are
        // smaller than a pixel. The upper silhouette includes a single
        // integrated pair of arms, leaving just three poses per pilot.
        static const TCHAR* const Travel[] = {
            TEXT("suit_far_travel0"), TEXT("suit_far_travel1"),
            TEXT("suit_far_travel2"), TEXT("suit_far_travel3")
        };
        Emit(Travel[Runner.Variant & 3], Body.Torso);
        for (int32 I = 0; I < 2; ++I)
        {
            const FVector Hip = Body.Hips + FVector(0., I == 0 ? -.097 : .097, 0.);
            const FVector Foot = Field.Boot[I].GetTranslation();
            const double Span = FMath::Max(.01, (Foot - Hip).Size());
            const FTransform Axis = Segment(Hip, Foot, Span);
            const FTransform Fit(FRotator::ZeroRotator, FVector::ZeroVector,
                                 FVector(1., 1., FMath::Max(.37, Span / .824)));
            Emit(TEXT("suit_far_stride"), Fit * Axis);
        }
        return;
    }
    auto Piece = [&](int32 Id, const FTransform& Pose)
    {
        Emit(RunnerPart(Id, bMid, Runner.Variant), Pose * Body.Knockdown);
    };
    Piece(5, Body.Torso);
    Piece(9, Body.Head);
    if (!bMid)
    {
        static const TCHAR* const Digits[] = {
            TEXT("suit_bib0"), TEXT("suit_bib1"), TEXT("suit_bib2"), TEXT("suit_bib3"), TEXT("suit_bib4"),
            TEXT("suit_bib5"), TEXT("suit_bib6"), TEXT("suit_bib7"), TEXT("suit_bib8"), TEXT("suit_bib9")
        };
        // Spread consecutive seats across the field while keeping IDs unique.
        const int32 Bib = 1 + (17 * (FMath::Max(Runner.Variant, 0) % 97) + 6) % 97;
        const FTransform Vest = Body.Torso * Body.Knockdown;
        for (int32 I = 0; I < 2; ++I)
        {
            const double Side = I == 0 ? 1. : -1.;
            const TCHAR* Digit = Digits[I == 0 ? Bib / 10 : Bib % 10];
            const FTransform Chest(FVector(.1863, .023 * Side, .403));
            const FTransform Pack(FRotator(0., 180., 0.), FVector(-.2765, -.026 * Side, .407),
                                  FVector(1., 1.13, 1.17));
            Emit(Digit, Chest * Vest);
            Emit(Digit, Pack * Vest);
        }
    }
    if (Body.bHolding && Body.Fall < .42)
    {
        Emit(GearMesh(Runner.Gear), Body.Device * Body.Knockdown);
    }
    for (int32 Leg = 0; Leg != 2; ++Leg)
    {
        const double Side = Leg == 0 ? -1. : 1.;
        FTransform Boot;
        if (Body.Motion.Active)
        {
            Boot = Field.Boot[Leg];
        }
        else
        {
            const double Forward = Side * FMath::Cos(Runner.Stride);
            const double Swing = FMath::Max(0., -Side * FMath::Sin(Runner.Stride));
            const double Lift = Body.Pace * Swing;
            const double Step = Body.Pace * Forward * (.339 - .133 * Body.Duck);
            const double Splay = .153 + .062 * Body.Duck;
            double Toe = Lift * (-23. + 33. * Forward) - 43. * Body.Dive - 17. * Body.Chute;
            double Out = Side * (6. + 14. * Body.Duck);
            double Roll = 0.;
            FVector Travel = FRotator(0., Runner.TravelYaw, 0.).RotateVector(FVector(Step, 0., 0.));
            Travel.Y = FMath::Clamp(.53 * Travel.Y, -.082, .082);
            FVector Legacy = FVector(Side * (.068 + .062 * Body.Duck), Side * Splay,
                                     .082 + Lift * (.214 - .104 * Forward)) + Travel;
            Legacy = BlendPoint(Legacy, FVector(-.651, .251 * Side, .512 + Side * .084), Body.Dive);
            Legacy = BlendPoint(Legacy, FVector(.315 + .093 * Side, .208 * Side, .279 + .044 * Side), Body.Chute);
            Legacy = BlendPoint(Legacy, FVector(.467 + .038 * Side, .176 * Side, .081), Body.Seat);
            Legacy = BlendPoint(Legacy, FVector(-.431 - .113 * Forward, .206 * Side, -.21 + .087 * Forward), Body.Wet);
            Legacy = BlendPoint(Legacy, FVector(.152 - .162 * Side, .251 * Side, .185), Body.Fall);
            Body.Action.Foot(Side, Legacy, Toe, Out, Roll);
            Boot = FTransform(FRotator(Toe, Out, Roll), Legacy);
            if (bCabin)
                Boot = Between(Boot, Cabin.Boot[Leg], Cabin.Weight);
        }
        const FVector Ankle = Boot.GetTranslation();
        const FVector Hip = Body.Hips + FVector(0., .097 * Side, 0.);
        FVector Bend(1., Side * (.165 + .33 * Body.Duck), 0.);
        if (Body.Action.Skid > 0.)
        {
            Bend = BlendPoint(Bend, FVector(.33, Side * .113, 1.), Body.Action.Skid);
        }
        if (Body.Motion.Active)
            Bend.Y += .31 * Body.Motion.Across * Body.Motion.Move;
        const double Scale = Body.Motion.Active
            ? FMath::Clamp(((Ankle - Hip).Size() + .004) / .854, 1., 1.142) : 1.;
        const FVector Knee = Joint(Hip, Ankle, Bend, .440 * Scale, .414 * Scale);
        Piece(2, Segment(Hip, Knee, .440));
        Piece(3, Segment(Knee, Ankle, .414));
        Piece(4, Boot);

        const FVector Socket = bCabin ? Cabin.ShoulderSocket(Side) : FVector(.008, .213 * Side, .505);
        const FVector Shoulder = Body.Torso.TransformPosition(Socket);
        const FVector Glove = bCabin ? Cabin.Palm[Leg] : Body.Hand(Runner, Side);
        FVector Pole(-.38 - .52 * Body.Chute, Side * (.63 + .43 * Body.Flight), -1.22 + Body.Flight);
        if (bCabin)
        {
            Pole = BlendPoint(Pole, Cabin.Pole[Leg], Cabin.Weight);
        }
        if (Body.Motion.Active)
        {
            Pole.Y += Side * (.26 * Body.Motion.Hop + .31 * Body.Duck + .18 * Body.Action.Absorb);
            Pole.X += .18 * Body.Motion.Swing * Side;
        }
        const double Arm = Body.Motion.Active
            ? FMath::Clamp(((Shoulder - Glove).Size() + .014) / .651, 1., 1.134) : 1.;
        FVector Elbow = Joint(Shoulder, Glove, Pole, .308 * Arm, .343 * Arm);
        if (Body.bHolding && Runner.Gear == 4 && Leg == 1)
        {
            Elbow = BlendPoint(Body.Device.TransformPosition(LoopElbow()), Elbow, Ease(.0, .35, Body.Fall));
        }
        Piece(0, Segment(Shoulder, Elbow, .308));
        Piece(1, Segment(Elbow, Glove, .343));
    }
}

template<typename FEmit>
inline void Competitor(const FRunner& Runner, FEmit&& Emit)
{
    Competitor(Runner, [](const FVector&) { return 0.; }, Emit);
}
} // namespace SuitPoses
