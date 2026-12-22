#pragma once
#include "CoreMinimal.h"
#include "SalWeapons.generated.h"
class ASalSoldier; class ASalVehicle; class UStaticMeshComponent;

UENUM() enum class ECal : uint8 { C556, C762, C9, C338, C12, Rocket, Missile, None };
enum class EWClass : uint8 { Rifle, Battle, DMR, Sniper, LMG, SMG, Shotgun, Pistol, Launcher };
enum class EProj : uint8 { Bullet, Pellet, RPG, Stinger, Hellfire, Hydra, Shell, Bomb, Frag, Smoke, Flash, Auto30, HMG, Artillery, C4 };

struct FSalWeaponDef
{
	FName Id; const TCHAR* Name; const TCHAR* Desc; EWClass Class; ECal Cal; int32 Mag; float RPM; uint8 Modes; /*1 semi 2 burst 4 auto*/ float V0; float Dmg; float Drag; float Pen; /*cm of concrete*/
	float RecV, RecH, RecKick; float SpreadHip, SpreadAds; float AdsTime; float Reload, ReloadE; float Weight; float Loud; const TCHAR* Foley; const TCHAR* Case; FName DefOptic; int32 Tier; float BotRange; int32 Pellets;
	bool Bolt() const { return Class == EWClass::Sniper; } bool Tube() const { return Class == EWClass::Shotgun; } bool Launcher() const { return Class == EWClass::Launcher; }
	FString Mesh(const TCHAR* Part) const { return FString::Printf(TEXT("SM_%s_%s"), *Id.ToString(), Part); }
	FName FireSnd() const { return *FString::Printf(TEXT("S_%s_fire"), *Id.ToString()); } FName FarSnd() const { return *FString::Printf(TEXT("S_%s_far"), *Id.ToString()); }
};
struct FSalOpticDef { FName Id; const TCHAR* Name; float Zoom; float Eye; };
struct FSalWeapon
{
	const FSalWeaponDef* D = nullptr; int32 Ammo = 0; bool bChambered = true; FName Optic; bool bSupp = false, bGrip = false, bLaser = false; uint8 Mode = 4; float Heat = 0; float Zoom = 0;
	bool Valid() const { return D != nullptr; } float ZoomFactor() const;
};
/** gameplay metadata of a weapon model, from guns_a/guns_b json */
struct FSalWMeta { FVector Muzzle, Eject, EjectDir, Optic, Left, LeftN, LeftF, Right, Mag, MagAxis, Bolt, Charge, Stock, TrigPivot, MuzzleMount, LaserMount, GripMount; float IronZ = 12, IronRear = 0, IronFront = 40, TrigDeg = 12, BoltLift = 0; bool bRail = true, bHasMuzzleMount = false, bHasLaser = false, bHasGrip = false; };
struct FSalOMeta { float EyeZ = 3.9f, WinX = -3, WinW = 2.2f, WinH = 2.2f, Relief = -12, Zoom = 1, Len = 7; };
struct FSalArsenal
{
	static const TArray<FSalWeaponDef>& All(); static const FSalWeaponDef* Find(FName Id); static const FSalWMeta& Meta(FName Id); static const FSalOMeta& Optic(FName Id); static const TArray<FSalOpticDef>& Optics(); static const TCHAR* CalName(ECal C); static int32 CalMax(ECal C); static const FSalWeaponDef* Random(FRandomStream& R, int32 Tier); static FSalWeapon Make(const FSalWeaponDef* D, FRandomStream& R, float Mods);
};
