#include "SalAudio.h"
#include "Salient.h"
#include "SalAssets.h"
#include "SalBuildings.h"
#include "SalTest.h"
#include "Components/AudioComponent.h"
#include "Sound/SoundWave.h"
#include "Sound/SoundAttenuation.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"

ASalAudio::ASalAudio() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true; RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }
ASalAudio* ASalAudio::Get(const UObject* C) { static TWeakObjectPtr<ASalAudio> P; if (!C || !C->GetWorld()) return nullptr; if (P.IsValid() && P->GetWorld() == C->GetWorld()) return P.Get(); P = nullptr; { TActorIterator<ASalAudio> I(C->GetWorld()); if (I) P = *I; } if (!P.IsValid()) P = C->GetWorld()->SpawnActor<ASalAudio>(); return P.Get(); }
void ASalAudio::BeginPlay() { Super::BeginPlay(); for (int32 i = 0; i < 40; i++) { auto* A = NewObject<UAudioComponent>(this); A->bAutoDestroy = false; A->bAutoActivate = false; A->SetupAttachment(RootComponent); A->SetUsingAbsoluteLocation(true); A->RegisterComponent(); Pool.Add(A); Prio.Add(0); Started.Add(-100); } }
USoundWave* ASalAudio::Pick(FName B)
{
	auto* L = Bank.Find(B); if (!L) { L = &Bank.Add(B); auto& As = USalAssets::Get(); for (int32 i = 1; i < 12; i++) if (USoundWave* W = As.Snd(FName(*FString::Printf(TEXT("%s_%02d"), *B.ToString(), i)))) L->Add(W); else break; if (!L->Num()) if (USoundWave* W = As.Snd(B)) L->Add(W); if (!L->Num()) UE_LOG(LogSalient, Verbose, TEXT("no sound %s"), *B.ToString()); }
	if (!L->Num()) return nullptr; int32& p = Last.FindOrAdd(B); int32 k = FMath::RandHelper(L->Num()); if (k == p && L->Num() > 1) k = (k + 1) % L->Num(); p = k; return (*L)[k].Get();
}
USoundAttenuation* ASalAudio::Att(float R)
{
	const int32 K = FMath::RoundToInt(FMath::Log2(FMath::Max(R, 200.f)) * 3); if (auto* P = Atts.Find(K)) return *P; auto* A = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& S = A->Attenuation; const float r = FMath::Pow(2.f, K / 3.f); S.bAttenuate = true; S.bSpatialize = true; S.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; S.dBAttenuationAtMax = -52; S.AttenuationShape = EAttenuationShape::Sphere; S.AttenuationShapeExtents = FVector(r * 0.035f); S.FalloffDistance = r; S.bAttenuateWithLPF = true; S.LPFRadiusMin = r * 0.10f; S.LPFRadiusMax = r; S.LPFFrequencyAtMin = 20000; S.LPFFrequencyAtMax = 1400; S.SpatializationAlgorithm = ESoundSpatializationAlgorithm::SPATIALIZATION_Default; S.NonSpatializedRadiusStart = 160; S.NonSpatializedRadiusEnd = 40; return Atts.Add(K, A);
}
UAudioComponent* ASalAudio::Fire(USoundWave* W, const FVector& P, float Vol, float Pitch, float Range, bool b2D, int32 Pr, float LPF)
{
	if (!W || Vol <= 0.004f || !Pool.Num()) return nullptr; const float Now = GetWorld()->GetRealTimeSeconds(); int32 Bi = -1; float Bs = 1e9; for (int32 i = 0; i < Pool.Num(); i++) { if (!Pool[i]->IsPlaying()) { Bi = i; break; } const float s = Prio[i] * 100.f - (Now - Started[i]) * 30.f; if (Prio[i] <= Pr && s < Bs) { Bs = s; Bi = i; } } if (Bi < 0) return nullptr;
	auto* A = Pool[Bi].Get(); if (A->IsPlaying()) A->Stop(); Prio[Bi] = Pr; Started[Bi] = Now; A->SetSound(W); A->bAllowSpatialization = !b2D; A->AttenuationSettings = b2D ? nullptr : Att(Range); A->bOverrideAttenuation = false; A->SetVolumeMultiplier(Vol * MasterVol * (1 - Deaf * 0.8f)); A->SetPitchMultiplier(Pitch); const float L = FMath::Min(LPF, FMath::Lerp(20000.f, 600.f, FMath::Max(Deaf, bMuffled ? 0.9f : 0.f))); A->SetLowPassFilterEnabled(L < 19000); A->SetLowPassFilterFrequency(L); if (!b2D) A->SetWorldLocation(P); A->Play(); return A;
}
void ASalAudio::At(const UObject* C, FName B, const FVector& P, float Vol, float Pitch, float Range, bool bDelay, int32 Pr)
{
	ASalAudio* A = Get(C); if (!A) return; const float d = FVector::Dist(P, A->Ear); if (d > Range * 1.02f) return; float LPF = 20000; if (d > 600 && d < 12000) { const FSalBuilding* X = ASalBuildings::Get(C)->Inside(P), *Y = ASalBuildings::Get(C)->Inside(A->Ear); if (X != Y) LPF = 2600; }
	const float T = bDelay ? d / 34300.f : 0; if (T > 0.03f) A->Dels.Add({ B, P, Vol, Pitch, Range, T, LPF, Pr, false }); else A->Fire(A->Pick(B), P, Vol, Pitch, Range, false, Pr, LPF);
}
void ASalAudio::UI(const UObject* C, FName B, float Vol, float Pitch) { if (ASalAudio* A = Get(C)) A->Fire(A->Pick(B), FVector::ZeroVector, Vol, Pitch, 100, true, 5); }
void ASalAudio::Gun(const UObject* C, FName F, FName Far, const FVector& P, float Loud, bool bOwn, bool bIn, float Pitch)
{
	ASalAudio* A = Get(C); if (!A) return; const float d = FVector::Dist(P, A->Ear), pt = Pitch * FMath::FRandRange(0.975f, 1.025f); if (bOwn) { A->Fire(A->Pick(F), P, 1.0f * Loud, pt, 5000, true, 6); const FName Tl = bIn ? FName("S_tail_indoor") : A->bForest ? FName("S_tail_forest") : FName("S_tail_outdoor"); if (Loud > 0.5f) A->Fire(A->Pick(Tl), P, 0.42f * Loud, FMath::FRandRange(0.94f, 1.06f), 5000, true, 2); return; }
	const float n = 1 - FMath::SmoothStep(5000.f, 16000.f, d); if (n > 0.02f) At(C, F, P, 1.1f * Loud * n, pt, 26000 * FMath::Max(Loud, 0.3f), true, 4); if (d > 4500 && Loud > 0.5f) At(C, Far, P, 1.35f * Loud * FMath::SmoothStep(4500.f, 15000.f, d), pt, 130000, true, 2); else if (d > 1500 && Loud > 0.5f && FMath::FRand() < 0.5f) At(C, A->bForest ? "S_tail_forest" : "S_tail_outdoor", P, 0.4f * Loud, 1, 24000, true, 1);
}
void ASalAudio::Explosion(const UObject* C, const FVector& P, float S, bool bW)
{
	ASalAudio* A = Get(C); if (!A) return; const float d = FVector::Dist(P, A->Ear), pt = FMath::Lerp(1.12f, 0.86f, FMath::Clamp(S / 3.f, 0.f, 1.f)) * FMath::FRandRange(0.95f, 1.05f); if (bW) { At(C, "S_expl_water", P, 1.6f, pt, 60000, true, 5); return; }
	if (d < 5200) At(C, S < 0.7f ? "S_expl_grenade" : "S_expl_close", P, 2.0f, pt, 40000, true, 7); if (d > 3000 && d < 26000) At(C, "S_expl_mid", P, 1.8f * FMath::Min(1.f, 0.5f + S * 0.4f), pt, 60000, true, 6); if (d > 15000) At(C, "S_expl_far", P, 1.6f * FMath::Min(1.f, 0.4f + S * 0.3f), pt, 260000, true, 4); if (d < 900 * FMath::Max(S, 0.6f)) A->Deaf = FMath::Max(A->Deaf, FMath::Clamp(1.1f - d / (900 * FMath::Max(S, 0.6f)), 0.f, 0.95f));
}
UAudioComponent* ASalAudio::Loop(const UObject* C, FName N, USceneComponent* On, float Range, float Vol)
{
	ASalAudio* A = Get(C); USoundWave* W = A ? A->Pick(N) : nullptr; if (!W || !On) return nullptr; W->bLooping = true; auto* K = NewObject<UAudioComponent>(On->GetOwner()); K->bAutoDestroy = false; K->SetSound(W); K->AttenuationSettings = A->Att(Range); K->SetupAttachment(On); K->RegisterComponent(); K->SetVolumeMultiplier(Vol); K->Play(FMath::FRand() * W->Duration * 0.5f); return K;
}
UAudioComponent* ASalAudio::Loop2D(const UObject* C, FName N, float Vol) { ASalAudio* A = Get(C); USoundWave* W = A ? A->Pick(N) : nullptr; if (!W) return nullptr; W->bLooping = true; auto* K = NewObject<UAudioComponent>(A); K->bAutoDestroy = false; K->bAllowSpatialization = false; K->SetSound(W); K->SetupAttachment(A->RootComponent); K->RegisterComponent(); K->SetVolumeMultiplier(FMath::Max(Vol, 0.0001f)); K->Play(); return K; }
void ASalAudio::Say(const UObject* C, FName L, float D, int32 Pr) { if (ASalAudio* A = Get(C)) { for (auto& s : A->Says) if (s.L == L) return; if (A->Says.Num() < 5 || Pr > 1) A->Says.Add({ L, D, Pr }); } }
void ASalAudio::Tick(float Dt)
{
	Super::Tick(Dt); if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { FRotator R; PC->GetPlayerViewPoint(Ear, R); EarF = R.Vector(); } Deaf = FMath::Max(0.f, Deaf - Dt * 0.35f);
	for (int32 i = Dels.Num() - 1; i >= 0; i--) if ((Dels[i].T -= Dt) <= 0) { const FDel D = Dels[i]; Dels.RemoveAtSwap(i); Fire(Pick(D.B), D.P, D.Vol, D.Pitch, D.Range, D.b2D, D.Prio, D.LPF); }
	SayBusy -= Dt; for (auto& s : Says) s.T -= Dt; if (SayBusy <= 0) { int32 b = -1; for (int32 i = 0; i < Says.Num(); i++) if (Says[i].T <= 0 && (b < 0 || Says[i].Prio > Says[b].Prio)) b = i; if (b >= 0) { USoundWave* W = Pick(Says[b].L); Saying = Says[b].L; SayT = GetWorld()->GetTimeSeconds(); SayLen = W ? W->Duration : 2.f; Says.RemoveAt(b); if (W) { Fire(W, FVector::ZeroVector, 0.95f, 1, 100, true, 9); SayBusy = W->Duration + 0.25f; } } }
}
