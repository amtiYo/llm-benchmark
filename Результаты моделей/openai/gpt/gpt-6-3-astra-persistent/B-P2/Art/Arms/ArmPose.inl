#pragma once

// Breakwater viewmodel input. Distances are in camera-local cm, times in game seconds.
// Attach each mesh to the active camera; apply these relative transforms every frame.
// All five meshes use FirstPerson primitive type. First person FOV 77 > Spec.ADSFov.
struct FArmSpec
{
    const TCHAR* Key;     // Model prefix Arm<Key> + "" / "Mag" / "Bolt" / "L" / "R" / "Low" (single world mesh)
    const TCHAR* Name;
    int32 Capacity;
    float ReloadSecs;
    float ADSFov;
    FVector Muzzle;       // World model local cm, +X along muzzle, origin on bore above grip
    FVector Eject;
    FVector Sight;        // rear aperture center
    float Radius;         // clear aperture radius in cm
    float Eye;            // ADS eye X relative to origin
};
inline const FArmSpec& ArmSpec(int32 Index)
{
    static const FArmSpec Specs[] = {
        {TEXT("Carbine"), TEXT("Kestrel R4"), 30, 2.15f, 64.f, {56,0,0}, {8,2,0}, {2,0,8}, 1.9f,-21},
        {TEXT("DMR"),     TEXT("Marlin D82"), 12, 2.90f, 26.f, {78,0,0}, {8,2,0}, {-2,0,8},2.4f,-23},
        {TEXT("SMG"),     TEXT("Vela-9"),     36, 1.98f, 67.f, {44,0,0}, {6,2,0}, {3,0,7},1.7f,-19},
        {TEXT("Pistol"),  TEXT("P-45"),       14, 1.65f, 70.f, {17,0,0}, {5,2,0}, {-3,0,2.4},.4f,-40},
        {TEXT("Tube"),    TEXT("Sable AT"),    1, 3.40f, 50.f, {65,0,0}, {3,8,0}, {0,-8,3},3.f,-18},
        {TEXT("LMG"),     TEXT("Atlas L6"),   75, 3.55f, 62.f, {69,0,0}, {8,3,0}, {3,0,9},2.f,-22},
        {TEXT("Shotgun"), TEXT("Gannet 12"),   8, 2.64f, 66.f, {60,0,0}, {10.5,2.4,0}, {3.25,0,8},1.53f,-20},
        {TEXT("Bolt"),    TEXT("Peregrine M93"),5,3.14f, 14.f, {92.5,0,0}, {10.6,2.1,0}, {-6.271,0,8.7},2.33f,-22.9f}
    };
    return Specs[FMath::Clamp(Index,0,7)];
}

struct FArmState
{
    int32 Weapon = 0;
    float Time = 0;       // elapsed sec
    float Aim = 0;        // 0..1 eased
    float Sprint = 0;     // 0..1 eased
    float Lower = 0;      // 0 ready .. 1 hidden for changing, vault, swim
    float Reload = 0;     // 0..1 linear progression, 0 when inactive
    float Shot = 10;      // elapsed sec since firing, >=1 when inactive
    float Kick = 0;       // 0..1 sustained fire intensity (optional)
    float Walk = 0;       // 0..1 smoothed speed
    float Step = 0;       // continuous radians, PI per footfall
    float Side = 0;       // -1..1 smoothed strafe
    float LookX = 0;      // -1..1 smoothed turn velocity (~120 deg/s), +right
    float LookY = 0;      // -1..1 smoothed turn velocity, +up
    float Impact = 0;     // -1..1 smoothed jump/landing depression
    float Air = 0;        // 0..1 smoothed airborne
    float Inspect = 0;    // 0..1 linear progression over ~2.7s, 0 when inactive
    bool bEmpty = false;  // lock open when empty on pistols, shotguns and the M93. Hide spent belt.
};
struct FArmPose
{
    FTransform Body, Mag, Bolt, Left, Right;
    FVector Muzzle, Eject, Sight;   // camera-local cm, BEFORE first person correction
    float SightRadius;              // aperture radius in cm. screen ratio via ViewWidth * Radius / (2*tan(FP_FOV/2)*Sight.X)
};

