#include "ACWorld.h"

#include "ACAssets.h"
#include "ACChar.h"
#include "ACGame.h"
#include "ACMath.h"
#include "ACVehicle.h"
#include "Components/AudioComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyAtmosphereComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/VolumetricCloudComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/OverlapResult.h"
#include "Engine/PointLight.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Sound/SoundAttenuation.h"

namespace
{
	UStaticMesh* CubeMesh()
	{
		static TWeakObjectPtr<UStaticMesh> M;
		if (!M.IsValid())
		{
			M = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		}
		return M.Get();
	}

	UStaticMesh* SphereMesh()
	{
		static TWeakObjectPtr<UStaticMesh> M;
		if (!M.IsValid())
		{
			M = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
		}
		return M.Get();
	}

	void SetCVar(const TCHAR* Name, float Value)
	{
		if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(Name))
		{
			C->Set(Value, ECVF_SetByCode);
		}
	}
}

AACIsland* ACFindIsland(const UObject* Context)
{
	if (!Context || !Context->GetWorld())
	{
		return nullptr;
	}
	TActorIterator<AACIsland> It(Context->GetWorld());
	return It ? *It : nullptr;
}

AACPiece::AACPiece()
{
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
	Mesh->SetCastShadow(true);
	PrimaryActorTick.bCanEverTick = false;
}

void AACPiece::Init(UStaticMesh* InMesh, const FVector& Scale, FName InSlot, const FLinearColor& Tint, float InHP, bool bInWall, bool bInRoof)
{
	Slot = InSlot;
	HP = MaxHP = InHP;
	bWall = bInWall;
	bRoof = bInRoof;
	if (Mesh && InMesh)
	{
		Mesh->SetStaticMesh(InMesh);
		Mesh->SetWorldScale3D(Scale);
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Mesh->SetMaterial(0, Assets->Resolve(InSlot, Tint, InSlot == TEXT("Metal") ? 0.85f : 0.f, 0.72f, 0.35f));
		}
		Mesh->SetCullDistance(50000.f);
	}
}

bool AACPiece::Hurt(float Amount)
{
	if (bDead || Amount <= 0.f)
	{
		return false;
	}
	HP -= Amount;
	if (HP > 0.f)
	{
		return false;
	}
	bDead = true;
	if (Mesh)
	{
		Mesh->SetVisibility(false, true);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	return true;
}

AACPickup::AACPickup()
{
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
	PrimaryActorTick.bCanEverTick = true;
}

void AACPickup::Init(EACItem InItem, int32 InCount)
{
	Item = InItem;
	Count = InCount;
	Phase = FMath::FRandRange(0.f, 6.f);
	FString MeshName = TEXT("SM_Crate");
	FVector Scale(0.45f, 0.45f, 0.45f);
	if (ACIsWeapon(InItem))
	{
		MeshName = ACWeapon(InItem).Mesh;
		Scale = FVector(1.f);
	}
	else if (InItem == EACItem::Frag)
	{
		MeshName = TEXT("SM_Frag");
		Scale = FVector(1.2f);
	}
	else if (InItem == EACItem::Smoke)
	{
		MeshName = TEXT("SM_Smoke");
		Scale = FVector(1.2f);
	}
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		if (UStaticMesh* SM = Assets->GetMesh(MeshName, false))
		{
			Mesh->SetStaticMesh(SM);
		}
	}
	Mesh->SetWorldScale3D(Scale);
}

void AACPickup::Tick(float DT)
{
	Super::Tick(DT);
	Phase += DT;
	if (Mesh)
	{
		Mesh->SetRelativeLocation(FVector(0, 0, FMath::Sin(Phase * 2.f) * 6.f));
		Mesh->AddRelativeRotation(FRotator(0.f, DT * 40.f, 0.f));
	}
}

AACProjectile::AACProjectile()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
}

void AACProjectile::Launch(const FVector& Origin, const FVector& Dir, float Speed, float InDamage, float InSplash, float InGravity, EACItem InWeapon, AActor* InOwner, bool bInGrenade, bool bInSmoke, float InFuse)
{
	SetActorLocation(Origin);
	Vel = Dir.GetSafeNormal() * Speed;
	Damage = InDamage;
	Splash = InSplash;
	Gravity = InGravity;
	Weapon = InWeapon;
	OwnerActor = InOwner;
	bGrenade = bInGrenade;
	bSmoke = bInSmoke;
	Fuse = InFuse;
	bArmed = bGrenade || bSmoke;
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		const TCHAR* Name = bSmoke ? TEXT("SM_Smoke") : (bGrenade ? TEXT("SM_Frag") : (InWeapon == EACItem::Hornet ? TEXT("SM_Hornet") : TEXT("SM_Longline")));
		Mesh->SetStaticMesh(Assets->GetMesh(Name, false));
		Mesh->SetWorldScale3D(bGrenade || bSmoke ? FVector(1.4f) : FVector(0.35f, 0.35f, 0.35f));
		if (!bGrenade && InWeapon == EACItem::Hornet)
		{
			Mesh->SetMaterial(0, Assets->Resolve(TEXT("Emissive"), FLinearColor(1.f, 0.45f, 0.15f)));
			Mesh->SetWorldScale3D(FVector(0.15f, 0.15f, 0.55f));
		}
	}
	SetActorRotation(Vel.Rotation());
}

void AACProjectile::Detonate()
{
	if (AACIsland* Land = ACFindIsland(this))
	{
		if (bSmoke)
		{
			Land->AddSmoke(GetActorLocation(), 900.f, 14.f);
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				Assets->PlayAt(TEXT("explode"), GetActorLocation(), 0.45f, 1.4f, 6000.f);
			}
		}
		else if (Splash > 1.f || bGrenade)
		{
			Land->Explode(GetActorLocation(), Splash > 1.f ? Splash : 620.f, Damage, OwnerActor.Get(), bGrenade ? TEXT("Frag") : ACItemName(Weapon), true);
		}
	}
	Destroy();
}

void AACProjectile::Tick(float DT)
{
	Super::Tick(DT);
	Fuse -= DT;
	if ((bGrenade || bSmoke) && Fuse <= 0.f)
	{
		Detonate();
		return;
	}
	AACIsland* Land = ACFindIsland(this);
	const FVector Now = GetActorLocation();
	Vel.Z -= 980.f * Gravity * DT;
	if (bGrenade || bSmoke)
	{
		Vel.Z -= 980.f * DT;
		Vel *= (1.f - DT * 0.15f);
	}
	FVector Next = Now + Vel * DT;
	if (Land && Next.Z < Land->WaterAt(Next.X, Next.Y) && Land->IsDeepWater(Next.X, Next.Y))
	{
		SetActorLocation(FVector(Next.X, Next.Y, Land->WaterAt(Next.X, Next.Y)));
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Assets->PlayAt(TEXT("impact_water"), GetActorLocation(), 0.8f, 1.f, 4000.f);
		}
		if (bGrenade || bSmoke)
		{
			Vel *= 0.25f;
			if (Fuse > 0.4f && !bSmoke)
			{
				return;
			}
		}
		if (!bGrenade && !bSmoke)
		{
			Destroy();
			return;
		}
	}
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(ACProj), false);
	if (OwnerActor.IsValid())
	{
		Q.AddIgnoredActor(OwnerActor.Get());
	}
	Q.AddIgnoredActor(this);
	if (GetWorld()->LineTraceSingleByChannel(Hit, Now, Next, ECC_Visibility, Q))
	{
		SetActorLocation(Hit.ImpactPoint);
		if (bGrenade || bSmoke)
		{
			Vel = FMath::GetReflectionVector(Vel, Hit.ImpactNormal) * 0.42f;
			if (Vel.Size() < 120.f)
			{
				Vel = FVector::ZeroVector;
			}
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				Assets->PlayAt(TEXT("impact_concrete"), Hit.ImpactPoint, 0.35f, FMath::FRandRange(0.8f, 1.2f), 1500.f);
			}
			return;
		}
		if (AACCharacter* HitChar = Cast<AACCharacter>(Hit.GetActor()))
		{
			const bool bHead = Hit.ImpactPoint.Z > HitChar->GetActorLocation().Z + 52.f;
			HitChar->ReceiveHit(Damage, Cast<AACCharacter>(OwnerActor.Get()), bHead, ACItemName(Weapon));
		}
		else if (AACPiece* Piece = Cast<AACPiece>(Hit.GetActor()))
		{
			if (Piece->Hurt(Damage) && Land)
			{
				Land->NotifyBroken(Piece, Hit.ImpactPoint);
			}
		}
		else if (AACVehicle* Veh = Cast<AACVehicle>(Hit.GetActor()))
		{
			Veh->HP -= Damage;
		}
		if (Splash > 1.f && Land)
		{
			Land->Explode(Hit.ImpactPoint, Splash, Damage * 0.85f, OwnerActor.Get(), ACItemName(Weapon), true);
		}
		else if (UACAssets* Assets = UACAssets::Get(this))
		{
			const bool bMetal = Hit.PhysMaterial.IsValid();
			Assets->PlayAt(bMetal ? TEXT("impact_concrete") : TEXT("impact_dirt"), Hit.ImpactPoint, 0.7f, 1.f, 2500.f);
			(void)bMetal;
		}
		Destroy();
		return;
	}
	SetActorLocation(Next);
	if (!Vel.IsNearlyZero())
	{
		SetActorRotation(Vel.Rotation());
	}
	if (GetGameTimeSinceCreation() > 12.f)
	{
		Destroy();
	}
}

AACTracer::AACTracer()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);
}

static int32 GTracerCount = 0;

void AACTracer::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (bCounted)
	{
		GTracerCount = FMath::Max(0, GTracerCount - 1);
		bCounted = false;
	}
	Super::EndPlay(EndPlayReason);
}

void AACTracer::Fire(const FVector& Start, const FVector& End, const FLinearColor& Color)
{
	if (GTracerCount >= 28)
	{
		Destroy();
		return;
	}
	bCounted = true;
	++GTracerCount;
	A = Start;
	B = End;
	Age = 0.f;
	const FVector Dir = (B - A);
	const float Len = FMath::Max(10.f, Dir.Size());
	SetActorLocation(A + Dir * 0.5f);
	SetActorRotation(Dir.Rotation());
	if (Mesh)
	{
		if (UStaticMesh* Cube = CubeMesh())
		{
			Mesh->SetStaticMesh(Cube);
		}
		Mesh->SetWorldScale3D(FVector(Len / 100.f, 0.012f, 0.012f));
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Mesh->SetMaterial(0, Assets->Resolve(TEXT("Emissive"), Color));
		}
	}
	SetLifeSpan(0.25f);
}

