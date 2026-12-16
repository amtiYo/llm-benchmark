#include "ACAssets.h"

#include "ACMath.h"
#include "ACTypes.h"
#include "Components/AudioComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "HAL/FileManager.h"
#include "ImageUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MeshDescription.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundWaveProcedural.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshOperations.h"

namespace
{
	struct FReader
	{
		const uint8* Data = nullptr;
		int64 Size = 0;
		int64 At = 0;
		bool Ok = true;

		void Bytes(void* Dst, int64 N)
		{
			if (!Ok || At + N > Size)
			{
				Ok = false;
				if (Dst && N > 0)
				{
					FMemory::Memzero(Dst, N);
				}
				return;
			}
			FMemory::Memcpy(Dst, Data + At, N);
			At += N;
		}

		template <typename T>
		T Pod()
		{
			T V{};
			Bytes(&V, sizeof(T));
			return V;
		}

		FString Name32()
		{
			char Buf[32];
			Bytes(Buf, 32);
			Buf[31] = 0;
			return FString(UTF8_TO_TCHAR(Buf));
		}
	};

	FPolygonGroupID Group(FMeshDescription& MD, FStaticMeshAttributes& Attrs, TMap<FName, FPolygonGroupID>& Groups, FName Slot)
	{
		if (const FPolygonGroupID* Found = Groups.Find(Slot))
		{
			return *Found;
		}
		const FPolygonGroupID Id = MD.CreatePolygonGroup();
		Attrs.GetPolygonGroupMaterialSlotNames()[Id] = Slot;
		Groups.Add(Slot, Id);
		return Id;
	}

	void AddCube(FMeshDescription& MD, FStaticMeshAttributes& Attrs, TMap<FName, FPolygonGroupID>& Groups,
		const FVector& Center, const FVector& Half, const FQuat& Rot, FName Slot)
	{
		const FVector3f C[8] = {
			FVector3f(Half.X, -Half.Y, Half.Z), FVector3f(Half.X, Half.Y, Half.Z), FVector3f(-Half.X, Half.Y, Half.Z), FVector3f(-Half.X, -Half.Y, Half.Z),
			FVector3f(-Half.X, Half.Y, -Half.Z), FVector3f(-Half.X, -Half.Y, -Half.Z), FVector3f(Half.X, -Half.Y, -Half.Z), FVector3f(Half.X, Half.Y, -Half.Z)
		};
		const FPolygonGroupID PG = Group(MD, Attrs, Groups, Slot);
		auto Positions = Attrs.GetVertexPositions();
		auto Normals = Attrs.GetVertexInstanceNormals();
		auto Tangents = Attrs.GetVertexInstanceTangents();
		auto Signs = Attrs.GetVertexInstanceBinormalSigns();
		auto UVs = Attrs.GetVertexInstanceUVs();
		auto Colors = Attrs.GetVertexInstanceColors();
		if (UVs.GetNumChannels() < 1)
		{
			UVs.SetNumChannels(1);
		}

		auto Corner = [&](int32 Index) -> FVertexInstanceID
		{
			const FVector Local(C[Index].X, C[Index].Y, C[Index].Z);
			const FVector World = Center + Rot.RotateVector(Local);
			const FVertexID V = MD.CreateVertex();
			Positions[V] = FVector3f(World);
			const FVertexInstanceID I = MD.CreateVertexInstance(V);
			UVs.Set(I, 0, FVector2f(Local.Y / 50.f, Local.Z / 50.f));
			Colors[I] = FVector4f(1, 1, 1, 1);
			Tangents[I] = FVector3f(1, 0, 0);
			Signs[I] = 1.f;
			Normals[I] = FVector3f(0, 0, 1);
			return I;
		};

		auto Face = [&](int32 A, int32 B, int32 C, int32 D)
		{
			const FVertexInstanceID I0 = Corner(A);
			const FVertexInstanceID I1 = Corner(B);
			const FVertexInstanceID I2 = Corner(C);
			const FVertexInstanceID I3 = Corner(D);
			FVertexInstanceID T0[3] = {I0, I1, I2};
			FVertexInstanceID T1[3] = {I0, I2, I3};
			MD.CreateTriangle(PG, MakeArrayView(T0));
			MD.CreateTriangle(PG, MakeArrayView(T1));
		};

		Face(0, 1, 7, 6);
		Face(2, 3, 5, 4);
		Face(1, 2, 4, 7);
		Face(3, 0, 6, 5);
		Face(1, 0, 3, 2);
		Face(6, 7, 4, 5);
	}

	UStaticMesh* CommitMesh(UObject* Outer, FMeshDescription& MD, const TMap<FName, FPolygonGroupID>& Groups, UACAssets* Assets, bool bCollision)
	{
		FStaticMeshOperations::ComputeTriangleTangentsAndNormals(MD);
		FStaticMeshOperations::ComputeTangentsAndNormals(MD, EComputeNTBsFlags::Normals | EComputeNTBsFlags::Tangents);
		UStaticMesh* Mesh = NewObject<UStaticMesh>(Outer, NAME_None, RF_Transient);
		TArray<FStaticMaterial> Mats;
		Mats.SetNum(FMath::Max(Groups.Num(), 1));
		for (const TPair<FName, FPolygonGroupID>& Pair : Groups)
		{
			FStaticMaterial Mat;
			Mat.MaterialSlotName = Pair.Key;
			Mat.ImportedMaterialSlotName = Pair.Key;
			Mat.MaterialInterface = Assets->Resolve(Pair.Key);
			const int32 Slot = Pair.Value.GetValue();
			if (Mats.IsValidIndex(Slot))
			{
				Mats[Slot] = Mat;
			}
		}
		if (Mats.Num() == 0)
		{
			FStaticMaterial Mat;
			Mat.MaterialSlotName = TEXT("Body");
			Mat.MaterialInterface = Assets->Resolve(TEXT("Body"));
			Mats.Add(Mat);
		}
		Mesh->SetStaticMaterials(Mats);
		Mesh->bAllowCPUAccess = true;
		UStaticMesh::FBuildMeshDescriptionsParams Params;
		Params.bFastBuild = true;
		Params.bCommitMeshDescription = false;
		Params.bBuildSimpleCollision = bCollision;
		TArray<const FMeshDescription*> Descs;
		Descs.Add(&MD);
		Mesh->BuildFromMeshDescriptions(Descs, Params);
		return Mesh;
	}
}

