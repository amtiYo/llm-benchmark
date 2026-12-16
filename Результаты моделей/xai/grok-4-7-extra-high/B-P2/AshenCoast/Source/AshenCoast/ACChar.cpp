#include "ACChar.h"

#include "ACAssets.h"
#include "ACGame.h"
#include "ACVehicle.h"
#include "ACWorld.h"
#include "AIController.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	const TCHAR* GunSnd(EACItem Item, bool bQuiet)
	{
		if (bQuiet)
		{
			return TEXT("gun_suppressed");
		}
		switch (Item)
		{
		case EACItem::KR47: return TEXT("gun_kr47");
		case EACItem::VX9: return TEXT("gun_vx9");
		case EACItem::Sable: return TEXT("gun_sable");
		case EACItem::Longline: return TEXT("gun_longline");
		case EACItem::Breach: return TEXT("gun_breach");
		case EACItem::Sawtooth: return TEXT("gun_saw");
		case EACItem::P17: return TEXT("gun_pistol");
		case EACItem::Hornet: return TEXT("gun_rocket");
		default: return TEXT("gun_mk4");
		}
	}

	int32 AmmoSlot(EACAmmo Ammo)
	{
		return FMath::Clamp(int32(Ammo), 0, 7);
	}
}

AACCharacter::AACCharacter()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(42.f, 90.f);
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = true;
	bUseControllerRotationRoll = false;
	UCharacterMovementComponent* Move = GetCharacterMovement();
	Move->bOrientRotationToMovement = false;
	Move->MaxWalkSpeed = 500.f;
	Move->MaxWalkSpeedCrouched = 250.f;
	Move->JumpZVelocity = 540.f;
	Move->AirControl = 0.42f;
	Move->GravityScale = 1.15f;
	Move->BrakingDecelerationWalking = 1650.f;
	Move->GroundFriction = 8.f;
	Move->MaxAcceleration = 2400.f;
	Move->NavAgentProps.bCanCrouch = true;
	Move->SetCrouchedHalfHeight(58.f);
	Move->MaxStepHeight = 48.f;
	Move->SetWalkableFloorAngle(50.f);
	GetMesh()->SetVisibility(false);
	GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetMesh()->SetComponentTickEnabled(false);

	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Cam"));
	Camera->SetupAttachment(GetCapsuleComponent());
	Camera->SetRelativeLocation(FVector(0.f, 0.f, 68.f));
	Camera->bUsePawnControlRotation = true;
	Camera->SetFieldOfView(95.f);

	Body = CreateDefaultSubobject<UACSkinnedComponent>(TEXT("Body"));
	Body->SetupAttachment(GetCapsuleComponent());
	Body->SetRelativeLocation(FVector(0.f, 0.f, -90.f));
	Body->SetCastHiddenShadow(true);

	ViewRig = CreateDefaultSubobject<USceneComponent>(TEXT("ViewRig"));
	ViewRig->SetupAttachment(Camera);
	auto ViewPart = [&](const TCHAR* Name) -> UStaticMeshComponent*
	{
		UStaticMeshComponent* M = CreateDefaultSubobject<UStaticMeshComponent>(Name);
		M->SetupAttachment(ViewRig);
		M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		M->SetCastShadow(false);
		M->SetOnlyOwnerSee(true);
		return M;
	};
	ViewGun = ViewPart(TEXT("ViewGun"));
	ViewArms = ViewPart(TEXT("ViewArms"));
	ViewArms->SetRelativeLocation(FVector(-4.f, 0.f, 2.f));
	ViewMag = ViewPart(TEXT("ViewMag"));
	ViewOptic = ViewPart(TEXT("ViewOptic"));
	ViewSupp = ViewPart(TEXT("ViewSupp"));
	ViewMag->SetRelativeLocation(FVector(2.f, 0.f, -6.f));
	ViewOptic->SetRelativeLocation(FVector(14.f, 0.f, 7.f));
	ViewSupp->SetRelativeLocation(FVector(48.f, 0.f, 2.f));

	ViewFill = CreateDefaultSubobject<UPointLightComponent>(TEXT("ViewFill"));
	ViewFill->SetupAttachment(Camera);
	ViewFill->SetRelativeLocation(FVector(28.f, 2.f, 8.f));
	ViewFill->SetIntensity(10.f);
	ViewFill->SetAttenuationRadius(180.f);
	ViewFill->SetCastShadows(false);
	ViewFill->bUseInverseSquaredFalloff = false;
	ViewFill->SetLightColor(FLinearColor(1.f, 0.96f, 0.88f));
	ViewFill->SetVisibility(false);

	WorldGun = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("WorldGun"));
	WorldGun->SetupAttachment(GetCapsuleComponent());
	WorldGun->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	WorldGun->SetCastShadow(true);
	WorldGun->SetOwnerNoSee(true);

	Chute = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Chute"));
	Chute->SetupAttachment(GetCapsuleComponent());
	Chute->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Chute->SetRelativeLocation(FVector(0.f, 0.f, 40.f));
	Chute->SetVisibility(false);

	Lamp = CreateDefaultSubobject<USpotLightComponent>(TEXT("Lamp"));
	Lamp->SetupAttachment(Camera);
	Lamp->SetIntensity(65000.f);
	Lamp->SetAttenuationRadius(5200.f);
	Lamp->SetInnerConeAngle(14.f);
	Lamp->SetOuterConeAngle(32.f);
	Lamp->SetLightColor(FLinearColor(1.f, 0.95f, 0.85f));
	Lamp->SetVisibility(false);
	Lamp->SetCastShadows(false);
}

void AACCharacter::BeginPlay()
{
	Super::BeginPlay();
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	ReserveAmmo[AmmoSlot(EACAmmo::A9)] = 0;
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		if (const FACSkinnedMesh* Skin = Assets->GetSoldier())
		{
			Body->UseMesh(Skin);
		}
		Chute->SetStaticMesh(Assets->GetMesh(TEXT("SM_Chute"), false));
		if (ViewArms)
		{
			ViewArms->SetStaticMesh(Assets->GetMesh(TEXT("SM_Arms"), false));
		}
	}
	ApplyView();
	RefreshGunMesh();
	Tags.Add(FName(TEXT("Soldier")));
}

void AACCharacter::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	bBot = Cast<AAIController>(NewController) != nullptr;
	ApplyView();
}

