#include "ACGame.h"

#include "ACAssets.h"
#include "ACBot.h"
#include "ACChar.h"
#include "ACWorld.h"
#include "Misc/CommandLine.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Camera/CameraComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "InputAction.h"
#include "InputActionValue.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "Kismet/GameplayStatics.h"
#include "UnrealClient.h"
#include "HAL/FileManager.h"

const TCHAR* AACGameMode::BotNames[24] = {
	TEXT("Mara Voss"), TEXT("Eli Quinn"), TEXT("Jonas Peck"), TEXT("Adeel Rahim"),
	TEXT("Soren Hale"), TEXT("Iva Markovic"), TEXT("Theo Lang"), TEXT("Nia Okonkwo"),
	TEXT("Lars Holm"), TEXT("Reza Nouri"), TEXT("Celia Brooks"), TEXT("Mateo Ruiz"),
	TEXT("Hana Sato"), TEXT("Owen Briggs"), TEXT("Farah Nazari"), TEXT("Chris Dalca"),
	TEXT("Yara Mendes"), TEXT("Noah Keller"), TEXT("Priya Raman"), TEXT("Viktor Elling"),
	TEXT("Samira Haddad"), TEXT("Joel Freire"), TEXT("Anouk Berger"), TEXT("Idris Cole")
};

void UACGameInstance::Init()
{
	Super::Init();
	bFixedSeed = FParse::Value(FCommandLine::Get(), TEXT("Seed="), Seed) && Seed != 0;
	if (!bFixedSeed)
	{
		Seed = FMath::RandRange(1, 999983);
	}
	if (Seed == 0)
	{
		Seed = 1;
	}
}

void UACGameInstance::RollSeed()
{
	if (!bFixedSeed)
	{
		Seed = FMath::RandRange(1, 999983);
	}
}

void AACGameState::Say(const FString& Line)
{
	Radio.Insert(Line, 0);
	if (Radio.Num() > 5)
	{
		Radio.SetNum(5);
	}
	RadioUntil = GetWorld() ? GetWorld()->GetTimeSeconds() + 6.f : 0.f;
}

void AACGameState::NoteKill(const FString& Killer, const FString& Victim, const FString& Weapon, bool bHead)
{
	FACKillLine Line;
	Line.Killer = Killer;
	Line.Victim = Victim;
	Line.Weapon = Weapon;
	Line.bHead = bHead;
	Line.Time = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
	Kills.Insert(Line, 0);
	if (Kills.Num() > 6)
	{
		Kills.SetNum(6);
	}
}

AACPlayerController::AACPlayerController()
{
	PrimaryActorTick.bCanEverTick = true;
	bShowMouseCursor = false;
}

void AACPlayerController::BeginPlay()
{
	Super::BeginPlay();
	FInputModeGameOnly Mode;
	SetInputMode(Mode);
	if (ULocalPlayer* LP = GetLocalPlayer())
	{
		if (UEnhancedInputLocalPlayerSubsystem* Sub = LP->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
		{
			if (IMC)
			{
				Sub->AddMappingContext(IMC, 0);
			}
		}
	}
}

void AACPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	auto Make = [&](EInputActionValueType Type)
	{
		UInputAction* A = NewObject<UInputAction>(this);
		A->ValueType = Type;
		return A;
	};
	IA_Move = Make(EInputActionValueType::Axis2D);
	IA_Look = Make(EInputActionValueType::Axis2D);
	IA_Fire = Make(EInputActionValueType::Boolean);
	IA_ADS = Make(EInputActionValueType::Boolean);
	IA_Jump = Make(EInputActionValueType::Boolean);
	IA_Crouch = Make(EInputActionValueType::Boolean);
	IA_Sprint = Make(EInputActionValueType::Boolean);
	IA_Interact = Make(EInputActionValueType::Boolean);
	IA_Reload = Make(EInputActionValueType::Boolean);
	IA_Grenade = Make(EInputActionValueType::Boolean);
	IA_Heal = Make(EInputActionValueType::Boolean);
	IA_LeanL = Make(EInputActionValueType::Boolean);
	IA_LeanR = Make(EInputActionValueType::Boolean);
	IA_Light = Make(EInputActionValueType::Boolean);
	IA_Map = Make(EInputActionValueType::Boolean);
	IA_Inv = Make(EInputActionValueType::Boolean);
	IA_Cut = Make(EInputActionValueType::Boolean);
	IA_Mode = Make(EInputActionValueType::Boolean);
	IA_Ping = Make(EInputActionValueType::Boolean);
	IA_Slot1 = Make(EInputActionValueType::Boolean);
	IA_Slot2 = Make(EInputActionValueType::Boolean);
	IA_Slot3 = Make(EInputActionValueType::Boolean);
	IA_Slot4 = Make(EInputActionValueType::Boolean);
	IA_Pause = Make(EInputActionValueType::Boolean);
	IMC = NewObject<UInputMappingContext>(this);
	auto Swizzle = [&](FEnhancedActionKeyMapping& Map)
	{
		UInputModifierSwizzleAxis* Sw = NewObject<UInputModifierSwizzleAxis>(this);
		Sw->Order = EInputAxisSwizzle::YXZ;
		Map.Modifiers.Add(Sw);
	};
	auto NegY = [&](FEnhancedActionKeyMapping& Map)
	{
		UInputModifierNegate* Neg = NewObject<UInputModifierNegate>(this);
		Neg->bX = false;
		Neg->bY = true;
		Neg->bZ = false;
		Map.Modifiers.Add(Neg);
	};
	Swizzle(IMC->MapKey(IA_Move, EKeys::W));
	FEnhancedActionKeyMapping& S = IMC->MapKey(IA_Move, EKeys::S);
	Swizzle(S);
	NegY(S);
	UInputModifierNegate* NegX = NewObject<UInputModifierNegate>(this);
	NegX->bX = true;
	NegX->bY = false;
	NegX->bZ = false;
	IMC->MapKey(IA_Move, EKeys::A).Modifiers.Add(NegX);
	IMC->MapKey(IA_Move, EKeys::D);
	IMC->MapKey(IA_Look, EKeys::MouseX);
	FEnhancedActionKeyMapping& MouseY = IMC->MapKey(IA_Look, EKeys::MouseY);
	Swizzle(MouseY);
	NegY(MouseY);
	IMC->MapKey(IA_Fire, EKeys::LeftMouseButton);
	IMC->MapKey(IA_ADS, EKeys::RightMouseButton);
	IMC->MapKey(IA_Jump, EKeys::SpaceBar);
	IMC->MapKey(IA_Jump, EKeys::Enter);
	IMC->MapKey(IA_Crouch, EKeys::LeftControl);
	IMC->MapKey(IA_Sprint, EKeys::LeftShift);
	IMC->MapKey(IA_Interact, EKeys::F);
	IMC->MapKey(IA_Reload, EKeys::R);
	IMC->MapKey(IA_Grenade, EKeys::G);
	IMC->MapKey(IA_Heal, EKeys::H);
	IMC->MapKey(IA_LeanL, EKeys::Q);
	IMC->MapKey(IA_LeanR, EKeys::E);
	IMC->MapKey(IA_Light, EKeys::T);
	IMC->MapKey(IA_Map, EKeys::M);
	IMC->MapKey(IA_Inv, EKeys::Tab);
	IMC->MapKey(IA_Cut, EKeys::C);
	IMC->MapKey(IA_Mode, EKeys::X);
	IMC->MapKey(IA_Ping, EKeys::MiddleMouseButton);
	IMC->MapKey(IA_Slot1, EKeys::One);
	IMC->MapKey(IA_Slot2, EKeys::Two);
	IMC->MapKey(IA_Slot3, EKeys::Three);
	IMC->MapKey(IA_Slot4, EKeys::Four);
	IMC->MapKey(IA_Pause, EKeys::Escape);
	BindAll();
}