void AACTracer::Tick(float DT)
{
	Super::Tick(DT);
	Age += DT;
	const float U = FMath::Clamp(Age / Life, 0.f, 1.f);
	const FVector Pos = FMath::Lerp(A, B, U);
	const float Len = FMath::Max(80.f, FVector::Dist(A, B) * 0.08f);
	SetActorLocation(Pos);
	if (Mesh)
	{
		Mesh->SetWorldScale3D(FVector(Len / 100.f, 0.015f, 0.015f));
	}
	if (Age >= Life)
	{
		Destroy();
	}
}

AACPlane::AACPlane()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void AACPlane::BuildShell()
{
	UStaticMesh* Cube = CubeMesh();
	UACAssets* Assets = UACAssets::Get(this);
	auto Block = [&](const FVector& Loc, const FVector& Size, const FRotator& Rot)
	{
		UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(this);
		M->SetStaticMesh(Cube);
		M->SetupAttachment(GetRootComponent());
		M->RegisterComponent();
		M->SetRelativeLocation(Loc);
		M->SetRelativeRotation(Rot);
		M->SetRelativeScale3D(Size / 100.f);
		M->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		M->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
		M->SetVisibility(false);
		M->SetHiddenInGame(true);
		M->SetCastShadow(false);
	};
	Block(FVector(0.f, 0.f, -8.f), FVector(800.f, 270.f, 16.f), FRotator::ZeroRotator);
	Block(FVector(0.f, 140.f, 115.f), FVector(800.f, 12.f, 230.f), FRotator::ZeroRotator);
	Block(FVector(0.f, -140.f, 115.f), FVector(800.f, 12.f, 230.f), FRotator::ZeroRotator);
	Block(FVector(0.f, 0.f, 236.f), FVector(780.f, 250.f, 12.f), FRotator::ZeroRotator);
	Block(FVector(390.f, 0.f, 115.f), FVector(16.f, 250.f, 220.f), FRotator::ZeroRotator);
	Block(FVector(-520.f, 0.f, -72.f), FVector(320.f, 230.f, 14.f), FRotator(31.f, 0.f, 0.f));
	if (Assets && FPaths::FileExists(FPaths::ProjectContentDir() / TEXT("Raw/Meshes/SM_Plane.acmesh")))
	{
		UStaticMeshComponent* Skin = NewObject<UStaticMeshComponent>(this);
		Skin->SetStaticMesh(Assets->GetMesh(TEXT("SM_Plane"), false));
		Skin->SetupAttachment(GetRootComponent());
		Skin->RegisterComponent();
		Skin->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	if (Assets && FPaths::FileExists(FPaths::ProjectContentDir() / TEXT("Raw/Meshes/SM_Prop.acmesh")))
	{
		UStaticMesh* Prop = Assets->GetMesh(TEXT("SM_Prop"), false);
		for (const float Side : {405.f, -405.f})
		{
			UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(this);
			M->SetStaticMesh(Prop);
			M->SetupAttachment(GetRootComponent());
			M->RegisterComponent();
			M->SetRelativeLocation(FVector(335.f, Side, 228.f));
			M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			M->SetCastShadow(false);
			Props.Add(M);
		}
	}
	auto Lamp = [&](const FVector& Loc, const FLinearColor& Color, float Intensity, float Radius)
	{
		UPointLightComponent* L = NewObject<UPointLightComponent>(this);
		L->SetupAttachment(GetRootComponent());
		L->RegisterComponent();
		L->SetRelativeLocation(Loc);
		L->SetIntensity(Intensity);
		L->SetAttenuationRadius(Radius);
		L->SetLightColor(Color);
		L->SetCastShadows(false);
		L->SetMobility(EComponentMobility::Movable);
	};
	Lamp(FVector(-180.f, 0.f, 205.f), FLinearColor(1.f, 0.86f, 0.68f), 14000.f, 640.f);
	Lamp(FVector(40.f, 0.f, 205.f), FLinearColor(1.f, 0.9f, 0.75f), 12000.f, 700.f);
	Lamp(FVector(240.f, 0.f, 205.f), FLinearColor(1.f, 0.9f, 0.75f), 10000.f, 640.f);
	Lamp(FVector(-360.f, 100.f, 200.f), FLinearColor(1.f, 0.12f, 0.05f), 6000.f, 280.f);
	if (Assets)
	{
		UStaticMeshComponent* Jump = NewObject<UStaticMeshComponent>(this);
		Jump->SetStaticMesh(Cube);
		Jump->SetupAttachment(GetRootComponent());
		Jump->RegisterComponent();
		Jump->SetRelativeLocation(FVector(-370.f, 108.f, 196.f));
		Jump->SetRelativeScale3D(FVector(0.06f, 0.08f, 0.08f));
		Jump->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Jump->SetCastShadow(false);
		Jump->SetMaterial(0, Assets->Resolve(TEXT("Emissive"), FLinearColor(1.f, 0.08f, 0.03f)));
		Assets->AttachLoop(TEXT("plane"), GetRootComponent(), 0.55f);
	}
}

void AACPlane::Launch(const FVector& From, const FVector& To, float InSpeed)
{
	Start = From;
	Finish = To;
	Speed = InSpeed;
	Length = FMath::Max(100.f, FVector::Dist(From, To));
	Traveled = 0.f;
	bAirborne = true;
	SetActorLocation(From);
	SetActorRotation((To - From).GetSafeNormal().Rotation());
	Velocity = (To - From).GetSafeNormal() * Speed;
	if (GetRootComponent() && GetRootComponent()->GetNumChildrenComponents() == 0)
	{
		BuildShell();
	}
}

FVector AACPlane::SeatLocal(int32 Index) const
{
	if (Index <= 0)
	{
		return FVector(-240.f, 0.f, 96.f);
	}
	const int32 I = Index - 1;
	const float Side = (I % 2 == 0) ? -72.f : 72.f;
	return FVector(20.f + (I / 2) * 26.f, Side, 96.f);
}

void AACPlane::Tick(float DT)
{
	Super::Tick(DT);
	if (!bAirborne)
	{
		return;
	}
	Traveled += Speed * DT;
	PropAngle = FMath::Fmod(PropAngle + DT * 1600.f, 360.f);
	for (UStaticMeshComponent* Prop : Props)
	{
		if (Prop)
		{
			Prop->SetRelativeRotation(FRotator(0.f, 0.f, PropAngle));
		}
	}
	const float T = FMath::Clamp(Traveled / Length, 0.f, 1.f);
	SetActorLocation(FMath::Lerp(Start, Finish, T));
	Velocity = (Finish - Start).GetSafeNormal() * Speed;
	if (T >= 1.f)
	{
		bAirborne = false;
	}
}

AACIsland::AACIsland()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

void AACIsland::BeginPlay()
{
	Super::BeginPlay();
	BuildSky();
	BuildOcean();
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		WindAudio = Assets->AttachLoop(TEXT("wind"), GetRootComponent(), 0.35f);
		OceanAudio = Assets->AttachLoop(TEXT("ocean"), GetRootComponent(), 0.4f);
		if (UMaterialInterface* T = Assets->Terrain())
		{
			TerrainMID = UMaterialInstanceDynamic::Create(T, this);
			auto Tex = [&](const TCHAR* Param, const TCHAR* Name)
			{
				if (UTexture2D* X = Assets->TextureNamed(Name))
				{
					TerrainMID->SetTextureParameterValue(Param, X);
				}
			};
			Tex(TEXT("Grass"), TEXT("grass_diff"));
			Tex(TEXT("GrassN"), TEXT("grass_nor_gl"));
			Tex(TEXT("Sand"), TEXT("sand_diff"));
			Tex(TEXT("SandN"), TEXT("sand_nor_gl"));
			Tex(TEXT("Rock"), TEXT("rock_diff"));
			Tex(TEXT("RockN"), TEXT("rock_nor_gl"));
			Tex(TEXT("Snow"), TEXT("snow_diff"));
			Tex(TEXT("SnowN"), TEXT("snow_nor_gl"));
			Tex(TEXT("Road"), TEXT("asphalt_diff"));
			Tex(TEXT("RoadN"), TEXT("asphalt_nor_gl"));
			Tex(TEXT("Dirt"), TEXT("mud_diff"));
			Tex(TEXT("DirtN"), TEXT("mud_nor_gl"));
		}
		if (UMaterialInterface* W = Assets->Water())
		{
			WaterMID = UMaterialInstanceDynamic::Create(W, this);
			WaterMID->SetVectorParameterValue(TEXT("Tint"), FLinearColor(0.05f, 0.18f, 0.19f, 1.f));
		}
		if (UMaterialInterface* Z = Assets->Zone())
		{
			ZoneMID = UMaterialInstanceDynamic::Create(Z, this);
			ZoneMID->SetVectorParameterValue(TEXT("Tint"), FLinearColor(0.72f, 0.38f, 0.16f, 1.f));
		}
		if (Ocean && WaterMID)
		{
			Ocean->SetMaterial(0, WaterMID);
			Ocean->SetMaterial(1, WaterMID);
		}
	}
}