namespace BWArmAnim
{
    // One coherent local frame per weapon. Aim positions derive directly from each modeled aperture.
    struct FHandling
    {
        FVector Hip;
        FRotator Angles;
        FVector Support;    // center of the off-hand grip
        FVector Magazine;   // hand target during reload
        FRotator Wrap;
        float Mass, Recoil, Cycle, Stroke;
    };

    inline const FHandling& Handling(int32 Weapon)
    {
        static const FHandling Rows[] = {
            {{27.8,11.3,-10.93},{3.47,-8.70,-4.3},{31,0,0},{14.1,-.38,-15.86},{103,-5,2},1.0f,1.0f,.080f,3.8f},
            {{29.45,12.15,-11.63},{3.46,-8.18,-4.0},{34.945,0,0},{13.6,-.38,-13.6},{95,-4,2},1.23f,1.78f,.142f,4.7f},
            {{25.6,10.48,-9.41},{3.68,-9.25,-3.35},{21,0,0},{10.358,.142,-16.288},{82.599,-4.393,1.579},.86f,.68f,.064f,2.7f},
            {{33.73,8.11,-6.84},{6.41,-12.3,-5.68},{0,0,-8},{-3.094,-.326,-14.637},{-2.217,-6.059,6.281},.8f,1.61f,.088f,3.4f},
            {{33.82,17.39,-10.65},{1.86,-7.01,-5.71},{28,0,-7.5},{34,0,-8},{0,0,0},1.45f,2.46f,.185f,1.7f},
            {{26.68,12.23,-12.11},{3.87,-8.93,-5},{32,0,-1.024},{18.94,-6.688,-15.31},{96,-21,-4},1.32f,1.24f,.091f,4.1f},
            {{27.2,11.16,-11.12},{3.91,-8.6,-4.61},{29.5,0,-.42},{14.32,-.22,-16.71},{100,-8,2},1.11f,2.27f,.126f,5.87f},
            {{31.5,10.32,-13.68},{3.69,-6.8,-5.2},{35.3,0,-.52},{13.6,-.38,-12.1},{97,-5,2},1.46f,2.49f,.165f,9.81f}
        };
        return Rows[FMath::Clamp(Weapon,0,7)];
    }

    inline float Ease(float T, float A, float B)
    {
        const float K=FMath::Clamp((T-A)/(B-A),0.f,1.f);
        return K*K*(3.f-2.f*K);
    }

    inline float Arc(float T, float A, float B, float C)
    {
        return Ease(T,A,B)-Ease(T,B,C);
    }

    inline FTransform Align(FVector Point, FVector Target, FRotator Rotation)
    {
        return FTransform(Rotation,Target-Rotation.RotateVector(Point));
    }

