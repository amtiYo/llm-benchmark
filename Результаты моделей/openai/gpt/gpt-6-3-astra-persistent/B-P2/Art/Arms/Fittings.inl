#pragma once
#include "ArmPose.inl"

// Modular viewmodel fittings. All FBasis and FPose offsets are local to the
// existing weapon. Combine with the final Body using Local[Slot] * P.Body.
// Flip is linear 0 folded to 1 in line. Drive installation Phase from zero
// through one with Fitting included in the Mask for the entire animation.
namespace BWFit
{
    constexpr int32 Suppressor=1, Magnifier=2, Light=4;
    constexpr int32 Count=5;
    constexpr float FlipSeconds=.32f;

    inline int32 Compatible(int32 Weapon)
    {
        if(Weapon<0 || Weapon>=8 || Weapon==4) return 0;
        return Suppressor|Light|((Weapon==0 || Weapon==2) ? Magnifier : 0);
    }
    inline float Duration(int32 Kit)
    {
        return Kit==Suppressor ? 1.72f : Kit==Magnifier ? 1.44f : Kit==Light ? 1.26f : 0.f;
    }
    inline const TCHAR* Pickup(int32 Kit)
    {
        return Kit==Suppressor ? TEXT("ArmFitCove") : Kit==Magnifier ? TEXT("ArmFitAER") :
            Kit==Light ? TEXT("ArmFitBeam") : nullptr;
    }

    struct FBasis
    {
        const TCHAR* Can;
        const TCHAR* Low;
        const TCHAR* Glove;
        float Start, End;
        FVector Lamp;
    };
    inline const FBasis& Basis(int32 Weapon)
    {
        static const FBasis Rows[]={
            {TEXT("ArmFitCan0"),TEXT("ArmFitCan0Low"),TEXT("ArmFitGripCan"), 50.831f,68.931f,{41.714,-4.641,.461}},
            {TEXT("ArmFitCan1"),TEXT("ArmFitCan1Low"),TEXT("ArmFitGripWrap"),72.124f,95.743f,{47.331,-4.592,.516}},
            {TEXT("ArmFitCan2"),TEXT("ArmFitCan2Low"),TEXT("ArmFitGripCan"), 38.691f,55.769f,{30.482,-4.847,.531}},
            {TEXT("ArmFitCan3"),TEXT("ArmFitCan3Low"),TEXT("ArmFitGripSlim"),16.712f,31.367f,{12.12,0,-3.866}},
            {nullptr,nullptr,nullptr,65.f,65.f,{0,0,0}},
            {TEXT("ArmFitCan5"),TEXT("ArmFitCan5Low"),TEXT("ArmFitGripWrap"),62.137f,85.641f,{43.263,-4.881,.614}},
            {TEXT("ArmFitCan6"),TEXT("ArmFitCan6Low"),TEXT("ArmFitGripWrap"),54.117f,76.873f,{42.178,-5.011,.027}},
            {TEXT("ArmFitCan7"),TEXT("ArmFitCan7Low"),TEXT("ArmFitGripWrap"),81.163f,109.313f,{48.673,-4.721,.613}}
        };
        return Rows[FMath::Clamp(Weapon,0,7)];
    }
    inline const TCHAR* LowCan(int32 Weapon)
    {
        return (Compatible(Weapon)&Suppressor) ? Basis(Weapon).Low : nullptr;
    }
    struct FPose
    {
        // Outer shell, fixed saddle, moving companion optic, lamp, lit glass.
        const TCHAR* Mesh[Count]={};
        FTransform Local[Count]={FTransform::Identity,FTransform::Identity,FTransform::Identity,FTransform::Identity,FTransform::Identity};
        FVector Muzzle=FVector::ZeroVector,Light=FVector::ZeroVector,Sight=FVector::ZeroVector;
        float Radius=0.f,Fov=77.f;
        const TCHAR* Hand=nullptr; // temporary left glove replacement for P.Left
        FTransform HandLocal=FTransform::Identity;
        int32 Kit=0;
        float Phase=0.f,Flip=0.f;
    };

