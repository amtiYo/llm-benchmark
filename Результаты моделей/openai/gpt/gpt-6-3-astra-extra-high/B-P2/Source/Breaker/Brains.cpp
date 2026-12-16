#include "Match.h"
void FMatch::Bot(int id, double dt)
{
    auto& u = team[id];
    if (u.phase == Cabin)
    {
        u.p = transport;
        if (checking)
            u.p.X -= 23. * 34;
        if (flight > u.dive)
        {
            u.phase = Freefall;
            u.vel = V(0, 0, -13);
        }
        return;
    }
    if (u.phase != Foot)
    {
        V v = Flat(u.goal - u.p);
        u.yaw = v.Rotation().Yaw;
        Move(id, dt, v.GetClampedToMaxSize(1.));
        return;
    }
    if (u.preferred >= 0 && u.vehicle < 0)
    {
        auto& ride = craft[u.preferred];
        if (ride.hp <= 0 || ride.driver >= 0 || Dist(u.p, ride.p) > 145)
        {
            u.preferred = -1;
        }
        else if (Dist(u.p, ride.p) < 4.8)
        {
            Board(id, u.preferred);
            u.preferred = -1;
            u.goal = towns[0];
        }
        else if (u.anger <= 0)
        {
            u.yaw = (ride.p - u.p).Rotation().Yaw;
            Move(id, dt, (ride.p - u.p).GetSafeNormal2D() * 6.);
            return;
        }
    }
    u.brain -= dt;
    u.anger -= dt;
    u.pace -= dt;
    u.think -= dt;
    if (u.target >= 0 && !team[u.target].Alive())
        u.target = -1;
    bool flee = Dist(safe, u.p) > zone * .81;
    if (u.think <= 0)
    {
        u.think = Rand(.23, .48);
        double best = u.vehicle >= 0 ? 172 : 122;
        int pick = -1;
        for (int j = 0; j < Squad; j++)
        {
            if (j == id || !team[j].Alive() || team[j].phase != Foot)
                continue;
            double d = V::Distance(u.p, team[j].p);
            double bias = (j == u.target ? .7 : 1.) * (j == 0 ? (crouch ? 2.16 : 1.35) : 1.);
            if (d * bias < best && Clear(Eye(id), Eye(j) - V(0, 0, .24)))
            {
                pick = j;
                best = d * bias;
            }
        }
        if (pick != u.target && pick >= 0)
            u.cool = Rand(.38, .93);
        u.target = pick;
        if (pick >= 0)
            u.anger = 4.;
    }
    if (u.brain <= 0)
    {
        u.brain = Rand(.55, 1.35);
        if (u.target >= 0)
        {
            V t = team[u.target].p;
            double d = Dist(t, u.p);
            u.goal = u.p + Dir((t - u.p).Rotation().Yaw + (Pick(2) ? 88. : -88.)) * Rand(2, 7);
            if (u.hp < 49 || u.cool > 1.2)
            {
                double min = 26.;
                for (auto& b : boxes)
                {
                    if (b.hp <= 0 || b.hi.Z < u.p.Z + 1. || b.lo.Z > u.p.Z + 2.)
                        continue;
                    V mid = (b.hi + b.lo) * .5;
                    double r = Dist(mid, u.p);
                    if (r < min)
                    {
                        u.goal = mid + (mid - t).GetSafeNormal2D() * 1.27;
                        min = r;
                    }
                }
            }
            else if (d > 41)
                u.goal += Flat(t - u.p) * .45;
        }
        else if (flee || Dist(u.goal, safe) > zone || Dist(u.goal, u.p) < 5)
        {
            u.goal = safe + Dir(Rand(0, 360)) * Rand(0, FMath::Min(168., zone * .58));
        }
        if (u.vehicle < 0 && u.target < 0 && !flee)
        {
            double min = u.gun ? 15. : 63.;
            int selected = -1;
            for (int k = 0; k < loot.Num(); k++)
            {
                if (!loot[k].mesh)
                    continue;
                double d = Dist(loot[k].p, u.p);
                if (d < min)
                {
                    min = d;
                    selected = k;
                }
            }
            if (selected >= 0)
            {
                V p = loot[selected].p;
                if (min < 3.1)
                {
                    Take(id, selected);
                    u.goal = towns[Pick(towns.Num())];
                }
                else
                {
                    u.goal = p;
                    // Enter a building through an end doorway.
                    for (auto& b : boxes)
                        if (b.house >= 0 && b.part == 0 && p.X > b.lo.X && p.X < b.hi.X && p.Y > b.lo.Y &&
                            p.Y < b.hi.Y)
                        {
                            V c = (b.hi + b.lo) * .5;
                            if (FMath::Abs(u.p.Y - c.Y) > 4.1 || FMath::Abs(u.p.X - c.X) > 5.)
                            {
                                V door = c + V(u.p.X > c.X ? 5.87 : -5.87, 0, 0);
                                if (Dist(u.p, door) > 1.)
                                    u.goal = door;
                                else
                                    u.goal = c;
                            }
                            break;
                        }
                }
            }
            if (id % 3 == 0 && zone > 60)
                for (int j = 0; j < craft.Num(); j++)
                {
                    auto& v = craft[j];
                    if (v.hp <= 0 || v.driver != -1 || Dist(v.p, u.p) > 24)
                        continue;
                    if (Dist(v.p, u.p) < 4.5)
                        Board(id, j);
                    else
                        u.goal = v.p;
                    break;
                }
        }
        if (flee)
            u.goal = safe + Dir(id * 59.) * zone * .21;
    }
    V wish = Flat(u.goal - u.p);
    if (u.pace > 0)
        wish = u.avoid * 10;
    V aim = (u.target >= 0 ? Eye(u.target) - V(0, 0, .48) - Eye(id) : wish);
    if (u.vehicle >= 0)
    {
        auto& c = craft[u.vehicle];
        if (c.type == 2 && u.target < 0)
        {
            V coast = c.p.GetSafeNormal2D(), along = V(-coast.Y, coast.X, 0) * ((id % 2) ? 1. : -1.);
            wish = along + (H(c.p + along * 14.) > -.58 ? coast * 1.6 : -coast * .28);
        }
        double turn = FRotator::NormalizeAxis(wish.Rotation().Yaw - c.yaw);
        double lift = c.type == 3 ? FMath::Clamp((H(c.p) + 33. - c.p.Z) * .16, -1., 1.) : 0.;
        if ((c.type == 2 && Dist(safe, c.p) > zone * .92) || zone < 44. ||
            (FMath::Abs(c.speed) < .2 && Rand() < dt * .55))
            Board(id, -1);
        else
            Pilot(id, dt, FMath::Abs(turn) > 48 ? .18 : .72, FMath::Clamp(turn * .045, -1., 1.), lift);
    }
    else
    {
        u.yaw = aim.Rotation().Yaw;
        Move(id, dt, wish.GetClampedToMaxSize(1.) * (flee ? 7.4 : u.target >= 0 ? 3.4 : 5.2));
    }
    if (u.phase == Foot && u.target >= 0 && u.cool <= 0 && Clear(Eye(id), Eye(u.target) - V(0, 0, .22)))
    {
        Fire(id, aim.GetSafeNormal());
    }
}