void FACSkinnedMesh::BuildInvBind()
{
	InvBind.SetNum(Bones.Num());
	TArray<FTransform> Global;
	Global.SetNum(Bones.Num());
	for (int32 i = 0; i < Bones.Num(); ++i)
	{
		const FTransform Local(Bones[i].RestRot, Bones[i].RestPos);
		Global[i] = Bones[i].Parent >= 0 ? Local * Global[Bones[i].Parent] : Local;
		InvBind[i] = Global[i].Inverse();
	}
}

bool FACSkinnedMesh::Sample(FName AnimName, float Time, bool bLoop, TArray<FTransform>& OutLocal) const
{
	const FACAnim* Anim = Anims.Find(AnimName);
	if (!Anim || Anim->Frames <= 0 || Bones.Num() == 0)
	{
		return false;
	}
	const int32 BoneCount = Bones.Num();
	OutLocal.SetNum(BoneCount);
	float Frame = Time * Anim->FPS;
	if (bLoop && Anim->Frames > 1)
	{
		Frame = FMath::Fmod(Frame, float(Anim->Frames));
		if (Frame < 0.f)
		{
			Frame += Anim->Frames;
		}
	}
	else
	{
		Frame = FMath::Clamp(Frame, 0.f, float(Anim->Frames - 1));
	}
	const int32 F0 = FMath::Clamp(FMath::FloorToInt(Frame), 0, Anim->Frames - 1);
	const int32 F1 = bLoop ? (F0 + 1) % Anim->Frames : FMath::Min(F0 + 1, Anim->Frames - 1);
	const float A = Frame - FMath::FloorToFloat(Frame);
	for (int32 i = 0; i < BoneCount; ++i)
	{
		const int32 I0 = F0 * BoneCount + i;
		const int32 I1 = F1 * BoneCount + i;
		if (!Anim->Pos.IsValidIndex(I0) || !Anim->Pos.IsValidIndex(I1))
		{
			OutLocal[i] = FTransform(Bones[i].RestRot, Bones[i].RestPos);
			continue;
		}
		FTransform T;
		T.SetLocation(FMath::Lerp(Anim->Pos[I0], Anim->Pos[I1], A));
		T.SetRotation(FQuat::Slerp(Anim->Rot[I0], Anim->Rot[I1], A).GetNormalized());
		T.SetScale3D(FVector::OneVector);
		OutLocal[i] = T;
	}
	return true;
}

UACSkinnedComponent::UACSkinnedComponent(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	PrimaryComponentTick.bCanEverTick = true;
	bWantsInitializeComponent = true;
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetCastShadow(true);
	bCastDynamicShadow = true;
}

void UACSkinnedComponent::UseMesh(const FACSkinnedMesh* InMesh)
{
	Mesh = InMesh;
	bReady = false;
	Secs.Reset();
	ClearAllMeshSections();
	if (!Mesh || Mesh->Verts.Num() == 0)
	{
		return;
	}
	Local.SetNum(Mesh->Bones.Num());
	Global.SetNum(Mesh->Bones.Num());
	SkinnedPos.SetNum(Mesh->Verts.Num());
	SkinnedNorm.SetNum(Mesh->Verts.Num());
	for (const FACSkinnedSection& S : Mesh->Sections)
	{
		FSec Sec;
		Sec.Mat = S.Name;
		for (int32 n = 0; n < S.IndexCount; n += 3)
		{
			const int32 Base = S.FirstIndex + n;
			if (Base + 2 >= Mesh->Indices.Num())
			{
				break;
			}
			for (int32 k = 0; k < 3; ++k)
			{
				const int32 Src = int32(Mesh->Indices[Base + k]);
				int32 LocalIndex = Sec.Source.Find(Src);
				if (LocalIndex == INDEX_NONE)
				{
					LocalIndex = Sec.Source.Add(Src);
					const FACSkinnedVert& V = Mesh->Verts[Src];
					Sec.Pos.Add(V.Pos);
					Sec.Norm.Add(V.Normal);
					Sec.UV.Add(V.UV);
					Sec.Color.Add(FLinearColor::White);
					Sec.Tan.Add(FProcMeshTangent(1, 0, 0));
				}
				Sec.Tris.Add(LocalIndex);
			}
		}
		const int32 SectionIndex = Secs.Num();
		CreateMeshSection_LinearColor(SectionIndex, Sec.Pos, Sec.Tris, Sec.Norm, Sec.UV, Sec.Color, Sec.Tan, false);
		if (UACAssets* Assets = UACAssets::Get(this))
		{
			SetMaterial(SectionIndex, Assets->Resolve(Sec.Mat));
		}
		Secs.Add(MoveTemp(Sec));
	}
	bReady = Secs.Num() > 0;
}

void UACSkinnedComponent::SetLocomotion(float SpeedCm, bool bCrouch, bool bAir, float AimYaw, float AimPitch, float DT, bool bDead)
{
	if (!bReady || !Mesh)
	{
		return;
	}
	APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	float Dist = 0.f;
	if (PC)
	{
		FVector Cam;
		FRotator Rot;
		PC->GetPlayerViewPoint(Cam, Rot);
		Dist = FVector::Dist(Cam, GetComponentLocation());
	}
	if (Dist > 16000.f)
	{
		SetVisibility(false, true);
		return;
	}
	SetVisibility(true, true);
	const float Step = Dist > 8000.f ? 0.1f : (Dist > 3500.f ? 0.05f : 0.f);
	Accum += DT;
	if (Step > 0.f && Accum < Step)
	{
		return;
	}
	const float Used = Step > 0.f ? Accum : DT;
	Accum = 0.f;
	Skin(Used, SpeedCm, bCrouch, bAir, AimYaw, AimPitch, bDead);
}

FTransform UACSkinnedComponent::BoneWorld(FName Name) const
{
	if (!Mesh)
	{
		return GetComponentTransform();
	}
	for (int32 i = 0; i < Mesh->Bones.Num(); ++i)
	{
		if (Mesh->Bones[i].Name == Name && Global.IsValidIndex(i))
		{
			return Global[i] * GetComponentTransform();
		}
	}
	return GetComponentTransform();
}