    inline FPose Pose(int32 Weapon,int32 Mask,float Flip,bool Illuminated,int32 Fitting=0,float Phase=0.f)
    {
        using namespace BWArmAnim;
        const FArmSpec& W=ArmSpec(Weapon);
        const FBasis& B=Basis(Weapon);
        FPose P;
        P.Sight=W.Sight;
        P.Muzzle=W.Muzzle;
        P.Fov=W.ADSFov;
        P.Radius=W.Radius;
        Mask&=Compatible(Weapon);
        if(!Mask) return P;
        const bool Sidearm=Weapon==3;
        const float T=P.Phase=FMath::Clamp(Phase,0.f,1.f);
        if(Phase>=0.f && Phase<1.f && (Mask&Fitting)!=0 && Duration(Fitting)>0.f)
            P.Kit=Fitting;
        const float Away=1.f-Ease(T,.191f,.436f);
        const float Gap=1.f-Ease(T,.427f,.572f);
        const float Turn=1.f-Ease(T,.565f,.652f);
        const float Click=Arc(T,.566f,.614f,.667f);
        const bool Carry=P.Kit!=0 && T>=.187f && T<.819f;

        if(Mask&Suppressor)
        {
            P.Mesh[0]=B.Can;
            FVector Position(B.Start,0,0);
            FRotator Rotation=FRotator::ZeroRotator;
            if(P.Kit==Suppressor)
            {
                Position+=FVector((W.Muzzle.X-B.Start+2.771)*Gap,-12.63*Away,-58.72*Away-37.3*(1.-Ease(T,.183f,.314f)));
                Rotation=FRotator(-11.14*Away,-17.67*Away,26.83*Turn-47.4*Away-2.37*Click);
            }
            P.Local[0]=FTransform(Rotation,Position);
            P.Muzzle=P.Local[0].TransformPosition(FVector(B.End-B.Start,0,0));
        }

        if(Mask&Magnifier)
        {
            P.Mesh[1]=Weapon==0 ? TEXT("ArmFitShoe0") : TEXT("ArmFitShoe2");
            P.Mesh[2]=TEXT("ArmFitMX");
            const FVector Pivot(0,2.08,-2.731);
            FVector Position(0,0,W.Sight.Z);
            FRotator Rotation=FRotator::ZeroRotator;
            float Release=1.f;
            if(P.Kit==Magnifier)
            {
                Position+=FVector(-3.17*Away,-15.71*(1.-Ease(T,.372f,.527f)),4.93*Gap-48.84*Away);
                Rotation=FRotator(11.45*Away,-37.4*Away,-12.53*Away+1.51*Click);
                Release=Ease(T,.743f,.926f)+.024f*Arc(T,.874f,.929f,.982f);
            }
            P.Local[1]=FTransform(Rotation,Position);
            P.Flip=FMath::Clamp(Flip,0.f,1.f);
            const float Swivel=Ease(P.Flip,.061f,.874f)+.018f*Arc(P.Flip,.73f,.866f,1.f);
            const float Angle=104.f*(1.f-Swivel)*Release;
            P.Local[2]=Align(Pivot,Pivot,FRotator(0,0,Angle))*P.Local[1];
            P.Fov=FMath::Lerp(W.ADSFov,Weapon==0 ? 24.f : 26.f,Ease(P.Flip,.467f,.927f));
            if(P.Flip>.936f)
            {
                // Forward aperture limits the field before the reflex hood.
                P.Sight=FVector(-.0615,0,W.Sight.Z);
                P.Radius=1.314f;
            }
        }

        if(Mask&Light)
        {
            P.Mesh[3]=Sidearm ? TEXT("ArmFitLampP") : TEXT("ArmFitLamp");
            if(Illuminated) P.Mesh[4]=Sidearm ? TEXT("ArmFitLuxP") : TEXT("ArmFitLux");
            FVector Position=B.Lamp;
            FRotator Rotation=FRotator::ZeroRotator;
            if(P.Kit==Light)
            {
                Position+=FVector(2.093*Gap+2.17*Away,-14.17*Away-(Sidearm ? 0. : 6.84)*Gap,
                    -(Sidearm ? 7.13 : 3.11)*Gap-54.13*Away);
                Rotation=FRotator(-7.3*Away,-25.2*Away,-12.41*Away+1.32*Click);
            }
            P.Local[3]=P.Local[4]=FTransform(Rotation,Position);
            P.Light=P.Local[3].TransformPosition(FVector(Sidearm ? 5.146 : 6.34,0,0));
        }

        if(Carry)
        {
            const bool Cradle=Sidearm && Fitting==Light;
            P.Hand=Fitting==Suppressor ? B.Glove : Fitting==Magnifier ? TEXT("ArmFitGripMX") :
                Cradle ? TEXT("ArmFitGripPocket") : TEXT("ArmFitGripLamp");
            const float Grip=Fitting==Suppressor ? .524f*(B.End-B.Start) : Fitting==Magnifier ? -3.417f : .347f;
            const float Open=Ease(T,.669f,.742f);
            const float Drop=Ease(T,.711f,.813f);
            const FVector Release=Cradle ? FVector(Grip-.61*Open-4.34*Drop,-2.514*Open-8.37*Drop,-7.84*Open-58.17*Drop) :
                FVector(Grip-2.37*Open-4.34*Drop,-9.41*Open-8.37*Drop,1.92*Open-58.17*Drop);
            const FRotator TurnAway(-6.43*Open,-13.1*Open+9.81*Drop,7.77*Open-24.71*Drop);
            const int32 Slot=Fitting==Suppressor ? 0 : Fitting==Magnifier ? 1 : 3;
            P.HandLocal=FTransform(TurnAway,Release)*P.Local[Slot];
        }
        else if(P.Kit!=0)
        {
            const float Lower=Ease(T,.013f,.177f)-Ease(T,.828f,.997f);
            const float Release=Ease(T,.016f,.088f)-Ease(T,.911f,.997f);
            const FVector Grab=Handling(Weapon).Support;
            P.HandLocal=Align(Grab,Grab+FVector(-2.51*Release-5.67*Lower,-8.51*Release,-52.7*Lower),
                FRotator(-7.4*Lower,-11.3*Release,11.89*Lower));
        }
        return P;
    }