    inline void Reload(const FArmState& S,const FHandling& H,FVector& P,FRotator& R,FTransform& Mag,FTransform& Left,float& Slide)
    {
        const float T=S.Reload;
        const bool Sidearm=S.Weapon==3;
        const float Enter=Ease(T,0.f,.226f)-Ease(T,.76f,1.f);
        const float Take=Ease(T,.017f,.224f)-Ease(T,.779f,.979f);
        const float Out=Sidearm ? Ease(T,.239f,.419f)-Ease(T,.527f,.729f)
            : Ease(T,.239f,.445f)-Ease(T,.493f,.729f);
        const float Far=Ease(T,.311f,.454f)-Ease(T,.495f,.627f);
        const float Slap=Arc(T,.684f,.737f,.806f);
        const float Reach=Arc(T,.014f,.121f,.224f)+Arc(T,.775f,.871f,.987f);
        const float Pull=Arc(T,.217f,.268f,.38f);
        const float Draw=Ease(T,.266f,.431f)-Ease(T,.51f,.695f);
        const float Bolt=Arc(T,.776f,.835f,.889f);
        // The shooting wrist rolls inward while the supporting hand is out
        // of frame, then braces for the return. The second arc favors a
        // different line so the new box does not retrace the previous path.
        const float Brace=Arc(T,.293f,.451f,.634f);
        const float Feed=Arc(T,.476f,.613f,.708f);
        const float Heavy=S.Weapon==5 ? 1.22f : S.Weapon==3 ? .73f : 1.f;
        P+=FVector(-.59,1.061,-.812)*(Brace*Heavy)+FVector(.52,-.34,.647)*(Feed*Heavy);
        R+=FRotator(-1.88,.89,2.77)*(Brace*Heavy)+FRotator(.68,-.46,-1.37)*(Feed*Heavy);
        if(S.Weapon==4)
        {
            // The left hand remains on the molded handle of the sealed launch pod.
            P+=(FVector(32.4,18.42,-7.48)-H.Hip)*Enter+FVector(-.29,.87,-.93)*Pull
              +FVector(1.17,.43,.98)*Out+FVector(-.96,.28,.84)*Slap;
            R+=(FRotator(1.74,-30.33,16.58)-H.Angles)*Enter+FRotator(-2.31,-.34,1.33)*Pull
              +FRotator(4.21,.82,-4.64)*Out+FRotator(2.17,.54,1.79)*Slap;
            const FVector Pivot(21,0,0);
            const FVector Shift=FVector(9.86,0,0)*Out+FVector(-1.17,-9.44,-6.71)*Draw+FVector(-4.11,-7.56,-46.31)*Far;
            Mag=Align(Pivot,Pivot+Shift,FRotator(-17.23*Draw,-12.3*Draw,6.1*Out));
            Left=Mag;
            Slide=Ease(T,.09f,.211f)-Ease(T,.745f,.878f);
            return;
        }
        const bool Compact=S.Weapon==2;
        const FVector Ready=Sidearm ? FVector(36.3,9.52,-.72) :
            Compact ? FVector(28.73,9.97,-3.18) :
            S.Weapon==1 ? FVector(28.19,9.86,-4.76) :
            S.Weapon==5 ? FVector(28.33,10.18,-4.37) : FVector(26.9,10.6,-5.1);
        const FRotator Cant=Sidearm ? FRotator(13.47,-22.3,44.78) :
            Compact ? FRotator(13.16,-29.4,43.72) :
            S.Weapon==1 ? FRotator(14.03,-26.73,38.52) :
            S.Weapon==5 ? FRotator(11.98,-26.14,44.17) : FRotator(13.5,-29,41);
        P += (Ready-H.Hip)*Enter + FVector(.68,1.22,1.68)*Out + FVector(-.58,.22,-.43)*Pull
           + FVector(.41,.21,.79)*Slap + FVector(-.64,.67,.26)*Bolt;
        R += (Cant-H.Angles)*Enter + FRotator(4.4,-3.7,3.37)*Out + FRotator(-1.9,.45,-2.14)*Pull
           + FRotator(2.4,-.79,1.51)*Slap + FRotator(-1.6,.41,-1.34)*Bolt;
        // A straight first and last section keeps the painted shells inside
        // their silhouettes. Roll the wrist only after the two shapes part.
        const float Clear=Sidearm ? Ease(Out,.598f,.967f) : Ease(Out,.248f,.642f);
        const FVector Drop=Sidearm ? FVector(-4.224,0,-17.65) :
            Compact ? FVector(2.26,0,-20.47) : FVector(2.8,0,-23.9);
        const FVector Sweep=FVector(-8.1,-10.1,-17.4)*Far
            +FVector(0,-2.14,-1.28)*Draw+FVector(-.48,-1.87,S.Weapon==0 || S.Weapon==1 ? 3.28 : 1.69)*Feed;
        const FVector Shift=Drop*Out+Sweep*Clear;
        const FRotator Bend=(FRotator(-11.6,-12.9,-8.17)*Draw+FRotator(5.5,-4.3,-6.7)*Far
            +FRotator(3.21,-7.67,-4.61)*Feed)*Clear;
        Mag=Align(H.Magazine,H.Magazine+Shift,Bend);
        const FVector Off=FVector(-.75,-4.27,-3.48)*Reach + FVector(-2.2,-2.1,1.1)*Bolt;
        FVector Palm=FMath::Lerp(H.Support,H.Magazine,Take)+Off;
        FRotator Turn=H.Wrap*Take+FRotator(3.21,-12.17,7.44)*Reach;
        if(S.Weapon<=2)
        {
            // Thumb brushes the receiver paddle, then the support hand returns.
            const float Tap=Ease(T,.745f,.832f)-Ease(T,.837f,.937f);
            Palm=FMath::Lerp(Palm,FVector(7.7,-1.34,-6.42),Tap);
            Turn+=(FRotator(89,-7,4)-Turn)*Tap;
        }
        Left=Align(H.Support,Palm,Turn)*Mag;
        Slide=FMath::Max(Slide,Bolt);
    }

