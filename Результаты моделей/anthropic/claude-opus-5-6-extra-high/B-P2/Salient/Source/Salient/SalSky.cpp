#include "SalSky.h"
#include "Salient.h"
#include "SalAssets.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Components/PostProcessComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Engine/World.h"

ASalSky::ASalSky()
{
	PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	Sun = CreateDefaultSubobject<UDirectionalLightComponent>("Sun"); Sun->SetupAttachment(RootComponent); Sun->SetMobility(EComponentMobility::Movable); Sun->bAtmosphereSunLight = true; Sun->AtmosphereSunLightIndex = 0;
	Moon = CreateDefaultSubobject<UDirectionalLightComponent>("Moon"); Moon->SetupAttachment(RootComponent); Moon->SetMobility(EComponentMobility::Movable); Moon->bAtmosphereSunLight = true; Moon->AtmosphereSunLightIndex = 1; Moon->SetVisibility(false); Moon->ForwardShadingPriority = 0;
	SkyL = CreateDefaultSubobject<USkyLightComponent>("Sky"); SkyL->SetupAttachment(RootComponent); SkyL->SetMobility(EComponentMobility::Movable); SkyL->bRealTimeCapture = true; SkyL->bLowerHemisphereIsBlack = false; SkyL->CastShadows = true; SkyL->MinOcclusion = 0.22f; SkyL->OcclusionTint = FColor(38, 34, 30);
	Atmo = CreateDefaultSubobject<USkyAtmosphereComponent>("Atmo"); Atmo->SetupAttachment(RootComponent); Fog = CreateDefaultSubobject<UExponentialHeightFogComponent>("Fog"); Fog->SetupAttachment(RootComponent); Clouds = CreateDefaultSubobject<UVolumetricCloudComponent>("Clouds"); Clouds->SetupAttachment(RootComponent);
	PP = CreateDefaultSubobject<UPostProcessComponent>("PP"); PP->SetupAttachment(RootComponent); PP->bUnbound = true;
}
FVector ASalSky::SunDir() const { return bNight ? -Moon->GetForwardVector() : -Sun->GetForwardVector(); }
void ASalSky::Apply(ESalWeather W, float Yaw)
{
	Weather = W; bNight = W == ESalWeather::Night; Rain = W == ESalWeather::Rain ? 1.f : 0.f;
	struct P { float Pitch, Lux, Temp, Sky, FogD, FogFall, CloudCov, Mie, Exp, Sat, Contrast; FLinearColor Gain, Shadow; };
	static const P T[] = {
		{ -27, 9.0f, 5900, 1.05f, 0.011f, 0.09f, 0.45f, 0.005f, 1.05f, 1.02f, 1.05f, {1.01f,1.0f,0.98f}, {0.98f,1.0f,1.02f} },	// clear morning
		{ -52, 10.f, 6200, 1.05f, 0.006f, 0.10f, 0.35f, 0.004f, 1.0f, 1.0f, 1.07f, {1.0f,1.0f,1.0f}, {0.98f,1.0f,1.02f} },		// noon
		{ -11.f, 8.0f, 5600, 1.15f, 0.014f, 0.08f, 0.50f, 0.007f, 1.15f, 0.93f, 1.06f, {1.03f,0.99f,0.95f}, {0.96f,0.99f,1.05f} },	// golden hour
		{ -38, 0.7f, 6600, 1.35f, 0.026f, 0.07f, 1.00f, 0.012f, 1.0f, 0.92f, 1.04f, {0.99f,1.0f,1.01f}, {0.99f,1.0f,1.02f} },	// overcast
		{ -34, 0.3f, 6900, 1.35f, 0.045f, 0.06f, 1.00f, 0.020f, 0.85f, 0.86f, 1.06f, {0.97f,1.0f,1.02f}, {0.98f,1.0f,1.03f} },	// rain
		{ -16, 3.0f, 5200, 1.3f, 0.130f, 0.09f, 0.70f, 0.030f, 1.0f, 0.90f, 0.99f, {1.01f,1.0f,0.99f}, {1.0f,1.0f,1.01f} },	// mist
		{ -36, 0.0f, 7500, 1.0f, 0.020f, 0.08f, 0.40f, 0.006f, -0.55f, 0.62f, 1.05f, {0.95f,0.99f,1.06f}, {0.95f,1.0f,1.08f} } };	// night
	const P& p = T[(int32)W];
	auto Set = [&](UDirectionalLightComponent* L, float Lux, float Temp)
	{
		L->SetWorldRotation(FRotator(p.Pitch, Yaw, 0)); L->SetIntensity(Lux); L->bUseTemperature = true; L->SetTemperature(Temp); L->SetLightSourceAngle(W == ESalWeather::Overcast || W == ESalWeather::Rain ? 4.f : 0.55f); L->SetDynamicShadowDistanceMovableLight(26000); L->SetDynamicShadowCascades(3); L->SetCascadeDistributionExponent(3.2f); L->SetCascadeTransitionFraction(0.12f); L->SetShadowDistanceFadeoutFraction(0.15f);
		L->SetShadowBias(0.45f); L->SetShadowSlopeBias(0.6f); L->bCastShadowsOnClouds = false; L->bCastCloudShadows = false; L->ContactShadowLength = 0.03f; L->SetVolumetricScatteringIntensity(1.2f); L->SetCastShadows(Lux > 0.05f); L->DynamicShadowDistanceStationaryLight = 0; L->bCastVolumetricShadow = false; L->SetForwardShadingPriority(1); L->MarkRenderStateDirty();
	};
	Set(Sun, bNight ? 0.f : p.Lux, p.Temp); Sun->SetVisibility(!bNight); Moon->SetVisibility(bNight); if (bNight) { Set(Moon, 0.22f, 8200); Moon->SetAtmosphereSunLight(true); Moon->SetAtmosphereSunLightIndex(0); }
	Atmo->SetMieScatteringScale(p.Mie * 0.55f); Atmo->SetMieAnisotropy(0.76f); Atmo->SetMultiScatteringFactor(1.f); Atmo->SetAerialPespectiveViewDistanceScale(W == ESalWeather::Noon ? 1.0f : 1.5f); SkyL->SetIntensity(p.Sky); SkyL->SetLightColor(bNight ? FLinearColor::White : FLinearColor(1.0f, 0.90f, 0.80f)); SkyL->SetVolumetricScatteringIntensity(1.f); BaseSky = p.Sky; CabinA = 0;
	FogBase = p.FogD; Fog->SetFogDensity(p.FogD); Fog->SetFogHeightFalloff(p.FogFall); Fog->SetWorldLocation(FVector(0, 0, 1500)); Fog->SetFogMaxOpacity(W == ESalWeather::Mist ? 0.97f : 0.9f); Fog->SetStartDistance(W == ESalWeather::Mist ? 300.f : 2500.f); Fog->SetDirectionalInscatteringExponent(22.f); Fog->SetDirectionalInscatteringStartDistance(30000.f); Fog->SetDirectionalInscatteringColor(FLinearColor(0.10f, 0.085f, 0.06f) * (bNight ? 0.02f : p.Lux * 0.03f)); Fog->SetVolumetricFog(false);
	if (W == ESalWeather::Mist || W == ESalWeather::Rain) { FExponentialHeightFogData D; D.FogDensity = p.FogD * 0.35f; D.FogHeightFalloff = 0.02f; D.FogHeightOffset = 4000; Fog->SetSecondFogData(D); }
	const bool bDeck = W == ESalWeather::Rain || W == ESalWeather::Overcast; Clouds->SetLayerBottomAltitude(bDeck ? 1.7f : 2.1f); Clouds->SetLayerHeight(bDeck ? 1.3f : 1.25f); Fog->SetFogInscatteringColor(W == ESalWeather::Rain ? FLinearColor(0.26f, 0.285f, 0.32f) : W == ESalWeather::Overcast ? FLinearColor(0.42f, 0.45f, 0.49f) : FLinearColor::Black); Clouds->SetTracingMaxDistance(38.f); Clouds->SetTracingStartMaxDistance(120.f); Clouds->SetViewSampleCountScale(1.f); Clouds->SetReflectionViewSampleCountScale(1.f); Clouds->SetShadowViewSampleCountScale(1.f); Clouds->SetShadowTracingDistance(1.4f); Clouds->SetSkyLightCloudBottomOcclusion(0.4f); Clouds->SetbUsePerSampleAtmosphericLightTransmittance(false);
	if (UMaterialInterface* M = USalAssets::Get().Mat(TEXT("M_clouds"))) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, this); D->SetScalarParameterValue(TEXT("Coverage"), p.CloudCov); D->SetScalarParameterValue(TEXT("Storm"), W == ESalWeather::Rain ? 1.f : W == ESalWeather::Overcast ? 0.6f : 0.f); D->SetVectorParameterValue(TEXT("DeckL"), W == ESalWeather::Rain ? FLinearColor(0.50f, 0.54f, 0.60f) : W == ESalWeather::Overcast ? FLinearColor(1.05f, 1.09f, 1.15f) : bNight ? FLinearColor(0.002f, 0.003f, 0.005f) : W == ESalWeather::GoldenHour ? FLinearColor(0.30f, 0.24f, 0.24f) : FLinearColor(0.24f, 0.27f, 0.32f)); Clouds->SetMaterial(D); }
	FPostProcessSettings& S = PP->Settings;
