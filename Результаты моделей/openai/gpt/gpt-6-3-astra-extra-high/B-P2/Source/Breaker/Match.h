#pragma once
#include "CoreMinimal.h"
#include "BreakerMode.h"
#include "Forge.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "ProceduralMeshComponent.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
namespace Grove
{
void Plant(FGeo&, int);
}
struct FSoundscape;
using V = FVector;
using R = FRotator;
using C = FColor;
using SM = UStaticMeshComponent;
using ISM = UInstancedStaticMeshComponent;
using PM = UProceduralMeshComponent;
constexpr int Grid = 512, Half = Grid / 2, Squad = 36;
constexpr int Capacity[] = {16, 30, 40, 9};
constexpr double Delay[] = {.205, .101, .066, .36};
constexpr double Power[] = {28, 26, 19, 64};
constexpr const TCHAR* Guns[] = {TEXT("ARCO 9"), TEXT("MISTRAL"), TEXT("KESTREL"), TEXT("VANTAGE")};
constexpr const TCHAR* Rides[] = {TEXT(""), TEXT("HOUND  /  4x4"), TEXT("RIPTIDE  /  RHIB"),
                                  TEXT("MERLIN  /  UTILITY")};
constexpr const TCHAR* Districts[] = {TEXT("STATION 06"),   TEXT("CANNERY"),    TEXT("OLD TOWN"),
                                      TEXT("RELAY"),        TEXT("LIGHTHOUSE"), TEXT("TANK FARM"),
                                      TEXT("WEST BATTERY"), TEXT("MARINA"),     TEXT("RUINS")};
