#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Components/PrimitiveComponent.h"
#include "InstancedStaticMesh/ISMInstanceDataManager.h"
#include "SalInst.generated.h"
class UInstancedStaticMeshComponent; class UBodySetup;

struct FSalInstRef { int32 Comp = -1; FPrimitiveInstanceId Id; bool IsSet() const { return Comp >= 0 && Id.IsValid(); } };

/** One instanced component per (mesh, look variant) for the whole island: thousands of building parts, props and trees with few draw calls. */
UCLASS()
class ASalInst : public AActor
{
	GENERATED_BODY()
public:
	ASalInst(); static ASalInst* Get(const UObject* C);
	/** Look: material overrides by slot name, e.g. "ext=MI_bld_stucco_worn;int=MI_bld_int_paint" (empty = as imported) */
	int32 Comp(FName Mesh, FName Look = NAME_None, float CullDist = 0, bool bShadow = true, bool bCollide = false);
	/** batched adding; Out must stay valid until Flush() */
	void Queue(int32 Comp, const FTransform& T, FSalInstRef* Out, float C0 = -1, float C1 = -1, float C2 = 0); void Flush();
	FSalInstRef Add(int32 Comp, const FTransform& T, float C0 = -1, float C1 = -1, float C2 = 0);
	void Remove(FSalInstRef& R); void Move(const FSalInstRef& R, const FTransform& T); void Data(const FSalInstRef& R, float C0, float C1, float C2);
	UInstancedStaticMeshComponent* At(int32 i) const { return Comps.IsValidIndex(i) ? Comps[i].Get() : nullptr; } int32 Num() const { return Comps.Num(); }
	int32 FindComp(const UPrimitiveComponent* C) const;
	static float Pack(const FLinearColor& C); // colour -> custom data float
private:
	struct FPend { TArray<FTransform> T; TArray<float> C; TArray<FSalInstRef*> O; }; TArray<FPend> Pend; TMap<TPair<FName, FName>, int32> Map; UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Comps;
};

/** Collision made of boxes / capsules only; rebuilt when something breaks. */
UCLASS()
class USalBody : public UPrimitiveComponent
{
	GENERATED_BODY()
public:
	USalBody(); struct FBox3 { FVector3f C, H; FQuat4f Q = FQuat4f::Identity; uint8 Surf = 5; }; struct FCap { FVector3f A; float R, L; };
	TArray<FBox3> Boxes; TArray<FCap> Caps; uint8 Surf = 5; void Rebuild();
	virtual UBodySetup* GetBodySetup() override { return Setup; } virtual FBoxSphereBounds CalcBounds(const FTransform& T) const override; virtual FPrimitiveSceneProxy* CreateSceneProxy() override { return nullptr; }
	UPROPERTY() TObjectPtr<UBodySetup> Setup;
};