#define PPS(F, V) S.bOverride_##F = true; S.F = V
	PPS(AutoExposureMethod, AEM_Histogram); PPS(AutoExposureMinBrightness, bNight ? -4.2f : -2.3f); PPS(AutoExposureMaxBrightness, bNight ? -2.0f : 5.0f); PPS(AutoExposureSpeedUp, 4.f); PPS(AutoExposureSpeedDown, 2.f); ExpBias = p.Exp; PPS(AutoExposureBias, p.Exp); PPS(AutoExposureLowPercent, 40.f); PPS(AutoExposureHighPercent, 90.f);
	PPS(BloomIntensity, 0.42f); PPS(BloomThreshold, -1.f); PPS(LensFlareIntensity, 0.f); PPS(VignetteIntensity, 0.32f); PPS(SceneFringeIntensity, 0.f); PPS(FilmGrainIntensity, bNight ? 0.25f : 0.04f); PPS(FilmGrainIntensityShadows, 1.f); PPS(MotionBlurAmount, 0.f); PPS(LocalExposureHighlightContrastScale, 0.85f); PPS(LocalExposureShadowContrastScale, 0.85f);
	PPS(FilmSlope, 0.90f); PPS(FilmToe, 0.57f); PPS(FilmShoulder, 0.26f); PPS(ColorSaturation, FVector4(p.Sat, p.Sat, p.Sat, 1)); PPS(ColorContrast, FVector4(p.Contrast, p.Contrast, p.Contrast, 1)); PPS(ColorGainHighlights, FVector4(p.Gain.R, p.Gain.G, p.Gain.B, 1)); PPS(ColorGainShadows, FVector4(p.Shadow.R, p.Shadow.G, p.Shadow.B, 1));
	PPS(AmbientOcclusionIntensity, 0.65f); PPS(AmbientOcclusionRadius, 120.f); PPS(LumenSceneLightingQuality, 1.f); PPS(LumenSceneDetail, 1.f); PPS(LumenFinalGatherQuality, 1.f); PPS(LumenMaxTraceDistance, 12000.f); PPS(LumenSceneViewDistance, 12000.f); PPS(LumenSkylightLeaking, 0.06f); PPS(ScreenSpaceReflectionQuality, 35.f); PPS(ScreenSpaceReflectionIntensity, 100.f); PPS(ScreenSpaceReflectionMaxRoughness, 0.35f); PPS(LensFlareTint, FLinearColor::White); PPS(Sharpen, 0.3f);
	if (UMaterialInterface* M = USalAssets::Get().Mat(TEXT("M_screenfx"))) { ScreenFx = UMaterialInstanceDynamic::Create(M, this); S.WeightedBlendables.Array.Empty(); S.WeightedBlendables.Array.Add(FWeightedBlendable(1.f, ScreenFx)); }
	if (UMaterialParameterCollection* C = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Art/Materials/MPC_Sal.MPC_Sal"))) if (auto* I = GetWorld()->GetParameterCollectionInstance(C))
	{ I->SetScalarParameterValue(TEXT("Wet"), Rain > 0 ? 0.85f : W == ESalWeather::Mist ? 0.35f : W == ESalWeather::Overcast ? 0.12f : 0.f); I->SetScalarParameterValue(TEXT("Puddle"), Rain > 0 ? 1.f : W == ESalWeather::Overcast ? 0.35f : 0.12f); I->SetScalarParameterValue(TEXT("Night"), bNight); I->SetScalarParameterValue(TEXT("Wind"), Rain > 0 ? 1.f : W == ESalWeather::Overcast ? 0.7f : 0.4f); const FVector D = SunDir(); I->SetVectorParameterValue(TEXT("SunDir"), FLinearColor(D.X, D.Y, D.Z, 0));
	  const FLinearColor SC = (bNight ? Moon : Sun)->GetColoredLightBrightness(); I->SetVectorParameterValue(TEXT("SunCol"), SC); I->SetVectorParameterValue(TEXT("SkyCol"), bNight ? FLinearColor(0.004f, 0.006f, 0.01f) : (W == ESalWeather::GoldenHour ? FLinearColor(0.5f, 0.55f, 0.7f) : W == ESalWeather::Overcast || W == ESalWeather::Rain ? FLinearColor(0.75f, 0.8f, 0.88f) : FLinearColor(0.75f, 0.95f, 1.25f))); }
}
void ASalSky::Tick(float Dt)
{
	Super::Tick(Dt); if (Rain > 0 && (NextBolt -= Dt) < 0) { Lightning = FMath::FRandRange(0.5f, 1.f); NextBolt = FMath::FRandRange(9.f, 28.f); }
	if (Lightning > 0) { const float f = Lightning * (FMath::FRand() < 0.3f ? 0.2f : 1.f); SkyL->SetIntensity(BaseSky + 5.f * f); Lightning -= Dt * 2.6f; if (Lightning <= 0) SkyL->SetIntensity(BaseSky); }
	if (ScreenFx) { ScreenFx->SetScalarParameterValue(TEXT("Damage"), Scr.Damage); ScreenFx->SetScalarParameterValue(TEXT("Hurt"), Scr.Hurt); ScreenFx->SetScalarParameterValue(TEXT("Suppress"), Scr.Suppress); ScreenFx->SetScalarParameterValue(TEXT("NVG"), Scr.NVG); ScreenFx->SetScalarParameterValue(TEXT("Gas"), Scr.Gas); ScreenFx->SetScalarParameterValue(TEXT("Mask"), Scr.Mask); ScreenFx->SetScalarParameterValue(TEXT("Scope"), Scr.Scope); ScreenFx->SetScalarParameterValue(TEXT("Under"), Scr.Under); ScreenFx->SetScalarParameterValue(TEXT("Flash"), Scr.Flashbang); ScreenFx->SetScalarParameterValue(TEXT("Dead"), Scr.Dead); ScreenFx->SetScalarParameterValue(TEXT("Thermal"), Scr.Thermal); }
	else if (FMath::Abs(CabinA - Cabin) > 0.004f) { CabinA = FMath::FInterpTo(CabinA, Cabin, Dt, 3.5f); SkyL->SetIntensity(BaseSky * (1 - CabinA)); }
	FPostProcessSettings& S = PP->Settings; S.AutoExposureBias = ExpBias + UserExp - FMath::Max(0.f, CabinA - 0.5f) * 3.4f; if (bNight) { S.AutoExposureMinBrightness = FMath::Lerp(-4.2f, -6.5f, Scr.NVG); S.AutoExposureMaxBrightness = FMath::Lerp(-2.f, -4.5f, Scr.NVG); }
}
