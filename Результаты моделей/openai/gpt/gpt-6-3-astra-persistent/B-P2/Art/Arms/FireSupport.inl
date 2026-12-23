#pragma once
#include "GearPose.inl"

// Lark and Carrick viewmodels. All transforms use the camera-local axes of GearPose.
// Phase advances linearly from 0 to 1. Trigger is the normalized gameplay event.
namespace BWSupport
{
    enum class EAction : uint8 { Smoke, Plant, Toss, Remote };
    constexpr int32 Count = 5;
    constexpr float Seat = 3.831f; // Carrick's local +X faces the receiving surface.

    struct FPose
    {
        const TCHAR* Mesh[Count] = {};
        FTransform Local[Count] = {FTransform::Identity,FTransform::Identity,FTransform::Identity,
                                   FTransform::Identity,FTransform::Identity};
        FVector Release = FVector::ZeroVector; // item center in viewmodel space
        float Press = 0.f;                    // contact pressure, normalized
    };

    inline float Duration(EAction Action)
    {
        switch(Action)
        {
            case EAction::Smoke: return .906f;
            case EAction::Plant: return 1.14f;
            case EAction::Toss: return .87f;
            default: return .69f;
        }
    }

    inline float Trigger(EAction Action)
    {
        switch(Action)
        {
            case EAction::Smoke: return .62f;
            case EAction::Plant: return .63f;
            case EAction::Toss: return .57f;
            default: return .46f;
        }
    }

    inline const TCHAR* Pickup(EAction Action)
    {
        return Action==EAction::Smoke ? TEXT("ArmSmokeCase") : TEXT("ArmCarrickCase");
    }

    inline float Floor(EAction Action)
    {
        return Action==EAction::Smoke ? 6.027f : 3.873f;
    }

    inline const TCHAR* World(EAction Action)
    {
        if(Action==EAction::Remote) return nullptr;
        return Action==EAction::Smoke ? TEXT("ArmSmokeLow") : TEXT("ArmCarrickLow");
    }

