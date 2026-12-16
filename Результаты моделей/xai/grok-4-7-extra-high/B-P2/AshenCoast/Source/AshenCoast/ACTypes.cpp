#include "ACTypes.h"

DEFINE_LOG_CATEGORY(LogAshen);

namespace
{
	FACWeaponDef W(EACItem Item, const TCHAR* Name, EACAmmo Ammo, float Damage, float Head, float RPM, int32 Mag,
		float Reload, bool bAuto, float Hip, float ADS, float PerShot, float Move, float Fall0, float Fall1,
		float ADSFOV, float Loud, const TCHAR* Mesh, FVector HipOff, FVector ADSOff)
	{
		FACWeaponDef D;
		D.Item = Item;
		D.Name = Name;
		D.Ammo = Ammo;
		D.Damage = Damage;
		D.HeadMult = Head;
		D.RPM = RPM;
		D.Mag = Mag;
		D.Reload = Reload;
		D.ReloadEmpty = Reload + 0.45f;
		D.bAuto = bAuto;
		D.bPenetrates = Item != EACItem::Breach && Item != EACItem::P17 && Item != EACItem::Hornet;
		D.Pellets = Item == EACItem::Breach ? 8 : 1;
		D.SpreadHip = Hip;
		D.SpreadADS = ADS;
		D.SpreadPerShot = PerShot;
		D.MoveSpread = Move;
		D.FalloffStart = Fall0;
		D.FalloffEnd = Fall1;
		D.MinDamageMult = Item == EACItem::Longline ? 0.85f : (Item == EACItem::Breach ? 0.15f : 0.42f);
		D.ADSFOV = ADSFOV;
		D.ADSTime = Item == EACItem::Longline ? 0.38f : (Item == EACItem::Sawtooth ? 0.34f : 0.2f);
		D.LoudRange = Loud;
		D.Mesh = Mesh;
		D.HipOffset = HipOff;
		D.HipRot = FRotator(0.f, 2.f, 0.f);
		D.ADSOffset = ADSOff;
		D.ADSRot = FRotator(0.f, 0.f, 0.f);
		if (Item == EACItem::Hornet)
		{
			D.ProjectileSpeed = 9000.f;
			D.Gravity = 0.35f;
			D.Splash = 450.f;
			D.bAuto = false;
			D.Mag = 1;
		}
		if (Item == EACItem::Longline)
		{
			D.ProjectileSpeed = 28000.f;
			D.Gravity = 0.55f;
		}
		return D;
	}

	const FACWeaponDef& Table(EACItem Item)
	{
		static const FACWeaponDef Defs[] = {
			W(EACItem::MK4, TEXT("MK4 Carbine"), EACAmmo::A556, 24.f, 1.75f, 740.f, 30, 2.15f, true, 1.35f, 0.18f, 0.14f, 1.5f, 4500.f, 28000.f, 70.f, 19000.f, TEXT("SM_MK4"), FVector(34, 15, -13), FVector(22, 0, -9.5f)),
			W(EACItem::KR47, TEXT("KR-47"), EACAmmo::A762, 33.f, 1.65f, 600.f, 30, 2.35f, true, 1.9f, 0.28f, 0.24f, 1.8f, 4000.f, 26000.f, 68.f, 21000.f, TEXT("SM_KR47"), FVector(36, 16, -14), FVector(24, 0, -10)),
			W(EACItem::VX9, TEXT("Vesper 9"), EACAmmo::A9, 19.f, 1.4f, 920.f, 32, 1.85f, true, 1.7f, 0.32f, 0.10f, 1.3f, 1800.f, 12000.f, 74.f, 12000.f, TEXT("SM_VX9"), FVector(30, 14, -12), FVector(20, 0, -8.5f)),
			W(EACItem::Sable, TEXT("Sable DMR"), EACAmmo::A556, 44.f, 1.95f, 280.f, 20, 2.3f, false, 0.9f, 0.08f, 0.35f, 1.7f, 8000.f, 42000.f, 50.f, 22000.f, TEXT("SM_Sable"), FVector(38, 16, -14), FVector(26, 0, -10)),
			W(EACItem::Longline, TEXT("Longline"), EACAmmo::A338, 105.f, 2.15f, 42.f, 5, 3.4f, false, 2.4f, 0.02f, 1.2f, 3.5f, 15000.f, 60000.f, 18.f, 28000.f, TEXT("SM_Longline"), FVector(42, 18, -15), FVector(30, 0, -11)),
			W(EACItem::Breach, TEXT("Breach 12"), EACAmmo::A12, 12.f, 1.25f, 85.f, 6, 2.8f, false, 4.5f, 2.2f, 0.4f, 2.2f, 600.f, 3500.f, 72.f, 16000.f, TEXT("SM_Breach"), FVector(36, 16, -13), FVector(24, 0, -9)),
			W(EACItem::Sawtooth, TEXT("Sawtooth"), EACAmmo::A556, 26.f, 1.5f, 680.f, 75, 4.2f, true, 2.2f, 0.45f, 0.12f, 2.4f, 5000.f, 30000.f, 66.f, 23000.f, TEXT("SM_Sawtooth"), FVector(40, 18, -15), FVector(28, 0, -11)),
			W(EACItem::P17, TEXT("P-17"), EACAmmo::A9, 22.f, 1.8f, 420.f, 15, 1.55f, false, 1.5f, 0.35f, 0.45f, 1.2f, 2000.f, 9000.f, 72.f, 9000.f, TEXT("SM_P17"), FVector(28, 12, -11), FVector(20, 0, -8)),
			W(EACItem::Hornet, TEXT("Hornet"), EACAmmo::Rocket, 130.f, 1.f, 20.f, 1, 3.2f, false, 1.2f, 0.4f, 0.f, 2.f, 1000.f, 30000.f, 70.f, 8000.f, TEXT("SM_Hornet"), FVector(40, 18, -16), FVector(32, 0, -12)),
		};
		for (const FACWeaponDef& D : Defs)
		{
			if (D.Item == Item)
			{
				return D;
			}
		}
		return Defs[0];
	}
}

