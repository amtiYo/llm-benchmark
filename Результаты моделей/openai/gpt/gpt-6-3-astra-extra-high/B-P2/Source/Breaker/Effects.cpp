#include "Match.h"
void FMatch::Storm()
{
    FGeo g;
    for (int i = 0; i < 144; i++)
    {
        V a = safe + Dir(i * 2.5) * zone, b = safe + Dir((i + 1) * 2.5) * zone;
        V n = -(a - safe).GetSafeNormal();
        C c(59, 139, 204, 255);
        int k = g.V(a - V(0, 0, 15), n, c, {i * .23, 0.});
        g.V(b - V(0, 0, 15), n, c, {(i + 1) * .23, 0.});
        g.V(b + V(0, 0, 300), n, c, {(i + 1) * .23, 1.26});
        g.V(a + V(0, 0, 300), n, c, {i * .23, 1.26});
        g.Face(k, k + 1, k + 2);
        g.Face(k, k + 2, k + 3);
    }
    Surface(storm, g, mist);
}
void FMatch::Effects(double dt)
{
    if (time > 39 && (stormTick -= dt) <= 0)
    {
        Storm();
        stormTick = .19;
    }
    FGeo g, b;
    V right = gaze.RotateVector(V(0, 1, 0)), up = gaze.RotateVector(V(0, 0, 1));
    auto cloud = [&](V p, double size, C c)
    {
        V x = right * (size * .5), y = up * (size * .5), n = -gaze.Vector();
        int k = g.V(p - x - y, n, c, {0, 0});
        g.V(p + x - y, n, c, {1, 0});
        g.V(p + x + y, n, c, {1, 1});
        g.V(p - x + y, n, c, {0, 1});
        g.Face(k, k + 1, k + 2);
        g.Face(k, k + 2, k + 3);
    };
    for (int i = puffs.Num() - 1; i >= 0; i--)
    {
        auto& v = puffs[i];
        v.p += v.vel * dt;
        v.t -= dt;
        if (v.t <= 0)
        {
            puffs.RemoveAtSwap(i);
            continue;
        }
        cloud(v.p, v.size * (1.6 - .6 * v.t / v.total), v.color);
    }
    for (int i = traces.Num() - 1; i >= 0; i--)
    {
        auto& t = traces[i];
        V d = (t.b - t.a), x = (d ^ (eye - t.a)).GetSafeNormal() * .022;
        V a = t.a + d * (.41 * (1. - Clamp01(t.life / .07)));
        b.Quad(a - x, a + x, t.b + x, t.b - x, t.color);
        if ((t.life -= dt) <= 0)
            traces.RemoveAtSwap(i);
    }
    for (int i = debris.Num() - 1; i >= 0; i--)
    {
        auto& v = debris[i];
        if ((v.life -= dt) < 0)
        {
            debris.RemoveAtSwap(i);
            continue;
        }
        v.vel.Z -= dt * 15.3;
        v.pos += v.vel * dt;
        double h = H(v.pos) + v.extent.Z;
        if (v.pos.Z < h)
        {
            v.pos.Z = h;
            v.vel.Z *= -.23;
            v.vel.X *= .75;
            v.vel.Y *= .75;
        }
        else
        {
            v.angle.Pitch += dt * 193;
            v.angle.Roll += dt * 385;
        }
        b.Box(v.pos, v.extent * Smooth(0., .42, v.life), v.color, v.angle);
    }
    for (auto& v : thrown)
    {
        b.Ball(v.p, V(.064, .062, .082), C(66, 69, 55, 127), 9, 5, R(time * 619., 0, time * 511.));
        cloud(v.p, .39, C(246, 108, 11, 45));
    }
    for (int i : {1, 3, 6})
    {
        V p = towns[i] + V(-6, -19, 2.7);
        cloud(p + V(0, 0, 1.7), 5. + sin(time * 17) * .7, C(245, 111, 24, 44));
        for (int j = 0; j < 20; j++)
        {
            double t = fmod(j * .05 + time * .055 + i * .2, 1.);
            V q = p + V(t * t * 55 + sin(t * 19) * 1.1, t * 3 + cos(t * 27) * 1.8, t * 56);
            cloud(q, 7 + t * 24, C(52 + j % 5 * 4, 51 + j % 6 * 4, 51 + j % 6 * 4, 96));
        }
    }
    if (g.I.Num())
        Surface(fx, g, mist);
    else
        fx->ClearAllMeshSections();
    if (b.I.Num())
        Surface(streak, b, metal);
    else
        streak->ClearAllMeshSections();
}
