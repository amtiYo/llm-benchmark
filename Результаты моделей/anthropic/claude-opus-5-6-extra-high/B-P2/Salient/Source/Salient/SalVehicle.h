#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "SalWeapons.h"
#include "SalAnim.h"
#include "SalCombat.h"
#include "SalVehicle.generated.h"
class USalBody; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UAudioComponent; class USpotLightComponent;

enum class EVKind : uint8 { Car, Tank, Boat, Heli, Jet };
struct FSalVIn { float Fwd = 0, Right = 0, Up = 0, Roll = 0; bool bBrake = false, bFire = false, bFire2 = false, bFlare = false, bBoost = false; FRotator Aim = FRotator::ZeroRotator; };
struct FSalVWheel { FVector P; float R = 40, W = 30; bool bSteer = false, bLeft = false, bDrive = true; float Comp = 0, Spin = 0; bool bGnd = false; ESalSurface Surf = ESalSurface::Dirt; UStaticMeshComponent* M = nullptr; };
struct FSalVSeat { FName Role; FVector Eye, Exit; float Yaw = 0; int32 Gun = -1; TWeakObjectPtr<ASalSoldier> Who; };
/** a weapon of a vehicle */
struct FSalVGun { const TCHAR* Name = TEXT(""); EProj K = EProj::HMG; float RPM = 550, V0 = 89000, Dmg = 60, Spread = 0.12f; int32 Ammo = 400, Clip = 0, ClipMax = 0; float Reload = 0, RelT = 0, Next = 0; bool bTurret = true; int32 Port = 0; bool bAuto = true; FName Id; };
struct FSalVDef { FName Id; const TCHAR* Name; EVKind K; float Mass, HP, Armor; /*small arms factor*/ float Top, Acc, Turn, TurretRate; FName Body, Yaw, Pitch; };

UCLASS()
class ASalVehicle : public AActor
{
	GENERATED_BODY()
public:
	ASalVehicle(); virtual void Tick(float Dt) override; virtual void BeginPlay() override; virtual void EndPlay(const EEndPlayReason::Type R) override; bool Setup(FName Id); static ASalVehicle* Make(UWorld* W, FName Id, const FVector& P, float Yaw); static const TArray<ASalVehicle*>& All();
	const FSalVDef* D = nullptr; float HP = 100, StuckT = 0; bool bDead = false, bBurning = false; float BurnT = 0, DeadT = 0; TArray<FSalVSeat> Seats; TArray<FSalVGun> Guns; int32 Sel = 0; FSalVIn In; TArray<FSalVWheel> Wheels; FVector V = FVector::ZeroVector, Om = FVector::ZeroVector; float Throttle = 0, Rotor = 0, RotorA = 0, Rpm = 0; bool bAir = false; int32 Flares = 0; float FlareT = -100, SmokeCd = 0; float TurYaw = 0, GunPitch = 0, Recoil = 0; float AliveNoise = 0; TWeakObjectPtr<ASalVehicle> Lock; float LockA = 0; TWeakObjectPtr<ASalSoldier> LastBy; float Alt = 0; bool bLights = false; float Idle = 0; bool bParked = false; float Crash = 0; float Warn = 0; bool bIncoming = false;
	ASalSoldier* Driver() const { return Seats.Num() ? Seats[0].Who.Get() : nullptr; } int32 FreeSeat() const; int32 Crew() const; bool Enemy(const ASalSoldier* S) const { return Crew() > 0 && Driver() != S; } bool Enter(ASalSoldier* S, int32 Seat = -1); void OnLeft(ASalSoldier* S, int32 Seat); void Swap(ASalSoldier* S, int32 To);
	FVector EyePos(int32 S) const; FVector ExitPos(int32 S, const ASalSoldier* W) const; FVector Velocity() const { return V; } void SeatPose(ASalSoldier* S, int32 Seat, FSalAnimIn& I); FVector Center() const; float Radius() const { return Rad; } FVector MuzzleP(int32 G) const; FVector MuzzleD(int32 G) const; FVector AimPoint() const; bool HasGun(int32 Seat) const { return Seat == 0 || (Seats.IsValidIndex(Seat) && Seats[Seat].Gun >= 0); }
	void Hit(float Dmg, const FVector& P, const FVector& Dir, ASalSoldier* By, FName With, bool bBlast, float Pen); void Wreck(ASalSoldier* By, FName With); void Wake(); void Park(); void Impulse(const FVector& P, const FVector& J);
	UPROPERTY() TObjectPtr<USalBody> Phys; UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh; UPROPERTY() TObjectPtr<UStaticMeshComponent> Yaw; UPROPERTY() TObjectPtr<UStaticMeshComponent> Pit; UPROPERTY() TObjectPtr<UStaticMeshComponent> Rot; UPROPERTY() TObjectPtr<UStaticMeshComponent> Blur; UPROPERTY() TObjectPtr<UStaticMeshComponent> Tail; UPROPERTY() TObjectPtr<UStaticMeshComponent> Steer; UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Links; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Parts; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Extra; void Vis(int32 i, bool b); FBox LBox = FBox(ForceInit); FVector LocalOf(const FVector& W) const { return GetActorTransform().InverseTransformPosition(W); }
private:
	void Forces(float Dt); void Ground(float Dt); void Boat(float Dt); void Heli(float Dt); void Jet(float Dt); void Aim(float Dt); void Fire(float Dt); void Shoot(FSalVGun& G, int32 i); void Visual(float Dt); void Sound(float Dt); void Bump(float Dt); void AddF(const FVector& F, const FVector& P); void AddT(const FVector& AngAcc); UStaticMeshComponent* Part(FName M, USceneComponent* P, const FVector& L);
	TSharedPtr<class FJsonObject> M; float Rad = 300, Mass = 1000; FVector TurP = FVector::ZeroVector, GunP = FVector::ZeroVector, MuzP = FVector(120, 0, 0), CoaxP = FVector::ZeroVector, RotP, TailP, TailAx = FVector(0, 1, 0), SteerP, SteerAx = FVector(1, 0, 0); FVector2D PitLim = FVector2D(-10, 40), YawLim = FVector2D(-180, 180); float YawBase = 0; TArray<FVector> Rockets, Missiles, Bombs, Exh, Buoy, Lamps; TArray<FVector2D> Track; TArray<float> TrackD; float TrackL = 0, TrackY = 140, LinkP = 16, TkL = 0, TkR = 0; FVector FixMuz = FVector::ZeroVector; bool bFixed = false; float SteerA = 0; FVector Com = FVector::ZeroVector; TArray<float> EngY; struct FSurfC { UStaticMeshComponent* C; FVector Ax; float Max; uint8 K; }; TArray<FSurfC> Ctl; float Ang[3] = {}; UStaticMeshComponent* GearM = nullptr; float GearT = 0;
	UPROPERTY() TArray<TObjectPtr<UAudioComponent>> Snd; int32 EmSmoke = 0, EmFire = 0; float DustT = 0, WashT = 0; UPROPERTY() TArray<TObjectPtr<USpotLightComponent>> Lt; float Settled = 0; float GauT = 0; float LastFx = 0; float TickAcc = 0; FVector PrevV = FVector::ZeroVector; UPROPERTY() TObjectPtr<UAudioComponent> TurSnd; float LastShot = -10;
};