void UACSkinnedComponent::Skin(float DT, float Speed, bool bCrouch, bool bAir, float AimYaw, float AimPitch, bool bDead)
{
	Time += DT;
	FName Clip = TEXT("AN_Idle");
	bool bLoop = true;
	float Rate = 1.f;
	if (bDead)
	{
		Clip = TEXT("AN_Death");
		bLoop = false;
		Rate = 1.f;
	}
	else if (bAir)
	{
		Clip = TEXT("AN_Fall");
	}
	else if (bCrouch)
	{
		Clip = Speed > 80.f ? TEXT("AN_CrouchWalk") : TEXT("AN_CrouchIdle");
		Rate = FMath::Clamp(Speed / 220.f, 0.6f, 1.6f);
	}
	else if (Speed > 520.f)
	{
		Clip = TEXT("AN_Run");
		Rate = FMath::Clamp(Speed / 680.f, 0.75f, 1.4f);
	}
	else if (Speed > 80.f)
	{
		Clip = TEXT("AN_Walk");
		Rate = FMath::Clamp(Speed / 420.f, 0.7f, 1.5f);
	}
	if (!Mesh->Anims.Contains(Clip))
	{
		Clip = TEXT("AN_Idle");
	}
	if (!Mesh->Sample(Clip, Time * Rate, bLoop, Local))
	{
		for (int32 i = 0; i < Mesh->Bones.Num(); ++i)
		{
			Local[i] = FTransform(Mesh->Bones[i].RestRot, Mesh->Bones[i].RestPos);
		}
	}
	for (int32 i = 0; i < Mesh->Bones.Num(); ++i)
	{
		const FString N = Mesh->Bones[i].Name.ToString();
		float YawW = 0.f, PitchW = 0.f;
		if (N == TEXT("spine_03")) { YawW = 0.35f; PitchW = 0.55f; }
		else if (N == TEXT("spine_02")) { YawW = 0.2f; PitchW = 0.25f; }
		else if (N == TEXT("head")) { YawW = 0.45f; PitchW = 0.35f; }
		if (YawW != 0.f && !bDead)
		{
			const FQuat Aim = FRotator(AimPitch * PitchW, AimYaw * YawW, 0.f).Quaternion();
			Local[i].SetRotation((Aim * Local[i].GetRotation()).GetNormalized());
		}
		Global[i] = Mesh->Bones[i].Parent >= 0 && Global.IsValidIndex(Mesh->Bones[i].Parent)
			? Local[i] * Global[Mesh->Bones[i].Parent]
			: Local[i];
	}
	for (int32 v = 0; v < Mesh->Verts.Num(); ++v)
	{
		const FACSkinnedVert& V = Mesh->Verts[v];
		FVector P = FVector::ZeroVector;
		FVector N = FVector::ZeroVector;
		float WSum = 0.f;
		for (int32 k = 0; k < 4; ++k)
		{
			const float W = V.W[k] / 255.f;
			if (W <= 0.f || !Global.IsValidIndex(V.J[k]) || !Mesh->InvBind.IsValidIndex(V.J[k]))
			{
				continue;
			}
			const FTransform SkinX = Mesh->InvBind[V.J[k]] * Global[V.J[k]];
			P += SkinX.TransformPosition(V.Pos) * W;
			N += SkinX.TransformVectorNoScale(V.Normal) * W;
			WSum += W;
		}
		SkinnedPos[v] = WSum > 0.f ? P : V.Pos;
		SkinnedNorm[v] = N.GetSafeNormal();
		if (SkinnedNorm[v].IsNearlyZero())
		{
			SkinnedNorm[v] = V.Normal;
		}
	}
	for (int32 s = 0; s < Secs.Num(); ++s)
	{
		FSec& Sec = Secs[s];
		for (int32 i = 0; i < Sec.Source.Num(); ++i)
		{
			const int32 Src = Sec.Source[i];
			Sec.Pos[i] = SkinnedPos[Src];
			Sec.Norm[i] = SkinnedNorm[Src];
			const FVector T = FVector::CrossProduct(FVector::UpVector, Sec.Norm[i]).GetSafeNormal();
			Sec.Tan[i] = FProcMeshTangent(T.IsNearlyZero() ? FVector::ForwardVector : T, false);
		}
		UpdateMeshSection_LinearColor(s, Sec.Pos, Sec.Norm, Sec.UV, Sec.Color, Sec.Tan);
	}
}

void UACAssets::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	MDefault = UMaterial::GetDefaultMaterial(EMaterialDomain::MD_Surface);
	MMaster = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_Master.M_Master"));
	MTerrain = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_Terrain.M_Terrain"));
	MWater = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_Water.M_Water"));
	MFoliage = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_Foliage.M_Foliage"));
	MGlass = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_Glass.M_Glass"));
	MEmissive = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_Emissive.M_Emissive"));
	MZone = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Materials/M_Zone.M_Zone"));
	if (!MMaster) MMaster = MDefault;
	if (!MTerrain) MTerrain = MDefault;
	if (!MWater) MWater = MDefault;
	if (!MFoliage) MFoliage = MDefault;
	if (!MGlass) MGlass = MDefault;
	if (!MEmissive) MEmissive = MDefault;
	if (!MZone) MZone = MDefault;

	auto MakeAtten = [this](float Inner, float Falloff, float LPFMin, float LPFMax)
	{
		USoundAttenuation* A = NewObject<USoundAttenuation>(this);
		A->Attenuation.bAttenuate = true;
		A->Attenuation.bSpatialize = true;
		A->Attenuation.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
		A->Attenuation.AttenuationShapeExtents = FVector(Inner, 0, 0);
		A->Attenuation.FalloffDistance = Falloff;
		A->Attenuation.bAttenuateWithLPF = true;
		A->Attenuation.LPFRadiusMin = LPFMin;
		A->Attenuation.LPFRadiusMax = LPFMax;
		A->Attenuation.LPFFrequencyAtMin = 18000.f;
		A->Attenuation.LPFFrequencyAtMax = 1400.f;
		return A;
	};
	AttenClose = MakeAtten(120.f, 2200.f, 400.f, 2000.f);
	AttenGun = MakeAtten(500.f, 16000.f, 2500.f, 14000.f);
	AttenFar = MakeAtten(800.f, 45000.f, 4000.f, 30000.f);

	CamoTex = MakeCamo();
	WeaponFlat = MakeSolidTex(4, FColor(214, 214, 210, 255));
	LeafTex = MakeLeaf();
	ScopeTex = MakeScope();
	LoadTextures();
	LoadWaves();
	UE_LOG(LogAshen, Log, TEXT("Assets ready. Textures %d, sounds %d"), Textures.Num(), Waves.Num());
}

UACAssets* UACAssets::Get(const UObject* Context)
{
	if (!GEngine || !Context)
	{
		return nullptr;
	}
	const UWorld* World = GEngine->GetWorldFromContextObject(Context, EGetWorldErrorMode::ReturnNull);
	if (!World || !World->GetGameInstance())
	{
		return nullptr;
	}
	return World->GetGameInstance()->GetSubsystem<UACAssets>();
}

