#include "ACBot.h"

#include "ACChar.h"
#include "ACGame.h"
#include "ACVehicle.h"
#include "ACWorld.h"
#include "EngineUtils.h"

AACBotController::AACBotController()
{
	PrimaryActorTick.bCanEverTick = true;
}

void AACBotController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	Me = Cast<AACCharacter>(InPawn);
}

AACIsland* AACBotController::Island() const
{
	return ACFindIsland(this);
}

AACCharacter* AACBotController::VisibleEnemy() const
{
	AACCharacter* Self = Me.Get();
	AACIsland* Land = Island();
	if (!Self || !Land)
	{
		return nullptr;
	}
	AACCharacter* Best = nullptr;
	float BestD = 14000.f;
	for (TActorIterator<AACCharacter> It(GetWorld()); It; ++It)
	{
		AACCharacter* Other = *It;
		if (!Other->IsFighting() || Other == Self)
		{
			continue;
		}
		if (Other->Faction == Self->Faction && Self->Faction != EACFaction::Independent)
		{
			continue;
		}
		const float D = FVector::Dist(Self->GetActorLocation(), Other->GetActorLocation());
		if (D < BestD && Self->CanSee(Other))
		{
			BestD = D;
			Best = Other;
		}
	}
	return Best;
}

AACPickup* AACBotController::UsefulLoot() const
{
	AACCharacter* Self = Me.Get();
	AACIsland* Land = Island();
	if (!Self || !Land)
	{
		return nullptr;
	}
	AACPickup* Best = nullptr;
	float BestD = 7000.f;
	for (AACPickup* P : Land->Pickups)
	{
		if (!IsValid(P))
		{
			continue;
		}
		const bool bWant = ACIsWeapon(P->Item) || P->Item == EACItem::Vest || P->Item == EACItem::VestHeavy || P->Item == EACItem::Medkit || P->Item == EACItem::Helmet || P->Item == EACItem::Bandage;
		if (!bWant)
		{
			continue;
		}
		const float D = FVector::Dist(Self->GetActorLocation(), P->GetActorLocation());
		if (D < BestD)
		{
			BestD = D;
			Best = P;
		}
	}
	return Best;
}

AACVehicle* AACBotController::NearbyRide() const
{
	AACCharacter* Self = Me.Get();
	AACIsland* Land = Island();
	if (!Self || !Land)
	{
		return nullptr;
	}
	for (AACVehicle* V : Land->Vehicles)
	{
		if (V && V->CanEnter() && FVector::Dist(Self->GetActorLocation(), V->GetActorLocation()) < 4500.f && V->Kind != EACVehicle::Heli)
		{
			return V;
		}
	}
	return nullptr;
}

AACCharacter* AACBotController::DownedSquadmate() const
{
	AACCharacter* Self = Me.Get();
	if (!Self)
	{
		return nullptr;
	}
	for (TActorIterator<AACCharacter> It(GetWorld()); It; ++It)
	{
		if (It->bDowned && !It->bDead && It->Squad == Self->Squad && It->Squad >= 0 && FVector::Dist(Self->GetActorLocation(), It->GetActorLocation()) < 4000.f)
		{
			return *It;
		}
	}
	return nullptr;
}

void AACBotController::Repath(const FVector& To)
{
	Path.Reset();
	PathI = 0;
	Goal = To;
	if (AACCharacter* Self = Me.Get())
	{
		if (AACIsland* Land = Island())
		{
			Land->FindPath(Self->GetActorLocation(), To, Path);
		}
	}
}

void AACBotController::Perceive()
{
	AACCharacter* Self = Me.Get();
	if (!Self)
	{
		return;
	}
	if (AACCharacter* Seen = VisibleEnemy())
	{
		Enemy = Seen;
		LastSeen = Seen->GetActorLocation();
		SeenTime = GetWorld()->GetTimeSeconds();
	}
	else if (GetWorld()->GetTimeSeconds() - SeenTime > 6.f)
	{
		Enemy = nullptr;
	}
}

