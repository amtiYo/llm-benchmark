#include "Forge.h"

// All dimensions in metres. In each facade's local space X reads left to
// right from the street, Y increases towards the street and Z is up.
namespace Sites
{
using V = FVector;
using C = FColor;

static C Tone(C c, double k)
{
    auto f = [k](uint8 v) { return uint8(FMath::Clamp(int(v * k + .5), 0, 255)); };
    return C(f(c.R), f(c.G), f(c.B), c.A);
}

static const C Crete(151, 148, 139), Plinth(105, 102, 93), Grout(86, 83, 74), Dust(167, 152, 127),
    Steel(68, 77, 79, 172), Zinc(133, 143, 141, 161), Iron(44, 50, 53, 191), Pitch(26, 31, 32), Rubber(36, 38, 35),
    Rust(133, 74, 45), Amber(228, 148, 38), Ivory(221, 217, 198), Safety(176, 63, 38), Heat(231, 188, 119, 0),
    RedLight(242, 48, 20, 0), Marine(64, 101, 107), Tile(154, 75, 47), Wood(101, 74, 54), Bleach(192, 182, 154);

// Thin paint uses two triangles per stroke, leaving the edge profile for
// physical panels. The off-axis version makes the round assets use the
// same signage as the rectilinear ones.
struct Face
{
    FGeo& mesh;
    V origin;
    double yaw;
    V u, n;
    Face(FGeo& m, V o, double angle) : mesh(m), origin(o), yaw(angle)
    {
        u = FRotator(0, yaw, 0).Vector();
        n = V(-u.Y, u.X, 0);
    }
    V P(double x, double y, double z) const { return origin + x * u + y * n + V(0, 0, z); }
    void Box(double x, double y, double z, double w, double d, double h, C c, double roll = 0) const
    {
        mesh.Box(P(x, y, z), V(w, d, h), c, FRotator(0, yaw, roll));
    }
    void Rod(V a, V b, double r, C c, int sides = 7, double end = -1) const
    {
        mesh.Tube(P(a.X, a.Y, a.Z), P(b.X, b.Y, b.Z), r, c, sides, end);
    }
    void Bar(V a, V b, double w, double d, C c) const { mesh.Beam(P(a.X, a.Y, a.Z), P(b.X, b.Y, b.Z), w, d, c); }
    void Paint(double x, double y, double z, double w, double h, C c, double skew = 0) const
    {
        double l = x - .5 * w, r = x + .5 * w, a = z - .5 * h, b = z + .5 * h;
        mesh.Quad(P(l - skew, y, a), P(l + skew, y, b), P(r + skew, y, b), P(r - skew, y, a), c);
    }
    // A compact cut-vinyl typeface for identification numbers.
    void Digit(int digit, double x, double y, double z, double h, C c) const
    {
        static constexpr int masks[] = {0x3f, 0x06, 0x5b, 0x4f, 0x66, 0x6d, 0x7d, 0x07, 0x7f, 0x6f};
        int m = masks[digit % 10];
        double w = .48 * h, t = .121 * h;
        if (m & 1)
            Paint(x, y, z + .44 * h, w, t, c);
        if (m & 2)
            Paint(x + w / 2, y, z + .225 * h, t, .42 * h, c);
        if (m & 4)
            Paint(x + w / 2, y, z - .225 * h, t, .42 * h, c);
        if (m & 8)
            Paint(x, y, z - .44 * h, w, t, c);
        if (m & 16)
            Paint(x - w / 2, y, z - .225 * h, t, .42 * h, c);
        if (m & 32)
            Paint(x - w / 2, y, z + .225 * h, t, .42 * h, c);
        if (m & 64)
            Paint(x, y, z, w, t, c);
    }
    void Number(int num, double x, double y, double z, double h, C c) const
    {
        Digit((num / 10) % 10, x - .39 * h, y, z, h, c);
        Digit(num % 10, x + .39 * h, y, z, h, c);
    }
    void Hazard(double x, double y, double z, double width, double h, int ticks) const
    {
        Paint(x, y, z, width, h, Amber);
        double step = width / ticks;
        for (int i = 0; i < ticks; i++)
            Paint(x - width * .5 + step * (.5 + i), y + .004, z, step * .47, h, Pitch, .225 * step);
    }
    // Water marks are feathered with a second, more subtle layer.
    void Runoff(double x, double y, double top, double len, double w, C base) const
    {
        mesh.Quad(P(x - .18 * w, y, top - len), P(x - .6 * w, y, top), P(x + .5 * w, y, top),
                  P(x + .13 * w, y, top - .86 * len), Tone(base, .91));
        mesh.Tri(P(x - .19 * w, y + .003, top - .72 * len), P(x - .27 * w, y + .003, top),
                 P(x + .21 * w, y + .003, top), Tone(base, .83));
    }
    void Vent(double x, double y, double z, double w, double h, int count) const
    {
        Box(x, y + .031, z, w, .077, h, Steel);
        Paint(x, y + .072, z, w - .08, h - .08, Pitch);
        for (int i = 0; i < count; i++)
        {
            double a = z + h * .5 - .045 - i * (h - .09) / count;
            mesh.Quad(P(x - .5 * w + .04, y + .118, a - .056), P(x - .5 * w + .04, y + .08, a),
                      P(x + .5 * w - .04, y + .08, a), P(x + .5 * w - .04, y + .118, a - .056), Zinc);
        }
    }
};

static Face Edge(FGeo& m, int part, double a, double b)
{
    switch (part)
    {
    case 1:
        return Face(m, V(-a, 0, 0), 90);
    case 2:
        return Face(m, V(a, 0, 0), -90);
    case 3:
        return Face(m, V(0, -b, 0), 180);
    default:
        return Face(m, V(0, b, 0), 0);
    }
}

struct Palette
{
    C field, trim, accent;
};

static Palette Scheme(int kind, int variant)
{
    static const Palette options[4][3] = {{{C(204, 189, 159), C(171, 152, 123), C(62, 95, 88)},
                                           {C(185, 138, 101), C(197, 177, 142), C(66, 86, 98)},
                                           {C(212, 202, 177), C(180, 164, 128), C(110, 64, 51)}},
                                          {{C(143, 141, 131), C(93, 96, 81), C(144, 110, 56)},
                                           {C(138, 138, 126), C(85, 92, 75), C(90, 107, 84)},
                                           {C(141, 140, 135), C(92, 102, 105), C(75, 93, 105)}},
                                          {{C(105, 123, 128, 203), C(66, 79, 86, 192), C(172, 75, 45)},
                                           {C(156, 155, 140, 204), C(94, 94, 83, 188), C(69, 96, 106)},
                                           {C(139, 81, 62, 205), C(80, 66, 59, 188), C(215, 166, 75)}},
                                          {{C(184, 184, 171), C(86, 93, 95), C(36, 113, 120)},
                                           {C(183, 180, 167), C(99, 90, 81), C(173, 70, 37)},
                                           {C(193, 189, 175), C(88, 93, 89), C(124, 133, 81)}}};
    return options[kind][variant % 3];
}

static void Foundation(FGeo& g, int kind, Palette p)
{
    g.Box(V(0, 0, -.655), V(9.92, 7.92, 1.19), Plinth);
    g.Box(V(0, 0, -.017), V(10.24, 8.24, .094), kind == 0 ? Bleach : Crete);
    auto floorPaint = [&](double x, double y, double w, double d, C c)
    {
        g.Quad(V(x - w * .5, y - d * .5, .034), V(x + w * .5, y - d * .5, .034), V(x + w * .5, y + d * .5, .034),
               V(x - w * .5, y + d * .5, .034), c);
    };
    if (kind == 0)
    {
        for (int i = 0; i < 15; i++)
            floorPaint(0, (i - 7) * .5, 9.5, .008, Tone(Bleach, .75));
        for (int i = 0; i < 19; i++)
            floorPaint((i - 9) * .5, 0, .008, 7.46, Tone(Bleach, .75));
        for (int idx : {-1, 1})
        {
            floorPaint(0, idx * 3.23, 9.5, .12, p.accent);
            for (int i = 0; i < 9; i++)
                floorPaint(i - 4, idx * 3.37, .19, .085, Tone(p.accent, 1.25));
        }
    }
    else
    {
        for (int i = -2; i <= 2; i++)
            floorPaint(i * 2, 0, .012, 7.5, Grout);
        for (int i = -1; i <= 1; i++)
            floorPaint(0, i * 2, 9.6, .012, Grout);
        for (int idx : {-1, 1})
        {
            floorPaint(0, idx * 1.12, 9.75, .066, kind == 3 ? p.accent : Amber);
            for (int i = 0; i < 6; i++)
                floorPaint((i - 2.5) * 1.5, idx * 1.24, .68, .032, Ivory);
            floorPaint(0, idx * 3.51, 9.55, .31, Plinth);
            floorPaint(0, idx * 3.65, 9.55, .13, Grout);
        }
    }
    // Water-stained concrete below the floor where the terrain falls away.
    for (int part = 1; part <= 4; part++)
    {
        Face wall = Edge(g, part, 4.96, 3.96);
        double w = part < 3 ? 7.92 : 9.92;
        wall.Paint(0, .002, -.13, w, .132, Grout);
        for (int k = 0; k < 4; k++)
            wall.Runoff(w * (k * .25 - .44), .007, -.17, .23 + .13 * k, .19, Grout);
    }
}

static void Windows(const Face& wall, int kind, Palette p)
{
    for (int side : {-1, 1})
    {
        double x = 2.5 * side;
        // Chamfered-out sill and inset through-frame; centre remains open.
        C c = kind == 0 ? p.accent : Iron;
        wall.Box(x, -.073, 1.027, 2.64, .456, .092, kind == 0 ? Bleach : p.trim);
        wall.Box(x, -.107, 2.45, 2.56, .36, .108, p.trim);
        for (int s : {-1, 1})
        {
            wall.Box(x + s * 1.201, -.129, 1.735, .086, .291, 1.35, c);
            wall.Box(x + s * 1.243, .025, 1.735, .056, .046, 1.35, p.trim);
            wall.Runoff(x + s * 1.18, .007, .971, .29 + (s + 1) * .13, .14, p.field);
        }
        wall.Box(x, -.13, 2.387, 2.4, .175, .064, c);
        wall.Box(x, -.166, 1.104, 2.4, .11, .061, c);
        if (kind == 0)
        {
            for (int s : {-1, 1})
            {
                double leaf = x + s * 1.725;
                wall.Box(leaf, .05, 1.743, .87, .086, 1.419, Tone(p.accent, .7));
                for (int l : {-1, 1})
                    wall.Box(leaf + l * .403, .107, 1.743, .066, .049, 1.419, p.accent);
                for (int j = 0; j < 12; j++)
                {
                    double z = 1.069 + j * .114;
                    wall.mesh.Quad(wall.P(leaf - .37, .15, z), wall.P(leaf - .37, .089, z + .091),
                                   wall.P(leaf + .37, .089, z + .091), wall.P(leaf + .37, .15, z),
                                   Tone(p.accent, 1.08));
                }
                for (int t : {-1, 1})
                    wall.Paint(leaf - s * .28, .154, 1.739 + t * .49, .35, .052, Iron);
            }
            wall.Box(x, .04, 2.556, 2.79, .295, .12, Bleach);
        }
        if (kind == 1)
        {
            wall.Box(x, .119, 2.581, 2.96, .575, .182, p.trim);
            wall.Box(x, .186, 1.011, 2.87, .386, .134, Plinth);
            for (int s : {-1, 1})
                wall.Bar(V(x + s * 1.32, .031, 2.136), V(x + s * 1.32, .347, 2.495), .073, .089, Steel);
        }
        if (kind == 2)
        {
            wall.Box(x, .099, 2.564, 2.65, .504, .06, Zinc, 16);
            wall.Box(x, .315, 2.489, 2.69, .062, .073, p.accent);
        }
        if (kind == 3)
        {
            wall.Box(x, .188, 2.554, 2.98, .65, .089, p.accent);
            for (int s : {-1, 1})
                wall.Rod(V(x + s * 1.10, .01, 2.928), V(x + s * 1.10, .465, 2.56), .019, Steel, 5);
        }
    }
    if (kind == 0 || kind == 3)
    {
        // Exterior heat pump with fan hub and copper service line.
        wall.Box(0, .159, .776, 1.019, .348, .636, Tone(Ivory, .81));
        wall.Rod(V(-.132, .33, .766), V(-.132, .358, .766), .256, Iron, 15);
        wall.Rod(V(-.132, .356, .766), V(-.132, .366, .766), .086, Zinc, 8);
        for (int k = -3; k <= 3; k++)
        {
            double z = k * .065;
            wall.Paint(-.132, .371, .766 + z, 2 * FMath::Sqrt(.061 - z * z), .014, Zinc);
        }
        wall.Paint(.339, .338, .932, .177, .058, p.accent);
        wall.Rod(V(.521, .208, .745), V(.585, .128, .709), .025, Rust);
        wall.Rod(V(.585, .128, .709), V(.585, .025, .089), .025, Iron);
    }
    else
        wall.Vent(0, .057, 1.874, 1.16, .842, 9);
}

static void Entrance(const Face& wall, int kind, int serial, Palette p)
{
    C jamb = kind == 0 ? p.trim : kind == 3 ? p.accent : Steel;
    for (int s : {-1, 1})
    {
        wall.Box(s * 1.168, -.086, 1.296, .166, .423, 2.553, jamb);
        wall.Box(s * 1.115, -.186, 1.279, .071, .149, 2.517, kind == 0 ? Wood : Iron);
        if (kind == 1 || kind == 2)
        {
            wall.Box(s * 1.34, .101, .506, .139, .203, .971, Amber);
            for (int i = 0; i < 3; i++)
                wall.Paint(s * 1.34, .205, .317 + .23 * i, .134, .109, Iron);
        }
    }
    wall.Box(0, -.071, 2.563, 2.54, .431, .167, jamb);
    if (kind == 0)
    {
        wall.Box(0, .153, 2.705, 2.859, .762, .084, Wood, 12);
        wall.Box(0, .238, 2.76, 3.012, .799, .062, Tile, 12);
        for (int s : {-1, 1})
        {
            wall.Bar(V(s * 1.158, .085, 2.19), V(s * 1.158, .55, 2.615), .084, .092, Wood);
            wall.Box(s * 1.146, .092, .183, .334, .263, .308, Bleach);
        }
        wall.Box(-1.64, .017, 1.885, .499, .06, .346, p.accent);
        wall.Number(serial, -1.64, .052, 1.89, .237, Ivory);
        wall.Box(1.562, .083, 1.398, .48, .19, .346, Tone(p.accent, .78));
        wall.Box(1.562, .118, 1.577, .532, .209, .042, p.accent, 11);
        wall.Paint(1.562, .182, 1.474, .395, .035, Pitch);
        wall.Paint(1.562, .182, 1.355, .204, .059, Ivory);
    }
    else
    {
        if (kind == 1)
        {
            wall.Box(0, .181, 2.787, 3.44, .819, .314, p.trim);
            wall.Hazard(0, .598, 2.792, 3.39, .162, 12);
        }
        else if (kind == 2)
        {
            wall.Rod(V(-1.335, .178, 2.801), V(1.335, .178, 2.801), .202, Zinc, 12);
            for (int s : {-1, 1})
                wall.Box(s * 1.279, .184, 2.795, .155, .435, .442, Steel);
            wall.Box(0, .229, 3.033, 2.89, .516, .073, p.accent, 6);
        }
        else
        {
            wall.Box(0, .714, 2.765, 3.629, 1.622, .179, p.trim);
            wall.Box(0, .762, 2.835, 3.698, 1.61, .12, p.accent);
            for (int s : {-1, 1})
                wall.Box(s * 1.534, .235, 2.482, .071, .613, .41, p.accent);
            wall.Box(0, 1.177, 2.671, 1.405, .074, .029, Heat);
        }
        wall.Box(2.312, .071, 1.969, 1.412, .067, 1.01, p.accent);
        wall.Number(serial, 2.312, .112, 2.042, .701, Ivory);
        wall.Paint(2.311, .111, 1.57, 1.176, .059, Ivory);
        wall.Vent(-2.342, .067, 2.087, 1.488, .701, 7);
        // Outside control cabinet with triangular warning placard.
        wall.Box(-1.675, .137, 1.271, .553, .271, .645, Zinc);
        wall.Paint(-1.678, .277, 1.287, .465, .52, Steel);
        wall.mesh.Tri(wall.P(-1.806, .282, 1.194), wall.P(-1.672, .282, 1.444), wall.P(-1.545, .282, 1.194), Amber);
        wall.Paint(-1.674, .286, 1.308, .028, .115, Iron);
        wall.Paint(-1.674, .286, 1.229, .029, .026, Iron);
        wall.Rod(V(-1.744, .103, .057), V(-1.744, .103, .982), .036, Iron, 6);
        wall.Rod(V(-1.847, .103, .057), V(-1.847, .103, .982), .029, Steel, 5);
    }
    // A chipped galvanised wall sconce and an indoor emergency light.
    wall.Box(0, .076, 3.233, .511, .256, .193, Iron);
    wall.Box(0, .13, 3.202, .417, .187, .072, Heat);
    wall.Box(0, -.361, 2.898, .674, .217, .207, Pitch);
    wall.Box(0, -.464, 2.9, .604, .019, .147, C(68, 182, 133, 0));
    for (int s : {-1, 1})
        wall.Bar(V(s * .109, -.479, 2.909), V(s * .046, -.479, 2.849), .022, .025, Ivory);
}

// Each fixture belongs to the panel that supports it. Their depths stay
// within the existing wall clearance, including the cabinet handles.
static void FitOut(const Face& facade, int part, int kind, int variant, Palette p)
{
    Face w(facade.mesh, facade.P(0, -.262, 0), facade.yaw + 180.);
    bool home = kind == 0;
    bool end = part < 3;
    int side = (part + variant) % 2 ? 1 : -1;
    double x = side * 2.235;
    FRandomStream r(843 * part + 53 * variant + kind);
    if (!end)
    {
        if (home)
        {
            // Low, wall-mounted radiator and the return pipe.
            w.Box(0, .071, .519, 1.674, .117, .623, Tone(Bleach, .687));
            for (int i = -7; i <= 7; i++)
                w.Box(i * .109, .136, .514, .078, .073, .622, Tone(Ivory, .932));
            w.Rod(V(-.863, .091, .282), V(-.863, .091, .052), .026, Wood, 6);
            w.Box(-.883, .092, .331, .164, .061, .092, Zinc);
        }
        else
        {
            // Strapped service risers, with a manifold rising to the roof.
            for (int k = 0; k < 2; k++)
            {
                double d = .751 + k * .167;
                C c = k == 0 ? p.accent : Steel;
                w.Rod(V(d, .104, .04), V(d, .104, 3.376), .061, c, 7);
                for (double h : {.339, 1.61, 2.911})
                    w.Box(d, .093, h, .147, .165, .068, Zinc);
            }
            w.Box(0, .031, 1.527, .836, .066, 1.102, Steel);
            w.Paint(0, .071, 1.521, .73, 1.035, Tone(Marine, .899));
            w.Box(0, .102, 1.814, .647, .063, .272, Pitch);
            w.Paint(-.168, .136, 1.825, .205, .135, C(78, 154, 137, 0));
            for (int i = 0; i < 5; i++)
                w.Paint(.009 + i * .056, .137, 1.775, .038, .061, i % 2 ? Amber : Safety);
            for (int j = 0; j < 3; j++)
            {
                w.Paint(0, .076, 1.539 - j * .134, .616, .089, Rubber);
                for (int i = -2; i <= 2; i++)
                    w.Box(i * .107, .095, 1.558 - j * .134, .069, .069, .049, i == 2 ? Safety : Zinc);
            }
            w.Paint(0, .084, 1.115, .452, .053, Bleach);
        }
        return;
    }
    // Shelving with stacked records, cartons and a few missing drawers.
    C rail = home ? Wood : kind == 3 ? p.accent : Steel;
    C board = home ? Tone(Wood, .651) : Pitch;
    double height = home ? 1.422 : 2.193;
    int levels = home ? 3 : 4;
    w.Box(x, .098, height * .5 + .086, 1.459, .185, height, board);
    for (int s : {-1, 1})
        w.Box(x + s * .707, .121, height * .5 + .08, .047, .236, height + .059, rail);
    for (int i = 0; i <= levels; i++)
    {
        double bottom = .091 + height * i / levels;
        w.Box(x, .12, bottom, 1.442, .241, .046, rail);
        if (i == levels)
            continue;
        int n = (home && i == levels - 1) ? 8 : r.RandRange(2, 4);
        double width = 1.327 / n;
        for (int j = 0; j < n; j++)
        {
            if (r.FRand() < .14)
                continue;
            double offset = x - .663 + (j + .5) * width;
            double h = (height / levels) * r.FRandRange(.521, .886);
            C paper = home ? (j % 3 ? p.accent : Rust) : (i % 2 ? Dust : Plinth);
            C item = Tone(paper, r.FRandRange(.681, 1.158));
            w.Box(offset, .192, bottom + .018 + h * .5, width * .93, .071, h, item);
            if (width > .22)
            {
                w.Paint(offset, .229, bottom + .018 + h * .751, width * .572, h * .214, Tone(Ivory, .793));
                w.Paint(offset, .233, bottom + .018 + h * .751, width * .327, h * .041, Steel);
                w.Paint(offset, .229, bottom + .018 + h * .356, width * .311, h * .087, Pitch);
            }
            else
                w.Paint(offset, .229, bottom + .077, width * .786, .021, Bleach);
        }
    }
    if (home)
    {
        // Small framed maritime print above the cabinet.
        w.Box(x, .063, 2.237, 1.271, .135, .881, Wood);
        w.Paint(x, .137, 2.237, 1.199, .812, Bleach);
        w.Paint(x, .14, 2.241, 1.03, .675, C(130, 152, 152));
        w.Paint(x, .144, 2.023, 1.03, .244, Marine);
        w.mesh.Tri(w.P(x - .433, .151, 2.169), w.P(x - .074, .151, 2.519), w.P(x - .089, .151, 2.169), Ivory);
        w.mesh.Tri(w.P(x - .061, .151, 2.169), w.P(x - .051, .151, 2.471), w.P(x + .244, .151, 2.169),
                   Tone(Ivory, .83));
        w.Paint(x - .083, .154, 2.121, .697, .043, Wood);
    }
    // Worktop and a bulletin board with clipped notes and permit forms.
    x = -x;
    w.Box(x, .118, .777, 1.837, .242, .077, rail);
    for (int i : {-1, 1})
        w.Box(x + i * .79, .171, .392, .078, .073, .706, rail);
    w.Box(x, .044, 1.827, 1.637, .094, 1.122, rail);
    w.Paint(x, .094, 1.829, 1.542, 1.024, home ? Tone(Wood, 1.243) : Tone(p.trim, .714));
    for (int i = 0; i < 6; i++)
    {
        double px = x - .489 + (i % 3) * .466 + r.FRandRange(-.041, .051);
        double h = 2.045 - (i / 3) * .467 + r.FRandRange(-.034, .036);
        double width = r.FRandRange(.224, .407);
        C paper = i == 1 ? Tone(Amber, 1.066) : Tone(Ivory, r.FRandRange(.793, 1.024));
        w.Paint(px, .099, h, width, .374, paper);
        w.Paint(px, .104, h + .157, .029, .024, Rust);
        w.Paint(px, .105, h + .102, width * .683, .039, i == 1 ? Steel : p.accent);
        for (int k = 0; k < 4; k++)
        {
            double length = width * r.FRandRange(.403, .817);
            w.Paint(px - width * .394 + length * .5, .103, h + .037 - k * .049, length, .017, Tone(Plinth, .922));
        }
    }
    for (int i = 0; i < 3; i++)
    {
        double px = x + .414 - .187 * i;
        w.Box(px, .139, .868 + i * .037, .144, .146, .11 + i * .079, Tone(p.trim, 1. + i * .161));
        w.Box(px, .139, .926 + i * .074, .15, .152, .025, p.accent);
    }
    if (!home)
    {
        // Conduit and retaining saddles across the lintel.
        for (int k = 0; k < 2; k++)
            w.Rod(V(-3.425, .101, 3.125 + k * .088), V(3.425, .101, 3.125 + k * .088), .037, k ? Steel : Zinc, 6);
        for (int i = -2; i <= 2; i++)
            w.Box(i * 1.371, .077, 3.171, .073, .15, .221, Iron);
    }
}

static void Wall(FGeo& g, int kind, int part, int variant, Palette p)
{
    Face w = Edge(g, part, 5, 4);
    bool entrance = part <= 2;
    double span = entrance ? 7.48 : 10.0;
    auto slab = [&](double l, double r, double low, double high)
    {
        w.Box((l + r) * .5, -.13, (low + high) * .5, r - l, .26, high - low, p.field);
        // The inset interior lining uses a different, lighter finish.
        C lining = kind == 0 ? C(218, 207, 181) : kind == 1 ? C(154, 154, 141) : C(172, 177, 170);
        g.Quad(w.P(l, -.262, low), w.P(r, -.262, low), w.P(r, -.262, high), w.P(l, -.262, high), lining);
        if (low < .5)
        {
            w.Box((l + r) * .5, -.272, .122, r - l, .04, .183, kind == 0 ? Wood : p.trim);
            w.Box((l + r) * .5, .017, .19, r - l, .053, .333, kind == 0 ? p.trim : Plinth);
            if (kind != 0)
            {
                double h = kind == 3 ? .49 : .19;
                w.Paint((l + r) * .5, -.266, .723, r - l, h, p.accent);
                w.Paint((l + r) * .5, -.267, .766 + h * .5, r - l, .034, p.accent);
                w.Paint((l + r) * .5, .005, .661, r - l, h, p.trim);
            }
        }
    };
    if (entrance)
    {
        slab(-3.74, -1.1, .03, 2.5);
        slab(1.1, 3.74, .03, 2.5);
        slab(-3.74, 3.74, 2.5, 3.6);
    }
    else
    {
        slab(-5, 5, .03, 1.05);
        slab(-5, -3.7, 1.05, 2.4);
        slab(-1.3, 1.3, 1.05, 2.4);
        slab(3.7, 5, 1.05, 2.4);
        slab(-5, 5, 2.4, 3.6);
    }
    w.Box(0, -.285, 3.36, span, .097, .135, kind == 0 ? Wood : p.trim);
    w.Box(0, .025, 3.373, span, .108, .127, p.trim);
    if (kind == 0)
    {
        w.Box(0, .057, 3.471, span, .178, .098, Bleach);
        for (int s : {-1, 1})
        {
            double x = s * (.5 * span - .109);
            w.Box(x, .019, 1.833, .217, .104, 3.41, p.trim);
            for (int i = 0; i < 7; i++)
                w.Paint(x, .081, .481 + i * .428, .217, .018, Tone(Plinth, 1.22));
        }
    }
    if (kind == 1)
    {
        int bays = entrance ? 4 : 5;
        for (int k = 0; k < bays; k++)
        {
            double center = (k + .5) * span / bays - .5 * span;
            for (int s : {-1, 1})
            {
                double x = center + s * (span * .5 / bays - .164);
                w.Paint(x, .006, 2.981, .038, .038, Grout);
                if (!entrance || FMath::Abs(x) > 1.29)
                    w.Paint(x, .006, .914, .038, .038, Grout);
            }
            double seam = center - .5 * span / bays;
            if (k == 0)
                continue;
            w.Paint(seam, .004, 3.007, .019, .565, Plinth);
            if (!entrance)
                w.Paint(seam, .004, .661, .023, .619, Plinth);
        }
        for (int s : {-1, 1})
        {
            double x = s * (.5 * span - .218);
            w.Box(x, .085, 1.872, .431, .331, 3.442, p.trim);
            w.Box(x, .157, .413, .531, .382, .774, Grout);
            w.Box(x, .241, 1.108, .438, .03, .256, p.accent);
        }
    }
    if (kind == 2)
    {
        // Pressed sheet ribs stop at the rough openings.
        auto rib = [&](double x, double lo, double hi)
        {
            g.Quad(w.P(x - .037, .001, lo), w.P(x - .037, .001, hi), w.P(x, .053, hi), w.P(x, .053, lo),
                   Tone(p.field, 1.055));
            g.Quad(w.P(x, .053, lo), w.P(x, .053, hi), w.P(x + .034, .001, hi), w.P(x + .034, .001, lo),
                   Tone(p.field, .864));
        };
        int count = entrance ? 23 : 31;
        for (int r = 0; r < count; r++)
        {
            double x = span * ((r + .5) / count - .5);
            if (entrance && FMath::Abs(x) < 1.17)
                rib(x, 2.635, 3.413);
            else if (!entrance && FMath::Abs(FMath::Abs(x) - 2.5) < 1.3)
            {
                rib(x, .346, 1.014);
                rib(x, 2.475, 3.413);
            }
            else
                rib(x, .346, 3.413);
        }
        for (int s : {-1, 1})
            w.Box(s * (span * .5 - .088), .037, 1.859, .178, .14, 3.451, p.trim);
        w.Box(0, .052, 3.299, span, .066, .132, p.accent);
    }
    if (kind == 3)
    {
        for (int s : {-1, 1})
        {
            double x = s * (span * .5 - .211);
            w.Box(x, .072, 1.812, .46, .295, 3.54, p.trim);
            w.Box(x, .206, 1.812, .207, .051, 3.54, p.accent);
        }
        w.Paint(0, .008, 3.064, span, .357, p.accent);
        w.Paint(0, .01, 2.817, span, .047, p.accent);
    }
    // Short, irregular stained areas at the drip edge.
    FRandomStream rng(479 + variant * 17 + part * 7 + kind * 211);
    for (int k = 0; k < 11; k++)
    {
        double x = span * (rng.FRand() - .5) * .945;
        w.Runoff(x, .005, 3.35, .116 + .587 * rng.FRand(), .056 + .247 * rng.FRand(), p.field);
    }
    // Indoor wall ties and service fixtures are deliberately shallow to keep
    // both the through route and the window apertures clear.
    for (int s : {-1, 1})
    {
        double x = s * (span * .5 - .388);
        w.Box(x, -.282, 1.795, .108, .098, 3.362, kind == 0 ? p.trim : Zinc);
        w.Box(x, -.348, 1.123, .191, .072, .247, kind == 0 ? Bleach : Steel);
        w.Paint(x, -.39, 1.126, .065, .09, Ivory);
    }
    FitOut(w, part, kind, variant, p);
    if (entrance)
        Entrance(w, kind, 14 + variant * 17 + kind * 4, p);
    else
        Windows(w, kind, p);
    if (part == 3 || part == 4)
    {
        w.Rod(V(-4.556, .174, .031), V(-4.556, .174, 3.559), .067, kind == 0 ? Tone(Wood, .82) : Zinc, 8);
        for (double z : {.291, 1.855, 3.253})
            w.Box(-4.556, .127, z, .18, .253, .057, Iron);
    }
}

static void Roof(FGeo& g, int kind, Palette p)
{
    g.Box(V(0, 0, 3.533), V(10.49, 8.48, .146), kind == 0 ? Wood : p.trim);
    for (int i = -2; i <= 2; i++)
        g.Box(V(i * 2, 0, 3.359), V(.143, 7.53, .237), kind == 0 ? Wood : Steel);
    for (int s : {-1, 1})
    {
        g.Box(V(s * 1.05, 0, 3.344), V(.22, 1.811, .146), Iron);
        g.Box(V(s * 1.05, 0, 3.267), V(.161, 1.669, .038), Heat);
    }
    if (kind == 0 || kind == 2)
    {
        // Gable volumes with lapped roofing courses. At each end the roof
        // has a complete profile so a destroyed wall exposes no back faces.
        bool clay = kind == 0;
        double rise = clay ? 1.341 : .932;
        double base = 3.588, ridge = base + rise, half = 4.359, ext = 5.37;
        C roof = clay ? Tile : C(103, 117, 118, 184);
        for (int s : {-1, 1})
        {
            Face cap = Edge(g, s < 0 ? 1 : 2, 5.015, 0);
            g.Tri(cap.P(-4.213, 0, 3.561), cap.P(0, 0, ridge), cap.P(4.213, 0, 3.561), p.field);
            cap.Vent(0, .009, 3.862, 1.801, .381, 4);
            for (int edge : {-1, 1})
                cap.Bar(V(0, .266, ridge - .023), V(edge * half, .266, base - .023), .199, .181,
                        clay ? Wood : p.trim);
            g.Quad(V(-ext * s, 0, ridge), V(ext * s, 0, ridge), V(ext * s, s * half, base),
                   V(-ext * s, s * half, base), roof);
            if (clay)
            {
                // Dark lower edge, lit upper surface and curved cover tiles.
                FRandomStream pat(827 + s);
                for (int r = 0; r < 13; r++)
                {
                    double y = half * (r + 1) / 13., z = ridge - rise * (r + 1) / 13.;
                    double left = -ext;
                    for (int j = 0; j < 17; j++)
                    {
                        double right = j == 16 ? ext : -ext + 2 * ext * (j + 1 + .21 * pat.FRand()) / 17.;
                        g.Quad(V(left * s, s * (y - half / 13.), z + rise / 13. + .009),
                               V((right - .008) * s, s * (y - half / 13.), z + rise / 13. + .009),
                               V((right - .008) * s, s * (y - .016), z + .04), V(left * s, s * (y - .016), z + .04),
                               Tone(roof, .9 + .2 * pat.FRand()));
                        left = right;
                    }
                    g.Beam(V(-ext, s * y, z + .012), V(ext, s * y, z + .012), .049, .057, Tone(roof, .775));
                }
                for (int j = -12; j <= 12; j++)
                {
                    double x = j * .443;
                    g.Quad(V(x - .055 * s, 0, ridge + .026), V(x, 0, ridge + .107), V(x, half * s, base + .107),
                           V(x - .055 * s, half * s, base + .026), Tone(roof, 1.09));
                    g.Quad(V(x, 0, ridge + .107), V(x + .055 * s, 0, ridge + .026),
                           V(x + .055 * s, half * s, base + .026), V(x, half * s, base + .107), Tone(roof, .987));
                }
            }
            else
            {
                for (int j = -11; j <= 11; j++)
                {
                    double x = j * .475;
                    g.Beam(V(x, 0, ridge + .017), V(x, half * s, base + .017), .053, .052, Zinc);
                }
            }
            g.Box(V(0, s * 4.355, base - .082), V(10.71, .135, .152), clay ? Wood : p.trim);
        }
        g.Tube(V(-ext, 0, ridge + .049), V(ext, 0, ridge + .049), .131, clay ? Tile : Zinc, 8);
        if (clay)
        {
            g.Box(V(-2.557, 1.564, 4.573), V(.63, .655, 1.643), p.field);
            g.Box(V(-2.557, 1.564, 5.33), V(.706, .71, .123), Tile);
            g.Tube(V(-2.557, 1.564, 5.382), V(-2.557, 1.564, 5.85), .171, Iron, 10);
            g.Tube(V(-2.557, 1.564, 5.86), V(-2.557, 1.564, 6), .254, Zinc, 10, .065);
        }
    }
    else
    {
        g.Box(V(0, 0, 3.645), V(10.443, 8.463, .207), kind == 1 ? Plinth : Crete);
        for (int part = 1; part <= 4; part++)
        {
            Face edge = Edge(g, part, 5.172, 4.172);
            double width = part <= 2 ? 8.23 : 10.55;
            edge.Box(0, 0, 3.816, width, .196, .411, kind == 1 ? Crete : p.field);
            edge.Box(0, .036, 4.015, width + .024, .293, .074, kind == 1 ? Grout : p.accent);
        }
        // Rooftop ventilation pack, ducts and wind cowl.
        g.Box(V(-2.38, 1.764, 4.156), V(2.167, 1.343, .826), Zinc);
        Face condenser(g, V(-2.38, 1.086, 0), 180);
        condenser.Vent(0, 0, 4.149, 1.882, .682, 7);
        for (int s : {-1, 1})
        {
            double x = -2.38 + s * .519;
            g.Tube(V(x, 1.764, 4.557), V(x, 1.764, 4.614), .459, Steel, 16);
            g.Tube(V(x, 1.764, 4.607), V(x, 1.764, 4.626), .374, Pitch, 16);
            for (int k = -3; k <= 3; k++)
                g.Box(V(x + .093 * k, 1.764, 4.641), V(.026, .742 - .026 * k * k, .022), Zinc);
        }
        g.Box(V(-.35, 1.844, 3.972), V(2.191, .654, .381), Steel);
        for (int i = 0; i < 4; i++)
            g.Box(V(-1.184 + .584 * i, 1.844, 3.972), V(.062, .706, .441), Zinc);
        g.Tube(V(.709, 1.844, 3.766), V(.709, 1.844, 4.531), .332, Zinc, 10);
        g.Tube(V(.709, 1.844, 4.525), V(.709, 1.844, 4.682), .449, Steel, 10, .171);
    }
}

void Building(FGeo& g, int type, int part)
{
    int kind = type % 4, variant = type / 4;
    Palette p = Scheme(kind, variant);
    if (part == 0)
        Foundation(g, kind, p);
    else if (part == 5)
        Roof(g, kind, p);
    else
        Wall(g, kind, part, variant, p);
}

static void SupplyCase(FGeo& g, int variant)
{
    auto mould = [&](V center, V size, double bevel, C tint)
    {
        double x = size.X * .5, y = size.Y * .5, z = size.Z * .5;
        auto point = [&](int k, double h, double shrink)
        {
            static constexpr int cornersX[] = {1, 1, 1, 1, -1, -1, -1, -1};
            static constexpr int cornersY[] = {-1, -1, 1, 1, 1, 1, -1, -1};
            k %= 8;
            double a = bevel * ((k % 4 == 0 || k % 4 == 3) ? .95 : 0.);
            return center + V((x - a - shrink) * cornersX[k], (y - (.95 * bevel - a) - shrink) * cornersY[k], h);
        };
        for (int i = 0; i < 8; i++)
        {
            V a = point(i, z, bevel * .33), b = point(i + 1, z, bevel * .33);
            V q = point(i, z - .415 * bevel, 0), r = point(i + 1, z - .415 * bevel, 0);
            g.Quad(point(i, -z, 0), point(i + 1, -z, 0), r, q, tint);
            g.Quad(q, r, b, a, Tone(tint, 1.083));
            g.Tri(a, b, center + V(0, 0, z), tint);
        }
    };
    C base = variant % 3 == 0 ? C(85, 92, 61, 195) : variant % 3 == 1 ? C(72, 85, 83, 195) : C(105, 93, 65, 194);
    C rim = Tone(base, 1.22);
    // Moulded transport case. Recessed lid, continuous dust seal, bright
    // corner tabs and pull handles. Insets remain visible from a standing eye.
    mould(V(0, 0, .269), V(1.088, .629, .481), .055, base);
    mould(V(0, 0, .505), V(1.119, .657, .048), .044, Rubber);
    mould(V(0, 0, .576), V(1.093, .639, .109), .041, rim);
    g.Box(V(0, 0, .632), V(.63, .442, .014), base);
    for (int s : {-1, 1})
    {
        g.Box(V(0, s * .286, .636), V(1.078, .069, .063), rim);
        g.Box(V(s * .436, 0, .635), V(.198, .583, .054), Tone(base, .89));
        for (int i = 0; i < 4; i++)
            g.Box(V(s * (.366 + .049 * i), 0, .649), V(.022, .469, .056), rim);
        g.Box(V(s * .535, 0, .306), V(.067, .617, .158), Iron);
        g.Box(V(s * .565, 0, .327), V(.046, .37, .051), Zinc);
        g.Box(V(s * .574, 0, .328), V(.037, .238, .063), Rubber);
        for (int e : {-1, 1})
        {
            mould(V(s * .508, e * .299, .245), V(.127, .096, .474), .028, Tone(base, .81));
            mould(V(s * .508, e * .299, .576), V(.136, .102, .127), .024, Amber);
            mould(V(s * .508, e * .299, .069), V(.138, .112, .138), .027, Rubber);
            g.Tube(V(s * .508, e * .347, .562), V(s * .508, e * .356, .562), .014, Steel, 6);
            g.Tube(V(s * .571, e * .296, .562), V(s * .584, e * .296, .562), .014, Steel, 6);
        }
        Face f = Edge(g, s < 0 ? 3 : 4, 0, .316);
        for (int l : {-1, 1})
        {
            f.Box(.31 * l, .016, .274, .093, .04, .418, rim);
            f.Box(.31 * l, .023, .491, .106, .043, .194, Iron);
            f.Box(.31 * l, .043, .498, .064, .022, .126, Zinc);
            f.Paint(.31 * l, .056, .48, .043, .032, Pitch);
            f.Rod(V(.31 * l - .048, .055, .544), V(.31 * l + .048, .055, .544), .011, Steel, 6);
            for (int j = 0; j < 3; j++)
                f.Paint(l * (.27 + .041 * j), .057, .396, .012, .012, Grout);
        }
        f.Paint(0, .004, .297, .394, .174, Iron);
        f.Number(27 + variant, 0, .009, .303, .108, Ivory);
        f.Paint(0, .005, .135, .359, .032, Amber);
        f.Paint(-.083, .01, .217, .132, .007, Bleach);
        f.Paint(.061, .01, .217, .104, .007, Bleach);
    }
    for (int j = 0; j < 11; j++)
    {
        double t = j * .021;
        g.Quad(V(-.198 + t, .163, .642), V(-.191 + t, .163, .642), V(-.191 + t, .202, .642), V(-.198 + t, .202, .642),
               Ivory);
    }
    for (int k = -1; k <= 1; k++)
    {
        double x = .146 * k;
        g.Quad(V(x - .075, -.141, .642), V(x + .016, -.141, .642), V(x + .084, .144, .642), V(x - .007, .144, .642),
               Amber);
    }
}

static void Freight(FGeo& g, int variant)
{
    C hull = variant % 3 == 0 ? C(142, 67, 48, 199) : variant % 3 == 1 ? C(63, 92, 107, 195) : C(98, 109, 91, 201);
    C border = Tone(hull, .77);
    g.Box(V(0, 0, 1.294), V(5.849, 2.31, 2.5), border);
    for (int part = 1; part <= 4; part++)
    {
        Face f = Edge(g, part, 2.927, 1.157);
        double width = part <= 2 ? 2.45 : 5.991;
        for (int s : {-1, 1})
            f.Box(0, .037, 1.3 + s * 1.221, width, .107, .158, border);
        if (part >= 3)
        {
            for (int i = -9; i <= 9; i++)
            {
                double x = i * .302;
                C rib = Tone(hull, .977 + .044 * ((i + 9) % 4) / 3.);
                f.Paint(x, .064, 1.3, .142, 2.32, rib);
                for (int s : {-1, 1})
                {
                    double a = x + s * .071, b = x + s * .116;
                    g.Quad(f.P(a, .064, 1.3 - s * 1.16), f.P(a, .064, 1.3 + s * 1.16), f.P(b, 0, 1.3 + s * 1.16),
                           f.P(b, 0, 1.3 - s * 1.16), Tone(rib, .92));
                }
                if (i % 4 == 0)
                    f.Runoff(x, .067, 2.427, .427 + .014 * i, .109, hull);
            }
            // Painted customs insignia on a light corrugated placard.
            f.Box(-1.91, .068, 1.829, 1.52, .022, .78, border);
            for (int i = -1; i <= 1; i++)
                f.Paint(-2.234 + i * .134, .086, 1.825, .091, .5, Ivory, .094);
            f.Number(43 + variant, -1.558, .088, 1.825, .464, Ivory);
            f.Paint(2.451, .071, .621, .391, .321, Ivory);
            for (int i = 0; i < 6; i++)
                f.Paint(2.431 - .021 * (i % 3), .079, .718 - .04 * i, .284 - .042 * (i % 3), .016, Iron);
            for (int i = -2; i <= 2; i++)
                f.Paint(i * 1.181, .097, .077, .29, .047, Amber);
        }
        else
        {
            for (int s : {-1, 1})
            {
                double x = s * .581;
                f.Box(x, .006, 1.299, 1.139, .037, 2.374, hull);
                for (int i = 0; i < 5; i++)
                    f.Paint(x, .029, .491 + .415 * i, .984, .127, border);
                for (int i = 0; i < 3; i++)
                    f.Box(s * 1.039, .061, .477 + .812 * i, .254, .054, .084, Zinc);
                for (int k : {-1, 1})
                {
                    double bar = x + k * .277;
                    f.Rod(V(bar, .068, .16), V(bar, .068, 2.451), .025, Zinc, 6);
                    for (double z : {.192, 2.396})
                        f.Box(bar, .068, z, .104, .067, .088, Steel);
                    f.Box(bar - s * .096, .092, 1.017, .232, .041, .046, Zinc);
                }
            }
            f.Box(0, .029, 1.319, .046, .039, 2.396, Pitch);
            f.Hazard(.566, .033, 2.258, .441, .157, 4);
            f.Number(84 + variant, -.583, .039, 1.834, .209, Ivory);
        }
    }
    for (int x : {-1, 1})
        for (int y : {-1, 1})
        {
            g.Box(V(x * 2.941, y * 1.19, 1.3), V(.112, .112, 2.59), hull);
            for (int s : {-1, 1})
                g.Box(V(x * 2.927, y * 1.172, 1.3 + s * 1.223), V(.153, .161, .158), Steel);
        }
    for (int i = -9; i <= 9; i++)
        g.Box(V(.3 * i, 0, 2.555), V(.193, 2.287, .073), hull);
}

static void Divider(FGeo& g, int variant)
{
    static constexpr double z[] = {-.132, .166, .481, 1.057, 1.102};
    static constexpr double depth[] = {.304, .302, .167, .122, .079};
    C base = Tone(Crete, .942 + variant % 3 * .045);
    FRandomStream random(3231 + variant);
    for (int side : {-1, 1})
    {
        Face f = Edge(g, side < 0 ? 3 : 4, 0, 0);
        for (int i = 0; i < 4; i++)
        {
            g.Quad(f.P(-1.5, depth[i], z[i]), f.P(-1.5, depth[i + 1], z[i + 1]), f.P(1.5, depth[i + 1], z[i + 1]),
                   f.P(1.5, depth[i], z[i]), i == 0 ? Plinth : base);
            g.Quad(V(1.5 * side, side * depth[i], z[i]), V(1.5 * side, side * depth[i + 1], z[i + 1]),
                   V(1.5 * side, -side * depth[i + 1], z[i + 1]), V(1.5 * side, -side * depth[i], z[i]),
                   Tone(base, .957));
        }
        auto mark = [&](double x, double h) { return f.P(x, .174 - .078 * (h - .481), h); };
        C color = variant % 2 == 0 ? Amber : Safety;
        g.Quad(mark(-1.44, .591), mark(-1.44, .982), mark(1.44, .982), mark(1.44, .591), color);
        for (int i = 0; i < 6; i++)
        {
            double x = (i - 2.5) * .479;
            V lift = f.n * .003;
            g.Quad(mark(x - .219, .591) + lift, mark(x + .016, .982) + lift, mark(x + .219, .982) + lift,
                   mark(x - .016, .591) + lift, variant % 2 == 0 ? Pitch : Ivory);
        }
        for (int i = 0; i < 33; i++)
        {
            double x = random.FRandRange(-1.367, 1.359);
            double h = random.FRandRange(.588, .976), w = random.FRandRange(.008, .066);
            V lift = f.n * .006;
            g.Tri(mark(x - w, h - w * .58) + lift, mark(x, h + w * .539) + lift, mark(x + w * .642, h) + lift,
                  Tone(base, .912));
        }
        for (int s : {-1, 1})
            f.Paint(s * .875, .307, .037, .248, .111, Grout);
    }
    g.Quad(V(-1.5, -.079, 1.102), V(1.5, -.079, 1.102), V(1.5, .079, 1.102), V(-1.5, .079, 1.102), base);
}

static void Revetment(FGeo& g, int variant)
{
    FRandomStream stream(1713 + variant);
    for (int row = 0; row < 5; row++)
    {
        int count = row % 2 ? 5 : 4;
        double l = -1.52;
        for (int i = 0; i < count; i++)
        {
            bool small = count == 5 && (i == 0 || i == 4);
            double width = small ? .394 : .756;
            double x = l + .5 * width;
            l += width;
            double y = stream.FRandRange(-.041, .039), z = .083 + row * .211 + stream.FRandRange(-.018, .018);
            C c = Tone(variant % 2 ? C(123, 123, 88) : C(146, 129, 94), stream.FRandRange(.831, 1.121));
            // The cloth pulls in at the seam and rolls over at the top.
            // Non-uniform rings keep the pile from reading as a stack of bricks.
            constexpr int countAround = 10;
            constexpr double h[] = {-.993, -.712, -.12, .608, .942};
            constexpr double shape[] = {.63, .93, 1., .952, .643};
            constexpr double shade[] = {.511, .771, .942, .99, 1.02};
            double tilt = stream.FRandRange(-.056, .061), angle = stream.FRandRange(-.121, .122);
            V u(cos(angle), sin(angle), 0), v(-sin(angle), cos(angle), 0);
            auto squash = [](double t) { return t < 0 ? -pow(-t, .468) : pow(t, .468); };
            int first = g.P.Num();
            for (int j = 0; j < 5; j++)
            {
                for (int k = 0; k < countAround; k++)
                {
                    double a = 2 * PI * (k + .5) / countAround;
                    double dx = squash(cos(a)), dy = squash(sin(a));
                    double r = shape[j] * stream.FRandRange(.955, 1.033);
                    double rise = h[j] + tilt * dx - .119 * dx * dx + stream.FRandRange(-.061, .055);
                    V point = V(x, y, z + .145 * rise) + u * (dx * width * .551 * r) + v * (dy * .29 * r);
                    V normal = (u * (dx * dx * dx) + v * (dy * dy * dy) + V(0, 0, h[j] * h[j] * h[j] * 3.124))
                                   .GetSafeNormal();
                    int start =
                        g.V(point, normal, Tone(c, shade[j]), FVector2D(point.X + point.Y * .211, point.Z) * 2.65);
                    if (j)
                    {
                        int next = k == countAround - 1 ? start - countAround + 1 : start + 1;
                        g.Face(start - countAround, next - countAround, next);
                        g.Face(start - countAround, next, start);
                    }
                }
            }
            int cap = g.V(V(x, y, z + .146), V(0, 0, 1), c, FVector2D(x + y * .211, z + .146) * 2.65);
            for (int k = 0; k < countAround; k++)
                g.Face(first + 4 * countAround + k, first + 4 * countAround + (k + 1) % countAround, cap);
        }
    }
}

static V Radial(double angle, double radius, double z)
{
    return V(cos(angle) * radius, sin(angle) * radius, z);
}

static void Handrail(FGeo& g, double radius, double floor, int steps, C c)
{
    for (int k = 0; k < steps; k++)
    {
        double a = 2 * PI * k / steps, b = 2 * PI * (k + 1) / steps;
        g.Tube(Radial(a, radius, floor), Radial(a, radius, floor + 1.049), .039, c, 5);
        for (double h : {.534, 1.046})
            g.Beam(Radial(a, radius, floor + h), Radial(b, radius, floor + h), .064, .057, c);
    }
}

static void Antenna(FGeo& g)
{
    g.Box(V(0, 0, -.076), V(3.616, 3.616, .789), Plinth);
    g.Box(V(0, 0, .341), V(3.511, 3.511, .129), Crete);
    auto point = [](double t, double z) { return Radial(t, 1.997 - .052 * z, z); };
    for (int i = 0; i < 4; i++)
    {
        double a = PI * .25 + i * .5 * PI;
        V foot = point(a, .502);
        g.Box(foot, V(.579, .578, .302), Steel);
        g.Tube(foot, point(a, 1.081), .163, Iron, 7);
    }
    for (int i = 0; i < 12; i++)
    {
        C color = (i / 2) % 2 ? Safety : Ivory;
        double a = .634 + i * 2.348, b = a + 2.348;
        for (int j = 0; j < 4; j++)
        {
            double u = PI * (.25 + .5 * j), v = u + PI * .5;
            V p = point(u, a), q = point(u, b);
            g.Tube(p, q, .098 - .004 * i, color, 6);
            g.Beam(q, point(v, b), .082, .071, color);
            g.Beam(p, point(v, b), .066, .062, color);
            g.Beam(q, point(v, a), .055, .052, color);
        }
        if (i == 2 || i == 6 || i == 10)
        {
            g.Box(V(0, 0, b), V(2.893, 2.897, .132), Steel);
            for (int j = 1; j <= 4; j++)
            {
                Face side = Edge(g, j, 1.42, 1.42);
                side.Box(0, 0, b + 1.012, 2.834, .049, .048, Zinc);
                side.Box(0, 0, b + .464, 2.834, .035, .038, Zinc);
                side.Box(-1.419, 0, b + .529, .054, .054, 1.05, Zinc);
            }
        }
    }
    for (int j = 0; j < 3; j++)
    {
        double a = 2 * PI * j / 3.;
        Face panel(g, Radial(a, .972, 0), a * 180 / PI - 90);
        for (int sign : {-1, 1})
        {
            panel.Box(.309 * sign, -.109, 26.714, .053, .069, 3.477, Steel);
            panel.Box(.309 * sign, 0, 26.662, .326, .189, 2.102, Ivory);
            panel.Box(.309 * sign, .011, 25.64, .333, .204, .163, Steel);
            for (double z : {25.881, 27.291})
                panel.Box(.309 * sign, -.396, z, .106, .65, .063, Zinc);
        }
        double z = 13.45 + 3.413 * j;
        panel.Rod(V(0, -.216, z), V(0, .622, z), .199, Steel, 8);
        panel.Rod(V(0, .182, z), V(0, .684, z), .276, Zinc, 16, 1.029);
        panel.Rod(V(0, .681, z), V(0, .731, z), 1.028, Ivory, 16);
        panel.Rod(V(0, .734, z), V(0, .886, z), .21, Steel, 8);
        panel.Box(0, .265, 28.831, .151, .152, 1.435, Steel);
        panel.Rod(V(0, .265, 29.52), V(0, .265, 29.79), .106, RedLight, 7);
    }
    g.Tube(V(0, 0, 27.961), V(0, 0, 32.879), .197, Zinc, 8, .068);
    g.Tube(V(0, 0, 32.789), V(0, 0, 33.15), .137, RedLight, 8);
}

static void Beacon(FGeo& g)
{
    // Battered masonry plinth and red oxide bands. The radius is continuous
    // through the changes of colour, including the recessed lamp chamber.
    auto drum = [&](double z, double end, double r, double top, C c, int sides = 28)
    { g.Tube(V(0, 0, z), V(0, 0, end), r, c, sides, top); };
    drum(-1.48, .467, 3.296, 3.226, Plinth);
    drum(.466, .758, 3.277, 3.162, Crete);
    drum(.758, 3.734, 3.046, 2.889, Tone(Ivory, .88));
    drum(3.734, 4.104, 3.017, 2.923, Bleach);
    auto body = [](double h) { return 2.891 - .054 * (h - 4.1); };
    for (int i = 0; i < 5; i++)
    {
        double a = 4.104 + 3.338 * i, b = a + 3.338;
        C c = i % 2 == 0 ? Safety : Ivory;
        drum(a, b, body(a), body(b), c);
        drum(a, a + .096, body(a) + .045, body(a) + .061, Tone(c, .852));
        double z = a + 1.732;
        for (int s = 0; s < 3; s++)
        {
            double angle = 2 * PI * s / 3. + i * 1.173;
            Face f(g, Radial(angle, body(z), 0), angle * 180 / PI - 90);
            f.Box(0, .029, z, .882, .216, 1.614, Bleach);
            f.Box(0, .132, z, .639, .044, 1.367, Iron);
            f.Paint(0, .161, z, .51, 1.235, C(46, 66, 74, 114));
            f.Paint(0, .169, z, .049, 1.19, Zinc);
            f.Paint(0, .169, z, .606, .059, Zinc);
            f.Box(0, .153, z - .788, 1.079, .32, .151, Plinth);
        }
    }
    Face door(g, V(3.009, 0, 0), -90);
    door.Box(0, .048, 1.538, 1.811, .446, 2.962, Plinth);
    door.Box(0, .282, 1.389, 1.423, .074, 2.811, Marine);
    door.Paint(0, .328, 1.389, 1.179, 2.473, Tone(Marine, .759));
    door.Box(.499, .367, 1.362, .22, .141, .064, Zinc);
    door.Vent(0, .331, 2.29, .831, .422, 4);
    door.Box(0, .249, 2.989, 2.163, .561, .265, Bleach);
    door.Box(0, .278, 3.233, .473, .327, .137, Heat);
    drum(20.779, 21.081, 2.108, 2.159, Plinth);
    drum(21.081, 21.796, 2.178, 2.939, Ivory);
    drum(21.796, 22.017, 3.042, 3.036, Iron);
    Handrail(g, 2.961, 22.03, 20, Steel);
    drum(22.017, 22.794, 1.949, 1.864, Ivory);
    drum(22.794, 22.997, 1.961, 1.964, Iron);
    drum(22.982, 23.109, 1.087, 1.018, Steel);
    drum(23.108, 24.349, .787, .783, Heat, 16);
    for (int i = 0; i < 7; i++)
    {
        double h = 23.132 + i * .166;
        drum(h, h + .085, .827, .943, Amber, 16);
    }
    for (int j = 0; j < 14; j++)
    {
        double a = 2 * PI * j / 14.;
        g.Beam(Radial(a, 1.804, 22.964), Radial(a, 1.804, 24.393), .106, .102, Iron);
    }
    drum(24.368, 24.589, 2.047, 2.049, Iron);
    drum(24.588, 25.09, 2.137, 1.691, Safety);
    drum(25.09, 25.703, 1.691, .436, Safety);
    drum(25.703, 25.979, .432, .206, Iron, 12);
    drum(25.979, 27, .119, .022, Zinc, 7);
}

static void Reservoir(FGeo& g, int variant)
{
    C tank = variant % 2 ? C(130, 142, 135) : C(187, 179, 156);
    g.Tube(V(0, 0, -.77), V(0, 0, .302), 3.657, Grout, 32);
    g.Tube(V(0, 0, .302), V(0, 0, 5.459), 3.414, tank, 32);
    g.Tube(V(0, 0, 5.459), V(0, 0, 5.919), 3.422, Zinc, 32, .21);
    for (int k = 0; k < 5; k++)
    {
        double z = .382 + k * 1.254;
        g.Tube(V(0, 0, z), V(0, 0, z + .059), 3.452, Tone(tank, .744), 32);
    }
    g.Tube(V(0, 0, 4.298), V(0, 0, 4.779), 3.42, Safety, 32);
    g.Tube(V(0, 0, 5.416), V(0, 0, 5.586), 3.519, Steel, 32);
    g.Tube(V(0, 0, 5.912), V(0, 0, 6.422), .279, Steel, 10);
    g.Tube(V(0, 0, 6.42), V(0, 0, 6.555), .408, Zinc, 10, .126);
    Handrail(g, 3.439, 5.542, 16, Amber);
    Face ladder(g, V(3.409, 0, 0), -90);
    for (int s : {-1, 1})
        ladder.Rod(V(.321 * s, .191, .313), V(.321 * s, .191, 6.577), .038, Amber, 6);
    for (int k = 0; k < 19; k++)
        ladder.Box(0, .191, .484 + k * .284, .613, .061, .05, Steel);
    for (int k = 0; k < 4; k++)
    {
        double z = 2.133 + k * 1.006;
        for (int s : {-1, 1})
            ladder.Bar(V(s * .398, .138, z), V(s * .284, .764, z), .062, .062, Amber);
        ladder.Box(0, .767, z, .568, .055, .061, Amber);
    }
    for (int s : {-1, 1})
    {
        Face f = Edge(g, s < 0 ? 3 : 4, 0, 3.414);
        f.Box(0, .011, 3.039, 1.851, .094, 1.32, Steel);
        f.Number(37 + variant, 0, .066, 3.054, .899, Ivory);
        f.Rod(V(-.982, -.449, 1.201), V(-.982, .147, 1.201), .178, Iron, 8);
        f.Rod(V(-.982, .146, 1.201), V(-.982, .146, .039), .174, Zinc, 8);
        f.Rod(V(-.982, .146, .874), V(-.982, .146, .937), .241, Rust, 8);
    }
}

static void Lookout(FGeo& g, int variant)
{
    C trim = variant % 2 ? C(82, 96, 98) : C(96, 105, 82);
    for (int part = 1; part <= 4; part++)
    {
        Face f = Edge(g, part, 1.542, 1.542);
        f.Box(-1.541, 0, -.045, .569, .569, 1.065, Plinth);
        f.Box(-1.541, 0, 3.301, .21, .21, 5.98, Steel);
        f.Box(-1.541, 0, .681, .314, .315, .54, Zinc);
        f.Box(0, 0, 3.291, 3.26, .196, .181, Steel);
        for (int k = 0; k < 2; k++)
        {
            double a = .744 + 2.58 * k, b = a + 2.579;
            for (int s : {-1, 1})
                f.Bar(V(-1.52 * s, .063 * s, a), V(1.52 * s, .063 * s, b), .102, .122, Zinc);
        }
        f.Box(0, .363, 6.837, 3.857, .065, .057, Amber);
        f.Box(0, .363, 6.412, 3.857, .065, .052, Amber);
        for (int i = 0; i < 4; i++)
            f.Box((i - 2) * .951, .363, 6.311, .062, .066, 1.203, Steel);
        f.Box(0, -.144, 6.333, 2.806, .102, 1.075, trim);
        f.Box(0, -.144, 6.877, 2.911, .178, .117, Iron);
        f.Box(-1.402, -.144, 7.383, .111, .111, 2.903, Steel);
        f.Box(0, -.144, 8.514, 2.899, .163, .464, trim);
        f.Box(0, -.144, 7.583, .064, .091, 1.622, Zinc);
        f.Box(0, .016, 8.687, 3.236, .138, .087, Zinc);
        for (int i = 0; i < 9; i++)
            f.Paint((i - 4) * .303, -.089, 6.333, .023, .942, Tone(trim, .774));
        if (part == 1)
        {
            for (int s : {-1, 1})
                f.Box(.32 * s, .513, 3.534, .076, .065, 6.682, Steel);
            for (int i = 0; i < 18; i++)
                f.Box(0, .513, .334 + .324 * i, .703, .066, .048, Zinc);
        }
        if (part == 2 || part == 4)
            f.Number(19 + variant, 0, -.072, 6.536, .427, Ivory);
    }
    g.Box(V(0, 0, 5.779), V(3.972, 3.972, .212), Steel);
    g.Box(V(0, 0, 8.795), V(3.518, 3.518, .16), Tone(trim, .828));
    for (int k = -5; k <= 5; k++)
        g.Box(V(k * .342, 0, 8.873), V(.042, 3.517, .058), Zinc);
    g.Tube(V(1.267, -1.269, 8.817), V(1.267, -1.269, 9.979), .057, Steel, 6);
    g.Tube(V(1.267, -1.269, 9.859), V(1.267, -1.269, 10.06), .102, RedLight, 8);
}

static void Debris(FGeo& g, int variant)
{
    FRandomStream r(4578 + variant);
    C colors[] = {Plinth, Grout, Crete, Dust, Rust, Tone(Crete, .691)};
    for (int i = 0; i < 94; i++)
    {
        double a = r.FRand() * 2 * PI, d = FMath::Sqrt(r.FRand());
        double size = (.07 + .443 * r.FRand()) * (1. - d * .456);
        double h = (1. - d) * .489;
        V p(cos(a) * d * 3.794, sin(a) * d * 2.638, h);
        g.Box(p, V(size * 2.443, size * 1.446, size + 1.28 * h), colors[r.RandRange(0, 5)],
              FRotator(r.FRandRange(-24., 23.), r.FRand() * 360, r.FRandRange(-27., 27.)));
    }
    for (int i = 0; i < 8; i++)
    {
        V a(r.FRandRange(-2., 2.), r.FRandRange(-1.59, 1.59), .041);
        V b = a + V(r.FRandRange(-1.41, 1.41), r.FRandRange(-.492, .613), r.FRandRange(.301, .738));
        g.Beam(a, b, .071, .103, i % 2 ? Steel : Wood);
    }
}

void Prop(FGeo& g, int type)
{
    int variant = type / 16;
    switch (type % 16)
    {
    case 0:
        SupplyCase(g, variant);
        break;
    case 1:
        Freight(g, variant);
        break;
    case 2:
        Divider(g, variant);
        break;
    case 3:
        Antenna(g);
        break;
    case 4:
        Beacon(g);
        break;
    case 5:
        Revetment(g, variant);
        break;
    case 6:
        Reservoir(g, variant);
        break;
    case 7:
        Lookout(g, variant);
        break;
    default:
        Debris(g, variant);
        break;
    }
}
} // namespace Sites
