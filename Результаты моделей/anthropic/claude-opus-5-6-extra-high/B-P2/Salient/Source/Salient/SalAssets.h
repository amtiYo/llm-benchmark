#pragma once
#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Dom/JsonObject.h"
#include "SalAssets.generated.h"
class UStaticMesh; class USkeletalMesh; class UTexture; class UMaterialInterface; class USoundWave; class UAnimSequence; class UFont;

/** Name -> asset lookup with caching. All generated art lives flat in /Game/Art/<Kind>/<Name>. Gameplay metadata comes from Content/Data/<pack>.json */
UCLASS()
class USalAssets : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	static USalAssets& Get();
	virtual void Initialize(FSubsystemCollectionBase& C) override; virtual void Deinitialize() override;
	UStaticMesh* Mesh(FName N, bool bQuiet = false); USkeletalMesh* Skel(FName N); UTexture* Tex(FName N); UMaterialInterface* Mat(FName N); USoundWave* Snd(FName N); UAnimSequence* Anim(const FString& RelPath);
	bool Has(FName N);
	TSharedPtr<FJsonObject> Meta(const FString& Pack);
	static FVector Vec(const TSharedPtr<FJsonObject>& O, const TCHAR* K, FVector Def = FVector::ZeroVector);
	static double Num(const TSharedPtr<FJsonObject>& O, const TCHAR* K, double Def = 0);
	static TSharedPtr<FJsonObject> Obj(const TSharedPtr<FJsonObject>& O, const TCHAR* K);
private:
	UObject* Load(const TCHAR* Kind, FName N, UClass* C, bool bQuiet);
	UPROPERTY() TMap<FString, TObjectPtr<UObject>> Cache; TMap<FString, TSharedPtr<FJsonObject>> Metas; static USalAssets* I;
};