void AACBotController::Decide(float DT)
{
	(void)DT;
	AACCharacter* Self = Me.Get();
	AACIsland* Land = Island();
	if (!Self || !Land || Self->bDead)
	{
		return;
	}
	if (Self->IsAboard())
	{
		State = EState::Plane;
		AACPlane* Plane = Land->GetPlane();
		if (Plane && bJumped == false)
		{
			const FVector PlaneLoc = Plane->GetActorLocation();
			const FVector ToDrop = DropTarget - PlaneLoc;
			const float Ahead = FVector::DotProduct(ToDrop, Plane->GetActorForwardVector());
			const float Side = FVector::Dist2D(DropTarget, PlaneLoc);
			if ((Ahead < 3500.f && Side < 22000.f) || !Plane->bAirborne)
			{
				bJumped = true;
				Self->BeginFreefall();
				State = EState::Fall;
			}
		}
		return;
	}
	if (Self->Stance == EACStance::Freefall || Self->Stance == EACStance::Parachute)
	{
		State = EState::Fall;
		const float Ground = Land->GroundZ(Self->GetActorLocation().X, Self->GetActorLocation().Y);
		const float Alt = Self->GetActorLocation().Z - Ground;
		if (Self->Stance == EACStance::Freefall && Alt < 13000.f)
		{
			Self->OpenChute();
		}
		FVector Flat = (DropTarget - Self->GetActorLocation());
		Flat.Z = 0.f;
		if (Flat.Normalize())
		{
			const FRotator Face = Flat.Rotation();
			SetControlRotation(FRotator(Self->Stance == EACStance::Freefall ? -20.f : -8.f, Face.Yaw, 0.f));
			Self->SetMove(FVector2D(0.f, 1.f));
		}
		return;
	}
	if (Self->bDowned)
	{
		Self->SetMove(FVector2D(FMath::Sin(GetWorld()->GetTimeSeconds()), 0.4f));
		Self->PressHeal();
		return;
	}
	if (Self->Vehicle.IsValid())
	{
		State = EState::Drive;
		if (Path.Num() == 0 || FVector::Dist2D(Goal, Land->ZoneCenter) > 3000.f)
		{
			FVector Inside = Land->ZoneCenter + FMath::VRand() * FMath::Max(500.f, Land->ZoneRadius * 0.4f);
			Inside.Z = Land->GroundZ(Inside.X, Inside.Y);
			Repath(Inside);
		}
		return;
	}
	const bool bSeen = Enemy.IsValid() && Enemy->IsFighting() && GetWorld()->GetTimeSeconds() - SeenTime < 2.5f;
	if (Self->Health < 45.f && (Self->Bandages > 0 || Self->Medkits > 0) && !bSeen)
	{
		State = EState::Heal;
		Self->SetMove(FVector2D::ZeroVector);
		Self->PressHeal();
		Self->SetCrouchHeld(true);
		return;
	}
	if (!bSeen)
	{
		if (AACCharacter* Mate = DownedSquadmate())
		{
			State = EState::Revive;
			Buddy = Mate;
			if (FVector::Dist(Self->GetActorLocation(), Mate->GetActorLocation()) > 180.f)
			{
				Repath(Mate->GetActorLocation());
			}
			else
			{
				Self->SetMove(FVector2D::ZeroVector);
				Self->PressInteract();
			}
			return;
		}
	}
	if (bSeen)
	{
		State = EState::Fight;
		return;
	}
	if (AACPickup* L = UsefulLoot())
	{
		if (FVector::Dist(Self->GetActorLocation(), L->GetActorLocation()) < 9000.f)
		{
			State = EState::Loot;
			Loot = L;
			Repath(L->GetActorLocation());
			return;
		}
	}
	if (FVector::Dist2D(Self->GetActorLocation(), Land->ZoneCenter) > Land->ZoneRadius * 0.82f)
	{
		if (AACVehicle* Found = NearbyRide())
		{
			if (FVector::Dist(Self->GetActorLocation(), Found->GetActorLocation()) < 500.f)
			{
				Self->EnterVehicle(Found);
				return;
			}
			State = EState::Drive;
			Repath(Found->GetActorLocation());
			return;
		}
	}
	State = EState::Rotate;
	if (Path.Num() == 0 || PathI >= Path.Num())
	{
		FVector Spot = Land->ZoneCenter;
		if (Land->Sites().Num())
		{
			Spot = Land->Sites()[FMath::RandRange(0, Land->Sites().Num() - 1)].Location;
		}
		Spot += FVector(FMath::FRandRange(-2000.f, 2000.f), FMath::FRandRange(-2000.f, 2000.f), 0.f);
		if (FVector::Dist2D(Spot, Land->ZoneCenter) > Land->ZoneRadius * 0.75f)
		{
			Spot = Land->ZoneCenter + (Spot - Land->ZoneCenter).GetSafeNormal2D() * Land->ZoneRadius * 0.45f;
		}
		Spot.Z = Land->GroundZ(Spot.X, Spot.Y);
		Repath(Spot);
	}
	if (Land->Noises.Num() && FMath::FRand() < 0.35f && !Enemy.IsValid())
	{
		const auto& N = Land->Noises.Last();
		if (GetWorld()->GetTimeSeconds() - N.Time < 4.f && N.Source.Get() != Self && FVector::Dist(N.Loc, Self->GetActorLocation()) < N.Radius)
		{
			Repath(N.Loc);
			State = EState::Rotate;
		}
	}
}

