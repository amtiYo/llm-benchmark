#include "Match.h"
#include "Engine/Font.h"
#include "Framework/Application/SlateApplication.h"
#include "Fonts/FontMeasure.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "CanvasItem.h"
#include "Fonts/CompositeFont.h"
#include "Fonts/SlateFontInfo.h"

void AFieldHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* mode = Cast<ABreakerMode>(GetWorld()->GetAuthGameMode());
    if (!mode || !mode->Game || !Canvas)
        return;
    FMatch& m = *mode->Game;
    auto& u = m.me;
    using L = FLinearColor;
    const L white(.95, .97, .99), black(.006, .011, .016, .84), light(.66, .8, .86), gold(1, .52, .094),
        aqua(.18, .89, .82), red(1, .16, .08);
    double S = FMath::Min(Canvas->SizeX / 1440., Canvas->SizeY / 810.), w = Canvas->SizeX / S, h = Canvas->SizeY / S,
           X = w * .5, Y = h * .5;
    static auto Load = [](const TCHAR* f)
    {
        return MakeShared<FCompositeFont>(NAME_None, FPaths::EngineContentDir() / TEXT("Slate/Fonts") / f,
                                          EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
    };
    static auto heavy = Load(TEXT("Roboto-Black.ttf")), thin = Load(TEXT("Roboto-BoldCondensed.ttf")),
                mono = Load(TEXT("DroidSansMono.ttf"));
    auto Text = [&](FString t, double x, double y, double size, L color, int anchor = 0, int font = 0)
    {
        int pt = FMath::Max(8, FMath::RoundToInt(size * S * .75));
        auto& face = m.fonts.FindOrAdd(1000 * font + pt);
        if (!face)
        {
            face = NewObject<UFont>(mode);
            face->FontCacheType = EFontCacheType::Runtime;
            face->LegacyFontSize = pt;
            face->GetMutableInternalCompositeFont() = *(font == 1 ? heavy : font == 2 ? mono : thin);
            mode->Bank.Add(face);
        }
        FCanvasTextItem item({x * S, y * S}, FText::FromString(t), face, color);
        if (anchor)
        {
            float width = 0, ht = 0;
            GetTextSize(t, width, ht, face, 1.f);
            item.Position.X -= width * (anchor == 1 ? .5 : 1.);
        }
        item.EnableShadow(L(0, 0, 0, .91), {1.1 * S, 1.1 * S});
        Canvas->DrawItem(item);
    };
    auto Box = [&](double x, double y, double a, double b, L l) { DrawRect(l, x * S, y * S, a * S, b * S); };
    auto Line = [&](double x, double y, double a, double b, L c, double l = 1.5)
    { DrawLine(x * S, y * S, a * S, b * S, c, l * S); };
    auto Circle = [&](double x, double y, double r, L c, double l = 1.5)
    {
        for (int i = 0; i < 96; i++)
        {
            double a = i * PI / 48, b = (i + 1) * PI / 48;
            Line(x + r * cos(a), y + r * sin(a), x + r * cos(b), y + r * sin(b), c, l);
        }
    };
    auto Diamond = [&](double x, double y, double r, L c)
    {
        for (double s : {-1., 1.})
            for (double a : {-1., 1.})
                Line(x + r * s, y, x, y + r * a, c, 2);
    };
    auto Num = [](int n) { return FString::Printf(TEXT("%02d"), n); };
    auto Label = [&](V p, FString name, L c)
    {
        if (((p - m.eye) | m.gaze.Vector()) <= 0)
            return;
        V uv = Project(p * 100.);
        double x = uv.X / S, y = uv.Y / S;
        if (x < 85 || x > w - 85 || y < 115 || y > h - 128)
            return;
        Diamond(x, y, 7, c);
        Text(name, x, y - 31, 15, c, 1);
        Text(FString::FromInt(Dist(u.p, p)) + TEXT(" M"), x, y + 12, 12, white, 1, 2);
    };
    if (m.clean && !m.rank && !m.paused && !m.help)
        return;
    if (m.observing && m.rank > 1 && !m.paused)
    {
        Box(X - 217, h - 98, 434, 60, black);
        Text(FString::Printf(TEXT("%s    /    ECHO %02d    /    %02d LEFT"),
                             m.alive == 1 ? TEXT("SURVIVOR") : TEXT("OBSERVING"), m.spectate, m.alive),
             X, h - 92, 20, gold, 1);
        Text(TEXT("<   >     CYCLE          SPACE    RESULTS          ENTER    REPLAY"), X, h - 65, 14, white, 1);
        return;
    }
    if (m.rank || m.paused || m.help)
    {
        Box(0, 0, w, h, L(.004, .012, .02, .71));
        Box(X - 263, Y - 219, 526, 4, m.rank > 1 ? red : gold);
        if (m.rank)
        {
            Text(m.rank == 1 ? TEXT("VICTORY") : TEXT("SIGNAL LOST"), X, Y - 173, 58, white, 1, 1);
            Text(m.result, X, Y - 91, 19, m.rank == 1 ? aqua : gold, 1);
            Text(FString::Printf(TEXT("#%02d / 36       %02d KILLS       %02d:%02d"), m.rank, u.kills,
                                 int(m.survival) / 60, int(m.survival) % 60),
                 X, Y - 10, 25, white, 1, 2);
            if (m.rank > 1)
                Text(m.alive > 1 ? TEXT("SPACE   WATCH SURVIVORS") : TEXT("SPACE   VIEW WINNER"), X, Y + 63, 17, aqua,
                     1);
            Text(TEXT("ENTER   NEXT ISLAND           X   EXIT"), X, Y + 118, 19, gold, 1);
        }
        else
        {
            Text(m.paused ? TEXT("PAUSED") : TEXT("FIELD GUIDE"), X, Y - 198, 32, white, 1, 1);
            const TCHAR* lines[] = {TEXT("SPACE   Jump / deploy        SHIFT   Sprint / dive"),
                                    TEXT("LMB   Fire         RMB   Aim         R   Reload"),
                                    TEXT("E   Loot          Q   Swap          G   Throw          H   Heal"),
                                    TEXT("F   Enter / exit          A / D   Steer          W / S   Throttle"),
                                    TEXT("Helicopter     SPACE   Climb          CTRL   Descend"),
                                    TEXT("TAB   Map          M   Mute          F3   Performance")};
            for (int i = 0; i < 6; i++)
                Text(lines[i], X, Y - 128 + i * 34, 18, white, 1);
            if (m.paused)
            {
                Text(FString::Printf(TEXT("<    LOOK     %.2f    >"), m.sensitivity), X, Y + 94, 17, aqua, 1, 2);
                Text(TEXT("ESC   CONTINUE       ENTER   NEW MATCH       X   EXIT"), X, Y + 178, 18, gold, 1);
            }
            else
                Text(TEXT("F1    RETURN"), X, Y + 178, 18, gold, 1);
        }
        return;
    }
    bool cabin = u.phase == Cabin, foot = u.phase == Foot;
    if (m.map)
    {
        Box(0, 0, w, h, L(.005, .012, .018, .89));
        double size = h * .83, f = size / 1024., xx = X - 90, yy = Y;
        DrawTexture(m.chart, (xx - size * .5) * S, (yy - size * .5) * S, size * S, size * S, 0, 0, 1, 1);
        auto mx = [&](V p) { return xx + p.Y * f; };
        auto my = [&](V p) { return yy - p.X * f; };
        for (int i = -4; i <= 4; i++)
        {
            double k = i * size / 8;
            Line(xx + k, yy - size * .5, xx + k, yy + size * .5, L(1, 1, 1, .13), 1);
            Line(xx - size * .5, yy + k, xx + size * .5, yy + k, L(1, 1, 1, .13), 1);
        }
        if (m.zone < 530)
            Circle(mx(m.safe), my(m.safe), m.zone * f, aqua, 2.4);
        if (cabin)
            Line(xx, yy - size * .45, xx, yy + size * .45, white, 1);
        for (auto& c : m.craft)
            if (c.hp > 0)
                Box(mx(c.p) - 2, my(c.p) - 2, 5, 5, aqua);
        for (int i = 0; i < m.towns.Num(); i++)
        {
            V p = m.towns[i];
            bool pick = m.mark == i;
            Diamond(mx(p), my(p), pick ? 11 : 5, pick ? gold : white);
            Text(Districts[i], mx(p), my(p) - 28, 15, pick ? gold : white, 1);
        }
        if (m.stage == 2 || (m.stage >= 3 && m.loot.IsValidIndex(m.shot) && m.loot[m.shot].mesh))
            Diamond(mx(m.drop), my(m.drop), 9, red);
        Circle(mx(u.p), my(u.p), 6, gold, 3);
        V d = u.p + Dir(m.look) * 38;
        Line(mx(u.p), my(u.p), mx(d), my(d), gold, 3);
        double side = xx + size * .5 + 41;
        Text(TEXT("ISLAND  /  ") + FString::FromInt(m.seed), side, Y - 193, 18, gold, 0, 2);
        Text(TEXT("DROP GRID"), side, Y - 166, 33, white, 0, 1);
        Text(TEXT("A   /   D     Select district"), side, Y - 91, 19, white);
        Text(m.mark < 0 ? TEXT("NO MARKER") : Districts[m.mark], side, Y - 54, 20, gold);
        Text(TEXT("Vehicle"), side + 19, Y + 16, 16, aqua);
        Box(side, Y + 22, 8, 8, aqua);
        Text(TEXT("Supply drop"), side + 19, Y + 44, 16, red);
        Diamond(side + 4, Y + 53, 5, red);
        Text(TEXT("TAB    CLOSE"), side, Y + 155, 17, white, 0, 2);
        return;
    }
    if (m.hurt > .03)
    {
        Box(0, 0, w, h, L(.58, .018, .009, .17 * m.hurt));
        double a = FMath::DegreesToRadians((m.lastHit - u.p).Rotation().Yaw - m.look);
        for (int i = -8; i < 8; i++)
            Line(X + sin(a + i * .054) * 116, Y - cos(a + i * .054) * 116, X + sin(a + (i + 1) * .054) * 116,
                 Y - cos(a + (i + 1) * .054) * 116, L(1, .04, .01, m.hurt), 5.);
    }
    bool outside = Dist(u.p, m.safe) > m.zone && foot;
    if (outside)
    {
        Box(0, 0, w, h, L(.045, .32, .72, .15));
        Text(TEXT("OUTSIDE STORM EYE"), X, 108, 22, red, 1);
        Label(m.Ground(m.safe) + V(0, 0, 5), TEXT("SAFE"), aqua);
    }
    // Compass and match counters
    for (int i = -10; i <= 10; i++)
    {
        int deg = FMath::RoundToInt(m.look / 5) * 5 + i * 5, j = (deg % 360 + 360) % 360;
        double x = X + (deg - m.look) * 5.45;
        if (FMath::Abs(x - X) > 260)
            continue;
        const TCHAR* card[] = {TEXT("N"), TEXT("NE"), TEXT("E"), TEXT("SE"),
                               TEXT("S"), TEXT("SW"), TEXT("W"), TEXT("NW")};
        if (j % 45 == 0)
            Text(card[j / 45], x, 24, 17, white, 1, 1);
        else if (j % 15 == 0)
            Text(FString::FromInt(j), x, 26, 13, light, 1, 2);
        Line(x, 50, x, j % 15 == 0 ? 43 : 47, white, 1.25);
    }
    Line(X - 5, 57, X, 51, gold, 2);
    Line(X + 5, 57, X, 51, gold, 2);
    Text(Num((FMath::RoundToInt(m.look) % 360 + 360) % 360), X, 61, 15, gold, 1, 2);
    Box(w - 212, 31, 174, 43, black);
    Box(w - 212, 31, 3, 43, aqua);
    Text(Num(m.alive), w - 194, 36, 25, white, 0, 1);
    Text(TEXT("LEFT"), w - 155, 46, 13, light);
    Text(Num(u.kills), w - 108, 36, 25, white, 0, 1);
    Text(TEXT("KIA"), w - 70, 46, 13, light);
    Text(FString::Printf(TEXT("%02d:%02d   /   %03d M"), int(m.time) / 60, int(m.time) % 60, int(m.zone)), w - 38, 83,
         14, outside ? red : white, 2, 2);
    for (int i = 0; i < m.feed.Num(); i++)
        Text(m.feed[i].txt, w - 38, 119 + i * 20, 13, white, 2, 2);
    if (m.mark >= 0)
        Label(m.towns[m.mark] + V(0, 0, 9), Districts[m.mark], gold);
    if ((m.stage == 2 || (m.stage >= 3 && m.loot.IsValidIndex(m.shot) && m.loot[m.shot].mesh)))
        Label(m.drop + V(0, 0, 2), TEXT("AIRDROP"), red);
    if (m.stats)
        Text(FString::Printf(TEXT("%.1f FPS"), m.frame), w - 38, h - 29, 13, white, 2, 2);
    if (m.muted)
        Text(TEXT("MUTED"), 38, h - 30, 14, white);
    if (cabin)
    {
        Box(41, 36, 5, 57, gold);
        Box(46, 36, 212, 57, L(.005, .012, .02, .55));
        Text(TEXT("BREAKER"), 60, 27, 42, white, 0, 1);
        Text(TEXT("SOLO   //   ") + FString::FromInt(m.seed), 62, 77, 14, light, 0, 2);
        Box(X - 175, h - 168, 350, 58, black);
        Box(X - 156, h - 154, 86, 30, gold);
        Text(TEXT("SPACE"), X - 113, h - 150, 17, L(.008, .015, .022), 1, 1);
        Text(TEXT("JUMP"), X - 47, h - 157, 28, white, 0, 1);
        Text(FString::Printf(TEXT("%02d S"), 30 - int(m.flight)), X + 151, h - 151, 18, gold, 2, 2);
        Box(X - 175, h - 111, 350 * (1. - m.flight / 30), 3, gold);
        Text(TEXT("TAB    DROP MAP                F1    CONTROLS"), X, h - 84, 15, white, 1);
        return;
    }
    int town = 0;
    for (int i = 1; i < m.towns.Num(); i++)
        if (Dist(m.towns[i], u.p) < Dist(m.towns[town], u.p))
            town = i;
    Box(39, 34, 4, 43, gold);
    Text(Districts[town], 55, 30, 23, white, 0, 1);
    Text(TEXT("TAB  /  MAP"), 56, 62, 13, light, 0, 2);
    if (foot && m.minimap && m.ads < .4)
    {
        constexpr double side = 154, range = 202;
        double cx = 39 + side * .5, cy = 93 + side * .5, scale = side / range;
        V center = Flat(u.p);
        center.X = FMath::Clamp(center.X, -411., 411.);
        center.Y = FMath::Clamp(center.Y, -411., 411.);
        auto pos = [&](V p) { return FVector2D(cx + (p.Y - center.Y) * scale, cy - (p.X - center.X) * scale); };
        auto visible = [&](V p) { return FMath::Abs(p.Y - center.Y) < 97. && FMath::Abs(p.X - center.X) < 97.; };
        Box(37, 91, side + 4, side + 4, L(.011, .026, .032, .64));
        DrawTexture(m.chart, 39 * S, 93 * S, side * S, side * S, (center.Y + 512. - range * .5) / 1024.,
                    (512. - center.X - range * .5) / 1024., range / 1024., range / 1024., L(1, 1, 1, .8));
        for (double k : {-.25, 0., .25})
        {
            Line(cx + k * side, 93, cx + k * side, 93 + side, L(1, 1, 1, .12), 1);
            Line(39, cy + k * side, 39 + side, cy + k * side, L(1, 1, 1, .12), 1);
        }
        for (auto& c : m.craft)
            if (c.hp > 0 && c.driver < 0 && visible(c.p))
            {
                auto pt = pos(c.p);
                Box(pt.X - 2, pt.Y - 2, 4, 4, aqua);
            }
        for (auto& a : m.loot)
            if (a.mesh && visible(a.p))
            {
                auto pt = pos(a.p);
                Diamond(pt.X, pt.Y, 2.1, a.rare ? gold : white);
            }
        for (int i = 0; i < 256; i++)
        {
            V a = m.safe + Dir(i * 360. / 256) * m.zone, b = m.safe + Dir((i + 1) * 360. / 256) * m.zone;
            if (visible(a) && visible(b))
            {
                auto p = pos(a), q = pos(b);
                Line(p.X, p.Y, q.X, q.Y, aqua, 2);
            }
        }
        if (m.time > 42 && Dist(m.safe, u.p) > m.zone * .62)
        {
            V d = (m.safe - u.p).GetSafeNormal2D();
            auto q = pos(center + d * 76);
            Diamond(q.X, q.Y, 5, aqua);
        }
        auto player = pos(u.p);
        V d = Dir(m.look);
        if (visible(u.p))
        {
            Line(player.X, player.Y, player.X + 14 * d.Y, player.Y - 14 * d.X, gold, 2.5);
            Circle(player.X, player.Y, 4, white, 2);
        }
        Text(TEXT("N"), cx, 94, 12, white, 1, 1);
    }
    for (auto& v : m.thrown)
        if (Dist(v.p, m.eye) < 11 && ((v.p - m.eye) | m.gaze.Vector()) > 0)
        {
            V q = Project((v.p + V(0, 0, .24)) * 100.);
            Diamond(q.X / S, q.Y / S, 9, red);
        }
    if (!foot)
    {
        double ht = u.p.Z - FMath::Max(0., m.H(u.p));
        Text(FString::Printf(TEXT("%03d"), int(ht)), X - 213, Y - 34, 37, white, 2, 1);
        Text(TEXT("ALT   M"), X - 214, Y + 11, 14, white, 2, 2);
        for (int i = 0; i <= 30; i++)
            Line(X - 190, Y - 125 + i * 8, X - 190 + (i % 5 == 0 ? 14 : 7), Y - 125 + i * 8, white, 1);
        Box(X - 196, Y + 115 - 240 * Clamp01(ht / 280), 25, 4, gold);
        Text(FString::Printf(TEXT("%.0f M/S"), -u.vel.Z), X + 182, Y - 8, 20, white);
        if (m.mark < 0)
            Label(m.towns[town] + V(0, 0, 4), Districts[town], gold);
        Text(u.phase == Freefall ? TEXT("SPACE   DEPLOY CANOPY      /      SHIFT   DIVE")
                                 : TEXT("W A S D    STEER      /      SHIFT   DESCEND"),
             X, h - 94, 17, white, 1);
    }
    else
    {
        Box(39, h - 115, 244, 74, black);
        Box(39, h - 115, 4, 74, aqua);
        Text(Num(FMath::CeilToInt(u.hp)), 54, h - 109, 24, white, 0, 1);
        Text(TEXT("H   + ") + Num(m.meds), 137, h - 101, 14, light, 0, 2);
        Text(TEXT("G   ") + Num(m.code), 218, h - 101, 14, gold, 0, 2);
        Box(55, h - 72, 210, 6, L(.12, .15, .18));
        Box(55, h - 72, 2.1 * u.armor, 6, aqua);
        Box(55, h - 61, 210, 9, L(.12, .15, .18));
        Box(55, h - 61, 2.1 * FMath::Max(0., u.hp), 9, u.hp < 35 ? red : white);
        if (u.vehicle >= 0)
        {
            auto& v = m.craft[u.vehicle];
            Text(Rides[v.type], w - 40, h - 125, 22, white, 2, 1);
            Text(FString::Printf(TEXT("%03d KM/H   %03d HULL"), int(FMath::Abs(v.speed) * 3.6), int(v.hp)), w - 40,
                 h - 87, 18, aqua, 2, 2);
            Text(v.type == 3 ? TEXT("SPACE   UP      CTRL   DOWN      F   EXIT") : TEXT("F   EXIT VEHICLE"), w - 40,
                 h - 56, 15, white, 2);
        }
        else if (!m.swimming)
        {
            Text(Guns[u.gun], w - 43, h - 129, 20, white, 2, 1);
            Text(Num(m.mags[u.gun]), w - 126, h - 100, 47, m.mags[u.gun] < 5 ? gold : white, 2, 1);
            Text(TEXT("/ ") + Num(m.ammo[u.gun]), w - 40, h - 82, 21, light, 2, 2);
        }
        if (m.ads < .65)
        {
            double gap = 7 + m.sway * 4 + m.kick * 6;
            for (double i : {-1., 1.})
            {
                Line(X + gap * i, Y, X + (gap + 7) * i, Y, white, 1.7);
                Line(X, Y + i * gap, X, Y + i * (gap + 7), white, 1.7);
            }
        }
        Box(X - 1.6, Y - 1.6, 3.2, 3.2, m.ads > .6 ? red : white);
        if (m.hit > 0)
            for (int a : {1, -1})
                for (int b : {1, -1})
                    Line(X + a * 7, Y + b * 7, X + a * 15, Y + b * 15, m.kill > 0 ? red : gold, 2.4);
        FString prompt;
        if (m.reload > 0 || m.heal > 0)
            prompt = m.heal > 0 ? TEXT("TREATING") : TEXT("RELOADING");
        else if (u.vehicle < 0)
        {
            int i = m.Nearby(1), v = m.Nearby(2);
            if (i >= 0)
                prompt = FString(TEXT("E    TAKE    /    ")) + Guns[m.loot[i].gun];
            else if (v >= 0)
                prompt = FString(TEXT("F    BOARD    /    ")) + Rides[m.craft[v].type];
        }
        if (!prompt.IsEmpty())
        {
            Box(X - 136, Y + 88, 272, 37, black);
            Text(prompt, X, Y + 96, 16, gold, 1);
        }
        for (auto& a : m.loot)
            if (a.mesh && Dist(a.p, u.p) < 22 && m.Clear(m.eye, a.p + V(0, 0, .9)))
            {
                V q = Project((a.p + V(0, 0, 1.05)) * 100.);
                if (q.Z > 0)
                    Diamond(q.X / S, q.Y / S, 5, a.rare ? gold : aqua);
            }
    }
    if (m.announce > 0)
        Text(m.note, X, h - 159, 17, gold, 1);
}
