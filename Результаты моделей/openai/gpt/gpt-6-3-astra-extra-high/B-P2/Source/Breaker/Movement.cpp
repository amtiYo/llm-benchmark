#include "Match.h"
double FMatch::Floor(V p)
{
    double f = FMath::Max(H(p), -1.25);
    for (const auto& b : boxes)
    {
        if (b.hp <= 0 || p.X < b.lo.X - .21 || p.X > b.hi.X + .21 || p.Y < b.lo.Y - .21 || p.Y > b.hi.Y + .21)
            continue;
        if (p.Z + .53 >= b.hi.Z)
            f = FMath::Max(f, b.hi.Z);
    }
    return f;
}
int FMatch::Nearby(int kind)
{
    int best = -1;
    double nearest = kind == 1 ? 3.15 : 5.4;
    if (kind == 1)
    {
        for (int i = 0; i < loot.Num(); i++)
        {
            auto& a = loot[i];
            double d = (a.p - me.p).Size();
            if (a.mesh && d < nearest && Clear(Eye(0), a.p + V(0, 0, .68)))
            {
                nearest = d;
                best = i;
            }
        }
    }
    else
    {
        for (int i = 0; i < craft.Num(); i++)
        {
            auto& c = craft[i];
            double d = (c.p - me.p).Size();
            if (c.hp > 0 && c.driver < 0 && d < nearest)
            {
                nearest = d;
                best = i;
            }
        }
    }
    return best;
}
void FMatch::Take(int id, int k)
{
    auto& a = loot[k];
    if (!a.mesh)
        return;
    auto& u = team[id];
    u.gun = a.gun;
    u.armor = FMath::Min(100., u.armor + (a.rare ? 85. : 46.));
    a.mesh->SetVisibility(false);
    a.mesh = nullptr;
    if (id == 0)
    {
        code = FMath::Min(4, code + 1);
        meds = FMath::Min(5, meds + 1);
        primary = a.gun;
        ammo[primary] += Capacity[primary] * 3;
        mags[primary] = Capacity[primary];
        ammo[0] += 16;
        reload = 0;
        draw = 1;
        Cue(8);
        Message(FString(Guns[primary]) +
                (a.rare ? TEXT("    /    +85 PLATE    +1 MED") : TEXT("    /    +46 PLATE    +1 MED")));
    }
    else
        u.rounds = Capacity[u.gun];
}
void FMatch::Board(int id, int k)
{
    auto& u = team[id];
    if (k < 0)
    {
        auto& c = craft[u.vehicle];
        c.driver = -1;
        c.speed = 0;
        u.vehicle = -1;
        u.p = c.p + Dir(c.yaw + 90) * 2.22;
        u.p.Z = FMath::Max(u.p.Z + .34, H(u.p));
        if (c.type == 3 && u.p.Z - H(u.p) > 6)
            u.phase = Chute;
    }
    else
    {
        if (craft[k].driver >= 0)
            return;
        u.vehicle = k;
        craft[k].driver = id;
        u.p = craft[k].p;
    }
    u.vel = V::ZeroVector;
    if (!id)
    {
        crouch = false;
        heal = reload = 0;
        running = aiming = swimming = false;
        pitch = 0;
        ads = 0;
        draw = 1;
        Cue(8, .63, .74);
        if (k >= 0)
        {
            look = craft[k].yaw;
            Message(Rides[craft[k].type]);
        }
    }
}
void FMatch::Pilot(int id, double dt, double gas, double steer, double lift)
{
    auto& u = team[id];
    auto& v = craft[u.vehicle];
    bool air = v.type == 3, boat = v.type == 2;
    v.speed = FMath::FInterpTo(v.speed, gas * (air ? 52. : boat ? 32. : 26.), dt, gas ? 1.55 : 2.66);
    v.yaw += steer * dt * (air ? 72 : boat ? 61 : 84) * (v.speed < -.5 ? -1 : 1);
    V d = Dir(v.yaw), r = Dir(v.yaw + 90);
    V q = v.p + d * v.speed * dt;
    if (air)
    {
        v.vz = FMath::FInterpTo(v.vz, lift * 14., dt, 2.4);
        q.Z = FMath::Clamp(q.Z + v.vz * dt, FMath::Max(H(q), 0.) + .06, 240.);
    }
    else if (!boat)
        q.Z = FMath::Max(H(q) + .09, -.38);
    else
        q.Z = .075 * sin(time * 2.35);
    double roll = air    ? steer * 11.
                  : boat ? steer * 4 + sin(time * 2.7) * 1.95
                         : FMath::RadiansToDegrees(atan((H(q - r) - H(q + r)) * .5));
    double slope = air    ? -v.speed * .12
                   : boat ? 1.8 * cos(time * 2.1) + v.speed * .07
                          : FMath::RadiansToDegrees(atan((H(q + d * 2) - H(q - d * 2)) * .25));
    v.pitch = FMath::FInterpTo(v.pitch, slope, dt, 7.);
    v.roll = FMath::FInterpTo(v.roll, roll, dt, 6.);
    bool block = boat ? H(q) > -.13 : !air && H(q) < -.54;
    for (int j = 0; j < boxes.Num(); j++)
    {
        auto& b = boxes[j];
        if (boat && b.part < 60)
            continue;
        if (b.hp <= 0 || b.hi.Z <= q.Z + .4 || b.lo.Z >= q.Z + 2.35 || q.X < b.lo.X - 1.22 || q.X > b.hi.X + 1.22 ||
            q.Y < b.lo.Y - 1.22 || q.Y > b.hi.Y + 1.22)
            continue;
        if (FMath::Abs(v.speed) > 11 && b.mesh)
            Collapse(j, 170);
        if (b.hp > 0)
        {
            block = true;
            break;
        }
    }
    for (const auto& other : craft)
    {
        if (&other == &v || other.hp <= 0 || FMath::Abs(other.p.Z - q.Z) > 2.35)
            continue;
        if (Dist(other.p, q) < 3.15 && Dist(other.p, v.p) > Dist(other.p, q))
        {
            block = true;
            break;
        }
    }
    if (!block)
        v.p = q;
    else
        v.speed *= -.12;
    u.p = v.p;
    u.yaw = v.yaw;
    if (id == 0)
    {
        look = v.yaw + FMath::Clamp(FRotator::NormalizeAxis(look - v.yaw +
                                                            steer * dt *
                                                                (air    ? 72
                                                                 : boat ? 61
                                                                        : 84) *
                                                                (v.speed < -.5 ? -1 : 1)),
                                    -115., 115.);
    }
    if (FMath::Abs(v.speed) > 4 && Rand() < dt * 22)
        Puff(v.p - d * 2.5, -d * 1.3 + V(0, 0, .7), boat ? 2.45 : .87, 1.8,
             boat ? C(213, 234, 236, 163) : C(168, 144, 108, 118));
}
void FMatch::Move(int id, double dt, V want)
{
    auto& u = team[id];
    bool air = u.phase != Foot;
    if (air)
    {
        if (u.phase == Cabin)
        {
            u.p = transport;
            return;
        }
        double height = u.p.Z - FMath::Max(H(u.p), 0.);
        if (u.phase == Freefall && (height < 35 || (!id && Tap(EKeys::SpaceBar)) || (id && height < 65)))
        {
            u.phase = Chute;
            if (!id)
            {
                Cue(10);
                shake = 1.;
                Message(TEXT("CANOPY OPEN    /    STEER TO LAND"));
            }
            else
                u.silk->SetVisibility(true);
        }
        bool free = u.phase == Freefall;
        double speed = free ? 29. : 14.;
        V v = want * speed;
        v.Z = free ? (id                      ? -33.
                      : Key(EKeys::LeftShift) ? -55.
                                              : -26.)
                   : (id                      ? -6.5
                      : Key(EKeys::LeftShift) ? -11.
                                              : -5.5);
        u.vel = FMath::VInterpTo(u.vel, v, dt, free ? 1.5 : 4.7);
        u.p += u.vel * dt;
        double f = Floor(u.p);
        if (u.p.Z <= FMath::Max(f, 0.) + .08)
        {
            u.phase = Foot;
            u.vel = V::ZeroVector;
            u.p.Z = f;
            if (id)
                u.silk->SetVisibility(false);
            else
            {
                shake = .63;
                draw = 1;
                grace = 2.;
                pitch = FMath::Max(-20., pitch);
                Cue(f < 0 ? 15 : 11);
                Message(TEXT("LANDED    /    SEARCH SUPPLY CASES"));
            }
        }
        return;
    }
    bool wet = H(u.p) < -.86 && u.p.Z < .1;
    if (!id)
        swimming = wet;
    if (wet)
        want *= .51;
    V vel = FMath::VInterpTo(Flat(u.vel), want, dt, id ? 5. : 12.);
    u.vel.X = vel.X;
    u.vel.Y = vel.Y;
    u.vel.Z = FMath::Max(-38., u.vel.Z - dt * 20.);
    V q = u.p + u.vel * dt;
    bool blocked = false;
    for (const auto& b : boxes)
    {
        if (b.hp <= 0 || q.X < b.lo.X - .33 || q.X > b.hi.X + .33 || q.Y < b.lo.Y - .33 || q.Y > b.hi.Y + .33 ||
            u.p.Z + .47 > b.hi.Z || q.Z + (!id && crouch ? 1.24 : 1.81) < b.lo.Z)
            continue;
        if (u.p.X <= b.lo.X - .329)
            q.X = b.lo.X - .331;
        else if (u.p.X >= b.hi.X + .329)
            q.X = b.hi.X + .331;
        else if (u.p.Y <= b.lo.Y - .329)
            q.Y = b.lo.Y - .331;
        else if (u.p.Y >= b.hi.Y + .329)
            q.Y = b.hi.Y + .331;
        else
            continue;
        blocked = true;
        if (id && b.hi.Z - u.p.Z < 1.38 && u.vel.Z <= .05)
            u.vel.Z = 7.6;
    }
    // Approximate vehicle hulls with a swept disc along each centreline. The
    // closest point handles lateral sliding and prevents camera penetration.
    for (const auto& v : craft)
    {
        if (v.hp <= 0 || q.Z > v.p.Z + 2.3 || q.Z + 1.85 < v.p.Z || Dist(q, v.p) > 6.)
            continue;
        const double axis = v.type == 2 ? 2.45 : 1.28;
        const double width = v.type == 2 ? 1.67 : 1.46;
        V forward = Dir(v.yaw);
        V spot = v.p + forward * FMath::Clamp((q - v.p) | forward, -axis, axis);
        V side = Flat(q - spot);
        if (side.SizeSquared() < width * width)
        {
            q = Flat(spot) + side.GetSafeNormal2D(1.e-7, Dir(v.yaw + 90)) * width + V(0, 0, q.Z);
            blocked = true;
        }
    }
    if (id && blocked && u.pace <= 0)
    {
        u.avoid = Dir(want.Rotation().Yaw + ((id % 2) ? 72 : -72));
        u.pace = Rand(.55, 1.3);
    }
    double f = Floor(q);
    if (!id)
        grounded = q.Z <= f + .12;
    if (q.Z <= f)
    {
        q.Z = f;
        if (!id && u.vel.Z < -8)
        {
            shake = .6;
            Cue(wet ? 15 : 11);
        }
        u.vel.Z = 0;
    }
    u.p = q;
    u.walk += vel.Size2D() * dt * 1.72;
}
void FMatch::Control(double dt)
{
    float x = 0, y = 0;
    pc->GetInputMouseDelta(x, y);
    double sens = sensitivity * (1. - ads * (me.gun == 3 ? .6 : .32));
    look += x * sens;
    pitch = FMath::Clamp(pitch + y * sens, -86., 85.);
    V f = Dir(look), r = Dir(look + 90);
    double a = Key(EKeys::W) - Key(EKeys::S), s = Key(EKeys::D) - Key(EKeys::A);
    V dir = map ? V::ZeroVector : (f * a + r * s).GetClampedToMaxSize(1.);
    bool jump = Tap(EKeys::SpaceBar);
    if (me.phase == Cabin)
    {
        if (jump || flight >= 30)
        {
            me.phase = Freefall;
            me.p = transport - V(5, 0, .5);
            me.vel = V(8, 0, -6);
            pitch = -44.;
            look = (towns[mark >= 0 ? mark : 0] - me.p).Rotation().Yaw;
            map = false;
            Cue(16);
            shake = .9;
            return;
        }
        else
        {
            me.p = transport;
            return;
        }
    }
    if (me.phase != Foot)
    {
        Move(0, dt, dir);
        return;
    }
    if (Tap(EKeys::F))
    {
        if (me.vehicle >= 0)
        {
            Board(0, -1);
            return;
        }
        int k = Nearby(2);
        if (k >= 0)
            Board(0, k);
    }
    aiming = Key(EKeys::RightMouseButton) && !swimming && !reload && !heal && me.vehicle < 0 && !map;
    if (me.vehicle >= 0)
        Pilot(0, dt, map ? 0 : a, map ? 0 : s, Key(EKeys::SpaceBar) - Key(EKeys::LeftControl));
    else
    {
        if (Tap(EKeys::E))
        {
            int k = Nearby(1);
            if (k >= 0)
                Take(0, k);
        }
        crouch = !swimming && (Key(EKeys::LeftControl) || Key(EKeys::C));
        running = Key(EKeys::LeftShift) && !crouch && !aiming && !heal && a > 0;
        if (jump && grounded && !swimming)
            me.vel.Z = 6.9;
        Move(0, dt, dir * (running ? 8.7 : crouch ? 2.8 : aiming ? 3.2 : 5.6));
        if (Tap(EKeys::One) || Tap(EKeys::Two) || Tap(EKeys::Q) || Tap(EKeys::MouseScrollUp) ||
            Tap(EKeys::MouseScrollDown))
        {
            int gun = Tap(EKeys::One) ? 0 : Tap(EKeys::Two) ? primary : me.gun ? 0 : primary;
            if (gun != me.gun)
            {
                me.gun = gun;
                reload = 0;
                draw = 1;
                Cue(8, .55);
            }
        }
        int g = me.gun;
        if (!heal && !reload && me.hp < 100 && meds && Tap(EKeys::H))
        {
            heal = 2.3;
            Cue(8);
        }
        if (heal > 0 && ((heal -= dt) <= 0))
        {
            heal = 0;
            me.hp = FMath::Min(100., me.hp + 65);
            --meds;
            Cue(7, .42);
        }
        if (!reload && !heal && ammo[g] && mags[g] < Capacity[g] && (Tap(EKeys::R) || mags[g] == 0))
        {
            reload = 1.65;
            Cue(9);
        }
        if (reload > 0 && ((reload -= dt) <= 0))
        {
            reload = 0;
            int n = FMath::Min(ammo[g], Capacity[g] - mags[g]);
            mags[g] += n;
            ammo[g] -= n;
        }
    }
    if ((!swimming || me.vehicle >= 0) && Key(EKeys::LeftMouseButton) && !map && !heal && !reload && me.cool <= 0 &&
        (me.vehicle >= 0 || mags[me.gun]))
        Fire(0, R(pitch + recoil, look, 0).Vector());
    if (Tap(EKeys::G) && code > 0 && !map && !heal && !reload && me.vehicle < 0 && !swimming)
    {
        --code;
        V d = R(pitch + 9, look, 0).Vector();
        thrown.Add({eye, d * 19. + Flat(me.vel) * .4, 1.8});
        Cue(16);
        draw = .95;
        me.cool = .41;
        action = .34;
    }
}