void AACPlayerController::BindAll()
{
	UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(InputComponent);
	if (!EIC)
	{
		return;
	}
	EIC->BindAction(IA_Move, ETriggerEvent::Triggered, this, &AACPlayerController::OnMove);
	EIC->BindAction(IA_Move, ETriggerEvent::Completed, this, &AACPlayerController::OnMove);
	EIC->BindAction(IA_Look, ETriggerEvent::Triggered, this, &AACPlayerController::OnLook);
	EIC->BindAction(IA_Fire, ETriggerEvent::Started, this, &AACPlayerController::OnFire);
	EIC->BindAction(IA_Fire, ETriggerEvent::Completed, this, &AACPlayerController::OnFireUp);
	EIC->BindAction(IA_ADS, ETriggerEvent::Started, this, &AACPlayerController::OnADS);
	EIC->BindAction(IA_ADS, ETriggerEvent::Completed, this, &AACPlayerController::OnADSUp);
	EIC->BindAction(IA_Jump, ETriggerEvent::Started, this, &AACPlayerController::OnJump);
	EIC->BindAction(IA_Crouch, ETriggerEvent::Started, this, &AACPlayerController::OnCrouch);
	EIC->BindAction(IA_Crouch, ETriggerEvent::Completed, this, &AACPlayerController::OnCrouchUp);
	EIC->BindAction(IA_Sprint, ETriggerEvent::Started, this, &AACPlayerController::OnSprint);
	EIC->BindAction(IA_Sprint, ETriggerEvent::Completed, this, &AACPlayerController::OnSprintUp);
	EIC->BindAction(IA_Interact, ETriggerEvent::Started, this, &AACPlayerController::OnInteract);
	EIC->BindAction(IA_Reload, ETriggerEvent::Started, this, &AACPlayerController::OnReload);
	EIC->BindAction(IA_Grenade, ETriggerEvent::Started, this, &AACPlayerController::OnGrenade);
	EIC->BindAction(IA_Heal, ETriggerEvent::Started, this, &AACPlayerController::OnHeal);
	EIC->BindAction(IA_LeanL, ETriggerEvent::Started, this, &AACPlayerController::OnLeanL);
	EIC->BindAction(IA_LeanL, ETriggerEvent::Completed, this, &AACPlayerController::OnLeanLUp);
	EIC->BindAction(IA_LeanR, ETriggerEvent::Started, this, &AACPlayerController::OnLeanR);
	EIC->BindAction(IA_LeanR, ETriggerEvent::Completed, this, &AACPlayerController::OnLeanRUp);
	EIC->BindAction(IA_Light, ETriggerEvent::Started, this, &AACPlayerController::OnLight);
	EIC->BindAction(IA_Map, ETriggerEvent::Started, this, &AACPlayerController::OnMap);
	EIC->BindAction(IA_Inv, ETriggerEvent::Started, this, &AACPlayerController::OnInv);
	EIC->BindAction(IA_Cut, ETriggerEvent::Started, this, &AACPlayerController::OnCut);
	EIC->BindAction(IA_Mode, ETriggerEvent::Started, this, &AACPlayerController::OnMode);
	EIC->BindAction(IA_Ping, ETriggerEvent::Started, this, &AACPlayerController::OnPing);
	EIC->BindAction(IA_Slot1, ETriggerEvent::Started, this, &AACPlayerController::OnSlot1);
	EIC->BindAction(IA_Slot2, ETriggerEvent::Started, this, &AACPlayerController::OnSlot2);
	EIC->BindAction(IA_Slot3, ETriggerEvent::Started, this, &AACPlayerController::OnSlot3);
	EIC->BindAction(IA_Slot4, ETriggerEvent::Started, this, &AACPlayerController::OnSlot4);
	EIC->BindAction(IA_Pause, ETriggerEvent::Started, this, &AACPlayerController::OnPause);
}

AACCharacter* AACPlayerController::Mine() const
{
	return Cast<AACCharacter>(GetPawn());
}