void AACIsland::BuildSky()
{
	UWorld* World = GetWorld();
	ADirectionalLight* Sun = World->SpawnActor<ADirectionalLight>(FVector::ZeroVector, FRotator(-48.f, 28.f, 0.f));
	if (Sun)
	{
		Sun->SetMobility(EComponentMobility::Movable);
		if (UDirectionalLightComponent* L = Cast<UDirectionalLightComponent>(Sun->GetLightComponent()))
		{
			L->SetAtmosphereSunLight(true);
			L->SetIntensity(10.f);
			L->SetLightColor(FLinearColor(1.f, 0.96f, 0.9f));
			L->SetCastShadows(true);
			L->SetDynamicShadowDistanceMovableLight(42000.f);
			L->SetCascadeDistributionExponent(2.4f);
		}
		SunActor = Sun;
	}
	World->SpawnActor<ASkyAtmosphere>();
	ASkyLight* Sky = World->SpawnActor<ASkyLight>();
	if (Sky)
	{
		if (USkyLightComponent* C = Sky->GetLightComponent())
		{
			C->SetMobility(EComponentMobility::Movable);
			C->SourceType = SLS_CapturedScene;
			C->bRealTimeCapture = false;
			C->bLowerHemisphereIsBlack = false;
			C->LowerHemisphereColor = FLinearColor(0.45f, 0.5f, 0.55f);
			C->SetIntensity(1.35f);
			C->SetVolumetricScatteringIntensity(0.f);
		}
		SkyLightActor = Sky;
	}
	AExponentialHeightFog* Fog = World->SpawnActor<AExponentialHeightFog>();
	if (Fog)
	{
		if (UExponentialHeightFogComponent* F = Fog->FindComponentByClass<UExponentialHeightFogComponent>())
		{
			F->SetFogDensity(0.006f);
			F->SetFogHeightFalloff(0.18f);
			F->SetStartDistance(12000.f);
			F->SetFogInscatteringColor(FLinearColor(0.62f, 0.7f, 0.78f));
		}
		FogActor = Fog;
	}
	APostProcessVolume* PP = World->SpawnActor<APostProcessVolume>();
	if (PP)
	{
		PP->bUnbound = true;
		PP->Settings.bOverride_AutoExposureMethod = true;
		PP->Settings.AutoExposureMethod = EAutoExposureMethod::AEM_Histogram;
		PP->Settings.bOverride_AutoExposureBias = true;
		PP->Settings.AutoExposureBias = 0.4f;
		PP->Settings.bOverride_AutoExposureMinBrightness = true;
		PP->Settings.AutoExposureMinBrightness = 0.4f;
		PP->Settings.bOverride_AutoExposureMaxBrightness = true;
		PP->Settings.AutoExposureMaxBrightness = 2.2f;
		PP->Settings.bOverride_AutoExposureSpeedUp = true;
		PP->Settings.AutoExposureSpeedUp = 7.f;
		PP->Settings.bOverride_AutoExposureSpeedDown = true;
		PP->Settings.AutoExposureSpeedDown = 4.f;
		PP->Settings.bOverride_BloomIntensity = true;
		PP->Settings.BloomIntensity = 0.35f;
		PP->Settings.bOverride_VignetteIntensity = true;
		PP->Settings.VignetteIntensity = 0.18f;
		PP->Settings.bOverride_ColorSaturation = true;
		PP->Settings.ColorSaturation = FVector4(1.18f, 1.14f, 1.04f, 1.f);
		PP->Settings.bOverride_ColorContrast = true;
		PP->Settings.ColorContrast = FVector4(1.22f, 1.16f, 1.08f, 1.f);
		PP->Settings.bOverride_ColorGain = true;
		PP->Settings.ColorGain = FVector4(0.92f, 0.96f, 0.90f, 1.f);
		PP->Settings.bOverride_FilmGrainIntensity = true;
		PP->Settings.FilmGrainIntensity = 0.f;
	}
	bClouds = false;
	if (IConsoleVariable* Aniso = IConsoleManager::Get().FindConsoleVariable(TEXT("r.MaxAnisotropy")))
	{
		Aniso->Set(8);
	}
	ApplyWeather();
}

void AACIsland::ApplyWeather()
{
	const int32 Pick = FMath::Abs(Seed) % 6;
	Weather = static_cast<EACWeather>(Pick);
	float Pitch = -46.f, Yaw = 32.f, Intensity = 9.f, FogD = 0.006f, FogStart = 14000.f;
	FLinearColor SunColor(1.f, 0.95f, 0.88f);
	FLinearColor FogColor(0.62f, 0.7f, 0.78f);
	switch (Weather)
	{
	case EACWeather::Golden: Pitch = -22.f; Yaw = 18.f; Intensity = 8.f; SunColor = FLinearColor(1.f, 0.72f, 0.42f); FogColor = FLinearColor(0.85f, 0.62f, 0.4f); FogD = 0.005f; FogStart = 18000.f; break;
	case EACWeather::Clear: Pitch = -48.f; Intensity = 12.f; FogD = 0.0022f; FogStart = 42000.f; break;
	case EACWeather::Overcast: Pitch = -42.f; Intensity = 6.5f; SunColor = FLinearColor(0.78f, 0.8f, 0.84f); FogD = 0.008f; FogStart = 12000.f; break;
	case EACWeather::Rain: Pitch = -40.f; Intensity = 5.5f; SunColor = FLinearColor(0.7f, 0.74f, 0.78f); FogColor = FLinearColor(0.55f, 0.58f, 0.6f); FogD = 0.01f; FogStart = 8000.f; break;
	case EACWeather::Dusk: Pitch = -14.f; Yaw = -20.f; Intensity = 6.f; SunColor = FLinearColor(1.f, 0.48f, 0.24f); FogColor = FLinearColor(0.55f, 0.32f, 0.28f); FogD = 0.006f; FogStart = 16000.f; break;
	case EACWeather::Night: Pitch = -32.f; Yaw = 70.f; Intensity = 1.8f; SunColor = FLinearColor(0.62f, 0.72f, 0.95f); FogColor = FLinearColor(0.08f, 0.1f, 0.16f); FogD = 0.006f; FogStart = 8000.f; break;
	default: break;
	}
	UE_LOG(LogAshen, Log, TEXT("Weather %d sun pitch %.0f"), int32(Weather), Pitch);
	if (ADirectionalLight* Sun = Cast<ADirectionalLight>(SunActor.Get()))
	{
		Sun->SetActorRotation(FRotator(Pitch, Yaw, 0.f));
		if (UDirectionalLightComponent* L = Cast<UDirectionalLightComponent>(Sun->GetLightComponent()))
		{
			L->SetIntensity(Intensity);
			L->SetLightColor(SunColor);
		}
	}
	if (AExponentialHeightFog* Fog = Cast<AExponentialHeightFog>(FogActor.Get()))
	{
		if (UExponentialHeightFogComponent* F = Fog->FindComponentByClass<UExponentialHeightFogComponent>())
		{
			F->SetFogDensity(FogD);
			F->SetStartDistance(FogStart);
			F->SetFogInscatteringColor(FogColor);
		}
	}
	if (ASkyLight* Sky = Cast<ASkyLight>(SkyLightActor.Get()))
	{
		if (USkyLightComponent* C = Sky->GetLightComponent())
		{
			C->SetIntensity(Weather == EACWeather::Night ? 0.75f : 1.15f);
			C->RecaptureSky();
		}
	}
	if (Weather == EACWeather::Rain)
	{
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Assets->AttachLoop(TEXT("rain"), GetRootComponent(), 0.45f);
		}
	}
	if (Weather == EACWeather::Night && CloudActor.IsValid())
	{
		CloudActor->Destroy();
		bClouds = false;
	}
}

void AACIsland::BuildOcean()
{
	Ocean = NewObject<UProceduralMeshComponent>(this);
	Ocean->SetupAttachment(GetRootComponent());
	Ocean->RegisterComponent();
	Ocean->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Ocean->SetCastShadow(false);
	Ocean->SetTranslucentSortPriority(10);
	auto EmitGrid = [&](int32 Section, float Extent, int32 N)
	{
		const float Step = (Extent * 2.f) / N;
		TArray<FVector> V;
		TArray<int32> I;
		TArray<FVector> Norm;
		TArray<FVector2D> UV;
		TArray<FLinearColor> Col;
		TArray<FProcMeshTangent> Tan;
		V.Reserve((N + 1) * (N + 1));
		for (int32 Y = 0; Y <= N; ++Y)
		{
			for (int32 X = 0; X <= N; ++X)
			{
				const float WX = -Extent + X * Step;
				const float WY = -Extent + Y * Step;
				V.Add(FVector(WX, WY, 0.f));
				Norm.Add(FVector::UpVector);
				UV.Add(FVector2D(WX / 8000.f, WY / 8000.f));
				Col.Add(FLinearColor(0.04f, 0.16f, 0.17f, 1.f));
				Tan.Add(FProcMeshTangent(1.f, 0.f, 0.f));
			}
		}
		for (int32 Y = 0; Y < N; ++Y)
		{
			for (int32 X = 0; X < N; ++X)
			{
				const int32 A = Y * (N + 1) + X;
				I.Add(A);
				I.Add(A + 1);
				I.Add(A + N + 1);
				I.Add(A + 1);
				I.Add(A + N + 2);
				I.Add(A + N + 1);
			}
		}
		Ocean->CreateMeshSection_LinearColor(Section, V, I, Norm, UV, Col, Tan, false);
	};
	auto EmitRing = [&](int32 Section, float Inner, float Outer, int32 Seg, int32 Bands)
	{
		TArray<FVector> V;
		TArray<int32> I;
		TArray<FVector> Norm;
		TArray<FVector2D> UV;
		TArray<FLinearColor> Col;
		TArray<FProcMeshTangent> Tan;
		for (int32 R = 0; R <= Bands; ++R)
		{
			const float T = float(R) / Bands;
			const float Radius = Inner * FMath::Pow(Outer / Inner, T);
			for (int32 S = 0; S <= Seg; ++S)
			{
				const float A = (float(S) / Seg) * 2.f * PI;
				const float WX = FMath::Cos(A) * Radius;
				const float WY = FMath::Sin(A) * Radius;
				V.Add(FVector(WX, WY, 0.f));
				Norm.Add(FVector::UpVector);
				UV.Add(FVector2D(WX / 8000.f, WY / 8000.f));
				Col.Add(FLinearColor(0.03f, 0.12f, 0.14f, 1.f));
				Tan.Add(FProcMeshTangent(-FMath::Sin(A), FMath::Cos(A), 0.f));
			}
		}
		const int32 Stride = Seg + 1;
		for (int32 R = 0; R < Bands; ++R)
		{
			for (int32 S = 0; S < Seg; ++S)
			{
				const int32 A = R * Stride + S;
				I.Add(A);
				I.Add(A + Stride);
				I.Add(A + 1);
				I.Add(A + 1);
				I.Add(A + Stride);
				I.Add(A + Stride + 1);
			}
		}
		Ocean->CreateMeshSection_LinearColor(Section, V, I, Norm, UV, Col, Tan, false);
	};
	EmitGrid(0, 700000.f, 80);
	EmitRing(1, 680000.f, 8000000.f, 80, 8);
	UMaterialInterface* WaterMat = WaterMID;
	if (!WaterMat)
	{
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			WaterMat = Assets->Water();
		}
	}
	if (WaterMat)
	{
		Ocean->SetMaterial(0, WaterMat);
		Ocean->SetMaterial(1, WaterMat);
	}
}

void AACIsland::StartGenerate(int32 InSeed)
{
	if (Stage > 0)
	{
		return;
	}
	Seed = InSeed == 0 ? 1 : InSeed;
	Stage = 1;
	Weather = static_cast<EACWeather>(FMath::Abs(Seed) % 6);
}

float AACIsland::Progress() const
{
	if (Stage >= 100) return 1.f;
	if (Stage <= 1) return 0.08f;
	if (Stage == 2) return 0.12f + 0.55f * (float(Cursor) / float(AC::ChunksPerSide * AC::ChunksPerSide));
	if (Stage == 3) return 0.72f;
	if (Stage == 4) return 0.86f;
	return 0.95f;
}

