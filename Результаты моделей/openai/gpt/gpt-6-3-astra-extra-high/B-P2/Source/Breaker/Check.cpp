#include "Match.h"
#include "Soundscape.h"
#include "InputKeyEventArgs.h"
#include "Engine/GameViewportClient.h"
#include "UnrealClient.h"
void FMatch::Check()
{
    // Opt-in deterministic smoke test. Inject into this game only.
    ++qa;
    auto event = [&](FKey key, bool down)
    {
        pc->InputKey(FInputKeyEventArgs(world->GetGameViewport()->Viewport, FInputDeviceId::CreateFromInternalId(0),
                                        key, down ? IE_Pressed : IE_Released, down ? 1.f : 0.f, false,
                                        FPlatformTime::Cycles64()));
    };
    auto press = [&](int t, FKey key, int duration = 3)
    {
        if (qa == t)
            event(key, true);
        if (qa == t + duration)
            event(key, false);
    };
    auto Expect = [&](bool ok, const TCHAR* what)
    {
        UE_LOG(LogTemp, Display, TEXT("BREAKCHECK %s %s"), ok ? TEXT("OK") : TEXT("FAIL"), what);
        if (!ok)
            ++errors;
    };
    auto snap = [&](const TCHAR* what)
    {
        FScreenshotRequest::RequestScreenshot(
            FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("QA") / what), false, false);
    };
    if (qa == 3)
        Expect(FSoundscape::CheckBank(), TEXT("offline audio mix and mute"));
    press(16, EKeys::Tab);
    press(23, EKeys::D);
    if (qa == 29)
        Expect(map && mark == 0, TEXT("map + marker"));
    press(32, EKeys::Tab);
    press(45, EKeys::SpaceBar);
    press(55, EKeys::W, 116);
    if (qa == 68)
        Expect(me.phase == Freefall && me.p.Z < 269, TEXT("jump + freefall"));
    press(151, EKeys::SpaceBar);
    press(159, EKeys::LeftShift, 274);
    if (qa == 167)
        Expect(me.phase == Chute, TEXT("canopy"));
    if (qa < 860)
        grace = 3.;
    if (qa == 9)
    {
        for (int i = 1; i < Squad; i++)
            team[i].dive += 34.;
    }
    if (qa == 455)
    {
        Expect(me.phase == Foot && me.p.X > -260, TEXT("land"));
        me.p = loot[0].p - V(1.3, 0, 0);
        look = 8;
        pitch = -6;
    }
    press(465, EKeys::E);
    if (qa == 474)
        Expect(me.gun > 0 && !loot[0].mesh, TEXT("loot"));
    press(476, EKeys::RightMouseButton, 32);
    if (qa == 490)
    {
        Expect(ads > .94, TEXT("ADS"));
        snap(TEXT("aim.png"));
    }
    press(492, EKeys::LeftMouseButton, 10);
    if (qa == 505)
        Expect(mags[me.gun] < Capacity[me.gun], TEXT("fire"));
    press(515, EKeys::R);
    if (qa == 555)
    {
        Expect(mags[me.gun] == Capacity[me.gun], TEXT("reload"));
        me.hp = 41;
    }
    press(558, EKeys::H);
    if (qa == 615)
    {
        Expect(me.hp > 97, TEXT("heal"));
        me.p = craft[0].p + V(0, 1.8, 0);
    }
    press(618, EKeys::F);
    press(625, EKeys::W, 16);
    if (qa == 640)
        Expect(me.vehicle == 0 && craft[0].speed > 1, TEXT("drive"));
    press(643, EKeys::F);
    if (qa == 655)
    {
        Expect(me.vehicle < 0, TEXT("exit"));
        me.p = craft[1].p + V(0, 1.8, 0);
    }
    press(658, EKeys::F);
    press(664, EKeys::SpaceBar, 34);
    if (qa == 698)
    {
        UE_LOG(LogTemp, Display, TEXT("BREAKCHECK cockpit %d z=%.1f pilot=%d"), me.vehicle, craft[1].p.Z - towns[0].Z,
               craft[1].driver);
        Expect(me.vehicle == 1 && craft[1].p.Z > towns[0].Z + 5, TEXT("climb"));
        snap(TEXT("flight.png"));
    }
    press(700, EKeys::F);
    if (qa == 715)
        Expect(me.phase == Chute, TEXT("bail out"));
    if (qa == 766)
    {
        me.phase = Foot;
        me.p = craft[3].p + V(0, 1.8, 0);
    }
    press(768, EKeys::F);
    press(776, EKeys::W, 21);
    if (qa == 794)
        Expect(me.vehicle == 3 && craft[3].speed > 1, TEXT("pilot boat"));
    press(800, EKeys::F);
    press(829, EKeys::G);
    if (qa == 838)
        Expect(thrown.Num() == 1, TEXT("throw"));
    if (qa == 877)
        Expect(thrown.IsEmpty(), TEXT("detonation"));
    if (qa == 815)
    {
        me.p = towns[0] + V(6, 0, 0);
        V p = towns[0] + V(20, 0, 0);
        double h = H(p);
        Blast(p, 8.5, 0);
        Expect(H(p) < h - .7, TEXT("deformation"));
        int n = 0;
        for (auto& b : boxes)
            if (b.house >= 0 && b.hp <= 0)
                n++;
        Expect(n > 0, TEXT("destruction"));
    }
    if (qa % 500 == 0)
    {
        int kills = 0, driving = 0, equip = 0;
        for (auto& u : team)
        {
            kills += u.kills;
            driving += u.vehicle >= 0;
            equip += u.gun != 0;
        }
        UE_LOG(LogTemp, Display, TEXT("BREAKCHECK t=%.1f alive=%d kills=%d vehicles=%d equipped=%d"), time, alive,
               kills, driving, equip);
    }
    if (qa > 840 && !rank)
        grace = 2.;
    if (qa == 1950)
        snap(TEXT("midgame.png"));
    if (rank || qa > 6900)
    {
        Expect(alive == 1 && rank == 1, TEXT("last survivor"));
        UE_LOG(LogTemp, Display, TEXT("BREAKCHECK %s"), errors ? TEXT("FAILED") : TEXT("PASS"));
        FPlatformMisc::RequestExit(false);
    }
}

