#pragma once
#include "ArmPose.inl"

enum class EGearPose : uint8
{
    Fall, Chute, Swim, Throw, Med, Plate, Vault, Radio, Glasses
};

struct FGearState
{
    EGearPose Mode = EGearPose::Fall;
    float Time = 0.f;       // game seconds
    float Phase = 0.f;      // normalized 0..1, finite actions only. Throw releases at .62
    float Blend = 1.f;      // smoothed 0 hidden .. 1 visible. Glasses accepts linear 0..1
    float Forward = 0.f;    // -1..1
    float Side = 0.f;       // -1..1
    float LookX = 0.f;      // -1..1 turn velocity
    float LookY = 0.f;      // -1..1 turn velocity, positive up
    float Step = 0.f;       // swim stroke radians, PI per arm
    float ThrowHold = 0.f;  // seconds spent at Phase=.301 to .34, retained through release
    bool ShortThrow = false; // underhand release, same .62 event
};

inline const TCHAR* GearModel(EGearPose Mode,int32 Part)
{
    // Section order matches FArmPose. Hidden slots return null.
    static const TCHAR* const Rows[][5] = {
        {nullptr,nullptr,nullptr,TEXT("ArmFallL"),TEXT("ArmFallR")},
        {nullptr,nullptr,nullptr,TEXT("ArmChuteL"),TEXT("ArmChuteR")},
        {nullptr,nullptr,nullptr,TEXT("ArmFallL"),TEXT("ArmFallR")},
        {TEXT("ArmFrag"),TEXT("ArmReleaseR"),nullptr,TEXT("ArmThrowL"),TEXT("ArmThrowR")},
        {TEXT("ArmMed"),TEXT("ArmWrapR"),nullptr,TEXT("ArmWrapL"),TEXT("ArmMedR")},
        {TEXT("ArmPlate"),nullptr,nullptr,TEXT("ArmPlateL"),TEXT("ArmPlateR")},
        {nullptr,nullptr,nullptr,TEXT("ArmFallL"),TEXT("ArmFallR")},
        {TEXT("ArmRadioSet"),TEXT("ArmRadioPTT"),TEXT("ArmRadioThumb"),TEXT("ArmRadioL"),TEXT("ArmRadioR")},
        {TEXT("ArmGlassBody"),TEXT("ArmGlassRing"),TEXT("ArmGlassIndex"),TEXT("ArmGlassL"),TEXT("ArmGlassR")}
    };
    return Rows[FMath::Clamp(int32(Mode),0,8)][FMath::Clamp(Part,0,4)];
}