FString AACIsland::StatusLine() const
{
	switch (Stage)
	{
	case 1: return TEXT("SOUNDING THE SHELF");
	case 2: return TEXT("RAISING THE COAST");
	case 3: return TEXT("LAYING TIMBER AND STONE");
	case 4: return TEXT("MARKING THE DROPS");
	default: return Stage >= 100 ? TEXT("GREEN LIGHT") : TEXT("PLOTTING");
	}
}

void AACIsland::Tick(float DT)
{
	Super::Tick(DT);
	if (Stage == 1)
	{
		ACBuildIsland(Height, Seed, POIs, Roads);
		ApplyWeather();
		FVector Cent = FVector::ZeroVector;
		for (const FACPOISite& S : POIs)
		{
			Cent += S.Location;
		}
		if (POIs.Num())
		{
			Cent /= POIs.Num();
		}
		const float Ang = FMath::DegreesToRadians(float((Seed * 47) % 360));
		const FVector Dir(FMath::Cos(Ang), FMath::Sin(Ang), 0.f);
		PlaneStart = Cent - Dir * 175000.f + FVector(0, 0, 52000.f);
		PlaneEnd = Cent + Dir * 175000.f + FVector(0, 0, 47000.f);
		ZoneCenter = Cent + Dir * 8000.f;
		ZoneCenter.Z = GroundZ(ZoneCenter.X, ZoneCenter.Y);
		ZoneRadius = 105000.f;
		ZoneTarget = ZoneRadius;
		Stage = 2;
		Cursor = 0;
		return;
	}
	if (Stage == 2)
	{
		for (int32 n = 0; n < 2; ++n)
		{
			if (Cursor >= AC::ChunksPerSide * AC::ChunksPerSide)
			{
				Stage = 3;
				break;
			}
			BuildChunk(Cursor % AC::ChunksPerSide, Cursor / AC::ChunksPerSide);
			++Cursor;
		}
		return;
	}
	if (Stage == 3)
	{
		DressFoliage();
		Stage = 4;
		return;
	}
	if (Stage == 4)
	{
		DressPlaces();
		Stage = 5;
		return;
	}
	if (Stage == 5)
	{
		BuildMinimap();
		if (ASkyLight* Sky = Cast<ASkyLight>(SkyLightActor.Get()))
		{
			if (USkyLightComponent* C = Sky->GetLightComponent())
			{
				C->RecaptureSky();
			}
		}
		Stage = 100;
		return;
	}
	VisTimer -= DT;
	if (VisTimer <= 0.f)
	{
		VisTimer = 0.35f;
		CullChunks();
		UpdateZoneWall();
	}
	TickShells(DT);
	TickSupply(DT);
	TickQuality(DT);
	if (PingBeam && GetWorld()->GetTimeSeconds() > PingUntil)
	{
		PingBeam->SetActorHiddenInGame(true);
	}
	for (int32 i = DropMeshes.Num() - 1; i >= 0; --i)
	{
		DropZ[i] -= 1400.f * DT;
		const float G = GroundZ(DropXY[i].X, DropXY[i].Y);
		if (DropZ[i] <= G + 40.f)
		{
			FRandomStream Rng(Seed + i * 17 + 3);
			const FVector P(DropXY[i].X, DropXY[i].Y, G + 40.f);
			SpawnLoot(P, EACItem::MK4, 1);
			SpawnLoot(P + FVector(80, 0, 0), EACItem::Ammo556, 90);
			SpawnLoot(P + FVector(-80, 40, 0), Rng.FRand() < 0.5f ? EACItem::Vest : EACItem::Medkit, 1);
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				Assets->PlayAt(TEXT("impact_dirt"), P, 0.8f, 0.7f, 4000.f);
			}
			if (DropMeshes[i])
			{
				DropMeshes[i]->DestroyComponent();
			}
			DropMeshes.RemoveAt(i);
			DropXY.RemoveAt(i);
			DropZ.RemoveAt(i);
		}
		else if (DropMeshes[i])
		{
			DropMeshes[i]->SetWorldLocation(FVector(DropXY[i].X, DropXY[i].Y, DropZ[i]));
		}
	}
	if (PingBeam)
	{
		const float Age = GetWorld()->GetTimeSeconds() - (PingBeam->Tags.Num() ? 0.f : 0.f);
		(void)Age;
	}
}

float AACIsland::GroundZ(float X, float Y) const
{
	return Height.Heights.Num() ? Height.Sample(X, Y) : -800.f;
}

float AACIsland::WaterAt(float X, float Y) const
{
	return AC::WaterZ(X, Y, GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f);
}

EACSurface AACIsland::SurfaceAt(float X, float Y) const
{
	return Height.Heights.Num() ? Height.SurfaceAt(X, Y) : EACSurface::Deep;
}

bool AACIsland::IsDeepWater(float X, float Y) const
{
	return GroundZ(X, Y) < WaterAt(X, Y) - 80.f;
}

FVector AACIsland::SuggestZone() const
{
	return ZoneCenter;
}

void AACIsland::BuildChunk(int32 CX, int32 CY)
{
	const float OriginX = -AC::MapHalf + CX * AC::ChunkSize;
	const float OriginY = -AC::MapHalf + CY * AC::ChunkSize;
	bool bLand = false;
	for (int32 s = 0; s < 5 && !bLand; ++s)
	{
		const float U = s / 4.f;
		for (int32 t = 0; t < 5; ++t)
		{
			const float V = t / 4.f;
			if (Height.Sample(OriginX + U * AC::ChunkSize, OriginY + V * AC::ChunkSize) > -280.f)
			{
				bLand = true;
				break;
			}
		}
	}
	if (!bLand)
	{
		return;
	}
	UProceduralMeshComponent* Comp = nullptr;
	for (int32 i = 0; i < Chunks.Num(); ++i)
	{
		if (ChunkX[i] == CX && ChunkY[i] == CY)
		{
			Comp = Chunks[i];
			break;
		}
	}
	if (!Comp)
	{
		Comp = NewObject<UProceduralMeshComponent>(this);
		Comp->SetupAttachment(GetRootComponent());
		Comp->RegisterComponent();
		Comp->bUseComplexAsSimpleCollision = true;
		Comp->SetCollisionObjectType(ECC_WorldStatic);
		Comp->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
		Comp->SetCollisionResponseToAllChannels(ECR_Block);
		Comp->SetCastShadow(true);
		Chunks.Add(Comp);
		ChunkX.Add(CX);
		ChunkY.Add(CY);
	}
	const int32 N = 32;
	const float Step = AC::ChunkSize / float(N);
	TArray<FVector> V;
	TArray<int32> Idx;
	TArray<FVector> Norm;
	TArray<FVector2D> UV;
	TArray<FLinearColor> Col;
	TArray<FProcMeshTangent> Tan;
	V.SetNum((N + 1) * (N + 1));
	Norm.SetNum(V.Num());
	UV.SetNum(V.Num());
	Col.SetNum(V.Num());
	Tan.SetNum(V.Num());
	for (int32 Y = 0; Y <= N; ++Y)
	{
		for (int32 X = 0; X <= N; ++X)
		{
			const int32 Id = Y * (N + 1) + X;
			const float WX = OriginX + X * Step;
			const float WY = OriginY + Y * Step;
			const float H = Height.Sample(WX, WY);
			V[Id] = FVector(WX, WY, H);
			const FVector Nm = Height.Normal(WX, WY);
			Norm[Id] = Nm;
			UV[Id] = FVector2D(WX / 400.f, WY / 400.f);
			const EACSurface Surf = Height.SurfaceAt(WX, WY);
			const bool bRoad = Surf == EACSurface::Asphalt;
			const bool bDirt = Surf == EACSurface::Dirt || Surf == EACSurface::Sand;
			Col[Id] = FLinearColor(bRoad ? 1.f : 0.f, bDirt ? 1.f : 0.f, Surf == EACSurface::Rock ? 1.f : 0.f, 1.f);
			const FVector Tangent = FVector::CrossProduct(FVector::UpVector, Nm).GetSafeNormal();
			Tan[Id] = FProcMeshTangent(Tangent.IsNearlyZero() ? FVector::ForwardVector : Tangent, false);
		}
	}
	Idx.Reserve(N * N * 6);
	for (int32 Y = 0; Y < N; ++Y)
	{
		for (int32 X = 0; X < N; ++X)
		{
			const int32 A = Y * (N + 1) + X;
			Idx.Add(A);
			Idx.Add(A + 1);
			Idx.Add(A + N + 1);
			Idx.Add(A + 1);
			Idx.Add(A + N + 2);
			Idx.Add(A + N + 1);
		}
	}
	Comp->CreateMeshSection_LinearColor(0, V, Idx, Norm, UV, Col, Tan, true);
	Comp->SetMaterial(0, TerrainMID ? (UMaterialInterface*)TerrainMID : (UACAssets::Get(this) ? UACAssets::Get(this)->Terrain() : nullptr));
}

void AACIsland::RebuildChunkAt(float X, float Y)
{
	const int32 CX = FMath::FloorToInt((X + AC::MapHalf) / AC::ChunkSize);
	const int32 CY = FMath::FloorToInt((Y + AC::MapHalf) / AC::ChunkSize);
	for (int32 i = 0; i < Chunks.Num(); ++i)
	{
		if (ChunkX[i] == CX && ChunkY[i] == CY)
		{
			BuildChunk(CX, CY);
		}
	}
}

