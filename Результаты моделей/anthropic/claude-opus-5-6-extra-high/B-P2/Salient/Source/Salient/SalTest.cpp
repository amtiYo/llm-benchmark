#include "SalTest.h"
#include "HAL/FileManager.h"
#include "Salient.h"
#include "SalGameMode.h"
#include "SalTerrain.h"
#include "SalSky.h"
#include "SalBuildings.h"
#include "SalMatch.h"
#include "SalView.h"
#include "SalSoldier.h"
#include "SalVehicle.h"
#include "SalBots.h"
#include "SalCombat.h"
#include "SalFoliage.h"
#include "SalInst.h"
#include "SalAssets.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "StaticMeshResources.h"
#include "Materials/Material.h"
#include "SalFx.h"
#include "SalHud.h"
#include "InputKeyEventArgs.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "RenderCore.h"
#include "RHIStats.h"
#include "DynamicRHI.h"
#include "HAL/PlatformMemory.h"
#include "HAL/IConsoleManager.h"
bool ASalTest::bActive = false;
ASalTest::ASalTest() { PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.bTickEvenWhenPaused = true; }
void ASalTest::BeginPlay()
{
	Super::BeginPlay(); bActive = true; FString F; FParse::Value(FCommandLine::Get(), TEXT("saltest="), F); FFileHelper::LoadFileToStringArray(Lines, *F); OutDir = FPaths::ProjectSavedDir() / TEXT("Shots"); FParse::Value(FCommandLine::Get(), TEXT("salout="), OutDir); UE_LOG(LogSalient, Display, TEXT("saltest %s: %d lines"), *F, Lines.Num());
}
void ASalTest::Cam(FVector P, FRotator R, float Fov) { if (!CamA) { CamA = GetWorld()->SpawnActor<ACameraActor>(); CamA->GetCameraComponent()->bConstrainAspectRatio = false; } CamA->SetActorLocationAndRotation(P, R); CamA->GetCameraComponent()->SetFieldOfView(Fov); GetWorld()->GetFirstPlayerController()->SetViewTarget(CamA); }
void ASalTest::Tick(float Dt)
{
	Super::Tick(Dt); const float Rd = FApp::GetDeltaTime(); if (bWaitIsland) { ASalGameMode* G = ASalGameMode::Get(this); if (!G->Island || G->Island->W != G->W) return; bWaitIsland = false; Wait = 1.f; }
	if (FpsT > 0) { FpsT -= Rd; FpsD += Rd; FpsN++; Fr.Add(Rd * 1000); GpuS += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()); GtS += FPlatformTime::ToMilliseconds(GGameThreadTime); RtS += FPlatformTime::ToMilliseconds(GRenderThreadTime); if (FpsT <= 0) { Fr.Sort(); const FPlatformMemoryStats M = FPlatformMemory::GetStats(); const FString Pl = FString::Printf(TEXT("PERF %-18s %.1f fps  avg %.2f ms  p99 %.2f  worst %.2f | gpu %.2f game %.2f render %.2f | mem %.0f MB"), *FpsName, FpsN / FpsD, FpsD / FpsN * 1000, Fr[FMath::Min(Fr.Num() - 1, int32(Fr.Num() * 0.99f))], Fr.Last(), GpuS / FpsN, GtS / FpsN, RtS / FpsN, M.UsedPhysical / 1048576.0); UE_LOG(LogSalient, Display, TEXT("%s"), *Pl); FFileHelper::SaveStringToFile(Pl + LINE_TERMINATOR, *(OutDir / TEXT("perf.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append); } return; }
	if (Release.IsValid() && Wait < 0.03f) { if (auto* PC = Cast<ASalPC>(GetWorld()->GetFirstPlayerController())) { FInputKeyEventArgs X(nullptr, FInputDeviceId::CreateFromInternalId(0), Release, IE_Released, FPlatformTime::Cycles64()); PC->InputKey(X); } Release = FKey(); } if (bGod) if (auto* M = ASalMatch::Get(this)) if (M->Me && M->Me->Alive()) { M->Me->Health = 100; if (M->Me->Veh.IsValid() && !M->Me->Veh->bDead) M->Me->Veh->HP = M->Me->Veh->D->HP; }
	if ((Wait -= Rd) > 0) return; while (Pc < Lines.Num() && Wait <= 0 && !bWaitIsland && FpsT <= 0) { FString L = Lines[Pc++].TrimStartAndEnd(); if (L.IsEmpty() || L[0] == '#') continue; UE_LOG(LogSalient, Display, TEXT("TEST> %s"), *L); if (!Run(L)) UE_LOG(LogSalient, Error, TEXT("bad test command %s"), *L); }
	if (Pc >= Lines.Num() && Wait <= 0) FPlatformMisc::RequestExit(false);
}
bool ASalTest::Run(const FString& L)
{
	TArray<FString> A; L.ParseIntoArrayWS(A); const FString C = A[0]; auto F = [&](int32 i, float D = 0.f) { return A.IsValidIndex(i) ? FCString::Atof(*A[i]) : D; }; ASalGameMode* G = ASalGameMode::Get(this);
	if (C == TEXT("dbgmesh"))
	{
		FVector P; FRotator R; GetWorld()->GetFirstPlayerController()->GetPlayerViewPoint(P, R); const float D = F(2, 600), G2 = F(3, 300); UStaticMesh* M0 = USalAssets::Get().Mesh(*A[1]); if (!M0) return false; const FBoxSphereBounds B = M0->GetBounds(); FString S; if (auto* RD = M0->GetRenderData()) for (int32 i = 0; i < RD->LODResources.Num(); i++) S += FString::Printf(TEXT(" [%d tris, screen %.3f, sections %d]"), RD->LODResources[i].GetNumTriangles(), RD->ScreenSize[i].Default, RD->LODResources[i].Sections.Num());
		UE_LOG(LogSalient, Display, TEXT("MESH %s box %s compiling %d minlod %d lods%s"), *A[1], *B.BoxExtent.ToCompactString(), M0->IsCompiling(), M0->GetMinLODIdx(), *S); for (auto& X : M0->GetStaticMaterials()) UE_LOG(LogSalient, Display, TEXT("   slot %s mat %s"), *X.MaterialSlotName.ToString(), *GetNameSafe(X.MaterialInterface));
		for (int32 k = 0; k < 3; k++) { UStaticMeshComponent* Q = k < 2 ? NewObject<UStaticMeshComponent>(this) : NewObject<UInstancedStaticMeshComponent>(this); Q->SetMobility(EComponentMobility::Movable); Q->SetStaticMesh(M0); if (k == 1) for (int32 i = 0; i < Q->GetNumMaterials(); i++) Q->SetMaterial(i, UMaterial::GetDefaultMaterial(MD_Surface)); Q->RegisterComponent(); const FVector At = P + R.Vector() * D + FRotationMatrix(R).GetUnitAxis(EAxis::Y) * G2 * (k - 1) - FVector(0, 0, B.BoxExtent.Z); if (k < 2) Q->SetWorldLocation(At); else { auto* I = Cast<UInstancedStaticMeshComponent>(Q); I->SetNumCustomDataFloats(3); I->AddInstance(FTransform(At), true); } }
		auto* SI = ASalInst::Get(this); int32 Tot = 0, Vis = 0; for (int32 i = 0; i < SI->Num(); i++) { auto* K = SI->At(i); Tot += K->GetInstanceCount(); Vis += K->SceneProxy != nullptr; if (K->GetStaticMesh() == M0) { FTransform T; K->GetInstanceTransform(0, T, true); UE_LOG(LogSalient, Display, TEXT("   comp %d n %d proxy %d visible %d bounds %s r %.0f first %s cull %d-%d"), i, K->GetInstanceCount(), K->SceneProxy != nullptr, K->IsVisible(), *K->Bounds.Origin.ToCompactString(), K->Bounds.SphereRadius, *T.ToHumanReadableString(), K->InstanceStartCullDistance, K->InstanceEndCullDistance); } } UE_LOG(LogSalient, Display, TEXT("   SalInst comps %d with proxy %d, %d instances, hidden %d"), SI->Num(), Vis, Tot, SI->IsHidden()); return true;
	}
	if (C == TEXT("wait")) { Wait = F(1); return true; } if (C == TEXT("gen")) { G->GenerateIsland((int32)F(1)); bWaitIsland = true; return true; }
	if (C == TEXT("cam")) { Cam(FVector(F(1), F(2), F(3)), FRotator(F(4), F(5), 0), F(6, 80)); return true; }
	if (C == TEXT("gcam")) { FVector P(F(1), F(2), 0); P.Z = FMath::Max(0.f, G->W->HeightAt(P.X, P.Y)) + F(3); Cam(P, FRotator(F(4), F(5), 0), F(6, 80)); return true; }
	if (C == TEXT("poi")) // poi <type#> <dist> <height> <yaw offset> [fov] [look height]
	{ for (auto& P : G->W->POIs) if ((int32)P.Type == (int32)F(1)) { const float Y = P.Yaw + F(4); FVector D = FRotator(0, Y, 0).Vector(), Q = P.Pos - D * F(2); Q.Z = FMath::Max(0.f, G->W->HeightAt(Q.X, Q.Y)) + F(3); Cam(Q, (P.Pos + FVector(0, 0, F(6, 200)) - Q).Rotation(), F(5, 80)); UE_LOG(LogSalient, Display, TEXT("poi %s at %s"), *P.Name, *P.Pos.ToString()); return true; } UE_LOG(LogSalient, Warning, TEXT("no poi")); return true; }
	if (C == TEXT("weather")) { G->Sky->Apply((ESalWeather)(int32)F(1), F(2, 40)); Wait = 1; return true; }
	if (C == TEXT("shot")) { const FString P = FPaths::ConvertRelativePathToFull(OutDir / A[1] + TEXT(".png")); FScreenshotRequest::RequestScreenshot(P, A.IsValidIndex(2), false); Wait = 0.35f; return true; }
	if (C == TEXT("exec")) { GetWorld()->GetFirstPlayerController()->ConsoleCommand(L.Mid(5)); return true; }
	if (C == TEXT("fps")) { FpsName = A[1]; FpsT = F(2, 3); FpsD = 0; FpsN = 0; GpuS = GtS = RtS = 0; Fr.Reset(); return true; }
	if (C == TEXT("crater")) { APlayerController* PC = GetWorld()->GetFirstPlayerController(); FVector P; FRotator R; PC->GetPlayerViewPoint(P, R); FVector H; if (G->Island->Terrain->Trace(P, P + R.Vector() * 50000, H)) G->Island->Terrain->Crater(H, F(1), F(2)); return true; }
	auto* PC = Cast<ASalPC>(GetWorld()->GetFirstPlayerController()); ASalMatch* M = ASalMatch::Get(this); ASalSoldier* Me = M ? M->Me.Get() : nullptr; auto Name = [&](int32 i) { return A.IsValidIndex(i) ? FName(*A[i]) : NAME_None; };
	if (C == TEXT("opt")) { auto& O = ASalMatch::Opt; if (A[1] == TEXT("bots")) O.Bots = F(2); else if (A[1] == TEXT("weather")) O.Weather = F(2); else if (A[1] == TEXT("quality")) { O.Quality = F(2); G->Quality(O.Quality); } else if (A[1] == TEXT("skill")) O.Skill = F(2); return true; }
	if (C == TEXT("menu")) { bActive = false; PC->SetViewTarget(PC->View); return true; } if (C == TEXT("page")) { PC->Hud->Page = (SSalHud::EPage)(int32)F(1); return true; }
	if (C == TEXT("begin")) { bActive = false; G->Begin(F(1) > 0); PC->SetViewTarget(PC->View); return true; }
	if (C == TEXT("me")) { bActive = false; PC->SetViewTarget(PC->View); return true; }
	if (C == TEXT("key")) { const FString W = A.IsValidIndex(2) ? A[2] : FString(TEXT("tap")); auto K = [&](EInputEvent E) { FInputKeyEventArgs X(nullptr, FInputDeviceId::CreateFromInternalId(0), FKey(Name(1)), E, FPlatformTime::Cycles64()); PC->InputKey(X); }; if (W == TEXT("down") || W == TEXT("tap")) K(IE_Pressed); if (W == TEXT("up")) K(IE_Released); if (W == TEXT("tap")) { Release = FKey(Name(1)); Wait = 0.06f; } return true; }
	if (C == TEXT("quit")) { FPlatformMisc::RequestExit(false); Pc = Lines.Num(); return true; }
	if (!Me) { UE_LOG(LogSalient, Warning, TEXT("no player for %s"), *C); return false; }
	if (C == TEXT("tp")) { FVector P(F(1), F(2), 0); P.Z = FMath::Max(0.f, G->W->HeightAt(P.X, P.Y)) + F(4, 5); if (Me->Mv == EMove::Vehicle) Me->Leave(true); Me->CutChute(); Me->Mv = EMove::Ground; Me->Vel = FVector::ZeroVector; Me->Teleport(P, F(3)); Me->Aim = FRotator(0, F(3), 0); return true; }
	if (C == TEXT("tpoi")) { for (auto& P : G->W->POIs) if ((int32)P.Type == (int32)F(1)) { const float Y = P.Yaw + F(3); FVector D = FRotator(0, Y, 0).Vector(), Q = P.Pos - D * F(2); Q.Z = FMath::Max(0.f, G->W->HeightAt(Q.X, Q.Y)) + 5; Me->CutChute(); Me->Mv = EMove::Ground; Me->Vel = FVector::ZeroVector; Me->Teleport(Q, Y); Me->Aim = FRotator(F(4), Y, 0); return true; } return true; }
	if (C == TEXT("tb")) { auto& Bs = ASalBuildings::Get(this)->Bs; int32 n = 0; for (auto& b : Bs) if (b.P.Kind == (int32)F(1) && n++ == (int32)F(2)) { const FVector P = b.T.TransformPosition(b.Cell(F(3), F(4), F(5) * 300 + 5)); Me->CutChute(); Me->Mv = EMove::Ground; Me->Vel = FVector::ZeroVector; Me->Teleport(P, b.P.Yaw + F(6)); Me->Aim = FRotator(F(7), b.P.Yaw + F(6), 0); break; } return true; }
	if (C == TEXT("aim")) { Me->Aim = FRotator(F(1), A.Num() > 2 ? F(2) : Me->Aim.Yaw, 0); return true; } if (C == TEXT("turn")) { Me->Aim.Yaw += F(1); Me->Aim.Pitch += F(2); return true; }
	if (C == TEXT("give")) { FRandomStream R(1); const auto* D = FSalArsenal::Find(Name(1)); if (!D) return false; FSalWeapon W = FSalArsenal::Make(D, R, 0); if (A.Num() > 2) W.Optic = A[2] == TEXT("none") ? NAME_None : Name(2); W.bSupp = F(3) > 0; W.bGrip = F(4) > 0; W.bLaser = F(5) > 0; const int32 s = D->Class == EWClass::Pistol ? 2 : 0; Me->W[s] = W; Me->Ammo[(int32)D->Cal] = 300; Me->Cur = s; Me->Equip(s, true); Me->RefreshGun(); return true; }
	if (C == TEXT("kit")) { Me->Vest = 3; Me->Armor = 150; Me->Plates = 4; Me->Medkits = 2; Me->Bandages = 5; Me->Frag = Me->SmokeN = Me->FlashN = 3; Me->Helmet = 1; Me->bNvg = Me->bMask = true; Me->FilterT = 60; Me->Radio = 3; Me->RadioKind = F(1); return true; }
	if (C == TEXT("veh")) { const FVector D = FRotator(0, Me->Aim.Yaw, 0).Vector(); FVector P = Me->GetActorLocation() + D * F(3, 900); P.Z = FMath::Max(0.f, G->W->HeightAt(P.X, P.Y)) + F(2, 40); auto* V = ASalVehicle::Make(GetWorld(), Name(1), P, Me->Aim.Yaw); if (V && F(4) > 0) { V->Enter(Me, 0); if (F(2, 40) > 1000) { V->bAir = true; V->V = D * (V->D->K == EVKind::Jet ? 16000 : 3000); V->Rotor = V->RotorA = 1; V->Rpm = 1; V->Throttle = 0.9f; V->Phys->SetPhysicsLinearVelocity(V->V); } } return true; }
	if (C == TEXT("enter")) { for (auto* v : ASalVehicle::All()) if (!v->bDead && v->Crew() == 0 && v->D->Id == Name(1)) { v->Enter(Me, 0); Me->Aim = FRotator(-6, v->GetActorRotation().Yaw, 0); break; } return true; }
	if (C == TEXT("vin")) { if (auto* I = PC->VIn()) { I->Fwd = F(1); I->Right = F(2); I->Up = F(3); I->bFire = F(4) > 0; I->Aim = Me->Aim; } return true; } if (C == TEXT("script")) { PC->bScript = F(1) > 0; return true; }
	if (C == TEXT("watch")) { M->bWatch = true; return true; }
	if (C == TEXT("freeze")) { M->Bots->bFreeze = F(1) > 0; return true; } if (C == TEXT("god")) { bGod = F(1) > 0; Me->bGod = bGod; return true; }
	if (C == TEXT("bot")) { int32 n = F(1); const FVector D = FRotator(0, Me->Aim.Yaw + F(3), 0).Vector(); for (int32 i = 1; i < M->Men.Num(); i++) if (M->Men[i].IsValid() && M->Men[i]->Alive() && --n < 0) { FVector P = Me->Feet() + D * F(2, 600); P.Z = FMath::Max((double)G->W->HeightAt(P.X, P.Y), F(5) > 0 ? Me->Feet().Z : -1e9) + 5; M->Men[i]->CutChute(); M->Men[i]->Mv = EMove::Ground; M->Men[i]->Teleport(P, Me->Aim.Yaw + 180 + F(4)); break; } return true; }
	if (C == TEXT("boom")) { ASalCombat::Get(this)->Explode(PC->View->LookP, F(1, 600), F(2, 300), Me, "Test", F(3, 1)); return true; }
	if (C == TEXT("smoke")) { ASalFx::Get(this)->Emit(EM_SmokeGrenade, PC->View->LookP, 1, 30); return true; } if (C == TEXT("strike")) { ASalCombat::Get(this)->Airstrike(PC->View->LookP, Me, F(1)); return true; } if (C == TEXT("supply")) { M->Supply(FVector2D(Me->GetActorLocation()) + FVector2D(FRotator(0, Me->Aim.Yaw, 0).Vector()) * 3000); return true; }
	if (C == TEXT("auto")) { FSalBot B; B.S = Me; B.Skill = F(1, 0.9f); B.Land = FVector2D(Me->GetActorLocation()); if (M->Jumps.Num()) { B.Land = M->Bots->PickLanding(0, M->PathA, M->PathB, GlobR); M->Jumps[0].Land = B.Land; } M->Bots->Bs.Add(B); PC->bScript = true; bAuto = true; return true; }
	if (C == TEXT("speed")) { UGameplayStatics::SetGlobalTimeDilation(this, F(1, 1)); return true; } if (C == TEXT("zone")) { M->Z.Clock = 1e6f; return true; } if (C == TEXT("time")) { M->PlaneP += M->PlaneV * (F(1) - M->T); M->T = F(1); return true; }
	if (C == TEXT("hit")) { FSalDamage D; D.Dmg = F(1); D.P = Me->GetActorLocation(); D.Dir = FRotator(0, Me->Aim.Yaw + F(2), 0).Vector(); D.With = "Test"; Me->Damage(D); return true; } if (C == TEXT("nohud")) { PC->Hud->bHidden = F(1) > 0; return true; } if (C == TEXT("hidegun")) { PC->View->bHideGun = F(1) > 0; return true; }
	if (C == TEXT("third")) { PC->View->Mode = F(1) > 0 ? ASalView::EMode::Spectate : ASalView::EMode::Player; PC->View->Spec = Me; if (F(5) > 0) { int32 n = F(5); for (int32 i = 1; i < M->Men.Num(); i++) if (M->Men[i].IsValid() && M->Men[i]->Alive() && --n <= 0) { PC->View->Spec = M->Men[i]; break; } } PC->View->Orbit = FRotator(F(2, -14), (PC->View->Spec.IsValid() ? PC->View->Spec->Aim.Yaw : 0) + F(3), 0); return true; }
	if (C == TEXT("stat")) { int32 a = 0, v = 0, g = 0; for (auto& m : M->Men) if (m.IsValid() && m->Alive()) { a++; if (m->Mv == EMove::Vehicle) v++; if (m->W[0].Valid()) g++; } int32 st[13] = {}; for (auto& b : M->Bots->Bs) if (b.S.IsValid() && b.S->Alive()) st[(int32)b.Goal]++; FString S; static const TCHAR* GN[] = { TEXT("none"), TEXT("loot"), TEXT("zone"), TEXT("roam"), TEXT("invest"), TEXT("fight"), TEXT("cover"), TEXT("heal"), TEXT("flee"), TEXT("veh"), TEXT("drive"), TEXT("hold") }; for (int32 i = 0; i < 12; i++) if (st[i]) S += FString::Printf(TEXT(" %s:%d"), GN[i], st[i]); UE_LOG(LogSalient, Display, TEXT("STAT t=%.0f ph=%d alive=%d(%d) armed=%d inveh=%d items=%d zone=%d R=%.0f | me hp=%.0f mv=%d p=%s v=%.0f%s | broken=%d fx=%d think=%.2fms land=%.0fm up=%d down=%d stuck=%d late=%d peak=%.0fms fine=%d far=%d goals%s"), M->PlayT, (int32)M->Ph, M->Alive, a, g, v, M->Items.Num(), M->Z.Stage, M->Z.R / 100, Me->Health, (int32)Me->Mv, *Me->GetActorLocation().ToCompactString(), Me->Vel.Size(), Me->Veh.IsValid() ? *FString::Printf(TEXT(" veh %s hp=%.0f v=%.0f z=%.0f alt=%.0f rot=%.0f/%.0f/%.0f aim=%.0f/%.0f"), Me->Veh->D->Name, Me->Veh->HP, Me->Veh->V.Size() / 100 * 3.6f, Me->Veh->GetActorLocation().Z, Me->Veh->Alt / 100, Me->Veh->GetActorRotation().Pitch, Me->Veh->GetActorRotation().Yaw, Me->Veh->GetActorRotation().Roll, Me->Veh->In.Aim.Pitch, Me->Veh->In.Aim.Yaw) : TEXT(""), ASalBuildings::Get(this)->Broken, ASalFx::Get(this)->Count(), M->Bots->MsThink, M->Bots->LandErr / FMath::Max(1, M->Bots->LandN) / 100, M->Bots->NUp, M->Bots->NDown, M->Bots->NStuck, M->Bots->NLate, M->Bots->MsPeak, M->Bots->NFine, M->Bots->NFar, *S); M->Bots->MsPeak = 0; M->Bots->NFine = M->Bots->NFar = 0; return true; }
	if (C == TEXT("bi")) { UE_LOG(LogSalient, Display, TEXT("Z C=%s C1=%s R=%.0f R1=%.0f st=%d clock=%.0f wait=%.0f"), *M->Z.C.ToString(), *M->Z.C1.ToString(), M->Z.R, M->Z.R1, M->Z.Stage, M->Z.Clock, M->Z.Wait); int32 n = 0; for (auto& b : M->Bots->Bs) if (b.S.IsValid() && b.S->Alive() && n++ < (int32)F(1, 6)) { TArray<int32> Li; M->ItemsNear(b.S->GetActorLocation(), 5500, Li); int32 u = 0; for (int32 i : Li) if (M->Useful(b.S.Get(), M->Items[i])) u++; UE_LOG(LogSalient, Display, TEXT("  %s goal=%d mv=%d p=%s dest=%s v=%.0f gas=%d near=%d useful=%d path=%d stuck=%.0f tgt=%d los=%d hp=%.0f gun=%s ammo=%d/%d lod=%d"), *b.S->Nick, (int32)b.Goal, (int32)b.S->Mv, *b.S->GetActorLocation().ToCompactString(), *b.Dest.ToCompactString(), b.S->Vel.Size(), M->InGas(b.S->GetActorLocation()), Li.Num(), u, b.Path.Num(), b.Stuck, b.Tgt.IsValid(), b.bLos, b.S->Health, b.S->HasGun() ? *b.S->Gun().D->Id.ToString() : TEXT("-"), b.S->HasGun() ? b.S->Gun().Ammo : 0, b.S->HasGun() ? b.S->Ammo[(int32)b.S->Gun().D->Cal] : 0, b.S->Lod); } return true; }
	if (C == TEXT("quit")) { FPlatformMisc::RequestExit(false); Pc = Lines.Num(); return true; } return false;
}