UTexture2D* UACAssets::MakeSolidTex(int32 N, FColor Color)
{
	UTexture2D* Tex = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8);
	if (!Tex || !Tex->GetPlatformData() || Tex->GetPlatformData()->Mips.Num() == 0)
	{
		return Tex;
	}
	FColor* P = static_cast<FColor*>(Tex->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 i = 0; i < N * N; ++i)
	{
		P[i] = Color;
	}
	Tex->GetPlatformData()->Mips[0].BulkData.Unlock();
	Tex->SRGB = true;
	Tex->UpdateResource();
	return Tex;
}

UTexture2D* UACAssets::MakeCamo()
{
	const int32 N = 256;
	UTexture2D* Tex = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8);
	if (!Tex || !Tex->GetPlatformData())
	{
		return Tex;
	}
	FColor* P = static_cast<FColor*>(Tex->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 Y = 0; Y < N; ++Y)
	{
		for (int32 X = 0; X < N; ++X)
		{
			const float A = AC::FBM(X * 0.03f, Y * 0.03f, 4, 3);
			const float B = AC::FBM(X * 0.08f + 20.f, Y * 0.08f, 3, 9);
			FColor C(78, 84, 52);
			if (A > 0.62f) C = FColor(92, 78, 48);
			else if (A < 0.38f) C = FColor(48, 52, 32);
			if (B > 0.7f) C = FColor(112, 96, 64);
			P[Y * N + X] = C;
		}
	}
	Tex->GetPlatformData()->Mips[0].BulkData.Unlock();
	Tex->SRGB = true;
	Tex->AddressX = TA_Wrap;
	Tex->AddressY = TA_Wrap;
	Tex->UpdateResource();
	return Tex;
}

UTexture2D* UACAssets::MakeLeaf()
{
	// Tree UVs are about a metre per unit and used to sample a single clamped leaf,
	// which punched the canopy down to a speck. This tiles as solid foliage.
	const int32 N = 128;
	UTexture2D* Tex = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8);
	if (!Tex || !Tex->GetPlatformData())
	{
		return Tex;
	}
	FColor* P = static_cast<FColor*>(Tex->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 Y = 0; Y < N; ++Y)
	{
		for (int32 X = 0; X < N; ++X)
		{
			const float Broad = AC::FBM(X * 0.05f, Y * 0.05f, 4, 2);
			const float Fine = AC::FBM(X * 0.18f + 9.f, Y * 0.18f, 3, 6);
			const float Shade = FMath::Clamp(0.25f + Broad * 0.55f + Fine * 0.2f, 0.f, 1.f);
			const uint8 G = uint8(28 + Shade * 58.f);
			const uint8 R = uint8(G * (0.28f + Fine * 0.12f));
			const uint8 B = uint8(G * 0.18f);
			P[Y * N + X] = FColor(R, G, B, 255);
		}
	}
	Tex->GetPlatformData()->Mips[0].BulkData.Unlock();
	Tex->SRGB = true;
	Tex->AddressX = TA_Wrap;
	Tex->AddressY = TA_Wrap;
	Tex->Filter = TF_Trilinear;
	Tex->UpdateResource();
	return Tex;
}

UTexture2D* UACAssets::MakeScope()
{
	const int32 N = 512;
	UTexture2D* Tex = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8);
	if (!Tex || !Tex->GetPlatformData())
	{
		return Tex;
	}
	FColor* P = static_cast<FColor*>(Tex->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
	for (int32 Y = 0; Y < N; ++Y)
	{
		for (int32 X = 0; X < N; ++X)
		{
			const float U = (X + 0.5f) / N * 2.f - 1.f;
			const float V = (Y + 0.5f) / N * 2.f - 1.f;
			const float R = FMath::Sqrt(U * U + V * V);
			float A = FMath::SmoothStep(0.42f, 0.50f, R);
			if (R > 0.98f) A = 1.f;
			const bool Ring = R > 0.40f && R < 0.43f;
			const bool Mark = (FMath::Abs(U) < 0.004f && R < 0.40f) || (FMath::Abs(V) < 0.004f && R < 0.40f);
			FColor C(0, 0, 0, uint8(A * 255));
			if (Ring || Mark)
			{
				C = FColor(8, 8, 8, 220);
			}
			if (R < 0.40f && !Mark)
			{
				C.A = 0;
			}
			P[Y * N + X] = C;
		}
	}
	Tex->GetPlatformData()->Mips[0].BulkData.Unlock();
	Tex->SRGB = false;
	Tex->UpdateResource();
	return Tex;
}

void UACAssets::LoadTextures()
{
	const FString Dir = FPaths::ProjectContentDir() / TEXT("Raw/Textures");
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(Dir / TEXT("*.jpg")), true, false);
	TArray<FString> Pngs;
	IFileManager::Get().FindFiles(Pngs, *(Dir / TEXT("*.png")), true, false);
	Files.Append(Pngs);
	for (const FString& File : Files)
	{
		const FString Full = Dir / File;
		UTexture2D* Tex = FImageUtils::ImportFileAsTexture2D(Full);
		if (!Tex)
		{
			continue;
		}
		const FString Key = FPaths::GetBaseFilename(File);
		const bool bNormal = Key.Contains(TEXT("nor"));
		const bool bData = bNormal || Key.Contains(TEXT("rough")) || Key.Contains(TEXT("ao"));
		Tex->SRGB = !bData;
		Tex->CompressionSettings = bNormal ? TC_Normalmap : (bData ? TC_Grayscale : TC_Default);
		Tex->AddressX = TA_Wrap;
		Tex->AddressY = TA_Wrap;
		if (bNormal && Tex->GetPlatformData() && Tex->GetPlatformData()->Mips.Num())
		{
			FColor* Pixels = static_cast<FColor*>(Tex->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE));
			const int32 Count = Tex->GetSizeX() * Tex->GetSizeY();
			for (int32 i = 0; i < Count; ++i)
			{
				Pixels[i].G = 255 - Pixels[i].G;
			}
			Tex->GetPlatformData()->Mips[0].BulkData.Unlock();
		}
		Tex->UpdateResource();
		Textures.Add(Key, Tex);
	}
}

UTexture2D* UACAssets::TextureNamed(const FString& Name) const
{
	if (const TObjectPtr<UTexture2D>* Found = Textures.Find(Name))
	{
		return Found->Get();
	}
	return nullptr;
}

