#include "SalGameMode.h"
#include "Salient.h"
#include "Engine/Engine.h"
#include "SalAssets.h"
#include "SalTerrain.h"
#include "SalSky.h"
#include "SalTest.h"
#include "HAL/IConsoleManager.h"
#include "SalMatch.h"
#include "SalView.h"
#include "SalSoldier.h"
#include "SalBuildings.h"
#include "SalFoliage.h"
#include "SalAudio.h"
#include "SalFx.h"
#include "Components/StaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Async/Async.h"
#include "Kismet/GameplayStatics.h"
#include "Engine/World.h"
#include "GameFramework/DefaultPawn.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "GameFramework/GameUserSettings.h"
#include "GenericPlatform/GenericApplication.h"

bool ASalGameMode::bAuto = false; int32 ASalGameMode::NextSeed = 0;
ASalIsland::ASalIsland() { RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); Terrain = CreateDefaultSubobject<USalTerrainComponent>("Terrain"); Terrain->SetupAttachment(RootComponent); Sea = CreateDefaultSubobject<UStaticMeshComponent>("Sea"); Sea->SetupAttachment(RootComponent); Sea->SetCollisionEnabled(ECollisionEnabled::NoCollision); Sea->SetCastShadow(false); Sea->SetBoundsScale(3); Sea->bAffectDynamicIndirectLighting = false; Sea->bAffectDistanceFieldLighting = false; }
void ASalIsland::Build(TSharedPtr<FSalWorld> InW) { W = InW; Terrain->Build(W, USalAssets::Get().Mat(TEXT("M_terrain"))); }
void ASalIsland::Ocean() { Sea->SetStaticMesh(USalAssets::Get().Mesh("SM_ocean")); if (auto* M = USalAssets::Get().Mat("M_water")) { SeaM = UMaterialInstanceDynamic::Create(M, this); SeaM->SetTextureParameterValue(TEXT("HeightTex"), Terrain->HeightTex); Sea->SetMaterial(0, SeaM); } }