    inline FPose Pose(EAction Action,const FGearState& State)
    {
        using BWArmAnim::Ease;
        using BWArmAnim::Arc;
        using BWArmAnim::Align;
        FPose P;
        const float T=FMath::Clamp(State.Phase,0.f,1.f);
        if(Action==EAction::Smoke)
        {
            FGearState S=State;
            S.Mode=EGearPose::Throw;
            const FArmPose G=GearPose(S);
            const bool Grasp=T<Trigger(Action);
            P.Mesh[0]=Grasp ? TEXT("ArmSmoke") : nullptr;
            P.Mesh[1]=Grasp ? nullptr : GearModel(S.Mode,1);
            P.Mesh[3]=GearModel(S.Mode,3);
            P.Mesh[4]=Grasp ? GearModel(S.Mode,4) : nullptr;
            P.Local[0]=G.Body;
            P.Local[1]=G.Mag;
            P.Local[3]=G.Left;
            P.Local[4]=G.Right;
            P.Release=G.Muzzle;
            return P;
        }

        const float Away=1.f-FMath::Clamp(State.Blend,0.f,1.f);
        const float Breath=FMath::Sin(2.382f*State.Time);
        const FVector Inertia(0.,-1.24f*State.LookX-.49f*State.Side,
                              -1.11f*State.LookY+.36f*Breath-.39f*State.Forward);
        const FVector Offset(-3.37f*Away,0.,-44.f*Away);

        if(Action==EAction::Remote)
        {
            // The heel of the hand rolls back as the thumb finds the key.
            const float Show=Ease(T,.009f,.279f);
            const float Hold=Show-Ease(T,.646f,.965f);
            const float Raise=Arc(T,.156f,.337f,.51f);
            const float Dip=Arc(T,.401f,.48f,.667f);
            const float Lift=1.f-Ease(T,.29f,.426f)+Ease(T,.564f,.756f);
            const float Out=Ease(T,.663f,.94f);
            const float Pulse=Ease(T,.447f,.464f)-Ease(T,.726f,.831f);
            P.Press=Ease(T,.412f,.46f)-Ease(T,.526f,.61f);
            const FVector At=Offset+Inertia*.76+FVector(21.3f+6.4f*Hold-1.13f*Raise+.814f*Dip,
                        17.12f-10.91f*Hold-.91f*Raise-.37f*Dip+1.7f*Out,
                        -24.98f+20.4f*Hold+1.08f*Raise-.848f*Dip-6.3f*Out);
            const FRotator Rot(8.61f-13.4f*Show-4.1f*Raise+7.82f*Dip-6.9f*Out,
                              -19.3f+20.8f*Hold-4.68f*Raise+.921f*Dip,
                              -28.1f+16.3f*Hold+3.74f*Raise-4.1f*Dip+13.2f*Out);
            const FVector Pivot(-5.976,4.423,-4.491);
            const FTransform Root(Rot,At);
            P.Mesh[0]=TEXT("ArmRemote");
            P.Mesh[1]=TEXT("ArmRemoteCap");
            P.Mesh[2]=TEXT("ArmRemoteThumb");
            P.Mesh[3]=TEXT("ArmRemoteDot");
            P.Mesh[4]=TEXT("ArmRemoteR");
            P.Local[0]=P.Local[4]=Root;
            P.Local[1]=FTransform(FRotator::ZeroRotator,FVector(.279f*P.Press,0.,0.))*Root;
            P.Local[2]=Align(Pivot,Pivot+FVector(.18f*P.Press,.063f*Lift,.089f*Raise),
                        FRotator(14.67f*Lift-.67f*P.Press,9.76f*Lift,13.71f*Lift-1.86f*P.Press))*Root;
            P.Local[3]=FTransform(FRotator::ZeroRotator,FVector(.247f*Pulse,0.,0.))*Root;
            P.Release=Root.TransformPosition(FVector(-2.324f+.279f*P.Press,-.119,-.128));
            return P;
        }

        const bool Toss=Action==EAction::Toss;
        const float Show=Ease(T,.011f,Toss?.251f:.273f);
        const float Gather=Arc(T,.192f,Toss?.36f:.354f,Toss?.553f:.506f);
        const float Lift=Arc(T,.341f,Toss?.546f:.584f,Toss?.697f:.63f);
        const float Reach=Ease(T,Toss?.394f:.423f,Toss?.669f:.633f);
        const float Press=(!Toss)?Arc(T,.589f,.643f,.72f):0.f;
        const float Settle=Arc(T,.147f,.279f,.398f);
        const float Stow=Ease(T,Toss?.696f:.716f,.974f);
        const float Lock=Arc(T,Toss?.436f:.48f,Trigger(Action),.797f);
        const FVector Unsteady=Offset+Inertia*(1.f-Lock);
        FVector At;
        FRotator Rot;
        if(Toss)
        {
            // A short underhand toss. The guiding hand peels away first.
            At=Unsteady+FVector(24.39f+8.23f*Show-4.82f*Gather+19.21f*Reach-28.6f*Stow,
                               12.51f-7.19f*Show+3.98f*Gather-6.318f*Reach+15.6f*Stow,
                               -32.07f+23.95f*Show-2.341f*Gather+4.914f*Lift+6.39f*Reach-36.5f*Stow);
            Rot=FRotator(-4.38f+3.7f*Show+5.23f*Settle-7.27f*Gather+9.62f*Reach-11.f*Stow,
                         -6.31f+12.61f*Show-7.78f*Gather-17.26f*Reach-6.9f*Stow,
                         18.3f-12.65f*Show-14.84f*Gather-8.31f*Reach+19.14f*Stow);
        }
        else
        {
            // Guide the pouch up, briefly recoil into the pads, then ease the grip.
            At=Unsteady+FVector(24.57f+8.07f*Show-3.49f*Gather+18.84f*Reach+.59f*Press-21.9f*Stow,
                               12.93f-9.87f*Show+.96f*Gather-3.06f*Reach-.58f*Settle+2.87f*Stow,
                               -32.89f+25.75f*Show+1.194f*Gather+1.87f*Lift+7.14f*Reach-34.6f*Stow);
            Rot=FRotator(5.3f-9.8f*Show+3.17f*Settle+3.93f*Gather+4.5f*Reach-11.7f*Stow,
                         -9.61f+16.8f*Show+5.76f*Gather-7.19f*Reach-3.9f*Stow,
                         18.5f-25.31f*Show-5.31f*Settle-3.14f*Gather+6.81f*Reach+9.38f*Stow);
        }
        const FTransform Root(Rot,At);
        P.Press=Press;
        P.Release=At;
        P.Mesh[0]=T<Trigger(Action) ? TEXT("ArmCarrick") : nullptr;
        P.Mesh[1]=TEXT("ArmCarrickGripL");
        P.Mesh[2]=TEXT("ArmCarrickGripR");
        P.Mesh[3]=TEXT("ArmCarrickL");
        P.Mesh[4]=TEXT("ArmCarrickR");
        P.Local[0]=Root;
        for(int32 H=0;H<2;++H)
        {
            const bool Left=(H==0);
            const float Side=Left?-1.f:1.f;
            const bool Guide=Toss && Left;
            const float LetGo=Guide?.344f:Toss?.562f:Left?.647f:.677f;
            const float Open=Ease(T,LetGo,LetGo+.164f);
            const float Back=Ease(T,LetGo+.039f,Guide?.667f:LetGo+.236f);
            const float Flick=Arc(T,LetGo-.026f,LetGo+.073f,LetGo+.223f);
            const float Curl=Arc(T,.219f,.322f,.447f)+.6f*Press;
            const FVector Pivot(-2.178,9.971f*Side,.023);
            const FVector Contact(-1.847,8.413f*Side,-.31);
            const FVector Shift(-5.24f*Back+(Guide?-14.91f*Back:0.f)+(Toss?1.459f*Flick:-3.86f*Open-.71f*Flick),
                                Side*(7.621f*Open+1.99f*Back)+(Guide?4.1f*Back:0.f),
                                -3.76f*Back+1.501f*Flick-(Guide?13.27f*Back:0.f));
            const FRotator Turn(-6.48f*Open-5.02f*Back+4.41f*Flick,
                                Side*(-12.74f*Open-.73f*Flick),
                                Side*(7.17f*Open+3.46f*Back));
            const FTransform Palm=Align(Contact,Contact+Shift,Turn)*Root;
            const float Extend=Ease(T,LetGo,LetGo+.137f)-.48f*Ease(T,LetGo+.142f,LetGo+.335f);
            const FTransform Fingers=Align(Pivot,Pivot+FVector(-.124f*Open,-.079f*Side*Curl,.13f*Flick),
                                        FRotator(-7.74f*Flick+1.11f*Curl,
                                                 Side*(27.51f*Extend+8.13f*Flick-1.11f*Curl),
                                                 Side*(2.06f*Open+1.93f*Flick)));
            P.Local[H+1]=Fingers*Palm;
            P.Local[H+3]=Palm;
        }
        return P;
    }
}