void AACCharacter::ApplyView()
{
	const bool bFP = IsLocallyControlled() && !bBot;
	if (Body)
	{
		Body->SetOwnerNoSee(bFP);
	}
	ViewGun->SetVisibility(bFP);
	if (ViewArms)
	{
		// Rifle-pose arms swallow the pistol. The weapon mesh carries the view for now.
		ViewArms->SetVisibility(false);
	}
	if (ViewFill)
	{
		ViewFill->SetVisibility(bFP);
	}
	ViewMag->SetVisibility(false);
	ViewOptic->SetVisibility(bFP && Optic != EACItem::None);
	ViewSupp->SetVisibility(bFP && bSuppressor);
	WorldGun->SetOwnerNoSee(bFP);
	WorldGun->SetVisibility(!bAboard);
	if (!Body->HasMesh() && BlockParts.Num() == 0)
	{
		UStaticMesh* Cube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube"));
		auto Add = [&](FVector Loc, FVector Scale, FName PartSlot)
		{
			UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(this);
			M->SetStaticMesh(Cube);
			M->SetupAttachment(GetCapsuleComponent());
			M->RegisterComponent();
			M->SetRelativeLocation(Loc);
			M->SetRelativeScale3D(Scale);
			M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			M->SetCastShadow(true);
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				FLinearColor Tint(0.25f, 0.28f, 0.22f);
				if (Faction == EACFaction::Northreach) Tint = FLinearColor(0.22f, 0.28f, 0.32f);
				if (Faction == EACFaction::Halcyon) Tint = FLinearColor(0.32f, 0.3f, 0.18f);
				M->SetMaterial(0, Assets->Resolve(PartSlot, Tint));
			}
			BlockParts.Add(M);
		};
		Add(FVector(0, 0, 10), FVector(0.38f, 0.22f, 0.55f), TEXT("Cloth"));
		Add(FVector(0, 0, 62), FVector(0.22f, 0.2f, 0.22f), TEXT("Gear"));
		Add(FVector(8, 22, 18), FVector(0.12f, 0.12f, 0.4f), TEXT("Cloth"));
		Add(FVector(8, -22, 18), FVector(0.12f, 0.12f, 0.4f), TEXT("Cloth"));
		Add(FVector(0, 12, -50), FVector(0.14f, 0.14f, 0.45f), TEXT("Cloth"));
		Add(FVector(0, -12, -50), FVector(0.14f, 0.14f, 0.45f), TEXT("Cloth"));
	}
	for (UStaticMeshComponent* M : BlockParts)
	{
		if (M)
		{
			M->SetOwnerNoSee(bFP);
		}
	}
	FLinearColor Tint = FLinearColor(0.40f, 0.36f, 0.28f);
	if (Faction == EACFaction::Northreach)
	{
		Tint = FLinearColor(0.26f, 0.32f, 0.38f);
	}
	else if (Faction == EACFaction::Halcyon)
	{
		Tint = FLinearColor(0.34f, 0.36f, 0.20f);
	}
	if (Body && Body->HasMesh())
	{
		Body->Paint(Tint);
	}
}

AACIsland* AACCharacter::Island() const
{
	return ACFindIsland(this);
}

const FACWeaponDef& AACCharacter::Gun() const
{
	return ACWeapon(Guns[FMath::Clamp(Slot, 0, 2)]);
}

int32 AACCharacter::AmmoIndex() const
{
	return AmmoSlot(Gun().Ammo);
}

bool AACCharacter::WantAuto() const
{
	return Gun().bAuto && !bForceSemi;
}

FVector AACCharacter::Eye() const
{
	if (Camera)
	{
		return Camera->GetComponentLocation();
	}
	return GetActorLocation() + FVector(0, 0, bIsCrouched ? 36.f : 68.f);
}

FVector AACCharacter::AimDir() const
{
	return GetControlRotation().Vector();
}

void AACCharacter::Board(AACPlane* InPlane, int32 InSeat)
{
	Plane = InPlane;
	Seat = InSeat;
	bAboard = true;
	Stance = EACStance::OnFoot;
	if (InPlane)
	{
		PlaneRel = InPlane->SeatLocal(InSeat);
		SetActorLocation(InPlane->GetActorTransform().TransformPosition(PlaneRel));
		AddTickPrerequisiteActor(InPlane);
	}
	GetCharacterMovement()->SetMovementMode(MOVE_Flying);
	GetCharacterMovement()->Velocity = FVector::ZeroVector;
	GetCharacterMovement()->GravityScale = 0.f;
	if (Controller && InPlane)
	{
		FRotator Face = InPlane->GetActorRotation();
		Face.Pitch = 0.f;
		Controller->SetControlRotation(Face);
	}
}

void AACCharacter::BeginFreefall()
{
	if (!bAboard && Stance == EACStance::Freefall)
	{
		return;
	}
	const FVector Inherit = Plane.IsValid() ? Plane->Velocity : FVector::ZeroVector;
	if (AACPlane* P = Plane.Get())
	{
		const FVector Exit = P->GetActorTransform().TransformPosition(FVector(-780.f, 0.f, 180.f));
		SetActorLocation(Exit, false, nullptr, ETeleportType::TeleportPhysics);
	}
	bAboard = false;
	Stance = EACStance::Freefall;
	GetCharacterMovement()->GravityScale = 0.f;
	GetCharacterMovement()->SetMovementMode(MOVE_Flying);
	GetCharacterMovement()->Velocity = Inherit + FVector(0, 0, -400.f);
	if (Chute)
	{
		Chute->SetVisibility(false);
	}
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(TEXT("wind"), GetActorLocation(), 0.4f, 1.3f, 2000.f);
	}
}

void AACCharacter::OpenChute()
{
	if (Stance != EACStance::Freefall || bDead)
	{
		return;
	}
	Stance = EACStance::Parachute;
	if (Chute)
	{
		Chute->SetVisibility(true);
	}
	FVector V = GetCharacterMovement()->Velocity;
	V.Z = FMath::Max(V.Z, -900.f);
	GetCharacterMovement()->Velocity = V;
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(TEXT("parachute"), GetActorLocation(), 0.9f, 1.f, 4000.f);
	}
}

void AACCharacter::CutChute()
{
	if (Stance != EACStance::Parachute)
	{
		return;
	}
	Stance = EACStance::Freefall;
	if (Chute)
	{
		Chute->SetVisibility(false);
	}
}

void AACCharacter::EnterVehicle(AACVehicle* InVehicle)
{
	if (!InVehicle || !InVehicle->CanEnter() || bDead)
	{
		return;
	}
	Vehicle = InVehicle;
	InVehicle->SetDriver(this);
	Stance = EACStance::Vehicle;
	GetCharacterMovement()->DisableMovement();
	SetActorHiddenInGame(true);
	AttachToActor(InVehicle, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	SetActorRelativeLocation(FVector::ZeroVector);
	if (APlayerController* C = Cast<APlayerController>(GetController()))
	{
		C->SetViewTarget(InVehicle);
	}
}

void AACCharacter::LeaveVehicle()
{
	AACVehicle* V = Vehicle.Get();
	Vehicle = nullptr;
	DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
	SetActorHiddenInGame(false);
	if (V)
	{
		V->ClearDriver();
		SetActorLocation(V->GetActorLocation() + V->GetActorRightVector() * 180.f + FVector(0, 0, 40.f));
	}
	Stance = bDowned ? EACStance::Downed : EACStance::OnFoot;
	GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	GetCharacterMovement()->GravityScale = 1.15f;
	if (APlayerController* C = Cast<APlayerController>(GetController()))
	{
		C->SetViewTarget(this);
	}
}

void AACCharacter::Shake(float Amount)
{
	KickPitch += Amount * 1.4f;
	KickYaw += FMath::FRandRange(-0.4f, 0.4f) * Amount;
	HurtFlash = FMath::Max(HurtFlash, Amount * 0.35f);
}

void AACCharacter::PressSlot(int32 Index)
{
	if (Index >= 0 && Index < 3 && Guns[Index] != EACItem::None && Index != Slot)
	{
		Slot = Index;
		bReloading = false;
		SwitchLeft = 0.28f;
		ShotIndex = 0;
		RefreshGunMesh();
		if (IsLocallyControlled())
		{
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				Assets->Play2D(TEXT("ui"), 0.35f, 1.6f);
			}
		}
	}
}