inline double Clamp01(double x)
{
    return FMath::Clamp(x, 0., 1.);
}
inline double Smooth(double a, double b, double x)
{
    double t = Clamp01((x - a) / (b - a));
    return t * t * (3. - 2. * t);
}
inline V Dir(double yaw)
{
    return R(0, yaw, 0).Vector();
}
inline V Flat(V p)
{
    return V(p.X, p.Y, 0);
}
inline double Dist(V p, V q)
{
    return (p - q).Size2D();
}
inline void Pose(USceneComponent* m, V p, R r = R::ZeroRotator, double s = 1)
{
    m->SetWorldTransform(FTransform(r, p * 100., V(s)));
}
struct FObstacle
{
    V lo, hi;
    SM* mesh = nullptr;
    int house = -1, part = 0;
    double hp = 100;
};
struct FLoot
{
    V p;
    int gun;
    SM* mesh;
    bool rare = false;
};
struct FCraft
{
    V p;
    double yaw = 0, speed = 0, hp = 200, vz = 0, roll = 0, pitch = 0;
    int type = 0, driver = -1;
    SM* body = nullptr;
    SM* blades = nullptr;
    R Rot() const { return {pitch, yaw, roll}; }
    V Seat() const
    {
        return p + Rot().RotateVector(type == 1   ? V(.40, -.42, 1.67)
                                      : type == 2 ? V(-.56, 0, 1.64)
                                                  : V(1.68, -.46, 1.79));
    }
};
enum EPhase
{
    Cabin,
    Freefall,
    Chute,
    Foot
};
struct FUnit
{
    V p = V::ZeroVector, vel = V::ZeroVector, goal = V::ZeroVector, avoid = V::ZeroVector;
    double yaw = 0, hp = 100, armor = 0, cool = 0, brain = 0, think = 0, dive = 0, walk = 0, anger = 0, pace = 0;
    int preferred = -1, gun = 0, vehicle = -1, target = -1, rounds = 16, kills = 0;
    EPhase phase = Cabin;
    SM* person[4] = {};
    SM* silk = nullptr;
    bool Alive() const { return hp > 0; }
};
struct FTrace
{
    V a, b;
    double life;
    C color;
};
struct FPuff
{
    V p, vel;
    double size, t, total;
    C color;
};
struct FShard
{
    V pos, vel, extent;
    R angle;
    C color;
    double life;
};
struct FThrown
{
    V p, vel;
    double t;
};
struct FNotice
{
    FString txt;
    double t;
};
struct FMatch
{
    ABreakerMode* mode;
    UWorld* world;
    APlayerController* pc;
    AActor* root;
    ACameraActor* camera;
    FSoundscape* audio = nullptr;
    UMaterialInterface *metal, *land, *sky, *water, *mist, *leaves;
    UTexture2D* chart = nullptr;
    TMap<int, UStaticMesh*> library;
    TMap<int, class UFont*> fonts;
    TArray<PM*> soil;
    PM *ocean, *dome, *fx, *streak, *storm;
    SM *trail, *plane, *cabin, *hands[4], *cargo[8], *rig[4], *ring;
    TArray<class UPointLightComponent*> lights;
    class UPointLightComponent* flash;
    class USkyLightComponent* skylight;
    TArray<FCraft> craft;
    TArray<FLoot> loot;
    TArray<FObstacle> boxes;
    TArray<FTrace> traces;
    TArray<FPuff> puffs;
    TArray<FNotice> feed;
    TArray<FShard> debris;
    TArray<V> towns;
    TArray<FThrown> thrown;
    TArray<float> heights, roads, scars;
    TArray<int> houses;
    FUnit team[Squad];
    FUnit& me = team[0];
    FRandomStream rng;
    int seed = 0, alive = Squad, rank = 0, meds = 1, ammo[4] = {64, 0, 0, 0}, mags[4] = {16, 0, 0, 0};
    int primary = 0, qa = 0, shot = 0, mark = -1, spectate = -1;
    bool minimap = true, observing = false, clean = false, map = false, paused = false, muted = false, stats = false,
         help = false, aiming = false, crouch = false, running = false, grounded = false, swimming = false,
         testing = false;
    V eye = V::ZeroVector, lastHit = V::ZeroVector, safe = V::ZeroVector, drop = V::ZeroVector;
    double pitch = -13, look = 180, ads = 0, recoil = 0, kick = 0, shake = 0, hurt = 0, sway = 0, lean = 0, hit = 0,
           kill = 0, reload = 0, heal = 0;
    double time = 0, flight = 0, zone = 550, step = 0, announce = 0, action = 0, flashT = 0, draw = 0, scare = 0,
           frame = 0, stormTick = 0;
    int frames = 0, code = 0, frameN = 0, stage = 0;
    double survival = 0, frameT = 0, real = 0, gameOver = 0, sensitivity = .14, grace = 0, fade = 0;
    FString note, result;
    R gaze = R::ZeroRotator;
    V transport = V::ZeroVector;
    V cargoRoute = V::ZeroVector;
    explicit FMatch(ABreakerMode* a);
    ~FMatch();
    template <class T> T* Part()
    {
        T* c = NewObject<T>(root);
        c->SetMobility(EComponentMobility::Movable);
        if constexpr (TIsDerivedFrom<T, UPrimitiveComponent>::Value)
        {
            c->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            c->SetGenerateOverlapEvents(false);
        }
        c->RegisterComponent();
        return c;
    }
    double Rand(double a = 0, double b = 1) { return rng.FRandRange(a, b); }
    int Pick(int max) { return rng.RandRange(0, max - 1); }
    bool Key(FKey k) { return pc->IsInputKeyDown(k); }
    bool Tap(FKey k) { return pc->WasInputKeyJustPressed(k); }
    void Message(FString s, double life = 2.2)
    {
        note = s;
        announce = life;
    }
    void Log(FString s)
    {
        feed.Insert({s, 4.}, 0);
        if (feed.Num() > 4)
            feed.Pop();
    }
    UStaticMesh* Asset(int key);
    SM* Place(int key, V p, R r = R::ZeroRotator, double size = 1, double limit = 0);
    ISM* Batch(int key, double far);
    void Surface(PM* mesh, FGeo& geo, UMaterialInterface* mat);
    void Setup();
    void Terrain();
    void Chunk(int x, int y);
    void Crater(V p, double r);
    void City();
    void Chart();
    double H(double x, double y) const;
    double H(V v) const { return H(v.X, v.Y); }
    V Ground(V v) const { return {v.X, v.Y, H(v)}; }
    int Obstacle(V p, V extent, SM* obj = nullptr, int house = -1, int part = 0, double hp = 100);
    void Start();
    void Tick(double dt);
    void Control(double dt);
    void Pilot(int id, double dt, double gas, double steer, double lift);
    void Board(int id, int k);
    int Nearby(int kind);
    void Take(int id, int k);
    void Collect(V p, int gun, bool rare = false);
    void Bot(int id, double dt);
    void Move(int id, double dt, V want);
    double Floor(V p);
    bool Clear(V p, V q);
    int Ray(V p, V dir, double& len);
    void Damage(int i, double power, int from);
    void Fire(int id, V dir);
    void Blast(V p, double r, int from);
    void Collapse(int idx, double power);
    void Puff(V p, V velocity, double size, double life, C c);
    void Effects(double dt);
    void Storm();
    void View(double dt);
    void Draw();
    void Test();
    void RoundCheck();
    void Check();
    bool checking = false, roundcheck = false;
    int errors = 0;
    V Eye(int id) const;
    void Cue(int id, float gain = 1, float rate = 1);
    void Music();
};
