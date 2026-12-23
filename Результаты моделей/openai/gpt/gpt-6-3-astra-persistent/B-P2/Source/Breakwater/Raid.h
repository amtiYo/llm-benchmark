#pragma once

#include "BreakwaterGame.h"
#include "Island.h"
#include "StageSet.h"
#include "Contest.h"
#include "Arsenal.h"
#include "Instruments.h"
#include "Footpaths.h"
#include "MotorPool.h"
#include "Airspace.h"
#include "Squall.h"
#include "Effects.h"
#include "Soundscape.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/Texture2D.h"
#include "GameFramework/PlayerController.h"

class USkyLightComponent;
class USpotLightComponent;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class UCanvas;

struct FWeather
{
    FVector Sun;
    FLinearColor Hue;
    float Lux=83000, Radiance=9500, EV=14, Intensity=1, Offset=0;
    int32 SkyIndex=0;
    bool Night() const { return SkyIndex==4; }
    bool Dim() const { return Night() || SkyIndex==1 || SkyIndex==2; }
    int32 Panorama() const { return Night()?5:SkyIndex; }
    float Practical() const { return Night()?3.4f:(SkyIndex==1?1.38f:1.f); }
    UDirectionalLightComponent* Key=nullptr;
    USkyLightComponent* Fill=nullptr;
    UExponentialHeightFogComponent* Haze=nullptr;
    UStaticMeshComponent* Dome=nullptr;
    UMaterialInstanceDynamic* Sky=nullptr;
};

class FRaid
{
public:
    explicit FRaid(AOperatorPawn* InPawn) : Pawn(InPawn), View(InPawn->Eyes) {}
    void HighwayCheck();
    void Begin();
    void Step(float Delta);
    void Draw(UCanvas* Canvas);
    FInstruments UI;
    void Instruments();
    void ChartIsland();
    bool Menus(float Delta);
    void MenuKey(int32 Id,int32 Direction=1);
    void SetPanel(EPanel Change);
    void Mark(FVector Point);
    void RefreshSettings(bool Save=false);
    void RestartMatch();
    void Spectate(int32 Preferred=-1);
    void ResultsCamera();
    void End();

    AOperatorPawn* Pawn;
    UCameraComponent* View;
    APlayerController* PC=nullptr;
    int32 Seed=0;
    FRandomStream Dice;
    float Time=0;
    float Frame=0;
    FVector Eye=FVector::ZeroVector;
    FRotator Look{ -5,180,0 };
    FWeather Sky;
    FSquall Squall;
    void BeginStorm();
    void WeatherStep();
    FIsland Island;
    FStageSet Field;
    FTransport Ship;
    UStaticMeshComponent* GunPiece[5]={};
    UStaticMeshComponent* ModPiece[BWFit::Count]={};
    USpotLightComponent* LampRig[4]={};
    UPointLightComponent* LampBounce=nullptr;
    BWFit::FPose PartsPose;
    BWMotion::FState BodyAction;
    int32 Glove=-1;
    void StowParts();
    bool StartFit(FTrooper& S,int32 Kit);
    void LightsOnWeapons();
    void SoldierParts(FTrooper& Op,bool Show);
    FArmState Hands;
    FArmPose Grip;
    int32 HeldModel=-1;
    UStaticMeshComponent* ClimbRig[5]={};
    void ClimbingHands();
    void ShowHands(int32 Choice);
    void ShowGear(FGearState State);
    void HoldProp(int32 Key,const TCHAR* const* Names,const FTransform* Parts);
    void NightInput(float Delta);
    void Preload();
    TArray<FTrooper> Troops;
    FStrikeZone Zone;
    FPlayerView Lens;
    FUserSettings Options;
    EEnding Outcome=EEnding::Fighting;
    EPanel Panel=EPanel::Play;
    FVector Pin=FVector::ZeroVector;
    int32 Watching=0,Living=0,Champion=-1;
    float EndTime=0,LastW=0,Age=0,Respawn=0,RunClock=0;
    bool HasPin=false,Paused=false,Restart=false,Survey=false;
    FActions ReadActions();
    FTrooper& Player() { return Troops[0]; }
    FTrooper& Subject() { return Troops[Watching]; }
    void InitRound();
    void Play(float Delta);
    void Simulate(float Dt);
    void Takeoff();
    void Fly(float Dt);
    void Jump(FTrooper& Op);
    void Drop(FTrooper& Op,float Dt);
    void OpenChute(FTrooper& Op);
    void TouchDown(FTrooper& Op);
    void Foot(FTrooper& Op,float Dt);
    void Face(FTrooper& Op);
    bool Vault(FTrooper& Op);
    void PoseArmature(FArmature& Rig,const FManState& Actor,int32 Skin,FTransform Base,int32 Level=0,int32 Gun=0,USceneComponent* Parent=nullptr,const FManPose* Mounted=nullptr);
    void HideRig(FArmature& Rig);
    void DisplayUnits();
    void DisplayTransport();
    void FirstPerson();
    void ViewAngles(float Delta);
    void ShootCamera(float Delta);
    void Steady(float Dt);
    void SetCamera(FVector P,FRotator A,float FOV,float NearFOV=77);
    void AdaptEyes(float Delta);
    void SetupRange();
    FFootpaths Trails;
    bool StaticRange=false,League=false;
    static inline int32 Trial=0;
    int32 Trials=1;
    void CheckRoutes();
    void CheckDrivers();
    void CheckSorties();
    void Tactics(FTrooper& S,float Dt);
    void Sense(FTrooper& S);
    void Decide(FTrooper& S);
    void Navigate(FTrooper& S,float Dt);
    void Fight(FTrooper& S,float Dt);
    bool Shelter(FTrooper& S,FVector Threat,bool Retreat);
    void Order(FTrooper& S,EBotOrder Job,FVector Point,float Duration=3.f);
    void Phase(bool First=false);
    void Strike(float Dt);
    void Barrage(float Dt);
    void FireMission(FVector Start,FVector Impact,bool FromPatrol);
    void FireTest(bool Setup);
    void TrafficTest();
    void LeagueReport(bool Last=false);
    void RangeInput(float Dt);
    void TestInput(float Dt);
    void TestCamera();
    void VisitPort();
    void NightCheck();
    void Preview(float Delta);