void AACIsland::DressFoliage()
{
	UACAssets* Assets = UACAssets::Get(this);
	if (!Assets)
	{
		return;
	}
	auto Make = [&](const TCHAR* MeshName, float Cull, bool bShadow)
	{
		UHierarchicalInstancedStaticMeshComponent* H = NewObject<UHierarchicalInstancedStaticMeshComponent>(this);
		H->SetupAttachment(GetRootComponent());
		H->SetStaticMesh(Assets->GetMesh(MeshName, false));
		H->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		H->SetCastShadow(bShadow);
		H->SetCullDistances(Cull * 0.45f, Cull);
		H->RegisterComponent();
		Foliage.Add(H);
		return H;
	};
	UHierarchicalInstancedStaticMeshComponent* Pines = Make(TEXT("SM_Pine"), 62000.f, true);
	UHierarchicalInstancedStaticMeshComponent* Leaf = Make(TEXT("SM_Broadleaf"), 56000.f, true);
	UHierarchicalInstancedStaticMeshComponent* Palm = Make(TEXT("SM_Palm"), 48000.f, true);
	UHierarchicalInstancedStaticMeshComponent* Bush = Make(TEXT("SM_Bush"), 18000.f, false);
	UHierarchicalInstancedStaticMeshComponent* Grass = Make(TEXT("SM_Grass"), 6500.f, false);
	UHierarchicalInstancedStaticMeshComponent* Rocks = Make(TEXT("SM_Rock_A"), 28000.f, true);
	int32 NT = 0, NB = 0, NG = 0, NR = 0;
	for (float Y = -98000.f; Y <= 98000.f; Y += 900.f)
	{
		for (float X = -98000.f; X <= 98000.f; X += 900.f)
		{
			const float Jx = (AC::Hash01(FMath::FloorToInt(X), FMath::FloorToInt(Y), Seed) - 0.5f) * 680.f;
			const float Jy = (AC::Hash01(FMath::FloorToInt(Y), FMath::FloorToInt(X), Seed + 3) - 0.5f) * 680.f;
			const float PX = X + Jx;
			const float PY = Y + Jy;
			const float H = Height.Sample(PX, PY);
			if (H < 70.f)
			{
				continue;
			}
			const EACSurface S = Height.SurfaceAt(PX, PY);
			if (S == EACSurface::Asphalt || S == EACSurface::Deep || S == EACSurface::Shallow)
			{
				continue;
			}
			bool bPad = false;
			for (const FACPOISite& P : POIs)
			{
				const float Keep = P.Kind == EACPOI::Airfield ? 9000.f : 2000.f;
				if (FVector::Dist2D(P.Location, FVector(PX, PY, 0)) < Keep)
				{
					bPad = true;
					break;
				}
			}
			const float R = AC::Hash01(FMath::FloorToInt(PX * 0.1f), FMath::FloorToInt(PY * 0.1f), Seed + 11);
			const float Forest = AC::FBM(PX * 0.00004f, PY * 0.00004f, 4, Seed + 19);
			const FVector Loc(PX, PY, H);
			const FRotator Rot(0.f, R * 360.f, (R - 0.5f) * 5.f);
			if (!bPad && (S == EACSurface::Grass || S == EACSurface::Dirt) && ((Forest > 0.44f && R > 0.16f) || R > 0.9f) && NT < 2400)
			{
				UHierarchicalInstancedStaticMeshComponent* Which = Forest > 0.68f ? Pines : (H < 350.f && R > 0.62f ? Palm : (R > 0.48f ? Leaf : Pines));
				Which->AddInstance(FTransform(Rot, Loc, FVector(1.05f + R * 0.9f)));
				++NT;
			}
			else if (!bPad && S != EACSurface::Snow && Forest > 0.38f && R < 0.12f && NB < 800)
			{
				Bush->AddInstance(FTransform(Rot, Loc, FVector(0.85f + R * 1.4f)));
				++NB;
			}
			// Grass cards are solid quads and read as neon signs. The terrain texture carries the ground.
			(void)Grass;
			(void)NG;
			if ((S == EACSurface::Rock || H > 7000.f) && R > 0.55f && NR < 280)
			{
				Rocks->AddInstance(FTransform(Rot, Loc, FVector(0.55f + R * 1.6f)));
				++NR;
			}
		}
	}
	UE_LOG(LogAshen, Log, TEXT("Foliage trees %d bushes %d grass %d rocks %d"), NT, NB, NG, NR);
}

AACPiece* AACIsland::AddBox(const FVector& Center, const FVector& Size, const FRotator& Rot, FName Slot, const FLinearColor& Tint, float HP, bool bWall, bool bRoof)
{
	if (!GetWorld() || Size.GetMin() < 4.f)
	{
		return nullptr;
	}
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AACPiece* Piece = GetWorld()->SpawnActor<AACPiece>(Center, Rot, Params);
	if (!Piece)
	{
		return nullptr;
	}
	Piece->Init(CubeMesh(), Size / 100.f, Slot, Tint, HP, bWall, bRoof);
	Pieces.Add(Piece);
	return Piece;
}

AACPickup* AACIsland::SpawnLoot(const FVector& Loc, EACItem Item, int32 Count)
{
	if (Item == EACItem::None || !GetWorld())
	{
		return nullptr;
	}
	FVector P = Loc;
	P.Z = GroundZ(P.X, P.Y) + 36.f;
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AACPickup* Pickup = GetWorld()->SpawnActor<AACPickup>(P, FRotator(0, FMath::FRand() * 360.f, 0), Params);
	if (Pickup)
	{
		Pickup->Init(Item, Count);
		Pickups.Add(Pickup);
	}
	return Pickup;
}

AACVehicle* AACIsland::SpawnVehicle(const FVector& Loc, float Yaw, uint8 Kind)
{
	if (!GetWorld())
	{
		return nullptr;
	}
	FVector P = Loc;
	P.Z = GroundZ(P.X, P.Y) + (Kind == 1 ? 20.f : 60.f);
	if (Kind == 1)
	{
		P.Z = FMath::Max(P.Z, 10.f);
	}
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AACVehicle* V = GetWorld()->SpawnActor<AACVehicle>(P, FRotator(0, Yaw, 0), Params);
	if (V)
	{
		V->Init(static_cast<EACVehicle>(Kind), Yaw);
		Vehicles.Add(V);
	}
	return V;
}

