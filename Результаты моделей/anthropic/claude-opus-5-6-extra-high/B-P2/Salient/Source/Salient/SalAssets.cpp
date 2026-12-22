#include "SalAssets.h"
#include "Salient.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture.h"
#include "Materials/MaterialInterface.h"
#include "Sound/SoundWave.h"
#include "Animation/AnimSequence.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonSerializer.h"
#include "Misc/PackageName.h"
USalAssets* USalAssets::I = nullptr;
USalAssets& USalAssets::Get() { check(I); return *I; }
void USalAssets::Initialize(FSubsystemCollectionBase& C) { Super::Initialize(C); I = this; }
void USalAssets::Deinitialize() { Super::Deinitialize(); if (I == this) I = nullptr; }
UObject* USalAssets::Load(const TCHAR* Kind, FName N, UClass* C, bool bQuiet)
{
	const FString K = FString(Kind) + TEXT("/") + N.ToString(); if (auto* P = Cache.Find(K)) return *P;
	const FString Pk = TEXT("/Game/Art/") + K; UObject* O = nullptr;
	if (FPackageName::DoesPackageExist(Pk)) O = StaticLoadObject(C, nullptr, *(Pk + TEXT(".") + N.ToString()));
	if (!O && !bQuiet) UE_LOG(LogSalient, Warning, TEXT("missing asset %s"), *K);
	Cache.Add(K, O); return O;
}
bool USalAssets::Has(FName N) { return Load(TEXT("Meshes"), N, UStaticMesh::StaticClass(), true) != nullptr; }
UStaticMesh* USalAssets::Mesh(FName N, bool q) { return Cast<UStaticMesh>(Load(TEXT("Meshes"), N, UStaticMesh::StaticClass(), q)); }
USkeletalMesh* USalAssets::Skel(FName N) { return Cast<USkeletalMesh>(Load(TEXT("Skel"), N, USkeletalMesh::StaticClass(), false)); }
UTexture* USalAssets::Tex(FName N) { return Cast<UTexture>(Load(TEXT("Textures"), N, UTexture::StaticClass(), false)); }
UMaterialInterface* USalAssets::Mat(FName N) { return Cast<UMaterialInterface>(Load(TEXT("Materials"), N, UMaterialInterface::StaticClass(), false)); }
USoundWave* USalAssets::Snd(FName N) { return Cast<USoundWave>(Load(TEXT("Sounds"), N, USoundWave::StaticClass(), true)); }
UAnimSequence* USalAssets::Anim(const FString& P)
{
	const FString K = TEXT("Anim/") + P; if (auto* F = Cache.Find(K)) return Cast<UAnimSequence>(*F);
	UAnimSequence* A = LoadObject<UAnimSequence>(nullptr, *(TEXT("/Game/Characters/Mannequins/Anims/") + P + TEXT(".") + FPaths::GetCleanFilename(P))); if (!A) UE_LOG(LogSalient, Warning, TEXT("missing anim %s"), *P); Cache.Add(K, A); return A;
}
TSharedPtr<FJsonObject> USalAssets::Meta(const FString& Pack)
{
	if (auto* P = Metas.Find(Pack)) return *P; TSharedPtr<FJsonObject> O; FString S;
	if (FFileHelper::LoadFileToString(S, *(FPaths::ProjectContentDir() / TEXT("Data") / Pack + TEXT(".json")))) { auto R = TJsonReaderFactory<>::Create(S); FJsonSerializer::Deserialize(R, O); }
	if (!O) { UE_LOG(LogSalient, Warning, TEXT("missing meta %s"), *Pack); O = MakeShared<FJsonObject>(); } Metas.Add(Pack, O); return O;
}
FVector USalAssets::Vec(const TSharedPtr<FJsonObject>& O, const TCHAR* K, FVector D)
{
	const TArray<TSharedPtr<FJsonValue>>* A; if (O && O->TryGetArrayField(K, A) && A->Num() >= 3) { double x, y, z; if ((*A)[0]->TryGetNumber(x) && (*A)[1]->TryGetNumber(y) && (*A)[2]->TryGetNumber(z)) return FVector(x, y, z); } return D;
}
double USalAssets::Num(const TSharedPtr<FJsonObject>& O, const TCHAR* K, double D) { double v; return O && O->TryGetNumberField(K, v) ? v : D; }
TSharedPtr<FJsonObject> USalAssets::Obj(const TSharedPtr<FJsonObject>& O, const TCHAR* K) { const TSharedPtr<FJsonObject>* P; return O && O->TryGetObjectField(K, P) ? *P : nullptr; }