    // Call once after ArmPose. Installation assumes an available support hand.
    // Avoid simultaneous lower, inspect, reload, sprint or aiming actions.
    inline void Animate(const FArmState& S,FArmPose& P,const FPose& F)
    {
        using namespace BWArmAnim;
        const bool Install=F.Kit!=0;
        const float FlipJump=Install ? 0.f : Arc(F.Flip,0.f,.541f,1.f);
        // Preserve the eye relief when projecting the near assembly at 17 degrees.
        // Shift the complete grip in camera space so flash, ejection and accessory
        // sockets follow it through the same smooth shoulder transition.
        const float Relief=Install ? 0.f : 8.f*Ease(F.Flip,.41f,.886f)*Ease(S.Aim,.10f,.996f);
        if(Install || FlipJump>0.f || Relief>0.f)
        {
            const FArmSpec& W=ArmSpec(S.Weapon);
            const bool Sidearm=S.Weapon==3;
            const float T=F.Phase;
            const float Engage=Install ? Ease(T,.003f,.302f)-Ease(T,.71f,1.f) : 0.f;
            const float Click=Install ? Arc(T,.534f,.582f,.654f) : 0.f;
            const float Lock=Install ? Arc(T,.62f,.659f,.713f) : 0.f;
            const float Settle=Install ? Arc(T,.193f,.328f,.474f)-Arc(T,.711f,.857f,.996f) : 0.f;
            FVector Mount(0,0,W.Sight.Z);
            FVector Focus(35.14,3,-5.7);
            FRotator Tilt(2.4,-5.8,-17.4);
            if(F.Kit==Suppressor)
            {
                Mount=W.Muzzle;
                Focus=FVector(Sidearm ? 39. : 48.,-2.03,-2.417);
                Tilt=FRotator(10.47,-31.37,-10.51);
            }
            else if(F.Kit==Light)
            {
                Mount=Basis(S.Weapon).Lamp;
                Focus=Sidearm ? FVector(36.1,-.171,-2.497) : FVector(44.,-.72,-2.3);
                Tilt=Sidearm ? FRotator(1.31,-21.,-8.) : FRotator(5.33,-18.3,30.14);
            }
            const FVector Current=P.Body.TransformPosition(Mount);
            const FVector Target=FMath::Lerp(Current,Focus,Engage)
                +FVector(-.641,.289,-.381)*Click+FVector(.212,-.161,.247)*Lock
                +FVector(.437,-.84,.723)*Settle+FVector(-.63,.19,-.66)*FlipJump+FVector(Relief,0,0);
            const FRotator R=Tilt*Engage+FRotator(-1.161,.27,.711)*Click+FRotator(.361,-.173,-1.819)*Lock
                +FRotator(.613,.53,-2.461)*Settle+FRotator(-1.32,-1.13,-5.7)*FlipJump;
            const FTransform Move=Align(Current,Target,R);
            P.Body=P.Body*Move;
            P.Mag=P.Mag*Move;
            P.Bolt=P.Bolt*Move;
            P.Left=Install ? F.HandLocal*P.Body : P.Left*Move;
            P.Right=P.Right*Move;
            P.Eject=Move.TransformPosition(P.Eject);
        }
        P.Muzzle=P.Body.TransformPosition(F.Muzzle);
        P.Sight=P.Body.TransformPosition(F.Sight);
        P.SightRadius=F.Radius;
    }
}