void AACCharacter::RefreshGunMesh()
{
	UACAssets* Assets = UACAssets::Get(this);
	if (!Assets)
	{
		return;
	}
	const bool bHas = Guns[Slot] != EACItem::None && ACIsWeapon(Guns[Slot]);
	const FString Base = bHas ? FString(Gun().Mesh) : FString();
	auto SetPart = [&](UStaticMeshComponent* Comp, const FString& Name, bool bShow)
	{
		if (!Comp)
		{
			return;
		}
		Comp->SetVisibility(bShow && IsLocallyControlled() && !bBot);
		if (bShow)
		{
			if (UStaticMesh* SM = Assets->GetMesh(Name, false))
			{
				Comp->SetStaticMesh(SM);
			}
		}
	};
	// The whole weapon, not the Body slice. That slice is only the barrel.
	if (bHas)
	{
		SetPart(ViewGun, Base, true);
	}
	else
	{
		ViewGun->SetVisibility(false);
	}
	ViewMag->SetVisibility(false);
	if (bHas)
	{
		WorldGun->SetStaticMesh(Assets->GetMesh(Base, false));
		WorldGun->SetVisibility(!bAboard);
	}
	FString OpticMesh;
	if (Optic == EACItem::RedDot) OpticMesh = TEXT("SM_Optic_Red");
	else if (Optic == EACItem::ACOG) OpticMesh = TEXT("SM_Optic_Mid");
	else if (Optic == EACItem::Scope) OpticMesh = TEXT("SM_Optic_Long");
	if (!OpticMesh.IsEmpty())
	{
		ViewOptic->SetStaticMesh(Assets->GetMesh(OpticMesh, false));
		ViewOptic->SetVisibility(IsLocallyControlled() && !bBot);
	}
	else
	{
		ViewOptic->SetVisibility(false);
	}
	if (bSuppressor)
	{
		ViewSupp->SetStaticMesh(Assets->GetMesh(TEXT("SM_Suppressor"), false));
		ViewSupp->SetVisibility(IsLocallyControlled() && !bBot);
	}
	else
	{
		ViewSupp->SetVisibility(false);
	}
}

void AACCharacter::Give(EACItem Item, int32 Count, bool bForce)
{
	if (ACIsWeapon(Item))
	{
		const int32 S = ACWeaponSlot(Item);
		if (S < 0)
		{
			return;
		}
		if (Guns[S] == Item)
		{
			ReserveAmmo[AmmoSlot(ACWeapon(Item).Ammo)] += ACWeapon(Item).Mag;
			return;
		}
		if (Guns[S] == EACItem::None || bForce || ACItemTier(Item) > ACItemTier(Guns[S]))
		{
			if (bForce && Guns[S] != EACItem::None && Guns[S] != Item)
			{
				if (AACIsland* Land = Island())
				{
					Land->SpawnLoot(GetActorLocation() + GetActorForwardVector() * 70.f, Guns[S], 1);
				}
			}
			Guns[S] = Item;
			MagAmmo[S] = ACWeapon(Item).Mag;
			Slot = S;
			ShotIndex = 0;
			RefreshGunMesh();
		}
		return;
	}
	switch (Item)
	{
	case EACItem::Ammo556: ReserveAmmo[AmmoSlot(EACAmmo::A556)] += Count; break;
	case EACItem::Ammo762: ReserveAmmo[AmmoSlot(EACAmmo::A762)] += Count; break;
	case EACItem::Ammo9: ReserveAmmo[AmmoSlot(EACAmmo::A9)] += Count; break;
	case EACItem::Ammo12: ReserveAmmo[AmmoSlot(EACAmmo::A12)] += Count; break;
	case EACItem::Ammo338: ReserveAmmo[AmmoSlot(EACAmmo::A338)] += Count; break;
	case EACItem::Rocket: ReserveAmmo[AmmoSlot(EACAmmo::Rocket)] += Count; break;
	case EACItem::Bandage: Bandages = FMath::Min(5, Bandages + Count); break;
	case EACItem::Medkit: Medkits = FMath::Min(3, Medkits + Count); break;
	case EACItem::Vest:
		if (ArmorMax < 50.f)
		{
			ArmorMax = 50.f;
			Armor = 50.f;
		}
		break;
	case EACItem::VestHeavy:
		ArmorMax = 100.f;
		Armor = 100.f;
		break;
	case EACItem::Helmet: bHelmet = true; break;
	case EACItem::RedDot:
	case EACItem::ACOG:
	case EACItem::Scope:
		if (bForce || ACItemTier(Item) >= ACItemTier(Optic))
		{
			Optic = Item;
		}
		break;
	case EACItem::Suppressor: bSuppressor = true; break;
	case EACItem::Grip: bGrip = true; break;
	case EACItem::Frag: Frags = FMath::Min(4, Frags + Count); break;
	case EACItem::Smoke: Smokes = FMath::Min(3, Smokes + Count); break;
	default: break;
	}
	RefreshGunMesh();
}

bool AACCharacter::ReceiveHit(float Amount, AACCharacter* Attacker, bool bHead, const FString& Weapon)
{
	if (bDead || Amount <= 0.f || (Attacker == this && Weapon != TEXT("Frag") && Weapon != TEXT("Hornet") && Weapon != TEXT("Artillery")))
	{
		return false;
	}
	if (Attacker && Attacker != this && !bBot && Attacker->Faction == Faction && Faction != EACFaction::Independent && Weapon != TEXT("Artillery") && Weapon != TEXT("Storm"))
	{
		return false;
	}
	if (Attacker && bBot && Attacker->bBot && Attacker->Faction == Faction && Weapon != TEXT("Artillery") && Weapon != TEXT("Storm") && Weapon != TEXT("Frag"))
	{
		return false;
	}
	LastAttacker = Attacker;
	LastHurtTime = GetWorld()->GetTimeSeconds();
	HurtDir = Attacker ? (Attacker->GetActorLocation() - GetActorLocation()).GetSafeNormal() : (Island() ? (GetActorLocation() - Island()->ZoneCenter).GetSafeNormal() : -GetActorForwardVector());
	HurtFlash = Weapon == TEXT("Storm") ? 0.45f : 1.f;
	if (Weapon != TEXT("Storm"))
	{
		bHealing = false;
	}
	const bool bQuietChip = Weapon == TEXT("Storm") && Amount < 8.f;
	if (Weapon != TEXT("Storm"))
	{
		if (bHead && bHelmet)
		{
			Amount *= 0.45f;
			bHelmet = false;
		}
		else if (!bHead && Armor > 0.f)
		{
			const float Soak = FMath::Min(Armor, Amount * 0.7f);
			Armor -= Soak;
			Amount -= Soak * 0.85f;
		}
		if (bHead)
		{
			float Mult = 1.75f;
			if (Attacker)
			{
				Mult = ACWeapon(Attacker->Guns[FMath::Clamp(Attacker->Slot, 0, 2)]).HeadMult;
			}
			Amount *= Mult;
		}
	}
	if (!bQuietChip)
	{
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Assets->PlayAt(TEXT("impact_flesh"), GetActorLocation(), 0.7f, bHead ? 1.3f : 1.f, 1800.f);
		}
	}
	if (Attacker && Attacker->IsLocallyControlled())
	{
		Attacker->HitMarker = 0.16f;
		Attacker->bHitHead = bHead;
		if (UACAssets* Assets = UACAssets::Get(Attacker))
		{
			Assets->Play2D(bHead ? TEXT("impact_concrete") : TEXT("ui"), bHead ? 0.25f : 0.15f, bHead ? 1.8f : 2.2f);
		}
	}
	Health -= Amount;
	if (Health > 0.f)
	{
		return false;
	}
	if (!bDowned && !bHead && Amount < 115.f && Weapon != TEXT("Storm"))
	{
		bDowned = true;
		Health = 100.f;
		Stance = EACStance::Downed;
		Crouch();
		if (AACGameState* GS = GetWorld()->GetGameState<AACGameState>())
		{
			if (IsLocallyControlled())
			{
				GS->Say(TEXT("You are down. Bandage, or it ends here."));
			}
		}
		return false;
	}
	Die(Attacker, Weapon, bHead);
	return true;
}

float AACCharacter::TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent, AController* EventInstigator, AActor* DamageCauser)
{
	AACCharacter* Attacker = EventInstigator ? Cast<AACCharacter>(EventInstigator->GetPawn()) : nullptr;
	ReceiveHit(DamageAmount, Attacker, false, TEXT(""));
	return DamageAmount;
}