void AACIsland::PlacePOI(const FACPOISite& Site, FRandomStream& Rng)
{
	const FRotator Yaw(0.f, Site.Yaw, 0.f);
	const FVector O = Site.Location;
	auto Box = [&](FVector L, FVector S, FName Slot, FLinearColor Tint, float HP, bool bW, bool bR)
	{
		AddBox(O + Yaw.RotateVector(L), S, Yaw, Slot, Tint, HP, bW, bR);
	};
	auto LootAt = [&](FVector L, EACItem Item, int32 N)
	{
		SpawnLoot(O + Yaw.RotateVector(L) + FVector(0, 0, 20), Item, N);
	};
	const FLinearColor Concrete(0.72f, 0.7f, 0.66f);
	const FLinearColor Plaster(0.63f, 0.54f, 0.44f);
	const FLinearColor Metal(0.5f, 0.52f, 0.5f);
	const FLinearColor Roof(0.25f, 0.27f, 0.28f);
	const FLinearColor Sand(0.55f, 0.5f, 0.36f);
	const FLinearColor Wood(0.42f, 0.3f, 0.18f);
	auto House = [&](FVector C, float W, float D, float H, bool bHard)
	{
		const FName Wall = bHard ? FName(TEXT("Concrete")) : FName(TEXT("Plaster"));
		const FLinearColor WC = bHard ? Concrete : Plaster;
		Box(C + FVector(0, 0, 8), FVector(W, D, 16), TEXT("Concrete"), Concrete, 800.f, false, false);
		Box(C + FVector(0, -D * 0.5f, 16 + H * 0.5f), FVector(W, 26, H), Wall, WC, 360.f, true, false);
		Box(C + FVector(0, D * 0.5f, 16 + H * 0.5f), FVector(W, 26, H), Wall, WC, 360.f, true, false);
		Box(C + FVector(-W * 0.5f, 0, 16 + H * 0.5f), FVector(26, D, H), Wall, WC, 360.f, true, false);
		const float DoorW = 140.f, DoorH = 220.f;
		const float Side = FMath::Max(40.f, (D - DoorW) * 0.5f);
		Box(C + FVector(W * 0.5f, -(DoorW * 0.5f + Side * 0.5f), 16 + H * 0.5f), FVector(26, Side, H), Wall, WC, 280.f, true, false);
		Box(C + FVector(W * 0.5f, (DoorW * 0.5f + Side * 0.5f), 16 + H * 0.5f), FVector(26, Side, H), Wall, WC, 280.f, true, false);
		const float LintelH = FMath::Max(30.f, H - DoorH);
		Box(C + FVector(W * 0.5f, 0, 16 + DoorH + LintelH * 0.5f), FVector(26, DoorW, LintelH), Wall, WC, 180.f, true, false);
		Box(C + FVector(0, 0, 16 + H + 14), FVector(W + 70, D + 70, 24), TEXT("Metal"), Roof, 220.f, false, true);
		Box(C + FVector(0, 40, 48), FVector(70, 50, 50), TEXT("Wood"), Wood, 80.f, false, false);
	};
	auto Gun = [&]()
	{
		const float T = Rng.FRand();
		if (T < 0.2f) return EACItem::MK4;
		if (T < 0.36f) return EACItem::KR47;
		if (T < 0.48f) return EACItem::VX9;
		if (T < 0.58f) return EACItem::Breach;
		if (T < 0.7f) return EACItem::Sable;
		if (T < 0.8f) return EACItem::Sawtooth;
		if (T < 0.9f) return EACItem::P17;
		if (T < 0.96f) return EACItem::Longline;
		return EACItem::Hornet;
	};
	auto AmmoFor = [](EACItem G)
	{
		switch (ACWeapon(G).Ammo)
		{
		case EACAmmo::A762: return EACItem::Ammo762;
		case EACAmmo::A9: return EACItem::Ammo9;
		case EACAmmo::A12: return EACItem::Ammo12;
		case EACAmmo::A338: return EACItem::Ammo338;
		case EACAmmo::Rocket: return EACItem::Rocket;
		default: return EACItem::Ammo556;
		}
	};

	switch (Site.Kind)
	{
	case EACPOI::Airfield:
		Box(FVector(0, 0, 6), FVector(4200, 700, 12), TEXT("Concrete"), FLinearColor(0.2f, 0.2f, 0.2f), 2000.f, false, false);
		House(FVector(1600, 1400, 0), 2800, 1600, 620, true);
		House(FVector(-1800, -900, 0), 900, 700, 340, true);
		Box(FVector(-600, 900, 700), FVector(280, 280, 900), TEXT("Concrete"), Concrete, 700.f, true, false);
		Box(FVector(-600, 900, 1200), FVector(360, 360, 20), TEXT("Metal"), Metal, 200.f, false, true);
		for (int32 i = -6; i <= 6; ++i)
		{
			Box(FVector(i * 300.f, 420, 18), FVector(40, 40, 28), TEXT("Emissive"), FLinearColor(1.f, 0.85f, 0.4f), 20.f, false, false);
		}
		LootAt(FVector(900, 1400, 40), Gun(), 1);
		LootAt(FVector(1100, 1400, 40), EACItem::Ammo556, 120);
		LootAt(FVector(-1800, -700, 40), EACItem::Scope, 1);
		SpawnVehicle(O + Yaw.RotateVector(FVector(400, -1600, 0)), Site.Yaw, 0);
		SpawnVehicle(O + Yaw.RotateVector(FVector(-400, 1800, 0)), Site.Yaw + 90.f, 2);
		break;
	case EACPOI::Harbor:
		Box(FVector(900, 0, 30), FVector(1800, 340, 40), TEXT("Wood"), Wood, 260.f, false, false);
		House(FVector(-200, 500, 0), 1400, 800, 420, true);
		Box(FVector(200, -400, 180), FVector(40, 40, 360), TEXT("Metal"), Metal, 200.f, false, false);
		Box(FVector(200, -400, 340), FVector(220, 20, 16), TEXT("Metal"), Metal, 80.f, false, false);
		LootAt(FVector(-100, 500, 40), EACItem::VX9, 1);
		LootAt(FVector(200, 500, 40), EACItem::Ammo9, 90);
		LootAt(FVector(600, 0, 50), EACItem::Medkit, 1);
		SpawnVehicle(O + Yaw.RotateVector(FVector(1400, 200, 0)), Site.Yaw, 1);
		break;
	case EACPOI::FOB:
		for (int32 i = -4; i <= 4; ++i)
		{
			Box(FVector(i * 120.f, 700, 32), FVector(110, 48, 64), TEXT("Cloth"), Sand, 180.f, true, false);
			Box(FVector(i * 120.f, -700, 32), FVector(110, 48, 64), TEXT("Cloth"), Sand, 180.f, true, false);
		}
		House(FVector(0, 0, 0), 1100, 700, 320, true);
		House(FVector(-900, 400, 0), 640, 520, 280, true);
		Box(FVector(800, 0, 250), FVector(220, 220, 500), TEXT("Concrete"), Concrete, 500.f, true, false);
		LootAt(FVector(0, 0, 40), EACItem::MK4, 1);
		LootAt(FVector(80, 40, 40), EACItem::Vest, 1);
		LootAt(FVector(-900, 400, 40), EACItem::Frag, 2);
		LootAt(FVector(200, 80, 40), EACItem::Ammo556, 90);
		SpawnVehicle(O + Yaw.RotateVector(FVector(200, 900, 0)), Site.Yaw, 0);
		break;
	case EACPOI::Village:
		for (int32 i = 0; i < 5; ++i)
		{
			const float A = i * 1.2f;
			House(FVector(FMath::Cos(A) * 900.f, FMath::Sin(A) * 700.f, 0), 720.f + (i % 2) * 80.f, 560.f, 300.f, i % 2 == 0);
			LootAt(FVector(FMath::Cos(A) * 900.f, FMath::Sin(A) * 700.f, 40), i == 0 ? EACItem::KR47 : Gun(), 1);
		}
		LootAt(FVector(0, 0, 40), EACItem::Bandage, 2);
		LootAt(FVector(120, 0, 40), EACItem::Ammo762, 60);
		break;
	case EACPOI::Radar:
		Box(FVector(0, 0, 500), FVector(260, 260, 1000), TEXT("Metal"), Metal, 600.f, true, false);
		Box(FVector(0, 0, 1040), FVector(520, 520, 16), TEXT("Metal"), Metal, 160.f, false, true);
		House(FVector(700, 0, 0), 640, 500, 280, true);
		LootAt(FVector(700, 0, 40), EACItem::Longline, 1);
		LootAt(FVector(820, 0, 40), EACItem::Ammo338, 20);
		LootAt(FVector(700, 80, 40), EACItem::Scope, 1);
		break;
	case EACPOI::Lighthouse:
		Box(FVector(0, 0, 450), FVector(340, 340, 900), TEXT("Concrete"), FLinearColor(0.85f, 0.84f, 0.78f), 700.f, true, false);
		Box(FVector(0, 0, 980), FVector(220, 220, 160), TEXT("Concrete"), Concrete, 240.f, true, false);
		Box(FVector(0, 0, 1100), FVector(70, 70, 40), TEXT("Emissive"), FLinearColor(1.f, 0.9f, 0.6f), 30.f, false, false);
		House(FVector(500, 80, 0), 560, 460, 260, false);
		LootAt(FVector(500, 80, 40), EACItem::Sable, 1);
		LootAt(FVector(0, 160, 40), EACItem::Bandage, 1);
		break;
	case EACPOI::Farm:
		House(FVector(0, 0, 0), 1600, 900, 420, false);
		Box(FVector(-900, 500, 180), FVector(280, 280, 360), TEXT("Metal"), FLinearColor(0.55f, 0.2f, 0.16f), 300.f, true, false);
		for (int32 i = -3; i <= 3; ++i)
		{
			Box(FVector(700, i * 140.f, 40), FVector(20, 20, 80), TEXT("Wood"), Wood, 40.f, false, false);
		}
		LootAt(FVector(0, 0, 40), EACItem::Breach, 1);
		LootAt(FVector(100, 0, 40), EACItem::Ammo12, 24);
		LootAt(FVector(-200, 100, 40), EACItem::Medkit, 1);
		break;
	case EACPOI::Depot:
		for (int32 i = 0; i < 6; ++i)
		{
			const FLinearColor Paint = (i % 2) ? FLinearColor(0.15f, 0.28f, 0.22f) : FLinearColor(0.32f, 0.22f, 0.14f);
			Box(FVector((i % 3) * 320.f - 320.f, (i / 3) * 280.f - 140.f, 75), FVector(280, 120, 150), TEXT("Metal"), Paint, 420.f, true, false);
		}
		House(FVector(0, -700, 0), 700, 500, 300, true);
		LootAt(FVector(0, -700, 40), EACItem::Hornet, 1);
		LootAt(FVector(80, -700, 40), EACItem::Rocket, 3);
		LootAt(FVector(-200, 0, 40), EACItem::Sawtooth, 1);
		LootAt(FVector(-80, 0, 40), EACItem::Ammo556, 150);
		SpawnVehicle(O + Yaw.RotateVector(FVector(0, 600, 0)), Site.Yaw + 20.f, 0);
		break;
	default:
		for (int32 i = 0; i < 3; ++i)
		{
			Box(FVector(i * 220.f - 220.f, 0, 55), FVector(200, 160, 110), TEXT("Cloth"), Sand, 90.f, false, false);
		}
		Box(FVector(0, 200, 28), FVector(80, 80, 56), TEXT("Metal"), FLinearColor(0.3f, 0.12f, 0.08f), 60.f, false, false);
		LootAt(FVector(0, -80, 30), Gun(), 1);
		LootAt(FVector(70, -80, 30), EACItem::Bandage, 1);
		LootAt(FVector(-70, -40, 30), EACItem::Helmet, 1);
		break;
	}
	LootAt(FVector(Rng.FRandRange(-200.f, 200.f), Rng.FRandRange(-200.f, 200.f), 30), AmmoFor(Gun()), 45);
	if (Rng.FRand() < 0.45f)
	{
		LootAt(FVector(180, -160, 30), EACItem::Smoke, 1);
	}
	if (Rng.FRand() < 0.35f)
	{
		LootAt(FVector(-160, 160, 30), EACItem::RedDot, 1);
	}
	if (Rng.FRand() < 0.22f)
	{
		LootAt(FVector(40, 220, 30), EACItem::ACOG, 1);
	}
	(void)Gun;
}

void AACIsland::DressPlaces()
{
	FRandomStream Rng(Seed + 91);
	for (const FACPOISite& S : POIs)
	{
		PlacePOI(S, Rng);
	}
	for (const TArray<FVector>& Road : Roads)
	{
		for (int32 i = 0; i < Road.Num(); i += 3)
		{
			if (Rng.FRand() < 0.25f)
			{
				SpawnLoot(Road[i] + FVector(Rng.FRandRange(-400.f, 400.f), Rng.FRandRange(-400.f, 400.f), 0), Rng.FRand() < 0.5f ? EACItem::Ammo556 : EACItem::Bandage, Rng.FRand() < 0.5f ? 30 : 1);
			}
		}
	}
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Plane = GetWorld()->SpawnActor<AACPlane>(PlaneStart, (PlaneEnd - PlaneStart).Rotation(), Params);
	if (Plane)
	{
		Plane->Launch(PlaneStart, PlaneStart, 0.f);
		Plane->bAirborne = false;
	}
}

void AACIsland::StartPlane()
{
	if (Plane)
	{
		Plane->Launch(PlaneStart, PlaneEnd, 7600.f);
	}
}

void AACIsland::BuildMinimap()
{
	const int32 N = 256;
	MapTex = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8);
	if (!MapTex || !MapTex->GetPlatformData() || MapTex->GetPlatformData()->Mips.Num() == 0)
	{
		return;
	}
	FColor* P = static_cast<FColor*>(MapTex->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 Y = 0; Y < N; ++Y)
	{
		for (int32 X = 0; X < N; ++X)
		{
			const float WX = -AC::MapHalf + (X + 0.5f) / N * AC::MapSize;
			const float WY = -AC::MapHalf + (Y + 0.5f) / N * AC::MapSize;
			const float H = GroundZ(WX, WY);
			const EACSurface S = SurfaceAt(WX, WY);
			FColor C(20, 36, 48);
			switch (S)
			{
			case EACSurface::Shallow: C = FColor(48, 92, 96); break;
			case EACSurface::Sand: C = FColor(176, 156, 112); break;
			case EACSurface::Grass: C = FColor(68, 92, 52); break;
			case EACSurface::Dirt: C = FColor(110, 86, 54); break;
			case EACSurface::Rock: C = FColor(120, 116, 108); break;
			case EACSurface::Snow: C = FColor(226, 230, 232); break;
			case EACSurface::Asphalt: C = FColor(70, 70, 72); break;
			default: break;
			}
			const float Shade = FMath::Clamp(0.75f + H / 28000.f, 0.45f, 1.15f);
			C.R = uint8(FMath::Clamp(int32(C.R * Shade), 0, 255));
			C.G = uint8(FMath::Clamp(int32(C.G * Shade), 0, 255));
			C.B = uint8(FMath::Clamp(int32(C.B * Shade), 0, 255));
			P[(N - 1 - Y) * N + X] = C;
		}
	}
	MapTex->GetPlatformData()->Mips[0].BulkData.Unlock();
	MapTex->SRGB = true;
	MapTex->UpdateResource();
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->SetMiniMap(MapTex);
	}
}