inline FArmPose GearPose(const FGearState& S)
{
    const FTransform Hide(FRotator::ZeroRotator,FVector(0,0,-200));
    using BWArmAnim::Ease;
    using BWArmAnim::Arc;
    FArmPose Pose{Hide,Hide,Hide,Hide,Hide,FVector::ZeroVector,FVector::ZeroVector,FVector::ZeroVector,0.f};

    const float T=FMath::Clamp(S.Phase,0.f,1.f);
    const float Away=1.f-FMath::Clamp(S.Blend,0.f,1.f);
    const float Breath=FMath::Sin(2.382f*S.Time);
    const FVector Offset(-5.f*Away,-1.34f*S.LookX,-42.f*Away-1.6f*S.LookY+.36f*Breath);

    if (S.Mode==EGearPose::Throw)
    {
        const float Present=Ease(T,0.f,.215f);
        const float Tuck=Arc(T,.137f,.249f,.343f);
        const float Flick=Arc(T,.62f,.686f,.792f);
        const float Point=Ease(T,.052f,.34f)-Ease(T,.477f,.691f);
        const float Extend=Arc(T,.212f,.483f,.696f);
        FVector Support(21.f+6.f*Point+17.f*Extend-7.f*Tuck,
                        -21.f+10.f*Point-3.f*Extend+2.747f*Tuck,
                        -34.f+24.f*Point+2.f*Extend+7.f*Tuck);
        Support.Y-=.922f*Arc(T,.238f,.276f,.336f);
        FRotator Reach(13.f*Point-18.f*Extend+24.f*Tuck,28.f*Point-18.f*Extend+16.f*Tuck,22.f*Point+13.f*Extend-29.f*Tuck);
        FVector P;
        FRotator R;
        if (S.ShortThrow)
        {
            // A lower, palm-up sweep. The first 34 percent is shared so the
            // player can still change the throw while lining it up.
            const float Draw=Ease(T,.34f,.452f);
            const float Swing=Ease(T,.452f,.689f);
            const float Finish=Ease(T,.641f,.832f);
            const float Stow=Ease(T,.741f,.976f);
            const float Scoop=Arc(T,.351f,.482f,.607f);
            P=FVector(22.f+8.f*Present-11.f*Draw+34.f*Swing-29.f*Stow,
                      16.f-7.f*Present-3.1f*Tuck+5.f*Draw-13.f*Swing+5.f*Finish+15.f*Stow,
                      -28.f+22.5f*Present-12.f*Draw-3.5f*Scoop+16.f*Swing-14.f*Finish-26.f*Stow);
            R=FRotator(-14.f+25.f*Present-24.f*Draw+35.f*Swing-31.f*Finish,
                       -6.f-13.f*Present+13.f*Draw-13.f*Swing+9.f*Finish,
                       12.f-20.f*Present-10.f*Tuck+43.f*Draw+34.f*Swing-46.f*Finish);
            const float Brace=Arc(T,.34f,.458f,.634f);
            Support+=FVector(-4.3f,-3.6f,-2.1f)*Brace;
            Reach+=FRotator(7.f,-4.f,13.f)*Brace;
        }
        else
        {
            const float Draw=Ease(T,.34f,.489f);
            const float Sling=Ease(T,.482f,.688f);
            const float Finish=Ease(T,.623f,.817f);
            const float Stow=Ease(T,.746f,.984f);
            P=FVector(22.f+8.f*Present-14.f*Draw+34.f*Sling-20.f*Stow,
                      16.f-7.f*Present-3.1f*Tuck+18.f*Draw-25.f*Sling-3.f*Finish+18.f*Stow,
                      -28.f+22.5f*Present+11.f*Draw+5.f*Arc(T,.443f,.561f,.663f)-17.f*Finish-28.f*Stow);
            R=FRotator(-14.f+25.f*Present+18.f*Draw-26.f*Sling-19.f*Finish,
                       -6.f-13.f*Present+32.f*Draw-27.f*Sling-14.f*Finish,
                       12.f-20.f*Present-10.f*Tuck+14.f*Draw-14.f*Sling);
        }
        // While choosing a target, ease the prop out of the sightline and
        // measure with the support hand. Preserve the final hold duration
        // through release so even a momentary hold can blend into either arc.
        const float Dwell=FMath::Max(S.ThrowHold,0.f);
        const float Ready=Ease(Dwell,0.f,.261f)*Ease(T,.271f,.301f)*(1.f-Ease(T,.34f,.476f));
        if (Ready>0.f)
        {
            const float Float=FMath::Sin(2.383f*S.Time+.411f);
            const float Rock=FMath::Sin(1.47f*S.Time+.176f*Breath);
            const float Flex=FMath::Sin(5.974f*S.Time+.214f*Rock);
            const float Adjust=Arc(Dwell,.071f,.233f,.497f)+Arc(Dwell,3.126f,3.371f,3.859f);
            const float Lag=FMath::Clamp(S.LookX,-1.f,1.f);
            const float Lift=FMath::Clamp(S.LookY,-1.f,1.f);
            const FVector Seat(31.736f+.41f*Rock-.67f*Adjust,10.433f+.21f*Flex+.68f*Adjust,
                               -7.42f+.274f*Float+.65f*Adjust);
            const FRotator Angle(11.6f+1.16f*Float+3.7f*Adjust-.612f*Lift,
                                 -26.f+.94f*Rock-2.f*Adjust-1.33f*Lag,-7.f+.72f*Flex-5.31f*Adjust);
            const FVector Guide(34.f+.48f*Float+1.17f*Adjust,-11.4f-.39f*Rock-.96f*Lag,
                                -8.6f-.237f*Flex+.31f*Adjust-.574f*Lift);
            const FRotator Direct(10.f+.82f*Rock-.77f*Lift,8.f+1.34f*Float-.84f*Lag,34.f+2.f*Flex+5.14f*Adjust);
            P+=(Seat-P)*Ready;
            R+=(Angle-R)*Ready;
            Support+=(Guide-Support)*Ready;
            Reach+=(Direct-Reach)*Ready;
        }
        P+=Offset;
        Pose.Muzzle=P;
        if (T<.62f)
        {
            Pose.Body=Pose.Right=FTransform(R,P);
        }
        else
        {
            Pose.Mag=FTransform(R+FRotator(-11.f*Flick,-3.f*Ease(T,.623f,.817f),-14.f*Ease(T,.623f,.817f)),P);
        }
        Pose.Left=FTransform(Reach,Offset+Support);
    }
    else if (S.Mode==EGearPose::Med)
    {
        // A brief glance at the dressing pack, then draw the compression band tight.
        const float Show=Ease(T,.012f,.177f)-Ease(T,.219f,.367f);
        const float Unpack=Arc(T,.139f,.236f,.318f);
        const FVector P=Offset+FVector(24.f+8.f*Show-2.f*Unpack,21.f-15.f*Show-3.1f*Unpack,-32.f+27.f*Show);
        const FRotator R(27.f+15.f*Show,-24.f-31.f*Show-5.3f*Unpack,-13.f-2.4f*Unpack);
        if (T<.37f) Pose.Right=Pose.Body=FTransform(R,P);
        const float Raise=Ease(T,.262f,.504f)-Ease(T,.803f,.987f);
        const float Tighten=Arc(T,.468f,.59f,.682f)+.72f*Arc(T,.674f,.746f,.854f);
        const float Twist=Arc(T,.483f,.579f,.716f)+.71f*Arc(T,.701f,.774f,.868f);
        const float Set=Ease(T,.272f,.495f)-Ease(T,.793f,.933f);
        const float Grip=Arc(T,.397f,.496f,.613f)+.59f*Arc(T,.599f,.686f,.774f);
        const float Out=Ease(T,.734f,.914f);
        if (T>.256f)
        {
            Pose.Left=FTransform(FRotator(2.f-8.f*Raise+2.7f*Tighten,22.f+29.f*Raise+5.f*Twist,4.f-13.f*Raise-8.f*Tighten),
                                 Offset+FVector(27.f+13.f*Raise-1.f*Tighten,-15.f+24.5f*Raise-1.6f*Twist,-43.f+33.2f*Raise-1.2f*Tighten));
            const FTransform Contact(FRotator(91.f-4.f*Grip,2.1f*Tighten,0),FVector(-17.2f-1.13f*Tighten,7.f*Out,8.48f+2.f*(1.f-Set)+.34f*Grip));
            const FTransform Sweep(FRotator(0,0,9.f+32.f*Grip-23.f*Twist+57.f*Out),FVector::ZeroVector);
            Pose.Mag=Contact*Sweep*Pose.Left;
        }
    }
    else if (S.Mode==EGearPose::Plate)
    {
        const float Raise=Ease(T,.015f,.382f);
        const float Level=Ease(T,.128f,.502f);
        const float LineUp=Ease(T,.293f,.645f);
        const float Insert=Ease(T,.594f,.912f);
        const float Correct=Arc(T,.513f,.641f,.764f);
        const float Settle=Arc(T,.822f,.877f,.967f);
        const FVector P=Offset+FVector(26.f+8.f*Raise-7.5f*LineUp-11.f*Insert,
                                        10.f-8.f*Level-2.f*LineUp-.7f*Correct,
                                        -42.f+32.8f*Raise+3.2f*LineUp-35.f*Insert+2.f*Correct+2.4f*Settle);
        const FRotator R(37.f+29.f*Level+17.f*LineUp+6.f*Insert+1.7f*Correct,
                         -21.f+14.f*Level+8.f*LineUp+5.f*Insert,
                         -7.f+8.f*Level+3.f*Correct);
        Pose.Left=Pose.Right=Pose.Body=FTransform(R,P);
    }
    else if (S.Mode==EGearPose::Radio)
    {
        // Draw the set, confirm a channel and close the transmit switch for the call.
        // T is linear across the 1.31 second interaction. The switch closes at .33
        // and stays fully seated until .61. The right thumb taps first.
        const float Show=Ease(T,.009f,.212f)-Ease(T,.756f,.991f);
        const float Up=Ease(T,.026f,.183f)-Ease(T,.788f,.993f);
        const float Call=Ease(T,.269f,.433f)-Ease(T,.581f,.774f);
        const float Press=Ease(T,.293f,.33f)-Ease(T,.61f,.657f);
        const float Contact=Ease(T,.136f,.287f)-Ease(T,.659f,.805f);
        const float In=Ease(T,.061f,.247f)-Ease(T,.297f,.59f);
        const float Fold=Ease(T,.091f,.213f)-Ease(T,.312f,.521f);
        const float Select=Ease(T,.206f,.247f)-Ease(T,.274f,.324f);
        const float Twist=Arc(T,.161f,.238f,.352f)-.86f*Arc(T,.566f,.727f,.871f);
        const float Tap=Arc(T,.317f,.341f,.406f)-.67f*Arc(T,.609f,.643f,.71f);
        const FVector P=Offset+FVector(22.f+11.8f*Show-8.3f*Call+.31f*Select-.29f*Tap,
                                      -17.3f+13.8f*Show-5.8f*Call+.27f*Tap+1.91f*Twist,
                                      -35.f+33.4f*Up-.97f*Call+.36f*Tap-.56f*Twist);
        const FRotator R(-54.f+41.f*Up+5.9f*Call-1.6f*Tap,-28.f+19.f*Show-8.3f*Call+4.23f*Twist,
                         19.f-15.f*Up-6.46f*Twist+5.64f*Call+.81f*Tap);
        Pose.Left=Pose.Body=FTransform(R,P);
        Pose.Mag=FTransform(FRotator::ZeroRotator,FVector(0,.307f*Press,0))*Pose.Body;
        const FVector Thumb(-4.689,-5.511,-8.067);
        Pose.Bolt=BWArmAnim::Align(Thumb,Thumb,FRotator(-1.36f*(1.f-Contact),1.08f*Contact,
                                  -8.13f+9.48f*Contact+2.89f*Press))*Pose.Body;
        const FVector Button(-3.724,2.172,-2.968);
        const FVector Gap(-5.4f*(1.f-Fold)-.769f*(1.f-Select),19.6f*(1.f-In),-29.f*(1.f-In));
        Pose.Right=BWArmAnim::Align(Button,Button+Gap,FRotator(16.f*(1.f-In)-3.4f*Select,
                                  -8.2f*(1.f-Fold)+11.13f*In,14.3f*(1.f-Fold)+2.19f*In))*Pose.Body;
    }
    else if (S.Mode==EGearPose::Glasses)
    {
        // Pass 0..1 over .28 s to raise the binoculars. Reverse Blend to lower.
        // The right ocular coincides with the optical axis by .83.
        const float B=FMath::Clamp(S.Blend,0.f,1.f);
        const float Raise=Ease(B,.0f,.579f);
        const float Reach=Ease(B,.0f,.408f);
        const float Pull=Ease(B,.386f,.83f);
        const float Set=Ease(B,.323f,.83f);
        const float Travel=1.f-Set;
        const float Ride=Arc(B,.103f,.484f,.805f);
        const float Focus=Ease(B,.427f,.744f)-.092f*Ease(B,.715f,.811f);
        const FVector P(23.f+11.f*Reach-22.11f*Pull-.7f*S.LookY*Travel,
                         6.15f*(1.f-Reach)-4.157f*Set+Travel*(.49f*Breath-.94f*S.LookX),
                         -33.f+29.7f*Raise+3.3f*Set+Travel*(.53f*Breath-.83f*S.LookY));
        const FRotator R(-49.f+40.f*Raise+9.f*Set+4.6f*Ride,-23.f*Travel+13.4f*Ride,
                         -17.f*Travel+11.4f*Ride);
        Pose.Body=Pose.Left=Pose.Right=FTransform(R,P);
        const FVector Pin(0,0,1.485);
        Pose.Mag=BWArmAnim::Align(Pin,Pin,FRotator(0,0,26.4f*Focus))*Pose.Body;
        const FVector Finger(-3.2,-8.17,2.38);
        const float Touch=Ease(B,.337f,.455f)-Ease(B,.693f,.819f);
        const FVector Slide(.088f*Touch,.29f*Focus-.118f*Touch,-.033f*Touch);
        Pose.Bolt=BWArmAnim::Align(Finger,Finger+Slide,FRotator(-.42f*Touch,-1.69f*Touch,
                                  -2.13f+4.05f*Touch+.74f*Focus))*Pose.Body;
        Pose.Sight=Pose.Body.TransformPosition(FVector(-7.12,4.157,0));
        Pose.SightRadius=1.67f;
    }
    else
    {
        for(int32 Side=0;Side<2;++Side)
        {
            const float Sign=Side==0?-1.f:1.f;
            const float Drift=FMath::Sin(3.43f*S.Time+Sign*1.243f);
            FVector P=Offset;
            FRotator R=FRotator::ZeroRotator;
            if (S.Mode==EGearPose::Fall)
            {
                const float Rush=FMath::Sin(14.97f*S.Time+Sign*.372f)+.53f*FMath::Cos(23.61f*S.Time+Sign*1.531f);
                P+=FVector(39.f+3.1f*S.Forward-3.f*Sign*S.Side+.79f*Drift,
                           Sign*(23.5f+1.27f*Drift-2.f*S.Forward)+1.85f*S.Side,
                           -10.57f+.74f*Rush+1.58f*Drift+Sign*2.7f*S.Side-3.61f*S.Forward);
                R=FRotator(3.25f+3.84f*Drift+1.68f*Rush-6.f*S.Forward,
                           Sign*(11.28f-4.9f*S.Forward+3.17f*Drift)-3.4f*S.LookX,
                           -Sign*(17.f+5.68f*Drift+1.17f*Rush)+11.f*S.Side);
            }
            else if (S.Mode==EGearPose::Chute)
            {
                const float Tug=FMath::Max(0.f,Sign*S.Side)+.68f*FMath::Max(0.f,-S.Forward);
                P+=FVector(34.1f+.49f*Drift-1.52f*Tug,
                           Sign*(20.76f+1.33f*Drift+34.f*Away-1.59f*Tug)+1.17f*S.Side,
                           -5.41f+.86f*Drift+2.f*S.Forward-6.21f*Tug);
                R=FRotator(2.2f+1.41f*Drift-2.2f*Tug,-Sign*(6.f+3.f*Tug)-2.4f*S.LookX,
                           -Sign*(3.28f+1.32f*Drift)+2.4f*S.Side);
            }
            else if (S.Mode==EGearPose::Swim)
            {
                const float Moving=FMath::Clamp(FMath::Abs(S.Forward)+FMath::Abs(S.Side),0.f,1.f);
                const float Reach=Sign*FMath::Cos(S.Step);
                const float Scoop=Sign*FMath::Sin(S.Step);
                const float Swing=.51f*FMath::Sin(2.f*S.Step)-.48f*FMath::Cos(S.Step*2.f);
                const float Extension=Reach*Moving;
                const float Bend=Scoop*Moving;
                P+=FVector(36.53f+1.7f*Drift+11.61f*Extension-3.4f*Bend,
                           Sign*(18.f+2.27f*Drift-9.6f*Extension-5.3f*Bend)+3.6f*S.Side,
                           -14.67f+1.46f*Drift+4.5f*Extension-7.13f*Bend+Swing*Moving);
                R=FRotator(-3.3f+3.8f*Drift-9.6f*Bend+6.46f*Extension,
                           Sign*(-1.75f+7.61f*Drift-7.5f*Extension+12.61f*Bend),
                           -Sign*(19.f+6.f*Drift-10.41f*Extension-23.35f*Bend));
            }
            else
            {
                const float U=T-(Side==0?.0f:.065f);
                const float Reach=Ease(U,.025f,.307f)-Ease(U,.487f,.842f);
                const float Plant=Ease(U,.197f,.388f)-Ease(U,.537f,.804f);
                const float Pull=Ease(U,.337f,.722f);
                P+=FVector(28.f+14.f*Reach-14.f*Pull,Sign*(13.4f+4.8f*Pull+1.27f*Drift),-32.f+25.f*Reach-6.3f*Plant);
                R=FRotator(6.7f*Reach-8.57f*Plant-14.36f*Pull,Sign*(-6.34f*Reach+7.26f*Plant),Sign*(-14.63f*Reach+12.44f*Plant));
            }
            (Side==0?Pose.Left:Pose.Right)=FTransform(R,P);
        }
    }
    return Pose;
}