void AACCharacter::Die(AACCharacter* Killer, const FString& Weapon, bool bHead)
{
	if (bDead)
	{
		return;
	}
	bDead = true;
	bDowned = false;
	Health = 0.f;
	Stance = EACStance::Dead;
	bAboard = false;
	if (Vehicle.IsValid())
	{
		LeaveVehicle();
	}
	GetCharacterMovement()->DisableMovement();
	GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	if (AACGameState* GS = GetWorld()->GetGameState<AACGameState>())
	{
		const FString Who = Killer ? Killer->SoldierName : (Weapon == TEXT("Storm") ? FString(TEXT("The storm")) : FString(TEXT("Ashen Coast")));
		GS->NoteKill(Who, SoldierName, Weapon.IsEmpty() ? TEXT("Unknown") : Weapon, bHead);
		if (Killer)
		{
			Killer->Kills++;
		}
		if (IsLocallyControlled())
		{
			GS->Say(TEXT("Signal lost."));
		}
	}
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(TEXT("impact_flesh"), GetActorLocation(), 0.5f, 0.6f, 2000.f);
	}
}

void AACCharacter::LandedHard(float Speed)
{
	if (Speed < 1500.f || bDead)
	{
		return;
	}
	const float Dmg = (Speed - 1500.f) * 0.045f;
	ReceiveHit(Dmg, nullptr, false, TEXT("Fall"));
	Shake(FMath::Clamp(Dmg / 30.f, 0.4f, 3.f));
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(TEXT("impact_dirt"), GetActorLocation(), 0.8f, 0.7f, 2000.f);
	}
}

void AACCharacter::OnMovementModeChanged(EMovementMode PrevMovementMode, uint8 PreviousCustomMode)
{
	Super::OnMovementModeChanged(PrevMovementMode, PreviousCustomMode);
	if (!GetCharacterMovement())
	{
		return;
	}
	if (GetCharacterMovement()->MovementMode == MOVE_Walking && (PrevMovementMode == MOVE_Flying || PrevMovementMode == MOVE_Falling))
	{
		if (Stance == EACStance::Freefall || Stance == EACStance::Parachute)
		{
			LandedHard(-FallVelZ);
			Stance = bDowned ? EACStance::Downed : EACStance::OnFoot;
			GetCharacterMovement()->GravityScale = 1.15f;
			if (Chute)
			{
				Chute->SetVisibility(false);
			}
		}
	}
}

bool AACCharacter::CanSee(const AACCharacter* Other) const
{
	if (!Other || Other == this || !Other->IsFighting())
	{
		return false;
	}
	if (AACIsland* Land = Island())
	{
		if (Land->SmokeBlocks(Eye(), Other->Eye()))
		{
			return false;
		}
	}
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(ACSee), false, this);
	if (GetWorld()->LineTraceSingleByChannel(Hit, Eye(), Other->Eye(), ECC_Visibility, Q))
	{
		return Hit.GetActor() == Other;
	}
	return true;
}

void AACCharacter::TryFocus()
{
	Focused = nullptr;
	Prompt.Reset();
	if (bDead || bAboard || Vehicle.IsValid())
	{
		if (Vehicle.IsValid())
		{
			Prompt = TEXT("F  Leave vehicle");
		}
		return;
	}
	AACIsland* Land = Island();
	if (!Land)
	{
		return;
	}
	const FVector EyeP = Eye();
	const FVector Dir = AimDir();
	float Best = 260.f;
	for (AACPickup* P : Land->Pickups)
	{
		if (!IsValid(P))
		{
			continue;
		}
		const float D = FVector::Dist(EyeP, P->GetActorLocation());
		const float Dot = FVector::DotProduct(Dir, (P->GetActorLocation() - EyeP).GetSafeNormal());
		const bool bClose = D < 130.f;
		const bool bLook = D < Best && Dot > 0.62f;
		if (bClose && !ACIsWeapon(P->Item))
		{
			Give(P->Item, P->Count, false);
			P->Destroy();
			continue;
		}
		if (bClose && ACIsWeapon(P->Item) && Guns[FMath::Clamp(ACWeaponSlot(P->Item), 0, 2)] == EACItem::None)
		{
			Give(P->Item, P->Count, false);
			P->Destroy();
			continue;
		}
		if (bLook)
		{
			Best = D;
			Focused = P;
		}
	}
	if (AACPickup* P = Focused.Get())
	{
		Prompt = FString::Printf(TEXT("F  %s"), ACItemName(P->Item));
	}
	else
	{
		for (AACVehicle* V : Land->Vehicles)
		{
			if (V && V->CanEnter() && FVector::Dist(GetActorLocation(), V->GetActorLocation()) < 320.f)
			{
				const float Dot = FVector::DotProduct(Dir, (V->GetActorLocation() - EyeP).GetSafeNormal());
				if (Dot > 0.35f)
				{
					Prompt = TEXT("F  Enter vehicle");
					break;
				}
			}
		}
		if (Prompt.IsEmpty())
		{
			for (TActorIterator<AACCharacter> It(GetWorld()); It; ++It)
			{
				if (It->bDowned && !It->bDead && *It != this && FVector::Dist(GetActorLocation(), It->GetActorLocation()) < 200.f)
				{
					Prompt = FString::Printf(TEXT("F  Revive %s"), *It->SoldierName);
					ReviveTarget = *It;
					return;
				}
			}
		}
	}
}

void AACCharacter::TakeFocused(bool bAutoOnly)
{
	(void)bAutoOnly;
	if (AACPickup* P = Focused.Get())
	{
		Give(P->Item, P->Count, true);
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Assets->Play2D(TEXT("ui"), 0.45f, 1.1f);
		}
		P->Destroy();
		Focused = nullptr;
		Prompt.Reset();
		return;
	}
	if (AACIsland* Land = Island())
	{
		for (AACVehicle* V : Land->Vehicles)
		{
			if (V && V->CanEnter() && FVector::Dist(GetActorLocation(), V->GetActorLocation()) < 340.f)
			{
				EnterVehicle(V);
				return;
			}
		}
	}
	if (AACCharacter* Mate = ReviveTarget.Get())
	{
		if (Mate->bDowned && FVector::Dist(GetActorLocation(), Mate->GetActorLocation()) < 220.f)
		{
			ReviveLeft = 4.2f;
		}
	}
}

void AACCharacter::StartReload()
{
	if (bReloading || bDead || bDowned || !ACIsGun(Guns[Slot]))
	{
		return;
	}
	const FACWeaponDef& W = Gun();
	if (MagAmmo[Slot] >= W.Mag || ReserveAmmo[AmmoIndex()] <= 0)
	{
		if (MagAmmo[Slot] <= 0)
		{
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				Assets->Play2D(TEXT("empty"), 0.6f, 1.f);
			}
		}
		return;
	}
	bReloading = true;
	ReloadLeft = MagAmmo[Slot] <= 0 ? W.ReloadEmpty : W.Reload;
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		const bool bBolt = Guns[Slot] == EACItem::Longline || Guns[Slot] == EACItem::Breach;
		Assets->PlayAt(bBolt ? TEXT("reload_bolt") : TEXT("reload"), GetActorLocation(), 0.7f, 1.f, 1200.f);
	}
}

void AACCharacter::FinishReload()
{
	bReloading = false;
	const FACWeaponDef& W = Gun();
	const int32 Need = W.Mag - MagAmmo[Slot];
	const int32 Have = ReserveAmmo[AmmoIndex()];
	const int32 MoveN = FMath::Min(Need, Have);
	MagAmmo[Slot] += MoveN;
	ReserveAmmo[AmmoIndex()] -= MoveN;
	ShotIndex = 0;
}