void AACPlayerController::PushInput()
{
	AACCharacter* P = Mine();
	if (!P)
	{
		return;
	}
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	const bool bHold = (GS && GS->bPaused) || (GS && GS->Phase == EACPhase::Ended);
	P->SetMove(bHold ? FVector2D::ZeroVector : MoveAxis);
	P->SetTrigger(!bHold && bFire);
	P->SetAim(!bHold && bADS);
	P->SetSprint(!bHold && bSprint);
	P->PressBreath(!bHold && bSprint);
	P->SetCrouchHeld(!bHold && bCrouch);
	P->SetLean((!bHold && bLeanR ? 1.f : 0.f) - (!bHold && bLeanL ? 1.f : 0.f));
}

static void PickSpectate(AACPlayerController* PC, AACCharacter* Self, bool bAdvance)
{
	TArray<AACCharacter*> Alive;
	for (TActorIterator<AACCharacter> It(PC->GetWorld()); It; ++It)
	{
		if (It->IsAlive() && *It != Self)
		{
			Alive.Add(*It);
		}
	}
	if (Alive.Num() == 0)
	{
		return;
	}
	int32 Index = 0;
	if (bAdvance)
	{
		const int32 Cur = Alive.IndexOfByKey(PC->Spectate.Get());
		Index = (Cur + 1) % Alive.Num();
	}
	else if (PC->Spectate.IsValid() && PC->Spectate->IsAlive())
	{
		return;
	}
	PC->Spectate = Alive[Index];
	PC->SetViewTarget(Alive[Index]);
}

void AACPlayerController::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (!(GS && GS->bPaused))
	{
		AACCharacter* P = Mine();
		float Sens = 0.09f;
		if (P && P->bADS)
		{
			const float FOV = P->Camera ? P->Camera->FieldOfView : 70.f;
			Sens *= FMath::Clamp(FOV / 95.f, 0.22f, 1.f);
		}
		AddYawInput(LookAxis.X * Sens);
		AddPitchInput(LookAxis.Y * Sens);
		LookAxis = FVector2D::ZeroVector;
	}
	PushInput();
	AACCharacter* P = Mine();
	if (P && P->bDead)
	{
		PickSpectate(this, P, false);
	}
}

void AACPlayerController::OnMove(const FInputActionValue& V) { MoveAxis = V.Get<FVector2D>(); }
void AACPlayerController::OnLook(const FInputActionValue& V) { LookAxis += V.Get<FVector2D>(); }
void AACPlayerController::OnFire(const FInputActionValue&) { bFire = true; if (AACCharacter* P = Mine()) if (P->bDead) { PickSpectate(this, P, true); } }
void AACPlayerController::OnFireUp(const FInputActionValue&) { bFire = false; }
void AACPlayerController::OnADS(const FInputActionValue&) { bADS = true; }
void AACPlayerController::OnADSUp(const FInputActionValue&) { bADS = false; }
void AACPlayerController::OnJump(const FInputActionValue&)
{
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (GS && GS->Phase == EACPhase::Menu)
	{
		Deploy();
		return;
	}
	if (GS && GS->Phase == EACPhase::Ended)
	{
		RestartMatch();
		return;
	}
	if (AACCharacter* P = Mine())
	{
		P->PressJump();
	}
}
void AACPlayerController::OnCrouch(const FInputActionValue&) { bCrouch = true; }
void AACPlayerController::OnCrouchUp(const FInputActionValue&) { bCrouch = false; }
void AACPlayerController::OnSprint(const FInputActionValue&) { bSprint = true; }
void AACPlayerController::OnSprintUp(const FInputActionValue&) { bSprint = false; }
void AACPlayerController::OnInteract(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressInteract(); }
void AACPlayerController::OnReload(const FInputActionValue&)
{
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (GS && (GS->bPaused || GS->Phase == EACPhase::Ended))
	{
		RestartMatch();
		return;
	}
	if (AACCharacter* P = Mine())
	{
		P->PressReload();
	}
}
void AACPlayerController::OnGrenade(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressGrenade(); }
void AACPlayerController::OnHeal(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressHeal(); }
void AACPlayerController::OnLeanL(const FInputActionValue&) { bLeanL = true; }
void AACPlayerController::OnLeanLUp(const FInputActionValue&) { bLeanL = false; }
void AACPlayerController::OnLeanR(const FInputActionValue&) { bLeanR = true; }
void AACPlayerController::OnLeanRUp(const FInputActionValue&) { bLeanR = false; }
void AACPlayerController::OnLight(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressLight(); }
void AACPlayerController::OnMap(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->bMap = !P->bMap; }
void AACPlayerController::OnInv(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->bInventory = !P->bInventory; }
void AACPlayerController::OnCut(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressCut(); }
void AACPlayerController::OnMode(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressFireMode(); }
void AACPlayerController::OnPing(const FInputActionValue&)
{
	AACCharacter* P = Mine();
	AACIsland* Land = ACFindIsland(this);
	if (!P || !Land)
	{
		return;
	}
	FHitResult Hit;
	const FVector Start = P->Eye();
	if (GetWorld()->LineTraceSingleByChannel(Hit, Start, Start + P->AimDir() * 200000.f, ECC_Visibility))
	{
		Land->SetPing(Hit.ImpactPoint);
	}
}
void AACPlayerController::OnSlot1(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressSlot(0); }
void AACPlayerController::OnSlot2(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressSlot(1); }
void AACPlayerController::OnSlot3(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressSlot(2); }
void AACPlayerController::OnSlot4(const FInputActionValue&) { if (AACCharacter* P = Mine()) P->PressGrenade(); }
void AACPlayerController::OnPause(const FInputActionValue&)
{
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	if (!GS || GS->Phase == EACPhase::Menu || GS->Phase == EACPhase::Generating)
	{
		return;
	}
	GS->bPaused = !GS->bPaused;
}

void AACPlayerController::Deploy()
{
	if (AACGameMode* GM = GetWorld()->GetAuthGameMode<AACGameMode>())
	{
		GM->Deploy();
	}
}

