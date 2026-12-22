#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalWorldGen.h"
#include "SalSky.generated.h"
class UDirectionalLightComponent; class USkyLightComponent; class USkyAtmosphereComponent; class UExponentialHeightFogComponent; class UVolumetricCloudComponent; class UPostProcessComponent; class UMaterialInstanceDynamic;

/** Sun/moon, atmosphere, clouds, fog, grading. One look per weather preset; also blends screen effects (damage, NVG, gas, scope). */
UCLASS()
class ASalSky : public AActor
{
	GENERATED_BODY()
public:
	ASalSky(); void Apply(ESalWeather W, float SunYaw); virtual void Tick(float Dt) override;
	void Flash(float Strength) { Lightning = Strength; }
	float UserExp = 0, ExpBias = 0; FVector SunDir() const; ESalWeather Weather = ESalWeather::ClearMorning; float Rain = 0; bool bNight = false;
	// screen state written by the local player every frame
	struct FScreen { float Damage = 0, Suppress = 0, NVG = 0, Gas = 0, Mask = 0, Scope = 0, Under = 0, Flashbang = 0, Dead = 0, Thermal = 0, Hurt = 0; } Scr;
	UPROPERTY() TObjectPtr<UDirectionalLightComponent> Sun; UPROPERTY() TObjectPtr<UDirectionalLightComponent> Moon; UPROPERTY() TObjectPtr<USkyLightComponent> SkyL; UPROPERTY() TObjectPtr<USkyAtmosphereComponent> Atmo; UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Fog; UPROPERTY() TObjectPtr<UVolumetricCloudComponent> Clouds; UPROPERTY() TObjectPtr<UPostProcessComponent> PP;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> ScreenFx;
private:
	float Lightning = 0, NextBolt = 8, BaseSky = 1, CabinA = 0; public: float Cabin = 0; private: float FogBase = 0.02f; FLinearColor FogCol; 
};
