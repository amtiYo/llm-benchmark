#include "SalWeapons.h"
#include "Salient.h"
#include "SalAssets.h"
const TArray<FSalWeaponDef>& FSalArsenal::All()
{
	using C = EWClass; static const TArray<FSalWeaponDef> T = {
	//  id      name        description                              class       cal         mag rpm  modes v0     dmg  drag     pen  recV  recH  kick  hip   ads    adsT  rel   relE  kg   loud foley              case               optic   tier range pel
	{ "mk4",  TEXT("MK4 Carbine"),   TEXT("5.56 mm assault rifle"),     C::Rifle,   ECal::C556, 30, 780, 5, 88400, 31, 0.00098f, 14, 0.52f, 0.20f, 1.00f, 2.3f, 0.055f, 0.24f, 2.1f, 2.7f, 3.4f, 1.0f, TEXT("rifle"),   TEXT("SM_case_556"), "holo",  1, 22000, 1 },
	{ "ak",   TEXT("KV-74M"),        TEXT("7.62x39 assault rifle"),     C::Rifle,   ECal::C762, 30, 620, 5, 72500, 37, 0.00125f, 18, 0.72f, 0.30f, 1.30f, 2.6f, 0.075f, 0.27f, 2.4f, 3.1f, 3.8f, 1.05f, TEXT("ak"),     TEXT("SM_case_762"), "rds",   1, 19000, 1 },
	{ "sr17", TEXT("SR-17H"),        TEXT("7.62x51 battle rifle"),      C::Battle,  ECal::C762, 20, 590, 5, 80500, 44, 0.00082f, 26, 0.88f, 0.30f, 1.50f, 2.8f, 0.055f, 0.29f, 2.3f, 3.0f, 4.1f, 1.1f, TEXT("rifle"),   TEXT("SM_case_762"), "x4",    2, 28000, 1 },
	{ "mk20", TEXT("MK20 DMR"),      TEXT("7.62x51 marksman rifle"),    C::DMR,     ECal::C762, 20, 330, 1, 83000, 56, 0.00076f, 28, 1.05f, 0.26f, 1.60f, 3.4f, 0.022f, 0.33f, 2.4f, 3.1f, 5.0f, 1.1f, TEXT("rifle"),   TEXT("SM_case_762"), "lpvo",  2, 45000, 1 },
	{ "awr",  TEXT("AWR .338"),      TEXT("bolt-action sniper rifle"),  C::Sniper,  ECal::C338, 10, 46,  1, 93500, 108, 0.00048f, 40, 2.90f, 0.40f, 3.40f, 5.0f, 0.008f, 0.42f, 2.9f, 3.7f, 6.8f, 1.35f, TEXT("sniper"), TEXT("SM_case_338"), "sniper", 3, 90000, 1 },
	{ "m250", TEXT("M250 SAW"),      TEXT("belt-fed light machine gun"), C::LMG,    ECal::C556, 150, 800, 4, 91500, 32, 0.00098f, 15, 0.46f, 0.32f, 0.95f, 4.2f, 0.090f, 0.44f, 5.4f, 6.2f, 7.6f, 1.1f, TEXT("lmg"),     TEXT("SM_case_556"), "holo",  2, 26000, 1 },
	{ "mx5",  TEXT("MX5 SD"),        TEXT("9 mm submachine gun"),       C::SMG,     ECal::C9,   30, 820, 5, 40000, 24, 0.00150f, 5,  0.33f, 0.18f, 0.62f, 1.7f, 0.110f, 0.19f, 2.1f, 2.7f, 2.7f, 0.8f, TEXT("smg"),     TEXT("SM_case_9"),   "rds",   0, 9000,  1 },
	{ "pdw",  TEXT("PDW-46"),        TEXT("compact 4.6 mm PDW"),        C::SMG,     ECal::C9,   40, 950, 5, 68000, 23, 0.00190f, 9,  0.30f, 0.20f, 0.55f, 1.6f, 0.100f, 0.18f, 1.9f, 2.5f, 2.1f, 0.8f, TEXT("smg"),     TEXT("SM_case_9"),   "rds",   1, 10000, 1 },
	{ "m1014", TEXT("M1014"),        TEXT("semi-auto 12 gauge"),        C::Shotgun, ECal::C12,  7,  210, 1, 40500, 15, 0.00550f, 2,  1.90f, 0.50f, 2.60f, 3.6f, 2.300f, 0.24f, 0.55f, 0.9f, 3.8f, 1.2f, TEXT("shotgun"), TEXT("SM_case_12ga"), "rds",  0, 3500,  9 },
	{ "m18",  TEXT("M18"),           TEXT("9 mm service pistol"),       C::Pistol,  ECal::C9,   17, 420, 1, 36500, 25, 0.00170f, 4,  0.85f, 0.28f, 1.10f, 1.4f, 0.150f, 0.15f, 1.5f, 1.9f, 0.8f, 0.75f, TEXT("pistol"), TEXT("SM_case_9"),   NAME_None, 0, 5000, 1 },
	{ "rpg7", TEXT("RPG-7V"),        TEXT("shoulder-fired rocket launcher"), C::Launcher, ECal::Rocket, 1, 30, 1, 11500, 0, 0, 0, 2.6f, 0.6f, 4.0f, 3.0f, 0.12f, 0.45f, 3.6f, 3.6f, 7.0f, 1.4f, TEXT("lmg"), TEXT(""), NAME_None, 2, 26000, 1 },
	{ "fim",  TEXT("FIM-92"),        TEXT("heat-seeking anti-air missile"), C::Launcher, ECal::Missile, 1, 20, 1, 3000, 0, 0, 0, 1.6f, 0.4f, 3.0f, 3.0f, 0.10f, 0.5f, 4.2f, 4.2f, 15.0f, 1.3f, TEXT("lmg"), TEXT(""), NAME_None, 2, 200000, 1 } }; return T;
}
const FSalWeaponDef* FSalArsenal::Find(FName Id) { for (auto& D : All()) if (D.Id == Id) return &D; return nullptr; }
const TArray<FSalOpticDef>& FSalArsenal::Optics() { static const TArray<FSalOpticDef> T = { { "rds", TEXT("Micro red dot"), 1.15f, 3.9f }, { "holo", TEXT("Holographic sight"), 1.25f, 3.9f }, { "x4", TEXT("4x prism scope"), 4.f, 3.85f }, { "lpvo", TEXT("1-6x variable scope"), 6.f, 4.f }, { "sniper", TEXT("5-25x sniper scope"), 10.f, 4.f } }; return T; }
float FSalWeapon::ZoomFactor() const { if (Optic.IsNone()) return 1.12f; if (Optic == "sniper") return Zoom > 0.5f ? 14.f : 7.f; if (Optic == "lpvo") return Zoom > 0.5f ? 1.3f : 5.f; for (auto& O : FSalArsenal::Optics()) if (O.Id == Optic) return O.Zoom; return 1.12f; }
const TCHAR* FSalArsenal::CalName(ECal C) { static const TCHAR* N[] = { TEXT("5.56 mm"), TEXT("7.62 mm"), TEXT("9 mm"), TEXT(".338"), TEXT("12 ga"), TEXT("Rocket"), TEXT("Missile"), TEXT("") }; return N[(int32)C]; }
int32 FSalArsenal::CalMax(ECal C) { static const int32 N[] = { 300, 240, 240, 50, 56, 4, 3, 0 }; return N[(int32)C]; }
static TSharedPtr<FJsonObject> WObj(FName Id) { for (const TCHAR* P : { TEXT("guns_a"), TEXT("guns_b") }) if (auto W = USalAssets::Obj(USalAssets::Get().Meta(P), TEXT("weapons"))) if (auto O = USalAssets::Obj(W, *Id.ToString())) return O; return nullptr; }
const FSalWMeta& FSalArsenal::Meta(FName Id)
{
	static TMap<FName, FSalWMeta> C; if (auto* P = C.Find(Id)) return *P; FSalWMeta& M = C.Add(Id); auto O = WObj(Id); using A = USalAssets;
	M.Muzzle = A::Vec(O, TEXT("muzzle"), FVector(50, 0, 6)); auto E = A::Obj(O, TEXT("eject")); M.Eject = A::Vec(E, TEXT("pos"), FVector(11, 2, 6)); M.EjectDir = A::Vec(E, TEXT("dir"), FVector(-0.2, 0.9, 0.35)); M.Optic = A::Vec(O, TEXT("optic_mount"), FVector(8, 0, 9)); auto L = A::Obj(O, TEXT("left_hand")); M.Left = A::Vec(L, TEXT("pos"), FVector(30, 0, 3)); M.LeftN = A::Vec(L, TEXT("normal"), FVector(0, 0.3, 0.95)); M.LeftF = A::Vec(L, TEXT("fingers"), FVector(0.77, 0.63, 0.1));
	M.Right = A::Vec(A::Obj(O, TEXT("right_hand")), TEXT("pos"), FVector(1, 0, -3)); auto G = A::Obj(O, TEXT("mag")); M.Mag = A::Vec(G, TEXT("pos"), FVector(12, 0, 4)); M.MagAxis = A::Vec(G, TEXT("axis"), FVector(0, 0, 1)); M.Bolt = A::Vec(O, TEXT("bolt_travel"), FVector(-8, 0, 0)); M.Charge = A::Vec(O, TEXT("charge_travel"), FVector(-8, 0, 0)); M.Stock = A::Vec(O, TEXT("stock"), FVector(-28, 0, 2)); auto S = A::Obj(O, TEXT("sight_iron")); M.IronZ = A::Num(S, TEXT("eye_z"), 12); M.IronRear = A::Num(S, TEXT("rear_x"), 0); M.IronFront = A::Num(S, TEXT("front_x"), 40);
	auto T = A::Obj(O, TEXT("trigger")); M.TrigPivot = T ? A::Vec(T, TEXT("pivot")) : A::Vec(O, TEXT("trigger_pivot"), FVector(5, 0, 2)); M.TrigDeg = T ? A::Num(T, TEXT("pull_deg"), 12) : A::Num(O, TEXT("trigger_pull_deg"), 12); M.BoltLift = A::Num(O, TEXT("bolt_lift_deg"), 0); const TArray<TSharedPtr<FJsonValue>>* X; M.bHasMuzzleMount = O && O->TryGetArrayField(TEXT("muzzle_mount"), X); M.MuzzleMount = A::Vec(O, TEXT("muzzle_mount"), M.Muzzle); M.bHasLaser = O && O->TryGetArrayField(TEXT("laser_mount"), X); M.LaserMount = A::Vec(O, TEXT("laser_mount")); M.bHasGrip = O && O->TryGetArrayField(TEXT("foregrip_mount"), X); M.GripMount = A::Vec(O, TEXT("foregrip_mount")); M.bRail = A::Num(O, TEXT("rail_len"), 0) > 5; return M;
}
const FSalOMeta& FSalArsenal::Optic(FName Id)
{
	static TMap<FName, FSalOMeta> C; if (auto* P = C.Find(Id)) return *P; FSalOMeta& M = C.Add(Id); auto O = USalAssets::Obj(USalAssets::Obj(USalAssets::Get().Meta(TEXT("guns_b")), TEXT("optics")), *Id.ToString()); using A = USalAssets; M.EyeZ = A::Num(O, TEXT("eye_z"), 3.9); M.WinX = A::Num(O, TEXT("window_x"), -3); M.WinW = A::Num(O, TEXT("window_w"), 2.2); M.WinH = A::Num(O, TEXT("window_h"), 2.2); M.Relief = A::Num(O, TEXT("eye_relief_x"), -12); M.Zoom = A::Num(O, TEXT("zoom"), 1); M.Len = A::Num(O, TEXT("length"), 7); return M;
}
const FSalWeaponDef* FSalArsenal::Random(FRandomStream& R, int32 Tier)
{
	float S = 0; auto W = [&](const FSalWeaponDef& D) { const int32 d = D.Tier - Tier; float w = d > 1 ? 0.f : d == 1 ? 0.18f : d == 0 ? 1.f : d == -1 ? 0.6f : 0.25f; if (D.Class == EWClass::Launcher) w *= 0.35f; if (D.Class == EWClass::Pistol) w *= Tier == 0 ? 0.6f : 0.15f; if (D.Class == EWClass::Sniper) w *= 0.7f; return w; }; for (auto& D : All()) S += W(D); float x = R.FRand() * S; for (auto& D : All()) if ((x -= W(D)) <= 0) return &D; return &All()[0];
}
FSalWeapon FSalArsenal::Make(const FSalWeaponDef* D, FRandomStream& R, float Mods)
{
	FSalWeapon W; W.D = D; W.Ammo = D->Mag; W.Mode = D->Modes & 4 ? 4 : 1; const FSalWMeta& M = Meta(D->Id); if (D->Class == EWClass::Launcher) return W; if (D->Class == EWClass::Sniper) W.Optic = "sniper"; else if (D->Class == EWClass::DMR) W.Optic = R.FRand() < 0.7f ? "lpvo" : "x4"; else if (M.bRail && R.FRand() < Mods) { const float r = R.FRand(); W.Optic = D->Class == EWClass::SMG || D->Class == EWClass::Shotgun ? (r < 0.6f ? "rds" : "holo") : r < 0.32f ? "rds" : r < 0.62f ? "holo" : r < 0.88f ? "x4" : "lpvo"; } if (W.Optic.IsNone() && D->Id == "mx5") W.Optic = "rds";
	W.bSupp = M.bHasMuzzleMount && D->Class != EWClass::LMG && R.FRand() < Mods * 0.3f; W.bGrip = M.bHasGrip && R.FRand() < Mods * 0.6f; W.bLaser = M.bHasLaser && R.FRand() < Mods * 0.35f; return W;
}
