#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "SalWeapons.h"
#include "SalAnim.generated.h"
class UAnimSequence;

enum class EPose : uint8 { Ground, Air, Swim, Freefall, Chute, Seat, FPArms, PlaneStand, PlaneSit, Dead };
/** where hands, magazine and bolt are during weapon handling; shared by first and third person */
struct FSalHands { FVector GunP = FVector::ZeroVector; FRotator GunR = FRotator::ZeroRotator; float LeftW = 1; FVector Left = FVector::ZeroVector; FRotator LeftR = FRotator::ZeroRotator; FVector Mag = FVector::ZeroVector; FRotator MagR = FRotator::ZeroRotator; bool bMag = true; float Bolt = 0, BoltLift = 0, Cover = 0; FVector Right = FVector::ZeroVector; float RightW = 1; bool bHideGun = false; int32 Item = 0; /* 1 frag 2 smoke 3 flash 4 bandage 5 medkit 6 plate 7 knife 8 radio */ };
enum class EWState : uint8 { Ready, Raise, Lower, Reload, ReloadEmpty, ShellIn, Bolt, Throw, Heal, Medkit, Plate, Melee, Radio };
void SalHandsAt(const FSalWeapon& W, EWState S, float t, FSalHands& O);

struct FSalAnimIn
{
	EPose Mode = EPose::Ground; float Fwd = 0, Right = 0, Crouch = 0, Prone = 0, Sprint = 0, Lean = 0, Pitch = 0, Kick = 0, Low = 0, Ads = 0, Twist = 0; bool bGun = false, bPistol = false, bLauncher = false; FSalHands H; FVector Stock = FVector(-28, 0, 2), Left = FVector(30, 0, 3), LeftN = FVector(0, 0.3, 0.95), LeftF = FVector(0.77, 0.63, 0.1), RightP = FVector(1, 0, -3);
	FVector FpSh[2] = { FVector::ZeroVector, FVector::ZeroVector }; FTransform FPGun; /* component space gun for the first person arms */ FVector HandL = FVector::ZeroVector, HandR = FVector::ZeroVector; bool bHandTargets = false; int32 DeathAnim = 0; float DeathT = 0; float TimeScale = 1;
};
struct FSalAnimOut { FTransform Gun; bool bValid = false; };

USTRUCT()
struct FSalAnimProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()
	FSalAnimProxy() {} FSalAnimProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override; virtual void Update(float Dt) override; virtual bool Evaluate(FPoseContext& O) override; virtual void PostUpdate(UAnimInstance* I) const override;
	FSalAnimIn In; float Phase = 0, Idle = 0, WF = 0, WR = 0, Move = 0, Jog = 0, T = 0; FTransform Gun; bool bGunOk = false; const class USalAnimSet* Set = nullptr;
private:
	void Bones(const FBoneContainer& BC); int32 Serial = -1; enum { Pelvis, Sp1, Sp2, Sp3, Sp4, Sp5, Neck1, Neck2, Head, ClavL, UpL, LoL, HaL, LtL1, LtL2, ClavR, UpR, LoR, HaR, LtR1, LtR2, ThL, CaL, FoL, ThR, CaR, FoR, IdxL, MidL, PkL, IdxR, MidR, PkR, ThbR, NumB }; int32 B[NumB]; TArray<FTransform> C;
	FTransform HandRRel, HandLRel; bool bRel = false;
};

/** shared animation assets */
UCLASS()
class USalAnimSet : public UObject
{
	GENERATED_BODY()
public:
	static USalAnimSet* Get(); UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Walk; UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Jog; UPROPERTY() TObjectPtr<UAnimSequence> Idle; UPROPERTY() TObjectPtr<UAnimSequence> Pistol; UPROPERTY() TObjectPtr<UAnimSequence> Fall; UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Death;
};
UCLASS(Transient)
class USalAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	FSalAnimIn In; FSalAnimOut Out;
protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FSalAnimProxy(this); } virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* P) override { delete P; }
};