void AACPlayerController::RestartMatch()
{
	if (AACGameMode* GM = GetWorld()->GetAuthGameMode<AACGameMode>())
	{
		GM->RestartMatch();
	}
}

AACGameMode::AACGameMode()
{
	DefaultPawnClass = AACCharacter::StaticClass();
	PlayerControllerClass = AACPlayerController::StaticClass();
	GameStateClass = AACGameState::StaticClass();
	HUDClass = AACHUD::StaticClass();
	PrimaryActorTick.bCanEverTick = true;
}

APawn* AACGameMode::SpawnDefaultPawnAtTransform_Implementation(AController* NewPlayer, const FTransform& SpawnTransform)
{
	const FTransform View(FRotator(-12.f, 36.f, 0.f), FVector(-16000.f, -86000.f, 4800.f));
	return Super::SpawnDefaultPawnAtTransform_Implementation(NewPlayer, View);
}

void AACGameMode::BeginPlay()
{
	Super::BeginPlay();
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Island = GetWorld()->SpawnActor<AACIsland>(FVector::ZeroVector, FRotator::ZeroRotator, Params);
	if (AACGameState* GS = GetGameState<AACGameState>())
	{
		GS->Phase = EACPhase::Menu;
		if (UACGameInstance* GI = GetGameInstance<UACGameInstance>())
		{
			GS->Seed = GI->Seed;
		}
		GS->Say(TEXT("Ashen Coast is quiet. For now."));
	}
}

void AACGameMode::Deploy()
{
	AACGameState* GS = GetGameState<AACGameState>();
	if (!GS || GS->Phase != EACPhase::Menu || !Island)
	{
		return;
	}
	GS->Phase = EACPhase::Generating;
	GS->Seed = GetGameInstance<UACGameInstance>() ? GetGameInstance<UACGameInstance>()->Seed : 1;
	Island->StartGenerate(GS->Seed);
	GS->Say(TEXT("Plotting a new coast."));
}

void AACGameMode::NotifyReady()
{
	AACGameState* GS = GetGameState<AACGameState>();
	if (!GS || !Island)
	{
		return;
	}
	GS->Phase = EACPhase::Plane;
	GS->Clock = 0.f;
	Island->StartPlane();
	if (AACCharacter* Player = Cast<AACCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)))
	{
		Player->SoldierName = TEXT("Reed Vale");
		Player->Faction = EACFaction::Independent;
		Player->Board(Island->GetPlane(), 0);
		if (APlayerController* PC = Cast<APlayerController>(Player->GetController()))
		{
			FRotator Look = Island->GetPlane() ? Island->GetPlane()->GetActorRotation() : FRotator::ZeroRotator;
			Look.Pitch = -6.f;
			PC->SetControlRotation(Look);
			PC->SetViewTarget(Player);
		}
	}
	SpawnBots();
	GS->Say(TEXT("Green light. The coast is yours until it isn't."));
	if (UACAssets* Assets = UACAssets::Get(this))
	{
		Assets->Play2D(TEXT("radio"), 0.8f, 1.f);
	}
}