void AACCharacter::ThrowGrenade(bool bSmoke)
{
	if (bDead || bDowned || (bSmoke ? Smokes : Frags) <= 0)
	{
		return;
	}
	if (bSmoke)
	{
		--Smokes;
	}
	else
	{
		--Frags;
	}
	AACProjectile* Proj = GetWorld()->SpawnActor<AACProjectile>(Eye() + AimDir() * 40.f, AimDir().Rotation());
	if (Proj)
	{
		const FVector Vel = AimDir() * 1750.f + FVector(0, 0, 280.f) + GetVelocity() * 0.25f;
		Proj->Launch(Eye() + AimDir() * 30.f, Vel.GetSafeNormal(), Vel.Size(), bSmoke ? 0.f : 110.f, bSmoke ? 0.f : 640.f, 1.f, bSmoke ? EACItem::Smoke : EACItem::Frag, this, !bSmoke, bSmoke, 3.3f);
	}
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(TEXT("pin"), GetActorLocation(), 0.6f, 1.f, 800.f);
	}
}

void AACCharacter::UseHeal()
{
	if (bHealing || bDead)
	{
		return;
	}
	if (bDowned && Bandages > 0)
	{
		bHealing = true;
		HealLeft = 4.4f;
		return;
	}
	if (Health >= 100.f)
	{
		return;
	}
	if (Medkits > 0)
	{
		bHealing = true;
		HealLeft = 4.8f;
		return;
	}
	if (Bandages > 0)
	{
		bHealing = true;
		HealLeft = 3.1f;
	}
}

void AACCharacter::Footstep()
{
	if (!Island())
	{
		return;
	}
	const EACSurface S = Island()->SurfaceAt(GetActorLocation().X, GetActorLocation().Y);
	const TCHAR* Name = TEXT("foot_dirt");
	if (S == EACSurface::Grass) Name = TEXT("foot_grass");
	else if (S == EACSurface::Asphalt || S == EACSurface::Concrete || S == EACSurface::Rock) Name = TEXT("foot_concrete");
	else if (S == EACSurface::Shallow || S == EACSurface::Deep) Name = TEXT("foot_water");
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(Name, GetActorLocation(), bSprinting ? 0.7f : 0.4f, FMath::FRandRange(0.92f, 1.08f), bSprinting ? 2200.f : 1100.f);
	}
	if (AACIsland* Land = Island())
	{
		Land->ReportNoise(GetActorLocation(), bSprinting ? 1600.f : 700.f, this);
	}
}

void AACCharacter::Shoot()
{
	const FACWeaponDef& W = Gun();
	if (MagAmmo[Slot] <= 0)
	{
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			Assets->Play2D(TEXT("empty"), 0.55f, 1.f);
		}
		bFireHeld = false;
		return;
	}
	--MagAmmo[Slot];
	FireCD = 60.f / FMath::Max(40.f, W.RPM);
	const TArray<FVector2D>& Pattern = ACRecoil(W.Item);
	const FVector2D Kick = Pattern[ShotIndex % Pattern.Num()];
	++ShotIndex;
	float Grip = bGrip ? 0.78f : 1.f;
	RecoilPitch += Kick.X * Grip;
	RecoilYaw += Kick.Y * Grip;
	AddControllerPitchInput(Kick.X * 0.55f * Grip);
	AddControllerYawInput(Kick.Y * 0.55f * Grip);
	KickPitch += Kick.X * 1.6f * Grip;
	KickYaw += Kick.Y * 1.3f * Grip;
	SpreadHeat += W.SpreadPerShot * (bGrip ? 0.8f : 1.f);
	float Spread = bADS ? W.SpreadADS : W.SpreadHip;
	Spread += SpreadHeat;
	if (GetVelocity().Size2D() > 280.f)
	{
		Spread += W.MoveSpread * 0.45f;
	}
	if (bSprinting)
	{
		Spread += 2.2f;
	}
	if (Stance == EACStance::Freefall || Stance == EACStance::Parachute)
	{
		Spread += 3.5f;
	}
	if (bBreathHeld && bADS && Breath > 0.2f)
	{
		Spread *= 0.42f;
	}
	if (Optic == EACItem::RedDot && bADS)
	{
		Spread *= 0.85f;
	}
	const FVector Origin = Eye();
	const bool bQuiet = bSuppressor && W.Item != EACItem::Hornet && W.Item != EACItem::Breach;
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->PlayAt(GunSnd(W.Item, bQuiet), Origin, 1.f, FMath::FRandRange(0.97f, 1.03f), bQuiet ? W.LoudRange * 0.28f : W.LoudRange);
	}
	if (AACIsland* Land = Island())
	{
		Land->ReportNoise(Origin, bQuiet ? W.LoudRange * 0.22f : W.LoudRange, this);
	}
	Muzzle = 0.045f;
	if (W.ProjectileSpeed > 1.f)
	{
		AACProjectile* Proj = GetWorld()->SpawnActor<AACProjectile>(Origin + AimDir() * 60.f, AimDir().Rotation());
		if (Proj)
		{
			Proj->Launch(Origin + AimDir() * 50.f, AimDir(), W.ProjectileSpeed, W.Damage, W.Splash, W.Gravity, W.Item, this, false, false, 8.f);
		}
		return;
	}
	const int32 Pellets = FMath::Max(1, W.Pellets);
	for (int32 p = 0; p < Pellets; ++p)
	{
		FVector Dir = FMath::VRandCone(AimDir(), FMath::DegreesToRadians(Spread));
		Hitscan(Origin, Dir, 1.f);
	}
}

void AACCharacter::Hitscan(const FVector& Origin, const FVector& Dir, float DamageScale)
{
	const FACWeaponDef& W = Gun();
	FVector Start = Origin;
	float Scale = DamageScale;
	for (int32 Pass = 0; Pass < 2; ++Pass)
	{
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(ACShot), true, this);
		const FVector End = Start + Dir * 90000.f;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, Q))
		{
			if (Pass == 0 && (IsLocallyControlled() || FVector::Dist(Origin, Start) < 8000.f))
			{
				if (AACTracer* Tr = GetWorld()->SpawnActor<AACTracer>())
				{
					Tr->Fire(Origin, End, bSuppressor ? FLinearColor(0.6f, 0.7f, 0.5f) : FLinearColor(1.f, 0.82f, 0.45f));
				}
			}
			break;
		}
		if (Pass == 0 && !bSuppressor)
		{
			if (AACTracer* Tr = GetWorld()->SpawnActor<AACTracer>())
			{
				Tr->Fire(Origin + Dir * 40.f + FVector(0, 0, -6), Hit.ImpactPoint, FLinearColor(1.f, 0.78f, 0.4f));
			}
		}
		const float Dist = FVector::Dist(Origin, Hit.ImpactPoint);
		float Fall = 1.f;
		if (Dist > W.FalloffStart)
		{
			Fall = FMath::Lerp(1.f, W.MinDamageMult, FMath::Clamp((Dist - W.FalloffStart) / FMath::Max(1.f, W.FalloffEnd - W.FalloffStart), 0.f, 1.f));
		}
		const float Dmg = W.Damage * Fall * Scale;
		if (AACCharacter* Ch = Cast<AACCharacter>(Hit.GetActor()))
		{
			const bool bHead = Hit.ImpactPoint.Z > Ch->GetActorLocation().Z + 54.f;
			Ch->ReceiveHit(Dmg, this, bHead, W.Name);
		}
		else if (AACPiece* Piece = Cast<AACPiece>(Hit.GetActor()))
		{
			if (Piece->Hurt(Dmg))
			{
				if (AACIsland* Land = Island())
				{
					Land->NotifyBroken(Piece, Hit.ImpactPoint);
				}
			}
			const bool bThin = Piece->MaxHP <= 220.f || Piece->Slot.ToString().Contains(TEXT("Wood"));
			if (Pass == 0 && W.bPenetrates && bThin && Scale > 0.4f)
			{
				Start = Hit.ImpactPoint + Dir * 24.f;
				Scale *= 0.55f;
				continue;
			}
		}
		else if (AACVehicle* Veh = Cast<AACVehicle>(Hit.GetActor()))
		{
			Veh->HP -= Dmg * 0.45f;
		}
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			const TCHAR* Snd = TEXT("impact_dirt");
			if (Cast<AACCharacter>(Hit.GetActor()))
			{
				Snd = TEXT("impact_flesh");
			}
			else if (AACPiece* Piece = Cast<AACPiece>(Hit.GetActor()))
			{
				const FString SlotName = Piece->Slot.ToString();
				Snd = SlotName.Contains(TEXT("Wood")) ? TEXT("impact_wood") : (SlotName.Contains(TEXT("Metal")) ? TEXT("impact_metal") : TEXT("impact_concrete"));
			}
			else if (AACIsland* Land = Island())
			{
				const EACSurface Surf = Land->SurfaceAt(Hit.ImpactPoint.X, Hit.ImpactPoint.Y);
				if (Surf == EACSurface::Rock || Surf == EACSurface::Asphalt || Surf == EACSurface::Concrete)
				{
					Snd = TEXT("impact_concrete");
				}
				else if (Surf == EACSurface::Deep || Surf == EACSurface::Shallow)
				{
					Snd = TEXT("impact_water");
				}
			}
			Assets->PlayAt(Snd, Hit.ImpactPoint, 0.55f, FMath::FRandRange(0.9f, 1.15f), 2200.f);
		}
		for (TActorIterator<AACCharacter> It(GetWorld()); It; ++It)
		{
			if (!It->IsFighting() || *It == this)
			{
				continue;
			}
			const FVector To = It->GetActorLocation() - Start;
			const float Along = FVector::DotProduct(To, Dir);
			if (Along < 0.f || Along > Dist)
			{
				continue;
			}
			const float Side = FVector::Dist(Start + Dir * Along, It->GetActorLocation());
			if (Side < 180.f && *It != Hit.GetActor())
			{
				if (UACAssets* Assets = UACAssets::Get(this))
				{
					Assets->PlayAt(TEXT("whiz"), It->GetActorLocation(), It->IsLocallyControlled() ? 0.9f : 0.35f, FMath::FRandRange(0.9f, 1.2f), 900.f);
				}
				if (It->IsLocallyControlled())
				{
					It->HurtDir = -Dir;
					It->HurtFlash = FMath::Max(It->HurtFlash, 0.35f);
				}
			}
		}
		break;
	}
}

