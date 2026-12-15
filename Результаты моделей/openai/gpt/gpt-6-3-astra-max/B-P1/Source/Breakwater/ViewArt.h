#pragma once
#include "Geo.h"

class UPointLightComponent;

enum class EViewPose : uint8 { Cabin, Dive, Chute, Ground, Vehicle, Hidden };

struct FViewPose
{
    EViewPose Pose = EViewPose::Ground;
    int32 Slot = 0;
    float Ads = 0.f;            // 0..1, smoothed with camera FOV
    float Reload = 0.f;         // progress from 0 to 1, 0 when inactive
    float SinceShot = 100.f;    // seconds, 0 on shot
    float Movement = 0.f;      // 0..1, walk=0.65
    float Sprint = 0.f;        // 0..1
    float Strafe = 0.f;        // -1..1
    float Vertical = 0.f;      // Signed vertical velocity, cm/s
    float DeltaYaw = 0.f;      // View delta this frame (degrees)
    float DeltaPitch = 0.f;
};

struct FViewArt
{
    // Attach once to persistent, unscaled components owned by actors.
    // CameraParent is in eye space. PlaneParent is level at eye, +X aft.
    void Init(USceneComponent* CameraParent, USceneComponent* PlaneParent, UMaterialInterface* Material);
    void Tick(float Dt, const FViewPose& Pose);
    FVector Muzzle() const; // world location for tracer origin
    UProceduralMeshComponent* Plane = nullptr; // hide by hiding PlaneParent recursively
private:
    struct FWatch
    {
        UProceduralMeshComponent* Hand=nullptr;
        FTransform Dial=FTransform::Identity;
    };
    struct FSlot
    {
        USceneComponent* Root=nullptr;
        UProceduralMeshComponent *Body=nullptr, *Cell=nullptr, *Left=nullptr, *Bolt=nullptr, *Fire=nullptr;
        UProceduralMeshComponent* Eyecup=nullptr;
        FVector Tip = FVector::ZeroVector;
        FWatch Watch;
    };
    FSlot Slots[4];
    FWatch DiveWatch;
    USceneComponent* Eye=nullptr;
    UProceduralMeshComponent* Air[2]{};
    UProceduralMeshComponent* Rig[2]{};
    UProceduralMeshComponent* Strobes=nullptr;
    UPointLightComponent *Flash=nullptr, *Fill=nullptr;
    EViewPose LastPose=EViewPose::Hidden;
    int32 Active=-1;
    float Time=0.f, Transition=0.f, Bob=0.f, Swap=0.f, Spring=0.f, PrevV=0.f, RollKick=0.f, LastShot=0.f;
    float SwayYaw=0.f, SwayPitch=0.f, Move=0.f, Lean=0.f, Run=0.f;
};