void AACGameMode::SpawnBots()
{
	if (bBotsSpawned || !Island || !Island->GetPlane())
	{
		return;
	}
	bBotsSpawned = true;
	UWorld* World = GetWorld();
	const TArray<FACPOISite>& Sites = Island->Sites();
	for (int32 i = 0; i < 24; ++i)
	{
		const int32 Squad = i / 3;
		FVector Drop = FVector::ZeroVector;
		if (Sites.Num())
		{
			int32 Index = Squad % Sites.Num();
			if (Squad < 2)
			{
				for (int32 s = 0; s < Sites.Num(); ++s)
				{
					if (Sites[s].Kind == EACPOI::Airfield)
					{
						Index = s;
					}
				}
			}
			else if (Squad < 4)
			{
				for (int32 s = 0; s < Sites.Num(); ++s)
				{
					if (Sites[s].Kind == EACPOI::FOB)
					{
						Index = s;
					}
				}
			}
			Drop = Sites[Index].Location + FVector(FMath::FRandRange(-1500.f, 1500.f), FMath::FRandRange(-1500.f, 1500.f), 0.f);
		}
		FTransform SpawnTM(FRotator::ZeroRotator, Island->GetPlane()->GetActorTransform().TransformPosition(Island->GetPlane()->SeatLocal(i + 1)));
		AACCharacter* Bot = World->SpawnActorDeferred<AACCharacter>(AACCharacter::StaticClass(), SpawnTM, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
		if (!Bot)
		{
			continue;
		}
		Bot->bBot = true;
		Bot->SoldierName = BotNames[i];
		Bot->Squad = Squad;
		Bot->Faction = (Squad % 2 == 0) ? EACFaction::Northreach : EACFaction::Halcyon;
		UGameplayStatics::FinishSpawningActor(Bot, SpawnTM);
		AACBotController* AI = World->SpawnActor<AACBotController>();
		if (AI)
		{
			AI->Skill = 0.78f + float(i % 5) * 0.08f;
			AI->DropTarget = Drop;
			AI->Possess(Bot);
		}
		Bot->Board(Island->GetPlane(), i + 1);
		if (Squad < 4)
		{
			Bot->Give(i % 2 ? EACItem::KR47 : EACItem::MK4, 1, true);
			Bot->Give(i % 2 ? EACItem::Ammo762 : EACItem::Ammo556, 60, true);
		}
		Bot->Give(EACItem::Bandage, 1, true);
	}
}

void AACGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	AACGameState* GS = GetGameState<AACGameState>();
	if (!GS || !Island)
	{
		return;
	}
	if (GS->bPaused)
	{
		return;
	}
	GS->Clock += DeltaSeconds;
	if (GS->Phase == EACPhase::Generating && Island->IsReady())
	{
		NotifyReady();
	}
	if (GS->Phase == EACPhase::Plane && GS->Clock > 8.f)
	{
		GS->Phase = EACPhase::Combat;
		GS->ZoneClock = 0.f;
		GS->Say(TEXT("Ring is live. You have a minute before it moves."));
	}
	if (GS->Phase == EACPhase::Combat)
	{
		TickZone(DeltaSeconds);
		TickWin();
	}
	const bool bAuto = FParse::Param(FCommandLine::Get(), TEXT("AshenAuto"));
	const bool bShot = FParse::Param(FCommandLine::Get(), TEXT("AshenShot"));
	static float AutoWait = 0.f;
	static bool bJumped = false;
	static int32 ShotMask = 0;
	if (bAuto && GS->Phase == EACPhase::Menu)
	{
		AutoWait += DeltaSeconds;
		if (AutoWait > 1.2f)
		{
			Deploy();
		}
	}
	AACCharacter* Player = Cast<AACCharacter>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (bAuto && Player && Player->IsAboard() && Island->GetPlane() && !bJumped
		&& (GS->Phase == EACPhase::Plane || GS->Phase == EACPhase::Combat))
	{
		const float Dist = FVector::Dist2D(Island->GetPlane()->GetActorLocation(), Island->ZoneCenter);
		if (Dist < 16000.f || GS->Clock > 26.f)
		{
			bJumped = true;
			if (APlayerController* PC = Cast<APlayerController>(Player->GetController()))
			{
				FRotator Look = PC->GetControlRotation();
				Look.Pitch = -38.f;
				PC->SetControlRotation(Look);
			}
			Player->PressJump();
			UE_LOG(LogAshen, Log, TEXT("Auto jump at %.0f m from the ring"), Dist / 100.f);
		}
	}
	if (bShot && Player)
	{
		auto Snap = [&](int32 Bit, const TCHAR* Name)
		{
			if (ShotMask & Bit)
			{
				return;
			}
			ShotMask |= Bit;
			const FString Path = FPaths::ProjectSavedDir() / TEXT("Screenshots") / Name;
			IFileManager::Get().MakeDirectory(*(FPaths::ProjectSavedDir() / TEXT("Screenshots")), true);
			FScreenshotRequest::RequestScreenshot(Path, true, false, 2);
			UE_LOG(LogAshen, Log, TEXT("Shot %s"), *Path);
		};
		if (GS->Phase == EACPhase::Menu && GS->Clock > 2.f) Snap(1, TEXT("01_menu.png"));
		if (GS->Phase == EACPhase::Plane && GS->Clock > 1.f) Snap(2, TEXT("02_plane.png"));
		const bool bLeftPlane = !Player->IsAboard() && (!Island->GetPlane() || FVector::Dist(Player->GetActorLocation(), Island->GetPlane()->GetActorLocation()) > 2000.f);
		if (Player->Stance == EACStance::Freefall && bLeftPlane) Snap(4, TEXT("03_fall.png"));
		if (Player->Stance == EACStance::Parachute) Snap(8, TEXT("04_chute.png"));
		static float GroundWait = 0.f;
		if (Player->Stance == EACStance::OnFoot && !Player->IsAboard() && GS->Phase == EACPhase::Combat)
		{
			GroundWait += DeltaSeconds;
			if (GroundWait > 1.4f)
			{
				Snap(16, TEXT("05_ground.png"));
			}
		}
		else
		{
			GroundWait = 0.f;
		}
	}
}

void AACGameMode::TickZone(float DT)
{
	AACGameState* GS = GetGameState<AACGameState>();
	struct FPhase { float Wait; float Shrink; float Radius; };
	static const FPhase Phases[] = {
		{75.f, 50.f, 88000.f},
		{55.f, 45.f, 54000.f},
		{45.f, 40.f, 30000.f},
		{35.f, 32.f, 15000.f},
		{28.f, 26.f, 6000.f},
		{20.f, 24.f, 600.f},
	};
	const int32 Last = UE_ARRAY_COUNT(Phases) - 1;
	const int32 Step = FMath::Clamp(GS->ZoneStep, 0, Last);
	GS->ZoneClock += DT;
	const FPhase& P = Phases[Step];
	if (!GS->bShrinking)
	{
		if (GS->ZoneClock >= P.Wait)
		{
			GS->bShrinking = true;
			GS->ZoneClock = 0.f;
			Island->ZoneTarget = P.Radius;
			GS->Say(TEXT("Storm is closing."));
			if (UACAssets* Assets = UACAssets::Get(this))
			{
				Assets->Play2D(TEXT("zone"), 0.7f, 0.8f);
			}
		}
	}
	else
	{
		const float U = FMath::Clamp(GS->ZoneClock / FMath::Max(1.f, P.Shrink), 0.f, 1.f);
		const float From = Step == 0 ? 105000.f : Phases[Step - 1].Radius;
		Island->ZoneRadius = FMath::Lerp(From, P.Radius, U);
		if (U >= 1.f && Step < Last)
		{
			GS->ZoneStep++;
			GS->bShrinking = false;
			GS->ZoneClock = 0.f;
		}
	}
}

void AACGameMode::TickWin()
{
	AACGameState* GS = GetGameState<AACGameState>();
	int32 Alive = 0;
	AACCharacter* Last = nullptr;
	bool bPlayerAlive = false;
	for (TActorIterator<AACCharacter> It(GetWorld()); It; ++It)
	{
		if (!It->bDead)
		{
			++Alive;
			Last = *It;
			if (!It->bBot)
			{
				bPlayerAlive = true;
			}
		}
	}
	GS->AliveCount = Alive;
	if (!bBotsSpawned || Alive > 1)
	{
		return;
	}
	GS->Phase = EACPhase::Ended;
	GS->bPlayerWon = bPlayerAlive;
	GS->Winner = Last ? Last->SoldierName : FString(TEXT("Nobody"));
	GS->Say(bPlayerAlive ? TEXT("The coast is yours.") : FString::Printf(TEXT("%s holds the coast."), *GS->Winner));
}