void AACCharacter::TickMove(float DT)
{
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (GS && (GS->Phase == EACPhase::Menu || GS->Phase == EACPhase::Generating) && !bBot)
	{
		SetActorLocation(FVector(-16000.f, -86000.f, 4800.f));
		GetCharacterMovement()->SetMovementMode(MOVE_Flying);
		GetCharacterMovement()->Velocity = FVector::ZeroVector;
		if (Controller)
		{
			Controller->SetControlRotation(FRotator(-14.f, 38.f, 0.f));
		}
		return;
	}
	if (bDead)
	{
		if (Body)
		{
			Body->SetLocomotion(0.f, false, false, 0.f, 0.f, DT, true);
		}
		return;
	}
	if (Vehicle.IsValid())
	{
		if (!IsValid(Vehicle.Get()) || Vehicle->HP <= 0.f)
		{
			const float Kick = 70.f;
			LeaveVehicle();
			ReceiveHit(Kick, nullptr, false, TEXT("Wreck"));
		}
		else
		{
			Vehicle->Drive(MoveAxis.Y, MoveAxis.X, bJumpQueued, DT, GetControlRotation());
			bJumpQueued = false;
		}
		return;
	}
	if (bAboard)
	{
		TickPlane(DT);
		return;
	}
	if (Stance == EACStance::Freefall || Stance == EACStance::Parachute)
	{
		TickFall(DT);
		return;
	}
	if (AACIsland* Land = Island())
	{
		const float Feet = GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
		const float Water = Land->WaterAt(GetActorLocation().X, GetActorLocation().Y);
		const bool bDeep = Land->IsDeepWater(GetActorLocation().X, GetActorLocation().Y);
		if (bDeep && Feet < Water + 30.f && Stance != EACStance::Swim)
		{
			Stance = EACStance::Swim;
			GetCharacterMovement()->SetMovementMode(MOVE_Flying);
			GetCharacterMovement()->GravityScale = 0.f;
		}
		else if (Stance == EACStance::Swim && (!bDeep || Feet > Water + 40.f))
		{
			Stance = bDowned ? EACStance::Downed : EACStance::OnFoot;
			GetCharacterMovement()->SetMovementMode(MOVE_Walking);
			GetCharacterMovement()->GravityScale = 1.15f;
		}
	}
	if (Stance == EACStance::Swim)
	{
		TickSwim(DT);
		return;
	}
	bSprinting = bSprintHeld && !bADSHeld && !bReloading && !bHealing && !bDowned && MoveAxis.Y > 0.2f && !bSliding;
	bADS = bADSHeld && !bSprinting && !bDowned && !bReloading && SwitchLeft <= 0.f;
	if (bBreathHeld && bADS)
	{
		Breath = FMath::Max(0.f, Breath - DT);
		if (Breath <= 0.f)
		{
			BreathRecover = 1.2f;
		}
	}
	else
	{
		Breath = FMath::Min(4.f, Breath + DT * 0.55f);
		BreathRecover = FMath::Max(0.f, BreathRecover - DT);
	}
	float Speed = 500.f;
	if (bDowned)
	{
		Speed = 95.f;
	}
	else if (bSliding)
	{
		Speed = 760.f;
	}
	else if (bSprinting)
	{
		Speed = 690.f;
	}
	else if (bADS)
	{
		Speed = 325.f;
	}
	else if (bIsCrouched)
	{
		Speed = 245.f;
	}
	GetCharacterMovement()->MaxWalkSpeed = Speed;
	const bool bWasCrouch = bCrouchHeld;
	if (!bCrouchWas && bCrouchHeld && GetVelocity().Size2D() > 540.f && !bDowned)
	{
		bSliding = true;
		SlideLeft = 0.72f;
		GetCharacterMovement()->Velocity *= 1.22f;
		Crouch();
	}
	bCrouchWas = bWasCrouch;
	if (bSliding)
	{
		SlideLeft -= DT;
		GetCharacterMovement()->Velocity *= (1.f - DT * 0.7f);
		if (SlideLeft <= 0.f)
		{
			bSliding = false;
		}
	}
	if ((bCrouchHeld || bDowned || bSliding) && !bIsCrouched)
	{
		Crouch();
	}
	else if (!bCrouchHeld && !bDowned && !bSliding && bIsCrouched)
	{
		UnCrouch();
	}
	const FRotator Yaw(0.f, GetControlRotation().Yaw, 0.f);
	const FVector Fwd = FRotationMatrix(Yaw).GetUnitAxis(EAxis::X);
	const FVector Right = FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y);
	AddMovementInput(Fwd, MoveAxis.Y);
	AddMovementInput(Right, MoveAxis.X);
	if (bJumpQueued)
	{
		bJumpQueued = false;
		FHitResult Waist;
		FHitResult Clear;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(Vault), false, this);
		const FVector S = GetActorLocation();
		const FVector F = GetActorForwardVector();
		const bool bBlocked = GetWorld()->LineTraceSingleByChannel(Waist, S - FVector(0, 0, 20), S - FVector(0, 0, 20) + F * 88.f, ECC_Visibility, Q);
		const bool bOpen = !GetWorld()->LineTraceSingleByChannel(Clear, S + FVector(0, 0, 78), S + FVector(0, 0, 78) + F * 88.f, ECC_Visibility, Q);
		if (bBlocked && bOpen && GetCharacterMovement()->IsMovingOnGround())
		{
			LaunchCharacter(F * 460.f + FVector(0, 0, 430.f), true, true);
		}
		else if (!bDowned)
		{
			Jump();
		}
	}
	if (GetCharacterMovement()->IsMovingOnGround())
	{
		FootDist += GetVelocity().Size2D() * DT;
		if (FootDist > (bSprinting ? 240.f : 175.f))
		{
			FootDist = 0.f;
			Footstep();
		}
		FallVelZ = 0.f;
	}
	else
	{
		FallVelZ = GetVelocity().Z;
	}
}