void AACBotController::Follow(float DT)
{
	AACCharacter* Self = Me.Get();
	if (!Self || Self->bDead || Self->IsAboard() || Self->Stance == EACStance::Freefall || Self->Stance == EACStance::Parachute)
	{
		return;
	}
	if (Self->Vehicle.IsValid())
	{
		FVector Target = Goal;
		if (Path.IsValidIndex(PathI))
		{
			Target = Path[PathI];
			if (FVector::Dist2D(Self->GetActorLocation(), Target) < 900.f)
			{
				++PathI;
			}
		}
		const FVector To = Target - Self->Vehicle->GetActorLocation();
		const float YawErr = FMath::FindDeltaAngleDegrees(Self->Vehicle->GetActorRotation().Yaw, To.GetSafeNormal2D().Rotation().Yaw);
		const float Steer = FMath::Clamp(YawErr / 40.f, -1.f, 1.f);
		const float Throttle = FMath::Abs(YawErr) > 80.f ? 0.35f : 1.f;
		Self->SetMove(FVector2D(Steer, Throttle));
		return;
	}
	if (State == EState::Heal)
	{
		Self->SetMove(FVector2D::ZeroVector);
		return;
	}
	if (State == EState::Fight && Enemy.IsValid())
	{
		const FVector To = Enemy->GetActorLocation() - Self->GetActorLocation();
		const float Dist = To.Size2D();
		const float Strafe = FMath::Sin(GetWorld()->GetTimeSeconds() * (0.7f + Skill)) ;
		Self->SetMove(FVector2D(Strafe, Dist > 2500.f ? 0.8f : (Dist < 900.f ? -0.4f : 0.f)));
		Self->SetSprint(Dist > 4000.f);
		Self->SetCrouchHeld(Dist < 3500.f && Dist > 800.f && GetWorld()->GetTimeSeconds() - Self->LastHurtTime < 2.f);
		Stuck = 0.f;
		return;
	}
	if (!Path.IsValidIndex(PathI))
	{
		Self->SetMove(FVector2D::ZeroVector);
		if (State == EState::Loot && Loot.IsValid() && FVector::Dist(Self->GetActorLocation(), Loot->GetActorLocation()) < 220.f)
		{
			Self->Give(Loot->Item, Loot->Count, true);
			Loot->Destroy();
			Loot = nullptr;
			Path.Reset();
		}
		return;
	}
	const FVector To = Path[PathI] - Self->GetActorLocation();
	if (To.Size2D() < 280.f)
	{
		++PathI;
		return;
	}
	const FRotator Face = To.GetSafeNormal2D().Rotation();
	if (State != EState::Fight)
	{
		SetControlRotation(FRotator(0.f, Face.Yaw, 0.f));
	}
	Self->SetMove(FVector2D(0.f, 1.f));
	Self->SetSprint(To.Size2D() > 1500.f && State != EState::Revive);
	const float Moved = FVector::Dist2D(Self->GetActorLocation(), Self->GetActorLocation() - Self->GetVelocity() * DT);
	(void)Moved;
	if (Self->GetVelocity().Size2D() < 40.f)
	{
		Stuck += DT;
		if (Stuck > 1.6f)
		{
			Stuck = 0.f;
			Self->PressJump();
			if (Stuck > 3.f || true)
			{
				Repath(Goal);
			}
		}
	}
	else
	{
		Stuck = 0.f;
	}
}

