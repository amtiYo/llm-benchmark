#include "Forge.h"

// Common wardrobe, equipment and first-person meshes. The local sculpting
// coordinate system uses 1000 small units per metre, Z up.
namespace Kit
{
using V = FVector;
using C = FColor;
using R = FRotator;

static const C Clay(139, 122, 89), Sand(166, 151, 117), Web(105, 102, 77), Edge(147, 142, 113), Fatigue(95, 99, 78),
    Mud(78, 75, 60), Pocket(72, 73, 56), Hide(67, 63, 52), Rubber(36, 38, 38), Seam(38, 39, 32),
    Charcoal(47, 50, 51, 196), Ash(64, 68, 70, 181), Blue(48, 57, 62, 185), Bright(164, 172, 166, 156),
    Lacquer(28, 32, 34, 132), Metal(93, 100, 99, 152), Void(17, 21, 23), Black(24, 27, 28, 193), Signal(215, 97, 40),
    Ember(255, 87, 29, 0), Brass(155, 132, 88, 167);

static C Shade(C c, double v)
{
    auto Ch = [v](int k) { return (uint8)FMath::Clamp(int(k * v), 0, 255); };
    return C(Ch(c.R), Ch(c.G), Ch(c.B), c.A);
}

struct Sculpt
{
    FGeo& geo;
    V offset = V::ZeroVector;
    V Point(V p) const { return (p + offset) * .001; }
    void B(C c, V p, V s, R r = R::ZeroRotator) { geo.Box(Point(p), s * .001, c, r); }
    void E(C c, V p, V s, int n = 10, int m = 6, R r = R::ZeroRotator) { geo.Ball(Point(p), s * .001, c, n, m, r); }
    void T(C c, V p, V q, double d, int n = 10, double e = -1)
    {
        geo.Tube(Point(p), Point(q), d * .001, c, n, e < 0 ? -1 : e * .001);
    }
    void Q(C c, V a, V b, V d, V e) { geo.Quad(Point(a), Point(b), Point(d), Point(e), c); }
    void Bar(C c, V p, V q, double w, double h) { geo.Beam(Point(p), Point(q), w * .001, h * .001, c); }
    // Bevelled extrusion, including rubbed edges on the end faces.
    void Hull(C c, V p, V s, double k = 4, double lip = 1.5)
    {
        const double a = s.X * .5, b = s.Y * .5, h = s.Z * .5;
        k = FMath::Min(k, FMath::Min(b, h) * .88);
        lip = FMath::Min(lip, FMath::Min(a * .65, k * .7));
        const V loop[8] = {{0, -b + k, -h}, {0, b - k, -h}, {0, b, -h + k}, {0, b, h - k},
                           {0, b - k, h},   {0, -b + k, h}, {0, -b, h - k}, {0, -b, -h + k}};
        for (int i = 0; i < 8; i++)
        {
            V u = loop[i], v = loop[(i + 1) % 8];
            V w = V(a - lip, 0, 0);
            Q(Shade(c, i == 0 ? .79 : i % 2 ? 1.12 : 1.), p - w + u, p - w + v, p + w + v, p + w + u);
            for (double f : {-1., 1.})
            {
                V aa = p + w * f + u, bb = p + w * f + v;
                V cc = p + V(a * f, v.Y * (1 - lip / b), v.Z * (1 - lip / h));
                V dd = p + V(a * f, u.Y * (1 - lip / b), u.Z * (1 - lip / h));
                if (f < 0)
                {
                    Swap(aa, bb);
                    Swap(cc, dd);
                }
                Q(Shade(c, 1.31), aa, bb, cc, dd);
                geo.Tri(Point(dd), Point(cc), Point(p + V(a * f, 0, 0)), c);
            }
        }
    }

    // Open annuli used on the lens hoods, watch, and trim.
    void Ring(C c, V p, double len, double outer, double inner, int n = 24)
    {
        const V w(len, 0, 0);
        auto Unit = [n](int i)
        {
            double a = UE_TWO_PI * i / n;
            return V(0, FMath::Cos(a), FMath::Sin(a));
        };
        for (int i = 0; i < n; ++i)
        {
            V u = Unit(i), v = Unit(i + 1), a = p + u * outer, b = p + v * outer, d = p + u * inner,
              e = p + v * inner;
            Q(c, a, b, b + w, a + w);
            Q(Shade(c, .72), d, d + w, e + w, e);
            Q(Shade(c, 1.14), d, e, b, a);
            Q(c, d + w, a + w, b + w, e + w);
        }
    }

