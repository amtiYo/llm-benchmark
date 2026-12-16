#include "ACVehicle.h"

#include "ACAssets.h"
#include "ACChar.h"
#include "ACWorld.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/StaticMeshComponent.h"

AACVehicle::AACVehicle()
{
	PrimaryActorTick.bCanEverTick = true;
	bFindCameraComponentWhenViewTarget = true;
	Hull = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Hull"));
	SetRootComponent(Hull);
	Hull->SetCollisionProfileName(TEXT("BlockAll"));
	Hull->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Cam = CreateDefaultSubobject<UCameraComponent>(TEXT("Cam"));
	Cam->SetupAttachment(Hull);
	Cam->SetRelativeLocation(FVector(40.f, 36.f, 120.f));
	Cam->bUsePawnControlRotation = true;
	Cam->SetFieldOfView(95.f);
}

UStaticMeshComponent* AACVehicle::AddMesh(const FString& Name, const FVector& Loc, const FRotator& Rot, const FVector& Scale, bool bCollide)
{
	UACAssets* Assets = UACAssets::Get(this);
	UStaticMeshComponent* M = NewObject<UStaticMeshComponent>(this);
	if (Assets)
	{
		M->SetStaticMesh(Assets->GetMesh(Name, bCollide));
	}
	M->SetupAttachment(Hull);
	M->RegisterComponent();
	M->SetRelativeLocation(Loc);
	M->SetRelativeRotation(Rot);
	M->SetRelativeScale3D(Scale);
	M->SetCollisionEnabled(bCollide ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	M->SetCastShadow(true);
	return M;
}

void AACVehicle::Init(EACVehicle InKind, float Yaw)
{
	Kind = InKind;
	SetActorRotation(FRotator(0.f, Yaw, 0.f));
	UACAssets* Assets = UACAssets::Get(this);
	if (!Assets)
	{
		return;
	}
	if (Kind == EACVehicle::Truck)
	{
		HP = 900.f;
		Hull->SetStaticMesh(Assets->GetMesh(TEXT("SM_Truck"), true));
		const FVector Off[4] = {{150, 85, -20}, {150, -85, -20}, {-150, 85, -20}, {-150, -85, -20}};
		for (int32 i = 0; i < 4; ++i)
		{
			UStaticMeshComponent* W = AddMesh(TEXT("SM_Wheel"), Off[i], FRotator::ZeroRotator, FVector(1.f), false);
			Wheels.Add(W);
		}
		Engine = Assets->AttachLoop(TEXT("engine"), Hull, 0.15f);
		Cam->SetRelativeLocation(FVector(70.f, 42.f, 115.f));
	}
	else if (Kind == EACVehicle::Boat)
	{
		HP = 520.f;
		Hull->SetStaticMesh(Assets->GetMesh(TEXT("SM_Boat"), true));
		Engine = Assets->AttachLoop(TEXT("engine_boat"), Hull, 0.15f);
		Cam->SetRelativeLocation(FVector(40.f, 0.f, 150.f));
	}
	else
	{
		HP = 460.f;
		Fuel = 0.85f;
		Hull->SetStaticMesh(Assets->GetMesh(TEXT("SM_Heli"), true));
		ExtraA = AddMesh(TEXT("SM_Rotor"), FVector(0, 0, 180), FRotator::ZeroRotator, FVector(1), false);
		ExtraB = AddMesh(TEXT("SM_TailRotor"), FVector(-520, 0, 150), FRotator(90.f, 0.f, 0.f), FVector(1), false);
		Engine = Assets->AttachLoop(TEXT("heli"), Hull, 0.2f);
		Cam->bUsePawnControlRotation = false;
		Cam->SetRelativeLocation(FVector(90.f, 0.f, 90.f));
		Cam->SetRelativeRotation(FRotator(0.f, 0.f, 0.f));
	}
}

void AACVehicle::SetDriver(AACCharacter* Who)
{
	Driver = Who;
	if (Engine)
	{
		Engine->SetVolumeMultiplier(0.45f);
	}
}

void AACVehicle::ClearDriver()
{
	Driver = nullptr;
	if (Engine && Kind != EACVehicle::Heli)
	{
		Engine->SetVolumeMultiplier(0.f);
	}
}

FVector AACVehicle::SeatWorld() const
{
	return GetActorTransform().TransformPosition(Cam->GetRelativeLocation());
}

void AACVehicle::Blow()
{
	if (bBurning && BurnTime > 2.f)
	{
		return;
	}
	bBurning = true;
	if (AACIsland* Land = ACFindIsland(this))
	{
		Land->Explode(GetActorLocation(), Kind == EACVehicle::Heli ? 900.f : 700.f, 160.f, Driver.Get(), TEXT("Wreck"), true);
	}
	if (AACCharacter* Who = Driver.Get())
	{
		Who->LeaveVehicle();
		Who->ReceiveHit(90.f, nullptr, false, TEXT("Wreck"));
	}
	SetLifeSpan(0.2f);
}

void AACVehicle::Drive(float Throttle, float Steer, bool bBrake, float DT, const FRotator& Look)
{
	if (HP <= 0.f)
	{
		BurnTime += DT;
		if (!bBurning)
		{
			Blow();
		}
		return;
	}
	if (Fuel <= 0.f)
	{
		Throttle = 0.f;
	}
	else
	{
		Fuel -= DT * (Kind == EACVehicle::Heli ? 0.01f : 0.008f * FMath::Abs(Throttle));
	}
	AACIsland* Land = ACFindIsland(this);
	if (Engine)
	{
		Engine->SetVolumeMultiplier(Kind == EACVehicle::Heli ? 0.55f : 0.2f + FMath::Abs(Throttle) * 0.55f);
	}
	if (Kind == EACVehicle::Heli)
	{
		Collective = FMath::FInterpTo(Collective, 0.58f + Throttle * 0.4f, DT, 1.4f);
		Roll = FMath::FInterpTo(Roll, -Steer * 32.f, DT, 2.2f);
		FRotator Face = Look;
		Face.Pitch = FMath::Clamp(FRotator::NormalizeAxis(Look.Pitch), -55.f, 35.f);
		Face.Roll = Roll;
		SetActorRotation(Face);
		const float Up = Fuel > 0.f ? Collective * 2200.f - 980.f : -980.f;
		Vel.Z += Up * DT;
		Vel += GetActorForwardVector() * (-Face.Pitch / 40.f) * 1600.f * DT;
		Vel += GetActorRightVector() * (Roll / 28.f) * 900.f * DT;
		Vel *= (1.f - DT * 0.45f);
		if (Vel.Size() > 5000.f)
		{
			Vel = Vel.GetSafeNormal() * 5000.f;
		}
		FVector Next = GetActorLocation() + Vel * DT;
		const float Floor = Land ? Land->GroundZ(Next.X, Next.Y) + 160.f : 200.f;
		if (Next.Z < Floor)
		{
			const float Slam = -Vel.Z;
			Next.Z = Floor;
			Vel.Z = FMath::Max(0.f, Vel.Z);
			if (Slam > 900.f)
			{
				HP -= (Slam - 900.f) * 0.15f;
			}
		}
		SetActorLocation(Next);
		Rotor += DT * (900.f + Collective * 400.f);
		if (ExtraA)
		{
			ExtraA->SetRelativeRotation(FRotator(0.f, Rotor, 0.f));
		}
		if (ExtraB)
		{
			ExtraB->SetRelativeRotation(FRotator(Rotor * 1.6f, 0.f, 0.f));
		}
		return;
	}

	FRotator Face = GetActorRotation();
	const float Rate = Kind == EACVehicle::Boat ? 38.f : 62.f;
	const float Speed2D = Vel.Size2D();
	Face.Yaw += Steer * FMath::GetMappedRangeValueClamped(FVector2D(0.f, 1200.f), FVector2D(0.4f, 1.f), Speed2D) * Rate * (Throttle >= 0.f ? 1.f : -1.f) * DT;
	if (FMath::Abs(Throttle) < 0.05f)
	{
		Face.Yaw += Steer * 25.f * DT;
	}
	SetActorRotation(FRotator(0.f, Face.Yaw, 0.f));
	if (bBrake)
	{
		Vel *= FMath::Max(0.f, 1.f - DT * 2.8f);
	}
	const FVector Fwd = GetActorForwardVector();
	const float Accel = (Kind == EACVehicle::Boat ? 700.f : 1500.f) * Throttle;
	Vel += Fwd * Accel * DT;
	Vel.Z = 0.f;
	Vel *= (1.f - DT * (Kind == EACVehicle::Boat ? 0.45f : 0.28f));
	const float MaxS = Kind == EACVehicle::Boat ? 1700.f : 3300.f;
	if (Vel.Size2D() > MaxS)
	{
		Vel = Vel.GetSafeNormal2D() * MaxS;
	}
	FVector Next = GetActorLocation() + FVector(Vel.X, Vel.Y, 0.f) * DT;
	float Support = 0.f;
	int32 N = 0;
	const FVector Samples[4] = {{160, 80, 40}, {160, -80, 40}, {-150, 80, 40}, {-150, -80, 40}};
	for (int32 i = 0; i < 4; ++i)
	{
		const FVector P = GetActorTransform().TransformPosition(Samples[i]);
		float G = Land ? Land->GroundZ(P.X, P.Y) : 0.f;
		if (Kind == EACVehicle::Boat && Land)
		{
			G = Land->WaterAt(P.X, P.Y) - 30.f;
			if (!Land->IsDeepWater(P.X, P.Y) && Land->GroundZ(P.X, P.Y) > Land->WaterAt(P.X, P.Y) - 20.f)
			{
				Vel *= 0.9f;
			}
		}
		else if (GetWorld())
		{
			FHitResult Hit;
			FCollisionQueryParams Q(SCENE_QUERY_STAT(Susp), false, this);
			if (GetWorld()->LineTraceSingleByChannel(Hit, P + FVector(0, 0, 80), P - FVector(0, 0, 200), ECC_Visibility, Q))
			{
				G = Hit.ImpactPoint.Z;
			}
		}
		Support += G;
		++N;
		if (Wheels.IsValidIndex(i) && Wheels[i])
		{
			WheelSpin += Vel.Size2D() * DT * 0.02f;
			Wheels[i]->SetRelativeRotation(FRotator(WheelSpin, 0.f, 0.f));
		}
	}
	const float TargetZ = (N ? Support / N : GetActorLocation().Z) + (Kind == EACVehicle::Boat ? 20.f : 70.f);
	Next.Z = FMath::FInterpTo(GetActorLocation().Z, TargetZ, DT, Kind == EACVehicle::Boat ? 3.f : 8.f);
	if (Land && Kind == EACVehicle::Truck)
	{
		const float Ahead = Land->GroundZ(Next.X + Fwd.X * 200.f, Next.Y + Fwd.Y * 200.f);
		if (Ahead > GetActorLocation().Z + 140.f)
		{
			Vel *= 0.4f;
		}
	}
	SetActorLocation(Next);
}

void AACVehicle::Tick(float DT)
{
	Super::Tick(DT);
	if (HP <= 0.f && !bBurning)
	{
		Blow();
	}
	if (!Driver.IsValid() && Kind == EACVehicle::Heli)
	{
		const AACIsland* Land = ACFindIsland(this);
		const float Floor = Land ? Land->GroundZ(GetActorLocation().X, GetActorLocation().Y) + 80.f : 0.f;
		if (GetActorLocation().Z > Floor + 30.f)
		{
			Vel.Z -= 420.f * DT;
			Vel *= (1.f - DT * 0.3f);
			FVector Next = GetActorLocation() + Vel * DT;
			if (Next.Z < Floor)
			{
				Next.Z = Floor;
				Vel = FVector::ZeroVector;
			}
			SetActorLocation(Next);
		}
	}
}
