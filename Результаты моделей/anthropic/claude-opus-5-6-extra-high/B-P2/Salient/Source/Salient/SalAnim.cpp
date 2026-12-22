#include "SalAnim.h"
#include "Salient.h"
#include "SalAssets.h"
#include "SalNoise.h"
#include "Animation/AnimSequence.h"
#include "AnimationRuntime.h"
#include "TwoBoneIK.h"
using SalNoise::SStep;
struct FKeyV { float t; FVector v; };
static FVector Keys(float t, std::initializer_list<FKeyV> K) { const FKeyV* a = K.begin(); if (t <= a->t) return a->v; for (const FKeyV* b = a + 1; b != K.end(); a = b, ++b) if (t <= b->t) return FMath::Lerp(a->v, b->v, SStep(0.f, 1.f, (t - a->t) / FMath::Max(1e-4f, b->t - a->t))); return a->v; }
static float Bump(float t, float a, float b, float c, float d) { return SStep(a, b, t) * (1 - SStep(c, d, t)); }
void SalHandsAt(const FSalWeapon& W, EWState S, float t, FSalHands& O)
{
	O = FSalHands(); if (!W.D) return; const FSalWMeta& M = FSalArsenal::Meta(W.D->Id); const FVector L = M.Left, Mg = M.Mag, Ax = M.MagAxis.GetSafeNormal(); const EWClass C = W.D->Class; O.Left = L; const FVector Pouch(-14, -26, -34);
	switch (S)
	{
	case EWState::Raise: O.GunP = FVector(-6, 4, -22) * (1 - SStep(0.f, 1.f, t)); O.GunR = FRotator(-38, 22, 14) * (1 - SStep(0.f, 0.95f, t)); break;
	case EWState::Lower: O.GunP = FVector(-6, 4, -24) * SStep(0.f, 1.f, t); O.GunR = FRotator(-40, 22, 14) * SStep(0.f, 1.f, t); break;
	case EWState::Reload: case EWState::ReloadEmpty:
	{
		const bool E = S == EWState::ReloadEmpty; const float k = E ? 0.80f : 1.f; const float u = t / k;	// the tactical part takes 80% of an empty reload
		if (C == EWClass::Launcher)
		{
			const float a = Bump(t, 0.f, 0.14f, 0.82f, 1.f); O.GunP = FVector(-4, -4, -16) * a; O.GunR = FRotator(24, -14, -10) * a; const FVector Mz = M.Muzzle + FVector(6, 0, 0); O.Left = Keys(t, { { 0.05f, L }, { 0.22f, Pouch }, { 0.40f, Pouch }, { 0.58f, Mz + FVector(26, 0, 2) }, { 0.76f, Mz + FVector(-6, 0, 0) }, { 0.84f, Mz + FVector(-6, 0, 0) }, { 1.f, L } }); O.LeftW = 1 - Bump(t, 0.05f, 0.2f, 0.85f, 1.f); O.bMag = t > 0.44f; O.Mag = t < 0.76f ? Keys(t, { { 0.44f, FVector(-60, -30, -50) }, { 0.58f, FVector(32, 0, 0) }, { 0.76f, FVector::ZeroVector } }) : FVector::ZeroVector; break;
		}
		if (C == EWClass::LMG)
		{
			const float a = Bump(t, 0.f, 0.09f, 0.88f, 1.f); O.GunP = FVector(-2, -3, 3) * a; O.GunR = FRotator(10, -6, -16) * a; O.Cover = Bump(t, 0.10f, 0.18f, 0.70f, 0.77f); const FVector Cv = FVector(16, -1, 13), Bx = Mg - Ax * 9 + FVector(0, -5, 0);
			O.Left = Keys(t, { { 0.03f, L }, { 0.10f, Cv }, { 0.18f, Cv + FVector(-10, 0, 9) }, { 0.28f, Bx }, { 0.34f, Bx - Ax * 18 }, { 0.42f, Pouch }, { 0.48f, Pouch }, { 0.58f, Bx - Ax * 16 }, { 0.62f, Bx }, { 0.68f, Cv + FVector(-8, 0, 8) }, { 0.77f, Cv }, { 0.86f, FVector(10, 4, 8) }, { 0.90f, FVector(1, 4, 8) }, { 1.f, L } }); O.LeftW = 1 - Bump(t, 0.03f, 0.10f, 0.90f, 1.f); O.bMag = t < 0.40f || t > 0.48f; O.Mag = t < 0.45f ? Keys(t, { { 0.28f, FVector::ZeroVector }, { 0.34f, -Ax * 18 }, { 0.42f, Pouch - Bx } }) : Keys(t, { { 0.48f, Pouch - Bx }, { 0.58f, -Ax * 16 }, { 0.62f, FVector::ZeroVector } }); O.Bolt = Bump(t, 0.86f, 0.90f, 0.905f, 0.92f); break;
		}
		const float a = Bump(u, 0.f, 0.13f, 0.80f, 1.f); const bool P = C == EWClass::Pistol; O.GunP = (P ? FVector(-7, -3, 1.5f) : FVector(-3.5f, -2.5f, 2.2f)) * a; O.GunR = (P ? FRotator(18, -8, -26) : FRotator(13, -7, -20)) * a; const float hit = Bump(u, 0.60f, 0.64f, 0.645f, 0.72f); O.GunP += FVector(0, 0, 1.0f) * hit; O.GunR += FRotator(2.6f, 0, 1.5f) * hit; const float pull = Bump(u, 0.20f, 0.25f, 0.27f, 0.36f); O.GunR += FRotator(-2.2f, 0, -2) * pull;
		const FVector Gr = Mg - Ax * (P ? 9.f : 11.f) + FVector(0, -1.5f, 0), Dn = -Ax * 17 + FVector(1.5f, -2, 0);
		O.Left = Keys(u, { { 0.03f, L }, { 0.18f, Gr }, { 0.22f, Gr }, { 0.31f, Gr + Dn }, { 0.40f, Pouch }, { 0.46f, Pouch }, { 0.57f, Gr + Dn }, { 0.63f, Gr }, { 0.68f, Gr }, { E ? 0.80f : 1.f, E ? Gr + FVector(0, 0, 3) : L } }); O.LeftW = 1 - Bump(u, 0.03f, 0.16f, E ? 9.f : 0.82f, E ? 10.f : 1.f); O.LeftR = FRotator(0, 0, 0);
		O.bMag = u < 0.39f || u > 0.45f; O.Mag = u < 0.42f ? Keys(u, { { 0.22f, FVector::ZeroVector }, { 0.31f, Dn }, { 0.40f, Pouch - Gr } }) : Keys(u, { { 0.45f, Pouch - Gr }, { 0.57f, Dn }, { 0.63f, FVector::ZeroVector } }); O.MagR = FRotator(14, 0, 0) * (u < 0.42f ? SStep(0.31f, 0.40f, u) : 1 - SStep(0.45f, 0.57f, u));
		if (E) { O.Bolt = t < 0.875f ? 1.f : 0.f; const FVector Cat = P ? FVector(4, -3, 5) : FVector(10, -3.5f, 5); if (u > 0.70f) { O.Left = Keys(t, { { 0.56f, Gr }, { 0.80f, Cat + FVector(0, -4, 0) }, { 0.86f, Cat }, { 0.90f, Cat }, { 1.f, L } }); O.LeftW = SStep(0.9f, 1.f, t); O.GunR += FRotator(0, 3, 9) * Bump(t, 0.70f, 0.82f, 0.9f, 1.f); O.GunP += FVector(-0.6f, 0, 0) * Bump(t, 0.865f, 0.875f, 0.88f, 0.93f); } } break;
	}
	case EWState::ShellIn: { const float a = 1; O.GunP = FVector(-3, -3, 2) * a; O.GunR = FRotator(16, -8, -34) * a; const FVector Pt = Mg - Ax * 3; O.Left = Keys(t, { { 0.f, Pt }, { 0.22f, Pouch * 0.6f }, { 0.36f, Pouch * 0.6f }, { 0.66f, Pt - Ax * 5 }, { 0.84f, Pt }, { 1.f, Pt } }); O.LeftW = 0; O.bMag = t > 0.32f && t < 0.84f; O.Mag = Keys(t, { { 0.34f, Pouch * 0.6f - Pt }, { 0.66f, -Ax * 5 }, { 0.84f, FVector(3, 0, 2) } }); break; }
	case EWState::Bolt: { const float up = Bump(t, 0.10f, 0.26f, 0.74f, 0.90f), bk = Bump(t, 0.28f, 0.46f, 0.54f, 0.72f); O.BoltLift = up; O.Bolt = bk; const float a = Bump(t, 0.02f, 0.2f, 0.78f, 1.f); O.GunR = FRotator(3.5f, 1.5f, 7) * a; O.GunP = FVector(-1.5f, 0.5f, -1) * a; O.RightW = 1 - a; O.Right = FVector(7, 5.5f, 5) + M.Bolt * bk + FVector(0, -1.5f, 3.5f) * up; break; }
	case EWState::Melee: { const float a = Bump(t, 0.f, 0.20f, 0.30f, 0.60f), b = Bump(t, 0.18f, 0.34f, 0.45f, 0.9f); O.GunP = FVector(-12, 6, -4) * a + FVector(14, -10, 4) * b; O.GunR = FRotator(-10, 30, 25) * a + FRotator(8, -50, -20) * b; break; }
	case EWState::Throw: { O.bHideGun = false; const float a = Bump(t, 0.f, 0.22f, 0.86f, 1.f); O.GunP = FVector(-8, 6, -20) * a; O.GunR = FRotator(-30, 30, 20) * a; O.LeftW = 1 - a; O.Left = Keys(t, { { 0.f, L }, { 0.24f, FVector(18, -18, 6) }, { 0.42f, FVector(-4, -26, 24) }, { 0.56f, FVector(44, -10, 26) }, { 0.70f, FVector(34, 2, 2) }, { 1.f, L } }); O.Item = t < 0.53f ? 1 : 0; break; }
	case EWState::Heal: case EWState::Medkit: case EWState::Plate: case EWState::Radio: { const float a = Bump(t, 0.f, 0.12f, 0.90f, 1.f); O.GunP = FVector(-10, 10, -26) * a; O.GunR = FRotator(-42, 34, 24) * a; O.LeftW = 1 - a; const float w = FMath::Sin(t * 26.f); O.Left = FMath::Lerp(L, S == EWState::Radio ? FVector(10, -16, 16) : S == EWState::Plate ? FVector(10 + 2 * w, -6, -4 + (1 - t) * 14) : FVector(20 + 3 * w, -4 + 3 * FMath::Cos(t * 26.f), 2), (double)a); O.Item = S == EWState::Heal ? 4 : S == EWState::Medkit ? 5 : S == EWState::Plate ? 6 : 8; break; }
	default: break;
	}
}
// ------------------------------------------------------------------ assets
USalAnimSet* USalAnimSet::Get()
{
	static TWeakObjectPtr<USalAnimSet> S; if (S.IsValid()) return S.Get(); auto* A = NewObject<USalAnimSet>(GetTransientPackage()); A->AddToRoot(); S = A; auto& G = USalAssets::Get(); static const TCHAR* D[] = { TEXT("Fwd"), TEXT("Fwd_Right"), TEXT("Right"), TEXT("Bwd_Right"), TEXT("Bwd"), TEXT("Bwd_Left"), TEXT("Left"), TEXT("Fwd_Left") };
	for (auto* d : D) { A->Walk.Add(G.Anim(FString::Printf(TEXT("Rifle/Walk/MF_Rifle_Walk_%s"), d))); A->Jog.Add(G.Anim(FString::Printf(TEXT("Rifle/Jog/MF_Rifle_Jog_%s"), d))); } A->Idle = G.Anim(TEXT("Rifle/MF_Rifle_Idle_ADS")); A->Pistol = G.Anim(TEXT("Pistol/MF_Pistol_Idle_ADS")); A->Fall = G.Anim(TEXT("Rifle/Jump/MM_Rifle_Jump_Fall_Loop")); for (const TCHAR* d : { TEXT("Death/MM_Death_Front_01"), TEXT("Death/MM_Death_Front_02"), TEXT("Death/MM_Death_Front_03"), TEXT("Death/MM_Death_Back_01"), TEXT("Death/MM_Death_Left_01"), TEXT("Death/MM_Death_Right_01") }) A->Death.Add(G.Anim(d)); return A;
}
void FSalAnimProxy::PreUpdate(UAnimInstance* I, float Dt) { FAnimInstanceProxy::PreUpdate(I, Dt); In = CastChecked<USalAnim>(I)->In; Set = USalAnimSet::Get(); }
void FSalAnimProxy::PostUpdate(UAnimInstance* I) const { FAnimInstanceProxy::PostUpdate(I); USalAnim* A = CastChecked<USalAnim>(I); A->Out.Gun = Gun; A->Out.bValid = bGunOk; }
void FSalAnimProxy::Update(float Dt)
{
	Dt = FMath::Min(Dt, 0.1f); T += Dt; const float Sp = FMath::Sqrt(In.Fwd * In.Fwd + In.Right * In.Right); const float k = 1 - FMath::Exp(-Dt * 10); WF += (In.Fwd - WF) * k; WR += (In.Right - WR) * k; Move += ((Sp > 12 ? 1.f : 0.f) - Move) * k; Jog += (FMath::Clamp((Sp - 210) / 170, 0.f, 1.f) - Jog) * k; const float Auth = FMath::Lerp(190.f, 480.f, Jog); const float Rate = FMath::Clamp(Sp / Auth, 0.45f, 1.45f); Phase = FMath::Frac(Phase + Dt * Rate / FMath::Lerp(1.05f, 0.72f, Jog)); Idle += Dt;
}
void FSalAnimProxy::Bones(const FBoneContainer& BC)
{
	if (Serial == BC.GetSerialNumber()) return; Serial = BC.GetSerialNumber(); static const FName N[NumB] = { "pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02", "head", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "lowerarm_twist_01_l", "lowerarm_twist_02_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "lowerarm_twist_01_r", "lowerarm_twist_02_r", "thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r", "index_01_l", "middle_01_l", "pinky_01_l", "index_01_r", "middle_01_r", "pinky_01_r", "thumb_01_r" };
	for (int32 i = 0; i < NumB; i++) { const int32 m = BC.GetPoseBoneIndexForBoneName(N[i]); B[i] = m == INDEX_NONE ? -1 : BC.MakeCompactPoseIndex(FMeshPoseBoneIndex(m)).GetInt(); } bRel = false;
}
bool FSalAnimProxy::Evaluate(FPoseContext& O)
{
	if (!Set || !Set->Idle) { O.ResetToRefPose(); return true; } const FBoneContainer& BC = O.Pose.GetBoneContainer(); Bones(BC); const int32 NB = O.Pose.GetNumBones(); if (NB < 10) { O.ResetToRefPose(); return true; } FCompactPose& P = O.Pose; auto CI = [](int32 i) { return FCompactPoseBoneIndex(i); };
	auto Sample = [&](FPoseContext& X, const UAnimSequence* S, float t, bool bLoop) { if (!S) { X.ResetToRefPose(); return; } FAnimationPoseData D(X); S->GetAnimationPose(D, FAnimExtractContext(double(bLoop ? FMath::Fmod(t, S->GetPlayLength()) : FMath::Min(t, S->GetPlayLength() - 0.001f)), false, {}, bLoop)); }; auto Blend = [&](FPoseContext& A, FPoseContext& X, float wA) { FPoseContext R(O); FAnimationPoseData a(A), x(X), r(R); FAnimationRuntime::BlendTwoPosesTogether(a, x, wA, r); A = R; };
	auto Par = [&](int32 i) { return BC.GetParentBoneIndex(CI(i)).GetInt(); };
	auto Solve = [&](int32 from = 0) { C.SetNum(NB); for (int32 i = from; i < NB; i++) { const int32 p = Par(i); C[i] = p < 0 ? P[CI(i)] : P[CI(i)] * C[p]; } };
	if (In.Mode == EPose::Dead) { const auto* S = Set->Death.IsValidIndex(In.DeathAnim) ? Set->Death[In.DeathAnim].Get() : Set->Death[0].Get(); Sample(O, S, In.DeathT, false); bGunOk = false; return true; }
	// hand frames relative to the gun, taken once from the authored aiming pose
	if (!bRel) { FPoseContext I(O); Sample(I, Set->Idle, 0, false); TArray<FTransform> K; K.SetNum(NB); for (int32 i = 0; i < NB; i++) { const int32 p = Par(i); K[i] = p < 0 ? I.Pose[CI(i)] : I.Pose[CI(i)] * K[p]; } if (B[HaR] >= 0 && B[IdxR] >= 0 && B[ThbR] >= 0 && B[HaL] >= 0) { const FTransform G(FRotationMatrix::MakeFromXZ(FVector(0, 1, 0), FVector(0, 0, 1)).ToQuat(), (K[B[ThbR]].GetLocation() + K[B[IdxR]].GetLocation()) * 0.5 + FVector(0, -1.2, 0.8)); HandRRel = K[B[HaR]].GetRelativeTransform(G); const FVector h = K[B[HaL]].GetLocation(), f = (K[B[MidL]].GetLocation() - h).GetSafeNormal(), n = FVector::CrossProduct(K[B[IdxL]].GetLocation() - h, K[B[PkL]].GetLocation() - h).GetSafeNormal(); const FTransform Pm(FRotationMatrix::MakeFromXZ(f, n).ToQuat(), h + (K[B[MidL]].GetLocation() - h) * 0.82 + n * 2.6); HandLRel = K[B[HaL]].GetRelativeTransform(Pm); } bRel = true; }
	const bool bFP = In.Mode == EPose::FPArms; Sample(O, In.bPistol ? Set->Pistol : Set->Idle, bFP ? 0 : Idle, true);
	if (!bFP)
	{
		if (In.Mode == EPose::Air || In.Mode == EPose::Freefall || In.Mode == EPose::Chute || In.Mode == EPose::Swim) { FPoseContext A(O); Sample(A, Set->Fall, T, true); Blend(O, A, 0.0f); }
		else if (Move > 0.02f && In.Mode == EPose::Ground)
		{
			float a = FMath::Atan2(WR, WF) / (PI / 4); if (a < 0) a += 8; const int32 i0 = FMath::FloorToInt(a) & 7, i1 = (i0 + 1) & 7; const float f = a - FMath::FloorToFloat(a); const float j = Jog * (1 - In.Crouch) ; auto Set8 = [&](const TArray<TObjectPtr<UAnimSequence>>& L, FPoseContext& R) { const UAnimSequence* A = L[f < 0.5f ? i0 : i1]; Sample(R, A, Phase * (A ? A->GetPlayLength() : 1), true); if (f > 0.12f && f < 0.88f) { FPoseContext X(O); const UAnimSequence* Q = L[f < 0.5f ? i1 : i0]; Sample(X, Q, Phase * (Q ? Q->GetPlayLength() : 1), true); Blend(R, X, f < 0.5f ? 1 - f : f); } };
			FPoseContext M(O); if (j > 0.98f) Set8(Set->Jog, M); else { Set8(Set->Walk, M); if (j > 0.02f) { FPoseContext J(O); Set8(Set->Jog, J); Blend(M, J, 1 - j); } } Blend(O, M, 1 - Move);
		}
	}
	Solve(); if (B[HaR] < 0 || B[Sp3] < 0) { bGunOk = false; return true; }
	const FVector X(1, 0, 0), Y(0, 1, 0), Z(0, 0, 1);	// component space: +Y forward, +X left (mannequin), +Z up
	auto RotCS = [&](int32 b, const FQuat& Q) { if (b < 0) return; const int32 p = Par(b); const FQuat PQ = p < 0 ? FQuat::Identity : C[p].GetRotation(); P[CI(b)].SetRotation((PQ.Inverse() * Q * C[b].GetRotation()).GetNormalized()); Solve(b); };
	auto IK = [&](int32 a, int32 b, int32 c, const FTransform& E, const FVector& Pole, float w) { if (a < 0 || b < 0 || c < 0 || w <= 0.001f) return; FTransform A = C[a], J = C[b], H = C[c]; const FTransform Ew = w >= 0.999f ? E : [&] { FTransform q; q.Blend(H, E, w); return q; }(); AnimationCore::SolveTwoBoneIK(A, J, H, Pole, Ew.GetLocation(), true, 1.0, bFP ? 1.35 : 1.06); H.SetRotation(Ew.GetRotation()); const int32 p = Par(a); P[CI(a)] = p < 0 ? A : A.GetRelativeTransform(C[p]); const FTransform A2 = p < 0 ? A : P[CI(a)] * C[p]; P[CI(b)] = J.GetRelativeTransform(A2); P[CI(c)] = H.GetRelativeTransform(J); Solve(a); };
	const float Dg = PI / 180;
	if (!bFP)
	{
		const FTransform FtL = C[B[FoL]], FtR = C[B[FoR]]; float Cr = In.Crouch * (1 - In.Prone), Pr = In.Prone; FVector Pel = C[B[Pelvis]].GetLocation(); const float Lt = In.Lean;
		if (In.Mode == EPose::Seat || In.Mode == EPose::PlaneSit)
		{
			P[CI(B[Pelvis])].SetLocation(P[CI(B[Pelvis])].GetLocation() + (Par(B[Pelvis]) >= 0 ? C[Par(B[Pelvis])].InverseTransformVector(FVector(0, -Pel.Y, 52 - Pel.Z)) : FVector::ZeroVector)); Solve(); for (int32 s = 0; s < 2; s++) { const float x = s ? -15 : 15; FTransform F = s ? FtR : FtL; F.SetLocation(FVector(x, 44, 12)); IK(B[s ? ThR : ThL], B[s ? CaR : CaL], B[s ? FoR : FoL], F, FVector(x * 1.3f, 90, 90), 1); }
		}
		else if (In.Mode == EPose::Freefall)
		{
			const FQuat Q(X, -78 * Dg); const int32 r = B[Pelvis]; const FVector p0 = C[r].GetLocation(); RotCS(r, Q); const FQuat q2(X, 24 * Dg); for (int32 b : { B[Sp2], B[Sp4], B[Neck1], B[Head] }) RotCS(b, FQuat(X, 11 * Dg)); const float w = FMath::Sin(T * 7) * 2; for (int32 s = 0; s < 2; s++) { const float x = s ? -1 : 1; FTransform F = C[B[s ? FoR : FoL]]; F.SetLocation(C[r].GetLocation() + FVector(x * 30, -62 + w, 34)); IK(B[s ? ThR : ThL], B[s ? CaR : CaL], B[s ? FoR : FoL], F, C[r].GetLocation() + FVector(x * 40, -40, -60), 1); FTransform H = C[B[s ? HaR : HaL]]; H.SetLocation(C[B[Sp5]].GetLocation() + FVector(x * 58, 26 + w, 12 - w)); IK(B[s ? UpR : UpL], B[s ? LoR : LoL], B[s ? HaR : HaL], H, C[B[Sp5]].GetLocation() + FVector(x * 60, -30, -20), 1); }
		}
		else if (In.Mode == EPose::Chute)
		{
			for (int32 s = 0; s < 2; s++) { const float x = s ? -1 : 1; FTransform F = s ? FtR : FtL; F.SetLocation(Pel + FVector(x * 11, 10 + 3 * FMath::Sin(T * 1.3f + s), -78)); IK(B[s ? ThR : ThL], B[s ? CaR : CaL], B[s ? FoR : FoL], F, Pel + FVector(x * 16, 90, -40), 1); FTransform H = C[B[s ? HaR : HaL]]; H.SetLocation(C[B[Head]].GetLocation() + FVector(x * 27, 6, 16)); IK(B[s ? UpR : UpL], B[s ? LoR : LoL], B[s ? HaR : HaL], H, C[B[Head]].GetLocation() + FVector(x * 60, -20, -30), 1); }
		}
		else if (In.Mode == EPose::Swim) { const FQuat Q(X, -58 * Dg); RotCS(B[Pelvis], Q); for (int32 b : { B[Sp3], B[Neck1], B[Head] }) RotCS(b, FQuat(X, 16 * Dg)); const float a = T * 3.4f; for (int32 s = 0; s < 2; s++) { const float x = s ? -1 : 1; FTransform F = C[B[s ? FoR : FoL]]; F.AddToTranslation(FVector(0, 0, 16 * FMath::Sin(T * 8 + s * PI))); IK(B[s ? ThR : ThL], B[s ? CaR : CaL], B[s ? FoR : FoL], F, C[B[s ? CaR : CaL]].GetLocation() + FVector(0, 10, -30), 1); const FVector c = C[B[Sp5]].GetLocation(); FTransform H = C[B[s ? HaR : HaL]]; H.SetLocation(c + FVector(x * (24 + 20 * FMath::Cos(a)), 40 + 26 * FMath::Sin(a), -2)); IK(B[s ? UpR : UpL], B[s ? LoR : LoL], B[s ? HaR : HaL], H, c + FVector(x * 70, 0, -40), 1); } }
		else if (Pr > 0.01f)
		{
			const FQuat Q(X, -84 * Dg * Pr); const int32 r = B[Pelvis]; RotCS(r, Q); FVector d = C[r].GetLocation(); d = FVector(-d.X, -34 - d.Y, 17 - d.Z) * Pr; P[CI(r)].AddToTranslation(Par(r) >= 0 ? C[Par(r)].InverseTransformVector(d) : d); Solve(); for (int32 b : { B[Sp2], B[Sp3], B[Sp4], B[Sp5] }) RotCS(b, FQuat(X, (6.5f + In.Pitch * 0.12f) * Dg * Pr)); for (int32 b : { B[Neck1], B[Neck2], B[Head] }) RotCS(b, FQuat(X, (17 + In.Pitch * 0.1f) * Dg * Pr));
			const float cr = Move * FMath::Sin(Phase * 2 * PI); for (int32 s = 0; s < 2; s++) { const float x = s ? -1 : 1; FTransform F = s ? FtR : FtL; const FVector h = C[B[Pelvis]].GetLocation(); const float k = Move * 0.5f * (1 + (s ? cr : -cr)); F.SetLocation(h + FVector(x * (18 + 10 * k), -84 + 34 * k, -8)); F.SetRotation(Q * F.GetRotation()); IK(B[s ? ThR : ThL], B[s ? CaR : CaL], B[s ? FoR : FoL], F, h + FVector(x * (30 + 60 * k), -36, 4), Pr); }
		}
		else
		{
			const float dz = -40 * Cr - 5 * In.Sprint - 3.f * (1 - Move); const FVector d(Lt * -14, -10 * Cr + 3 * In.Sprint, dz); const int32 r = B[Pelvis]; P[CI(r)].AddToTranslation(Par(r) >= 0 ? C[Par(r)].InverseTransformVector(d) : d); Solve(); const float bend = 16 * Cr + 13 * In.Sprint + 3 * Jog; RotCS(B[Sp1], FQuat(X, -bend * Dg)); const float pt = In.Pitch; for (int32 b : { B[Sp2], B[Sp3], B[Sp4], B[Sp5] }) RotCS(b, FQuat(X, (pt * 0.20f + bend * 0.16f) * Dg) * FQuat(Y, -Lt * 5.5f * Dg) * FQuat(Z, In.Twist * 0.25f * Dg)); RotCS(B[Head], FQuat(X, (pt * 0.12f + bend * 0.25f) * Dg) * FQuat(Y, Lt * 9 * Dg));
			FTransform L = FtL, R = FtR; if (Cr > 0.01f) { const FVector o(3, 15 * Cr, 0), q(-3, -20 * Cr, 0); L.AddToTranslation(o * (1 - Move * 0.7f)); R.AddToTranslation(q * (1 - Move * 0.7f)); } if (Cr > 0.01f || Lt != 0 || In.Sprint > 0.01f || Move < 0.99f) { IK(B[ThL], B[CaL], B[FoL], L, C[B[CaL]].GetLocation() + FVector(8, 90, 10), 1); IK(B[ThR], B[CaR], B[FoR], R, C[B[CaR]].GetLocation() + FVector(-8, 90, 10), 1); }
		}
	}
	// ---- arms follow the gun
	bGunOk = false; if (In.bGun && (bFP || In.Mode == EPose::Ground || In.Mode == EPose::Air || In.Mode == EPose::Seat || In.Mode == EPose::PlaneStand || In.Mode == EPose::PlaneSit))
	{
		if (bFP) Gun = In.FPGun;
		else
		{
			FQuat Aim = FRotationMatrix::MakeFromXZ(Y, Z).ToQuat(); const FQuat LA(X, (In.Pitch + In.Kick * 1.6f) * Dg); FQuat G = LA * Aim; const FVector Sh = C[B[UpR]].GetLocation(); FVector Loc; if (In.bPistol) Loc = C[B[Sp5]].GetLocation() + G.RotateVector(FVector(50, 3, 12)); else if (In.bLauncher) Loc = Sh + G.RotateVector(FVector(16, -6, 6)); else Loc = Sh + G.RotateVector(FVector(9 - In.Kick, -9, 1 + In.Ads * 5)) - G.RotateVector(In.Stock);
			if (In.Prone > 0.4f) Loc = C[B[Head]].GetLocation() + G.RotateVector(FVector(16, 5, -19)); const float lw = In.Low; if (lw > 0.001f) { G = G * FQuat(FRotator(FMath::Lerp(0.f, In.bPistol ? -40.f : -34.f, lw), FMath::Lerp(0.f, -38.f, lw), FMath::Lerp(0.f, 14.f, lw))); Loc += FVector(6, -14, -17) * lw; } G = G * FQuat(In.H.GunR); Loc += G.RotateVector(In.H.GunP); Gun = FTransform(G, Loc);
		}
		const FQuat GQ = Gun.GetRotation(); FTransform RT = HandRRel * Gun; if (In.H.RightW < 0.999f) { const FVector c = Gun.TransformPosition(In.H.Right); RT.SetLocation(FMath::Lerp(c, RT.GetLocation(), (double)In.H.RightW)); } auto Shoulder = [&](int32 b, const FVector& Base, const FVector& Hand) { const int32 pa = Par(b); if (pa < 0) return; P[CI(b)].SetLocation(C[pa].InverseTransformPosition(Hand + (Base - Hand).GetClampedToMaxSize(49))); Solve(b); }; if (bFP) Shoulder(B[UpR], In.FpSh[1], RT.GetLocation()); const FVector ShR = C[B[UpR]].GetLocation(); FVector ShL = C[B[UpL]].GetLocation(); IK(B[UpR], B[LoR], B[HaR], RT, FMath::Lerp(ShR, RT.GetLocation(), 0.4) + GQ.RotateVector(FVector(-22, 34, -48)), 1);
		FVector N = In.LeftN, F = In.LeftF; const float o = 1 - In.H.LeftW; if (o > 0) { N = FMath::Lerp(N, FVector(0.1, 0.9, 0.3), (double)o); F = FMath::Lerp(F, FVector(0.75, 0.25, 0.6), (double)o); } const FTransform Pm(FRotationMatrix::MakeFromXZ(F.GetSafeNormal(), N.GetSafeNormal()).ToQuat(), In.H.Left); const FTransform LT = HandLRel * (Pm * Gun); if (bFP) { Shoulder(B[UpL], In.FpSh[0], LT.GetLocation()); ShL = C[B[UpL]].GetLocation(); } IK(B[UpL], B[LoL], B[HaL], LT, FMath::Lerp(ShL, LT.GetLocation(), 0.45) + GQ.RotateVector(FVector(-8, -26, -52)), 1); bGunOk = true;
		// forearm twist follows the wrist
		for (int32 s = 0; s < 2; s++) { const int32 lo = B[s ? LoR : LoL], ha = B[s ? HaR : HaL], t1 = B[s ? LtR1 : LtL1], t2 = B[s ? LtR2 : LtL2]; if (lo < 0 || ha < 0) continue; const FQuat q = P[CI(ha)].GetRotation(), r = BC.GetRefPoseTransform(CI(ha)).GetRotation(); FQuat d = q * r.Inverse(); FQuat Sw, Tw; d.ToSwingTwist(FVector(1, 0, 0), Sw, Tw); float an = Tw.GetTwistAngle(FVector(1, 0, 0)); an = FMath::UnwindRadians(an); if (t1 >= 0) P[CI(t1)].SetRotation(FQuat(FVector(1, 0, 0), an * 0.72f) * BC.GetRefPoseTransform(CI(t1)).GetRotation()); if (t2 >= 0) P[CI(t2)].SetRotation(FQuat(FVector(1, 0, 0), an * 0.36f) * BC.GetRefPoseTransform(CI(t2)).GetRotation()); }
	}
	else if (In.bHandTargets) { for (int32 s = 0; s < 2; s++) { const FVector t = s ? In.HandR : In.HandL; FTransform H = C[B[s ? HaR : HaL]]; H.SetLocation(t); const FVector Sh = C[B[s ? UpR : UpL]].GetLocation(); IK(B[s ? UpR : UpL], B[s ? LoR : LoL], B[s ? HaR : HaL], H, FMath::Lerp(Sh, t, 0.5) + FVector(s ? -40 : 40, -10, -40), 1); } }
	return true;
}
