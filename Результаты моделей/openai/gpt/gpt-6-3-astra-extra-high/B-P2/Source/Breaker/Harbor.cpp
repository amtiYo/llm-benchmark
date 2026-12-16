#include "Forge.h"

// The pier and boathouse use Z=0 as the finished walking surface. The road
// pieces abut at +/-5 metres. The remaining landmarks stand on local soil.
namespace Harbor
{
using V = FVector;
using C = FColor;
using R = FRotator;
static const V Z(0, 0, 1);
static const C Black(24, 27, 27), Tire(35, 34, 32), Iron(42, 50, 53, 175), Steel(79, 92, 98, 172),
    Zinc(137, 147, 145, 152), Sea(52, 85, 92, 185), Blue(59, 89, 102), Glass(32, 58, 66, 119), Cement(148, 145, 133),
    Base(101, 99, 93), Tar(58, 57, 51), Cedar(116, 88, 61), Teak(135, 116, 88), Rope(166, 141, 104),
    White(219, 216, 197), Yellow(217, 150, 44), Orange(181, 74, 37), Rust(122, 69, 46), Beacon(244, 49, 21, 0),
    Lens(241, 195, 115, 0);
static C Fade(C c, double factor)
{
    auto t = [&](uint8 ch) { return uint8(FMath::Clamp(int(ch * factor + .5), 0, 255)); };
    return C(t(c.R), t(c.G), t(c.B), c.A);
}

// A thin circular band on a chosen plane for tyres, life rings and cable.
static void Ring(FGeo& g, V center, V horizontal, V vertical, double radius, double thick, C c, int count,
                 bool banded = false)
{
    auto point = [&](int i)
    {
        double a = i * (2 * PI / count);
        return center + (horizontal * cos(a) + vertical * sin(a)) * radius;
    };
    for (int k = 0; k < count; k++)
    {
        C color = banded && (4 * k) % count == 0 ? White : c;
        V a = point(k), b = point(k + 1);
        V ext = (b - a) * .084;
        g.Beam(a - ext, b + ext, thick, thick, color);
    }
}

static void Stripe(FGeo& g, V p, V u, double length, double height, int marks, C base = Yellow)
{
    V lift = (Z ^ u) * .005;
    V rise = Z * height * .5;
    V a = u * (length * .5);
    g.Quad(p - a - rise, p - a + rise, p + a + rise, p + a - rise, base);
    double step = length / marks;
    for (int i = 0; i < marks; i++)
    {
        V q = p + u * ((i + .5 - .5 * marks) * step) + lift;
        V v = u * (step * .223);
        g.Quad(q - v * 2 - rise, q + rise, q + v * 2 + rise, q - rise, Black);
    }
}

static void Panel(FGeo& g, V p, V u, double w, double h, C c)
{
    V a = u * (w * .5), b = Z * (h * .5);
    g.Quad(p - a - b, p - a + b, p + a + b, p + a - b, c);
}
static void Warning(FGeo& g, V p, V u, double h)
{
    V n = Z ^ u;
    Panel(g, p, u, h * .827, h, White);
    Panel(g, p + n * .004 + Z * (h * .374), u, h * .781, h * .18, Orange);
    p += n * .009;
    g.Tri(p - u * (h * .296) - Z * (h * .147), p + Z * (h * .245), p + u * (h * .296) - Z * (h * .147), Yellow);
    Panel(g, p + n * .007 + Z * (h * .061), u, h * .057, h * .189, Black);
    Panel(g, p + n * .007 - Z * (h * .086), u, h * .067, h * .052, Black);
    for (int k = 0; k < 3; k++)
        Panel(g, p - Z * (h * (.249 + .069 * k)), u, h * (.615 - .076 * k), .029 * h, Iron);
}

static void Railing(FGeo& g, V a, V b, int spans, C c)
{
    for (int i = 0; i <= spans; i++)
    {
        V p = a + (b - a) * (double(i) / spans);
        g.Beam(p, p + Z * 1.013, .051, .056, c);
    }
    for (double h : {.521, 1.008})
        g.Beam(a + Z * h, b + Z * h, .049, .048, c);
}
static void Flat(FGeo& g, double x, double y, double z, double w, double d, C c)
{
    double l = x - .5 * w, r = x + .5 * w, a = y - .5 * d, b = y + .5 * d;
    g.Quad(V(l, a, z), V(r, a, z), V(r, b, z), V(l, b, z), c);
}

static void Wharf(FGeo& g)
{
    // Alternating wood boards lie in a concrete channel on twin stringers.
    FRandomStream r(614);
    g.Box(V(0, 0, -.222), V(17.998, 4.981, .274), Base);
    g.Box(V(0, 0, -.083), V(17.919, 4.512, .125), Tar);
    for (int i = 0; i < 72; i++)
    {
        double x = -8.875 + .25 * i;
        C board = Fade(Teak, r.FRandRange(.785, 1.086));
        Flat(g, x, 0, -.002, .239, 4.519, board);
        for (int s : {-1, 1})
        {
            Flat(g, x, s * 2.169, .002, .023, .023, Iron);
            Flat(g, x - .034, s * 2.169, .002, .021, .021, Zinc);
        }
        double y = r.FRandRange(-1.3, 1.3);
        Flat(g, x + .055, y, 0, .009, r.FRandRange(.29, 1.42), Fade(board, .746));
    }
    for (int s : {-1, 1})
    {
        g.Box(V(0, s * 2.375, -.119), V(17.999, .25, .238), Cement);
        g.Box(V(0, s * 1.789, -.527), V(17.931, .347, .424), Base);
        g.Box(V(0, s * 2.496, -.209), V(18, .071, .121), Iron);
        for (int i = 0; i < 5; i++)
        {
            double x = (i - 2) * 4.27;
            V p(x, s * 1.792, 0);
            g.Tube(p - Z * 8.01, p - Z * .431, .332, Base, 9, .294);
            g.Tube(p - Z * 2.135, p - Z * 1.101, .343, Fade(Tar, .839), 9, .328);
            g.Tube(p - Z * .995, p - Z * .578, .353, Cement, 9);
            g.Box(V(x, s * 2.511, -.524), V(.213, .193, .987), Cedar);
            V f(x, s * 2.666, -.68);
            // Fender tyres are tied to the rubbing strake.
            Ring(g, f, V(1, 0, 0), Z, .321, .132, Tire, 12);
            g.Beam(f + Z * .276, V(x, s * 2.469, -.074), .059, .063, Rope);
            if (i % 2 == 0)
            {
                V pad(x, s * 2.329, .039);
                g.Box(pad, V(.647, .291, .081), Steel);
                for (int sign : {-1, 1})
                {
                    V post = pad + V(.192 * sign, 0, 0);
                    g.Tube(post, post + Z * .302, .075, Iron, 7, .097);
                    g.Tube(post + Z * .266, post + Z * .337, .131, Yellow, 8);
                }
            }
        }
        // Open access at the seaward end for embarkation.
        Railing(g, V(-8.993, s * 2.427, .006), V(-4.787, s * 2.427, .006), 3, Zinc);
        Railing(g, V(-3.719, s * 2.427, .006), V(-.652, s * 2.427, .006), 2, Zinc);
        for (int k = 0; k < 9; k++)
            Flat(g, -8. + k * 2, s * 2.087, .004, 1.116, .065, Yellow);
        double x = 7.15, y = 2.634 * s;
        for (int sign : {-1, 1})
        {
            V lip(x + sign * .318, y, .531);
            g.Tube(lip - Z * 2.989, lip, .032, Zinc, 6);
            g.Tube(lip, lip - V(0, .348 * s, 0), .033, Zinc, 6);
            g.Tube(lip - V(0, .348 * s, 0), lip - V(0, .348 * s, .537), .034, Zinc, 6);
        }
        for (int j = 0; j < 7; j++)
            g.Box(V(x, y, -.211 - .341 * j), V(.652, .071, .059), Zinc);
        V pole(8.617, s * 1.995, .011);
        g.Tube(pole, pole + Z * 1.079, .088, Iron, 8);
        g.Tube(pole + Z * .932, pole + Z * 1.156, .128, s > 0 ? Beacon : C(58, 216, 151, 0), 8);
        g.Tube(pole + Z * 1.151, pole + Z * 1.266, .151, Steel, 8, .079);
    }
    for (int i = 0; i < 5; i++)
        g.Box(V((i - 2) * 4.27, 0, -.51), V(.475, 4.696, .329), Base);
    g.Box(V(8.948, 0, -.039), V(.105, 4.994, .087), Iron);
    g.Box(V(-8.948, 0, -.039), V(.105, 4.994, .087), Iron);
    Stripe(g, V(9.004, 0, -.194), V(0, -1, 0), 4.931, .172, 14);
    V u(1, 0, 0);
    Ring(g, V(-4.239, 2.388, .668), u, Z, .324, .125, Orange, 16, true);
    g.Box(V(-4.239, 2.449, .553), V(.089, .078, 1.094), Steel);
    for (int i = 0; i < 3; i++)
        Ring(g, V(-1.612, 1.843, .042 + .038 * i), u, V(0, 1, 0), .304 - .03 * i, .044, Rope, 12);
}

static void Crane(FGeo& g)
{
    C paint(181, 126, 49, 205);
    C frame(109, 83, 56);
    auto mast = [&](double z, double h, double radius, C c, double top = -1.)
    { g.Tube(Z * z, Z * (z + h), radius, c, 18, top); };
    mast(-1.1, 1.409, 2.117, Base);
    mast(.307, .281, 1.944, Cement);
    mast(.578, 6.23, 1.859, Blue, 1.081);
    mast(.552, .342, 1.912, Iron);
    mast(2.612, .229, 1.611, White, 1.592);
    mast(6.798, .446, 1.212, Steel, 1.731);
    mast(7.218, .428, 1.783, Iron);
    mast(7.433, .072, 1.801, Yellow);
    for (int j = 0; j < 12; j++)
    {
        double a = j * PI / 6.;
        V d(cos(a), sin(a), 0), u = d ^ Z;
        g.Beam(d * 1.862 + Z * .908, d * 1.11 + Z * 6.817, .126, .112, Sea);
        g.Tri(d * 1.952 + Z * .919, d * 1.637 + Z * 2.457, d * 1.685 + Z * .919, Steel);
        g.Box(d * 1.359 + Z * 7.689, V(.533, .188, .392), Iron, R(0, j * 30, 0));
        if (j == 6)
            Warning(g, d * 1.836 + Z * 1.871, u, .849);
    }
    g.Box(V(-.689, 0, 7.982), V(6.768, 4.509, .417), Sea);
    g.Box(V(-.689, 0, 8.192), V(6.861, 4.594, .123), Steel);
    // Motor enclosure and louvred service panels on the counterweight.
    g.Box(V(-2.127, 0, 9.575), V(3.463, 3.376, 2.724), paint);
    g.Box(V(-2.131, 0, 10.971), V(3.609, 3.569, .154), frame);
    g.Box(V(-3.521, 0, 9.265), V(1.121, 3.529, 1.956), Sea);
    Stripe(g, V(-4.086, 0, 9.182), V(0, 1, 0), 3.447, .415, 8);
    for (int s : {-1, 1})
    {
        V x(1. * s, 0, 0), y(0, 1. * s, 0);
        Railing(g, V(-3.982, s * 2.183, 8.239), V(2.647, s * 2.183, 8.239), 5, Yellow);
        g.Box(V(-1.765, s * 1.688, 9.713), V(1.81, .06, 1.116), Iron);
        for (int i = 0; i < 9; i++)
            g.Box(V(-1.765, s * 1.772, 9.236 + i * .117), V(1.757, .133, .05), Zinc, R(0, 0, s * 24));
        g.Box(V(1.832, s * 1.11, 9.061), V(.736, .277, 1.686), frame);
        g.Tube(V(1.835, s * .953, 9.775), V(1.835, s * 1.229, 9.775), .386, Steel, 12);
        g.Tube(V(1.835, s * 1.216, 9.775), V(1.835, s * 1.301, 9.775), .213, Iron, 10);
        // A-frame, boom suspension and sheave housings.
        g.Beam(V(-3.029, s * 1.426, 10.861), V(-1.086, s * .858, 16.184), .175, .183, paint);
        g.Beam(V(.518, s * 1.192, 8.356), V(-1.086, s * .858, 16.184), .195, .191, paint);
        g.Beam(V(-1.086, s * .858, 16.171), V(14.667, s * .341, 17.716), .062, .056, Iron);
        g.Beam(V(-1.086, s * .858, 16.171), V(10.301, s * .537, 15.596), .044, .051, Iron);
        g.Beam(V(-1.086, s * .858, 16.171), V(-3.651, s * 1.092, 11.096), .046, .047, Iron);
        g.Tube(y * .36 + V(-1.086, 0, 16.171), y * .995 + V(-1.086, 0, 16.171), .361, Steel, 12);
        Warning(g, V(-.689, s * 1.696, 8.786) + x * .018, x, .465);
    }
    Railing(g, V(-4.009, -2.16, 8.225), V(-4.009, 2.16, 8.225), 3, Yellow);
    g.Beam(V(-1.085, -.908, 16.168), V(-1.085, .908, 16.168), .17, .179, paint);
    g.Tube(V(-1.086, 0, 16.206), V(-1.086, 0, 16.679), .102, Beacon, 7);
    g.Tube(V(-2.281, -.807, 10.981), V(-2.281, -.807, 11.913), .146, Steel, 9);
    g.Tube(V(-2.281, -.807, 11.851), V(-2.281, -.807, 12.085), .239, Iron, 9, .091);
    for (int j = 0; j < 8; j++)
    {
        double h = 11.369 + j * .587;
        double t = (h - 8.356) / (16.184 - 8.356);
        g.Box(V(.518 - 1.604 * t, 0, h), V(.074, 2 * (1.192 - .334 * t), .058), frame);
    }
    // Offset steel cab. Its front glazing slopes toward the water.
    V cab(.604, -1.92, 9.74);
    g.Box(cab, V(1.981, 1.303, 2.639), paint);
    g.Box(cab + Z * .111, V(2.041, 1.362, 1.846), Glass);
    g.Box(cab + Z * 1.338, V(2.248, 1.477, .123), Steel);
    for (int i : {-1, 1})
        for (int j : {-1, 1})
            g.Box(cab + V(i * .981, j * .639, .145), V(.106, .102, 2.032), paint);
    g.Box(cab + Z * .141, V(.059, 1.396, 1.939), Iron);
    g.Box(cab + Z * .629, V(2.066, 1.396, .061), Iron);
    g.Box(cab + V(1.091, 0, -.978), V(.193, .83, .116), Lens);
    // Tapered open truss rather than a solid beam.
    auto edge = [](int i, int s, int top)
    {
        double t = i / 10.;
        return V(1.822 + t * 13.486, s * (.959 - .638 * t), 9.754 + t * 7.415 + top * (1.413 - .756 * t));
    };
    for (int i = 0; i < 10; i++)
    {
        C c = i >= 8 ? Orange : paint;
        for (int s : {-1, 1})
        {
            for (int j = 0; j < 2; j++)
                g.Beam(edge(i, s, j), edge(i + 1, s, j), .152, .152, c);
            g.Beam(edge(i, s, 0), edge(i, s, 1), .101, .099, c);
            g.Beam(edge(i, s, i % 2), edge(i + 1, s, (i + 1) % 2), .088, .097, c);
        }
        g.Beam(edge(i, -1, 1), edge(i, 1, 1), .111, .087, c);
        g.Beam(edge(i, -1, 0), edge(i, 1, 0), .128, .128, c);
        g.Beam(edge(i, -1, 0), edge(i + 1, 1, 0), .087, .075, frame);
    }
    V nose(15.264, 0, 17.522);
    g.Tube(nose - V(0, .426, 0), nose + V(0, .426, 0), .407, Steel, 12);
    g.Box(nose + Z * .479, V(.14, .14, .181), Beacon);
    for (int s : {-1, 1})
        g.Beam(nose + V(0, s * .188, 0), V(15.264, s * .188, 9.625), .044, .04, Iron);
    g.Box(V(15.264, 0, 9.488), V(.611, .629, .643), Yellow);
    for (int s : {-1, 1})
        Stripe(g, V(15.264, s * .319, 9.492), V(1. * s, 0, 0), .59, .374, 3);
    for (int i = 0; i < 7; i++)
    {
        double a = PI * .5 + i * .614;
        auto hook = [](double t) { return V(15.266 + .308 * cos(t), 0, 8.918 + .309 * sin(t)); };
        g.Beam(hook(a), hook(a + .641), .108, .109, Iron);
    }
    for (int i : {-1, 1})
        g.Tube(V(-1.973, i * .337, .512), V(-1.973, i * .337, 7.824), .046, Yellow, 6);
    for (int i = 0; i < 20; i++)
        g.Box(V(-1.973, 0, .619 + .36 * i), V(.064, .656, .049), Zinc);
}

static void Boathouse(FGeo& g)
{
    C cladding(124, 67, 48), faded(151, 88, 64), trim(174, 167, 140);
    FRandomStream r(6145);
    g.Box(V(0, 0, -.183), V(20.081, 8.084, .364), Base);
    for (int i = 0; i < 32; i++)
        Flat(g, 0, (i - 15.5) * .25, .002, 19.984, .242, Fade(Teak, r.FRandRange(.748, .993)));
    for (int k = -2; k <= 2; k++)
    {
        double x = k * 4.729;
        for (int i = -1; i <= 1; i++)
        {
            V pile(x, i * 3.667, -.245);
            g.Tube(pile - Z * 8.01, pile, .276, Cedar, 8);
            g.Tube(pile - Z * 1.527, pile - Z * .964, .293, Tar, 8);
        }
        g.Box(V(x, 0, -.409), V(.424, 7.931, .32), Cedar);
        g.Box(V(x, 0, 3.669), V(.179, 7.96, .21), Iron);
        for (int s : {-1, 1})
        {
            g.Box(V(x, s * 3.716, 1.854), V(.171, .125, 3.701), Steel);
            g.Beam(V(x, s * 3.714, 2.846), V(x, s * 2.888, 3.64), .106, .108, Steel);
        }
        g.Box(V(x, 0, 3.552), V(.238, 1.521, .084), Steel);
        g.Box(V(x, 0, 3.507), V(.139, 1.432, .027), Lens);
    }
    for (int s : {-1, 1})
    {
        V u(1. * s, 0, 0);
        g.Box(V(0, 3.894 * s, 1.901), V(19.997, .22, 3.8), cladding);
        g.Box(V(0, 4.004 * s, .289), V(20.068, .064, .576), Cedar);
        g.Box(V(0, 3.768 * s, .307), V(19.738, .073, .331), Base);
        g.Box(V(0, s * 4.037, 3.477), V(20.199, .091, .224), trim);
        for (int i = -27; i <= 27; i++)
        {
            V p(i * .361, s * 4.014, 1.966);
            Panel(g, p, u, .351, 2.779, Fade(cladding, r.FRandRange(.812, 1.139)));
            Panel(g, p - u * .163 + V(0, s * .005, 0), u, .018, 2.773, Fade(faded, 1.171));
            if (i % 8 == 0)
                g.Box(V(i * .361, s * 3.765, 1.934), V(.116, .115, 3.764), Cedar);
        }
        for (int j = -2; j <= 2; j++)
        {
            double x = j * 3.896;
            g.Box(V(x, 4.066 * s, 2.156), V(2.53, .152, 1.419), trim);
            Panel(g, V(x, 4.146 * s, 2.152), u, 2.332, 1.215, Glass);
            for (int i = -1; i <= 1; i++)
                g.Box(V(x + i * .582, s * 4.162, 2.156), V(.047, .036, 1.278), Steel);
            g.Box(V(x, 4.163 * s, 2.25), V(2.334, .041, .046), Zinc);
            g.Box(V(x, 4.186 * s, 1.411), V(2.842, .208, .127), trim);
            g.Box(V(x, 4.159 * s, 2.931), V(2.866, .398, .099), Iron, R(0, 0, s * 16));
            g.Box(V(x, 3.781 * s, 2.156), V(2.524, .044, 1.427), Cedar);
            Panel(g, V(x, 3.753 * s, 2.156), -u, 2.317, 1.226, Sea);
            for (int i = -1; i <= 1; i++)
                g.Box(V(x + i * .582, s * 3.741, 2.156), V(.048, .049, 1.231), Steel);
            if ((j + 2) % 2 == 0)
            {
                g.Box(V(x, s * 3.621, .983), V(2.992, .298, .137), Teak);
                g.Box(V(x, s * 3.632, .457), V(2.789, .241, .91), Cedar);
                for (int d = -1; d <= 1; d++)
                {
                    double a = x + d * .901;
                    Panel(g, V(a, 3.505 * s, .492), -u, .803, .697, Steel);
                    g.Box(V(a, 3.487 * s, .739), V(.337, .045, .046), Zinc);
                    g.Box(V(a, 3.624 * s, 1.169), V(.431, .214, .296), d == 0 ? Rust : Blue);
                }
            }
        }
        // Open gable ends and a sliding industrial door parked on its rail.
        for (int side : {-1, 1})
        {
            g.Box(V(s * 9.888, side * 2.892, 1.901), V(.22, 1.784, 3.799), cladding);
            g.Box(V(s * 10.057, side * 3.058, 1.574), V(.126, 1.774, 3.111), Sea);
            for (int k = -3; k <= 3; k++)
                g.Box(V(s * 10.122, side * 3.058 + .236 * k, 1.58), V(.038, .054, 3.001), Blue);
            g.Box(V(s * 10.142, side * 2.317, 1.31), V(.069, .056, .524), Zinc);
            g.Box(V(s * 9.918, side * 2.077, 1.614), V(.426, .197, 3.229), trim);
            g.Box(V(s * 9.922, side * 3.972, 1.916), V(.267, .276, 3.834), Cedar);
            g.Beam(V(s * 10.041, side * 4.26, 3.741), V(s * 10.041, 0, 4.686), .147, .167, trim);
        }
        g.Box(V(s * 9.887, 0, 3.454), V(.221, 4.044, .719), cladding);
        g.Box(V(s * 10.094, 0, 3.167), V(.201, 7.91, .121), Iron);
        g.Tri(V(s * 9.986, s * 4, 3.795), V(s * 9.986, 0, 4.683), V(s * 9.986, -4 * s, 3.795), cladding);
        g.Box(V(s * 10.031, 0, 3.98), V(.106, 1.62, .556), Iron);
        for (int k = 0; k < 4; k++)
            g.Box(V(s * 10.131, 0, 3.789 + .117 * k), V(.145, 1.519, .052), Zinc, R(-s * 19, 0, 0));
        g.Box(V(s * 10.147, 0, 3.412), V(.269, 1.047, .122), Steel);
        g.Box(V(s * 10.216, 0, 3.374), V(.154, .984, .058), Lens);
        Ring(g, V(s * 10.263, s * 3.083, 1.771), V(0, 1, 0), Z, .465, .156, Orange, 16, true);
        Warning(g, V(s * 10.152, -s * 3.113, 1.744), V(0, -1. * s, 0), .911);
        // Long, weathered zinc roof with standing seams and gutter pipes.
        g.Box(V(0, 2.153 * s, 4.198), V(20.562, 4.461, .149), Steel, R(0, 0, 12.37 * s));
        for (int i = -17; i <= 17; i++)
            g.Beam(V(i * .596, 0, 4.781), V(i * .596, s * 4.347, 3.826), .057, .069, Zinc);
        g.Box(V(0, s * 4.345, 3.732), V(20.648, .168, .192), Iron);
        g.Tube(V(9.594, s * 4.135, -.716), V(9.594, s * 4.135, 3.803), .079, Zinc, 8);
    }
    g.Tube(V(-10.31, 0, 4.724), V(10.31, 0, 4.724), .127, Zinc, 8);
}

static void Street(FGeo& g)
{
    C asphalt(71, 73, 71), line(187, 179, 156);
    g.Box(V(0, 0, -.091), V(10, 7.013, .181), asphalt);
    for (int s : {-1, 1})
    {
        double y = s * 3.416;
        g.Box(V(0, s * 4.075, -.113), V(10, 1.151, .451), Base);
        g.Box(V(0, s * 3.554, .057), V(10, .176, .141), Cement);
        Flat(g, 0, s * 3.132, .003, 10., .082, line);
        Flat(g, 0, y, .003, 10., .114, Fade(asphalt, .708));
        Flat(g, 0, s * 1.041, .001, 10., .313, Fade(asphalt, .921));
        Flat(g, 0, s * 2.351, .001, 10., .251, Fade(asphalt, .92));
        for (int i = -2; i <= 2; i++)
        {
            Flat(g, i * 2, s * 4.141, .119, 1.981, .979, Fade(Cement, .873 + .019 * i * s));
            Flat(g, i * 2, s * 3.553, .13, .013, .157, Base);
        }
        Flat(g, 3 * s, y - s * .058, .006, .814, .188, Iron);
        for (int i = -4; i <= 4; i++)
            Flat(g, 3 * s + i * .078, y - s * .058, .009, .035, .149, Zinc);
        Flat(g, 2.5 * s, 0, .005, 2.664, .102, White);
        for (int i = -1; i <= 1; i++)
            Flat(g, 2.5 * s + .677 * i, 0, .007, .051, .097, Base);
    }
}

static void Pole(FGeo& g)
{
    g.Tube(V(0, 0, -.614), Z * 9.394, .166, Cement, 9, .094);
    g.Tube(Z * .041, Z * .766, .186, Base, 9, .177);
    g.Tube(Z * .761, Z * 1.66, .176, Iron, 9, .169);
    for (int k = 0; k < 3; k++)
        g.Tube(Z * (.779 + .303 * k), Z * (.917 + .303 * k), .182, Yellow, 9, .178);
    g.Box(V(-.171, 0, 8.826), V(.167, 2.458, .165), Cedar);
    for (int s : {-1, 1})
    {
        g.Beam(V(-.112, 0, 7.984), V(-.211, .942 * s, 8.806), .05, .055, Zinc);
        for (int k = 0; k < 2; k++)
        {
            V p(-.168, s * (.467 + .612 * k), 8.908);
            g.Tube(p, p + Z * .38, .026, Steel, 5);
            for (int j = 0; j < 3; j++)
                g.Tube(p + Z * (.094 + j * .095), p + Z * (.19 + j * .095), .084, Sea, 6, .047);
        }
    }
    g.Box(V(.163, 0, 2.196), V(.238, .417, .641), Steel);
    Warning(g, V(.287, 0, 2.243), V(0, -1, 0), .342);
    g.Tube(V(.161, .061, 2.442), V(.138, .061, 6.917), .019, Iron, 5);
    g.Tube(Z * 6.736, V(0, -.604, 7.363), .052, Zinc, 6);
    g.Tube(V(0, -.604, 7.363), V(0, -1.799, 7.363), .048, Zinc, 6);
    g.Box(V(0, -1.982, 7.319), V(.343, .716, .183), Steel);
    g.Box(V(0, -1.982, 7.221), V(.312, .641, .051), Lens);
}

static void Station(FGeo& g)
{
    C enamel(82, 103, 103, 199);
    g.Box(V(0, 0, -.156), V(5.11, 5.096, .771), Base);
    g.Box(V(0, 0, .273), V(4.884, 4.884, .147), Cement);
    g.Box(V(0, 0, 1.417), V(3.612, 4.358, 2.108), enamel);
    g.Box(V(0, 0, 2.498), V(3.71, 4.472, .126), Steel);
    for (int s : {-1, 1})
    {
        g.Box(V(0, 2.241 * s, 1.416), V(3.331, .142, 1.874), Iron);
        for (int i = -1; i <= 1; i++)
        {
            double x = i * 1.061;
            g.Box(V(x, s * 2.321, 1.416), V(1.02, .049, 1.794), Zinc);
            for (int j = 0; j < 5; j++)
                Panel(g, V(x, s * 2.349, .723 + .066 * j), V(1. * s, 0, 0), .727, .036, Steel);
            g.Box(V(x - .392, s * 2.378, 1.644), V(.044, .07, .29), Iron);
            Warning(g, V(x, s * 2.352, 1.726), V(1. * s, 0, 0), .492);
        }
        for (int j = -9; j <= 9; j++)
            g.Box(V(s * 2.048, j * .211, 1.438), V(.529, .077, 1.534), Fade(enamel, 1.091));
        for (int j : {-1, 1})
            g.Box(V(s * 2.196, 0, 1.436 + .713 * j), V(.13, 4.046, .111), Iron);
        V p(s * .993, 0, 2.547);
        g.Tube(p - V(0, 1.903, 0), p + V(0, 1.903, 0), .274, Zinc, 12);
        for (int i = -1; i <= 1; i++)
        {
            V a = p + V(0, i * 1.208, .241);
            g.Tube(a, a + Z * .838, .074, Rust, 7);
            for (int j = 0; j < 5; j++)
                g.Tube(a + Z * (j * .125), a + Z * (j * .125 + .108), .192, C(93, 56, 39, 137), 8, .081);
            g.Tube(a + Z * .786, a + Z * .891, .111, Zinc, 7);
            if (s > 0)
                g.Beam(a + Z * .831, V(-.993 * s, i * 1.208, 3.62), .041, .048, Steel);
        }
        Stripe(g, V(0, s * 2.454, .268), V(1. * s, 0, 0), 4.733, .124, 11);
    }
}

static void Wreck(FGeo& g)
{
    C charred(40, 39, 35), oxide(99, 64, 44), ash(87, 86, 79), burnt(68, 53, 42);
    FRandomStream r(47493);
    // Flatbed pickup with collapsed suspension, a twisted hood and an
    // exposed cabin. Variations in the finish trace old heat damage.
    g.Box(V(-.033, 0, .343), V(5.081, 1.606, .241), Iron);
    g.Box(V(-.159, 0, .582), V(4.677, 1.819, .334), charred);
    for (double x : {-1.678, 1.752})
    {
        g.Tube(V(x, -1.088, .382), V(x, 1.088, .382), .097, Iron, 7);
        for (int s : {-1, 1})
        {
            V center(x, .966 * s, .389);
            C rubber = (s < 0 && x > 0) ? charred : Tire;
            g.Tube(center - V(0, .134, 0), center + V(0, .134, 0), .414, rubber, 16);
            V face = center + V(0, s * .139, 0);
            g.Tube(face - V(0, s * .076, 0), face, .241, ash, 14);
            g.Tube(face, face + V(0, s * .031, 0), .182, Iron, 12);
            g.Tube(face, face + V(0, s * .061, 0), .082, burnt, 8);
            for (int j = 0; j < 7; j++)
            {
                double a = j * 2 * PI / 7;
                V q = face + V(.126 * cos(a), .037 * s, .126 * sin(a));
                Panel(g, q, V(1. * s, 0, 0), .055, .052, Black);
            }
            // Segmented outer lip of each wheel arch.
            for (int i = 0; i < 6; i++)
            {
                auto p = [&](int k)
                {
                    double a = k * PI / 6.;
                    return center + V(.498 * cos(a), s * .055, .514 * sin(a));
                };
                g.Beam(p(i), p(i + 1), .213, .093, i % 2 ? oxide : burnt);
            }
        }
    }
    // Cargo deck, ribs, deformed side panels, and scorched rear lights.
    g.Box(V(-1.526, 0, .822), V(2.223, 2.067, .157), burnt);
    for (int k = -4; k <= 4; k++)
        g.Box(V(-1.537, .193 * k, .909), V(2.118, .082, .068), charred);
    g.Box(V(-2.586, 0, 1.193), V(.113, 2.092, .571), oxide, R(6, 0, 0));
    g.Box(V(-2.685, .038, .586), V(.157, 2.139, .162), ash, R(0, 0, -3.3));
    g.Box(V(-2.652, 0, 1.278), V(.112, .316, .073), Black);
    for (int s : {-1, 1})
    {
        V u(1. * s, 0, 0);
        g.Box(V(-1.479, s * .992, 1.141), V(2.124, .116, .536), burnt, R(2.273 * s, 0, 0));
        g.Box(V(-1.479, s * .996, 1.408), V(2.154, .159, .071), oxide, R(2.273 * s, 0, 0));
        g.Box(V(-2.484, s * .966, .717), V(.275, .161, .847), oxide);
        g.Box(V(-2.639, s * .966, .851), V(.051, .154, .312), C(73, 35, 29));
        for (int j = 0; j < 5; j++)
            g.Box(V(-.664 - .412 * j, s * 1.058, 1.124), V(.067, .041, .379), oxide);
        // Stripped door frames, beltline, seat and headrest.
        g.Box(V(.134, s * .941, .799), V(1.807, .123, .677), oxide);
        g.Box(V(.174, s * .954, .506), V(2.109, .191, .17), charred);
        g.Box(V(.22, s * 1.001, 1.112), V(1.641, .134, .072), ash);
        g.Box(V(-.248, s * 1.033, .969), V(.231, .036, .057), Black);
        g.Beam(V(-.485, s * .988, 1.089), V(-.423, s * .874, 1.869), .107, .145, charred);
        g.Beam(V(1.073, s * .978, 1.091), V(.67, s * .844, 1.864), .084, .089, burnt);
        g.Beam(V(-.425, s * .872, 1.853), V(.687, s * .844, 1.86), .077, .097, ash);
        g.Box(V(.059, s * .451, 1.186), V(.166, .546, .671), charred, R(14, 0, 0));
        g.Box(V(-.033, s * .451, 1.594), V(.167, .346, .182), Black, R(14, 0, 0));
        g.Box(V(.351, s * .442, .836), V(.558, .614, .158), Iron);
        g.Beam(V(.888, s * .987, 1.109), V(.832, s * 1.177, 1.263), .05, .072, Iron);
        g.Box(V(.841, s * 1.177, 1.268), V(.087, .176, .129), charred);
        Panel(g, V(1.045, s * 1.015, .715), u, .254, .533, ash);
        g.Box(V(1.832, s * .948, .937), V(1.686, .193, .196), oxide, R(-7, 0, 0));
        g.Box(V(2.392, s * .96, .625), V(.344, .189, .481), charred, R(4, 0, 1.4 * s));
        // Ash flakes follow the faces of the burnt panels.
        for (int k = 0; k < 21; k++)
        {
            double x = r.FRandRange(-.433, .973), z = r.FRandRange(.674, 1.027);
            V p(x, s * 1.007, z);
            g.Tri(p - u * .059, p + Z * r.FRandRange(.019, .106), p + u * r.FRandRange(.059, .16),
                  k % 3 ? burnt : ash);
        }
    }
    g.Box(V(.099, 0, 1.877), V(1.183, 1.826, .081), burnt, R(-1.47, 0, 1.891));
    for (int i = -2; i <= 2; i++)
        g.Beam(V(-.451, i * .314, 1.934), V(.596, i * .314, 1.909), .051, .022, oxide);
    g.Box(V(-.428, 0, 1.081), V(.126, 1.854, .573), charred);
    g.Box(V(.977, 0, 1.102), V(.329, 1.827, .201), Iron);
    g.Box(V(1.836, 0, .786), V(1.332, 1.728, .451), Black);
    for (int i = -3; i <= 3; i++)
    {
        V a(1.062, i * .271, 1.198);
        V b(1.891 + r.FRandRange(-.056, .056), i * .265, 1.057 + r.FRandRange(-.176, .126));
        V c(2.59, i * .276, .961 + .079 * sin(i * 3.721));
        g.Beam(a, b, .284, .064, i % 2 ? burnt : oxide);
        g.Beam(b, c, .286, .066, i % 3 ? charred : burnt);
    }
    g.Box(V(2.543, 0, .729), V(.111, 1.881, .563), Black);
    for (int i = -5; i <= 5; i++)
        g.Box(V(2.603, i * .092, .725), V(.062, .04, .329), ash, R(15 * sin(i), 0, 3.8 * i));
    g.Box(V(2.626, .038, .46), V(.18, 2.184, .176), burnt, R(0, 1.812, -2.671));
    for (int s : {-1, 1})
    {
        g.Box(V(2.629, .769 * s, .801), V(.077, .298, .186), s == 1 ? Steel : ash);
        g.Box(V(2.671, .767 * s, .806), V(.029, .231, .137), s == 1 ? Black : C(103, 96, 79));
    }
}

static void Pavilion(FGeo& g)
{
    C canvas(96, 101, 74), seams(75, 77, 57), patch(113, 111, 85);
    FRandomStream r(7161);
    // Rubberised floor and modular duckboards down the middle aisle.
    g.Box(V(0, 0, -.055), V(8.017, 6.019, .111), Tar);
    for (int k = 0; k < 21; k++)
    {
        double x = (k - 10) * .375;
        Flat(g, x, 0, .011, .361, 1.988, Fade(Teak, r.FRandRange(.675, .894)));
        for (int s : {-1, 1})
            Flat(g, x, .878 * s, .017, .024, .024, Iron);
    }
    g.Tube(V(-4.046, 0, 3.464), V(4.046, 0, 3.464), .062, seams, 7);
    for (int s : {-1, 1})
    {
        V u(1. * s, 0, 0), n(0, 1. * s, 0);
        for (int i = 0; i < 8; i++)
        {
            double l = i - 4., a = l + .5, b = l + 1.;
            C tone = Fade(canvas, r.FRandRange(.91, 1.094));
            // Creased canvas, pulled taut where a fabric panel meets a rib.
            auto wall = [&](double x, double y, double z) { return V(x, y * s, z); };
            V p = wall(l, 3., .014), q = wall(a, 2.979, .054), e = wall(b, 3., .014);
            V top = wall(l, 3., 2.46), mid = wall(a, 2.978, 2.394), end = wall(b, 3., 2.46);
            g.Quad(p, top, mid, q, tone);
            g.Quad(q, mid, end, e, Fade(tone, .963));
            g.Quad(top, wall(l, 0, 3.493), wall(a, 0, 3.491), mid, Fade(tone, 1.037));
            g.Quad(mid, wall(a, 0, 3.491), wall(b, 0, 3.493), end, tone);
            g.Beam(top, wall(l, 0, 3.501), .048, .043, seams);
            g.Beam(p, top, .046, .039, seams);
            if (i % 2 == 1)
            {
                g.Tube(V(a, s * 3.025, 1.991), V(b, s * 3.025, 1.991), .067, seams, 7);
                g.Tube(V(l, s * 3.025, 1.991), V(a, s * 3.025, 1.991), .067, seams, 7);
                g.Box(V(a, s * 2.995, 1.612), V(.832, .066, .661), seams);
                for (int sign : {-1, 1})
                {
                    Panel(g, V(a, (2.998 + sign * .046) * s, 1.617), u * sign, .732, .551, Glass);
                    for (int k = -1; k <= 1; k++)
                        Panel(g, V(a + .18 * k, (2.998 + sign * .053) * s, 1.617), u * sign, .036, .56, Iron);
                    Panel(g, V(a, (2.998 + sign * .053) * s, 1.617), u * sign, .73, .027, Iron);
                }
            }
        }
        g.Box(V(0, s * 2.986, .174), V(8.038, .117, .353), seams);
        g.Box(V(0, s * 2.991, 2.391), V(8.191, .094, .12), patch);
        for (int k = 0; k <= 4; k++)
        {
            double x = k * 2. - 4.;
            V corner(x, s * 2.894, 2.382);
            g.Tube(V(x, s * 2.894, .021), corner, .054, Steel, 6);
            g.Tube(corner, V(x, 0, 3.41), .054, Steel, 6);
            g.Beam(corner - Z * .486, V(x, s * 2.302, 2.614), .042, .045, Zinc);
            V stake(x, s * 3.438, .087);
            g.Tube(stake - Z * .252, stake + Z * .143, .043, Iron, 5);
            g.Beam(stake, V(x, s * 3.032, 2.381), .019, .019, Rope);
            g.Box(V(x, s * 3.072, 2.389), V(.133, .087, .234), seams);
        }
        // Open end bay, with fabric rolled back against each jamb.
        for (int j : {-1, 1})
        {
            g.Box(V(s * 3.982, j * 2.009, 1.223), V(.062, 1.977, 2.487), canvas);
            g.Tube(V(s * 4.039, j * 1.071, .019), V(s * 4.039, j * 1.071, 2.291), .132, patch, 8);
            for (double h : {.473, 1.673})
                g.Tube(V(s * 4.039, j * 1.071, h), V(s * 4.039, j * 1.071, h + .083), .139, seams, 8);
            g.Box(V(s * 3.987, j * 2.941, 1.23), V(.14, .155, 2.441), seams);
            g.Beam(V(s * 4.029, j * 2.997, 2.457), V(s * 4.029, 0, 3.501), .071, .074, seams);
            g.Beam(V(s * 4.029, j * 2.946, .091), V(s * 4.029, j * 1.24, 2.383), .051, .047, seams);
        }
        g.Box(V(s * 3.983, 0, 2.337), V(.099, 2.176, .264), canvas);
        g.Tri(V(s * 3.994, s * 3.012, 2.443), V(s * 3.994, 0, 3.492), V(s * 3.994, -s * 3.012, 2.443), canvas);
        g.Tube(V(s * 4.038, -1.081, 2.284), V(s * 4.038, 1.081, 2.284), .108, patch, 8);
        V end(4.04 * s, 0, 2.73);
        Panel(g, end, -n, 1.382, .311, seams);
        for (int i = -1; i <= 1; i++)
        {
            V q = end + u * .009 + n * (i * .283);
            g.Quad(q - n * .121 - Z * .113, q + n * .016 + Z * .116, q + n * .117 + Z * .116, q - n * .024 - Z * .113,
                   White);
        }
        // Fold-down work surfaces stay close to the tent fabric.
        g.Box(V(0, s * 2.801, .928), V(3.664, .272, .091), Cedar);
        for (int i : {-1, 1})
        {
            g.Box(V(1.714 * i, s * 2.827, .461), V(.083, .166, .921), Iron);
            g.Box(V(1.297 * i, s * 2.821, 1.124), V(.697, .223, .326), Steel);
            g.Box(V(1.297 * i, s * 2.821, 1.296), V(.721, .259, .061), Iron);
            for (int j : {-1, 1})
                g.Box(V(1.297 * i + .224 * j, s * 2.692, 1.126), V(.052, .054, .309), Zinc);
        }
        g.Box(V(s * 1.918, 0, 3.08), V(.987, .21, .122), Steel);
        g.Box(V(s * 1.918, 0, 3.003), V(.872, .151, .062), Lens);
        for (int j : {-1, 1})
            g.Beam(V(s * 1.918 + .322 * j, 0, 3.091), V(s * 1.918 + .322 * j, 0, 3.474), .026, .026, Iron);
    }
}

void Prop(FGeo& g, int type)
{
    switch (type)
    {
    case 0:
        Wharf(g);
        break;
    case 1:
        Crane(g);
        break;
    case 2:
        Boathouse(g);
        break;
    case 3:
        Street(g);
        break;
    case 4:
        Pole(g);
        break;
    case 5:
        Station(g);
        break;
    case 6:
        Wreck(g);
        break;
    default:
        Pavilion(g);
        break;
    }
}
} // namespace Harbor
