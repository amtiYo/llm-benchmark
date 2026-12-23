#pragma once
#include "ArmPose.inl"

// Visual attachments only. The caller integrates the motion of the spawned effects.
inline const TCHAR* ArmCaseModel(int32 Weapon)
{
    switch(Weapon)
    {
        case 0:
        case 5: return TEXT("ArmCase556");
        case 1: return TEXT("ArmCase762");
        case 6: return TEXT("ArmCase12");
        case 7: return TEXT("ArmCase338");
        case 2:
        case 3: return TEXT("ArmCase9");
        default: return nullptr;
    }
}

inline const TCHAR* ArmRoundModel(int32 Kind)
{
    switch(Kind)
    {
        case 4:
        case 10: return TEXT("ArmRocket");
        case 9: return TEXT("ArmShell");
        case 12: return TEXT("ArmFragLow");
        case 13: return TEXT("ArmTankShell");
        default: return nullptr;
    }
}

struct FArmEjection
{
    const TCHAR* Key;     // null if the current visual has no ejection port
    FTransform Start;     // same space as the input transform
    FVector Out;          // normalized visual direction
    float Delay;          // optional presentation delay, seconds
};

inline FArmEjection ArmEject(int32 Weapon,const FTransform& WeaponFrame,float Scatter=0.f)
{
    const TCHAR* Key=ArmCaseModel(Weapon);
    if(!Key) return {nullptr,FTransform::Identity,FVector::ZeroVector,0.f};
    struct FExit
    {
        FVector Offset;
        FRotator Launch;
        float Delay;
    };
    static const FExit Settings[]={
        {{-.43,.31,.077},{21,104,4},.016f},
        {{-.62,.58,.164},{23,109,6},.026f},
        {{-.29,.38,.032},{18,103,7},.012f},
        {{-1.6,.01,.51},{33,116,2},.015f},
        {{0,0,0},{0,0,0},0.f},
        {{-.37,.76,-.397},{14,101,2},.021f},
        {{-.72,.84,.204},{26,107,9},.029f},
        {{-.43,.326,.219},{29,94,5},.47f},
    };
    const FExit& V=Settings[Weapon];
    const float T=FMath::Clamp(Scatter,-1.f,1.f);
    const FRotator Move=V.Launch+FRotator(7.f*T,12.f*T,0);
    const FVector Out=WeaponFrame.TransformVectorNoScale(Move.RotateVector(FVector(1,0,0)));
    const FRotator StartAngle=FRotator(10.3f+6.7f*T,15.2f+6.3f*T,9.3f*T);
    const FTransform Local(StartAngle,ArmSpec(Weapon).Eject+V.Offset);
    return {Key,Local*WeaponFrame,Out,V.Delay};
}