void AACIsland::UpdateZoneWall()
{
	if (FMath::Abs(BuiltZone - ZoneRadius) < 400.f && ZoneWall)
	{
		return;
	}
	BuiltZone = ZoneRadius;
	if (!ZoneWall)
	{
		ZoneWall = NewObject<UProceduralMeshComponent>(this);
		ZoneWall->SetupAttachment(GetRootComponent());
		ZoneWall->RegisterComponent();
		ZoneWall->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		ZoneWall->SetCastShadow(false);
		ZoneWall->SetTranslucentSortPriority(20);
	}
	if (ZoneRadius < 300.f)
	{
		ZoneWall->SetVisibility(false);
		return;
	}
	ZoneWall->SetVisibility(true);
	const int32 Seg = 48;
	const float H0 = -200.f;
	const float H1 = 16000.f;
	TArray<FVector> V;
	TArray<int32> I;
	TArray<FVector> N;
	TArray<FVector2D> UV;
	TArray<FLinearColor> C;
	TArray<FProcMeshTangent> T;
	for (int32 s = 0; s <= Seg; ++s)
	{
		const float A = (float(s) / Seg) * 2.f * PI;
		const FVector P = ZoneCenter + FVector(FMath::Cos(A) * ZoneRadius, FMath::Sin(A) * ZoneRadius, 0.f);
		V.Add(FVector(P.X, P.Y, H0));
		V.Add(FVector(P.X, P.Y, H1));
		const FVector Nm(-FMath::Cos(A), -FMath::Sin(A), 0.f);
		N.Add(Nm);
		N.Add(Nm);
		UV.Add(FVector2D(float(s), 0));
		UV.Add(FVector2D(float(s), 1));
		C.Add(FLinearColor(1, 0.3f, 0.05f, 1));
		C.Add(FLinearColor(1, 0.3f, 0.05f, 0.2f));
		T.Add(FProcMeshTangent(0, 0, 1));
		T.Add(FProcMeshTangent(0, 0, 1));
	}
	for (int32 s = 0; s < Seg; ++s)
	{
		const int32 A = s * 2;
		I.Add(A);
		I.Add(A + 1);
		I.Add(A + 2);
		I.Add(A + 1);
		I.Add(A + 3);
		I.Add(A + 2);
	}
	ZoneWall->CreateMeshSection_LinearColor(0, V, I, N, UV, C, T, false);
	if (ZoneMID)
	{
		ZoneWall->SetMaterial(0, ZoneMID);
	}
	else if (UACAssets* Assets = UACAssets::Get(this))
	{
		ZoneWall->SetMaterial(0, Assets->Zone());
	}
}

void AACIsland::CullChunks()
{
	FVector Cam = FVector::ZeroVector;
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		FRotator R;
		PC->GetPlayerViewPoint(Cam, R);
	}
	const float Limit = Cam.Z > 12000.f ? 220000.f : 38000.f;
	for (int32 i = 0; i < Chunks.Num(); ++i)
	{
		if (!Chunks[i])
		{
			continue;
		}
		const float CX = -AC::MapHalf + (ChunkX[i] + 0.5f) * AC::ChunkSize;
		const float CY = -AC::MapHalf + (ChunkY[i] + 0.5f) * AC::ChunkSize;
		const float D = FVector::Dist2D(Cam, FVector(CX, CY, 0));
		Chunks[i]->SetVisibility(D < Limit);
	}
}

void AACIsland::Explode(const FVector& Loc, float Radius, float Damage, AActor* Instigator, const FString& Weapon, bool bCrater)
{
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(TEXT("explode"), Loc, 1.15f, FMath::FRandRange(0.92f, 1.05f), 28000.f);
	}
	if (APointLight* Light = GetWorld()->SpawnActor<APointLight>(Loc, FRotator::ZeroRotator))
	{
		Light->SetMobility(EComponentMobility::Movable);
		if (UPointLightComponent* C = Cast<UPointLightComponent>(Light->GetLightComponent()))
		{
			C->SetIntensity(180000.f);
			C->SetAttenuationRadius(FMath::Max(900.f, Radius * 5.f));
			C->SetLightColor(FLinearColor(1.f, 0.62f, 0.28f));
			C->SetCastShadows(false);
		}
		Light->SetLifeSpan(0.09f);
	}
	TArray<FOverlapResult> Overs;
	FCollisionObjectQueryParams Obj;
	Obj.AddObjectTypesToQuery(ECC_Pawn);
	Obj.AddObjectTypesToQuery(ECC_WorldStatic);
	Obj.AddObjectTypesToQuery(ECC_WorldDynamic);
	GetWorld()->OverlapMultiByObjectType(Overs, Loc, FQuat::Identity, Obj, FCollisionShape::MakeSphere(Radius));
	TSet<AActor*> Seen;
	for (const FOverlapResult& O : Overs)
	{
		AActor* Actor = O.GetActor();
		if (!Actor || Seen.Contains(Actor))
		{
			continue;
		}
		Seen.Add(Actor);
		const float Dist = FVector::Dist(Loc, Actor->GetActorLocation());
		const float Fall = FMath::Square(1.f - FMath::Clamp(Dist / Radius, 0.f, 1.f));
		if (Fall <= 0.02f)
		{
			continue;
		}
		FHitResult Block;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(ACBoom), false, Instigator);
		const FVector Aim = Actor->GetActorLocation() + FVector(0, 0, 60);
		const bool bClear = !GetWorld()->LineTraceSingleByChannel(Block, Loc, Aim, ECC_Visibility, Q) || Block.GetActor() == Actor;
		if (!bClear)
		{
			continue;
		}
		const float Dmg = Damage * Fall;
		if (AACCharacter* Ch = Cast<AACCharacter>(Actor))
		{
			Ch->ReceiveHit(Dmg, Cast<AACCharacter>(Instigator), false, Weapon);
			Ch->Shake(Fall * 4.f);
		}
		else if (AACPiece* Piece = Cast<AACPiece>(Actor))
		{
			if (Piece->Hurt(Dmg * 1.4f))
			{
				NotifyBroken(Piece, Piece->GetActorLocation());
			}
		}
		else if (AACVehicle* Veh = Cast<AACVehicle>(Actor))
		{
			Veh->HP -= Dmg * 1.6f;
		}
	}
	if (bCrater && GroundZ(Loc.X, Loc.Y) > -200.f)
	{
		Height.Carve(Loc.X, Loc.Y, Radius * 0.85f, FMath::Min(220.f, Radius * 0.45f));
		RebuildChunkAt(Loc.X, Loc.Y);
		RebuildChunkAt(Loc.X + Radius, Loc.Y);
		RebuildChunkAt(Loc.X - Radius, Loc.Y);
		RebuildChunkAt(Loc.X, Loc.Y + Radius);
		RebuildChunkAt(Loc.X, Loc.Y - Radius);
	}
	if (Debris < 24 && CubeMesh())
	{
		for (int32 n = 0; n < 4 && Debris < 24; ++n)
		{
			AStaticMeshActor* Bit = GetWorld()->SpawnActor<AStaticMeshActor>(Loc, FRotator::ZeroRotator);
			if (!Bit)
			{
				break;
			}
			Bit->SetLifeSpan(5.f);
			UStaticMeshComponent* MC = Bit->GetStaticMeshComponent();
			MC->SetMobility(EComponentMobility::Movable);
			MC->SetStaticMesh(CubeMesh());
			MC->SetWorldScale3D(FVector(FMath::FRandRange(0.12f, 0.35f)));
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				MC->SetMaterial(0, Assets->Resolve(TEXT("Concrete")));
			}
			MC->SetSimulatePhysics(true);
			MC->AddImpulse(FMath::VRand() * 180.f + FVector(0, 0, 260.f), NAME_None, true);
			++Debris;
		}
	}
}

void AACIsland::NotifyBroken(AACPiece* Piece, const FVector& At)
{
	if (!Piece)
	{
		return;
	}
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		const bool bWood = Piece->Slot.ToString().Contains(TEXT("Wood"));
		Assets->PlayAt(bWood ? TEXT("impact_wood") : TEXT("impact_concrete"), At, 0.8f, FMath::FRandRange(0.7f, 1.1f), 3500.f);
	}
	for (AACPiece* Other : Pieces)
	{
		if (!Other || Other == Piece || Other->IsDead())
		{
			continue;
		}
		const float D = FVector::Dist(Other->GetActorLocation(), Piece->GetActorLocation());
		if (Piece->bWall && Other->bRoof && D < 450.f)
		{
			if (Other->Hurt(90.f))
			{
				NotifyBroken(Other, Other->GetActorLocation());
			}
		}
		else if (D < 160.f && Piece->bWall && Other->bWall)
		{
			Other->Hurt(35.f);
		}
	}
}

void AACIsland::AddSmoke(const FVector& Loc, float Radius, float Seconds)
{
	FSmoke S;
	S.Loc = Loc;
	S.Radius = Radius;
	S.Until = GetWorld()->GetTimeSeconds() + Seconds;
	Smokes.Add(S);
	if (UStaticMesh* Sphere = SphereMesh())
	{
		AStaticMeshActor* Puff = GetWorld()->SpawnActor<AStaticMeshActor>(Loc, FRotator::ZeroRotator);
		if (Puff)
		{
			Puff->SetLifeSpan(Seconds);
			UStaticMeshComponent* MC = Puff->GetStaticMeshComponent();
			MC->SetStaticMesh(Sphere);
			MC->SetWorldScale3D(FVector(Radius / 50.f));
			MC->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			MC->SetCastShadow(false);
			if (ZoneMID)
			{
				UMaterialInstanceDynamic* SmokeMat = UMaterialInstanceDynamic::Create(ZoneMID, this);
				SmokeMat->SetVectorParameterValue(TEXT("Tint"), FLinearColor(0.65f, 0.68f, 0.62f, 1.f));
				MC->SetMaterial(0, SmokeMat);
			}
		}
	}
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(TEXT("zone"), Loc, 0.5f, 0.6f, 2500.f);
	}
}

bool AACIsland::SmokeBlocks(const FVector& A, const FVector& B) const
{
	const float Now = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
	const FVector AB = B - A;
	const float Len2 = FMath::Max(1.f, AB.SizeSquared());
	for (const FSmoke& S : Smokes)
	{
		if (S.Until < Now)
		{
			continue;
		}
		const float T = FMath::Clamp(FVector::DotProduct(S.Loc - A, AB) / Len2, 0.f, 1.f);
		if (FVector::DistSquared(A + AB * T, S.Loc) < FMath::Square(S.Radius * 0.65f))
		{
			return true;
		}
	}
	return false;
}

void AACIsland::ReportNoise(const FVector& Loc, float Radius, AActor* Source)
{
	FHeard H;
	H.Loc = Loc;
	H.Radius = Radius;
	H.Time = GetWorld()->GetTimeSeconds();
	H.Source = Source;
	Noises.Add(H);
	if (Noises.Num() > 12)
	{
		Noises.RemoveAt(0);
	}
}