    FMotorPool Fleet;
    void MakeFleet();
    void PreloadFleet();
    void DisplayFleet();
    void FleetStep(float Dt);
    void DriverView(FFieldVehicle& V,FTrooper& S);
    void FleetShot(FFieldVehicle& V,FTrooper& S);
    void FireControl(FFieldVehicle& V,FTrooper& S,float Dt);
    void GroundDrive(FFieldVehicle& V,const FActions& C,float Dt);
    void MarineDrive(FFieldVehicle& V,const FActions& C,float Dt);
    void RotorDrive(FFieldVehicle& V,const FActions& C,float Dt);
    void WingDrive(FFieldVehicle& V,const FActions& C,float Dt);
    void WingContact(FFieldVehicle& V,FTransform Origin,float Dt);
    void Sortie(FTrooper& S,FFieldVehicle& V,float Dt);
    void PassageTest(bool Begin);
    void JetTest(bool Begin);
    void ResortTest(bool Begin);
    void QuadTest(bool Begin);
    void PonteTest(bool Begin);
    void WingTest(bool Begin);
    void ContactHull(FFieldVehicle& V,FVector Origin,float Dt);
    void Crash(FFieldVehicle& V,FVector Normal,float Speed,FVector Collision,int32 Other=-1);
    void HurtHull(int32 Index,float Power,int32 Source,FVector Point,EDeath Cause,int32 Key=-1);
    void BlastHull(FExplosion Blast);
    bool DeflectHull(FTrooper& S,FVector& P,FVector& Push,float Dt);
    int32 ChooseMotor(const FTrooper& S) const;
    bool Board(FTrooper& S,int32 Id);
    bool Leave(FTrooper& S,bool Force=false);
    bool SeekVehicle(FTrooper& S);
    void Pilot(FTrooper& S,FFieldVehicle& V,float Dt);
    void MotorTest(bool Setup,float Dt=0);
    void ArmourTest(bool Setup);