void AACCharacter::TickPlane(float DT)
{
	AACPlane* P = Plane.Get();
	if (!P)
	{
		BeginFreefall();
		return;
	}
	if (!bBot)
	{
		const FVector World = GetActorForwardVector() * MoveAxis.Y + GetActorRightVector() * MoveAxis.X;
		const FVector Local = P->GetActorTransform().InverseTransformVector(World) * 280.f * DT;
		PlaneRel.X += Local.X;
		PlaneRel.Y += Local.Y;
		PlaneRel.X = FMath::Clamp(PlaneRel.X, -380.f, 340.f);
		PlaneRel.Y = FMath::Clamp(PlaneRel.Y, -100.f, 100.f);
		PlaneRel.Z = 96.f;
	}
	SetActorLocation(P->GetActorTransform().TransformPosition(PlaneRel));
	GetCharacterMovement()->Velocity = FVector::ZeroVector;
	if (bJumpQueued || PlaneRel.X < -360.f || !P->bAirborne)
	{
		if (bJumpQueued || PlaneRel.X < -360.f || GetWorld()->GetTimeSeconds() > 2.f)
		{
			if (!P->bAirborne && !bJumpQueued && PlaneRel.X >= -360.f && bBot)
			{
				BeginFreefall();
			}
			else if (bJumpQueued || PlaneRel.X < -360.f || (!P->bAirborne && !bBot))
			{
				bJumpQueued = false;
				BeginFreefall();
			}
		}
	}
	bJumpQueued = false;
}

void AACCharacter::TickFall(float DT)
{
	AACIsland* Land = Island();
	const float Ground = Land ? Land->GroundZ(GetActorLocation().X, GetActorLocation().Y) : 0.f;
	const float Water = Land ? Land->WaterAt(GetActorLocation().X, GetActorLocation().Y) : 0.f;
	const bool bDeep = Land ? Land->IsDeepWater(GetActorLocation().X, GetActorLocation().Y) : false;
	const float Floor = bDeep ? Water : Ground;
	const float Alt = GetActorLocation().Z - 92.f - Floor;
	FVector Fwd = GetControlRotation().Vector();
	const float Dive = FMath::Clamp(-Fwd.Z, 0.f, 1.f);
	FVector Flat(Fwd.X, Fwd.Y, 0.f);
	if (!Flat.Normalize())
	{
		Flat = GetActorForwardVector();
	}
	FVector V = GetCharacterMovement()->Velocity;
	if (Stance == EACStance::Parachute)
	{
		const FVector Wish = Flat * (680.f + MoveAxis.Y * 420.f) + GetActorRightVector() * MoveAxis.X * 220.f;
		V.X = FMath::FInterpTo(V.X, Wish.X, DT, 1.5f);
		V.Y = FMath::FInterpTo(V.Y, Wish.Y, DT, 1.5f);
		V.Z = FMath::FInterpTo(V.Z, -700.f, DT, 2.4f);
		AddControllerYawInput(MoveAxis.X * DT * 35.f);
	}
	else
	{
		const FVector Wish = Flat * (800.f + Dive * 3400.f) + GetActorRightVector() * MoveAxis.X * 700.f;
		V.X = FMath::FInterpTo(V.X, Wish.X, DT, 1.35f);
		V.Y = FMath::FInterpTo(V.Y, Wish.Y, DT, 1.35f);
		V.Z -= 2500.f * DT;
		V.Z = FMath::Max(V.Z, -5600.f - Dive * 1400.f);
		if ((bJumpQueued || Alt < 11500.f) && Alt > 600.f && V.Z < -100.f)
		{
			bJumpQueued = false;
			GetCharacterMovement()->Velocity = V;
			OpenChute();
			return;
		}
	}
	bJumpQueued = false;
	if (bCutQueued && Stance == EACStance::Parachute)
	{
		bCutQueued = false;
		CutChute();
	}
	FallVelZ = V.Z;
	GetCharacterMovement()->Velocity = V;
	if (Alt < 80.f)
	{
		FVector L = GetActorLocation();
		L.Z = Floor + 94.f;
		SetActorLocation(L);
		if (bDeep)
		{
			Stance = EACStance::Swim;
			if (Chute)
			{
				Chute->SetVisibility(false);
			}
			GetCharacterMovement()->Velocity.Z = -200.f;
		}
		else
		{
			GetCharacterMovement()->SetMovementMode(MOVE_Walking);
		}
	}
}

void AACCharacter::TickSwim(float DT)
{
	AACIsland* Land = Island();
	if (!Land)
	{
		return;
	}
	const float Water = Land->WaterAt(GetActorLocation().X, GetActorLocation().Y);
	const float TargetZ = Water - (bCrouchHeld ? 180.f : 8.f);
	const FRotator Yaw(0.f, GetControlRotation().Yaw, 0.f);
	const FVector Fwd = FRotationMatrix(Yaw).GetUnitAxis(EAxis::X);
	const FVector Right = FRotationMatrix(Yaw).GetUnitAxis(EAxis::Y);
	FVector Wish = (Fwd * MoveAxis.Y + Right * MoveAxis.X) * 270.f;
	FVector V = GetCharacterMovement()->Velocity;
	V.X = FMath::FInterpTo(V.X, Wish.X, DT, 2.f);
	V.Y = FMath::FInterpTo(V.Y, Wish.Y, DT, 2.f);
	V.Z = FMath::FInterpTo(V.Z, (TargetZ - GetActorLocation().Z) * 2.2f, DT, 3.f);
	GetCharacterMovement()->Velocity = V;
	FallVelZ = 0.f;
}

void AACCharacter::TickGun(float DT)
{
	FireCD = FMath::Max(0.f, FireCD - DT);
	SwitchLeft = FMath::Max(0.f, SwitchLeft - DT);
	const float PitchBack = RecoilPitch * FMath::Min(1.f, DT * 7.5f);
	const float YawBack = RecoilYaw * FMath::Min(1.f, DT * 3.2f);
	RecoilPitch -= PitchBack;
	RecoilYaw -= YawBack;
	AddControllerPitchInput(-PitchBack);
	AddControllerYawInput(-YawBack);
	if (!bFireHeld && FireCD <= 0.f)
	{
		SpreadHeat = FMath::FInterpTo(SpreadHeat, 0.f, DT, 7.f);
		if (SpreadHeat < 0.05f)
		{
			ShotIndex = 0;
		}
	}
	if (bReloadQueued)
	{
		bReloadQueued = false;
		StartReload();
	}
	if (bReloading)
	{
		ReloadLeft -= DT;
		if (ReloadLeft <= 0.f)
		{
			FinishReload();
		}
	}
	if (bGrenadeQueued)
	{
		bGrenadeQueued = false;
		ThrowGrenade(false);
	}
	if (bHealQueued)
	{
		bHealQueued = false;
		UseHeal();
	}
	if (bHealing)
	{
		HealLeft -= DT;
		if (bFireHeld)
		{
			bHealing = false;
		}
		else if (HealLeft <= 0.f)
		{
			bHealing = false;
			if (bDowned && Bandages > 0)
			{
				--Bandages;
				bDowned = false;
				Health = 35.f;
				Stance = EACStance::OnFoot;
				UnCrouch();
			}
			else if (Medkits > 0 && Health < 100.f)
			{
				--Medkits;
				Health = 100.f;
			}
			else if (Bandages > 0)
			{
				--Bandages;
				Health = FMath::Min(100.f, Health + 40.f);
			}
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				Assets->PlayAt(TEXT("ui"), GetActorLocation(), 0.4f, 0.8f, 600.f);
			}
		}
	}
	if (ReviveLeft > 0.f)
	{
		ReviveLeft -= DT;
		AACCharacter* Mate = ReviveTarget.Get();
		if (!Mate || !Mate->bDowned || FVector::Dist(GetActorLocation(), Mate->GetActorLocation()) > 240.f || bFireHeld)
		{
			ReviveLeft = 0.f;
		}
		else if (ReviveLeft <= 0.f)
		{
			Mate->bDowned = false;
			Mate->Health = 40.f;
			Mate->Stance = EACStance::OnFoot;
			Mate->UnCrouch();
		}
	}
	if (bDowned)
	{
		Health -= DT * 4.2f;
		if (Health <= 0.f)
		{
			Die(LastAttacker.Get(), TEXT("Bleed"), false);
		}
		return;
	}
	if (bDead || bAboard || SwitchLeft > 0.f || !ACIsGun(Guns[Slot]) || Stance == EACStance::Vehicle)
	{
		return;
	}
	const bool bPull = bBot ? bFireHeld : (WantAuto() ? bFireHeld : (bFireHeld && !bFireWas));
	if (bPull && !bReloading && !bHealing && FireCD <= 0.f && Stance != EACStance::Parachute)
	{
		Shoot();
	}
}