void UACAssets::LoadWaves()
{
	const FString Dir = FPaths::ProjectContentDir() / TEXT("Raw/Audio");
	TArray<FString> Files;
	IFileManager::Get().FindFiles(Files, *(Dir / TEXT("*.wav")), true, false);
	for (const FString& File : Files)
	{
		TArray<uint8> Raw;
		if (!FFileHelper::LoadFileToArray(Raw, *(Dir / File)) || Raw.Num() < 44)
		{
			continue;
		}
		int32 DataAt = 12;
		int32 Rate = 48000;
		int32 Channels = 1;
		int32 Bits = 16;
		int32 DataSize = 0;
		int32 DataStart = 0;
		while (DataAt + 8 <= Raw.Num())
		{
			const uint32 Id = *reinterpret_cast<const uint32*>(&Raw[DataAt]);
			const int32 Sz = *reinterpret_cast<const int32*>(&Raw[DataAt + 4]);
			if (Id == *reinterpret_cast<const uint32*>("fmt ") && DataAt + 8 + 16 <= Raw.Num())
			{
				Channels = *reinterpret_cast<const uint16*>(&Raw[DataAt + 10]);
				Rate = *reinterpret_cast<const int32*>(&Raw[DataAt + 12]);
				Bits = *reinterpret_cast<const uint16*>(&Raw[DataAt + 22]);
			}
			else if (Id == *reinterpret_cast<const uint32*>("data"))
			{
				DataStart = DataAt + 8;
				DataSize = Sz;
				break;
			}
			DataAt += 8 + Sz + (Sz & 1);
		}
		if (Bits != 16 || Channels != 1 || DataStart <= 0 || DataStart + DataSize > Raw.Num())
		{
			continue;
		}
		TArray<uint8> PCM;
		PCM.Append(Raw.GetData() + DataStart, DataSize);
		Waves.Add(FPaths::GetBaseFilename(File), MoveTemp(PCM));
	}
}

USoundWaveProcedural* UACAssets::MakeWave(const FString& Name, bool bLoop)
{
	const TArray<uint8>* PCM = Waves.Find(Name);
	if (!PCM || PCM->Num() == 0)
	{
		return nullptr;
	}
	USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>(GetTransientPackage());
	Wave->SetSampleRate(48000);
	Wave->NumChannels = 1;
	Wave->SampleByteSize = 2;
	Wave->Duration = bLoop ? 100000.f : (PCM->Num() / 2.f / 48000.f);
	Wave->bLooping = false;
	Wave->SoundGroup = SOUNDGROUP_Effects;
	Wave->QueueAudio(PCM->GetData(), PCM->Num());
	if (bLoop)
	{
		TSharedPtr<TArray<uint8>> Hold = MakeShared<TArray<uint8>>(*PCM);
		LoopBuffers.Add(Hold);
		Wave->OnSoundWaveProceduralUnderflow.BindLambda([Hold](USoundWaveProcedural* W, int32)
		{
			if (W && Hold.IsValid() && Hold->Num())
			{
				W->QueueAudio(Hold->GetData(), Hold->Num());
			}
		});
	}
	return Wave;
}

void UACAssets::PlayAt(const FString& Name, const FVector& Loc, float Volume, float Pitch, float Range)
{
	if (!GetWorld())
	{
		return;
	}
	USoundWaveProcedural* Wave = MakeWave(Name, false);
	if (!Wave)
	{
		return;
	}
	USoundAttenuation* Atten = Range > 20000.f ? AttenFar : (Range > 4000.f ? AttenGun : AttenClose);
	UGameplayStatics::SpawnSoundAtLocation(GetWorld(), Wave, Loc, FRotator::ZeroRotator, Volume, Pitch, 0.f, Atten);
}

void UACAssets::Play2D(const FString& Name, float Volume, float Pitch)
{
	if (!GetWorld())
	{
		return;
	}
	if (USoundWaveProcedural* Wave = MakeWave(Name, false))
	{
		UGameplayStatics::SpawnSound2D(GetWorld(), Wave, Volume, Pitch);
	}
}

UAudioComponent* UACAssets::AttachLoop(const FString& Name, USceneComponent* Parent, float Volume)
{
	if (!Parent)
	{
		return nullptr;
	}
	USoundWaveProcedural* Wave = MakeWave(Name, true);
	if (!Wave)
	{
		return nullptr;
	}
	return UGameplayStatics::SpawnSoundAttached(Wave, Parent, NAME_None, FVector::ZeroVector, EAttachLocation::KeepRelativeOffset, false, Volume, 1.f, 0.f, AttenClose);
}

void UACSkinnedComponent::Paint(const FLinearColor& Tint)
{
	UACAssets* Assets = UACAssets::Get(this);
	if (!Assets)
	{
		return;
	}
	for (int32 i = 0; i < Secs.Num(); ++i)
	{
		SetMaterial(i, Assets->Resolve(Secs[i].Mat, Tint));
	}
}