const FACWeaponDef& ACWeapon(EACItem Item)
{
	return Table(Item);
}

const TArray<FVector2D>& ACRecoil(EACItem Item)
{
	static const TArray<FVector2D> MK4 = {
		{0.42f, 0.02f}, {0.48f, -0.06f}, {0.55f, 0.10f}, {0.58f, 0.16f}, {0.62f, -0.12f},
		{0.66f, -0.22f}, {0.64f, 0.08f}, {0.60f, 0.20f}, {0.58f, -0.18f}, {0.55f, 0.05f}
	};
	static const TArray<FVector2D> KR = {
		{0.70f, 0.08f}, {0.82f, -0.18f}, {0.95f, 0.28f}, {1.05f, 0.10f}, {1.10f, -0.32f},
		{1.00f, -0.15f}, {0.95f, 0.30f}, {0.90f, -0.22f}
	};
	static const TArray<FVector2D> SMG = {
		{0.28f, 0.04f}, {0.30f, -0.08f}, {0.32f, 0.12f}, {0.30f, -0.10f}, {0.28f, 0.06f}, {0.26f, -0.04f}
	};
	static const TArray<FVector2D> DMR = { {1.15f, 0.04f}, {1.25f, -0.08f} };
	static const TArray<FVector2D> SNIP = { {2.8f, 0.15f} };
	static const TArray<FVector2D> SHOT = { {2.4f, 0.2f} };
	static const TArray<FVector2D> LMG = {
		{0.38f, 0.05f}, {0.42f, -0.08f}, {0.46f, 0.12f}, {0.48f, 0.18f}, {0.50f, -0.16f}, {0.48f, 0.10f}
	};
	static const TArray<FVector2D> PISTOL = { {0.85f, 0.12f}, {0.95f, -0.16f} };
	static const TArray<FVector2D> ROCKET = { {3.5f, 0.f} };
	switch (Item)
	{
	case EACItem::KR47: return KR;
	case EACItem::VX9: return SMG;
	case EACItem::Sable: return DMR;
	case EACItem::Longline: return SNIP;
	case EACItem::Breach: return SHOT;
	case EACItem::Sawtooth: return LMG;
	case EACItem::P17: return PISTOL;
	case EACItem::Hornet: return ROCKET;
	default: return MK4;
	}
}

bool ACIsWeapon(EACItem Item)
{
	return Item >= EACItem::MK4 && Item <= EACItem::Hornet;
}

bool ACIsGun(EACItem Item)
{
	return ACIsWeapon(Item);
}

const TCHAR* ACItemName(EACItem Item)
{
	switch (Item)
	{
	case EACItem::MK4: return TEXT("MK4 Carbine");
	case EACItem::KR47: return TEXT("KR-47");
	case EACItem::VX9: return TEXT("Vesper 9");
	case EACItem::Sable: return TEXT("Sable DMR");
	case EACItem::Longline: return TEXT("Longline");
	case EACItem::Breach: return TEXT("Breach 12");
	case EACItem::Sawtooth: return TEXT("Sawtooth");
	case EACItem::P17: return TEXT("P-17");
	case EACItem::Hornet: return TEXT("Hornet");
	case EACItem::Frag: return TEXT("Frag");
	case EACItem::Smoke: return TEXT("Smoke");
	case EACItem::Ammo556: return TEXT("5.56");
	case EACItem::Ammo762: return TEXT("7.62");
	case EACItem::Ammo9: return TEXT("9mm");
	case EACItem::Ammo12: return TEXT("12 gauge");
	case EACItem::Ammo338: return TEXT(".338");
	case EACItem::Rocket: return TEXT("Rocket");
	case EACItem::Bandage: return TEXT("Bandage");
	case EACItem::Medkit: return TEXT("Medkit");
	case EACItem::Vest: return TEXT("Plate Carrier");
	case EACItem::VestHeavy: return TEXT("Heavy Carrier");
	case EACItem::Helmet: return TEXT("Helmet");
	case EACItem::RedDot: return TEXT("Red Dot");
	case EACItem::ACOG: return TEXT("4x Optic");
	case EACItem::Scope: return TEXT("Sniper Optic");
	case EACItem::Suppressor: return TEXT("Suppressor");
	case EACItem::Grip: return TEXT("Foregrip");
	default: return TEXT("");
	}
}

int32 ACItemTier(EACItem Item)
{
	switch (Item)
	{
	case EACItem::Longline:
	case EACItem::Hornet:
	case EACItem::VestHeavy:
	case EACItem::Scope: return 4;
	case EACItem::Sable:
	case EACItem::Sawtooth:
	case EACItem::ACOG:
	case EACItem::Suppressor: return 3;
	case EACItem::MK4:
	case EACItem::KR47:
	case EACItem::Vest:
	case EACItem::Helmet:
	case EACItem::RedDot:
	case EACItem::Grip: return 2;
	case EACItem::VX9:
	case EACItem::Breach:
	case EACItem::Medkit: return 1;
	default: return 0;
	}
}

int32 ACWeaponSlot(EACItem Item)
{
	switch (Item)
	{
	case EACItem::P17: return 2;
	case EACItem::VX9:
	case EACItem::Breach: return 1;
	case EACItem::MK4:
	case EACItem::KR47:
	case EACItem::Sable:
	case EACItem::Longline:
	case EACItem::Sawtooth:
	case EACItem::Hornet: return 0;
	default: return -1;
	}
}
