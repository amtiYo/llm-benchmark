#include "Forge.h"

// A small library of deterministic Mediterranean plants. Instances vary in
// orientation and stature. Each mesh is built once, then shared by its stand.
namespace Grove
{
using V = FVector;
using C = FColor;
static const V Up(0, 0, 1);
static constexpr double Gold = 2.39996323;
static V Dir(double angle)
{
    return V(cos(angle), sin(angle), 0);
}
static V Unit(const V& p)
{
    return p.GetSafeNormal(1.e-16);
}
static C Mul(C c, double k)
{
    auto s = [k](uint8 ch) { return uint8(FMath::Clamp(int(ch * k + .5), 0, 255)); };
    return C(s(c.R), s(c.G), s(c.B), c.A);
}

// The bark tapers in irregular vertical flutes. Neighbouring strips share
// vertices and normals; radial ripples carry from one ring to the next.
struct Wood
{
    FGeo& geo;
    int sides;
    C tint;
    V prevDir;
    int prev = -1;
    double phase;
    Wood(FGeo& g, int count, C color, double seed = 0)
        : geo(g), sides(count), tint(color), prevDir(1, 0, 0), phase(seed)
    {
    }
    void Ring(V p, V axis, double radius, double shade, double offset = 0)
    {
        int begin = geo.P.Num();
        axis = Unit(axis);
        V along = Unit(prevDir - axis * (prevDir | axis));
        if (along.IsNearlyZero())
            along = Unit(axis ^ Up);
        V across = axis ^ along;
        prevDir = along;
        for (int j = 0; j < sides; j++)
        {
            double a = 2 * PI * j / sides + offset;
            double ripple = .65 * sin(17.022 * j + phase) + .35 * cos(9.14 * j + p.Z * .74);
            V n = along * cos(a) + across * sin(a);
            V v = p + n * radius * (1 + ripple * .139);
            C bark = Mul(tint, shade * (1. + .242 * ripple + .074 * cos(1.7 * p.Z + j)));
            geo.V(v, n, bark, FVector2D(a * radius, p.Z));
        }
        if (prev >= 0)
        {
            for (int j = 0; j < sides; j++)
            {
                int next = (j + 1) % sides;
                geo.Face(prev + j, prev + next, begin + next);
                geo.Face(prev + j, begin + next, begin + j);
            }
        }
        prev = begin;
    }
};

// Atlas layout matches Art/branches.py. Keeping every U coordinate at a
// multiple of 1/8 also preserves the atlas placement with half-precision UVs.
enum class Leaf
{
    Needle,
    Scale,
    Frond,
    Grass,
    Flower,
    Olive
};
struct Rect
{
    double x, y, w, h;
};
static const Rect Atlas[] = {{0, 0, .5, .5},      {.5, 0, .5, .5},      {0, .5, .25, .5},
                             {.25, .5, .25, .25}, {.25, .75, .25, .25}, {.5, .5, .5, .5}};

// A branch card follows a curved midrib, with an optional fold along that
// rib. Normals are biased towards the lit surface of the crown so that the
// foliage reads as a volume in both direct sun and the understory.
static void Spray(FGeo& g, Leaf leaf, V root, V tip, V bend, V cross, double width, C tint, int segments = 2,
                  bool folded = false, double twist = .16)
{
    const Rect& a = Atlas[int(leaf)];
    V axis = Unit(tip - root);
    V side = Unit(cross - axis * (cross | axis));
    if (side.IsNearlyZero())
        side = Unit(axis ^ V(.121, .662, .071));
    V normal = Unit(side ^ axis);
    V radial = Unit(V(root.X + tip.X, root.Y + tip.Y, 0));
    V sky = Unit(Up + radial * .488);
    if ((normal | sky) < 0)
    {
        normal = -normal;
        side = -side;
    }
    int cols = folded ? 3 : 2;
    bool meadow = leaf == Leaf::Grass || leaf == Leaf::Flower;
    for (int k = 0; k <= segments; k++)
    {
        double f = double(k) / segments;
        double arc = 4 * f * (1. - f);
        V mid = root + (tip - root) * f + bend * arc;
        V flank = Unit(side + normal * (twist * (f - .5)));
        V smooth = Unit(normal * .64 + sky * .83 + (mid - root) * .064);
        double extent = width * (.887 + .113 * arc);
        for (int j = 0; j < cols; j++)
        {
            double u = double(j) / (cols - 1), s = u - .5;
            V p = mid + flank * (s * extent);
            if (folded)
                p -= normal * (FMath::Abs(s) * extent * .269);
            C color = Mul(tint, meadow ? .669 + .331 * f : .797 + .203 * f);
            V n = Unit(smooth + flank * (s * .645));
            int id = g.V(p, n, color, FVector2D(-100. + a.x + u * a.w, a.y + a.h * (1. - f)));
            if (j && k)
            {
                g.Face(id - cols - 1, id - cols, id);
                g.Face(id - cols - 1, id, id - 1);
            }
        }
    }
}

static void Roots(FGeo& g, FRandomStream& stream, C bark)
{
    for (int i = 0; i < 5; i++)
    {
        V dir = Dir(i * 1.25663 + stream.FRandRange(-.3, .3));
        V toe = dir * stream.FRandRange(.591, .948) + Up * .07;
        Wood root(g, 5, bark, i);
        root.Ring(V(0, 0, .524), dir - Up * .74, .191, .847);
        root.Ring(toe * .47 + Up * .218, dir - Up * .48, .139, .731);
        root.Ring(toe, dir - Up * .67, .049, .671);
    }
}

static void Pine(FGeo& g)
{
    FRandomStream r(6275);
    C bark(101, 79, 63);
    Roots(g, r, bark);
    Wood trunk(g, 10, bark);
    V knots[] = {{0, 0, -.52},        {.015, 0, .268},      {-.053, .023, .82},
                 {.041, -.015, 2.52}, {.079, -.027, 3.994}, {.348, .056, 5.25},
                 {.227, .169, 6.703}, {.514, .278, 7.89},   {.412, .587, 8.52}};
    double widths[] = {.446, .354, .229, .191, .168, .132, .096, .058, .021};
    for (int i = 0; i < 9; i++)
    {
        V tangent = knots[FMath::Min(i + 1, 8)] - knots[FMath::Max(0, i - 1)];
        trunk.Ring(knots[i], tangent, widths[i], i < 2 ? .704 : 1. + .141 * sin(i * 1.309), .063 * i);
    }
    // Snapped branches below the crown, with brighter exposed sapwood.
    for (int i = 0; i < 5; i++)
    {
        V radial = Dir(i * Gold + .32);
        V a = Up * (2.45 + i * .346) + V(.066, 0, 0);
        V b = a + radial * r.FRandRange(.238, .59) + Up * r.FRandRange(-.121, .295);
        g.Tube(a, b, .068, Mul(bark, .785), 5, .022);
    }
    for (int i = 0; i < 17; i++)
    {
        // Irregular limbs rise, flatten, then turn up at their tips.
        double theta = Gold * i + .7 + r.FRandRange(-.26, .26);
        V d = Dir(theta), s = d ^ Up;
        double q = i / 16.;
        int node = 4 + i / 5;
        V joint = knots[node] + (knots[node + 1] - knots[node]) * (i % 5 * .2);
        double length = (3.07 + .64 * sin(q * PI) - 1.973 * q * q) * r.FRandRange(.68, 1.08);
        V bend = joint + d * (length * .346) + Up * r.FRandRange(.101, .809);
        V elbow = joint + d * length * .783 + Up * r.FRandRange(.4, 1.239) + s * r.FRandRange(-.42, .42);
        V end = elbow + d * (length * .214) + Up * r.FRandRange(.283, .877);
        double radius = (1.03 - q * .41) * r.FRandRange(.068, .121);
        Wood limb(g, 4, Mul(bark, .951), i * .339);
        limb.Ring(joint, bend - joint, radius, .728);
        limb.Ring(bend, elbow - joint, radius * .739, .899);
        limb.Ring(elbow, end - bend, radius * .348, 1.031);
        limb.Ring(end, end - elbow, .014, 1.155);
        for (int j = 0; j < 3; j++)
        {
            V root = j == 0 ? bend : j == 1 ? (bend + elbow) * .5 : elbow;
            V lateral = j == 2 ? d : Unit(d * .46 + s * (j == 0 ? 1. : -1.));
            V across = lateral ^ Up;
            V tip = j == 2 ? end : root + lateral * length * .286 + Up * r.FRandRange(.401, .807);
            if (j != 2)
            {
                Wood spur(g, 3, bark, j);
                spur.Ring(root, tip - root, .036, .828);
                spur.Ring(tip, tip - root, .007, .971);
            }
            double size = r.FRandRange(.96, 1.64);
            C tint = Mul(C(239, 249, 239), r.FRandRange(.801, 1.084) * (.871 + .147 * q));
            Spray(g, Leaf::Needle, (root + tip) * .5, tip + (lateral * .89 + Up * .372) * size,
                  Up * r.FRandRange(-.232, .244), across + Up * r.FRandRange(-.81, .81), size * 1.489, tint, 2,
                  j == 2);
            Spray(g, Leaf::Needle, tip - Up * .121, tip + (lateral * .47 + Up * .886) * size, lateral * .186,
                  lateral + across * r.FRandRange(-.913, .88), size * 1.29, tint, 2, false);
            if (j == 2)
            {
                Spray(g, Leaf::Needle, tip - d * .572, tip + d * size * .484 - Up * .402, d * .09, s + Up * .46,
                      size * 1.495, Mul(tint, .904), 2);
            }
        }
    }
    for (int j = 0; j < 7; j++)
    {
        V d = Dir(j * Gold);
        Spray(g, Leaf::Needle, knots[7], knots[8] + d * 1.05 + Up * r.FRandRange(.634, 1.336), Up * .37, d ^ Up,
              2.112, C(245, 248, 237), 2, true);
    }
}

static void Cypress(FGeo& g)
{
    FRandomStream r(94677);
    C bark(94, 77, 57);
    Roots(g, r, bark);
    Wood trunk(g, 9, bark);
    trunk.Ring(V(0, 0, -.53), Up, .318, .709);
    trunk.Ring(V(0, 0, .236), Up, .239, .814);
    trunk.Ring(V(.053, 0, 1.012), Up, .174, 1.);
    trunk.Ring(V(-.033, .047, 3.227), Up, .142, .917);
    trunk.Ring(V(.063, -.042, 6.467), Up, .097, .871);
    trunk.Ring(V(.186, -.085, 9.332), Up, .032, .791);
    for (int i = 0; i < 54; i++)
    {
        double f = i / 53.;
        double angle = i * Gold + r.FRandRange(-.31, .31);
        V d = Dir(angle), s = d ^ Up;
        double radius = (.178 + .714 * (1. - pow(f, 1.59)) + .152 * sin(PI * f)) * r.FRandRange(.744, 1.195);
        double base = 1.386 + 7.86 * f + r.FRandRange(-.269, .269);
        double height = r.FRandRange(1.113, 1.922);
        V anchor = V(.158 * f, -.077 * f, base);
        V elbow = anchor + d * (radius * .702) + Up * height * .281;
        V end = anchor + d * radius + Up * height;
        if (i % 2 == 0)
            g.Tube(anchor, elbow, .039, Mul(bark, .862), 4, .008);
        C tint = Mul(C(212, 226, 218), (.817 + .219 * f) * r.FRandRange(.857, 1.122));
        double w = (.62 + .799 * radius);
        Spray(g, Leaf::Scale, anchor, end, d * .216, s + Up * .234, w * 1.24, tint, 3, true, r.FRandRange(-.9, .9));
        Spray(g, Leaf::Scale, elbow, end + Up * .098 + s * .126, d * .072, d + s * .683, w * .956, Mul(tint, .918),
              2);
    }
    for (int i = 0; i < 4; i++)
    {
        V d = Dir(i * 1.527);
        Spray(g, Leaf::Scale, V(.166, -.08, 8.777), V(.223, -.103, 10.891) + d * .069, d * .23, d ^ Up, .754,
              C(204, 231, 211), 2, true);
    }
}

static void Palm(FGeo& g)
{
    FRandomStream r(739501);
    C bark(119, 96, 72);
    // Inclination gradually increases above eye level before the crown
    // curves back towards vertical. Annular scars remain from lost fronds.
    auto center = [](double t) { return V(.918 * t * t * t, .265 * sin(t * 4.716) * t * t, 7.856 * t); };
    Wood trunk(g, 8, bark);
    trunk.Ring(V(0, 0, -.609), Up, .398, .635);
    for (int k = 0; k <= 33; k++)
    {
        double f = k / 33.;
        V dir = center(f + .01) - center(f - .01);
        double rad = .177 + .133 * exp(-f * 13.) + .052 * f * f + .012 * sin(14 * f);
        trunk.Ring(center(f), dir, rad, k % 2 ? 1.151 : .743, f * .489);
        if (k % 2 == 1)
            trunk.Ring(center(f + .008), dir, rad * .923, .869, f * .492);
    }
    V top = center(1.);
    for (int i = 0; i < 20; i++)
    {
        V d = Dir(i * Gold);
        V p = top - Up * (.938 - .046 * i) + d * .18;
        V lean = d * .129 + Up * .307;
        V side = (d ^ Up) * .104;
        C c = Mul(C(105, 84, 54), r.FRandRange(.72, 1.208));
        g.Tri(p - side, p + side, p + lean, c);
        g.Tri(p + side, p + lean - Up * .167 + d * .057, p + lean, Mul(c, .742));
        g.Tri(p + lean - Up * .167 + d * .057, p - side, p + lean, Mul(c, .89));
    }
    for (int k = 0; k < 23; k++)
    {
        double f = k / 22.;
        double angle = k * Gold + r.FRandRange(-.137, .234);
        V d = Dir(angle), side = d ^ Up;
        V start = top + d * .136 + Up * (f - .786) * .715;
        double length = (1.36 + 1.846 * sin(PI * f)) * r.FRandRange(.829, 1.13);
        V tip = start + d * length + Up * (-2.454 + 5.25 * f + r.FRandRange(-.57, .486));
        V bend = (Up * 1.32 + d * .592) * (.578 + .594 * sin(PI * f)) + side * r.FRandRange(-.23, .23);
        C tint = k < 4 ? C(237, 177, 106) : Mul(C(242, 243, 210), r.FRandRange(.803, 1.091));
        Spray(g, Leaf::Frond, start, tip, bend, side, r.FRandRange(.917, 1.392), tint, 5, true,
              r.FRandRange(-1.28, 1.219));
        V elbow = start + (tip - start) * .211 + bend * .666;
        Wood stalk(g, 3, k < 4 ? bark : C(118, 121, 58), k);
        stalk.Ring(start, elbow - start, .059, .83);
        stalk.Ring(elbow, elbow - start, .022, 1.);
    }
}

static void Scrub(FGeo& g)
{
    FRandomStream r(7118);
    for (int i = 0; i < 12; i++)
    {
        V d = Dir(i * Gold), side = d ^ Up;
        double h = r.FRandRange(.495, 1.259);
        V a = d * .137 - Up * .088;
        V midway = a + d * r.FRandRange(.074, .455) + Up * (h * .421);
        V tip = midway + d * r.FRandRange(.279, .638) + Up * (h * .672);
        if (i < 7)
            g.Tube(a, midway, .029, C(99, 78, 56), 4, .013);
        C tint = Mul(C(228, 238, 211), r.FRandRange(.791, 1.081));
        Spray(g, Leaf::Olive, a, tip, d * .089, side + Up * .351, r.FRandRange(.772, 1.229), tint, 2, true);
        Spray(g, Leaf::Olive, midway, tip + side * .248 - Up * .273, d * .139, d + Up * .59, .933, tint, 2);
    }
}

static void Meadow(FGeo& g)
{
    FRandomStream r(163529);
    for (int i = 0; i < 10; i++)
    {
        V d = Dir(i * Gold), s = d ^ Up;
        V p = d * (.084 * i) - Up * .046;
        double h = r.FRandRange(.284, .489);
        C tint = Mul(C(249, 231, 175), r.FRandRange(.859, 1.084));
        bool flower = i == 3;
        Spray(g, flower ? Leaf::Flower : Leaf::Grass, p, p + d * .089 + Up * h, d * .034, s, h * 1.594,
              flower ? C(236, 245, 219) : tint, 2, false);
        if (i % 2 == 0)
            Spray(g, Leaf::Grass, p, p + s * .117 + Up * (h * .883), s * .041, d, h * 1.371, tint, 2);
    }
    for (int i = 0; i < 17; i++)
    {
        V d = Dir(i * Gold + .23), s = d ^ Up;
        V p = d * r.FRandRange(.114, .711) - Up * .028;
        g.Tri(p - s * .005, p + s * .005, p + Up * r.FRandRange(.177, .324) + d * .086,
              Mul(C(122, 126, 69), r.FRandRange(.791, 1.26)));
    }
}

// Inclined bedding planes and irregularly bevelled corners. Each face has
// its own rock projection to keep the grains readable along the cliff edge.
static void Outcrop(FGeo& g, FRandomStream& r, V center, V size, double yaw, C base, int sides)
{
    V u = Dir(yaw), v = Up ^ u;
    double tilt = r.FRandRange(-.217, .166), roll = r.FRandRange(-.126, .196);
    V drift = u * r.FRandRange(-.225, .246) * size.X + v * r.FRandRange(-.164, .148) * size.Y;
    V pos[4][12];
    V radial[12];
    double depth[] = {-.688, .146, .748, 1.};
    double width[] = {.79, 1., .884, .573};
    double shade[] = {.481, .713, .922, 1.042};
    double stain[12];
    for (int j = 0; j < sides; j++)
    {
        double a = 2 * PI * (j + r.FRandRange(-.158, .187)) / sides;
        auto bevel = [](double t) { return t < 0 ? -pow(-t, .659) : pow(t, .659); };
        double x = bevel(cos(a)), y = bevel(sin(a));
        radial[j] = Unit(u * (x / size.X) + v * (y / size.Y));
        V rib = (u * (x * size.X) + v * (y * size.Y)) * r.FRandRange(.851, 1.057);
        stain[j] = r.FRandRange(.851, 1.123);
        for (int k = 0; k < 4; k++)
        {
            double h = depth[k] + tilt * x + roll * y + r.FRandRange(-.099, .088);
            pos[k][j] = center + rib * width[k] * r.FRandRange(.831, 1.107) + drift * depth[k] + Up * (size.Z * h);
        }
    }
    V apex = center + drift + Up * (size.Z * 1.013);
    for (int j = 0; j < sides; j++)
    {
        int next = (j + 1) % sides;
        for (int k = 0; k < 3; k++)
        {
            V a = pos[k][j], b = pos[k][next], c = pos[k + 1][next], d = pos[k + 1][j];
            V face = Unit((b - a) ^ (d - a));
            V across = Unit(b - a), along = face ^ across;
            auto emit = [&](V p, int side, int row)
            {
                V soft = Unit(radial[side] + Up * (depth[row] * depth[row] * .914));
                V n = Unit(face * .68 + soft * .479);
                double luma = shade[row] * stain[side];
                return g.V(p, n, Mul(base, luma), FVector2D(p | across, p | along) * 1.614);
            };
            int start = emit(a, j, k);
            emit(b, next, k);
            emit(c, next, k + 1);
            emit(d, j, k + 1);
            g.Face(start, start + 1, start + 2);
            g.Face(start, start + 2, start + 3);
        }
        g.Tri(pos[3][j], pos[3][next], apex, Mul(base, 1.044));
    }
}

static void Limestone(FGeo& g, bool large)
{
    FRandomStream r(large ? 62719 : 4261);
    C rock = large ? C(143, 140, 126) : C(165, 153, 131);
    if (large)
    {
        Outcrop(g, r, V(-.223, -.164, -.118), V(1.918, 1.581, 2.214), .01, rock, 11);
        Outcrop(g, r, V(-.692, -.462, .726), V(1.202, .941, 1.502), -.237, Mul(rock, .839), 9);
        Outcrop(g, r, V(.846, .483, -.251), V(1.283, 1.122, 1.876), .103, Mul(rock, 1.097), 9);
        Outcrop(g, r, V(-.547, 1.121, -.247), V(1.423, .882, 1.286), .21, Mul(rock, .943), 8);
        Outcrop(g, r, V(.831, -1.122, -.204), V(1.116, .591, .905), .036, Mul(rock, 1.047), 7);
    }
    for (int i = 0; i < (large ? 9 : 5); i++)
    {
        double a = Gold * i;
        double offset = large ? r.FRandRange(1.391, 2.171) : r.FRandRange(.157, .892);
        double width = large ? r.FRandRange(.224, .611) : r.FRandRange(.089, .386);
        V size(width * 1.224, width * r.FRandRange(.588, .923), width * r.FRandRange(.516, 1.341));
        Outcrop(g, r, Dir(a) * offset - Up * (width * .097), size, a + 1.461, Mul(rock, r.FRandRange(.71, 1.154)), 6);
    }
}
void Plant(FGeo& g, int type)
{
    switch (type)
    {
    case 0:
        Pine(g);
        break;
    case 1:
        Cypress(g);
        break;
    case 2:
        Palm(g);
        break;
    case 3:
        Scrub(g);
        break;
    case 4:
        Meadow(g);
        break;
    default:
        Limestone(g, type == 6);
        break;
    }
}
} // namespace Grove