void AACGameMode::RestartMatch()
{
	if (UACGameInstance* GI = GetGameInstance<UACGameInstance>())
	{
		GI->RollSeed();
	}
	UGameplayStatics::OpenLevel(this, FName(TEXT("/Game/Maps/Coast")));
}

void AACHUD::Text(const FString& Line, float X, float Y, const FLinearColor& C, float Scale, bool bCenter)
{
	if (!Canvas)
	{
		return;
	}
	UFont* Font = Scale > 1.3f ? GEngine->GetLargeFont() : (Scale > 0.85f ? GEngine->GetMediumFont() : GEngine->GetSmallFont());
	float W = 0.f, H = 0.f;
	Canvas->TextSize(Font, Line, W, H, Scale, Scale);
	Canvas->SetDrawColor(C.ToFColor(true));
	Canvas->DrawText(Font, Line, bCenter ? X - W * 0.5f : X, Y, Scale, Scale);
}

void AACHUD::HBar(float X, float Y, float W, float H, float Frac, const FLinearColor& Fill, const FLinearColor& Back)
{
	DrawRect(Back, X, Y, W, H);
	DrawRect(Fill, X, Y, W * FMath::Clamp(Frac, 0.f, 1.f), H);
}

void AACHUD::DrawHUD()
{
	Super::DrawHUD();
	if (!Canvas)
	{
		return;
	}
	S = Canvas->ClipY / 900.f;
	const float W = Canvas->ClipX;
	const float H = Canvas->ClipY;
	AACGameState* GS = GetWorld()->GetGameState<AACGameState>();
	AACCharacter* P = Cast<AACCharacter>(GetOwningPawn());
	AACIsland* Land = ACFindIsland(this);
	const FLinearColor Paper(0.93f, 0.9f, 0.82f, 1.f);
	const FLinearColor Amber(1.f, 0.72f, 0.28f, 1.f);
	const FLinearColor Dim(0.75f, 0.75f, 0.7f, 0.85f);
	const FLinearColor Red(0.85f, 0.22f, 0.16f, 1.f);

	if (!GS || GS->Phase == EACPhase::Menu)
	{
		DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.28f), 0, 0, W, H);
		Text(TEXT("ASHEN COAST"), W * 0.5f, H * 0.3f, Paper, S * 2.4f, true);
		Text(TEXT("A CONTRACT ON A COAST THAT DOES NOT SIT STILL"), W * 0.5f, H * 0.3f + 54.f * S, Dim, S * 0.7f, true);
		const int32 Seed = GS ? GS->Seed : 0;
		Text(FString::Printf(TEXT("SEED  %d"), Seed), W * 0.5f, H * 0.48f, Amber, S * 0.8f, true);
		Text(TEXT("ENTER  TO  DROP"), W * 0.5f, H * 0.62f, Paper, S * 1.1f, true);
		Text(TEXT("WASD  MOVE     MOUSE  LOOK     SHIFT  SPRINT     F  TAKE     R  RELOAD"), W * 0.5f, H * 0.78f, Dim, S * 0.55f, true);
		return;
	}
	if (GS->Phase == EACPhase::Generating && Land)
	{
		Text(Land->StatusLine(), W * 0.5f, H * 0.46f, Paper, S * 1.1f, true);
		HBar(W * 0.3f, H * 0.54f, W * 0.4f, 8.f * S, Land->Progress(), Amber, FLinearColor(0, 0, 0, 0.45f));
		return;
	}
	if (GS->bPaused)
	{
		DrawRect(FLinearColor(0, 0, 0, 0.45f), 0, 0, W, H);
		Text(TEXT("HOLDING"), W * 0.5f, H * 0.4f, Paper, S * 1.6f, true);
		Text(TEXT("ESC  RESUME      R  NEW COAST"), W * 0.5f, H * 0.5f, Dim, S * 0.7f, true);
	}
	if (P && P->HurtFlash > 0.05f)
	{
		const float A = FMath::Clamp(P->HurtFlash, 0.f, 1.f) * 0.45f;
		const FLinearColor V(0.6f, 0.05f, 0.04f, A);
		DrawRect(V, 0, 0, W, 18.f * S);
		DrawRect(V, 0, H - 18.f * S, W, 18.f * S);
		DrawRect(V, 0, 0, 18.f * S, H);
		DrawRect(V, W - 18.f * S, 0, 18.f * S, H);
	}
	if (P && P->IsAlive() && !P->bMap)
	{
		const float SpreadPx = 6.f * S + P->SpreadNow * 3.2f * S;
		const float CX = W * 0.5f;
		const float CY = H * 0.5f;
		const bool bScoped = P->bADS && P->Camera && P->Camera->FieldOfView < 30.f;
		if (!bScoped)
		{
			const FLinearColor Xh = P->HitMarker > 0.f ? (P->bHitHead ? Red : Paper) : FLinearColor(1, 1, 1, 0.85f);
			DrawLine(CX - SpreadPx - 8.f * S, CY, CX - SpreadPx, CY, Xh, 1.5f);
			DrawLine(CX + SpreadPx, CY, CX + SpreadPx + 8.f * S, CY, Xh, 1.5f);
			DrawLine(CX, CY - SpreadPx - 8.f * S, CX, CY - SpreadPx, Xh, 1.5f);
			DrawLine(CX, CY + SpreadPx, CX, CY + SpreadPx + 8.f * S, Xh, 1.5f);
		}
		else if (UACAssets* Assets = UACAssets::Get(this))
		{
			if (UTexture2D* Scope = Assets->ScopeTex)
			{
				const float Side = FMath::Min(W, H);
				DrawRect(FLinearColor::Black, 0, 0, (W - Side) * 0.5f, H);
				DrawRect(FLinearColor::Black, (W + Side) * 0.5f, 0, (W - Side) * 0.5f, H);
				DrawTexture(Scope, (W - Side) * 0.5f, (H - Side) * 0.5f, Side, Side, 0, 0, 1, 1);
			}
		}
		if (P->HitMarker > 0.f && bScoped)
		{
			DrawLine(CX - 10, CY - 10, CX - 4, CY - 4, P->bHitHead ? Red : Paper, 2.f);
			DrawLine(CX + 10, CY - 10, CX + 4, CY - 4, P->bHitHead ? Red : Paper, 2.f);
			DrawLine(CX - 10, CY + 10, CX - 4, CY + 4, P->bHitHead ? Red : Paper, 2.f);
			DrawLine(CX + 10, CY + 10, CX + 4, CY + 4, P->bHitHead ? Red : Paper, 2.f);
		}
	}
	if (P)
	{
		const float BX = 36.f * S;
		const float BY = H - 78.f * S;
		HBar(BX, BY, 220.f * S, 10.f * S, P->Health / 100.f, FLinearColor(0.75f, 0.18f, 0.14f), FLinearColor(0, 0, 0, 0.45f));
		if (P->ArmorMax > 0.f)
		{
			HBar(BX, BY + 16.f * S, 220.f * S, 6.f * S, P->Armor / P->ArmorMax, FLinearColor(0.35f, 0.55f, 0.75f), FLinearColor(0, 0, 0, 0.45f));
		}
		Text(FString::Printf(TEXT("%s"), *P->SoldierName), BX, BY - 22.f * S, Paper, S * 0.6f);
		if (P->bADS && P->Breath < 3.9f)
		{
			HBar(W * 0.5f - 60.f * S, H * 0.62f, 120.f * S, 4.f * S, P->Breath / 4.f, Amber, FLinearColor(0, 0, 0, 0.4f));
		}
		if (ACIsGun(P->Guns[P->Slot]))
		{
			const FACWeaponDef& Def = ACWeapon(P->Guns[P->Slot]);
			const int32 Mag = P->MagAmmo[P->Slot];
			int32 Reserve = 0;
			switch (Def.Ammo)
			{
			case EACAmmo::A556: Reserve = P->ReserveAmmo[1]; break;
			case EACAmmo::A762: Reserve = P->ReserveAmmo[2]; break;
			case EACAmmo::A9: Reserve = P->ReserveAmmo[3]; break;
			case EACAmmo::A12: Reserve = P->ReserveAmmo[4]; break;
			case EACAmmo::A338: Reserve = P->ReserveAmmo[5]; break;
			case EACAmmo::Rocket: Reserve = P->ReserveAmmo[6]; break;
			default: break;
			}
			Text(Def.Name, W - 280.f * S, H - 78.f * S, Paper, S * 0.7f);
			Text(FString::Printf(TEXT("%d  /  %d"), Mag, Reserve), W - 280.f * S, H - 52.f * S, Amber, S * 1.15f);
			FString Attach;
			if (P->Optic != EACItem::None) Attach += ACItemName(P->Optic);
			if (P->bSuppressor) Attach += TEXT("  SUP");
			if (P->bGrip) Attach += TEXT("  GRIP");
			if (P->bForceSemi) Attach += TEXT("  SEMI");
			if (!Attach.IsEmpty())
			{
				Text(Attach, W - 280.f * S, H - 28.f * S, Dim, S * 0.5f);
			}
		}
		if (!P->Prompt.IsEmpty() && P->IsAlive())
		{
			Text(P->Prompt, W * 0.5f, H * 0.58f, Paper, S * 0.7f, true);
		}
		if (P->bDowned)
		{
			Text(TEXT("BLEEDING"), W * 0.5f, H * 0.4f, Red, S * 1.3f, true);
			Text(P->Bandages > 0 ? TEXT("H  TO  PACK THE WOUND") : TEXT("NO BANDAGE"), W * 0.5f, H * 0.4f + 36.f * S, Paper, S * 0.65f, true);
		}
		if (P->bInventory)
		{
			DrawRect(FLinearColor(0, 0, 0, 0.55f), W * 0.32f, H * 0.22f, W * 0.36f, H * 0.5f);
			Text(TEXT("KIT"), W * 0.5f, H * 0.25f, Amber, S * 0.8f, true);
			auto Line = [&](int32 Row, const FString& SLine)
			{
				Text(SLine, W * 0.36f, H * 0.32f + Row * 22.f * S, Paper, S * 0.55f);
			};
			Line(0, FString::Printf(TEXT("1  %s"), P->Guns[0] == EACItem::None ? TEXT("—") : ACItemName(P->Guns[0])));
			Line(1, FString::Printf(TEXT("2  %s"), P->Guns[1] == EACItem::None ? TEXT("—") : ACItemName(P->Guns[1])));
			Line(2, FString::Printf(TEXT("3  %s"), P->Guns[2] == EACItem::None ? TEXT("—") : ACItemName(P->Guns[2])));
			Line(4, FString::Printf(TEXT("FRAG %d    SMOKE %d"), P->Frags, P->Smokes));
			Line(5, FString::Printf(TEXT("BANDAGE %d    MEDKIT %d"), P->Bandages, P->Medkits));
			Line(6, FString::Printf(TEXT("ARMOR %d    %s"), FMath::RoundToInt(P->Armor), P->bHelmet ? TEXT("HELMET") : TEXT("NO HELMET")));
			Line(8, FString::Printf(TEXT("KILLS  %d"), P->Kills));
		}
		if ((P->Stance == EACStance::Freefall || P->Stance == EACStance::Parachute) && Land)
		{
			const float Alt = FMath::Max(0.f, P->GetActorLocation().Z - Land->GroundZ(P->GetActorLocation().X, P->GetActorLocation().Y)) / 100.f;
			Text(FString::Printf(TEXT("ALT  %.0f m"), Alt), W * 0.5f, 70.f * S, Paper, S * 0.8f, true);
			Text(P->Stance == EACStance::Parachute ? TEXT("C  CUT") : TEXT("SPACE  CHUTE"), W * 0.5f, 96.f * S, Dim, S * 0.55f, true);
		}
	}
	if (Land && P && P->bMap)
	{
		const float Side = FMath::Min(W, H) * 0.72f;
		const float X = (W - Side) * 0.5f;
		const float Y = (H - Side) * 0.5f;
		DrawRect(FLinearColor(0, 0, 0, 0.65f), X - 12, Y - 28, Side + 24, Side + 48);
		if (UTexture2D* Map = Land->MapTexture())
		{
			DrawTexture(Map, X, Y, Side, Side, 0, 0, 1, 1);
		}
		Text(TEXT("COAST"), W * 0.5f, Y - 24.f * S, Amber, S * 0.6f, true);
		auto ToMap = [&](FVector World) -> FVector2D
		{
			const float U = (World.X + AC::MapHalf) / AC::MapSize;
			const float V = (World.Y + AC::MapHalf) / AC::MapSize;
			return FVector2D(X + U * Side, Y + (1.f - V) * Side);
		};
		const FVector2D ZC = ToMap(Land->ZoneCenter);
		const float ZR = (Land->ZoneRadius / AC::MapSize) * Side;
		for (int32 s = 0; s < 48; ++s)
		{
			const float A0 = (s / 48.f) * 2.f * PI;
			const float A1 = ((s + 1) / 48.f) * 2.f * PI;
			DrawLine(ZC.X + FMath::Cos(A0) * ZR, ZC.Y + FMath::Sin(A0) * ZR, ZC.X + FMath::Cos(A1) * ZR, ZC.Y + FMath::Sin(A1) * ZR, FLinearColor(1.f, 0.35f, 0.1f), 2.f);
		}
		for (const FACPOISite& Site : Land->Sites())
		{
			const FVector2D M = ToMap(Site.Location);
			DrawRect(Amber, M.X - 2, M.Y - 2, 4, 4);
		}
		const FVector2D Me = ToMap(P->GetActorLocation());
		DrawRect(Paper, Me.X - 3, Me.Y - 3, 6, 6);
	}
	else if (Land && Land->MapTexture() && P)
	{
		const float Side = 168.f * S;
		const float X = W - Side - 28.f * S;
		const float Y = 28.f * S;
		DrawTexture(Land->MapTexture(), X, Y, Side, Side, 0, 0, 1, 1);
		auto ToMap = [&](FVector World) -> FVector2D
		{
			const float U = (World.X + AC::MapHalf) / AC::MapSize;
			const float V = (World.Y + AC::MapHalf) / AC::MapSize;
			return FVector2D(X + U * Side, Y + (1.f - V) * Side);
		};
		const FVector2D ZC = ToMap(Land->ZoneCenter);
		const float ZR = (Land->ZoneRadius / AC::MapSize) * Side;
		DrawLine(ZC.X - ZR, ZC.Y, ZC.X + ZR, ZC.Y, FLinearColor(1, 0.4f, 0.15f, 0.8f), 1.f);
		DrawLine(ZC.X, ZC.Y - ZR, ZC.X, ZC.Y + ZR, FLinearColor(1, 0.4f, 0.15f, 0.8f), 1.f);
		const FVector2D Me = ToMap(P->GetActorLocation());
		DrawRect(FLinearColor::White, Me.X - 2, Me.Y - 2, 4, 4);
	}
	if (P && P->IsAlive())
	{
		const float Yaw = P->GetControlRotation().Yaw;
		const TCHAR* Marks[] = {TEXT("N"), TEXT("NE"), TEXT("E"), TEXT("SE"), TEXT("S"), TEXT("SW"), TEXT("W"), TEXT("NW")};
		for (int32 i = 0; i < 8; ++i)
		{
			float Delta = FMath::FindDeltaAngleDegrees(Yaw, i * 45.f);
			if (FMath::Abs(Delta) > 70.f)
			{
				continue;
			}
			const float X = W * 0.5f + Delta / 70.f * (W * 0.22f);
			Text(Marks[i], X, 18.f * S, i % 2 == 0 ? Paper : Dim, S * 0.55f, true);
		}
	}
	Text(FString::Printf(TEXT("%d  ALIVE"), GS->AliveCount), 36.f * S, 22.f * S, Paper, S * 0.6f);
	const int32 Sec = FMath::FloorToInt(GS->Clock);
	Text(FString::Printf(TEXT("%d:%02d"), Sec / 60, Sec % 60), 36.f * S, 42.f * S, Dim, S * 0.55f);
	if (GS->bShrinking)
	{
		Text(TEXT("STORM CLOSING"), W * 0.5f, 42.f * S, Red, S * 0.55f, true);
	}
	float KY = 70.f * S;
	const float Now = GetWorld()->GetTimeSeconds();
	for (const FACKillLine& K : GS->Kills)
	{
		if (Now - K.Time > 8.f)
		{
			continue;
		}
		Text(FString::Printf(TEXT("%s   %s   %s%s"), *K.Killer, *K.Weapon, *K.Victim, K.bHead ? TEXT("  ·") : TEXT("")), W * 0.58f, KY, Dim, S * 0.5f, false);
		KY += 16.f * S;
	}
	if (Now < GS->RadioUntil && GS->Radio.Num())
	{
		Text(GS->Radio[0], W * 0.5f, H - 120.f * S, Amber, S * 0.6f, true);
	}
	if (GS->Phase == EACPhase::Ended)
	{
		DrawRect(FLinearColor(0, 0, 0, 0.45f), 0, 0, W, H);
		Text(GS->bPlayerWon ? TEXT("CONTRACT CLOSED") : TEXT("CONTRACT LOST"), W * 0.5f, H * 0.38f, GS->bPlayerWon ? Amber : Paper, S * 1.5f, true);
		Text(GS->Winner, W * 0.5f, H * 0.38f + 48.f * S, Dim, S * 0.8f, true);
		Text(TEXT("ENTER  FOR  ANOTHER COAST"), W * 0.5f, H * 0.55f, Paper, S * 0.7f, true);
	}
	if (P && P->bDead && GS->Phase != EACPhase::Ended)
	{
		Text(TEXT("SPECTATING  ·  CLICK TO CYCLE"), W * 0.5f, H * 0.86f, Dim, S * 0.55f, true);
	}
}