UMaterialInterface* UACAssets::Resolve(FName Slot, const FLinearColor& Tint, float Metallic, float Rough, float UV)
{
	const FString S = Slot.ToString();
	if (S.Contains(TEXT("Foliage")) || S.Contains(TEXT("Leaf")))
	{
		if (MFoliage && MFoliage != MDefault)
		{
			if (const TObjectPtr<UMaterialInstanceDynamic>* Found = Solids.Find(TEXT("FoliageMID")))
			{
				return Found->Get();
			}
			UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(MFoliage, this);
			if (IsValid(LeafTex))
			{
				MID->SetTextureParameterValue(TEXT("Leaf"), LeafTex);
			}
			Solids.Add(TEXT("FoliageMID"), MID);
			return MID;
		}
		return MFoliage;
	}
	if (S.Contains(TEXT("Glass")))
	{
		return MGlass;
	}
	if (S.Contains(TEXT("Emissive")) || S.Contains(TEXT("Light")))
	{
		return MEmissive;
	}
	if (S.Contains(TEXT("Zone")))
	{
		return MZone;
	}
	if (!MMaster || MMaster == MDefault)
	{
		return MDefault;
	}
	const FString Key = FString::Printf(TEXT("%s_%s_%.2f"), *S, *Tint.ToString(), Metallic);
	if (TObjectPtr<UMaterialInstanceDynamic>* Found = Solids.Find(Key))
	{
		return Found->Get();
	}
	UMaterialInstanceDynamic* MID = UMaterialInstanceDynamic::Create(MMaster, this);
	auto SetTex = [&](const TCHAR* Param, const TCHAR* Name)
	{
		if (UTexture2D* T = TextureNamed(Name); IsValid(T))
		{
			MID->SetTextureParameterValue(Param, T);
		}
	};
	bool bFlat = false;
	FString Albedo = TEXT("concrete_diff");
	FString Normal = TEXT("concrete_nor_gl");
	FString RoughMap = TEXT("concrete_rough");
	float Met = Metallic;
	float Rg = Rough;
	FLinearColor UseTint = Tint;
	if (S.Contains(TEXT("Cloth")) || S.Contains(TEXT("Gear")) || S.Contains(TEXT("Skin")))
	{
		if (IsValid(CamoTex))
		{
			MID->SetTextureParameterValue(TEXT("BaseColor"), CamoTex);
		}
		SetTex(TEXT("Normal"), TEXT("fabric_nor_gl"));
		SetTex(TEXT("RoughnessMap"), TEXT("fabric_rough"));
		Met = 0.f;
		Rg = 0.72f;
		UseTint = S.Contains(TEXT("Skin")) ? FLinearColor(0.72f, 0.55f, 0.45f) : Tint;
	}
	else if (S.Contains(TEXT("Rubber")))
	{
		Albedo = TEXT("rubber_diff"); Normal = TEXT("rubber_nor_gl"); RoughMap = TEXT("rubber_rough");
		Met = 0.f; Rg = 0.85f; UseTint = FLinearColor(0.05f, 0.05f, 0.05f);
	}
	else if (S.Contains(TEXT("Wood")) || S.Contains(TEXT("Bark")))
	{
		Albedo = S.Contains(TEXT("Bark")) ? TEXT("bark_diff") : TEXT("wood_diff");
		Normal = S.Contains(TEXT("Bark")) ? TEXT("bark_nor_gl") : TEXT("wood_nor_gl");
		RoughMap = S.Contains(TEXT("Bark")) ? TEXT("bark_rough") : TEXT("wood_rough");
		Met = 0.f; Rg = 0.78f;
	}
	else if (S.Contains(TEXT("Rock")))
	{
		Albedo = TEXT("rock_diff"); Normal = TEXT("rock_nor_gl"); RoughMap = TEXT("rock_rough");
		Met = 0.f; Rg = 0.9f;
	}
	else if (S.Contains(TEXT("Concrete")))
	{
		Met = 0.f; Rg = 0.82f;
	}
	else if (S.Contains(TEXT("Bolt")) || S == TEXT("Body"))
	{
		// Photo maps turn a 20 cm pistol into a concrete slab. Flat steel lets the mesh read.
		bFlat = true;
		Met = 0.92f; Rg = 0.42f; UseTint = FLinearColor(0.2f, 0.21f, 0.22f);
	}
	else if (S.Contains(TEXT("Polymer")) || S.Contains(TEXT("Mag")))
	{
		bFlat = true;
		Met = 0.02f; Rg = 0.74f; UseTint = FLinearColor(0.07f, 0.07f, 0.065f);
	}
	else if (S.Contains(TEXT("Paint")))
	{
		Albedo = TEXT("paint_diff"); Normal = TEXT("paint_nor_gl"); RoughMap = TEXT("paint_rough");
		Met = 0.04f; Rg = 0.58f;
		if (UseTint.Equals(FLinearColor::White))
		{
			UseTint = FLinearColor(0.33f, 0.36f, 0.30f);
		}
	}
	else
	{
		Albedo = TEXT("metal_diff"); Normal = TEXT("metal_nor_gl"); RoughMap = TEXT("metal_rough");
		Met = 1.f; Rg = 0.38f; UseTint = Tint;
		if (S.Contains(TEXT("Rust")))
		{
			Albedo = TEXT("rust_diff"); Normal = TEXT("rust_nor_gl"); RoughMap = TEXT("rust_rough");
			Rg = 0.7f;
		}
	}
	if (bFlat && IsValid(WeaponFlat))
	{
		MID->SetTextureParameterValue(TEXT("BaseColor"), WeaponFlat);
	}
	else if (!S.Contains(TEXT("Cloth")) && !S.Contains(TEXT("Gear")) && !S.Contains(TEXT("Skin")))
	{
		SetTex(TEXT("BaseColor"), *Albedo);
		SetTex(TEXT("Normal"), *Normal);
		SetTex(TEXT("RoughnessMap"), *RoughMap);
	}
	MID->SetVectorParameterValue(TEXT("Tint"), UseTint);
	MID->SetScalarParameterValue(TEXT("Metallic"), Met);
	MID->SetScalarParameterValue(TEXT("RoughnessMul"), Rg);
	MID->SetScalarParameterValue(TEXT("UVScale"), UV);
	Solids.Add(Key, MID);
	return MID;
}

bool UACAssets::LoadAcmesh(const FString& Path, FACSkinnedMesh& Out) const
{
	TArray<uint8> Raw;
	if (!FFileHelper::LoadFileToArray(Raw, *Path) || Raw.Num() < 32)
	{
		return false;
	}
	FReader R{Raw.GetData(), Raw.Num()};
	char Magic[8];
	R.Bytes(Magic, 8);
	if (!R.Ok || FMemory::Memcmp(Magic, "ACMESH01", 8) != 0)
	{
		return false;
	}
	const uint32 Version = R.Pod<uint32>();
	const uint32 VertCount = R.Pod<uint32>();
	const uint32 IndexCount = R.Pod<uint32>();
	const uint32 SectionCount = R.Pod<uint32>();
	const uint32 BoneCount = R.Pod<uint32>();
	if (!R.Ok || Version != 1 || VertCount > 200000 || IndexCount > 800000)
	{
		return false;
	}
	Out = FACSkinnedMesh();
	Out.Verts.SetNum(VertCount);
	for (uint32 i = 0; i < VertCount; ++i)
	{
		float P[3], N[3], UV[2];
		R.Bytes(P, sizeof(P));
		R.Bytes(N, sizeof(N));
		R.Bytes(UV, sizeof(UV));
		uint8 RGBA[4], J[4], W[4];
		R.Bytes(RGBA, 4);
		R.Bytes(J, 4);
		R.Bytes(W, 4);
		FACSkinnedVert& V = Out.Verts[i];
		V.Pos = FVector(P[0], P[1], P[2]);
		V.Normal = FVector(N[0], N[1], N[2]);
		V.UV = FVector2D(UV[0], UV[1]);
		FMemory::Memcpy(V.J, J, 4);
		FMemory::Memcpy(V.W, W, 4);
	}
	Out.Indices.SetNum(IndexCount);
	for (uint32 i = 0; i < IndexCount; ++i)
	{
		Out.Indices[i] = R.Pod<uint32>();
	}
	for (uint32 i = 0; i < SectionCount; ++i)
	{
		FACSkinnedSection S;
		S.Name = FName(*R.Name32());
		S.FirstIndex = int32(R.Pod<uint32>());
		S.IndexCount = int32(R.Pod<uint32>());
		Out.Sections.Add(S);
	}
	for (uint32 i = 0; i < BoneCount; ++i)
	{
		FACBone B;
		B.Name = FName(*R.Name32());
		B.Parent = R.Pod<int32>();
		float Pos[3], Quat[4];
		R.Bytes(Pos, sizeof(Pos));
		R.Bytes(Quat, sizeof(Quat));
		B.RestPos = FVector(Pos[0], Pos[1], Pos[2]);
		// Exporter conjugates the axis-swap one turn too far; inverse puts joints on the mesh.
		B.RestRot = FQuat(-Quat[0], -Quat[1], -Quat[2], Quat[3]).GetNormalized();
		Out.Bones.Add(B);
	}
	if (!R.Ok)
	{
		return false;
	}
	Out.BuildInvBind();
	return Out.Verts.Num() > 0;
}