void AACBotController::AimAndShoot(float DT)
{
	AACCharacter* Self = Me.Get();
	if (!Self || !Self->IsFighting())
	{
		if (Self)
		{
			Self->SetTrigger(false);
		}
		return;
	}
	Burst -= DT;
	AACCharacter* Target = Enemy.Get();
	if (!Target || !Target->IsFighting())
	{
		Self->SetTrigger(false);
		Self->SetAim(false);
		return;
	}
	const float Dist = FVector::Dist(Self->Eye(), Target->GetActorLocation());
	FVector Aim = Target->GetActorLocation() + FVector(0, 0, 40.f) + Target->GetVelocity() * FMath::Clamp(Dist / 30000.f, 0.f, 0.6f);
	const float Err = (1.3f / Skill) * (1.f + Dist / 9000.f);
	Aim += FVector(FMath::FRandRange(-Err, Err), FMath::FRandRange(-Err, Err), FMath::FRandRange(-Err * 0.4f, Err * 0.4f)) * 8.f;
	const FRotator Want = (Aim - Self->Eye()).Rotation();
	const FRotator Now = GetControlRotation();
	const FRotator Next(FMath::FixedTurn(Now.Pitch, Want.Pitch, 240.f * DT), FMath::FixedTurn(Now.Yaw, Want.Yaw, 280.f * DT), 0.f);
	SetControlRotation(Next);
	const float Ang = FMath::Abs(FMath::FindDeltaAngleDegrees(Next.Yaw, Want.Yaw)) + FMath::Abs(Next.Pitch - Want.Pitch);
	Self->SetAim(Dist > 1800.f && Dist < 12000.f);
	Self->SetSprint(false);
	if (Self->MagAmmo[Self->Slot] <= 0)
	{
		Self->SetTrigger(false);
		Self->PressReload();
		return;
	}
	if (Burst <= 0.f)
	{
		Burst = FMath::FRandRange(0.25f, 0.7f) * Skill;
		if (FMath::FRand() < 0.35f)
		{
			Burst = -FMath::FRandRange(0.2f, 0.55f);
		}
	}
	const bool bShoot = Ang < 14.f && Dist < 16000.f && Burst > 0.f;
	Self->SetTrigger(bShoot);
}

void AACBotController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (AACGameState* GS = GetWorld()->GetGameState<AACGameState>())
	{
		if (GS->bPaused)
		{
			return;
		}
	}
	AACCharacter* Self = Me.Get();
	if (!Self || Self->bDead)
	{
		return;
	}
	Think -= DeltaSeconds;
	if (Think <= 0.f)
	{
		Think = 0.22f;
		Perceive();
		Decide(DeltaSeconds);
	}
	Follow(DeltaSeconds);
	if (State == EState::Fight || Enemy.IsValid())
	{
		AimAndShoot(DeltaSeconds);
	}
	else
	{
		Self->SetTrigger(false);
		Self->SetAim(false);
	}
}