    void Screw(V p, double size)
    {
        const V t(0, p.Y < 0 ? -1. : 1., 0);
        T(Black, p, p + t * .9, size * 1.35, 12);
        T(Metal, p + t * .8, p + t * 1.49, size, 10);
        T(Void, p + t * 1.45, p + t * 1.58, size * .49, 6);
    }
    // Continuous folded cloth surface. Break the field pattern at each fold,
    // leaving the narrow dark strips as occlusion inside the creases.
    void Cloth(V a, V b, double start, double end, C base, bool pattern = true, int n = 10)
    {
        const V dir = (b - a).GetSafeNormal();
        const V y = V::CrossProduct(FMath::Abs(dir.Z) < .8 ? V::UpVector : V::ForwardVector, dir).GetSafeNormal();
        const V z = V::CrossProduct(dir, y);
        const double t[10] = {0, .09, .16, .29, .45, .56, .64, .78, .93, 1.};
        const double f[10] = {.82, 1., .945, 1.05, 1., 1.07, .91, 1.04, .98, .85};
        const C swatches[] = {base, base, Web, Mud, Shade(base, .8), base, Pocket, Shade(base, 1.2), base};
        auto Get = [&](int i, int j)
        {
            j %= n;
            const double angle = UE_TWO_PI * j / n + .05 * i + .04 * FMath::Sin((float)(i * 4 + j * 9));
            const double step = t[i] + (i == 0 || i == 9 ? 0 : .048 * FMath::Sin((float)(j * 3 + i * 8)));
            const double scale =
                f[i] * (start + (end - start) * step) * (1 + .045 * FMath::Sin(float(i * 4 + j * 11)));
            return (a + (b - a) * step) + (y * FMath::Cos(angle) + z * FMath::Sin(angle)) * scale;
        };
        for (int j = 0; j < n; ++j)
        {
            V pa = Get(0, j), pb = Get(0, j + 1);
            geo.Tri(Point(a), Point(pb), Point(pa), base);
            for (int i = 1; i <= 9; i++)
            {
                V d = Get(i, j), e = Get(i, j + 1);
                C c = pattern ? swatches[(j * 27 + j * j + i * 5 + int(a.Z + 4096.)) % 9] : base;
                c = Shade(c, i == 6 || i == 2 ? .79 : i == 1 || i == 7 ? 1.12 : 1.);
                Q(c, pa, pb, e, d);
                pa = d;
                pb = e;
            }
            geo.Tri(Point(b), Point(pa), Point(pb), base);
        }
    }
};

static V Stance(int gun)
{
    const V hip[4] = {{-68, 137, -99}, {0, 154, -115}, {-32, 146, -115}, {0, 149, -112}};
    return hip[FMath::Clamp(gun, 0, 3)];
}

FVector Aim(int gun)
{
    V delta = -Stance(gun);
    delta.X += gun == 0 ? -103 : gun == 3 ? -11 : gun == 2 ? -27 : 15;
    return delta * .001;
}

FVector Tip(int gun)
{
    const V front[4] = {{655, 0, -34}, {913, 0, -62}, {749, 0, -56}, {1038, 0, -64}};
    return (front[FMath::Clamp(gun, 0, 3)] + Stance(gun)) * .001;
}

// A small two-tone unit marking that repeats on the armour and first-person kit.
static void Rank(Sculpt& s, V p, V right, V up, C c)
{
    const V l = right * .48, d = up * .29;
    for (int i = 0; i < 2; ++i)
    {
        const V v = p + up * (i * .44 - .10);
        s.Q(c, v - l - d, v, v - up * .18, v - l - d - up * .18);
        s.Q(c, v, v + l - d, v + l - d - up * .18, v - up * .18);
    }
}

static void ShortKit(Sculpt& s)
{
    s.Hull(Rubber, {495, 0, -103}, {53, 33, 110}, 7);
    s.Hull(Black, {494, 0, -157}, {60, 39, 13}, 4);
    s.Hull(Shade(Clay, .82), {541, 0, -61}, {186, 34, 25}, 6, 2);
    s.Hull(Mud, {462, 0, -61}, {48, 35, 16}, 4);
    s.Hull(Charcoal, {548, 0, -34}, {208, 38, 34}, 6, 2);
    s.T(Black, {641, 0, -34}, {655, 0, -34}, 11, 16);
    s.Hull(Black, {445, 0, -34}, {7, 29, 25}, 4, 1);
    s.Hull(Ash, {441, 0, -34}, {3, 23, 20}, 4, .7);
    s.B(Void, {439, 0, -34}, {1, 15, 12});
    Rank(s, {438.4, 0, -34}, {0, 10, 0}, {0, 0, 9}, Bright);
    for (double side : {-1., 1.})
    {
        s.B(Shade(Ash, 1.12), {548, 18.96 * side, -24.4}, {200, .4, .7});
        for (int i = 0; i < 17; i++)
        {
            double x = 451 + i * 4.9 + (i >= 9 ? 112 : 0);
            s.B(Black, {x, 19 * side, -34}, {2.4, 1.1, 19}, R(24, 0, 0));
            s.B(Ash, {x + 1, 19.5 * side, -34}, {.74, .4, 18}, R(24, 0, 0));
        }
        s.Hull(Black, {550, 18.7 * side, -35}, {69, 1.7, 16}, .5, .4);
        s.B(Ash, {547, 19.6 * side, -39}, {50, .5, 1.5});
        Rank(s, {532, 19.82 * side, -34}, {9, 0, 0}, {0, 0, 10}, Sand);
        for (int i = 0; i < 13; ++i)
            s.B(Metal, {542 + i * 2., 19.91 * side, -33}, {i % 3 == 0 ? .45 : 1.28, .32, i % 3 == 0 ? 6. : 4.});
        s.B(Signal, {580, 19.92 * side, -35}, {2.5, .46, 10});
        s.B(Shade(Clay, .66), {537, 17 * side, -54}, {80, 1., 2.});
        s.Screw({522, 17 * side, -62}, 2.4);
        s.Screw({590, 17 * side, -62}, 2.4);
        for (int i = 0; i < 4; i++)
            s.B(Black, {589 + i * 11., 17 * side, -65}, {5, 2, 7});
    }
    s.Hull(Lacquer, {470, 0, -16}, {45, 40, 9}, 3, 1);
    // Compact open sight with bevelled upper corners and amber glass edges.
    for (double side : {-1., 1.})
    {
        s.Hull(Black, {457, 16 * side, -1.5}, {15, 5, 24}, 1.6, .8);
        s.Hull(Ash, {453.5, 16 * side, -1.5}, {4, 5.6, 22}, 1.5, .6);
        s.Bar(Black, {457, 16 * side, 9}, {457, 10 * side, 15}, 5, 5);
        s.B(Brass, {458, 13.4 * side, -1.5}, {3, .4, 20});
        s.Screw({463, 18.5 * side, -6}, 2.5);
        s.T(Ember, {447, 15.5 * side, -10}, {452, 15.5 * side, -10}, 1.1);
        s.T(Black, {444, 13 * side, -17}, {450, 13 * side, -17}, 3.2);
        s.T(Metal, {443.8, 13 * side, -17}, {444.2, 13 * side, -17}, 1.55, 7);
    }
    s.Hull(Ash, {457, 0, 15}, {16, 23, 4.6}, 1.4, .6);
    s.B(Black, {458, 0, 13}, {14, 22, 1});
    s.Hull(Metal, {476, 0, -9}, {16, 13, 4}, 1.5);
    s.B(Signal, {452, 0, -12}, {6, 5, 1.6});
    s.Hull(Black, {628, 0, -14}, {9, 6, 6}, 1.3);
    s.Hull(Black, {552, 0, -17}, {136, 15, 2}, .8);
    for (double f : {-1., 1.})
    {
        s.B(Metal, {552, 11 * f, -16.88}, {132, .65, .53});
        for (int j = 0; j < 4; j++)
            s.B(Black, {588 + j * 8., 12 * f, -16.55}, {4, 4, .85}, R(0, f * 29, 0));
        s.T(Black, {445, 12 * f, -34}, {443, 12 * f, -34}, 1.7, 8);
        s.T(Bright, {443, 12 * f, -34}, {442, 12 * f, -34}, .92, 6);
        s.B(Charcoal, {446, 16 * f, -2}, {6, 2, 9});
        s.B(Metal, {443, 16 * f, -2}, {1, 1, 6});
    }
    s.Hull(Shade(Clay, .57), {437, 0, -60}, {4, 24, 10}, 2, .6);
    s.Hull(Black, {434.5, 0, -60}, {1.4, 20, 7}, 1.3, .5);
    for (int j = 0; j < 7; j++)
        s.B(j == 0 ? Signal : Ash, {433.5, -8 + j * 2.7, -60}, {.6, 1.3, 4});
}

static void LensBezel(Sculpt& s, double x, double r, double inner, bool zoom, bool small)
{
    V hub(x - 2.5, 0, 0);
    for (int j = 0; j < 32; ++j)
    {
        double t = j * UE_TWO_PI / 32.;
        V d = V(0, FMath::Cos(t), FMath::Sin(t));
        V p = hub + d * (r - 1.6);
        if (j % 8 == 4)
        {
            V center = hub + d * (r - (zoom ? 3.4 : 2.55));
            s.T(Black, center + V(1, 0, 0), center - V(.3, 0, 0), 1.85, 10);
            s.T(Ash, center, center - V(.45, 0, 0), 1.45, 8);
            s.T(Void, center - V(.43, 0, 0), center - V(.5, 0, 0), .81, 6);
        }
        else if (j % 8 == 0)
        {
            const V w = d ^ V::ForwardVector;
            s.geo.Tri(s.Point(p - w * 1.1), s.Point(p + w * 1.1), s.Point(hub + d * (inner + .35)),
                      j == 8 ? Signal : Edge);
        }
        else if (zoom)
        {
            s.T(j % 4 == 2 ? Edge : Metal, p, p - d * (j % 4 == 2 ? 2.3 : 1.6), .21, 4);
        }
    }
    if (zoom)
    {
        for (int i = 1; i <= 6; ++i)
        {
            const C c = i == 3 ? C(49, 79, 79, 120) : i == 6 ? C(91, 74, 55, 121) : Lacquer;
            s.Ring(c, {x + i * 23., 0, 0}, 2.4, inner + .8, inner - .77, 40);
        }
    }
    if (small)
    {
        // Rectangular cage for the compact blue-grey variant.
        for (double f : {-1., 1.})
        {
            s.Hull(Blue, {x + 4, f * 24, 0}, {25, 7, 43}, 2.7);
            s.Bar(Blue, {x + 4, f * 24, 19}, {x + 4, f * 15, 26}, 20, 6);
            s.Bar(Blue, {x + 4, f * 24, -19}, {x + 4, f * 15, -26}, 20, 6);
            s.B(Charcoal, {x - 8, f * 24, 0}, {2, 5, 21});
            s.B(Metal, {x - 9, f * 24, 0}, {.8, 1, 10});
            s.Hull(Ash, {x + 5, f * 17, 20}, {25, 8, 7}, 2);
            s.T(Black, {x - 9, f * 16.5, 19}, {x - 6, f * 16.5, 19}, 2.5, 9);
            s.T(Metal, {x - 9.2, f * 16.5, 19}, {x - 8, f * 16.5, 19}, 1.3, 6);
        }
        s.Hull(Blue, {x + 7, 0, 26}, {24, 33, 6}, 2.4);
        for (int i = 0; i < 3; i++)
            s.B(Signal, {x - 5, i * 6. - 6, 26}, {2, 2, 3}, R(0, 0, -24));
    }
}

static void Lens(Sculpt& s, int gun)
{
    const bool zoom = gun == 3, small = gun == 2;
    const double x = zoom ? 231 : small ? 325 : 286;
    const double r = zoom ? 33 : small ? 25 : 27;
    const double len = zoom ? 180 : small ? 45 : 79;
    const double inner = r - (zoom ? 7 : 5);
    // Layered lens hood with ebonised lining, worn rims and optically coated edge.
    s.Hull(Black, {x + len * .5, 0, -34}, {len * .92, 36, 13}, 3.5);
    s.Hull(Ash, {x + len * .5, 0, zoom ? -31.5 : -29.}, {len * .97, 42, 8}, 3.5);
    if (!zoom)
    {
        s.Hull(Black, {x + len * .5, 0, -23}, {len, 34, 14}, 5);
        for (double f : {-1., 1.})
            s.Hull(Metal, {x + len * .5, f * 17, -23}, {len * .65, 2.4, 2.6}, 1);
    }
    int sides = zoom ? 52 : 32;
    s.Ring(Black, {x, 0, 0}, len, r - 1, inner, sides);
    s.Ring(Ash, {x - 1, 0, 0}, 9, r + .25, r - 1, sides);
    s.Ring(Shade(Charcoal, .8), {x - 2, 0, 0}, 2.2, r + .5, inner - .75, sides);
    s.Ring(Metal, {x - 2.25, 0, 0}, .36, r, r - .5, sides);
    s.Ring(C(87, 120, 112, 113), {x + 3, 0, 0}, 3, inner + .1, inner - .86, sides);
    s.Ring(Brass, {x + len - 3, 0, 0}, 2, r, inner, 32);
    s.Ring(Rubber, {x + len - 1, 0, 0}, 3, r, inner, 32);
    s.Ring(Metal, {x + 14, 0, 0}, 2, r + .25, r - 1, 28);
    s.Ring(Rubber, {x + 17, 0, 0}, 12, r + .9, r - 1, 24);
    for (int i = 0; i < 40; i++)
    {
        const double a = UE_TWO_PI * i / 40.;
        V off = V(0, FMath::Cos(a), FMath::Sin(a));
        s.T(Charcoal, V(x + 17, 0, 0) + off * (r + .72), V(x + 29, 0, 0) + off * (r + .72), 1.2, 5);
        if (zoom && i % 5 == 0)
            s.T(i == 10 ? Signal : Edge, V(x + 8, 0, 0) + off * (r - .48), V(x + 13, 0, 0) + off * (r - .48), .82, 5);
    }
    const double bx = x + len * .63;
    for (const V axis : {V(0, -1, 0), V(0, 1, 0), V(0, 0, 1)})
    {
        if (small && axis.Z > 0)
            continue;
        V a(bx, 0, 0);
        const double d = zoom ? 14. : 10.;
        s.T(Black, a + axis * (r - 5), a + axis * (r + 4), d * .9, 16);
        s.T(Ash, a + axis * (r + 3), a + axis * (r + 5), d, 16);
        s.T(Charcoal, a + axis * (r + 5), a + axis * (r + 12), d * .97, 16);
        s.T(Lacquer, a + axis * (r + 12), a + axis * (r + 13), d * .86, 16);
        s.T(Metal, a + axis * (r + 13), a + axis * (r + 13.5), d * .45, 12);
        s.B(Sand, a + axis * (r + 7) - V(d * .95, 0, 0), {.9, axis.Z > 0 ? 1. : 5., axis.Z > 0 ? 5. : 1.});
    }
    for (double f : {-1., 1.})
    {
        s.Screw({x + len * .23, 21 * f, -29}, 3);
        s.Screw({x + len * .77, 21 * f, -29}, 3);
    }
    if (zoom)
    {
        s.Ring(Ash, {x + 38, 0, 0}, 15, r + 1, r - 1);
        s.Ring(Charcoal, {x + 146, 0, 0}, 13, r + 1, r - 1);
        s.Ring(Rubber, {x + 161, 0, 0}, 16, r + 2, r - 1);
        s.Ring(Metal, {x + 160, 0, 0}, 1.3, r + 2, r - 1);
    }
    LensBezel(s, x, r, inner, zoom, small);
}

static void LongKit(Sculpt& s, int gun)
{
    const bool small = gun == 2, zoom = gun == 3;
    const C primary = small ? Blue : zoom ? C(91, 96, 72) : C(136, 117, 86, 217);
    const C tint = Shade(primary, .79);
    const double far = small ? 684 : zoom ? 863 : 798;
    const V end = Tip(gun) * 1000. - Stance(gun);
    s.T(Black, {far - 20, 0, end.Z}, end, 12, 16);
    s.T(Metal, {end.X - 52, 0, end.Z}, {end.X - 45, 0, end.Z}, 15, 16);
    s.T(Ash, {end.X - 45, 0, end.Z}, end, 17, 16);
    for (int j = 0; j < 4; j++)
        s.T(Black, end - V(37 - 9 * j, 0, 0), end - V(32 - 9 * j, 0, 0), 17.6, 16);
    s.Hull(Charcoal, {(far + 506) * .5, 0, -68}, {far - 506, 57, 59}, 12, 2.4);
    s.Hull(primary, {(far + 515) * .5, 0, -69}, {far - 515, 62, 54}, 14, 2.6);
    s.Hull(Ash, {far - 4, 0, -70}, {14, 67, 61}, 13);
    s.Hull(Black, {342, 0, -81}, {470, 44, 55}, 9);
    s.Hull(Black, {181, 0, -68}, {169, 49, 42}, 12, 2);
    s.Hull(tint, {207, 0, -56}, {130, 55, 26}, 7);
    s.Hull(Rubber, {173, 0, -48}, {119, 59, 16}, 7);
    s.Hull(Black, {185, 0, -40}, {87, 40, 1.9}, .8);
    s.B(Charcoal, {185, 0, -38.9}, {80, 35, .6});
    for (int j = 0; j < 10; j++)
    {
        double p = 146 + j * 6.2;
        s.B(j == 8 ? Ash : Black, {p, 0, -38.3}, {2.5, 35, .75});
        s.B(Metal, {p + .95, 0, -37.88}, {.4, 31, .1});
    }
    for (double f : {-1., 1.})
    {
        s.B(Shade(Ash, .79), {180, 21 * f, -39.7}, {96, 1.2, .7});
        s.T(Void, {217, 11 * f, -39}, {217, 11 * f, -38}, 3.2, 12);
        s.T(Metal, {217, 11 * f, -38}, {217, 11 * f, -37.8}, 2.3, 9);
        s.T(Black, {217, 11 * f, -37.8}, {217, 11 * f, -37.5}, 1.25, 6);
    }
    Rank(s, {219, 0, -38.3}, {0, 10, 0}, {11, 0, 0}, small ? Signal : Clay);
    s.Hull(Black, {387, 0, -71}, {273, 64, 69}, 9, 3);
    s.Hull(primary, {391, 0, -59}, {266, 68, 46}, 9, 2.5);
    s.Hull(tint, {414, 0, -99}, {245, 61, 44}, 7);
    s.Hull(Black, {366, 0, -144}, {55, 38, 104}, 9);
    s.Hull(Rubber, {490, 0, -155}, {72, 45, 109}, 7);
    s.Hull(Ash, {490, 0, -206}, {79, 48, 13}, 4);
    s.Hull(Charcoal, {488, 0, -121}, {87, 61, 32}, 6);
    s.Hull(Ash, {(far + 255) * .5, 0, -36}, {far - 248, 30, 8}, 2);
    for (double p = 259; p < far - 8; p += 12.5)
        s.Hull(Black, {p, 0, -33}, {7.8, 36, 7}, 2, .6);

    for (double side : {-1., 1.})
    {
        for (double p = 538; p < far - 12; p += 23)
        {
            s.Hull(Black, {p, side * 30.7, -67}, {15.5, 2.7, 10}, 1.2, .7);
            s.B(Shade(primary, 1.25), {p, side * 31.1, -73}, {14, .7, .9});
            s.B(Void, {p - 4, side * 26.6, -53}, {15, 3.8, 8}, R(0, 0, 46 * side));
        }
        s.Hull(Black, {559, 31 * side, -73}, {46, 5, 23}, 2);
        s.Hull(Ash, {559, 34 * side, -73}, {31, 3, 14}, 1.4);
        s.Screw({559, 36 * side, -72}, 3.2);
        s.B(Shade(primary, 1.33), {395, 34 * side, -48}, {230, .8, .93});
        s.Hull(tint, {396, 34 * side, -63}, {200, 5, 19}, 2.4);
        s.Hull(Black, {393, 36 * side, -60}, {179, 4.8, 9}, 2.2);
        s.Hull(Ash, {372, 38 * side, -60}, {114, 1.8, 6}, .8);
        s.Hull(Metal, {351, 39 * side, -60}, {30, 3, 4}, 1.);
        s.Screw({311, 39 * side, -61}, 3.9);
        s.Screw({279, 34 * side, -53}, 3.2);
        s.Screw({287, 34 * side, -71}, 2.7);
        s.Screw({509, 34 * side, -60}, 2.8);
        s.Screw({423, 31 * side, -98}, 4.1);
        s.Screw({497, 31 * side, -92}, 3.4);
        s.B(Black, {466, 31 * side, -102}, {35, 2, 17});
        s.B(Metal, {460, 32 * side, -102}, {18, 1, 11});
        for (int j = 0; j < 7; j++)
            s.B(Charcoal, {454 + j * 2., 32.6 * side, -101}, {j % 3 == 0 ? .6 : 1.3, .46, 7.});
        s.B(Signal, {478, 32 * side, -102}, {5, 1, 10});
        s.B(Sand, {401, 31 * side, -89}, {15, 1, 2});
        s.Hull(Charcoal, {328, 31 * side, -89}, {35, 6, 9}, 2);
        for (int j = 0; j < 5; ++j)
            s.B(Metal, {315 + j * 5., 34 * side, -89}, {.75, 1, 6});
        s.Hull(Black, {299, 33.5 * side, -62}, {11, 8, 33}, 4);
        s.B(Signal, {299, 38 * side, -57}, {7, 1, 8});
        // Light scuffing concentrated around raised edges.
        for (int j = 0; j < 27; j++)
        {
            double px = 272 + ((j * 37) % 233), pz = -45.7 - ((j * j) % 7) * .4;
            s.B(j % 2 ? Edge : Metal, {px, 34.4 * side, pz}, {1.6 + j % 6, .42, .3}, R(j % 3 * 8 - 6, 0, 0));
        }
    }
    s.Hull(Ash, {258, 0, -56}, {14, 60, 37}, 7);
    s.Hull(Black, {250, 0, -56}, {4, 51, 31}, 7);
    for (double side : {-1., 1.})
    {
        s.T(Metal, {246, side * 20, -54}, {249, side * 20, -54}, 3.6, 10);
        s.T(Void, {245.5, side * 20, -54}, {247, side * 20, -54}, 1.7, 6);
    }
    Rank(s, {247, 0, -55}, {0, 15, 0}, {0, 0, 12}, Clay);
    Lens(s, gun);
}

static void Timepiece(Sculpt& s, V p, V forearm)
{
    // Project the visible face onto the sleeve tangent.
    V z = (-p - s.offset).GetSafeNormal();
    V y = (z ^ forearm).GetSafeNormal();
    z = (forearm ^ y).GetSafeNormal();
    V a = p - forearm * 15, b = p + forearm * 15;
    s.T(Black, a, b, 64, 32, 63);
    for (int i = 0; i < 5; ++i)
    {
        V d = forearm * (i * 6.);
        s.T(Rubber, a + d, a + d + forearm * 4, 64.7 - i * .24, 32);
    }
    V base = p + z * 59;
    auto Disc = [&](C c, double h, double l, double d, int n = 28) { s.T(c, base + z * h, base + z * l, d, n); };
    Disc(Rubber, 0, 13, 28, 12);
    Disc(Black, 12, 16, 25);
    Disc(Metal, 15, 16.75, 23.5);
    Disc(Blue, 16.6, 17.1, 22.4);
    Disc(Lacquer, 17, 17.45, 19.5);
    V center = base + z * 17.64;
    for (int i = 0; i < 24; i++)
    {
        double w = UE_TWO_PI * i / 24.;
        V dir = forearm * FMath::Cos(w) + y * FMath::Sin(w);
        s.T(i % 6 == 0 ? Sand : Metal, center + dir * (i % 2 ? 17.1 : 15.5), center + dir * 18.6, i % 2 ? .34 : .7,
            4);
        if (i % 3 == 0)
            s.T(Black, center - z * 6 + dir * 24, center - z * 6 + dir * 28.5, 2.1, 6);
    }
    s.T(Bright, center, center - forearm * 8 + y * 10, 1.08, 6);
    s.T(Signal, center + z, center + z + forearm * 9 + y * 3, 1.6, 6);
    s.T(Brass, center + z, center + z * 2, 2.8, 12);
    s.T(Metal, base + z * 10 - y * 25, base + z * 10 - y * 31, 3.8, 12);
    s.T(Black, base + z * 10 - y * 31, base + z * 10 - y * 32, 3.2, 12);
}

// Dense, smoothly shaded ripstop on the two view sleeves. Continuous
// coordinates wrap the irregular camouflage across the longitudinal seam.
static void ClothDetail(Sculpt& s, V a, V b)
{
    const V d = (b - a).GetSafeNormal(), y = (V::UpVector ^ d).GetSafeNormal(), z = d ^ y;
    const double length = (b - a).Size();
    constexpr int n = 42, m = 34;
    int rows[2][n + 1];
    auto Sample = [&](double u, double x)
    {
        const double radius = 62 + 17 * (1. - x / length);
        double wave = x * .13 + 1.6 * FMath::Sin(x * .021 + u * 2.) + .95 * FMath::Sin(4 * u + x * .031);
        double roll = FMath::Sin(wave), crease = FMath::Max(0., roll);
        double r =
            radius - 4.9 * crease * crease + 1.9 * FMath::Sin(u * 7 + x * .012) + 1.4 * FMath::Cos(u * 4 - x * .016);
        if (x > length - 83.)
            r -= FMath::Max(0., 1 - FMath::Abs(x - length + 49.) * .04) * 8.;
        return a + d * x + (y * FMath::Cos(u) + z * FMath::Sin(u)) * r;
    };
    for (int i = 0; i <= m; ++i)
    {
        const double x = length * i / m;
        int* row = rows[i % 2];
        int* last = rows[(i + 1) % 2];
        for (int j = 0; j <= n; ++j)
        {
            double u = UE_TWO_PI * j / n;
            V p = Sample(u, x);
            V nrm =
                ((Sample(u + .03, x) - Sample(u - .03, x)) ^ (Sample(u, x + 2) - Sample(u, x - 2))).GetSafeNormal();
            double Y = FMath::Sin(u) * 77., Z = FMath::Cos(u) * 77.;
            const double patch = FMath::Sin(x * .087 + Y * .036 + FMath::Sin(Y * .16)) +
                                 .88 * FMath::Cos(Y * .094 - Z * .087 - x * .013) +
                                 .77 * FMath::Sin(x * .18 + Z * .129) + .55 * FMath::Cos(Y * .34 - x * .386);
            C shade = patch < -1.85  ? C(53, 56, 45)
                      : patch < -.7  ? C(79, 75, 60)
                      : patch < .32  ? Fatigue
                      : patch < 1.53 ? C(115, 112, 86)
                                     : C(157, 146, 115);
            row[j] = s.geo.V(s.Point(p), nrm, shade, {x * .002, u * .15});
            if (i && j)
            {
                s.geo.Face(last[j - 1], last[j], row[j]);
                s.geo.Face(last[j - 1], row[j], row[j - 1]);
            }
        }
    }
    for (double u : {1.23, 1.31})
    {
        for (double x = length * .19; x < length - 66; x += 7)
        {
            V normal = y * FMath::Cos(u) + z * FMath::Sin(u);
            V p = Sample(u, x) + normal * .76, q = Sample(u, x + 7) + normal * .76;
            s.T(u < 1.3 ? Mud : Web, p, q, 1.1, 4);
            if (u > 1.3)
                s.T(Edge, p + normal * .97, (p + q) * .5 + normal * .97, .45, 4);
        }
    }
}

static void Sleeve(Sculpt& s, V elbow, V wrist, bool left)
{
    V d = (wrist - elbow).GetSafeNormal();
    V cuff = wrist - d * 26;
    ClothDetail(s, elbow, cuff);
    s.T(Seam, cuff - d * 30, cuff, 58.2, 24, 54);
    s.T(Web, cuff - d * 26, cuff - d * 7, 65, 28, 63);
    s.T(Edge, cuff - d * 13, cuff - d * 11, 64.65, 28);
    s.T(Shade(Rubber, .8), cuff - d * 6, wrist + d * 19, 49.5, 24, 40);
    s.T(Hide, cuff - d * 5, wrist - d * 4, 51, 24, 49);
    for (int j = 0; j < 4; j++)
        s.T(Mud, cuff + d * (j * 5. - 3), cuff + d * (j * 5. - .5), 51 - j * .35, 24);
    if (left)
        Timepiece(s, wrist - d * 75, d);
}

static void Finger(Sculpt& s, V a, V b, V c, V d, double radius)
{
    auto Digit = [&](V u, V v, double r)
    {
        V ax = (v - u).GetSafeNormal();
        s.T(Hide, u, v, r, 10, r * .89);
        s.T(Rubber, u - ax * r * .12, u + ax * r * .53, r * 1.04, 10, r * .96);
        s.E(Seam, u, {r, r, r}, 9, 5);
    };
    Digit(a, b, radius);
    Digit(b, c, radius * .98);
    Digit(c, d, radius * .89);
    s.E(Rubber, d, V(radius * .82), 10, 6);
}

static void Gloves(Sculpt& s, int gun)
{
    const bool pistol = gun == 0;
    const V left = pistol ? V(415, -81, -111) : gun == 2 ? V(492, -95, -112) : V(532, -98, -113);
    const V right = pistol ? V(400, 60, -128) : V(284, 75, -151);
    Sleeve(s, {60, -431, -192}, left, true);
    Sleeve(s, {36, 274, -209}, right, false);
    // Outer gauntlet and split textured knuckle pads.
    V palm = pistol ? V(471, 29, -107) : V(346, 34, -146);
    s.T(Hide, right, palm, 42, 16, 40);
    s.E(Rubber, palm, {46, 26, 47}, 16, 9);
    s.E(Hide, palm + V(-6, 13, 0), {44, 19, 43}, 16, 8);
    for (int i = 0; i < 4; i++)
    {
        V p = palm + V(31, 8, 32 - i * 19.);
        s.E(Seam, p, {18, 19, 12});
        Finger(s, p, p + V(20, -12, 0), p + V(24, -36, 0), p + V(10, -54, 0), 11);
    }
    s.T(Hide, palm + V(-27, -3, 19), palm + V(-8, -44, 23), 19, 12, 15);

    V a = left + V(51, 30, 7);
    s.T(Rubber, left, a, 38, 16, 41);
    s.E(Hide, a, {49, 29, 44}, 16, 8, R(7, 22, 10));
    V inset = a + V(-5, -19, 4);
    s.E(Seam, inset, {41, 12, 32}, 16, 8, R(9, 24, 10));
    s.E(Mud, inset - V(0, 4, 0), {37, 12, 27}, 16, 8, R(10, 23, 10));
    for (int i = 0; i < 4; ++i)
    {
        V p = a + V((pistol ? 33 : 39) - i * 18., 0, (pistol ? 24 - i * 17. : -5 + i * .8));
        s.E(Mud, p, {14, 18, 16});
        V q = p + V(pistol ? 14 : 3, 24, -7);
        V e = q + V(pistol ? 5 : 1, 35, pistol ? 0 : 6);
        V t = e + V(pistol ? 0 : 1, 20, pistol ? 1 : 27);
        Finger(s, p, q, e, t, 12);
        V pad = p + V(-2, -11, 7);
        s.E(Seam, pad, {10, 9, 13}, 10, 6);
        s.E(Rubber, pad + V(0, -2, 2), {8, 9, 11}, 10, 6);
    }
    // Thumb and contrasting gusset.
    V joint = a + V(13, 10, 35), arch = joint + V(34, 8, 17), tip = arch + V(29, 9, 1);
    s.E(Hide, joint, {33, 23, 21}, 16, 8, R(26, 0, 0));
    s.T(Rubber, joint, arch, 18, 12, 16);
    s.T(Mud, joint + V(-9, -12, 7), arch + V(-7, -12, 7), 6, 9);
    s.T(Seam, joint + V(-11, -15, 9), arch + V(-7, -15, 10), 2, 7);
    s.E(Mud, arch, {20, 16, 16}, 14, 7);
    s.T(Mud, arch, tip, 15.9, 14, 13);
    s.E(Seam, tip, {14, 13, 12}, 12, 7);
    s.E(Hide, tip + V(-4, -2, 3), {14, 13, 11}, 12, 7);
    for (int j = 0; j < 4; ++j)
        s.T(Seam, arch + V(j * 3., -10, 13), arch + V(j * 3. + 4, -16, 3), 1.1, 6);
    s.E(Seam, joint + V(-18, -16, 7), {16, 8, 11}, 12, 6, R(24, 16, 0));
    s.E(Pocket, joint + V(-20, -18, 8), {14, 7, 9}, 12, 6, R(24, 16, 0));
    for (int j = 0; j < 4; j++)
        s.T(Mud, joint + V(-28 + j * 4., -25, 5. + j), joint + V(-23. + j * 4., -25, 11. + j), 1.2, 6);
    // Small bar tacks at the cuff.
    for (int j = 0; j < 8; ++j)
        s.T(Web, a + V(-30 + j * 6., -27 + j * 2., 19), a + V(-27 + j * 6., -26 + j * 2., 22), .9, 5);
}

void View(FGeo& g, int gun)
{
    Sculpt s{g, Stance(gun)};
    if (gun == 0)
        ShortKit(s);
    else
        LongKit(s, gun);
    Gloves(s, gun);
}

// Field uniform. Separate thigh pivots let the distance-independent gait
// blend from climbing to running without evaluating an animation graph.
static void Leg(Sculpt& s, double sign, bool seated, bool own = false, bool ready = false)
{
    V knee = seated ? V(406, sign * 26, -24) : V(34, sign * 17, -383);
    V ankle = seated ? V(377, sign * 42, -436) : V(-11, sign * 34, -793);
    if (own)
    {
        knee.X += 88 - 19 * sign;
        ankle.X += 168 - 76 * sign;
        ankle.Y += 51 * sign;
    }
    if (ready)
    {
        knee.X += 32. - 54 * sign;
        ankle.X -= 112 * sign;
        knee.Y += 24 * sign;
        ankle.Y += 62 * sign;
    }
    s.E(Mud, {0, 0, 9}, {99, 93, 106});
    s.Cloth({0, 0, 4}, knee, 97, 76, Fatigue, true, 10);
    s.Cloth(knee, ankle, 74, 57, Web, true, 10);
    s.E(Mud, knee, {88, 77, 93});
    V pocket = knee * .55 + V(0, sign * 76, 0);
    V down = seated ? V(1, 0, 0) : V(0, 0, -1);
    R rot(seated ? 90 : 0, 0, 0);
    s.B(Pocket, pocket, {114, 35, 145}, rot);
    s.B(Web, pocket + V(0, sign * 18, 0), {107, 17, 133}, rot);
    s.B(Clay, pocket - down * 44 + V(0, sign * 26, 0), {119, 18, 44}, rot);
    s.B(Hide, pocket - down * 23 + V(0, sign * 34, 0), {19, 7, 67}, rot);
    s.T(Pocket, knee * .82, knee * .91, 81, 12);
    s.T(Seam, knee * .80, knee * .83, 83, 12);
    s.T(Pocket, knee * .80 + ankle * .20, knee * .74 + ankle * .26, 77, 12);
    s.E(Hide, knee + V(62, 0, 0), {45, 73, 91}, 9, 5);
    s.E(Pocket, knee + V(76, 0, 0), {42, 69, 87}, 9, 5);
    s.E(Mud, knee + V(98, 0, 0), {26, 57, 71}, 9, 5);
    for (int j = 0; j < 3; j++)
        s.B(Seam, knee + V(123 - FMath::Abs(j - 1) * 3., 0, j * 26. - 26), {4, 70, 6});
    V shoe = ankle;
    s.T(Hide, shoe - V(0, 0, 4), shoe + V(0, 0, 110), 72, 11, 63);
    s.T(Rubber, shoe + V(0, 0, 88), shoe + V(0, 0, 117), 66, 11);
    s.E(Hide, shoe + V(52, 0, -33), {144, 72, 57}, 11, 6);
    s.E(Mud, shoe + V(92, 0, -24), {109, 71, 48}, 11, 5);
    s.Hull(Rubber, shoe + V(55, 0, -84), {289, 144, 31}, 13, 7);
    s.E(Seam, shoe + V(147, 0, -56), {58, 73, 39}, 9, 5);
    for (int j = 0; j < 6; ++j)
        s.B(Seam, shoe + V(32 + j * 38. - 72, 0, -101), {29, 136, 12});
    for (int j = 0; j < 4; ++j)
    {
        const double t = double(j);
        s.Bar(Seam, shoe + V(55 + t * 13., 33, 57 - t * 19.), shoe + V(74 + t * 13., -33, 35 - t * 19.), 7, 6);
        s.Bar(Pocket, shoe + V(55 + t * 13., -33, 57 - t * 19.), shoe + V(74 + t * 13., 33, 35 - t * 19.), 7, 6);
    }
}

static void Helmet(Sculpt& s)
{
    const V save = s.offset;
    s.offset += V(36, 9, 1691);
    s.E(Rubber, {0, 0, -26}, {103, 92, 127}, 14, 9);
    s.E(Seam, {46, 0, -52}, {71, 77, 79}, 14, 7);
    s.E(Mud, {75, 0, -61}, {54, 73, 60}, 12, 7);
    s.E(Hide, {105, 0, -54}, {37, 56, 47}, 12, 6);
    for (int j = 0; j < 4; j++)
        s.B(Seam, {140 - FMath::Abs(j - 1.5) * 3, 0, -77 + j * 14.}, {5, 40, 5});
    for (double f : {-1., 1.})
    {
        s.Bar(Rubber, {51, 87 * f, -45}, {111, 47 * f, -97}, 18, 14);
        s.Bar(Pocket, {57, 87 * f, -45}, {117, 47 * f, -97}, 12, 10);
        s.B(Rubber, {101, 64 * f, -80}, {17, 15, 22}, R(26, -28 * f, 0));
    }
    // Continuous wraparound visor, edged in two thicknesses of rubber.
    auto Arc = [](double t, double z, double r)
    {
        const double a = t * .107;
        return V(15 + FMath::Cos(a) * r, FMath::Sin(a) * r * .9,
                 z + (FMath::Abs(t) < 2 ? FMath::Max(0., -z * .4) : 0.));
    };
    for (int i = -10; i < 10; ++i)
    {
        const double t = double(i);
        auto Strip = [&](C c, double a, double b, double r, double u)
        { s.Q(c, Arc(t, a, r), Arc(t + 1, a, r), Arc(t + 1, b, u), Arc(t, b, u)); };
        Strip(Rubber, -39, 40, 109, 113);
        Strip(Seam, -39, -31, 109, 120);
        Strip(Charcoal, -31, -26, 120, 121);
        Strip(C(38, 49, 51, 121), -26, -11, 121, 123);
        Strip(C(45, 53, 52, 109), -11, 6, 123, 123);
        Strip(i == -7 || i == 4 ? C(123, 115, 91, 116) : C(57, 68, 67, 103), 6, 17, 123, 124);
        Strip(C(37, 44, 43, 117), 17, 27, 124, 122);
        Strip(Rubber, 27, 34, 122, 120);
        Strip(Seam, 34, 39, 120, 111);
    }
    // A fabric cover with segmented panels and a thick exposed rim.
    const C panel[9] = {Fatigue, Mud, Web, Clay, Web, Pocket, Web, Mud, Fatigue};
    auto Shell = [](double t, int row)
    {
        const double a = t * UE_TWO_PI / 18.;
        const double radius[6] = {.98, 1.04, 1.02, .91, .67, .24};
        const double z[6] = {18, 34, 69, 101, 141, 160};
        return V(8 + FMath::Cos(a) * radius[row] * 140, FMath::Sin(a) * radius[row] * 119,
                 z[row] + (row < 2 ? (FMath::Cos(a) - .2) * (row == 0 ? 38 : 29) : 0.));
    };
    for (int i = 0; i < 18; i++)
    {
        for (int j = 0; j < 5; j++)
        {
            const C c = j == 0 ? Seam : j == 1 ? Pocket : panel[(i + j * j + 3 * i * j) % 9];
            s.Q(c, Shell(i, j), Shell(i + 1, j), Shell(i + 1, j + 1), Shell(i, j + 1));
        }
        s.geo.Tri(s.Point(Shell(i, 5)), s.Point(Shell(i + 1, 5)), s.Point({7, 0, 165}), Web);
    }
    s.B(Pocket, {-105, 0, 55}, {56, 113, 83}, R(24, 0, 0));
    s.B(Black, {-133, 0, 44}, {15, 89, 54}, R(24, 0, 0));
    s.B(Seam, {141, 0, 75}, {22, 65, 58}, R(18, 0, 0));
    s.B(Hide, {154, 0, 70}, {16, 42, 37}, R(18, 0, 0));
    s.B(Black, {163, 0, 70}, {10, 25, 17});
    s.B(Metal, {169, 0, 70}, {4, 17, 6});
    s.B(Seam, {-4, 0, 161}, {43, 72, 10});
    s.B(Web, {-4, 0, 167}, {31, 60, 6});
    for (double f : {-1., 1.})
    {
        s.B(Seam, {3, f * 117, 36}, {142, 19, 30}, R(9, 0, 0));
        s.B(Web, {1, f * 125, 35}, {124, 11, 21}, R(9, 0, 0));
        for (int i = 0; i < 5; ++i)
            s.B(Rubber, {-36 + i * 17., 131 * f, 28 + 3. * i}, {11, 3, 7}, R(9, 0, 0));
        s.E(Black, {-19, 106 * f, -23}, {54, 31, 74}, 10, 6);
        s.E(Pocket, {-19, 129 * f, -23}, {47, 24, 64}, 10, 6);
        s.B(Seam, {-27, 150 * f, -25}, {48, 9, 55});
        s.B(Mud, {-26, 156 * f, -25}, {36, 4, 43});
        s.B(Pocket, {7, 101 * f, 83}, {76, 17, 41}, R(0, 0, 24 * f));
        s.B(Edge, {17, 110 * f, 88}, {28, 4, 15}, R(0, 0, 24 * f));
        s.Bar(Seam, {132, 43 * f, 57}, {125, 34 * f, 105}, 14, 11);
        s.Bar(Web, {125, 34 * f, 105}, {68, 32 * f, 153}, 8, 9);
        s.Bar(Mud, {68, 32 * f, 153}, {-4, 27 * f, 166}, 10, 12);
        s.T(Rubber, {114, 75 * f, 43}, {118, 80 * f, 78}, 5, 8);
        s.T(Rubber, {118, 80 * f, 78}, {62, 71 * f, 137}, 5, 8);
        s.T(Rubber, {-20, 144 * f, 2}, {-38, 129 * f, 32}, 6, 7);
        s.T(Rubber, {4, 144 * f, 2}, {21, 129 * f, 41}, 6, 7);
    }
    s.T(Black, {-7, -143, -67}, {61, -123, -110}, 5, 8);
    s.T(Black, {61, -123, -110}, {131, -47, -94}, 5, 8);
    s.E(Rubber, {132, -44, -92}, {17, 24, 15}, 8, 5);
    s.offset = save;
}

static void Vest(Sculpt& s)
{
    s.E(Mud, {0, 0, 946}, {147, 190, 115}, 11, 6);
    s.E(Fatigue, {0, 0, 1212}, {148, 210, 310}, 12, 9);
    s.E(Pocket, {8, 0, 1408}, {160, 210, 138});
    s.E(Seam, {25, 0, 1533}, {116, 130, 79});
    s.E(Mud, {31, 0, 1547}, {115, 129, 66}, 12, 6);
    s.E(Web, {31, 0, 1519}, {120, 137, 45}, 12, 5);
    for (double f : {-1., 1.})
    {
        s.E(Web, {6, f * 131, 1440}, {146, 52, 107}, 9, 6);
        s.Bar(Pocket, {155, f * 115, 1362}, {70, f * 135, 1520}, 63, 32);
        s.Bar(Edge, {164, f * 115, 1351}, {79, f * 135, 1514}, 44, 13);
        s.B(Seam, {153, 121 * f, 1404}, {23, 57, 51}, R(30, 0, 0));
        s.B(Hide, {164, 121 * f, 1401}, {20, 31, 34}, R(30, 0, 0));
    }
    s.Hull(Pocket, {58, 0, 1263}, {218, 326, 302}, 47, 13);
    s.Hull(Web, {139, 0, 1268}, {67, 305, 291}, 50, 11);
    s.B(Pocket, {175, 0, 1362}, {9, 147, 57});
    s.B(Seam, {181, 0, 1362}, {6, 132, 46});
    Rank(s, {185, 0, 1362}, {0, 46, 0}, {0, 0, 37}, Sand);
    for (int j = 0; j < 5; j++)
    {
        s.B(Shade(Clay, .85), {174, 0, 1135 + j * 42.}, {13, 262, 24});
        for (int k = 0; k < 6; k++)
            s.B(Pocket, {181, -111 + k * 44., 1135 + j * 42.}, {4, 5, 24});
    }
    for (int j = 0; j < 3; j++)
    {
        const double y = j * 94. - 94.;
        s.Hull(Hide, {189, y, 1163}, {60, 91, 171}, 9);
        s.Hull(Black, {192, y, 1240}, {45, 75, 71}, 6);
        s.Hull(Web, {214, y, 1153}, {43, 85, 144}, 8);
        s.B(Mud, {233, y, 1191}, {12, 79, 51});
        s.B(Clay, {240, y, 1171}, {6, 18, 64});
        s.B(Pocket, {240, y, 1141}, {9, 24, 15});
        s.B(Clay, {198, y, 1274}, {49, 24, 13});
        for (double f : {-1., 1.})
        {
            s.B(Mud, {235, y + f * 32, 1128}, {6, 5, 85});
            s.B(Sand, {239, y + f * 32, 1188}, {3, 6, 36});
        }
    }
    s.Hull(Seam, {0, 0, 1021}, {286, 390, 77}, 34, 24);
    s.B(Black, {149, 0, 1025}, {19, 102, 57});
    s.B(Metal, {159, 0, 1025}, {9, 78, 40});
    s.B(Seam, {166, 0, 1025}, {12, 53, 30});
    for (double f : {-1., 1.})
    {
        s.Hull(Pocket, {8, f * 182, 1008}, {129, 87, 136}, 16);
        s.B(Web, {3, f * 222, 1041}, {115, 21, 49});
        s.B(Seam, {2, f * 231, 1016}, {21, 9, 59});
        s.Hull(Hide, {-186, f * 151, 1251}, {143, 68, 246}, 21, 11);
        s.B(Fatigue, {-177, f * 183, 1242}, {119, 15, 212});
        s.B(Seam, {-174, f * 187, 1233}, {141, 13, 31});
    }
    // Pack with rolled shoulders, compression straps and radio whip.
    s.Hull(Pocket, {-176, 0, 1269}, {198, 307, 433}, 55, 32);
    s.Hull(Web, {-246, 0, 1243}, {132, 278, 351}, 55, 19);
    s.Hull(Mud, {-291, 0, 1186}, {101, 225, 171}, 25, 10);
    s.B(Web, {-343, 0, 1231}, {13, 202, 45});
    for (double f : {-1., 1.})
    {
        s.B(Hide, {-313, 86 * f, 1321}, {19, 41, 134});
        s.B(Hide, {-341, 86 * f, 1180}, {14, 41, 137});
        s.B(Black, {-348, 86 * f, 1223}, {18, 52, 41});
        s.B(Pocket, {-358, 86 * f, 1223}, {8, 34, 18});
    }
    s.B(Seam, {-313, 0, 1344}, {12, 102, 59});
    Rank(s, {-322, 0, 1344}, {0, -59, 0}, {0, 0, 42}, Sand);
    s.B(Signal, {-319, 84, 1357}, {14, 38, 21});
    s.B(Black, {-174, 141, 1430}, {87, 80, 85});
    s.T(Black, {-174, 141, 1450}, {-180, 139, 1525}, 14, 8);
    s.T(Rubber, {-180, 139, 1525}, {-237, 143, 1843}, 5, 7, 3);
}

static void Patrol(Sculpt& s, bool seated)
{
    const V stock = seated ? V(346, 112, 952) : V(113, 81, 1434);
    const V d = seated ? V(-.047, -.36, .931) : V(.998, -.052, .034);
    const V down = seated ? V(-1, 0, 0) : V(0, 0, -1);
    auto P = [&](double u, double v = 0.) { return stock + d * u + down * v; };
    s.Bar(Black, P(0), P(637), 46, 69);
    s.Bar(Ash, P(59), P(179), 41, 52);
    s.Bar(Mud, P(189), P(539), 57, 78);
    s.Bar(Charcoal, P(541), P(616), 53, 64);
    s.Bar(Rubber, P(303), P(314, 164), 42, 66);
    s.T(Black, P(557), P(809), 14, 9);
    s.T(Charcoal, P(768), P(808), 22, 9);
    s.T(Black, P(209, -55), P(291, -55), 33, 12);
    s.T(C(63, 80, 87, 121), P(290, -55), P(293, -55), 23, 10);
    for (int i = 0; i < 5; i++)
        s.Bar(Rubber, P(475 + i * 22), P(484 + i * 22), 62, 81);
    if (seated)
    {
        const V front = V(40, 0, 0);
        auto Strip = [&](C c, double start, double len, double w, double h, double side = 0.)
        {
            const V bias = front + V(0, side, side * .385);
            s.Bar(c, P(start) + bias, P(start + len) + bias, w, h);
        };
        Strip(Ash, 200, 234, 37, 8);
        Strip(Charcoal, 318, 117, 43, 9);
        Strip(Hide, 330, 99, 19, 12);
        Strip(Seam, 243, 64, 42, 10);
        Strip(Metal, 259, 34, 32, 12);
        Strip(Signal, 415, 8, 36, 14);
        for (int i = 0; i < 6; ++i)
            Strip(Black, 263 + 5 * i, 2, 26, 13);
        for (int i = 0; i < 6; ++i)
            Strip(Charcoal, 340 + 11 * i, 6, 11, 14);
        for (double k : {-1., 1.})
            Strip(Black, 153, 314, 8, 14, k * 25);
        for (int i = 0; i < 9; i++)
            Strip(Ash, 292 + i * 21, 8, 8, 17, -29);
        for (double i : {333., 409., 223.})
        {
            V base = P(i) + front + V(0, 13, 5);
            s.T(Black, base, base + V(8, 0, 0), 6, 9);
            s.T(Metal, base + V(7, 0, 0), base + V(9, 0, 0), 3, 6);
        }
        s.T(Ash, P(271, -55), P(282, -55), 37, 12);
        s.T(Hide, P(202, -55), P(214, -55), 36, 12);
    }
    for (double f : {-1., 1.})
    {
        V shoulder(11, f * 198, 1410);
        V elbow = seated ? V(123, 234 * f, 1137) : f > 0 ? V(45, 291, 1265) : V(229, -214, 1203);
        V fist = f > 0 ? P(188, 56) : P(432, 29);
        V axis = (fist - elbow).GetSafeNormal();
        s.E(Fatigue, shoulder, {111, 98, 113}, 9, 6);
        s.Cloth(shoulder, elbow, 89, 68, Web);
        s.E(Mud, elbow, {81, 72, 76});
        s.Cloth(elbow, fist - axis * 51, 73, 53, Fatigue);
        s.T(Rubber, fist - axis * 72, fist - axis * 23, 56, 10, 47);
        s.T(Web, fist - axis * 61, fist - axis * 44, 55, 10);
        s.E(Rubber, fist, {57, 55, 56}, 10, 6);
        s.E(Hide, fist + V(0, 15 * f, 0), {53, 51, 55}, 10, 6);
        for (int j = 0; j < 4; j++)
            s.E(Rubber, fist + d * (20. * j - 31.) + V(0, 41 * f, 4), {15, 25, 26}, 7, 4);
        if (seated)
        {
            s.E(Hide, fist + V(15, 38 * f, 10), {52, 31, 53}, 9, 6);
            for (int j = 0; j < 4; ++j)
            {
                V a = fist + d * (21. * j - 30.) + V(33, 48 * f, 4);
                V b = a + V(f < 0 ? 34 : 27, -23 * f, -6 * f);
                V end = b + V(1, -34 * f, -12 * f);
                s.T(Mud, a, b, 12, 8);
                s.T(Hide, b, end, 11, 8);
                s.E(Seam, b, {13, 12, 11}, 7, 4);
                s.E(Rubber, end, {11, 11, 11}, 7, 4);
            }
        }
        V patch = shoulder * .81 + elbow * .19 + V(0, 87 * f, 0);
        R r = R(0, (elbow.X - shoulder.X) * .16 * f, 0);
        s.B(Pocket, patch, {97, 19, 108}, r);
        s.B(Mud, patch + V(0, 11 * f, 12), {76, 9, 65}, r);
        s.B(Signal, patch + V(0, 16 * f, 22), {58, 4, 13}, r);
        s.B(Edge, patch + V(0, 16 * f, 6), {58, 4, 13}, r);
        V tag = patch + V(31, 8 * f, -55);
        s.Bar(Seam, tag, tag + V(28, -29 * f, -6), 25, 9);
        s.T(Web, tag + V(22, -29 * f, 0), tag + V(24, -28 * f, -57), 9, 7);
    }
}

static void Distant(Sculpt& s)
{
    s.E(Mud, {0, 0, 955}, {149, 189, 147}, 8, 5);
    s.E(Fatigue, {0, 0, 1255}, {163, 212, 296}, 8, 5);
    s.B(Pocket, {71, 0, 1244}, {213, 333, 313});
    s.B(Mud, {192, 0, 1186}, {71, 275, 166});
    s.B(Web, {-169, 0, 1263}, {193, 295, 404});
    s.B(Pocket, {-283, 0, 1220}, {95, 241, 243});
    s.B(Signal, {-333, 75, 1300}, {15, 47, 24});
    s.B(Seam, {0, 0, 1017}, {288, 390, 69});
    s.E(Pocket, {4, 0, 1521}, {119, 130, 89}, 7, 4);
    s.B(Black, {150, 0, 1017}, {29, 92, 44});
    s.E(Rubber, {51, 0, 1644}, {107, 108, 149}, 8, 6);
    s.E(Web, {39, 0, 1751}, {139, 136, 116}, 8, 5);
    s.B(Lacquer, {141, 0, 1694}, {79, 216, 65});
    s.E(Hide, {117, 0, 1633}, {66, 68, 67}, 7, 4);
    for (double f : {-1., 1.})
    {
        V hip(0, 100 * f, 911), knee(28 - 23 * f, 115 * f, 516), ankle(-21 - 31 * f, 134 * f, 93);
        V elbow = f > 0 ? V(45, 291, 1265) : V(229, -214, 1203);
        V hand = f > 0 ? V(305, 64, 1382) : V(529, 65, 1419);
        s.T(Web, hip, knee, 103, 7, 82);
        s.T(Mud, knee, ankle, 78, 7, 61);
        s.E(Pocket, knee, {97, 88, 102}, 7, 4);
        s.B(Pocket, hip + V(22, 76 * f, -195), {133, 55, 154});
        s.T(Hide, ankle, ankle + V(0, 0, 111), 71, 7, 63);
        s.E(Hide, ankle + V(49, 0, -18), {144, 72, 65}, 7, 4);
        s.B(Rubber, ankle + V(49, 0, -73), {260, 131, 39});
        s.E(Black, {-17, 114 * f, 1661}, {47, 27, 64}, 7, 4);
        s.B(Mud, {191, 69 * f, 1190}, {47, 81, 151});
        s.E(Fatigue, {13, f * 189, 1416}, {119, 98, 105}, 7, 5);
        s.T(Fatigue, {18, f * 189, 1416}, elbow, 94, 7, 74);
        s.T(Web, elbow, hand, 77, 7, 52);
        s.E(Mud, elbow, {75, 67, 69}, 7, 4);
        s.E(Rubber, hand, {65, 57, 62}, 7, 4);
    }
    s.B(Black, {416, 66, 1445}, {622, 67, 86});
    s.B(Black, {834, 66, 1445}, {238, 36, 39});
    s.B(Black, {405, 66, 1351}, {77, 50, 203});
    s.B(Black, {359, 66, 1504}, {89, 60, 56});
}

void Soldier(FGeo& g, int part)
{
    Sculpt s{g};
    const bool seated = part == 4;
    if (part == 3)
    {
        Distant(s);
        return;
    }
    if (part == 1 || part == 2)
    {
        Leg(s, part == 1 ? -1. : 1., false);
        return;
    }
    if (part == 5)
    {
        for (double f : {-1., 1.})
        {
            s.offset = {0, f * 104, 900};
            Leg(s, f, false, false, true);
        }
        s.offset = V::ZeroVector;
        // The two jumpers at the door have a larger harness and carry pack.
        for (double f : {-1., 1.})
        {
            V low(-210, 168 * f, 1050), mid(-275, 137 * f, 1254), high(-151, 156 * f, 1496);
            s.Bar(Seam, low, mid, 51, 28);
            s.Bar(Seam, mid, high, 51, 28);
            s.Bar(Clay, mid + V(0, 0, 9), high + V(0, 0, 12), 34, 24);
            s.Bar(Web, high, {-22, 136 * f, 1524}, 54, 20);
            s.Bar(Seam, {-22, 136 * f, 1524}, {90, 136 * f, 1508}, 48, 18);
            s.Hull(Rubber, {-192, 157 * f, 1437}, {74, 62, 54}, 7);
            s.Hull(Hide, {-204, 161 * f, 1461}, {41, 55, 33}, 5);
            s.B(Signal, {-228, 161 * f, 1461}, {10, 44, 12});
            for (int j = 0; j < 3; j++)
            {
                s.B(Seam, {-279, 175 * f, 1290 + j * 34.}, {82, 19, 21});
                s.B(Mud, {-277, 183 * f, 1290 + j * 34.}, {74, 11, 14});
            }
        }
        s.Hull(Web, {-262, 0, 1427}, {138, 247, 113}, 35, 13);
        s.Hull(Hide, {-319, 0, 1438}, {56, 220, 82}, 21);
        s.Hull(Pocket, {-345, 0, 1438}, {19, 185, 69}, 18);
        s.B(Mud, {-356, 0, 1438}, {8, 157, 24});
        for (double f : {-1., 1.})
            s.B(Clay, {-361, 53 * f, 1438}, {7, 11, 23});
        s.B(Signal, {-362, 0, 1438}, {6, 75, 10});
    }
    if (seated)
    {
        for (double f : {-1., 1.})
        {
            s.offset = {0, 100 * f, 543};
            Leg(s, f, true);
        }
        s.offset = {0, 0, -357};
    }
    Vest(s);
    Helmet(s);
    Patrol(s, seated);
}

void Canopy(FGeo& g)
{
    Sculpt s{g};
    constexpr int ribs = 11;
    auto Surface = [](double t, double chord, double bulge)
    {
        const double a = (t - 5.5) * .136;
        const double depth = (1. - chord * chord) * .83 + .17;
        const double radius = 5190 + bulge * depth;
        return V(-114 + chord * 1310 - FMath::Abs(a) * 164, radius * FMath::Sin(a),
                 142 + radius * FMath::Cos(a) + depth * 187 - chord * 76);
    };
    for (int j = 0; j < ribs; j++)
    {
        C panel = j == 1 || j == 9 ? C(145, 84, 47) : j == 0 || j == 10 || j == 5 ? Pocket : Fatigue;
        for (int k = 0; k < 2; k++)
        {
            double a = j + k * .5, b = a + .5;
            const double h0 = k ? 312 : 211, h1 = k ? 211 : 312;
            for (int i = 0; i < 6; i++)
            {
                double d = i / 3. - 1, e = (i + 1) / 3. - 1;
                s.Q(i == 0 ? Mud : panel, Surface(a, d, h0), Surface(a, e, h0), Surface(b, e, h1), Surface(b, d, h1));
                s.Q(Shade(panel, .76), Surface(a, d, 0), Surface(b, d, 0), Surface(b, e, 0), Surface(a, e, 0));
                if (k == 0)
                {
                    s.Q(Pocket, Surface(a, d, 0), Surface(a, e, 0), Surface(a, e, 211), Surface(a, d, 211));
                    if (j == ribs - 1)
                        s.Q(Pocket, Surface(b + .5, d, 0), Surface(b + .5, d, 211), Surface(b + .5, e, 211),
                            Surface(b + .5, e, 0));
                }
            }
            s.Q(Seam, Surface(a, 1, 0), Surface(b, 1, 0), Surface(b, 1, h1), Surface(a, 1, h0));
            s.Q(Web, Surface(a, -1, 0), Surface(a, -1, h0), Surface(b, -1, h1), Surface(b, -1, 0));
        }
    }
    for (double f : {-1., 1.})
    {
        V shoulder = {26, f * 228, 1428}, riser = {29, f * 382, 2090};
        s.Bar(Seam, shoulder, riser, 34, 21);
        s.Bar(Metal, riser - V(0, 0, 42), riser, 36, 27);
        for (int j = 0; j < 6; j += 2)
        {
            V split = V(35, 0, 2970) + V(0, 1, 0) * f * (660 + j * 241);
            s.T(Seam, riser, split, 8, 4);
            for (double u : {0., 1.})
                for (double v : {-.72, .7})
                    s.T(Seam, split, Surface(f < 0 ? 5 - j - u : 6 + j + u, v, 0), 5, 4);
        }
    }
}

// Freefall and swim hands. The fingers are offset along the knuckle arc,
// with increasingly flexed outer digits and a rolled thumb pad.
static void Spread(Sculpt& s, double f, bool swim)
{
    V wrist = swim ? V(394, 272 * f, -187) : V(362, 280 * f, -76);
    V forearm(45, 358 * f, -298);
    Sleeve(s, forearm, wrist, f < 0.);
    const V d = V(1, (swim ? -.3 : .19) * f, swim ? .08 : .69).GetSafeNormal();
    const V side =
        ((V::UpVector ^ d).GetSafeNormal() * f + ((d ^ (V::UpVector ^ d)).GetSafeNormal() * (swim ? .14 : .43)))
            .GetSafeNormal();
    const V up = (d ^ side) * f;
    auto P = [&](double x, double y, double z) { return wrist + d * x + side * y + up * z; };
    s.T(Rubber, wrist - d * 26, P(42, 0, -1), 38, 14, 32);
    s.T(Mud, P(8, -18, 0), P(100, -19, 0), 26, 14, 24);
    s.T(Hide, P(12, 14, 0), P(86, 19, 0), 25, 14, 24);
    s.T(Seam, P(37, -34, 3), P(37, 34, 3), 27, 14, 26);
    s.T(Hide, P(72, -30, 3), P(72, 31, 3), 29, 14, 27);
    s.T(Mud, P(60, -31, 10), P(60, 31, 10), 20, 14, 19);
    s.T(Rubber, P(22, -30, 16), P(22, 31, 16), 18, 14, 17);
    s.T(Hide, P(22, -28, 20), P(22, 29, 20), 15, 14, 14);
    Rank(s, P(22, 0, 35.9), side * 19, d * 17, Edge);
    for (int i = 0; i < 4; i++)
    {
        const double lens[4] = {84, 95, 89, 72};
        const double width[4] = {12.3, 12.7, 11.9, 10.6};
        const double len = lens[i], x = 88 - 4 * FMath::Square(i - 1.), y = (i - 1.5) * 22.;
        const double fan = (swim ? .13 : .69) * y;
        V a = P(x, y, 0), b = P(x + .42 * len, y + fan, 1.), c = P(x + .73 * len, y + fan * 1.52, -5. - 2 * i),
          t = P(x + len, y + fan * 1.93, -13 - i * 4.);
        Finger(s, a, b, c, t, width[i]);
        s.E(Seam, a + up * 11, {16, 14, 14}, 11, 6);
        s.E(Rubber, a + up * 17, {17, 12, 11}, 11, 6);
        s.T(Mud, a + up * 25 - side * 6, a + up * 25 + side * 6, 2., 6);
        s.T(Rubber, a + up * 22 - d * 24, a + up * 24 - d * 4, 4., 7);
        s.T(Mud, b + up * 10, c + up * 9, 4.3, 7);
    }
    V base = P(25, -34, -6), a = P(42, -58, -13), b = P(74, -76, -13), t = P(93, -89, -20);
    s.E(Mud, base, {28, 23, 26}, 12, 7);
    s.T(Hide, base, a, 23, 13, 16);
    Finger(s, a, b, t - d * 10, t, 14.);
    s.E(Rubber, a + up * 9, {14, 14, 9});
}

static void Lift(Sculpt& s, double f)
{
    V grip(397, f * 318, 12);
    V wrist = grip + V(-22, 34 * f, -89);
    Sleeve(s, {142, f * 398, -342}, wrist, f < 0.);
    auto P = [&](double x, double y, double z) { return grip + V(x, y * f, z); };
    V upper = P(42, 14, 236), anchor = P(45, 150, -454);
    s.Bar(Seam, anchor, upper, 51, 13);
    s.Bar(Web, anchor - V(2, 0, 0), upper - V(2, 0, 0), 44, 14);
    s.Bar(Pocket, upper, P(-42, 98, 791), 48, 12);
    s.Bar(Clay, upper - V(3, 0, 0), P(-45, 98, 791), 39, 12);
    s.Bar(Mud, upper, P(301, 68, 841), 38, 13);
    s.Bar(Hide, P(26, 12, 174), P(48, 13, 252), 60, 21);
    s.Bar(Black, P(8, 9, 147), P(18, 9, 174), 59, 13);
    for (double k : {-1., 1.})
    {
        V top = P(22, k * 26 + 9, 179), low = P(7, k * 26 + 9, 122);
        s.T(Metal, top, low, 5.3, 9);
        s.T(Metal, low, P(7, 9, 122), 5.3, 9);
        s.T(Black, upper + V(0, k * 17, 0), P(42 + 132 * k, 47, 576), 6.2, 8);
        s.T(Seam, P(42 + 132 * k, 47, 576), P(42 + 270 * k, 62, 871), 3.7, 8);
    }
    s.Bar(Mud, P(38, 13, 236), P(-2, 8, 157), 26, 12);
    s.Bar(Signal, P(13, 9, 125), P(67, 0, 4), 29, 9);
    s.Bar(Shade(Signal, .73), P(5, 9, 125), P(-63, 0, 4), 29, 9);
    s.Bar(Mud, P(-1, 9, 125), P(-69, 0, 4), 6, 1);
    s.T(Hide, P(-68, 0, 0), P(76, 0, 0), 21, 14);
    s.T(Clay, P(-69, 0, 0), P(-58, 0, 0), 23, 14);
    s.T(Rubber, P(-71, 0, 0), P(-68, 0, 0), 21, 18);
    s.T(Metal, P(-72, 0, 0), P(-70, 0, 0), 14, 18);
    s.T(Hide, P(-73, 0, 0), P(-71, 0, 0), 12, 16);
    s.T(Black, P(-74, 0, 0), P(-72, 0, 0), 8, 12);
    s.T(Metal, P(-75, 0, 0), P(-74, 0, 0), 5, 6);
    s.T(Web, P(61, 0, 0), P(75, 0, 0), 24, 14);

    s.T(Seam, wrist, P(-4, 37, -12), 38, 16, 42);
    s.E(Hide, P(0, 39, -6), {57, 31, 57}, 15, 8);
    s.E(Mud, P(-8, 47, 0), {56, 17, 45}, 15, 8);
    for (int i = 0; i < 4; ++i)
    {
        const double x = i * 24. - 33.;
        V a = P(x, 27, 17), b = P(x, 3, 33), c = P(x, -26, 19), t = P(x - 5, -31, -11 + i * 1.6);
        Finger(s, a, b, c, t, i == 3 ? 11.2 : 13.);
        s.E(Rubber, a + V(0, 0, 5), {14, 18, 16});
        s.T(Mud, b + V(-7, 0, 12), b + V(7, 0, 12), 3, 6);
        s.T(Web, c + V(-8, f * -9, 6), c + V(8, f * -9, 6), 2, 7);
        s.T(Rubber, c + V(-8, f * -10, 2), c + V(8, f * -10, 2), 2., 7);
        s.T(Mud, c + V(-8, f * -11, -3), c + V(8, f * -11, -3), 2., 7);
    }
    s.E(Seam, P(-34, 3, -49), {35, 35, 39}, 15, 8);
    s.E(Hide, P(-44, -10, -39), {29, 33, 35}, 15, 8);
    V thumb = P(-45, -31, -30), arch = P(-21, -47, -19), end = P(8, -48, -14);
    s.T(Mud, thumb, arch, 19, 14, 16);
    s.E(Hide, thumb, {17, 18, 17}, 14, 7);
    s.E(Mud, arch, {16, 17, 17}, 14, 7);
    s.T(Hide, arch, end, 16, 16, 13);
    s.E(Hide, end, {14, 14, 14}, 12, 7);
    for (int i = 0; i < 3; i++)
    {
        V p = arch + V(-9 + i * 5., -16 * f, 0);
        s.T(Seam, p + V(0, 2 * f, -7), p + V(0, 2 * f, 9), 1.6, 6);
    }
}

void Rig(FGeo& g, int pose)
{
    Sculpt s{g};
    for (double f : {-1., 1.})
    {
        if (pose == 0)
            Lift(s, f);
        if (pose == 1 || pose == 2)
            Spread(s, f, pose == 2);
        if (pose == 3)
        {
            s.offset = {-143, f * 130, 900};
            Leg(s, f, false, true);
        }
    }
    if (pose == 3)
    {
        s.offset = {-216, 0, 0};
        s.E(Mud, {42, 0, 921}, {144, 218, 101}, 15, 7);
        s.Hull(Rubber, {0, 0, 985}, {328, 404, 76}, 29, 23);
        s.Hull(Fatigue, {-34, 0, 1085}, {297, 382, 224}, 61, 39);
        s.E(Pocket, {-100, 0, 1218}, {171, 218, 191}, 15, 8);
        s.B(Seam, {174, 0, 989}, {27, 113, 74});
        s.B(Metal, {189, 0, 986}, {11, 78, 42});
        for (int j = 0; j < 3; j++)
        {
            double y = j * 71. - 71;
            s.Hull(Pocket, {121, y, 1147}, {74, 64, 126}, 8);
            s.Hull(Mud, {140, y, 1163}, {53, 65, 112}, 9);
            s.B(Rubber, {136, y, 1219}, {44, 48, 8});
            s.B(Clay, {141, y, 1225}, {61, 15, 7});
            s.B(Seam, {114, y, 1227}, {14, 24, 7});
            s.B(Metal, {137, y, 1229}, {11, 11, 3});
        }
        for (double f : {-1., 1.})
        {
            s.Hull(Mud, {148, 147 * f, 1034}, {72, 110, 161}, 17, 8);
            s.Hull(Web, {168, 147 * f, 1093}, {68, 114, 52}, 13, 5);
            s.B(Hide, {198, 147 * f, 1077}, {18, 25, 74});
            s.B(Pocket, {172, 147 * f, 1117}, {79, 32, 12});
            s.Bar(Seam, {152, 147 * f, 1106}, {-36, 183 * f, 1343}, 57, 21);
            s.Bar(Clay, {162, 147 * f, 1114}, {-28, 183 * f, 1352}, 44, 13);
            s.Bar(Black, {128, 147 * f, 1166}, {75, 159 * f, 1228}, 61, 23);
            s.Bar(Ash, {138, 147 * f, 1178}, {85, 159 * f, 1240}, 50, 16);
            s.Bar(Lacquer, {141, 147 * f, 1180}, {91, 159 * f, 1238}, 39, 13);
            s.Bar(Mud, {144, 147 * f, 1184}, {102, 159 * f, 1232}, 27, 14);
            s.Bar(Clay, {86, 155 * f, 1246}, {-10, 183 * f, 1366}, 41, 15);
            s.Bar(Hide, {94, 155 * f, 1254}, {-2, 183 * f, 1374}, 8, 4);
        }
    }
}
} // namespace Kit