ASalGameMode::ASalGameMode() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PrePhysics; DefaultPawnClass = nullptr; PlayerControllerClass = ASalPC::StaticClass(); bStartPlayersAsSpectators = true; }
ASalGameMode* ASalGameMode::Get(const UObject* C) { return C && C->GetWorld() ? C->GetWorld()->GetAuthGameMode<ASalGameMode>() : nullptr; }
void ASalGameMode::InitGame(const FString& M, const FString& O, FString& E) { Super::InitGame(M, O, E); }
/** borderless full screen in desktop points: on a Retina MacBook that is a sharp 1.5 megapixels, dynamic resolution handles the rest */
static void FullScreenOnce()
{
	static bool bDone = false; if (bDone || FParse::Param(FCommandLine::Get(), TEXT("windowed")) || GIsEditor) return; bDone = true;
	FDisplayMetrics M; FDisplayMetrics::RebuildDisplayMetrics(M); int32 W = M.PrimaryDisplayWidth, H = M.PrimaryDisplayHeight; UE_LOG(LogSalient, Display, TEXT("display %dx%d"), W, H); if (W < 640 || H < 400) return;
	if (UGameUserSettings* G = GEngine ? GEngine->GetGameUserSettings() : nullptr) { G->SetFullscreenMode(EWindowMode::WindowedFullscreen); G->SetScreenResolution(FIntPoint(W, H)); G->SetVSyncEnabled(true); G->ApplyResolutionSettings(false); G->ConfirmVideoMode(); G->SaveSettings(); } else FSystemResolution::RequestResolutionChange(W, H, EWindowMode::WindowedFullscreen);
}
void ASalGameMode::BeginPlay()
{ GAreScreenMessagesEnabled = false; if (FParse::Param(FCommandLine::Get(), TEXT("salfs")) || !FCString::Strifind(FCommandLine::Get(), TEXT("saltest="))) FullScreenOnce();
	Super::BeginPlay(); ASalMatch::Opt.Load(); Sky = GetWorld()->SpawnActor<ASalSky>(); Sky->Apply(ESalWeather::ClearMorning, 40); FString X; if (FParse::Value(FCommandLine::Get(), TEXT("saltest="), X)) { GetWorld()->SpawnActor<ASalTest>(); return; }
	int32 S = NextSeed ? NextSeed : ASalMatch::Opt.Seed; FParse::Value(FCommandLine::Get(), TEXT("seed="), S); NextSeed = 0; if (S <= 0) S = FMath::Rand32() % 999983 + 1; if (FParse::Param(FCommandLine::Get(), TEXT("salauto"))) bAuto = true; bPending = bAuto; bAuto = false; GenerateIsland(S);
}
void ASalGameMode::NewMatch()
{
	if (Phase == ESalPhase::Menu && Stage >= 9) { Begin(); return; } if (Phase == ESalPhase::Menu || Phase == ESalPhase::Generating) { bPending = true; return; } bAuto = true; UGameplayStatics::SetGamePaused(this, false); UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Island"));
}
void ASalGameMode::Begin(bool bSkip)
{
	Phase = ESalPhase::Playing; Fade = 1; bPending = false; auto* M = GetWorld()->SpawnActor<ASalMatch>(); if (ASalMatch::Opt.Weather >= 0) { W->Weather = (ESalWeather)FMath::Min(ASalMatch::Opt.Weather, (int32)ESalWeather::Num - 1); Sky->Apply(W->Weather, W->SunYaw); } M->Start(W, bSkip); if (auto* PC = Cast<ASalPC>(GetWorld()->GetFirstPlayerController())) PC->Attach(M->Me);
}
float ASalGameMode::WaterZ(const FVector& P) const
{
	static const struct { double X, Y, Z, W; } K[6] = { { 1.0f, 0.15f, 6100, 30 }, { 0.86f, -0.5f, 3900, 21 }, { 0.7f, 0.71f, 2300, 13 }, { 0.98f, -0.2f, 1450, 8 }, { 0.4f, 0.92f, 900, 5 }, { 0.8f, 0.6f, 560, 3.2f } }; const float gz = W.IsValid() && W->H.Num() && !bGenerating ? W->HeightAt(P.X, P.Y) : -2000.f; const float sh = FMath::Clamp(-gz / 700.f, 0.f, 1.f) * 0.9f + 0.1f; const double T = GetWorld()->GetTimeSeconds(); double z = 0; for (const auto& k0 : K) { const double k = 2 * PI / k0.Z, l = FMath::Sqrt(k0.X * k0.X + k0.Y * k0.Y); z += FMath::Cos(k * (k0.X * P.X + k0.Y * P.Y) / l - FMath::Sqrt(981 * k) * T) * k0.W * Amp * sh; } return z;
}
/** One place for everything that trades looks for frame time. 0 performance, 1 balanced, 2 high, 3 ultra */
void ASalGameMode::Quality(int32 Q)
{
	QSet = Q = FMath::Clamp(Q, 0, 3); struct V { const TCHAR* N; float A[4]; }; static const V T[] = {
		{ TEXT("r.ScreenPercentage"), { 50, 58, 67, 80 } }, { TEXT("r.DynamicRes.MaxScreenPercentage"), { 60, 67, 75, 100 } }, { TEXT("r.DynamicRes.MinScreenPercentage"), { 36, 39, 42, 52 } }, { TEXT("r.DynamicRes.FrameTimeBudget"), { 16.4f, 16.4f, 16.4f, 20.f } }, { TEXT("r.DynamicRes.TargetedGPUHeadRoomPercentage"), { 8, 8, 6, 5 } }, { TEXT("r.DynamicGlobalIlluminationMethod"), { 0, 0, 0, 1 } }, { TEXT("r.ReflectionMethod"), { 2, 2, 2, 2 } }, { TEXT("r.DistanceFieldAO"), { 0, 0, 1, 1 } }, { TEXT("r.AOObjectDistanceField"), { 0, 0, 0, 1 } }, { TEXT("r.AOQuality"), { 1, 1, 2, 2 } }, { TEXT("r.AmbientOcclusionLevels"), { 1, 1, 2, 2 } }, { TEXT("r.SSR.Quality"), { 0, 1, 2, 3 } },
		{ TEXT("r.Shadow.MaxCSMResolution"), { 1024, 1536, 2048, 2048 } }, { TEXT("r.Shadow.CSM.MaxCascades"), { 2, 3, 3, 4 } }, { TEXT("r.ShadowQuality"), { 2, 3, 4, 5 } }, { TEXT("r.Shadow.DistanceScale"), { 0.6f, 0.85f, 1.0f, 1.3f } }, { TEXT("r.Shadow.RadiusThreshold"), { 0.05f, 0.035f, 0.025f, 0.015f } }, { TEXT("r.ContactShadows"), { 0, 0, 1, 1 } },
		{ TEXT("r.VolumetricCloud.ViewRaySampleMaxCount"), { 20, 28, 36, 80 } }, { TEXT("r.VolumetricCloud.DistanceToSampleMaxCount"), { 5, 5, 5, 6 } }, { TEXT("r.VolumetricCloud.ReflectionRaySampleMaxCount"), { 8, 10, 12, 24 } }, { TEXT("r.VolumetricCloud.Shadow.ViewRaySampleMaxCount"), { 5, 6, 8, 14 } }, { TEXT("r.VolumetricCloud.Shadow.ReflectionRaySampleMaxCount"), { 3, 3, 4, 6 } }, { TEXT("r.VolumetricRenderTarget.Mode"), { 2, 2, 2, 1 } }, { TEXT("r.SkyAtmosphere.AerialPerspectiveLUT.FastApplyOnOpaque"), { 1, 1, 1, 1 } }, { TEXT("r.SkyAtmosphere.SampleCountMax"), { 24, 32, 48, 64 } }, { TEXT("r.SkyLight.RealTimeReflectionCapture.TimeSlice"), { 1, 1, 1, 1 } }, { TEXT("r.TSR.History.ScreenPercentage"), { 100, 100, 100, 150 } }, { TEXT("r.TSR.ShadingRejection.Flickering"), { 0, 0, 0, 1 } }, { TEXT("r.TSR.History.UpdateQuality"), { 0, 0, 0, 2 } }, { TEXT("r.TSR.RejectionAntiAliasingQuality"), { 1, 1, 1, 2 } }, { TEXT("r.TSR.Resurrection"), { 0, 0, 0, 0 } }, { TEXT("r.AntiAliasingMethod"), { 2, 4, 4, 4 } }, { TEXT("r.TSR.Velocity.WeightClampingSampleCount"), { 4, 4, 4, 4 } },
		{ TEXT("t.MaxFPS"), { 60, 60, 60, 60 } }, { TEXT("r.BloomQuality"), { 3, 4, 4, 5 } }, { TEXT("r.MaxAnisotropy"), { 2, 4, 8, 8 } }, { TEXT("r.Tonemapper.Quality"), { 2, 3, 5, 5 } }, { TEXT("r.StaticMeshLODDistanceScale"), { 1.5f, 1.2f, 1.0f, 0.75f } }, { TEXT("r.SkeletalMeshLODBias"), { 0, 0, 0, 0 } }, { TEXT("r.ViewDistanceScale"), { 0.7f, 0.85f, 1.0f, 1.3f } }, { TEXT("r.Lumen.FinalGatherMethod"), { 0, 0, 0, 0 } }, { TEXT("r.Streaming.PoolSize"), { 1100, 1500, 1800, 2400 } }, { TEXT("r.DepthOfFieldQuality"), { 0, 0, 0, 0 } }, { TEXT("r.LightFunctionQuality"), { 0, 0, 0, 0 } } };
	for (const V& v : T) if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(v.N)) C->Set(v.A[Q], ECVF_SetByGameOverride); else UE_LOG(LogSalient, Warning, TEXT("no cvar %s"), v.N); IConsoleManager::Get().FindConsoleVariable(TEXT("r.DynamicRes.OperationMode"))->Set(ASalTest::bActive ? 0 : 2, ECVF_SetByGameOverride); if (Stage >= 3) { ASalFoliage* F = ASalFoliage::Get(this); static const float Gd[] = { 3400, 4600, 5600, 8000 }, Gn[] = { 0.55f, 0.8f, 1.0f, 1.25f }; F->GrassDist = Gd[Q]; F->GrassDen = Gn[Q]; }
}
void ASalGameMode::SetGas(const FVector2D& C, float R) { static TWeakObjectPtr<UMaterialParameterCollection> P; if (!P.IsValid()) P = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Art/Materials/MPC_Sal.MPC_Sal")); if (P.IsValid()) if (auto* I = GetWorld()->GetParameterCollectionInstance(P.Get())) { I->SetVectorParameterValue(TEXT("GasCenter"), FLinearColor(C.X, C.Y, 0, 0)); I->SetScalarParameterValue(TEXT("GasRadius"), R); I->GetScalarParameterValue(TEXT("Wind"), Amp); } }
void ASalGameMode::GenerateIsland(int32 Seed)
{
	if (bGenerating) return; bGenerating = true; Stage = -1; Phase = ESalPhase::Generating; W = MakeShared<FSalWorld>(); TSharedPtr<FSalWorld> P = W; GenJob = Async(EAsyncExecution::Thread, [P, Seed]() { P->Generate(Seed); });
}
void ASalGameMode::FinishIsland()
{
	const double T = FPlatformTime::Seconds(); Stage++; switch (Stage) {
	case 0: if (Island) Island->Destroy(); Island = GetWorld()->SpawnActor<ASalIsland>(); Island->Build(W); LoadText = TEXT("Surveying terrain"); break;
	case 1: Sky->Apply(W->Weather, W->SunYaw); Island->Ocean(); LoadText = TEXT("Raising the sea"); break;
	case 2: ASalBuildings::Get(this)->Build(W); LoadText = TEXT("Building towns"); break;
	case 3: ASalFoliage::Get(this)->Build(W); LoadText = TEXT("Growing forests"); break;
	case 4: ASalFx::Get(this); ASalAudio::Get(this); break; default: break; }
	UE_LOG(LogSalient, Display, TEXT("island stage %d in %.2fs"), Stage, FPlatformTime::Seconds() - T); if (Stage >= 6) { Quality(ASalMatch::Opt.Quality); bGenerating = false; Stage = 9; Phase = ESalPhase::Menu; MenuT = 0; if (OnIslandReady) OnIslandReady(); if (bPending) Begin(); }
}
void ASalGameMode::Menu(float Dt)
{
	auto* PC = Cast<ASalPC>(GetWorld()->GetFirstPlayerController()); if (!PC || !PC->View || !W || !W->POIs.Num()) return; PC->Ui(true); PC->View->Mode = ASalView::EMode::Free; MenuT += Dt; const float L = 16; const int32 i = FMath::FloorToInt(MenuT / L); const float t = FMath::Fmod(MenuT, L); Fade = FMath::Max(FMath::Clamp(1 - t / 1.4f, 0.f, 1.f), FMath::Clamp((t - L + 1.f) / 1.f, 0.f, 1.f)); const auto& P = W->POIs[(i * 5 + W->Seed) % W->POIs.Num()]; FRandomStream R(i * 77 + W->Seed); const float d = P.Radius * R.FRandRange(0.7f, 1.05f) + 3500, a = R.FRandRange(0.f, 360.f) + t * (R.FRand() < 0.5f ? 0.7f : -0.7f) * 14000 / d, h = R.FRandRange(900.f, 5200.f); const FVector D = FRotator(0, a, 0).Vector(); FVector Q = P.Pos - D * d + FVector(-D.Y, D.X, 0) * (t - L / 2) * 60; Q.Z = FMath::Max(FMath::Max(0.f, W->HeightAt(Q.X, Q.Y)), FMath::Max(W->HeightAt(P.Pos.X, P.Pos.Y), W->HeightAt(Q.X + D.X * 4000, Q.Y + D.Y * 4000))) + h; PC->View->FreeP = Q; PC->View->FreeR = (P.Pos + FVector(0, 0, 500) + FVector(D.Y, -D.X, 0) * d * 0.16f - Q).Rotation();
}
void ASalGameMode::Tick(float Dt)
{
	Super::Tick(Dt); if (Stage >= 9 && QSet != ASalMatch::Opt.Quality && !ASalTest::bActive) Quality(ASalMatch::Opt.Quality); if (Sky && !ASalTest::bActive) Sky->UserExp = FMath::Log2(ASalMatch::Opt.Bright); if (bGenerating) { LoadProgress = Stage < 0 ? W->Progress * 0.7f : 0.7f + 0.05f * Stage; if (GenJob.IsReady()) FinishIsland(); } else if (Phase == ESalPhase::Menu && !ASalTest::bActive) Menu(FMath::Min(Dt, 0.05f)); else if (Phase == ESalPhase::Playing) Fade = FMath::Max(0.f, Fade - Dt / 2.2f);
	if (Island) if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { FVector L; FRotator R; PC->GetPlayerViewPoint(L, R); Island->Terrain->SetViewOrigin(L); Island->Sea->SetWorldLocation(FVector(L.X, L.Y, 0)); if (ASalTest::bActive && !ASalMatch::Get(this) && Stage >= 9) ASalFoliage::Get(this)->View(L, R.Vector()); } auto* M = ASalMatch::Get(this); SetGas(M ? M->Z.C : FVector2D::ZeroVector, M ? M->Z.R : 900000.f);
}