    FSupplyCache Stock;
    FFirefight Combat;
    FAirspace Air;
    void AirWatch(float Dt);
    void RequestRecon(FTrooper& S);
    void SweepRecon(FReconFlight& Scout);
    void DamageRecon(int32 Id,int32 From,float Amount,FVector Point);
    void AirTest(bool Setup);
    void PreloadAir();
    void CargoFlights(float Dt);
    void Unpack(FTrooper& S,int32 Shipment);
    void CargoTest(bool Setup);
    FCombatVisuals FX;
    FSoundscape Sound;
    TArray<FImpulse> Cues;
    void Cue(EBeat Kind,FVector P,FVector Direction,int32 Source=-1,int32 Type=0,float Scale=1,int32 Surface=-1)
    {
        if(Cues.Num()<2048) Cues.Add(FImpulse{Kind,P,Direction,Source,Type,Scale,Surface});
    }
    void IssueLoot();
    void PreloadSupplies();
    void TrackStores(float Dt);
    void DisplaySupplies();
    int32 AccessFocus=-1;
    int32 NearestLadder(const FTrooper& S,bool TestView) const;
    void Mount(FTrooper& S,int32 Access);
    void Ascend(FTrooper& S,float Dt);
    bool RouteClimb(FTrooper& S);
    void Use(FTrooper& S);
    void Salvage(FTrooper& S,int32 Store);
    void Scatter(FTrooper& Op);
    int32 ChooseStore(const FTrooper& S,bool AllowTaken=false) const;
    void Trigger(FTrooper& S,float Dt);
    void Discharge(FTrooper& S);
    void Equip(FTrooper& S,int32 Slot);
    void Reload(FTrooper& S);
    void FinishTask(FTrooper& S);
    void Grenade(FTrooper& S);
    void SmokeBloom(const FTracer& Round);
    bool Obscured(FVector A,FVector B) const;
    void StartCharge(FTrooper& S);
    void ReleaseCharge(FTrooper& S);
    const FFieldPack* PackOf(int32 Id) const;
    void StepUtilities(float Dt);
    void Stick(FFieldPack& P,const FContact& Hit);
    void SupportTest(int32 K);
    bool PickThrow(FTrooper& S);
    FVector FragPath(FVector Point,FVector Speed,TArray<FVector>* Path=nullptr,int* FirstBounce=nullptr,bool Soft=false) const;
    void CombatStep(float Dt);
    void Ballistic(int32 From,int32 Weapon,FVector Origin,FVector Aim,float Power=1,int32 Mount=-1);
    void Advance(FTracer& Bullet,float Dt);
    FContact Trace(FVector A,FVector B,float Radius,int32 Ignore,int32 Mount=-1);
    void Wound(FTrooper& Op,int32 From,float Amount,EDeath Cause,FVector Source,int32 Gun=-1);
    void Kill(FTrooper& Op,int32 From,EDeath Cause,int32 Gun=-1);
    void DamageStructure(int32 Index,float Power,FVector Point,FVector Direction,int32 From,bool Blast=false);
    void Detonate(FExplosion Burst);
    void Report(FVector Pos,int32 Source,float Range);
    void Kick(int32 Weapon,float Sequence,float Aim);

    TMap<FString,UObject*> Library;
    TMap<FString,UMaterialInstanceDynamic*> Finishes;
    TArray<USceneComponent*> Built;

    template<typename T>
    T* Keep(T* Object)
    {
        if (Object) Pawn->Resources.Add(Object);
        return Object;
    }

    template<typename T>
    T* Asset(const FString& Path)
    {
        if (UObject** Existing=Library.Find(Path)) return Cast<T>(*Existing);
        FString Full=Path+TEXT(".")+FPaths::GetCleanFilename(Path);
        T* Item=Keep(LoadObject<T>(nullptr,*Full));
        if(!Item) UE_LOG(LogTemp,Warning,TEXT("Breakwater | Missing asset %s"),*Full);
        Library.Add(Path,Item);
        return Item;
    }

    UStaticMesh* Model(const FString& Name);
    UTexture2D* Image(const FString& Name);
    UMaterialInstanceDynamic* Surface(const FString& Base,const FString& Key=TEXT(""));
    UMaterialInstanceDynamic* Equipment(const FString& Atlas);
    UMaterialInstanceDynamic* Masonry(const FString& Face);

    template<typename T>
    T* MakePart(USceneComponent* Parent=nullptr)
    {
        T* Part=NewObject<T>(Pawn);
        Part->SetMobility(EComponentMobility::Movable);
        Part->SetupAttachment(Parent?Parent:Pawn->GetRootComponent());
        Built.Add(Part);
        return Part;
    }
    void Configure(UPrimitiveComponent* Mesh,bool Shadow=true);
    UStaticMeshComponent* Prop(const FString& Name,UMaterialInterface* Material,const FTransform& Transform=FTransform::Identity,
        USceneComponent* Parent=nullptr,bool Shadow=true,bool Weapon=false);
    UPointLightComponent* Light(USceneComponent* Parent,FVector Loc,FLinearColor Hue,float Range,float Power);
    void MakeWeather(int32 Index,float Azimuth);
    void MakeTransport();

    FString Test;
    int32 TestFrame=0;
    int32 ShotFrame=120;
    struct FFrameSample
    {
        float SimTime=0,Wall=0,Delta=0,Game=0,Render=0,Graphics=0,RHI=0,Present=0;
        float Match=0,World=0,FX=0,Audio=0;
        int32 Draws=0,Primitives=0,Parts=0,Living=0,Mode=0;
        float X=0,Y=0,Z=0,Memory=0,Peak=0;
    };
    TArray<FFrameSample> Samples;
    FString CaptureDir;
    bool Profiling=false;
    double WallClock=0;
    void CaptureFrame(double Start,double Played,double Streamed,double LastFX,float Delta);
    void SaveMetrics();
    bool Testing=false;
    void Checkpoint(float Delta);
};