void AACIsland::SetPing(const FVector& Loc)
{
	FVector P = Loc;
	P.Z = GroundZ(P.X, P.Y);
	if (!PingBeam)
	{
		PingBeam = GetWorld()->SpawnActor<AStaticMeshActor>(P, FRotator::ZeroRotator);
		if (AStaticMeshActor* A = Cast<AStaticMeshActor>(PingBeam.Get()))
		{
			A->GetStaticMeshComponent()->SetStaticMesh(CubeMesh());
			A->GetStaticMeshComponent()->SetWorldScale3D(FVector(0.08f, 0.08f, 80.f));
			A->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			A->GetStaticMeshComponent()->SetCastShadow(false);
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				A->GetStaticMeshComponent()->SetMaterial(0, Assets->Resolve(TEXT("Emissive"), FLinearColor(0.2f, 0.85f, 1.f)));
			}
		}
	}
	if (PingBeam)
	{
		PingBeam->SetActorLocation(P + FVector(0, 0, 4000.f));
		PingBeam->SetActorHiddenInGame(false);
		PingBeam->SetLifeSpan(0.f);
		PingUntil = GetWorld()->GetTimeSeconds() + 8.f;
	}
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->Play2D(TEXT("ui"), 0.6f, 1.4f);
	}
}

bool AACIsland::FindPath(const FVector& From, const FVector& To, TArray<FVector>& Out) const
{
	Out.Reset();
	if (Height.Heights.Num() == 0)
	{
		Out.Add(To);
		return false;
	}
	const int32 N = 48;
	const float Cell = AC::MapSize / float(N);
	auto CellOf = [&](const FVector& P, int32& X, int32& Y)
	{
		X = FMath::Clamp(FMath::FloorToInt((P.X + AC::MapHalf) / Cell), 0, N - 1);
		Y = FMath::Clamp(FMath::FloorToInt((P.Y + AC::MapHalf) / Cell), 0, N - 1);
	};
	int32 SX, SY, GX, GY;
	CellOf(From, SX, SY);
	CellOf(To, GX, GY);
	const int32 Count = N * N;
	TArray<float> GScore;
	GScore.Init(1.e9f, Count);
	TArray<int32> Parent;
	Parent.Init(-1, Count);
	TArray<uint8> Closed;
	Closed.SetNumZeroed(Count);
	auto Id = [&](int32 X, int32 Y) { return Y * N + X; };
	auto Cost = [&](int32 X, int32 Y)
	{
		const float WX = -AC::MapHalf + (X + 0.5f) * Cell;
		const float WY = -AC::MapHalf + (Y + 0.5f) * Cell;
		const float H = Height.Sample(WX, WY);
		if (H < -50.f)
		{
			return 10.f;
		}
		const float Slope = 1.f - Height.SlopeZ(WX, WY);
		float C = 1.f + Slope * 4.5f;
		if (FVector::Dist2D(FVector(WX, WY, 0), ZoneCenter) > ZoneRadius)
		{
			C += 2.5f;
		}
		return C;
	};
	TArray<int32> Open;
	const int32 StartId = Id(SX, SY);
	const int32 Goal = Id(GX, GY);
	GScore[StartId] = 0.f;
	Open.Add(StartId);
	int32 Guard = 0;
	while (Open.Num() && Guard++ < 6000)
	{
		int32 Best = 0;
		for (int32 i = 1; i < Open.Num(); ++i)
		{
			if (GScore[Open[i]] < GScore[Open[Best]])
			{
				Best = i;
			}
		}
		const int32 Cur = Open[Best];
		Open.RemoveAtSwap(Best);
		if (Closed[Cur])
		{
			continue;
		}
		Closed[Cur] = 1;
		if (Cur == Goal)
		{
			break;
		}
		const int32 CX = Cur % N;
		const int32 CY = Cur / N;
		for (int32 DY = -1; DY <= 1; ++DY)
		{
			for (int32 DX = -1; DX <= 1; ++DX)
			{
				if (DX == 0 && DY == 0)
				{
					continue;
				}
				const int32 NX = CX + DX;
				const int32 NY = CY + DY;
				if (NX < 0 || NY < 0 || NX >= N || NY >= N)
				{
					continue;
				}
				const int32 NID = Id(NX, NY);
				if (Closed[NID])
				{
					continue;
				}
				const float StepCost = (DX != 0 && DY != 0) ? 1.414f : 1.f;
				const float NG = GScore[Cur] + StepCost * Cost(NX, NY);
				if (NG < GScore[NID])
				{
					GScore[NID] = NG;
					Parent[NID] = Cur;
					Open.Add(NID);
				}
			}
		}
	}
	if (Parent[Goal] < 0 && Goal != StartId)
	{
		Out.Add(To);
		return false;
	}
	TArray<int32> Rev;
	for (int32 C = Goal; C >= 0 && Rev.Num() < Count; C = Parent[C])
	{
		Rev.Add(C);
		if (C == StartId)
		{
			break;
		}
	}
	for (int32 i = Rev.Num() - 1; i >= 0; --i)
	{
		const int32 X = Rev[i] % N;
		const int32 Y = Rev[i] / N;
		FVector P(-AC::MapHalf + (X + 0.5f) * Cell, -AC::MapHalf + (Y + 0.5f) * Cell, 0.f);
		P.Z = Height.Sample(P.X, P.Y) + 92.f;
		Out.Add(P);
	}
	if (Out.Num())
	{
		Out.Last() = To;
		Out.Last().Z = Height.Sample(To.X, To.Y) + 92.f;
	}
	return Out.Num() > 0;
}

void AACIsland::TickShells(float DT)
{
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (!GS || (GS->Phase != EACPhase::Combat && GS->Phase != EACPhase::Plane))
	{
		return;
	}
	if (GS->Phase != EACPhase::Combat)
	{
		return;
	}
	ShellLeft -= DT;
	if (ShellLeft <= 0.f)
	{
		ShellLeft = GS->bShrinking ? FMath::FRandRange(6.f, 11.f) : FMath::FRandRange(14.f, 22.f);
		FVector P = ZoneCenter;
		const float Ang = FMath::FRand() * 2.f * PI;
		float Rad = ZoneRadius + FMath::FRandRange(400.f, 7000.f);
		for (TActorIterator<AACCharacter> It(GetWorld()); It; ++It)
		{
			if (It->IsFighting() && FVector::Dist2D(It->GetActorLocation(), ZoneCenter) > ZoneRadius && FMath::FRand() < 0.45f)
			{
				P = It->GetActorLocation();
				Rad = FMath::FRandRange(200.f, 1800.f);
				break;
			}
		}
		if (P.Equals(ZoneCenter))
		{
			P = ZoneCenter + FVector(FMath::Cos(Ang) * Rad, FMath::Sin(Ang) * Rad, 0.f);
		}
		else
		{
			P += FVector(FMath::FRandRange(-800.f, 800.f), FMath::FRandRange(-800.f, 800.f), 0.f);
		}
		P.Z = GroundZ(P.X, P.Y);
		FShell S;
		S.Loc = P;
		S.When = GetWorld()->GetTimeSeconds() + 1.15f;
		Shells.Add(S);
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Assets->PlayAt(TEXT("whiz"), P + FVector(0, 0, 4000), 0.9f, 0.55f, 20000.f);
		}
	}
	const float Now = GetWorld()->GetTimeSeconds();
	for (int32 i = Shells.Num() - 1; i >= 0; --i)
	{
		if (Now >= Shells[i].When)
		{
			Explode(Shells[i].Loc, 780.f, 140.f, nullptr, TEXT("Artillery"), true);
			Shells.RemoveAt(i);
		}
	}
}

void AACIsland::TickSupply(float DT)
{
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (!GS || GS->Phase != EACPhase::Combat)
	{
		return;
	}
	SupplyLeft -= DT;
	if (SupplyLeft > 0.f)
	{
		return;
	}
	SupplyLeft = 110.f;
	const float Ang = FMath::FRand() * 2.f * PI;
	const float Rad = FMath::FRandRange(0.f, FMath::Max(500.f, ZoneRadius * 0.7f));
	FVector P = ZoneCenter + FVector(FMath::Cos(Ang) * Rad, FMath::Sin(Ang) * Rad, 0);
	for (int32 n = 0; n < 8 && GroundZ(P.X, P.Y) < 40.f; ++n)
	{
		P = ZoneCenter + FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0).GetSafeNormal() * Rad;
	}
	UStaticMeshComponent* Crate = NewObject<UStaticMeshComponent>(this);
	Crate->SetStaticMesh(CubeMesh());
	Crate->SetupAttachment(GetRootComponent());
	Crate->RegisterComponent();
	Crate->SetWorldScale3D(FVector(0.9f, 0.7f, 0.7f));
	Crate->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Crate->SetWorldLocation(FVector(P.X, P.Y, 18000.f));
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Crate->SetMaterial(0, Assets->Resolve(TEXT("Wood"), FLinearColor(0.45f, 0.32f, 0.16f)));
	}
	DropMeshes.Add(Crate);
	DropXY.Add(FVector(P.X, P.Y, 0));
	DropZ.Add(18000.f);
	GS->Say(TEXT("Care package inbound. Marked inside the ring."));
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->Play2D(TEXT("radio"), 0.7f, 1.f);
	}
}

void AACIsland::TickQuality(float DT)
{
	const float Inst = DT > 0.f ? 1.f / DT : 60.f;
	Fps = Fps * 0.92f + Inst * 0.08f;
	QualityHold += DT;
	auto Apply = [&](int32 Level)
	{
		Quality = Level;
		if (Level <= 0)
		{
			SetCVar(TEXT("r.ScreenPercentage"), 58.f);
			SetCVar(TEXT("r.Shadow.CSM.MaxCascades"), 1.f);
			SetCVar(TEXT("r.Shadow.MaxResolution"), 512.f);
			for (UHierarchicalInstancedStaticMeshComponent* H : Foliage)
			{
				if (H && H->GetStaticMesh() && H->GetStaticMesh()->GetName().Contains(TEXT("Grass")))
				{
					H->SetVisibility(false);
				}
			}
		}
		else if (Level == 1)
		{
			SetCVar(TEXT("r.ScreenPercentage"), 72.f);
			SetCVar(TEXT("r.Shadow.CSM.MaxCascades"), 2.f);
			SetCVar(TEXT("r.Shadow.MaxResolution"), 1024.f);
		}
		else
		{
			SetCVar(TEXT("r.ScreenPercentage"), 85.f);
			SetCVar(TEXT("r.Shadow.CSM.MaxCascades"), 2.f);
			SetCVar(TEXT("r.Shadow.MaxResolution"), 1024.f);
		}
		if (Level == 0 && bClouds && CloudActor.IsValid())
		{
			CloudActor->Destroy();
			bClouds = false;
		}
	};
	if (QualityHold > 5.f && Fps < 40.f && Quality > 0)
	{
		Apply(Quality - 1);
		QualityHold = 0.f;
	}
	else if (QualityHold > 8.f && Fps > 57.f && Quality < 2)
	{
		Apply(Quality + 1);
		QualityHold = 0.f;
	}
}
