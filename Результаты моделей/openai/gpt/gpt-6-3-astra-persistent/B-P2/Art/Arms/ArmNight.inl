#pragma once
#include "ArmPose.inl"

// The Tern N-2. Drive Blend linearly from 0 (stowed) to 1 (activated)
// over Seconds. Reverse the same curve to lift the pair to the helmet.
// The two transforms from Helmet are local to the standard ManHead socket.
// Pose is camera-local and uses the same component slots as the hand rig.
namespace BWNight
{
    constexpr float Seconds=.76f;
    constexpr int32 Count=5;
    inline const TCHAR* Pickup() {return TEXT("ArmNV");}
    struct FPose
    {
        const TCHAR* Mesh[Count]={};
        FTransform Local[Count]={FTransform::Identity,FTransform::Identity,FTransform::Identity,FTransform::Identity,FTransform::Identity};
        FVector Sight=FVector::ZeroVector;
        float Radius=1.617f;
        float Fov=77.f;
        float Lens=0.f;
    };
    inline float Tilt(float T)
    {
        using namespace BWArmAnim;
        return 124.3f*(1.f-Ease(T,.227f,.704f))-.94f*Arc(T,.593f,.707f,.789f);
    }
    inline FPose Helmet(float Blend,bool Low=false)
    {
        using namespace BWArmAnim;
        const float T=FMath::Clamp(Blend,0.f,1.f);
        const FVector Hinge(16.534,0.,21.15);
        FPose P;
        P.Mesh[0]=Low ? TEXT("ArmNVRailLow") : TEXT("ArmNVRail");
        P.Mesh[1]=Low ? TEXT("ArmNVPairLow") : TEXT("ArmNVPair");
        P.Local[1]=Align(Hinge,Hinge,FRotator(Tilt(T),0,0));
        P.Sight=P.Local[1].TransformPosition(FVector(15.497,3.334,14));
        P.Lens=Ease(T,.633f,.806f);
        return P;
    }
    inline FPose Pose(float Blend)
    {
        using namespace BWArmAnim;
        const float T=FMath::Clamp(Blend,0.f,1.f);
        const float Raise=Ease(T,.009f,.219f);
        const float Lift=Arc(T,.044f,.122f,.257f);
        const float Take=Arc(T,.174f,.216f,.329f);
        const float Release=Ease(T,.722f,.964f);
        const float Dip=Arc(T,.323f,.469f,.637f);
        const float Eye=Ease(T,.486f,.807f);
        const float TiltDegrees=Tilt(T);
        const float Snap=Arc(T,.622f,.703f,.783f);
        FPose P=Helmet(T);
        P.Mesh[0]=nullptr;
        P.Mesh[1]=TEXT("ArmNVView");
        P.Mesh[2]=TEXT("ArmNVThumb");
        P.Mesh[3]=TEXT("ArmNVGrip");
        // Both oculars come down first. The dominant eye lines up as
        // the ramp seats in the detent. Clear the first-person near plane.
        const FVector At(-5.123-1.153*Eye+1.891*Dip,
            -.073-3.261*Eye-.249*Dip,
            -12.248-1.752*Eye-.579*Dip-.157*Snap);
        const FRotator Rotation(.81*Dip,1.479*Dip,-2.61*Dip+.34*Snap);
        const FTransform Head(Rotation,At);
        P.Local[1]=P.Local[1]*Head;
        P.Sight=Head.TransformPosition(P.Sight);
        P.Fov=77.f-41.f*Ease(T,.512f,.813f);
        // Keep the glove on the slide control through the entire turn.
        // Roll the wrist separately so the elbow stays below the frame.
        const FVector Grip=P.Local[1].TransformPosition(FVector(22.541,-6.137,14.611));
        const FVector Approach(-2.836*(1.-Raise)+3.486*Lift-1.14*Release,
            .372-5.183*(1.-Raise)-1.746*Lift+.123*Take-5.73*Release,
            -47.63*(1.-Raise)-.377*Lift+.189*Take-26.74*Release);
        const FRotator Wrist(.216*TiltDegrees-12.5*Lift-4.726*Dip,
            1.47+11.31*Lift-3.15*Dip, 7.67+2.435*Lift-3.97*Dip);
        P.Local[3]=FTransform(Wrist,Grip+Approach);
        // Flatten the thumb against the control while the rear bell sweeps
        // past the fingers, then close it under the ring at the detent.
        const float Clear=Arc(T,.403f,.506f,.62f);
        const float Seat=Ease(T,.553f,.656f);
        const FVector Base(-4.207,-3.151,-11.889);
        const FRotator Fold(5.77*Seat,0.,-17.91-3.243*Clear+10.163*Seat);
        P.Local[2]=Align(Base,Base,Fold)*P.Local[3];
        return P;
    }
}
