#pragma once

#include "CoreMinimal.h"
#include "ACTypes.generated.h"

DECLARE_LOG_CATEGORY_EXTERN(LogAshen, Log, All);

UENUM()
enum class EACPhase : uint8
{
	Menu,
	Generating,
	Plane,
	Combat,
	Ended
};

UENUM()
enum class EACItem : uint8
{
	None,
	MK4, KR47, VX9, Sable, Longline, Breach, Sawtooth, P17, Hornet,
	Frag, Smoke,
	Ammo556, Ammo762, Ammo9, Ammo12, Ammo338, Rocket,
	Bandage, Medkit,
	Vest, VestHeavy, Helmet,
	RedDot, ACOG, Scope, Suppressor, Grip,
	COUNT
};

UENUM()
enum class EACAmmo : uint8
{
	None, A556, A762, A9, A12, A338, Rocket, COUNT
};

UENUM()
enum class EACSurface : uint8
{
	Deep, Shallow, Sand, Grass, Dirt, Rock, Snow, Asphalt, Concrete
};

UENUM()
enum class EACFaction : uint8
{
	Independent, Northreach, Halcyon
};

UENUM()
enum class EACStance : uint8
{
	OnFoot, Freefall, Parachute, Swim, Vehicle, Downed, Dead
};

UENUM()
enum class EACWeather : uint8
{
	Golden, Clear, Overcast, Rain, Dusk, Night
};

UENUM()
enum class EACPOI : uint8
{
	FOB, Airfield, Harbor, Village, Radar, Lighthouse, Farm, Camp, Depot
};

struct FACWeaponDef
{
	EACItem Item = EACItem::None;
	const TCHAR* Name = TEXT("");
	EACAmmo Ammo = EACAmmo::None;
	float Damage = 20.f;
	float HeadMult = 1.6f;
	float RPM = 600.f;
	int32 Mag = 30;
	float Reload = 2.1f;
	float ReloadEmpty = 2.6f;
	bool bAuto = true;
	bool bPenetrates = true;
	int32 Pellets = 1;
	float SpreadHip = 1.4f;
	float SpreadADS = 0.22f;
	float SpreadPerShot = 0.16f;
	float MoveSpread = 1.6f;
	float FalloffStart = 4000.f;
	float FalloffEnd = 25000.f;
	float MinDamageMult = 0.45f;
	float ADSFOV = 68.f;
	float ADSTime = 0.22f;
	float LoudRange = 18000.f;
	float ProjectileSpeed = 0.f; // 0 = hitscan
	float Gravity = 0.f;
	float Splash = 0.f;
	FVector HipOffset = FVector(32.f, 16.f, -14.f);
	FRotator HipRot = FRotator(0.f, 1.5f, 0.f);
	FVector ADSOffset = FVector(24.f, 0.f, -10.f);
	FRotator ADSRot = FRotator(0.f, 0.f, 0.f);
	const TCHAR* Mesh = TEXT("SM_MK4");
};

struct FACKillLine
{
	FString Killer;
	FString Victim;
	FString Weapon;
	float Time = 0.f;
	bool bHead = false;
};

const FACWeaponDef& ACWeapon(EACItem Item);
const TArray<FVector2D>& ACRecoil(EACItem Item);
bool ACIsWeapon(EACItem Item);
bool ACIsGun(EACItem Item);
const TCHAR* ACItemName(EACItem Item);
int32 ACItemTier(EACItem Item);
int32 ACWeaponSlot(EACItem Item); // 0 primary, 1 secondary, 2 sidearm, -1 not a gun