// Exercise ordinary spawn timers, incoming damage, the end screen and map
// travel at a fixed simulation step. No actor is repositioned or protected.
void FMatch::RoundCheck()
{
    static int firstSeed = -1;
    static bool started = false;
    static int endFrame = 0;
    static double startedAt = 0.;
    static double last = 0;
    static TArray<double> times;
    double now = FPlatformTime::Seconds();
    if (last > 0 && !endFrame)
        times.Add(1000. * (now - last));
    last = now;
    if (!started)
    {
        started = true;
        firstSeed = seed;
        startedAt = FPlatformTime::Seconds();
        UE_LOG(LogTemp, Display, TEXT("ROUNDTEST flight %d"), seed);
    }
    if (++qa % 250 == 0)
        UE_LOG(LogTemp, Display, TEXT("ROUNDTEST %d frames, elapsed %.2fs, match %.1fs, hp %.1f, alive %d, rank %d"),
               qa, FPlatformTime::Seconds() - startedAt, time, me.hp, alive, rank);
    auto press = [&](int t, FKey key, int duration = 3)
    {
        if (qa == t || qa == t + duration)
            pc->InputKey(FInputKeyEventArgs(
                world->GetGameViewport()->Viewport, FInputDeviceId::CreateFromInternalId(0), key,
                qa == t ? IE_Pressed : IE_Released, qa == t ? 1.f : 0.f, false, FPlatformTime::Cycles64()));
    };
    auto snap = [&](const TCHAR* name)
    {
        FScreenshotRequest::RequestScreenshot(
            FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("QA") / name), false, false);
    };
    // Separate real-time measurement with the unmodified game clock.
    // Avoid synchronous viewport readbacks while timing the renderer.
    static const bool timing = FParse::Param(FCommandLine::Get(), TEXT("profilebreaker"));
    if (timing)
    {
        double elapsed = now - startedAt;
        if (times.Num() && times.Last() > 33.34)
            UE_LOG(LogTemp, Display, TEXT("SLOWFRAME %.1f ms at %.2f sec"), times.Last(), elapsed);
        press(670, EKeys::SpaceBar);
        press(675, EKeys::W, 690);
        press(685, EKeys::LeftShift, 975);
        press(2030, EKeys::E);
        press(2180, EKeys::RightMouseButton, 135);
        press(2200, EKeys::LeftMouseButton, 78);
        press(2540, EKeys::D, 185);
        press(2850, EKeys::Tab);
        press(2990, EKeys::Tab);
        if (qa >= 4000 || elapsed > 56.)
        {
            times.Sort();
            UE_LOG(LogTemp, Display,
                   TEXT("REALTIME %d frames avg %.1f FPS median %.2fms p95 %.2fms p99 %.2fms max %.2fms"),
                   times.Num(), times.Num() / elapsed, times[times.Num() / 2], times[(times.Num() - 1) * 95 / 100],
                   times[(times.Num() - 1) * 99 / 100], times.Last());
            FPlatformMisc::RequestExit(false);
        }
        return;
    }
    if (endFrame && qa < endFrame && qa == 45)
    {
        bool ok = me.phase == Cabin && alive == Squad && rank == 0 && seed != firstSeed;
        UE_LOG(LogTemp, Display, TEXT("ROUNDTEST %s second island %d"), ok ? TEXT("PASS") : TEXT("FAIL"), seed);
        FPlatformMisc::RequestExit(false);
    }
    press(141, EKeys::SpaceBar);
    press(143, EKeys::W, 115);
    press(148, EKeys::LeftShift, 226);
    if (qa == 193)
        snap(TEXT("skydive.png"));
    if (qa == 421)
        snap(TEXT("touchdown.png"));
    if (rank && !endFrame)
    {
        endFrame = qa;
        times.Sort();
        if (!times.IsEmpty())
        {
            UE_LOG(LogTemp, Display,
                   TEXT("ROUNDTEST %d frames avg %.1f FPS median %.2fms p95 %.2fms p99 %.2fms max %.2fms"),
                   times.Num(), times.Num() / (now - startedAt), times[times.Num() / 2],
                   times[(times.Num() - 1) * 95 / 100], times[(times.Num() - 1) * 99 / 100], times.Last());
        }
        UE_LOG(LogTemp, Display, TEXT("ROUNDTEST place %d after %.1f seconds"), rank, survival);
    }
    if (endFrame)
    {
        if (qa == endFrame + 15)
            snap(TEXT("results.png"));
        if (rank > 1)
            press(endFrame + 24, EKeys::SpaceBar);
        if (qa == endFrame + 54)
            snap(TEXT("observer.png"));
        press(endFrame + 73, EKeys::Enter);
    }
    if (qa > 6900 || (qa > endFrame + 144 && endFrame))
        FPlatformMisc::RequestExit(false);
}