    inline void Inspect(const FArmState& S,const FHandling& H,FVector& P,FRotator& R)
    {
        const float T=S.Inspect;
        const float First=Ease(T,0.f,.224f)-Ease(T,.438f,.645f);
        const float Second=Ease(T,.438f,.645f)-Ease(T,.791f,1.f);
        const float Drift=Arc(T,.123f,.365f,.544f)+Arc(T,.563f,.756f,.894f);
        const bool Sidearm=S.Weapon==3;
        const FVector A=Sidearm ? FVector(28,4,-3.5) : FVector(29.3,12.9,-4.8);
        const FVector B=Sidearm ? FVector(27,4,-5.85) : FVector(28.6,12.2,-9.3);
        P+=(A-H.Hip)*First+(B-H.Hip)*Second+FVector(-.27,-1.23,.52)*Drift;
        R+=(FRotator(6.7,-49.2,19.5)-H.Angles)*First+(FRotator(13.2,-35.6,-47.6)-H.Angles)*Second
          +FRotator(2.03,-1.69,2.31)*Drift;
    }
}

#include "ArmSpecial.inl"

inline FArmPose ArmPose(const FArmState& S)
{
    using namespace BWArmAnim;
    const FArmSpec& W=ArmSpec(S.Weapon);
    const FHandling& H=Handling(S.Weapon);
    const float Aim=FMath::Clamp(S.Aim,0.f,1.f);
    const float Free=1.f-Aim;
    const float Run=S.Sprint*Free;
    const float Walk=S.Walk*(1.f-.92f*Aim);
    const float Weight=1.f/H.Mass;
    const float Swing=FMath::Sin(S.Step);
    const float Bounce=FMath::Cos(S.Step*2.f);
    const float Lift=FMath::Sin(S.Step*2.f-.54f);
    const float Breath=FMath::Sin(S.Time*1.78f)+.23f*FMath::Sin(S.Time*3.13f-.34f);
    const float Drift=FMath::Sin(S.Time*1.214f+.52f);
    const FVector Eye(-W.Eye,-W.Sight.Y,-W.Sight.Z);
    FVector P=FMath::Lerp(H.Hip,Eye,Aim);
    FRotator R=H.Angles*Free;

    P+=FVector(.045*Breath,.082*Drift,.086*Breath)*Free;
    R+=FRotator(.112*Breath,.099*Drift,.167*Drift)*Free;
    P+=FVector(-.171*Bounce,.471*Swing,.342*Lift)*Walk;
    R+=FRotator(.542*Lift,.65*Swing,1.31*Swing)*Walk;
    P+=FVector(-2.1-.617*Bounce,-1.83+.92*Swing,-1.67+.78*Lift)*Run;
    R+=FRotator(-11.5+1.6*Lift,-22.3+2.18*Swing,-15.8+3.33*Swing)*Run;
    P+=FVector(0,-.52*S.LookX+.45*S.Side,-.42*S.LookY-1.42*S.Impact+.36*S.Air)*Free;
    R+=FRotator(-1.18*S.LookY-2.67*S.Impact+2.19*S.Air,-1.33*S.LookX+.44*S.Side,
        2.45*S.LookX-3.23*S.Side-4.1*S.Air)*(Free*H.Mass);
    P+=FVector(.34,-.67,-.59)*(4.f*Aim*Free);
    R+=FRotator(.28,.61,-3.41)*(4.f*Aim*Free);

    float Slide=0.f;
    if(S.Shot>=0.f && S.Shot<.6f)
    {
        const float T=S.Shot;
        const float Fire=FMath::Exp(-28.f*T);
        const float Rise=FMath::Exp(-19.f*T)*(.72f+1.2f*FMath::Sin(43.f*T));
        const float Tail=FMath::Exp(-13.1f*T)*FMath::Sin(51.5f*T);
        const float Side=FMath::Sin((S.Time-T)*133.57f+.716f);
        const float Energy=H.Recoil*(1.f+.094f*S.Kick);
        P+=FVector(-2.42*Fire-.37*Tail,.19*Side*Tail,.24*Rise-.18*Tail)*(Energy*(1.f-.42f*Aim));
        R+=FRotator((1.68*Rise+.65*Tail)*(S.Weapon==3?1.98:1.),.61*Side*Rise,-1.24*Side*Tail-.39*Rise)
           *(Energy*(1.f-.77f*Aim));
        Slide=1.f-Ease(T,.144f*H.Cycle,.912f*H.Cycle);
    }
    P+=FVector(-.21,0,.076)*(S.Kick*Weight);
    R+=FRotator(.42,.053,-.195)*(S.Kick*(1.f-.77f*Aim));

    FTransform Mag=FTransform::Identity;
    FTransform Left=FTransform::Identity;
    FTransform Grip=FTransform::Identity;
    FTransform Handle=FTransform::Identity;
    if(S.Weapon==6 || S.Weapon==7) Special(S,H,P,R,Mag,Left,Handle,Grip,Slide);
    else if(S.Reload>0.f && S.Reload<1.f) Reload(S,H,P,R,Mag,Left,Slide);
    else if(S.Inspect>0.f && S.Inspect<1.f) Inspect(S,H,P,R);

    P+=FVector(-4.3,3.24,-39.8)*S.Lower;
    R+=FRotator(-23.3,-9.1,-13.7)*S.Lower;
    const FTransform Body(R,P);
    if(S.Weapon==3 && S.bEmpty)
        Slide=FMath::Max(Slide,1.f-Ease(S.Reload,.824f,.888f));
    FTransform Bolt = S.Weapon==4
        ? FTransform(FRotator(0,0,S.Reload>0.f ? -43.18f*Slide : -1.32f*Slide),FVector::ZeroVector)
        : FTransform(FRotator::ZeroRotator,FVector(-H.Stroke*Slide,0,0));
    if(S.Weapon==5)
    {
        // The support weapon's visible linked belt rides in the bolt slot.
        const FVector Feed(13.42,-7.63,-5.88);
        const float Drop=Ease(S.Reload,.292f,.437f)-Ease(S.Reload,.503f,.674f);
        const float Rattle=(S.Reload>0.f && S.Reload<1.f) ? 0.f : Slide;
        const FVector Pull=FVector(-.047,.232,.135)*Rattle;
        Bolt=Align(Feed,Feed+Pull,FRotator(-4.62f*Drop,1.34f*Rattle,48.74f*Drop+1.972f*Rattle))*Mag;
        if(S.bEmpty && S.Reload<.458f)
            Bolt=FTransform(FRotator::ZeroRotator,FVector(0,0,-170));
    }
    if(S.Weapon==7) Bolt=Handle;
    const FTransform Right=S.Weapon==7 ? Grip*Body : Body;
    return {Body,Mag*Body,Bolt*Body,Left*Body,Right,
        Body.TransformPosition(W.Muzzle),Body.TransformPosition(W.Eject),Body.TransformPosition(W.Sight),W.Radius};
}