bool UACAssets::LoadAnim(const FString& Path, FACAnim& Out) const
{
	TArray<uint8> Raw;
	if (!FFileHelper::LoadFileToArray(Raw, *Path) || Raw.Num() < 64)
	{
		return false;
	}
	FReader R{Raw.GetData(), Raw.Num()};
	char Magic[8];
	R.Bytes(Magic, 8);
	if (!R.Ok || FMemory::Memcmp(Magic, "ACANIM01", 8) != 0)
	{
		return false;
	}
	R.Pod<uint32>();
	R.Name32();
	const uint32 Bones = R.Pod<uint32>();
	const uint32 Frames = R.Pod<uint32>();
	Out.FPS = R.Pod<float>();
	Out.Frames = int32(Frames);
	if (!R.Ok || Bones == 0 || Bones > 128 || Frames == 0 || Frames > 600)
	{
		return false;
	}
	for (uint32 i = 0; i < Bones; ++i)
	{
		R.Name32();
	}
	Out.Pos.SetNum(int32(Frames * Bones));
	Out.Rot.SetNum(int32(Frames * Bones));
	for (int32 i = 0; i < Out.Pos.Num(); ++i)
	{
		float P[3], Q[4];
		R.Bytes(P, sizeof(P));
		R.Bytes(Q, sizeof(Q));
		Out.Pos[i] = FVector(P[0], P[1], P[2]);
		Out.Rot[i] = FQuat(-Q[0], -Q[1], -Q[2], Q[3]).GetNormalized();
	}
	return R.Ok;
}

UStaticMesh* UACAssets::BuildStatic(const FACSkinnedMesh& Src, bool bCollision)
{
	FMeshDescription MD;
	FStaticMeshAttributes Attrs(MD);
	Attrs.Register();
	TMap<FName, FPolygonGroupID> Groups;
	auto Positions = Attrs.GetVertexPositions();
	auto Normals = Attrs.GetVertexInstanceNormals();
	auto Tangents = Attrs.GetVertexInstanceTangents();
	auto Signs = Attrs.GetVertexInstanceBinormalSigns();
	auto UVs = Attrs.GetVertexInstanceUVs();
	auto Colors = Attrs.GetVertexInstanceColors();
	UVs.SetNumChannels(1);
	for (const FACSkinnedSection& S : Src.Sections)
	{
		const FPolygonGroupID PG = Group(MD, Attrs, Groups, S.Name);
		for (int32 n = 0; n + 2 < S.IndexCount; n += 3)
		{
			FVertexInstanceID Ids[3];
			for (int32 k = 0; k < 3; ++k)
			{
				const uint32 Index = Src.Indices[S.FirstIndex + n + k];
				if (!Src.Verts.IsValidIndex(Index))
				{
					return nullptr;
				}
				const FACSkinnedVert& V = Src.Verts[Index];
				const FVertexID Vid = MD.CreateVertex();
				Positions[Vid] = FVector3f(V.Pos);
				Ids[k] = MD.CreateVertexInstance(Vid);
				Normals[Ids[k]] = FVector3f(V.Normal);
				UVs.Set(Ids[k], 0, FVector2f(V.UV));
				Colors[Ids[k]] = FVector4f(1, 1, 1, 1);
				FVector3f T = FVector3f::CrossProduct(FVector3f(0, 0, 1), FVector3f(V.Normal)).GetSafeNormal();
				if (T.IsNearlyZero())
				{
					T = FVector3f(1, 0, 0);
				}
				Tangents[Ids[k]] = T;
				Signs[Ids[k]] = 1.f;
			}
			MD.CreateTriangle(PG, MakeArrayView(Ids, 3));
		}
	}
	if (MD.Triangles().Num() == 0)
	{
		return nullptr;
	}
	return CommitMesh(this, MD, Groups, this, bCollision);
}

UStaticMesh* UACAssets::FallbackMesh(const FString& Name, bool bCollision)
{
	FMeshDescription MD;
	FStaticMeshAttributes Attrs(MD);
	Attrs.Register();
	Attrs.GetVertexInstanceUVs().SetNumChannels(1);
	TMap<FName, FPolygonGroupID> Groups;
	const FQuat Id = FQuat::Identity;
	auto Box = [&](FVector C, FVector H, FName Slot)
	{
		AddCube(MD, Attrs, Groups, C, H, Id, Slot);
	};
	if (Name.Contains(TEXT("Wheel")))
	{
		Box(FVector::ZeroVector, FVector(14.f, 42.f, 42.f), TEXT("Rubber"));
	}
	else if (Name.Contains(TEXT("Pine")) || Name.Contains(TEXT("Broad")) || Name.Contains(TEXT("Palm")))
	{
		Box(FVector(0, 0, 180), FVector(18, 18, 180), TEXT("Bark"));
		Box(FVector(0, 0, 520), FVector(160, 160, 220), TEXT("Foliage"));
		Box(FVector(0, 0, 760), FVector(110, 110, 140), TEXT("Foliage"));
	}
	else if (Name.Contains(TEXT("Bush")))
	{
		Box(FVector(0, 0, 50), FVector(70, 70, 50), TEXT("Foliage"));
	}
	else if (Name.Contains(TEXT("Grass")))
	{
		Box(FVector(0, 0, 45), FVector(4, 35, 45), TEXT("Foliage"));
	}
	else if (Name.Contains(TEXT("Rock")))
	{
		Box(FVector(0, 0, 50), FVector(90, 70, 50), TEXT("Rock"));
	}
	else if (Name.Contains(TEXT("Crate")))
	{
		Box(FVector(0, 0, 20), FVector(45, 28, 20), TEXT("Wood"));
	}
	else if (Name.Contains(TEXT("Barrel")))
	{
		Box(FVector(0, 0, 44), FVector(29, 29, 44), TEXT("Metal"));
	}
	else if (Name.Contains(TEXT("Sand")))
	{
		Box(FVector(0, 0, 28), FVector(80, 28, 28), TEXT("Cloth"));
	}
	else if (Name.Contains(TEXT("Truck")) || Name.Contains(TEXT("Boat")) || Name.Contains(TEXT("Heli")) || Name.Contains(TEXT("Plane")))
	{
		const FVector H = Name.Contains(TEXT("Plane")) ? FVector(400, 1100, 160) : (Name.Contains(TEXT("Heli")) ? FVector(110, 320, 90) : FVector(95, 260, 80));
		Box(FVector(0, 0, H.Z), H, TEXT("Body"));
	}
	else if (Name.Contains(TEXT("Chute")) || Name.Contains(TEXT("Parachute")))
	{
		Box(FVector(0, 0, 280), FVector(280, 280, 30), TEXT("Cloth"));
	}
	else if (Name.Contains(TEXT("Frag")) || Name.Contains(TEXT("Smoke")))
	{
		Box(FVector::ZeroVector, FVector(6, 6, 8), TEXT("Metal"));
	}
	else if (Name.Contains(TEXT("Optic")) || Name.Contains(TEXT("Suppress")))
	{
		Box(FVector(8, 0, 4), FVector(8, 2.5f, 2.5f), TEXT("Body"));
	}
	else
	{
		// Generic firearm along +X.
		Box(FVector(18, 0, 0), FVector(16, 2.2f, 3.2f), TEXT("Body"));
		Box(FVector(42, 0, 1.2f), FVector(22, 1.1f, 1.1f), TEXT("Body"));
		Box(FVector(8, 0, -6), FVector(3, 1.6f, 6), TEXT("Polymer"));
		Box(FVector(12, 0, -4), FVector(3.5f, 1.8f, 7), TEXT("Mag"));
		Box(FVector(-6, 0, 1), FVector(10, 1.8f, 2.2f), TEXT("Polymer"));
		Box(FVector(10, 0, 4.5f), FVector(6, 1.2f, 1.4f), TEXT("Body"));
	}
	return CommitMesh(this, MD, Groups, this, bCollision);
}

