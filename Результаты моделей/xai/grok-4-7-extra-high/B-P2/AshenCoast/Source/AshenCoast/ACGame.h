#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/GameStateBase.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/HUD.h"
#include "Engine/GameInstance.h"
#include "InputActionValue.h"
#include "ACTypes.h"
#include "ACGame.generated.h"

class UInputAction;
class UInputMappingContext;
class AACIsland;
class AACCharacter;

UCLASS()
class UACGameInstance : public UGameInstance
{
	GENERATED_BODY()
public:
	virtual void Init() override;
	int32 Seed = 1;
	bool bFixedSeed = false;
	void RollSeed();
};

UCLASS()
class AACGameState : public AGameStateBase
{
	GENERATED_BODY()
public:
	EACPhase Phase = EACPhase::Menu;
	int32 Seed = 1;
	float Clock = 0.f;
	int32 ZoneStep = 0;
	float ZoneClock = 0.f;
	bool bShrinking = false;
	FString Winner;
	bool bPlayerWon = false;
	TArray<FACKillLine> Kills;
	TArray<FString> Radio;
	float RadioUntil = 0.f;
	int32 AliveCount = 0;
	bool bPaused = false;

	void Say(const FString& Line);
	void NoteKill(const FString& Killer, const FString& Victim, const FString& Weapon, bool bHead);
};

UCLASS()
class AACPlayerController : public APlayerController
{
	GENERATED_BODY()
public:
	AACPlayerController();
	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;
	virtual void Tick(float DeltaSeconds) override;
	void Deploy();
	void RestartMatch();

	TWeakObjectPtr<AACCharacter> Spectate;

private:
	UPROPERTY()
	TObjectPtr<UInputMappingContext> IMC;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Move;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Look;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Fire;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_ADS;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Jump;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Crouch;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Sprint;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Interact;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Reload;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Grenade;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Heal;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_LeanL;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_LeanR;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Light;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Map;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Inv;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Cut;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Mode;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Ping;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Slot1;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Slot2;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Slot3;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Slot4;
	UPROPERTY()
	TObjectPtr<UInputAction> IA_Pause;

	bool bPaused = false;
	FVector2D MoveAxis = FVector2D::ZeroVector;
	FVector2D LookAxis = FVector2D::ZeroVector;
	bool bFire = false;
	bool bADS = false;
	bool bSprint = false;
	bool bCrouch = false;
	bool bLeanL = false;
	bool bLeanR = false;
	void BindAll();
	void OnMove(const FInputActionValue& V);
	void OnLook(const FInputActionValue& V);
	void OnFire(const FInputActionValue& V);
	void OnFireUp(const FInputActionValue& V);
	void OnADS(const FInputActionValue& V);
	void OnADSUp(const FInputActionValue& V);
	void OnJump(const FInputActionValue& V);
	void OnCrouch(const FInputActionValue& V);
	void OnCrouchUp(const FInputActionValue& V);
	void OnSprint(const FInputActionValue& V);
	void OnSprintUp(const FInputActionValue& V);
	void OnInteract(const FInputActionValue& V);
	void OnReload(const FInputActionValue& V);
	void OnGrenade(const FInputActionValue& V);
	void OnHeal(const FInputActionValue& V);
	void OnLeanL(const FInputActionValue& V);
	void OnLeanLUp(const FInputActionValue& V);
	void OnLeanR(const FInputActionValue& V);
	void OnLeanRUp(const FInputActionValue& V);
	void OnLight(const FInputActionValue& V);
	void OnMap(const FInputActionValue& V);
	void OnInv(const FInputActionValue& V);
	void OnCut(const FInputActionValue& V);
	void OnMode(const FInputActionValue& V);
	void OnPing(const FInputActionValue& V);
	void OnSlot1(const FInputActionValue& V);
	void OnSlot2(const FInputActionValue& V);
	void OnSlot3(const FInputActionValue& V);
	void OnSlot4(const FInputActionValue& V);
	void OnPause(const FInputActionValue& V);
	AACCharacter* Mine() const;
	void PushInput();
};

UCLASS()
class AACGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AACGameMode();
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual APawn* SpawnDefaultPawnAtTransform_Implementation(AController* NewPlayer, const FTransform& SpawnTransform) override;

	void Deploy();
	void NotifyReady();
	void RestartMatch();

private:
	UPROPERTY()
	TObjectPtr<AACIsland> Island;
	bool bBotsSpawned = false;
	void SpawnBots();
	void TickZone(float DT);
	void TickWin();
	static const TCHAR* BotNames[24];
};

UCLASS()
class AACHUD : public AHUD
{
	GENERATED_BODY()
public:
	virtual void DrawHUD() override;

private:
	void Text(const FString& Line, float X, float Y, const FLinearColor& C, float Scale, bool bCenter = false);
	void HBar(float X, float Y, float W, float H, float Frac, const FLinearColor& Fill, const FLinearColor& Back);
	float S = 1.f;
};