void AACCharacter::TickView(float DT)
{
	if (!Camera)
	{
		return;
	}
	const FACWeaponDef& W = Gun();
	const float ADSTarget = bADS ? 1.f : 0.f;
	ADSBlend = FMath::FInterpTo(ADSBlend, ADSTarget, DT, bADS ? (1.f / FMath::Max(0.05f, W.ADSTime)) : 8.f);
	float TargetFOV = FMath::Lerp(95.f, W.ADSFOV, ADSBlend);
	if (bADS && Optic == EACItem::ACOG)
	{
		TargetFOV = FMath::Min(TargetFOV, 40.f);
	}
	if (bADS && (Optic == EACItem::Scope || Guns[Slot] == EACItem::Longline))
	{
		TargetFOV = Guns[Slot] == EACItem::Longline ? 16.f : 22.f;
	}
	Camera->SetFieldOfView(FMath::FInterpTo(Camera->FieldOfView, TargetFOV + (Muzzle > 0.f ? 1.8f : 0.f), DT, 14.f));
	Lean = FMath::FInterpTo(Lean, (bSprinting || bDowned) ? 0.f : LeanWant, DT, 10.f);
	if (Controller && IsLocallyControlled())
	{
		FRotator R = GetControlRotation();
		R.Roll = Lean * 11.f;
		Controller->SetControlRotation(R);
	}
	Camera->SetRelativeLocation(FVector(0.f, Lean * 28.f, bIsCrouched ? 42.f : 68.f));
	const FVector Look = GetControlRotation().Vector();
	const FVector Delta = Look - LookPrev;
	LookPrev = Look;
	SwayX = FMath::FInterpTo(SwayX, -Delta.Y * 40.f, DT, 8.f);
	SwayY = FMath::FInterpTo(SwayY, Delta.Z * 30.f + Delta.X * 20.f, DT, 8.f);
	KickPitch = FMath::FInterpTo(KickPitch, 0.f, DT, 9.f);
	KickYaw = FMath::FInterpTo(KickYaw, 0.f, DT, 8.f);
	const float Speed = GetVelocity().Size2D();
	if (Speed > 40.f && GetCharacterMovement()->IsMovingOnGround())
	{
		Bob += DT * (bSprinting ? 11.f : 8.f);
	}
	const float Amp = bADS ? 0.35f : FMath::Clamp(Speed / 600.f, 0.f, 1.f);
	const FVector Hip = W.HipOffset;
	const FVector ADS = W.ADSOffset;
	FVector Off = FMath::Lerp(Hip, ADS, ADSBlend);
	Off.X += 26.f;
	Off.Y += 8.f;
	Off.Z -= 2.f;
	Off.Y += FMath::Cos(Bob) * 1.6f * Amp + SwayY;
	Off.Z += FMath::Sin(Bob * 2.f) * 1.1f * Amp + SwayX;
	Off.Z -= KickPitch * 0.35f;
	const FRotator GunRot(-KickPitch * 0.85f, KickYaw * 0.5f, Lean * -4.f);
	// Meshes point down +X. Yaw them toward the sight so the side of the weapon is what you see.
	const FRotator Present = FMath::Lerp(FRotator(4.f, -18.f, 4.f), FRotator(0.f, -2.f, 0.f), ADSBlend);
	if (ViewRig)
	{
		ViewRig->SetRelativeLocation(Off);
		ViewRig->SetRelativeRotation(GunRot + Present);
	}
	if (Lamp)
	{
		Lamp->SetVisibility(bLampOn && !bDead);
	}
	Muzzle = FMath::Max(0.f, Muzzle - DT);
	if (WorldGun && Guns[Slot] != EACItem::None)
	{
		FVector Hand = GetActorLocation() + GetActorForwardVector() * 28.f + GetActorRightVector() * 10.f + FVector(0, 0, bIsCrouched ? 20.f : 48.f);
		if (Body && Body->HasMesh())
		{
			Hand = Body->BoneWorld(TEXT("hand_r")).GetLocation();
		}
		WorldGun->SetWorldLocation(Hand);
		FRotator Aim = GetActorRotation();
		Aim.Pitch = GetControlRotation().Pitch;
		WorldGun->SetWorldRotation(Aim);
		WorldGun->SetVisibility(!bAboard && !bDead && !IsLocallyControlled());
	}
	if (Body)
	{
		const float AimYaw = FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw, GetControlRotation().Yaw);
		Body->SetLocomotion(GetVelocity().Size2D(), bIsCrouched || bDowned, Stance == EACStance::Freefall || Stance == EACStance::Parachute || Stance == EACStance::Swim, AimYaw, GetControlRotation().Pitch, DT, bDead);
	}
	SpreadNow = (bADS ? Gun().SpreadADS : Gun().SpreadHip) + SpreadHeat;
}

void AACCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (GS && GS->bPaused && !bBot)
	{
		return;
	}
	if (GS && GS->bPaused && bBot)
	{
		return;
	}
	HurtFlash = FMath::Max(0.f, HurtFlash - DeltaSeconds * 1.4f);
	HitMarker = FMath::Max(0.f, HitMarker - DeltaSeconds);
	bCutQueued = bCutQueued && (Stance == EACStance::Parachute || Stance == EACStance::Freefall);
	if (bCutQueued && Stance == EACStance::Parachute)
	{
		CutChute();
		bCutQueued = false;
	}
	TickMove(DeltaSeconds);
	if (!(GS && (GS->Phase == EACPhase::Menu || GS->Phase == EACPhase::Generating) && !bBot))
	{
		TryFocus();
		if (bInteractQueued)
		{
			bInteractQueued = false;
			if (Vehicle.IsValid())
			{
				LeaveVehicle();
			}
			else
			{
				TakeFocused(false);
			}
		}
		TickGun(DeltaSeconds);
	}
	else
	{
		bJumpQueued = false;
		bInteractQueued = false;
	}
	bFireWas = bFireHeld;
	TickView(DeltaSeconds);
	if (GS && GS->Phase == EACPhase::Combat && Island() && IsFighting())
	{
		const float D = FVector::Dist2D(GetActorLocation(), Island()->ZoneCenter);
		if (D > Island()->ZoneRadius)
		{
			const float DPS = 1.2f + GS->ZoneStep * 2.4f;
			ReceiveHit(DPS * DeltaSeconds, nullptr, false, TEXT("Storm"));
		}
	}
}