UStaticMesh* UACAssets::GetMesh(const FString& Name, bool bCollision)
{
	const FString Key = Name + (bCollision ? TEXT("#c") : TEXT("#n"));
	if (TObjectPtr<UStaticMesh>* Found = Meshes.Find(Key))
	{
		return Found->Get();
	}
	FString Base = Name;
	FString WantSection;
	if (Name.EndsWith(TEXT("_Mag"))) { Base = Name.LeftChop(4); WantSection = TEXT("Mag"); }
	else if (Name.EndsWith(TEXT("_Bolt"))) { Base = Name.LeftChop(5); WantSection = TEXT("Bolt"); }
	else if (Name.EndsWith(TEXT("_Body"))) { Base = Name.LeftChop(5); WantSection = TEXT("Body"); }
	else if (Name.EndsWith(TEXT("_Rotor"))) { Base = Name.LeftChop(6); WantSection = TEXT("Rotor"); }

	const FString Path = FPaths::ProjectContentDir() / TEXT("Raw/Meshes") / (Base + TEXT(".acmesh"));
	FACSkinnedMesh Loaded;
	if (FPaths::FileExists(Path) && LoadAcmesh(Path, Loaded) && Loaded.Bones.Num() == 0)
	{
		if (UStaticMesh* Whole = BuildStatic(Loaded, bCollision))
		{
			const bool bHull = Base.Contains(TEXT("Plane")) || Base.Contains(TEXT("Truck")) || Base.Contains(TEXT("Boat")) || Base.Contains(TEXT("Heli"));
			if (bHull)
			{
				UMaterialInterface* Paint = Resolve(TEXT("Paint"), FLinearColor(0.33f, 0.36f, 0.30f), 0.04f, 0.6f, 0.45f);
				TArray<FStaticMaterial> Mats = Whole->GetStaticMaterials();
				for (FStaticMaterial& Mat : Mats)
				{
					if (Mat.MaterialSlotName == TEXT("Body"))
					{
						Mat.MaterialInterface = Paint;
					}
				}
				Whole->SetStaticMaterials(Mats);
			}
			Meshes.Add(Base + (bCollision ? TEXT("#c") : TEXT("#n")), Whole);
		}
		for (const FACSkinnedSection& S : Loaded.Sections)
		{
			FACSkinnedMesh Part;
			Part.Sections.Add(S);
			Part.Indices = Loaded.Indices;
			Part.Verts = Loaded.Verts;
			// Isolate one section by rewriting it to start at 0 with a copied index range.
			FACSkinnedSection Only = S;
			Only.FirstIndex = 0;
			Part.Sections[0] = Only;
			Part.Indices.Reset();
			for (int32 n = 0; n < S.IndexCount; ++n)
			{
				Part.Indices.Add(Loaded.Indices[S.FirstIndex + n]);
			}
			if (UStaticMesh* Sub = BuildStatic(Part, false))
			{
				Meshes.Add(Base + TEXT("_") + S.Name.ToString() + TEXT("#n"), Sub);
				Meshes.Add(Base + TEXT("_") + S.Name.ToString() + TEXT("#c"), Sub);
			}
		}
		if (TObjectPtr<UStaticMesh>* Again = Meshes.Find(Key))
		{
			return Again->Get();
		}
	}
	if (!WantSection.IsEmpty())
	{
		return nullptr;
	}
	UStaticMesh* Fallback = FallbackMesh(Name, bCollision);
	Meshes.Add(Key, Fallback);
	return Fallback;
}

const FACSkinnedMesh* UACAssets::GetSoldier()
{
	if (bSoldierReady)
	{
		return Soldier.Verts.Num() ? &Soldier : nullptr;
	}
	bSoldierReady = true;
	const FString Path = FPaths::ProjectContentDir() / TEXT("Raw/Meshes/SK_Soldier.acmesh");
	if (!LoadAcmesh(Path, Soldier))
	{
		UE_LOG(LogAshen, Warning, TEXT("Soldier mesh missing at %s"), *Path);
		return nullptr;
	}
	TArray<FString> Anims;
	IFileManager::Get().FindFiles(Anims, *(FPaths::ProjectContentDir() / TEXT("Raw/Meshes/AN_*.acanim")), true, false);
	for (const FString& File : Anims)
	{
		FACAnim Anim;
		const FString Full = FPaths::ProjectContentDir() / TEXT("Raw/Meshes") / File;
		if (LoadAnim(Full, Anim))
		{
			Soldier.Anims.Add(FName(*FPaths::GetBaseFilename(File)), MoveTemp(Anim));
		}
	}
	UE_LOG(LogAshen, Log, TEXT("Soldier %d verts, %d bones, %d anims"), Soldier.Verts.Num(), Soldier.Bones.Num(), Soldier.Anims.Num());
	return &Soldier;
}
