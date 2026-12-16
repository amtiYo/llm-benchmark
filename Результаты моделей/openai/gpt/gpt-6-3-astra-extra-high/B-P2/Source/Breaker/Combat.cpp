#include "Match.h"
#include "Soundscape.h"
#include "Components/PointLightComponent.h"

V FMatch::Eye(int id) const
{
    const auto& u = team[id];
    return u.vehicle >= 0 ? craft[u.vehicle].Seat() : u.p + V(0, 0, !id && crouch ? 1.06 : 1.66);
}
int FMatch::Ray(V p, V d, double& len)
{
    V inv(1 / (d.X + 1.e-13), 1 / (d.Y + 1.e-13), 1 / (d.Z + 1.e-13));
    int best = -1;
    for (int k = 0; k < boxes.Num(); k++)
    {
        const auto& b = boxes[k];
        if (b.hp <= 0)
            continue;
        V a = (b.lo - p) * inv, c = (b.hi - p) * inv;
        V lo = a.ComponentMin(c), hi = a.ComponentMax(c);
        double near = lo.GetMax(), far = hi.GetMin();
        if (near > .035 && near < len && near <= far)
        {
            best = k;
            len = near;
        }
    }
    for (double l = .5; l < len; l += 1.25)
    {
        V q = p + d * l;
        if (q.Z < FMath::Max(H(q), 0.))
        {
            double a = FMath::Max(0., l - 1.25), b = l;
            for (int j = 0; j < 5; j++)
            {
                double m = .5 * (a + b);
                V s = p + d * m;
                if (s.Z < FMath::Max(0., H(s)))
                    b = m;
                else
                    a = m;
            }
            len = b;
            return -2;
        }
    }
    return best;
}
bool FMatch::Clear(V a, V b)
{
    double l = (b - a).Size();
    return Ray(a, (b - a).GetSafeNormal(), l) == -1;
}
void FMatch::Puff(V p, V vel, double size, double life, C c)
{
    if (puffs.Num() < 540 && Dist(p, eye) < 480)
        puffs.Add({p, vel, size, life, life, c});
}
void FMatch::Collapse(int idx, double dmg)
{
    auto& b = boxes[idx];
    if (b.hp <= 0 || !b.mesh || b.part == 0)
        return;
    b.hp -= dmg;
    if (b.hp > 0)
        return;
    SM* obj = b.mesh;
    V center = (b.hi + b.lo) * .5;
    obj->SetVisibility(false);
    if (Dist(center, eye) < 145.)
        for (int j = 0; j < 20 && debris.Num() < 220; j++)
        {
            V q = V(Rand(b.lo.X, b.hi.X), Rand(b.lo.Y, b.hi.Y), Rand(b.lo.Z, b.hi.Z));
            double size = Rand(.08, .64);
            debris.Add({q, V(Rand(-5., 5.), Rand(-5., 5.), Rand(2, 8)), V(size, size * Rand(.52, 1.), size * .28),
                        R(Rand(0, 180), Rand(-180, 180), 0), j % 4 ? C(130, 123, 110) : C(79, 70, 56),
                        Rand(1.7, 3.8)});
        }
    int supports = 0, roof = -1;
    for (int j = 0; j < boxes.Num(); j++)
    {
        auto& v = boxes[j];
        if (v.mesh == obj)
            v.hp = 0;
        if (b.house >= 0 && v.house == b.house && v.hp > 0)
        {
            if (v.part == 5)
                roof = j;
            else if (v.part > 0)
                supports++;
        }
    }
    for (int j = 0; j < 14; j++)
        Puff(center + V(Rand(-1, 1), Rand(-1, 1), Rand(-1, 1)), V(Rand(-1, 1), Rand(-1, 1), Rand(0, 1.5)),
             Rand(1., 3.), Rand(1, 3), C(136, 122, 103, 170));
    if (roof >= 0 && supports <= 5)
        Collapse(roof, 500);
    if (b.part == 5)
        Place(108, Ground(center), R::ZeroRotator, .89, 240);
    if (b.part == 16)
        Blast(Ground(center) + V(0, 0, 1), 10, 0);
}
void FMatch::Damage(int i, double dmg, int from)
{
    auto& u = team[i];
    if (alive <= 1 || !u.Alive() || u.phase == Cabin || (!i && grace > 0))
        return;
    double soak = FMath::Min(u.armor, dmg * .64);
    u.armor -= soak;
    u.hp -= dmg - soak;
    if (from == 0 && i != 0)
    {
        hit = .2;
        Cue(6, .28, 1.2);
    }
    if (!i)
    {
        hurt = 1;
        shake = .45;
        lastHit = from < 0 ? me.p : team[from].p;
        heal = 0;
        if (scare <= 0)
        {
            Cue(5, .67, Rand(.87, 1.1));
            scare = .32;
        }
    }
    if (u.hp > 0)
    {
        if (i && from >= 0 && from != i)
        {
            u.target = from;
            u.anger = 3.5;
            u.think = 0;
        }
        return;
    }
    --alive;
    if (u.vehicle >= 0)
    {
        craft[u.vehicle].driver = -1;
        u.vehicle = -1;
    }
    if (from >= 0 && i != from)
        team[from].kills++;
    if (i)
    {
        if (from == 0)
        {
            kill = 1.6;
            Cue(7);
            Message(FString::Printf(TEXT("HOSTILE DOWN    /    %02d"), me.kills));
        }
        if (u.phase == Foot && u.p.Z >= 0)
            Collect(u.p, FMath::Max(1, u.gun));
        for (auto* mesh : u.person)
            mesh->SetVisibility(false);
        u.silk->SetVisibility(false);
        if (u.phase == Foot && u.p.Z > 0)
            Place(213, u.p + V(0, 0, .24), R(-90, u.yaw, 0), 1, 80);
    }
    else
    {
        survival = time;
        rank = alive + 1;
        result = from < 0 ? TEXT("LOST TO THE STORM") : FString::Printf(TEXT("ELIMINATED BY   /   ECHO %02d"), from);
        spectate = from > 0 ? from : -1;
        Cue(14);
        map = false;
    }
    auto Name = [](int k)
    {
        return k < 0 ? FString(TEXT("STORM")) : k ? FString::Printf(TEXT("ECHO %02d"), k) : FString(TEXT("YOU"));
    };
    Log(Name(from) + TEXT("    >    ") + Name(i));
}
void FMatch::Blast(V p, double r, int from)
{
    double gain = 1. / (1. + Dist(eye, p) * .025);
    Cue(4, gain, Rand(.82, 1.12));
    shake = FMath::Max(shake, gain * 1.6);
    Crater(p, r * .76);
    for (int j = 0; j < 30; j++)
    {
        V d = V(Rand(-1, 1), Rand(-1, 1), Rand(.1, 1.5)).GetSafeNormal();
        Puff(p + d * r * .28, d * Rand(1, r), Rand(1., r * .8), Rand(.27, .75),
             j % 2 ? C(251, 127, 39, 45) : C(255, 215, 119, 42));
        Puff(p + d * r * .29, d * Rand(1., 3.), Rand(2., r), Rand(2., 5.), C(67, 63, 59, 200));
        traces.Add({p, p + d * Rand(2, r * 1.6), .21, C(255, 160, 50, 0)});
    }
    for (int i = 0; i < boxes.Num(); i++)
    {
        auto& b = boxes[i];
        if (b.hp <= 0 || !b.mesh)
            continue;
        double d = (p - p.ComponentMax(b.lo).ComponentMin(b.hi)).Size();
        if (d < r)
            Collapse(i, 320 * (1. - d / r));
    }
    for (int i = 0; i < Squad; i++)
    {
        double d = (team[i].p - p).Size();
        if (d < r)
            Damage(i, 148 * (1. - d / r), from);
    }
    for (auto& c : craft)
        if (c.hp > 0 && (c.p - p).Size() < r)
        {
            c.hp -= 118 * (1. - (c.p - p).Size() / r);
            if (c.hp <= 0)
            {
                c.body->SetVisibility(false);
                if (c.blades)
                    c.blades->SetVisibility(false);
                if (c.driver >= 0)
                {
                    int id = c.driver;
                    Board(id, -1);
                    Damage(id, 57, from);
                }
                Blast(c.p, 6.6, from);
            }
        }
}
void FMatch::Fire(int id, V dir)
{
    auto& u = team[id];
    int gun = u.gun;
    bool mounted = u.vehicle >= 0;
    V a = Eye(id);
    if (!id)
        a = eye;
    double cone = id ? (.018 + .024 * Clamp01((u.p - me.p).Size() / 160))
                     : (mounted     ? .008
                        : ads > .82 ? .00085
                                    : .007 + sway * .009);
    if (id && u.target == 0)
        cone *= 1.44;
    V d = (dir + V(Rand(-cone, cone), Rand(-cone, cone), Rand(-cone, cone))).GetSafeNormal();
    double l = 800;
    int k = Ray(a, d, l), enemy = -1, vehicle = -1;
    bool head = false;
    for (int i = 0; i < Squad; i++)
    {
        auto& t = team[i];
        if (!t.Alive() || i == id || t.phase == Cabin || t.vehicle >= 0)
            continue;
        V mid = Eye(i) - V(0, 0, .63);
        double f = (mid - a) | d;
        if (f <= 0 || f > l)
            continue;
        V o = a + d * f - mid;
        if (o.Size2D() < (id ? .39 : .49) && o.Z > -.99 && o.Z < .89)
        {
            enemy = i;
            head = o.Z > .46;
            l = f;
        }
    }
    for (int i = 0; i < craft.Num(); i++)
    {
        const auto& v = craft[i];
        if (v.hp <= 0 || i == u.vehicle)
            continue;
        V q = v.p + V(0, 0, 1);
        double f = (q - a) | d;
        if (f > 0 && f < l && (a + d * f - q).Size() < 1.74)
        {
            vehicle = i;
            l = f;
            enemy = -1;
        }
    }
    V b = a + d * l;
    u.cool = mounted ? .235 : Delay[gun];
    if (id)
        u.cool += Rand(.14, .37);
    V muzzle = id        ? a + d * .6
               : mounted ? a + d * 2. + V(0, 0, -.32)
                         : a + gaze.RotateVector((Kit::Tip(gun) + Kit::Aim(gun) * ads) * .48);
    traces.Add({muzzle, b, .07, C(255, 193, 90, 0)});
    Puff(muzzle, d * .8, .32, .067, C(255, 199, 89, 44));
    if (!id)
    {
        if (!mounted)
        {
            --mags[gun];
            V eject = gaze.RotateVector(V(.21, .08, -.064));
            debris.Add({a + eject, gaze.RotateVector(V(.06, Rand(1.2, 2.4), Rand(.6, 1.3))), V(.032, .009, .009),
                        gaze, C(194, 145, 67, 140), .73});
        }
        flashT = .05;
        Pose(flash, muzzle);
        kick = 1;
        recoil += gun == 3 ? 1.52 : mounted ? .5 : .82;
        look += Rand(-.24, .24);
        pitch += Rand(.13, .41) * (ads > .8 ? .55 : 1.);
        shake = .16;
    }
    else if (--u.rounds <= 0)
    {
        u.cool = 2.4;
        u.rounds = Capacity[gun];
    }
    audio->Play(mounted ? 3 : gun, id ? .44 / (1 + Dist(a, eye) * .028) : .94, Rand(.92, 1.07) * (mounted ? .76 : 1.),
                id ? ((a - eye).GetSafeNormal() | gaze.RotateVector(V(0, 1, 0))) : 0., id ? (a - eye).Size() : 0.);
    double power = mounted ? (id ? 28 : 55) : Power[gun];
    if (enemy >= 0)
        Damage(enemy, power * (head ? 1.86 : 1.) * (id ? .61 : 1.), id);
    else if (vehicle >= 0)
    {
        auto& v = craft[vehicle];
        v.hp -= power;
        if (!id)
            hit = .17;
        if (v.hp <= 0)
        {
            if (v.driver >= 0)
            {
                int driver = v.driver;
                Board(driver, -1);
                Damage(driver, 68, id);
            }
            v.body->SetVisibility(false);
            if (v.blades)
                v.blades->SetVisibility(false);
            Blast(v.p, 7., id);
        }
    }
    else if (k >= 0)
        Collapse(k, power * .76);
    if (l < 780)
    {
        if (mounted)
            Blast(b, id ? 2.2 : 3.8, id);
        else
        {
            for (int i = 0; i < 4; i++)
                Puff(b - d * .1, V(Rand(-1, 1), Rand(-1, 1), Rand(.2, 2)), Rand(.14, .43), .48,
                     C(179, 166, 135, 150));
            if (k == -2 && gun == 3 && id == 0)
                Crater(b, 1.8);
        }
    }
}
