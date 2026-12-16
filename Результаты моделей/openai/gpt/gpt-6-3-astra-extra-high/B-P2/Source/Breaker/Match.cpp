#include "Match.h"
#include "AssetCompilingManager.h"
#include "Soundscape.h"
#include "Kismet/GameplayStatics.h"
#include "Camera/CameraComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/Engine.h"
#include "UnrealClient.h"
#include "Misc/Paths.h"
ABreakerMode::ABreakerMode()
{
    HUDClass = AFieldHUD::StaticClass();
    DefaultPawnClass = nullptr;
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = true;
}
void ABreakerMode::BeginPlay()
{
    Super::BeginPlay();
    Game = new FMatch(this);
    Game->Start();
}
void ABreakerMode::EndPlay(const EEndPlayReason::Type reason)
{
    delete Game;
    Game = nullptr;
    Super::EndPlay(reason);
}
void ABreakerMode::Tick(float dt)
{
    Super::Tick(dt);
    if (Game)
        Game->Tick(dt);
}
FMatch::FMatch(ABreakerMode* a) : mode(a), world(a->GetWorld()), pc(world->GetFirstPlayerController())
{
    root = world->SpawnActor<AActor>();
    audio = new FSoundscape;
}
FMatch::~FMatch()
{
    delete audio;
}
void FMatch::Cue(int id, float gain, float rate)
{
    audio->Play(id, gain, rate);
}
void FMatch::Music()
{
    float speed = me.vehicle < 0 ? 0 : FMath::Abs(craft[me.vehicle].speed);
    int type = me.vehicle < 0 ? 0 : craft[me.vehicle].type;
    audio->Loop(20,
                me.phase == Cabin      ? .036
                : me.phase == Freefall ? .81
                : me.phase == Chute    ? .45
                                       : .17 + speed * .006,
                me.phase == Freefall ? 1.32 : 1.);
    double pass = 1. - Smooth(0, 17, FMath::Abs(time - 102));
    audio->Loop(
        21,
        me.phase == Cabin ? .65 : FMath::Max(pass * .36, FMath::Max(0., 1. - (eye - transport).Size() * .007) * .62),
        time > 102 ? .88 : 1.04);
    for (int j = 1; j <= 3; j++)
    {
        float gain = type == j ? .54 : 0, rate = .84 + speed * .016, pan = 0, dist = 0;
        for (auto& c : craft)
            if (c.driver > 0 && c.type == j)
            {
                V off = c.p - eye;
                float volume = .48 / (1. + off.Size() * .048);
                if (volume > gain)
                {
                    gain = volume;
                    dist = off.Size();
                    pan = off.GetSafeNormal() | gaze.RotateVector(V(0, 1, 0));
                    rate = .86 + FMath::Abs(c.speed) * .016;
                }
            }
        audio->Loop(21 + j, gain, rate, pan, dist);
    }
    audio->Loop(25, rank ? .07 : me.phase == Cabin ? .21 : me.phase != Foot ? .28 : alive <= 6 ? .26 : .095);
    audio->Loop(26, me.phase == Foot ? .41 * Smooth(6, 0, me.p.Z) : 0);
}
void FMatch::Start()
{
    seed = FMath::RandRange(10000, 99999);
    FParse::Value(FCommandLine::Get(), TEXT("seed="), seed);
    rng.Initialize(seed);
    testing = FParse::Param(FCommandLine::Get(), TEXT("tour"));
    stats = testing;
    checking = FParse::Param(FCommandLine::Get(), TEXT("verifybreaker"));
    roundcheck = FParse::Param(FCommandLine::Get(), TEXT("roundcheck"));
    auto t = FPlatformTime::Seconds();
    Setup();
    Terrain();
    City();
    Chart();
    FAssetCompilingManager::Get().FinishAllCompilation();
    skylight->RecaptureSky();
    UE_LOG(LogTemp, Display, TEXT("ISLAND seed=%d obstacles=%d %.2fs"), seed, boxes.Num(),
           FPlatformTime::Seconds() - t);
    trail = Place(235, V::ZeroVector);
    plane = Place(235, V::ZeroVector);
    cabin = Place(236, V::ZeroVector);
    for (int i = 0; i < 8; i++)
        cargo[i] = Place(i < 2 ? 215 : 214, V::ZeroVector);
    for (int i = 0; i < 4; i++)
    {
        hands[i] = Place(220 + i, V::ZeroVector);
        hands[i]->SetCastShadow(false);
        rig[i] = Place(240 + i, V::ZeroVector);
        rig[i]->SetCastShadow(false);
    }
    ring = Place(238, V::ZeroVector);
    ring->SetVisibility(false);
    int recruit = 1;
    for (int k = 0; k < craft.Num(); k++)
    {
        if (craft[k].type == 2 && FMath::Abs(craft[k].p.Y) < 240 && k < craft.Num() - 6 && recruit < 5)
            team[recruit++].preferred = k;
    }
    for (int k = 2; k < craft.Num(); k++)
        if (craft[k].type == 3)
            team[recruit++].preferred = k;
    cargoRoute = safe + Dir(Rand(0, 360)) * 93;
    for (int i = 1; i < Squad; i++)
    {
        auto& u = team[i];
        u.goal = towns[Pick(towns.Num())] + V(Rand(-29, 29), Rand(-29, 29), 0);
        if (u.preferred >= 0)
            u.goal = craft[u.preferred].p;
        u.dive = FMath::Clamp((u.goal.X + 355.) / 23. + Rand(-3, 3), 1.5, 29.);
        for (int j = 0; j < 4; j++)
            u.person[j] = Place(210 + j, V::ZeroVector);
        u.silk = Place(225, V::ZeroVector);
        u.silk->SetVisibility(false);
    }
    transport = V(-345, 0, 276);
    me.p = transport;
    code = 2;
    audio->Init(root);
    View(.01);
    Draw();
    UE_LOG(LogTemp, Display, TEXT("BREAKER READY %.2fs"), FPlatformTime::Seconds() - t);
}
void FMatch::Tick(double dt)
{
    frameT += dt;
    frameN++;
    real += dt;
    if (frameT >= 1.)
    {
        frame = frameN / frameT;
        frameN = 0;
        frameT = 0;
        if (testing || stats)
            UE_LOG(LogTemp, Display, TEXT("FRAME %.2ffps t=%.1f state=%d alive=%d XYZ %.1f %.1f %.1f"), frame, time,
                   int(me.phase), alive, me.p.X, me.p.Y, me.p.Z);
    }
    if (Tap(EKeys::F3))
        stats = !stats;
    if (Tap(EKeys::F1) && !rank)
        help = !help;
    if (Tap(EKeys::F2))
        clean = !clean;
    if (Tap(EKeys::N))
        minimap = !minimap;
    if (help)
    {
        if (Tap(EKeys::Escape))
            help = false;
        return;
    }
    if (rank > 1 && Tap(EKeys::SpaceBar))
        observing = !observing;
    if (Tap(EKeys::M))
    {
        muted = !muted;
        audio->SetMuted(muted || paused);
    }
    if (Tap(EKeys::Escape) || Tap(EKeys::P))
    {
        if (map || help)
        {
            map = false;
            help = false;
        }
        else
        {
            paused = !paused;
            audio->SetMuted(paused || muted);
        }
    }
    if (paused || rank)
    {
        if (Tap(EKeys::Enter))
        {
            UGameplayStatics::OpenLevel(world, TEXT("/Engine/Maps/Entry"));
            return;
        }
        if (Tap(EKeys::X))
        {
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (paused)
        {
            if (Tap(EKeys::Left))
                sensitivity = FMath::Max(.04, sensitivity - .02);
            if (Tap(EKeys::Right))
                sensitivity = FMath::Min(.44, sensitivity + .02);
            return;
        }
    }
    if (checking || (roundcheck && !FParse::Param(FCommandLine::Get(), TEXT("profilebreaker"))))
        dt = .05;
    dt = FMath::Clamp(dt, .0005, .064);
    if (rank)
    {
        gameOver += dt;
        if (alive == 1)
            dt *= .23;
    }
    if (rank > 1 && (!observing && gameOver < 1))
        dt *= .45;
    if (time < .64 && time + dt >= .64)
        skylight->RecaptureSky();
    time += dt;
    flight = FMath::Max(0., time - 3.);
    transport = V(-345 + 23 * flight, 0, 276 + sin(time * .55) * 1.15);
    if (!rank && (Tap(EKeys::Tab) || Tap(EKeys::B)))
        map = !map;
    if (map)
    {
        if (Tap(EKeys::Right) || Tap(EKeys::D))
            mark = (mark + 1) % 9;
        if (Tap(EKeys::Left) || Tap(EKeys::A))
            mark = (mark + 8 + 9) % 9;
        if (Tap(EKeys::Enter))
            map = false;
    }
    for (double* timer : {&action, &hit, &kill, &announce, &scare, &grace, &flashT})
        *timer = FMath::Max(0., *timer - dt);
    for (int k = feed.Num() - 1; k >= 0; k--)
        if ((feed[k].t -= dt) <= 0)
            feed.RemoveAt(k);
    if (!rank || (rank > 1 && alive > 1))
    {
        for (auto& c : craft)
            if (c.driver < 0 && c.hp > 0 && c.type == 3)
            {
                double h = FMath::Max(H(c.p), 0.) + .06;
                if (c.p.Z > h + .12)
                {
                    c.vz -= dt * 7.;
                    c.p.Z += c.vz * dt;
                    if (c.p.Z <= h + .12 && c.vz < -10)
                    {
                        c.hp = 0;
                        c.body->SetVisibility(false);
                        c.blades->SetVisibility(false);
                        Blast(c.p, 6.6, -1);
                    }
                }
            }
        zone = FMath::Lerp(595., 1., Clamp01((time - 42) / 270.));
        if (time > 312)
            zone = FMath::Max(0., 1. - (time - 312) * .17);
        if (time > 42 && stage == 0)
        {
            Message(TEXT("STORM FRONT    /    ZONE CLOSING"));
            Cue(12);
            stage++;
        }
        if (time > 102 && stage == 1)
        {
            stage++;
            drop = Ground(cargoRoute);
            drop.Z = 216;
            ring->SetVisibility(true);
            Message(TEXT("AIRDROP INBOUND    /    CHECK MAP"));
            Cue(12);
        }
        if (stage == 2)
        {
            drop.Z -= dt * 9.;
            Pose(ring, drop);
            if (drop.Z <= H(drop))
            {
                drop = Ground(drop);
                ring->SetVisibility(false);
                shot = loot.Num();
                Collect(drop, 3, true);
                stage++;
            }
        }
        for (int i = 0; i < Squad; i++)
        {
            auto& u = team[i];
            if (!u.Alive())
                continue;
            u.cool -= dt;
            if (!i)
                Control(dt);
            else
                Bot(i, dt);
            if (u.Alive() && u.phase == Foot && ((u.p - safe).Size2D() > zone || zone <= 0))
            {
                Damage(i, dt * (zone > 170 ? 3. : zone > 50 ? 8. : zone > 4 ? 15. : 35.), -1);
                if (alive == 1)
                    break;
            }
        }
        if (alive == 1 && me.Alive())
        {
            survival = time;
            result = TEXT("LAST SURVIVOR");
            rank = 1;
            Cue(13);
            map = false;
        }
    }
    if (rank > 1)
    {
        bool change = Tap(EKeys::Right) || Tap(EKeys::Left);
        for (int i = 0; i < Squad && (change || spectate < 1 || !team[spectate].Alive()); i++)
        {
            spectate = (FMath::Max(0, spectate) + (Tap(EKeys::Left) ? Squad - 1 : 1)) % Squad;
            change = false;
        }
    }
    for (int i = thrown.Num() - 1; i >= 0; i--)
    {
        auto& v = thrown[i];
        v.vel.Z -= dt * 12.7;
        V next = v.p + v.vel * dt;
        double dist = V::Distance(next, v.p);
        V dir = v.vel.GetSafeNormal();
        int obstacle = Ray(v.p, dir, dist);
        if (obstacle >= 0)
        {
            auto& box = boxes[obstacle];
            V q = v.p + dir * dist;
            V half = (box.hi - box.lo) * .5;
            V diff = (q - (box.hi + box.lo) * .5) / half;
            int axis = diff.GetAbs().GetMax() == FMath::Abs(diff.X) ? 0
                       : FMath::Abs(diff.Y) > FMath::Abs(diff.Z)    ? 1
                                                                    : 2;
            v.vel[axis] *= -1.;
            v.vel *= .41;
            v.p = q - dir * .035;
        }
        else
        {
            v.p = next;
            double h = FMath::Max(0., H(v.p)) + .065;
            if (v.p.Z < h)
            {
                v.p.Z = h;
                v.vel.Z *= -.23;
                v.vel.X *= .64;
                v.vel.Y *= .64;
            }
        }
        if ((v.t -= dt) <= 0)
        {
            Blast(v.p, 8.5, 0);
            thrown.RemoveAtSwap(i);
        }
    }
    if (testing)
        Test();
    if (checking)
        Check();
    if (roundcheck)
        RoundCheck();
    View(dt);
    Draw();
    Effects(dt);
    Music();
}
void FMatch::View(double dt)
{
    bool in = me.phase == Cabin;
    Pose(trail, transport + V(-81. + sin(time * .35) * 6., -1. + sin(time * .34) * 6., -14. + sin(time * .68) * 2.),
         R(2., -7., -9. + sin(time) * 4.));
    plane->SetVisibility(!in && time < 130);
    cabin->SetVisibility(in);
    trail->SetVisibility(time < 75);
    if (time < 78)
        Pose(in ? cabin : plane, transport);
    else
        Pose(plane, cargoRoute + V(0, 43 * (time - 102), 218), R(1, 90, -4));
    for (int i = 0; i < 8; i++)
    {
        cargo[i]->SetVisibility(in);
        if (in)
        {
            V p = i == 0   ? V(-2.78, -1.34, 0)
                  : i == 1 ? V(-1.84, 1.38, 0)
                           : V(.15 + .82 * ((i - 2) / 2), i % 2 ? 1.72 : -1.72, 0);
            Pose(cargo[i], transport + p, R(0, i == 0 ? 160 : i == 1 ? -126 : i % 2 ? -90 : 90, 0));
        }
    }
    for (int j = 0; j < 5; j++)
    {
        lights[j]->SetVisibility(in);
        if (in)
            Pose(lights[j], transport + (j == 0   ? V(-2.82, -1.32, 2.14)
                                         : j == 1 ? V(-2.82, 1.32, 2.14)
                                                  : V((j - 2) * 3., .12, 2.85)));
    }
    flash->SetIntensity(flashT > 0 ? 3.5f : 0.f);
    shake *= exp(-dt * 7);
    hurt *= exp(-dt * 2.7);
    recoil *= exp(-dt * 10);
    kick *= exp(-dt * 17);
    draw *= exp(-dt * 7);
    ads = FMath::FInterpTo(ads, aiming && action <= 0 ? 1. : 0., dt, 17.);
    double speed = me.vel.Size2D();
    sway = FMath::FInterpTo(sway, me.phase == Foot && me.vehicle < 0 && grounded ? Clamp01(speed * .14) : 0., dt, 9.);
    double wave = sin(me.walk), bob = cos(2 * me.walk);
    if (sway > .2 && sin(me.walk * 2) > 0 && step <= 0)
    {
        Cue(swimming ? 15 : 11, swimming ? .26 : .52, Rand(.88, 1.1));
        step = .235;
    }
    step -= dt;
    eye = Eye(0);
    R offset = R(0, 0, 0);
    if (in)
    {
        eye += V(1.25, 0, sin(time * 3.1) * .025);
        offset.Roll = .71 * sin(time * .95);
    }
    if (me.phase == Foot && me.vehicle < 0)
    {
        eye += V(0, 0, .026 * bob * sway + .003 * sin(time * 2.7));
        offset.Roll = wave * sway * .72;
    }
    else if (me.vehicle >= 0)
    {
        auto& v = craft[me.vehicle];
        offset.Roll = v.roll * .78;
        offset.Pitch = v.pitch * .85;
        if (Key(EKeys::RightMouseButton))
        {
            eye = v.p + v.Rot().RotateVector(v.type == 1   ? V(2.64, 0, 1.4)
                                             : v.type == 2 ? V(4.62, 0, 1.12)
                                                           : V(3.4, 0, .79));
            offset.Roll = offset.Pitch = 0;
        }
    }
    if (rank > 1)
    {
        eye = me.p + V(0, 0, .59 + 1.05 * exp(-gameOver * 3));
        offset.Roll = 24 * (1 - exp(-gameOver * 3));
    }
    gaze = R(pitch + recoil + shake * sin(time * 67), look + shake * cos(time * 83), offset.Roll) +
           R(offset.Pitch, 0, 0);
    if (observing && spectate > 0)
    {
        auto& watch = team[spectate];
        V focus = Eye(spectate);
        V d = R(18., watch.yaw + 18., 0).Vector();
        double maxDist = watch.vehicle >= 0 ? 11. : 4.8;
        Ray(focus, -d, maxDist);
        eye = focus - d * FMath::Max(.15, maxDist - .18);
        gaze = (focus + Dir(watch.yaw) * 2 - eye).Rotation();
        ads = 0;
        running = false;
    }
    camera->SetActorLocationAndRotation(100. * eye, gaze);
    camera->GetCameraComponent()->SetFieldOfView(
        FMath::Lerp(95. + (running ? 3. : 0.) + (me.phase == Freefall ? 11. : 0.), me.gun == 3 ? 40. : 66., ads));
    bool arms = me.Alive() && me.vehicle < 0 && me.phase == Foot && !swimming;
    for (int i = 0; i < 4; i++)
    {
        hands[i]->SetVisibility(arms && me.gun == i);
        bool show = me.Alive() && (i == 0   ? me.phase == Chute
                                   : i == 1 ? me.phase == Freefall
                                   : i == 2 ? swimming && me.vehicle < 0 && me.phase == Foot
                                            : in);
        rig[i]->SetVisibility(show);
        if (show)
        {
            if (i == 3)
                Pose(rig[i], transport + V(1.25, 0, 0), R(0, 180, 0));
            else
                Pose(rig[i], eye, gaze + R(sin(time * 3) * 1.42, 0, cos(time * 1.72) * 2.1), .6);
        }
    }
    if (arms)
    {
        double down =
            FMath::Max3(draw, reload > 0 ? sin(PI * reload / 1.65) : 0., heal > 0 ? sin(PI * heal / 2.3) : 0.);
        V v = Kit::Aim(me.gun) * ads + V(-.05 * kick, .012 * wave * sway * (1 - ads),
                                         .008 * bob * sway * (1 - ads) + .002 * sin(time * 3) - .14 * down);
        R r = R(kick * 2.7 - 17 * down, down * 21, down * -36);
        Pose(hands[me.gun], eye + gaze.RotateVector(v * .48), (gaze.Quaternion() * r.Quaternion()).Rotator(), .48);
    }
}
void FMatch::Draw()
{
    for (int i = 1; i < Squad; i++)
    {
        auto& u = team[i];
        if (!u.Alive())
            continue;
        bool show = u.phase != Cabin && u.vehicle < 0;
        bool detailed = show && (eye - u.p).Size() < 51;
        for (int j = 0; j < 4; j++)
            u.person[j]->SetVisibility(show && (j == 3 ? !detailed : detailed));
        if (!show)
            continue;
        R r(0, u.yaw, 0);
        if (detailed)
        {
            Pose(u.person[0], u.p + V(0, 0, .034 * sin(2 * u.walk)), r);
            for (int s : {-1, 1})
                Pose(u.person[s > 0 ? 2 : 1], u.p + r.RotateVector({0, .1 * s, .9}),
                     R(s * 31 * sin(u.walk) * Clamp01(u.vel.Size2D() * .25), u.yaw, 0));
        }
        else
            Pose(u.person[3], u.p, r);
        if (u.phase == Chute)
            Pose(u.silk, u.p, r);
    }
    for (auto& c : craft)
        if (c.hp > 0)
        {
            Pose(c.body, c.p, c.Rot());
            if (c.blades)
                Pose(c.blades, c.p + c.Rot().RotateVector(V(0, 0, 3.54)),
                     c.Rot() + R(0, c.driver >= 0 ? time * 1270. : 0., 0));
        }
}
void FMatch::Test()
{
    frames++;
    if (frames % 112 == 85)
    {
        FString file = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() /
                                                         FString::Printf(TEXT("QA/frame%d.png"), frames / 112));
        FScreenshotRequest::RequestScreenshot(file, false, false);
    }
    if (frames % 112)
        return;
    grace = 80.;
    int n = frames / 112;
    if (n == 1)
    {
        me.phase = Freefall;
        me.p = V(-219, 32, 280);
        pitch = -41;
        look = 8;
    }
    if (n == 2)
    {
        me.phase = Chute;
        me.p = towns[0] + V(-67, -28, 66);
        pitch = -32;
        look = 14;
    }
    if (n == 3)
    {
        me.phase = Foot;
        me.p = towns[0] + V(2, -3, .1);
        pitch = -6;
        look = 29;
        me.gun = 1;
        mags[1] = 30;
        code = 4;
    }
    if (n == 4)
        map = true;
    if (n == 5)
    {
        map = false;
        Board(0, 0);
    }
    if (n == 6)
    {
        Board(0, -1);
        Board(0, 1);
        craft[1].p.Z += 110;
        pitch = -16;
    }
    if (n == 7)
    {
        Board(0, -1);
        Board(0, 3);
    }
    if (n == 8)
    {
        Board(0, -1);
        me.phase = Foot;
        me.p = towns[1] + V(28, 0, .2);
        look = 180;
        pitch = 0;
        me.gun = 3;
    }
    if (n == 9)
    {
        Blast(towns[1] + V(20, 0, .5), 8., 0);
        look = 146;
    }
    if (n == 10)
    {
        me.p = craft.Last().p + V(0, 4, 0);
        me.p.Z = 1.28;
        me.phase = Foot;
        me.vehicle = -1;
        look = 176;
        pitch = -4;
        me.gun = 2;
    }
    if (n == 11)
    {
        me.p = towns[0] + V(9., 0., 0.);
        look = 180;
        pitch = 0;
        me.gun = 1;
        team[1].phase = Foot;
        team[1].p = towns[0] + V(0, 0, .1);
        team[1].yaw = 0;
    }
    if (n == 12)
    {
        grace = 0;
        Damage(0, 200., 1);
    }
    if (n >= 13)
        FPlatformMisc::RequestExit(false);
}
