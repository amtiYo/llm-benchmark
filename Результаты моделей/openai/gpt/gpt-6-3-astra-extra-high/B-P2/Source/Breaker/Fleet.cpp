#include "Forge.h"

// All airframes share local X forward, Y starboard, dimensions in metres.
namespace Fleet
{
using V = FVector;
using C = FColor;
using R = FRotator;

static C Tone(C c, double f)
{
    return C(FMath::Min(255., c.R * f), FMath::Min(255., c.G * f), FMath::Min(255., c.B * f), c.A);
}

static constexpr double Tau = 6.28318530718;
static const C Joint(21, 24, 24), Tire(35, 36, 35), Rubber(44, 46, 43), Black(29, 34, 35, 180),
    Gunmetal(55, 61, 61, 180), Sheet(85, 94, 93, 180), Alloy(150, 156, 151, 145), Bright(202, 204, 192, 120),
    Bone(199, 195, 172), Khaki(117, 115, 91), OD(85, 89, 66, 210), Field(67, 74, 59), Amber(220, 154, 53),
    Orange(184, 75, 29), Brick(130, 53, 43), Red(255, 29, 9, 0), Green(43, 255, 140, 0), Cyan(78, 203, 255, 0),
    Ice(217, 243, 255, 0), Glass(20, 34, 40, 120), Navy(74, 90, 94, 200);

static void Ring(FGeo& g, V center, V u, V v, double r, C cl, int n = 16)
{
    constexpr int Steps = 8;
    V axis = (u ^ v).GetSafeNormal();
    for (int i = 0; i <= n; ++i)
    {
        const double a = Tau * i / n;
        V radius = u * cos(a) + v * sin(a);
        V radial = radius.GetSafeNormal();
        for (int j = 0; j <= Steps; j++)
        {
            double b = Tau * j / Steps;
            V normal = radial * cos(b) + axis * sin(b);
            int k = g.V(center + radius + normal * r, normal, cl, {a * u.Size(), b * r});
            if (i && j)
            {
                g.Face(k - Steps - 2, k - 1, k);
                g.Face(k - Steps - 2, k, k - Steps - 1);
            }
        }
    }
}

// Faceted folded sheet with a chamfered section. Positive X end faces the nose.
struct Frame
{
    double x, z0, z1, w0, w1, bevel;
    V At(int i) const
    {
        double s = (i % 8 < 4) ? 1 : -1;
        switch (i % 8)
        {
        case 0:
        case 7:
            return V(x, s * (w0 - bevel), z0);
        case 1:
        case 6:
            return V(x, s * w0, z0 + bevel);
        case 2:
        case 5:
            return V(x, s * w1, z1 - bevel);
        default:
            return V(x, s * (w1 - bevel), z1);
        }
    }
};

static void Shell(FGeo& g, Frame a, Frame b, C color, bool closeA = false, bool closeB = false, bool openTop = false)
{
    V ca(a.x, 0, (a.z1 + a.z0) * .5), cb(b.x, 0, (b.z1 + b.z0) * .5);
    static const double Tints[]{.68, .98, 1.08, 1.04, 1.08, .98, .68, .54};
    for (int i = 0; i < 8; i++)
    {
        if (!openTop || i != 3)
            g.Quad(a.At(i), a.At(i + 1), b.At(i + 1), b.At(i), Tone(color, Tints[i]));
        if (closeA)
            g.Tri(ca, a.At(i + 1), a.At(i), Tone(color, .93));
        if (closeB)
            g.Tri(cb, b.At(i), b.At(i + 1), color);
    }
}

static void Stencil(FGeo& g, V p, int side, double w)
{
    g.Box(p, {w, .008, w * .35}, Bone);
    const int mask = 0x5ca7;
    for (int i = 0; i < 14; i++)
    {
        double x = (i - 6.5) * w / 15;
        if (mask & (1 << i))
            g.Box(p + V(x, side * .005, 0), {w * .05, .004, w * .26}, Black);
    }
    g.Box(p + V(0, side * .005, w * .053), {w * .80, .004, w * .045}, Bone);
}

void Cabin(FGeo& g)
{
    // Pressure skin, insulation blankets and aluminium ring frames.
    const C Skin(65, 74, 76), Liner(94, 103, 103), Rib(114, 123, 128, 200), Deck(64, 71, 75, 220),
        Stripe(224, 171, 67), Web(114, 45, 38), WebB(149, 64, 47), Loom(85, 50, 37);
    const V shape[] = {{0, 1.96, 0},    {0, 2.14, .36}, {0, 2.14, 2.30}, {0, 2.01, 2.71},
                       {0, 1.55, 3.30}, {0, .91, 3.56}, {0, 0, 3.56}};
    const double pitch = .82;
    g.Box({2.78, 0, -.106}, {12.61, 4.027, .058}, Gunmetal);
    for (double s : {-1., 1.})
    {
        for (int i = 0; i < 6; i++)
        {
            V a = shape[i], b = shape[i + 1];
            a.Y *= s;
            b.Y *= s;
            V left(-3.52, 0, 0), right(9.2, 0, 0);
            if (s == 1.)
                g.Quad(a + left, a + right, b + right, b + left, Skin);
            else
                g.Quad(a + left, b + left, b + right, a + right, Skin);
            for (int j = 0; j <= 15; j++)
            {
                V x(-3.52 + j * pitch, 0, 0);
                g.Beam(a + x, b + x, .078, .115, Gunmetal);
                V offset(0, -s * .041, -.015 * i);
                g.Beam(a + x + offset, b + x + offset, .115, .033, Rib);
                if (j == 15 || i < 1)
                    continue;
                V q = x + V(.41, 0, 0);
                V m = (a + b) * .5 + q + V(0, -s * .032, -.017);
                V p0 = a + x + V(.065, 0, 0), p1 = p0 + V(.69, 0, 0), p2 = p1 + b - a, p3 = p0 + b - a;
                C c = Tone(Liner, .85 + .028 * ((i * 17 + j * 11) % 6));
                g.Tri(p0, p1, m, c);
                g.Tri(p1, p2, m, Tone(c, .93));
                g.Tri(p2, p3, m, c);
                g.Tri(p3, p0, m, Tone(c, 1.055));
            }
        }
        // Wiring and gas lines along the shoulders of the cabin.
        for (int i = 0; i < 5; i++)
        {
            V d(0, s * (1.88 - i * .043), 2.65 + i * .063);
            g.Tube(V(-3.48, 0, 0) + d, V(9, 0, 0) + d, (i == 0 ? .052 : .025),
                   i == 1   ? Loom
                   : i == 4 ? Alloy
                            : Black,
                   8);
        }
        for (int i = 0; i <= 14; i++)
        {
            double x = -3.52 + i * pitch;
            g.Beam({x, 1.82 * s, 2.585}, {x, 1.58 * s, 2.935}, .062, .05, Sheet);
            g.Box({x, s * .59, 3.42}, {.24, .13, .14}, Sheet);
            g.Box({x, s * .59, 3.34}, {.20, .095, .03}, Black);
            g.Box({x, s * .59, 3.32}, {.09, .075, .016}, Alloy);
        }
        g.Tube({-3.49, s * .59, 3.31}, {9, s * .59, 3.31}, .014, Alloy, 8);
        g.Box({2.78, s * 1.17, 3.28}, {12.5, .22, .17}, Gunmetal);
        g.Box({2.78, s * 1.17, 3.20}, {12.5, .14, .08}, Black);
        for (double x : {-2.29, 0., 1.81, 3.5, 5.17, 7., 8.37})
        {
            g.Box({x, s * 1.14, 3.14}, {.83, .24, .135}, Sheet);
            g.Box({x, s * 1.12, 3.085}, {.72, .16, .066}, Black);
            g.Box({x, s * 1.12, 3.066}, {.63, .105, .05}, x == -2.29 ? (s < 0 ? Red : Green) : Ice);
            for (int k = -2; k <= 2; k++)
                g.Box({x + k * .105, s * 1.12, 3.038}, {.011, .133, .009}, Gunmetal);
        }
        // Seats and woven backs. Front tube lands on folding angled legs.
        for (int i = 0; i < 8; i++)
        {
            double x = .15 + i * pitch;
            C c = i % 3 == 0 ? Web : WebB;
            g.Box({x, s * 1.69, .418}, {.75, .57, .084}, c);
            g.Tube({x, s * 1.46, .36}, {x, s * 1.99, .08}, .025, Alloy, 7);
            g.Box({x, s * 1.99, .90}, {.745, .022, 1.05}, Field);
            for (int j = -2; j <= 2; j++)
            {
                g.Box({x + j * .145, s * 1.925, .94}, {.094, .036, .99}, j % 2 ? Web : c, R(0, 0, -s * 4.8));
                g.Box({x, s * (1.899 + j * .014), .91 + j * .181}, {.72, .03, .098}, j % 2 ? WebB : Web);
            }
            g.Box({x, s * 1.974, 1.41}, {.75, .11, .14}, c);
            g.Beam({x - .31, s * 1.92, .48}, {x + .08, s * 1.55, .47}, .058, .01, Rubber);
            g.Box({x + .08, s * 1.54, .484}, {.087, .063, .021}, Alloy);
            if (i % 2 == 0)
            {
                g.Tube({x, s * 2.08, 1.93}, {x, s * 2.0, 1.93}, .284, Gunmetal, 20);
                g.Tube({x, s * 2.0, 1.93}, {x, s * 1.97, 1.93}, .23, Alloy, 20);
                g.Tube({x, s * 1.97, 1.93}, {x, s * 1.959, 1.93}, .198, C(142, 187, 209, 0), 20);
            }
        }
        for (double h : {.37, 1.45})
        {
            double y = s * (h < 1 ? 1.39 : 1.99);
            g.Tube({-.28, y, h}, {6.41, y, h}, .036, Alloy, 8);
        }
        // Aft door frame, warning lights and flight crew intercom.
        g.Box({-3.40, s * 2.026, 1.39}, {.20, .19, 2.78}, Rib);
        g.Box({-3.40, s * 1.928, 1.39}, {.17, .029, 2.78}, Black);
        g.Box({-2.95, s * 2.02, 1.76}, {.54, .21, 1.55}, Gunmetal);
        g.Box({-2.95, s * 1.928, 1.42}, {.46, .07, .63}, Sheet);
        g.Box({-2.95, s * 1.876, 1.42}, {.41, .039, .57}, Black);
        for (int j = 0; j < 6; j++)
        {
            double h = 1.22 + j * .082;
            g.Box({-2.98, s * 1.85, h}, {.20, .016, .029}, j == 4 ? Amber : Alloy);
            g.Tube({-2.8, s * 1.86, h}, {-2.8, s * 1.82, h}, .015, j == 0 ? Green : Rubber, 7);
        }
        g.Box({-2.93, s * 1.86, 2.13}, {.421, .225, .48}, Black);
        g.Box({-2.97, s * 1.74, 2.13}, {.27, .039, .34}, Gunmetal);
        g.Box({-2.91, s * 1.887, 1.871}, {.523, .329, .037}, Rib);
        g.Box({-2.91, s * 1.887, 2.381}, {.523, .329, .037}, Rib);
        for (double x : {-2.94, -2.62})
        {
            V d(x, 1.805 * s, 2.13);
            V o = x < -2.7 ? V(0, -s, 0) : V(1, 0, 0);
            if (x > -2.7)
                g.Box({x - .084, 1.825 * s, 2.13}, {.17, .29, .45}, Gunmetal);
            else
                d.Y = 1.735 * s;
            g.Tube(d, d + o * .045, .142, Black, 20);
            g.Tube(d + o * .045, d + o * .058, .128, Alloy, 20);
            g.Tube(d + o * .058, d + o * .077, .116, s < 0 ? Red : Green, 20, .102);
            V across = x < -2.7 ? V(1, 0, 0) : V(0, 1, 0);
            for (double f : {-1., 1.})
            {
                V t = d + o * .083 + across * (f * .074);
                g.Tube(t - V(0, 0, .108), t + V(0, 0, .108), .006, Gunmetal, 6);
                for (double l : {-1., 1.})
                {
                    V q = d + across * (f * .102) + V(0, 0, l * .167);
                    g.Tube(q - o * .031, q + o * .009, .011, Alloy, 6);
                }
            }
        }
        for (double x : {-2.49, -1.69, -.86})
        {
            V p(x, s * 1.87, 1.065);
            g.Tube(p, p + V(0, 0, 1.045), .024, Stripe, 8);
            for (double h : {0., 1.045})
            {
                g.Tube(p + V(0, 0, h), p + V(0, .22 * s, h), .024, Gunmetal, 8);
                g.Tube(p + V(0, 0, h - .031), p + V(0, 0, h + .031), .038, Black, 9);
            }
            for (int i = 0; i < 5; i++)
                g.Tube(p + V(0, 0, .33 + .087 * i), p + V(0, 0, .36 + .087 * i), .025, Rubber, 8);
        }
        // Packed survival equipment, cinch straps and placard.
        g.Box({-1.30, s * 1.925, .43}, {1.34, .32, .72}, Field);
        g.Box({-1.30, s * 1.90, .69}, {1.37, .35, .26}, OD);
        for (double x : {-1.85, -1.68, -1.03, -.83})
        {
            g.Box({x, s * 1.88, .43}, {.077, .37, .793}, Black);
            g.Box({x, s * 1.682, .552}, {.095, .035, .149}, Sheet);
            g.Box({x, s * 1.653, .539}, {.059, .028, .098}, Rubber);
            g.Box({x, s * 1.641, .527}, {.044, .02, .057}, Alloy);
            g.Box({x, s * 1.755, .833}, {.077, .111, .023}, Rubber);
        }
        g.Box({-1.355, s * 1.90, .832}, {.447, .136, .037}, Field);
        g.Box({-1.355, s * 1.90, .863}, {.413, .054, .035}, Gunmetal);
        g.Box({-1.355, s * 1.711, .695}, {.411, .033, .081}, Field);
        for (double x : {-1.515, -1.195})
            g.Tube({x, s * 1.71, .692}, {x, s * 1.683, .692}, .018, Alloy, 7);
        Stencil(g, {-1.36, s * 1.756, .46}, -s, .45);
        g.Tube({-1.28, s * 1.947, 1.17}, {-1.28, s * 1.947, 1.74}, .12, Brick, 12);
        g.Tube({-1.28, s * 1.947, 1.74}, {-1.28, s * 1.947, 1.81}, .113, Brick, 12, .045);
        g.Box({-1.28, s * 1.947, 1.82}, {.17, .109, .045}, Black);
        for (double h : {1.26, 1.59})
            g.Tube({-1.28, s * 1.947, h}, {-1.28, s * 1.947, h + .04}, .124, Black, 12);
        // Gauge, high-visibility band and folded hose.
        g.Tube({-1.28, s * 1.947, 1.36}, {-1.28, s * 1.947, 1.514}, .121, Bone, 14);
        g.Tube({-1.28, s * 1.947, 1.493}, {-1.28, s * 1.947, 1.519}, .123, Orange, 14);
        g.Box({-1.28, s * 1.814, 1.434}, {.089, .024, .044}, Brick);
        g.Tube({-1.28, s * 1.947, 1.763}, {-1.28, s * 1.831, 1.763}, .046, Gunmetal, 12);
        g.Tube({-1.28, s * 1.831, 1.763}, {-1.28, s * 1.82, 1.763}, .034, Bone, 12);
        g.Tube({-1.198, s * 1.948, 1.807}, {-1.108, s * 1.91, 1.748}, .018, Black, 7);
        g.Tube({-1.108, s * 1.91, 1.748}, {-1.100, s * 1.901, 1.359}, .018, Black, 7);
        g.Tube({-1.100, s * 1.901, 1.39}, {-1.084, s * 1.896, 1.219}, .029, Gunmetal, 7, .046);
        g.Box({-1.28, s * 1.959, 1.136}, {.331, .261, .069}, Sheet);
        g.Box({-1.28, s * 2.081, 1.441}, {.39, .116, .731}, Gunmetal);
        for (int i = 0; i < 4; i++)
        {
            V p(-2.516 + i * .207, s * 2.041, 1.531);
            g.Tube(p, p + V(0, -.086 * s, 0), .077, Sheet, 10);
            g.Tube(p + V(0, -.086 * s, 0), p + V(0, -.1 * s, 0), .059, Black, 10);
            for (double j : {-.026, 0., .026})
                g.Box(p + V(0, -.105 * s, j), {.112, .014, .013}, Alloy);
        }
        g.Box({-2.20, s * 2.048, 1.551}, {.858, .105, .328}, Gunmetal);
        g.Box({-2.15, s * 2.009, 1.153}, {.484, .117, .253}, Sheet);
        g.Box({-2.15, s * 1.945, 1.153}, {.419, .025, .201}, Black);
        for (int j = 0; j < 4; j++)
            g.Box({-2.15, s * 1.929, 1.091 + j * .039}, {.272 + .043 * (j % 3), .011, .012}, j == 3 ? Stripe : Bone);
        // Inset floor tracks.
        for (double y : {.42, 1.28})
        {
            g.Box({2.81, y * s, -.006}, {12.61, .175, .023}, Black);
            for (double dy : {-.065, .065})
                g.Box({2.81, (y + dy) * s, .007}, {12.61, .019, .013}, Alloy);
            for (int i = 0; i < 49; i++)
            {
                double x = -3.38 + i * .255;
                g.Box({x, y * s, .008}, {.15, .087, .015}, Sheet);
                if (i <= 13)
                {
                    g.Box({x, y * s, .016}, {.097, .037, .005}, Gunmetal);
                    g.Box({x - .055, y * s, .017}, {.012, .084, .005}, Alloy);
                }
            }
        }
        g.Box({2.81, s * 1.134, .003}, {12.61, .036, .01}, Stripe);
        g.Box({2.81, s * 1.948, .019}, {12.61, .076, .073}, Rubber);
        g.Box({2.81, s * 1.949, .055}, {12.61, .031, .009}, Alloy);
        for (int i = 0; i < 9; i++)
            g.Box({-3.36 + i * .337, s * 1.179, .005}, {.149, .021, .009}, Bone);
        // Ramp caution zone. Direction marks are paint, with breaks where
        // the removable deck plates meet.
        g.Box({-3.287, s * .584, .004}, {.199, 1.153, .007}, Rubber);
        for (int i = 0; i < 6; i++)
            g.Beam({-3.374, s * (.011 + i * .185), .01}, {-3.20, s * (.114 + i * .185), .01}, .067, .006, Stripe);
        for (double x : {-2.52, -2.284})
            g.Beam({x, 0, .004}, {x + .112, s * .212, .004}, .046, .005, Tone(Bone, .84));
        for (int j = 0; j < 15; j++)
        {
            double x = -3.11 + j * pitch;
            g.Box({x, s * .972, -.042}, {.805, 1.938, .084}, Tone(Deck, .91 + .021 * (j % 5)));
            for (double y : {.23, .91})
            {
                g.Tube({x, y * s, 0}, {x, y * s, .006}, .086, Gunmetal, 14);
                g.Tube({x, y * s, .006}, {x, y * s, .009}, .064, Joint, 14);
                g.Tube({x, y * s - .058, .011}, {x, y * s + .058, .011}, .014, Alloy, 7);
                if (j < 5)
                {
                    g.Box({x - .021, y * s, .012}, {.054, .077, .009}, Sheet);
                    for (double dx : {-.115, .115})
                        g.Tube({x + dx, y * s, .001}, {x + dx, y * s, .005}, .012, Sheet, 6);
                }
            }
            if (j < 6)
            {
                g.Box({x, s * .687, .002}, {.681, .215, .005}, Tone(Rubber, .93 + j * .037));
                for (int k = 0; k < 8; k++)
                    g.Box({x - .272 + k * .078, s * .687, .006}, {.017, .202, .005}, Gunmetal, R(0, 13 * s, 0));
                for (double f : {-1., 1.})
                {
                    g.Tube({x + f * .328, s * .126, 0}, {x + f * .328, s * .126, .006}, .016, Sheet, 7);
                    g.Box({x + f * .328, s * .126, .007}, {.019, .005, .003}, Black, R(0, 16 * j, 0));
                }
            }
        }
    }
    // Cargo ramp. Black anti-skid strips, orange edge chevrons, bare metal lip.
    V a(-3.49, 0, -.085), b(-5.35, 0, -.605);
    g.Beam(a, b, 3.985, .164, Sheet);
    g.Box({-3.49, 0, -.02}, {.145, 3.98, .061}, Gunmetal);
    for (double s : {-1., 1.})
    {
        V d(0, s * 1.808, .087);
        g.Beam(a + d, b + d, .264, .015, Amber);
        for (int i = 0; i < 6; i++)
        {
            V p = FMath::Lerp(a, b, (i + .5) / 6) + d + V(0, 0, .013);
            g.Beam(p + V(-.082, -s * .131, -.023), p + V(.082, s * .131, .023), .11, .015, Black);
        }
        for (double y : {.424, 1.28})
        {
            d = V(0, s * y, .087);
            g.Beam(a + d, b + d, .179, .012, Black);
            g.Beam(a + d + V(0, 0, .008), b + d + V(0, 0, .008), .053, .014, Alloy);
        }
        g.Tube({-3.455, s * 1.996, 1.84}, {-5.09, s * 1.966, -.42}, .045, Black, 10);
        g.Tube({-3.455, s * 1.996, 1.84}, {-4.45, s * 1.974, .472}, .071, Sheet, 10);
    }
    g.Beam(b + V(0, -1.99, 0), b + V(0, 1.99, 0), .14, .18, Alloy);
    g.Box({9, 0, 1.75}, {.12, 4.19, 3.58}, Skin);
    g.Box({8.91, 0, 1.11}, {.105, 1.27, 2.23}, Gunmetal);
    g.Box({8.83, 0, 1.11}, {.086, 1.09, 2.11}, Sheet);
    g.Box({8.78, 0, 1.61}, {.021, .39, .45}, Glass);
    for (double s : {-1., 1.})
    {
        g.Box({7.74, s * 1.26, .81}, {1.715, 1.124, 1.62}, OD);
        g.Box({7.74, s * 1.26, 1.53}, {1.74, 1.14, .22}, Khaki);
        for (int j = 0; j < 5; j++)
        {
            g.Box({7.73, s * (.785 + j * .23), .85}, {1.798, .068, 1.685}, Black);
            g.Box({7.72, s * 1.26, .095 + j * .32}, {1.799, 1.17, .058}, Rubber);
        }
    }
}

// Seams, side bolsters, head rests, shoulder belts and two-stage seat rails.
static void Seat(FGeo& g, V hip, C fabric)
{
    C edge = Tone(fabric, .71);
    g.Box(hip - V(.025, 0, .255), {.392, .413, .363}, Gunmetal);
    g.Box(hip - V(.015, 0, .101), {.466, .478, .121}, Black);
    g.Box(hip + V(.024, 0, -.033), {.481, .437, .079}, fabric, R(-3, 0, 0));
    g.Box(hip + V(-.236, 0, .261), {.121, .473, .618}, edge, R(8, 0, 0));
    g.Box(hip + V(-.179, 0, .245), {.103, .312, .557}, fabric, R(8, 0, 0));
    g.Box(hip + V(-.253, 0, .689), {.134, .303, .181}, fabric, R(4, 0, 0));
    for (double s : {-1., 1.})
    {
        g.Box(hip + V(.016, s * .211, .003), {.421, .051, .081}, edge, R(-3, 0, 0));
        g.Box(hip + V(-.182, s * .187, .301), {.139, .091, .501}, fabric, R(8, 0, 0));
        g.Beam(hip + V(-.22, s * .159, .58), hip + V(-.079, s * .179, .03), .045, .014, Black);
        g.Tube(hip + V(-.259, s * .078, .546), hip + V(-.259, s * .078, .615), .011, Alloy, 6);
        g.Box(hip + V(-.101, s * .244, .046), {.071, .029, .074}, Rubber);
        g.Box(hip + V(-.101, s * .244, .084), {.052, .021, .014}, Brick);
    }
}

// Recessed, backlit instrument cluster angled toward the driver.
static void Instruments(FGeo& g, V top, int type)
{
    const C Lcd(10, 25, 29, 170), Meter(128, 223, 198, 0);
    V u(0, 1, 0), v(.344, 0, .939), n(-.939, 0, .344);
    auto F = [&](double y, double z, double d = 0.) { return top + u * y + v * z + n * d; };
    auto B = [&](double y, double z, double d, double w, double h, double thickness, C color)
    { g.Box(F(y, z, d), {thickness, w, h}, color, R(-20, 0, 0)); };
    B(0, -.146, -.071, .781, .319, .129, Rubber);
    B(0, -.136, -.003, .748, .25, .016, Black);
    B(0, .011, .029, .801, .022, .131, Gunmetal);
    B(0, -.001, .027, .774, .007, .123, Joint);
    B(0, .026, .015, .755, .009, .121, Rubber);
    B(0, .01, .095, .722, .006, .003, Sheet);
    for (double s : {-1., 1.})
    {
        B(s * .312, .011, .097, .097, .016, .005, Black);
        B(s * .312, .011, .101, .078, .006, .003, s < 0 ? Amber : Alloy);
        for (double y : {.184, .367})
        {
            g.Tube(F(y * s, .011, .092), F(y * s, .011, .101), .007, Sheet, 8);
            g.Tube(F(y * s, .011, .101), F(y * s, .011, .102), .004, Joint, 6);
        }
        for (int i = 0; i < 5; i++)
        {
            B(s * .345, -.042 - i * .044, .008, .047, .03, .019, Sheet);
            B(s * .345, -.042 - i * .044, .018, .032, .006, .003, i == 1 ? Amber : i == 0 ? Green : Rubber);
        }
        B(s * .39, -.142, .012, .022, .286, .07, Gunmetal);
        for (int i = 0; i < 6; i++)
            B(s * (.087 + i * .041), -.234, .026, .027, .019, .027, i == 0 ? Brick : Gunmetal);
    }
    const double center = type == 1 ? .126 : .115;
    B(-center, -.111, .012, .344, .19, .018, Lcd);
    B(-center, -.111, .021, .31, .16, .003, Glass);
    // Air, sea and ground consoles have distinct avionics.
    C line = type == 2 ? Cyan : Meter;
    if (type == 3)
    {
        B(-center, -.086, .024, .293, .074, .002, C(34, 90, 116, 140));
        B(-center, -.16, .024, .293, .074, .002, C(102, 81, 61, 140));
        B(-center, -.123, .026, .249, .003, .001, Meter);
        for (int i = -2; i <= 2; i++)
        {
            B(-center, -.123 + i * .021, .027, i % 2 == 0 ? .066 : .032, .002, .001, Bone);
            B(-center + .111, -.123 + i * .021, .027, .013, .003, .001, Ice);
        }
    }
    else if (type == 2)
    {
        for (double radius : {.028, .053, .077})
            Ring(g, F(-center, -.113, .025), u * radius, v * radius, .0008, Sheet, 26);
        for (int i = 0; i < 5; i++)
        {
            B(-center - .111, -.085 - i * .016, .026, .041 - .005 * i, .003, .001, i == 1 ? line : Sheet);
            B(-center + .111, -.085 - i * .016, .026, .024 + .004 * i, .003, .001, i == 3 ? Meter : Sheet);
        }
        g.Beam(F(-center, -.113, .026), F(-center + .033, -.048, .026), .0025, .0025, line);
        B(-center - .038, -.131, .026, .006, .006, .001, Meter);
        B(-center + .016, -.074, .026, .005, .005, .001, Amber);
    }
    else
    {
        for (int i = 1; i <= 9; i++)
        {
            B(-center - .147 + i * .0294, -.115, .023, .001, .131, .001, Sheet);
            if (i % 2 == 0)
                B(-center, -.17 + i * .012, .023, .283, .001, .001, Sheet);
        }
        for (int i = 0; i < 12; i++)
        {
            V m = F(-center - .137 + i * .024, -.114 + .041 * sin(i * .519), .025);
            V q = F(-center - .113 + i * .024, -.114 + .041 * sin((i + 1) * .519), .025);
            g.Beam(m, q, .003, .003, line);
        }
        B(-center - .041, -.084, .026, .008, .008, .002, Orange);
    }
    B(-center - .094, -.047, .025, .089, .006, .002, line);
    B(-center - .094, -.061, .026, .073, .003, .002, Sheet);
    B(-center + .094, -.047, .025, .058, .006, .002, line);
    for (int i = 0; i < 9; i++)
        B(-center + .069 + i * .006, -.057, .026, .003, .002 + i * .00048, .001, i > 5 ? Rubber : Bone);
    for (int j = 0; j < 2; j++)
    {
        double y = .122 + j * .131, z = -.101;
        g.Tube(F(y, z, .006), F(y, z, .027), .065, Sheet, 28);
        g.Tube(F(y, z, .026), F(y, z, .031), .0595, Joint, 28);
        Ring(g, F(y, z, .028), u * .063, v * .063, .0034, Gunmetal, 28);
        for (int i = 0; i <= 14; i++)
        {
            double a = Tau * (.365 + i * .055);
            V r = u * cos(a) + v * sin(a);
            g.Beam(F(y, z, .033) + r * (i % 2 ? .049 : .044), F(y, z, .033) + r * .056, .002, .0025,
                   i >= 12 ? Orange : Meter);
        }
        g.Beam(F(y, z, .034), F(y + (j == 0 ? .016 : -.035), z + (j == 0 ? .043 : .034), .034), .004, .003, Red);
        g.Tube(F(y, z, .033), F(y, z, .037), .011, Sheet, 8);
        B(y, z - .028, .033, .036, .006, .002, Bone);
    }
    for (int i = 0; i < 9; i++)
    {
        B(.082 + i * .026, -.191, .01, .018, .024, .028, i % 3 == 0 ? Sheet : Rubber);
        B(.082 + i * .026, -.188, .026, .015, .006, .004, i == 4 ? Red : i == 0 ? Green : Khaki);
    }
}

static void Wheel(FGeo& g, V center, bool boat)
{
    V u(0, .184, 0), v(.093, 0, .158), n(.85, 0, -.51);
    g.Tube(center, center + n * .211, .049, Gunmetal, 10, .072);
    Ring(g, center, u, v, .018, boat ? Rubber : Black, 46);
    g.Tube(center + v - u * .037, center + v + u * .037, .0189, boat ? Alloy : Khaki, 10);
    for (int i = 0; i < 3; i++)
    {
        double a = Tau * (i / 3. - .25);
        V d = cos(a) * u + sin(a) * v;
        g.Tube(center + d * .88, center + n * .011, .014, boat ? Alloy : Gunmetal, 6, .03);
    }
    g.Tube(center + n * .046, center - n * .017, .062, Black, 12, .052);
    g.Tube(center - n * .017, center - n * .02, .037, Gunmetal, 12);
}

// Articulated hubcaps and overlapping shoulder blocks carry the sidewall around
// the edge of the tread. Keep the centre of the hub darker than the rim.
static void RoadWheel(FGeo& g, V axle, V axis, bool spare = false)
{
    V u(0, 0, 1), v = axis ^ u;
    auto W = [&](double d) { return axle + axis * d; };
    auto Disc = [&](double a, double b, double r, double t, C color) { g.Tube(W(a), W(b), r, color, 22, t); };
    Disc(-.172, -.139, .392, .434, Tire);
    Disc(-.139, .139, .434, .434, Joint);
    Disc(.139, .175, .434, .391, Tire);
    Disc(.175, .182, .374, .343, Rubber);
    Disc(.182, .185, .326, .298, Tire);
    Disc(.185, .189, .251, .246, Sheet);
    Disc(.189, .191, .221, .214, Joint);
    Disc(.191, .204, .174, .136, Field);
    Disc(.204, .216, .072, .062, Sheet);
    for (int i = 0; i < 8; i++)
    {
        double a = Tau * i / 8;
        V e = u * cos(a) + v * sin(a);
        g.Tube(W(.199) + e * .105, W(.214) + e * .105, .016, spare ? Sheet : Alloy, 6);
        g.Tube(W(.201) + e * .184, W(.207) + e * .184, .027, OD, 5);
    }
    for (int i = 0; i < 24; i++)
    {
        double a = Tau * i / 24;
        V r = u * cos(a) + v * sin(a);
        V b = r * .437;
        g.Box(axle + b, {.079, .324, .041}, i % 2 == 0 ? Tire : Rubber, R(-a * 360 / Tau, v.Rotation().Yaw, 0));
        if (i % 4 == 0)
            g.Beam(W(.183) + r * .28, W(.183) + r * .305, .071, .008, Rubber);
    }
}

static void Truck(FGeo& g)
{
    C Body(103, 105, 82, 196), Rail(61, 66, 55), Screen(46, 57, 58, 120), Lens(212, 202, 166, 0);
    g.Box({0, 0, .48}, {4.135, 1.44, .252}, Joint);
    for (double x : {-1.572, 1.572})
    {
        g.Tube({x, -.894, .455}, {x, .894, .455}, .093, Black, 9);
        g.Ball({x, 0, .455}, {.21, .273, .197}, Black, 8, 4);
        for (double s : {-1., 1.})
            RoadWheel(g, {x, s * .944, .456}, {0, s, 0});
    }
    // Main hull and cutaway cab. The rear box slopes into the roof.
    Frame a{-2.132, .579, 1.848, .93, .845, .074}, b{-1.195, .556, 1.983, .964, .851, .079};
    Shell(g, a, b, Body, true, true);
    Shell(g, {1.037, .604, 1.36, .951, .894, .089}, {2.37, .574, 1.134, .925, .821, .078}, OD, true, true);
    Shell(g, {-1.33, .422, .553, .853, .949, .041}, {1.37, .422, .553, .853, .949, .041}, Gunmetal, true, true);
    Shell(g, {-1.347, 1.956, 2.079, .871, .844, .041}, {.789, 1.956, 2.061, .898, .854, .041}, Body, true, true);
    // Bonnet, air intake grille, boxed bumpers, recovery points.
    g.Box({1.751, 0, 1.273}, {1.291, 1.61, .086}, Body, R(-9.57, 0, 0));
    g.Box({1.634, 0, 1.326}, {.88, .89, .059}, OD, R(-9.57, 0, 0));
    for (int i = 0; i < 6; i++)
        g.Box({1.401 + i * .103, 0, 1.403 - i * .0173}, {.058, .806, .026}, Rail, R(-8, 0, 0));
    g.Box({2.374, 0, .919}, {.048, 1.079, .356}, Gunmetal);
    g.Box({2.393, 0, .922}, {.026, .976, .298}, Joint);
    for (int i = -6; i <= 6; i++)
        g.Box({2.412, i * .073, .922}, {.031, .021, .281}, Rail);
    g.Box({2.401, 0, .546}, {.203, 1.987, .217}, Rail);
    g.Box({2.493, 0, .579}, {.058, .796, .232}, Gunmetal);
    g.Box({2.518, 0, .591}, {.016, .512, .129}, Alloy);
    g.Box({-2.178, 0, .57}, {.199, 2.021, .18}, Rail);
    g.Box({-2.145, 0, 1.245}, {.096, 1.335, 1.088}, Rail);
    g.Box({-2.18, 0, 1.242}, {.059, 1.277, 1.017}, OD);
    RoadWheel(g, {-2.337, .215, 1.208}, {-1, 0, 0}, true);
    g.Box({-2.289, -.514, 1.143}, {.175, .354, .508}, Field);
    g.Box({-2.38, -.514, 1.143}, {.031, .367, .065}, Black);
    g.Box({-2.289, -.514, 1.385}, {.175, .354, .084}, OD);
    g.Box({-2.289, -.514, 1.453}, {.077, .223, .071}, Field);
    for (double s : {-1., 1.})
    {
        // Angular wheel arches and flexible mud flaps.
        for (double x : {-1.572, 1.572})
        {
            V p(x, s * .957, 1.023);
            g.Box(p, {.691, .394, .122}, OD);
            for (double f : {-1., 1.})
            {
                V q = p + V(.334 * f, 0, 0), r = p + V(.655 * f, 0, -.302);
                g.Beam(q, r, .394, .117, OD);
                g.Beam(q + V(0, s * .199, -.026), r + V(0, s * .199, -.026), .019, .044, Black);
            }
            g.Box(p + V(0, s * .199, -.026), {.686, .019, .044}, Black);
            g.Box(p + V(-.584, 0, -.579), {.054, .309, .604}, Tire, R(-6, 0, 0));
        }
        g.Tube({2.382, s * .711, .926}, {2.471, s * .711, .926}, .164, Black, 14);
        g.Tube({2.471, s * .711, .926}, {2.483, s * .711, .926}, .13, Alloy, 14);
        g.Tube({2.483, s * .711, .926}, {2.49, s * .711, .926}, .104, Lens, 14);
        g.Box({2.388, s * .92, .943}, {.083, .116, .082}, Amber);
        g.Box({-2.174, s * .783, .884}, {.078, .201, .254}, Black);
        g.Box({-2.219, s * .783, .831}, {.022, .177, .104}, Brick);
        g.Box({-2.219, s * .783, .952}, {.022, .177, .077}, Orange);
        g.Tube({2.492, s * .645, .439}, {2.517, s * .645, .439}, .079, Orange, 9);
        g.Tube({2.517, s * .645, .439}, {2.521, s * .645, .439}, .048, Gunmetal, 9);
        g.Box({-1.621, s * .932, 1.561}, {.872, .105, .509}, Body);
        g.Box({-1.621, s * .993, 1.557}, {.747, .04, .376}, Rail);
        g.Box({-1.621, s * 1.013, 1.557}, {.623, .011, .277}, Screen);
        for (int i = 0; i < 3; i++)
            g.Box({-1.621, s * 1.031, 1.466 + .083 * i}, {.679, .021, .02}, Rail);
        Stencil(g, {-1.59, s * .971, 1.198}, s, .435);
        // B pillar, shallow A pillar and layered side doors.
        g.Beam({1.163, s * .931, 1.206}, {.729, s * .841, 2.014}, .118, .114, OD);
        g.Beam({1.135, s * .867, 1.212}, {.698, s * .794, 1.994}, .038, .081, Black);
        g.Beam({1.087, s * .828, 1.289}, {.716, s * .767, 1.983}, .026, .028, Rubber);
        for (double f : {.19, .46, .74, .91})
        {
            V p = FMath::Lerp(V(1.135, s * .867, 1.212), V(.698, s * .794, 1.994), f);
            g.Tube(p - V(.038, 0, .026), p - V(.048, 0, .032), .011, Sheet, 8);
        }
        g.Beam({-.141, s * .946, 1.066}, {-.141, s * .856, 1.995}, .157, .081, Field);
        g.Box({-.028, s * .852, 1.94}, {2.096, .092, .086}, Rail);
        g.Box({0, s * .953, .498}, {2.011, .24, .188}, Rail);
        g.Box({0, s * 1.042, .371}, {1.841, .241, .077}, Gunmetal);
        for (int i = 0; i < 11; i++)
            g.Box({-.824 + i * .164, s * 1.073, .416}, {.082, .17, .026}, Rubber);
        for (int i = 0; i < 2; i++)
        {
            double x = i == 0 ? .476 : -.675, w = i == 0 ? 1.196 : 1.04;
            g.Box({x, s * .915, .907}, {w, .169, .797}, Rail);
            g.Box({x, s * .982, .909}, {w - .052, .099, .694}, Body);
            g.Box({x, s * 1.023, .829}, {w - .112, .091, .429}, OD);
            g.Box({x, s * .943, 1.293}, {w, .201, .066}, Field);
            g.Box({x - .274, s * 1.038, 1.153}, {.196, .057, .044}, Gunmetal);
            g.Box({x, s * .809, 1.018}, {.458, .082, .075}, Black);
            for (double h : {.692, 1.111})
            {
                g.Box({x + w * .48, s * 1.059, h}, {.188, .066, .071}, Field);
                g.Tube({x + w * .48, s * 1.087, h - .061}, {x + w * .48, s * 1.087, h + .061}, .022, Alloy, 7);
            }
            Seat(g, {i == 0 ? .32 : -.677, s * .42, 1.0}, C(70, 74, 63));
        }
        // Mirror guards and reinforced windscreen wipers.
        g.Tube({.927, s * .955, 1.406}, {.845, s * 1.247, 1.495}, .022, Black, 8);
        g.Tube({.905, s * .933, 1.656}, {.845, s * 1.247, 1.685}, .022, Black, 8);
        g.Box({.844, s * 1.215, 1.596}, {.089, .195, .305}, Black, R(0, -s * 14, 0));
        g.Box({.793, s * 1.218, 1.59}, {.022, .162, .26}, C(97, 116, 123, 120), R(0, -s * 14, 0));
        g.Beam({1.098, s * .753, 1.386}, {1.054, s * .257, 1.481}, .016, .021, Black);
        g.Beam({1.056, s * .683, 1.435}, {1.052, s * .064, 1.497}, .021, .016, Rubber);
        g.Box({.479, s * .414, 1.913}, {.182, .638, .059}, Black, R(8, 0, 0));
        g.Tube({-1.993, s * .887, 1.799}, {-2.111, s * .881, 2.908}, .013, Black, 6, .004);
        g.Box({-.665, s * .725, 2.135}, {1.933, .079, .143}, Rail);
        g.Box({-.715, s * .725, 2.151}, {1.529, .089, .051}, Joint);
    }
    g.Box({-.37, 0, 2.099}, {1.412, 1.212, .1}, Rail);
    g.Tube({-.426, 0, 2.143}, {-.426, 0, 2.229}, .428, Field, 14);
    g.Tube({-.426, 0, 2.229}, {-.426, 0, 2.25}, .374, OD, 14);
    g.Box({.652, 0, 2.115}, {.168, 1.104, .126}, Gunmetal);
    for (int i = -5; i <= 5; i++)
        g.Box({.739, i * .095, 2.115}, {.022, .075, .074}, Alloy);
    g.Beam({1.109, 0, 1.242}, {.741, 0, 2.015}, .042, .053, Gunmetal);
    g.Box({1.051, 0, 1.073}, {.296, 1.779, .254}, Black);
    g.Box({1.095, 0, 1.311}, {.094, 1.774, .161}, Black);
    g.Box({.991, .432, 1.36}, {.281, .911, .064}, Rubber);
    g.Box({.991, -.853, 1.36}, {.281, .064, .064}, Rubber);
    g.Box({.842, .432, 1.16}, {.118, .661, .232}, Gunmetal);
    g.Box({.779, .432, 1.206}, {.043, .219, .044}, Black);
    g.Box({.584, 0, .745}, {.902, .289, .491}, Rubber);
    g.Tube({.571, 0, .901}, {.531, 0, 1.142}, .022, Black, 8);
    g.Ball({.531, 0, 1.142}, {.035, .035, .041}, Gunmetal, 8, 4);
    Instruments(g, {1.027, -.423, 1.447}, 1);
    Wheel(g, {.741, -.42, 1.281}, false);
}

static void Boat(FGeo& g)
{
    C Hull(72, 88, 91, 170), Rail(116, 129, 130, 135), Side(45, 53, 54, 211), Hood(59, 73, 75);
    Frame stern{-3.38, -.351, .337, .785, 1.237, .119}, mid{1.94, -.344, .337, .781, 1.225, .112},
        fore{3.193, -.211, .488, .464, .929, .114}, prow{4.282, .387, .797, .052, .109, .029};
    Shell(g, stern, mid, Hull, true);
    Shell(g, mid, fore, Hull);
    Shell(g, fore, prow, Hull, false, true);
    g.Box({-.78, 0, .346}, {5.128, 1.886, .039}, Side);
    for (int i = -4; i <= 4; i++)
        g.Box({-.78, i * .193, .363}, {5.092, .179, .015}, Gunmetal);
    g.Box({-3.314, 0, .498}, {.127, 2.127, .432}, Side);
    g.Box({1.521, 0, .499}, {1.125, 1.04, .279}, Hull);
    g.Box({1.521, 0, .628}, {1.145, 1.06, .104}, Navy);
    g.Box({1.521, 0, .674}, {.967, .915, .035}, Gunmetal);
    for (int i = -3; i <= 3; i++)
        g.Box({1.521 + i * .131, 0, .697}, {.076, .791, .021}, Side);
    g.Beam({2.28, 0, .381}, {3.941, 0, .779}, 1.117, .089, Hood);
    g.Tube({3.157, 0, .614}, {3.157, 0, .671}, .279, Gunmetal, 16);
    g.Tube({3.157, 0, .671}, {3.157, 0, .692}, .247, Navy, 16);
    g.Tube({3.81, 0, .751}, {3.81, 0, .914}, .043, Black, 9);
    g.Tube({3.81, -.159, .914}, {3.81, .159, .914}, .029, Rail, 8);
    for (double s : {-1., 1.})
    {
        // Segmented inflatable collar and hand lines.
        V hull[] = {{-3.678, s * 1.103, .421}, {-3.401, s * 1.103, .441}, {-1.81, s * 1.109, .445},
                    {-.13, s * 1.109, .451},   {1.39, s * 1.109, .476},   {2.315, s * 1.067, .523},
                    {3.091, s * .894, .611},   {3.758, s * .521, .709},   {4.114, s * .168, .777},
                    {4.115, 0, .778}};
        for (int i = 1; i <= 9; i++)
        {
            V a = hull[i - 1], b = hull[i], v = (b - a).GetSafeNormal(), z(0, 0, .289);
            double radius = i < 8 ? .309 : .285;
            g.Tube(a - v * .023, b + v * .025, i == 1 ? .147 : .309, i % 3 == 0 ? Tire : Rubber, 14, radius);
            if (i == 9)
                continue;
            g.Tube(b - v * .083, b + v * .031, radius + .008, Side, 14);
            V pad(0, s * .175, .154);
            g.Beam(a + pad, b + pad, .16, .106, Black);
            V upper = a + z * .87, lower = b + z * .87;
            g.Tube(upper, upper + V(0, 0, .092), .038, Joint, 7);
            V midPt = (upper + lower) * .5 + V(0, s * .052, .017);
            g.Tube(upper + V(0, 0, .074), midPt, .016, Khaki, 6);
            g.Tube(midPt, lower + V(0, 0, .074), .016, Khaki, 6);
            if (i > 1 && i < 6)
            {
                V q = (a + b) * .5 + V(0, s * .295, 0);
                g.Beam(q + V(-.206, 0, 0), q + V(.206, 0, 0), .035, .119, Joint);
            }
        }
        // Outboards with ribbed cowls and submerged lower units.
        double y = s * .475;
        g.Box({-3.613, y, .292}, {.517, .287, .411}, Gunmetal);
        g.Box({-3.908, y, .273}, {.337, .279, 1.311}, Black, R(7, 0, 0));
        g.Box({-3.935, y, .792}, {.656, .461, .561}, Side, R(5, 0, 0));
        g.Box({-3.958, y, .921}, {.648, .479, .323}, Black, R(5, 0, 0));
        g.Box({-3.979, y, 1.102}, {.526, .464, .095}, Gunmetal);
        g.Box({-3.954, y, .863}, {.665, .487, .043}, Navy);
        for (int i = 0; i < 5; i++)
            g.Box({-4.262, y, .964 + i * .024}, {.049, .317, .011}, Joint);
        g.Tube({-3.795, y, -.248}, {-4.222, y, -.248}, .038, Gunmetal, 10, .126);
        g.Tube({-4.222, y, -.248}, {-4.277, y, -.248}, .112, Black, 10, .045);
        for (int i = 0; i < 3; i++)
        {
            const double a = i * Tau / 3;
            g.Tube({-4.242, y, -.248}, {-4.267, y + .211 * cos(a), -.248 + .211 * sin(a)}, .045, Black, 6, .053);
        }
        // Stern rails, cleats and electronics arch.
        V p(-3.065, s * .83, .724);
        g.Tube(p, p + V(0, 0, .497), .028, Rail, 7);
        g.Tube(p + V(0, 0, .497), p + V(.571, 0, .497), .028, Rail, 7);
        g.Tube(p + V(.571, 0, .497), p + V(.792, 0, 0), .028, Rail, 7);
        for (double x : {-2.381, 2.291})
        {
            g.Box({x, s * .865, .737}, {.28, .092, .041}, Gunmetal);
            g.Tube({x, s * .865, .742}, {x, s * .865, .811}, .029, Rail, 7);
            g.Tube({x - .116, s * .865, .811}, {x + .116, s * .865, .811}, .021, Rail, 7);
        }
        for (double x : {-.71, .594})
        {
            V a(x, s * .681, .357);
            V b(x - .219, s * .636, 2.156);
            g.Tube(a, b, .032, Side, 8);
            g.Tube(a, a + V(-.032, 0, .273), .055, Hull, 8);
            g.Tube(b, b + V(0, -s * .631, .012), .027, Side, 8);
            if (x < 0)
            {
                g.Tube(b, b + V(.406, 0, -.372), .021, Side, 7);
                g.Tube(b + V(.406, 0, -.372), b + V(1.34, 0, -.372), .021, Side, 7);
            }
            else
            {
                V base(x - .125, s * .681, 1.243);
                g.Tube(base, base + V(-.081, 0, .52), .021, Rail, 7);
                g.Tube(base + V(-.081, 0, .52), base + V(.009, 0, .673), .021, Rail, 7);
            }
        }
        // Pair of shock mounted seats and equipment bins.
        g.Box({-2.67, s * .469, .486}, {.654, .622, .227}, Hood);
        g.Box({-2.67, s * .469, .626}, {.675, .643, .106}, Navy);
        g.Box({-2.67, s * .469, .685}, {.512, .489, .019}, Rubber);
        Seat(g, {-1.748, s * .437, .811}, Rubber);
        g.Box({-.279, s * .771, 2.21}, {.318, .134, .093}, Black);
        g.Box({-.279, s * .84, 2.21}, {.194, .047, .061}, s < 0 ? Red : Green);
        g.Tube({.414, s * .539, .973}, {.287, s * .539, 2.034}, .017, Rail, 8);
        g.Tube({.287, s * .539, 2.034}, {.287, 0, 2.034}, .017, Rail, 8);
        for (double h : {1.36, 1.907})
        {
            V foot(.414 - (h - .973) * .12, s * .539, h);
            g.Tube(foot - V(.005, 0, -.045), foot + V(.005, 0, -.045), .024, Black, 8);
            g.Tube(foot, foot + V(.066, s * .105, 0), .014, Black, 8);
        }
    }
    // Sun shade and radio mast.
    g.Box({-.252, 0, 2.177}, {1.622, 1.508, .065}, Side);
    g.Box({-.252, 0, 2.218}, {1.557, 1.456, .039}, Hood);
    g.Box({-.239, 0, 2.248}, {1.424, 1.382, .025}, Field);
    g.Tube({-.521, 0, 2.247}, {-.521, 0, 2.393}, .122, Black, 12);
    g.Tube({-.521, 0, 2.393}, {-.521, 0, 2.48}, .281, Sheet, 16);
    g.Tube({-.521, 0, 2.48}, {-.521, 0, 2.559}, .281, Alloy, 16, .21);
    g.Tube({-.871, .548, 2.221}, {-1.273, .548, 3.682}, .01, Black, 6, .005);
    g.Tube({-.891, -.548, 2.221}, {-1.107, -.548, 2.979}, .018, Black, 6, .011);
    g.Ball({-1.107, -.548, 2.983}, {.043, .043, .067}, Ice, 7, 5);
    // Lifebuoy.
    V ringPos(-1.981, .437, 1.168);
    Ring(g, ringPos, {0, .235, 0}, {0, 0, .235}, .057, Orange, 16);
    for (int i = 0; i < 4; i++)
    {
        double a = Tau * i / 4;
        V r(0, .235 * cos(a), .235 * sin(a)), k(0, -.045 * sin(a), .045 * cos(a));
        g.Tube(ringPos + r - k, ringPos + r + k, .059, Bone, 7);
    }
    g.Box({.323, 0, .734}, {.676, .881, .789}, Navy);
    g.Box({.403, 0, 1.171}, {.518, .966, .184}, Hood);
    g.Box({.431, 0, 1.291}, {.343, .942, .059}, Black);
    g.Box({.407, 0, 1.354}, {.418, .86, .074}, Side);
    g.Tube({.477, .261, 1.386}, {.477, .261, 1.419}, .087, Black, 16);
    g.Tube({.477, .261, 1.419}, {.477, .261, 1.442}, .069, Rail, 16);
    g.Ball({.477, .261, 1.436}, {.068, .068, .051}, Glass, 16, 8);
    for (int i = 0; i < 5; i++)
        g.Box({.417, -.161 + i * .065, 1.398}, {.127, .033, .014}, Black);
    g.Box({-.056, .379, .983}, {.236, .161, .276}, Gunmetal);
    g.Tube({-.091, .379, 1.076}, {-.179, .379, 1.243}, .019, Alloy, 8);
    g.Tube({-.179, .346, 1.243}, {-.179, .413, 1.243}, .034, Black, 9);
    Instruments(g, {.153, -.049, 1.41}, 2);
    Wheel(g, {-.172, -.074, 1.179}, true);
}

// A swept, boxed rudder profile in the XZ plane, midpoint in Y.
static void Foil(FGeo& g, V a, V b, V c, V d, double thickness, C color)
{
    V j(0, thickness * .5, 0);
    g.Quad(a + j, b + j, c + j, d + j, color);
    g.Quad(a - j, d - j, c - j, b - j, color);
    g.Quad(a - j, b - j, b + j, a + j, Tone(color, .77));
    g.Quad(b - j, c - j, c + j, b + j, Tone(color, 1.1));
    g.Quad(c - j, d - j, d + j, c + j, Tone(color, .84));
    g.Quad(d - j, a - j, a + j, d + j, Tone(color, .77));
}

// Tapered cross sections around the X axis.
struct Oval
{
    V p;
    double w, h;
    V At(double a) const { return p + V(0, w * cos(a), h * sin(a)); }
};

static void Barrel(FGeo& g, Oval a, Oval b, C paint, int segments = 14)
{
    for (int i = 0; i < segments; i++)
    {
        double f = Tau * i / segments, t = Tau * (i + 1) / segments;
        g.Quad(a.At(f), a.At(t), b.At(t), b.At(f), paint);
    }
}

static void Helicopter(FGeo& g)
{
    C Airframe(81, 88, 70, 202), Shade(55, 62, 54), Vent(47, 54, 49), Flash(186, 134, 52);
    // Nose and keel.
    Frame post{-2.273, 1.106, 1.951, .749, .791, .181}, rear{-1.483, .527, 1.314, 1.056, 1.15, .167},
        center{1.669, .527, 1.243, 1.056, 1.15, .167}, nose{2.713, .659, 1.098, .774, .961, .151},
        tip{3.211, .679, .937, .265, .321, .087};
    Shell(g, rear, center, Airframe, true, false, true);
    Shell(g, center, nose, Airframe, false, false, true);
    Shell(g, nose, tip, Airframe, false, true);
    Shell(g, post, {-1.48, .526, 2.411, 1.055, 1.143, .164}, Airframe, true, true);
    g.Box({.473, 0, .637}, {3.899, 2.009, .054}, Gunmetal);
    g.Box({2.414, 0, .842}, {.551, 1.663, .364}, Black);
    Shell(g, {-1.503, 2.179, 2.561, 1.129, 1.02, .089}, {1.35, 2.218, 2.486, 1.111, 1.055, .084}, Airframe, true);
    Shell(g, {1.35, 2.218, 2.486, 1.111, 1.055, .084}, {2.279, 2.147, 2.311, .874, .838, .051}, Airframe, false,
          true);
    Shell(g, {-1.482, 2.391, 2.688, .683, .617, .104}, {-.217, 2.431, 2.949, .716, .602, .126}, Shade, true);
    Shell(g, {-.217, 2.431, 2.949, .716, .602, .126}, {.814, 2.393, 2.764, .687, .589, .122}, Airframe, false, true);
    // Tail boom and stabilizers.
    Oval base{{-2.057, 0, 1.531}, .725, .514}, pinch{{-2.934, 0, 1.725}, .42, .372},
        end{{-7.188, 0, 2.028}, .171, .168};
    Barrel(g, pinch, base, Airframe);
    Barrel(g, end, pinch, Airframe);
    for (double x : {.095, .135, .585})
    {
        V p = FMath::Lerp(end.p, pinch.p, x);
        double w = .179 + .248 * x, h = .179 + .20 * x;
        Barrel(g, {p, w, h}, {p + V(.066, 0, -.0046), w + .004, h + .004}, x < .3 ? Flash : Shade);
    }
    Foil(g, {-6.583, 0, 2.061}, {-7.308, 0, 3.319}, {-7.991, 0, 3.285}, {-7.461, 0, 1.925}, .165, Airframe);
    Foil(g, {-7.272, 0, 3.251}, {-7.34, 0, 3.365}, {-7.997, 0, 3.307}, {-7.947, 0, 3.199}, .176, Flash);
    Foil(g, {-6.767, 0, 2.127}, {-7.398, 0, 2.055}, {-7.637, 0, 1.211}, {-7.28, 0, 1.237}, .107, Shade);
    g.Ball({-7.636, 0, 3.352}, {.069, .068, .071}, Red, 7, 5);
    // Shrouded fan.
    V fan(-7.215, .164, 2.321);
    Ring(g, fan, {.797, 0, 0}, {0, 0, .797}, .066, Shade, 22);
    g.Tube(fan - V(0, .27, 0), fan + V(0, .115, 0), .15, Airframe, 12);
    g.Tube(fan + V(0, .116, 0), fan + V(0, .188, 0), .13, Gunmetal, 10, .065);
    for (int i = 0; i < 9; i++)
    {
        double a = Tau * i / 9;
        V r(cos(a), 0, sin(a)), q(-sin(a), 0, cos(a));
        g.Quad(fan + r * .109 - q * .052, fan + r * .109 + q * .052, fan + r * .769 - q * .023,
               fan + r * .769 - q * .129, Black);
    }
    for (double s : {-1., 1.})
    {
        V a(-5.71, s * .056, 1.981), b(-5.187, s * .056, 1.987), c(-5.427, s * 1.451, 1.997),
            d(-5.836, s * 1.451, 1.991);
        V h(0, 0, .054);
        g.Quad(a, b, c, d, Shade);
        g.Quad(a - h, d - h, c - h, b - h, Shade);
        g.Quad(a, d, d - h, a - h, Airframe);
        g.Quad(c, b, b - h, c - h, Airframe);
        g.Beam(c, d, .057, .091, Flash);
        // Twin engine nacelles.
        V centerLine(0, s * .784, 2.665);
        g.Tube(centerLine + V(-1.519, 0, 0), centerLine + V(.573, 0, 0), .281, Airframe, 14, .317);
        g.Tube(centerLine + V(.573, 0, 0), centerLine + V(.719, 0, 0), .319, Shade, 14, .279);
        g.Tube(centerLine + V(.719, 0, 0), centerLine + V(.731, 0, 0), .241, Joint, 14);
        g.Tube(centerLine + V(.731, 0, 0), centerLine + V(.841, 0, 0), .123, Sheet, 12, .061);
        for (int i = 0; i < 7; i++)
        {
            double q = Tau * i / 7;
            V d1(0, cos(q), sin(q));
            g.Beam(centerLine + V(.752, 0, 0) + d1 * .112, centerLine + V(.736, 0, 0) + d1 * .241, .023, .02,
                   Gunmetal);
        }
        V outlet(-1.977, s * .863, 2.729);
        g.Tube(outlet, centerLine + V(-1.377, 0, 0), .193, Gunmetal, 12, .244);
        g.Tube(outlet - V(.09, 0, 0), outlet, .176, Sheet, 12, .221);
        g.Tube(outlet - V(.096, 0, 0), outlet - V(.09, 0, 0), .153, Joint, 12);
        g.Box({-.605, s * 1.058, 2.659}, {.784, .082, .201}, Vent);
        for (int i = 0; i < 7; i++)
            g.Box({-.916 + i * .107, s * 1.105, 2.659}, {.037, .033, .213}, Shade, R(17, 0, 0));
        // Side cargo doors and rescue hoist fairing.
        g.Box({-.373, s * 1.148, 1.55}, {1.885, .056, 1.363}, Shade);
        g.Box({-.442, s * 1.183, 1.522}, {1.655, .028, 1.28}, Airframe);
        g.Box({-.52, s * 1.214, 1.798}, {1.091, .066, .671}, Black);
        g.Box({-.52, s * 1.25, 1.798}, {1.01, .028, .581}, Glass);
        g.Box({-.52, s * 1.27, 1.798}, {.042, .022, .591}, Shade);
        g.Box({-.469, s * 1.214, 2.177}, {2.084, .089, .092}, Shade);
        g.Box({.219, s * 1.247, 1.37}, {.142, .059, .044}, Gunmetal);
        Stencil(g, {-.674, s * 1.207, 1.198}, s, .469);
        for (int i = 0; i < 6; i++)
            g.Box({-.916 + i * .162, s * 1.227, .973}, {.089, .046, .048}, Field);
        // Cockpit framing. Keep the two panes free of opaque geometry.
        g.Beam({.677, s * 1.121, 1.083}, {.693, s * 1.062, 2.269}, .112, .105, Shade);
        g.Beam({1.989, s * 1.117, 1.174}, {1.852, s * .951, 2.27}, .10, .066, Shade);
        g.Beam({2.989, s * .639, .988}, {2.185, s * .847, 2.191}, .072, .066, Shade);
        g.Beam({3.001, s * .63, .988}, {1.979, s * 1.11, 1.221}, .059, .061, Vent);
        g.Beam({1.949, s * 1.109, 1.221}, {.662, s * 1.146, 1.214}, .066, .062, Black);
        g.Tube({2.981, s * .581, .989}, {2.777, s * .541, 1.109}, .013, Black, 6);
        g.Tube({2.801, s * .615, 1.077}, {2.762, s * .061, 1.121}, .01, Rubber, 6);
        g.Box({1.277, s * 1.134, .942}, {1.151, .066, .47}, Airframe);
        g.Box({.937, s * 1.176, 1.078}, {.169, .043, .039}, Black);
        g.Tube({.884, s * 1.071, 2.222}, {1.969, s * .933, 2.193}, .027, Black, 8);
        g.Ball({1.247, s * 1.153, 2.228}, {.064, .047, .046}, s < 0 ? Red : Green, 7, 5);
        // Skids and step.
        V runner(0, s * 1.224, .065);
        g.Tube(runner + V(-2.056, 0, 0), runner + V(1.991, 0, 0), .066, Black, 9);
        g.Tube(runner + V(1.951, 0, 0), runner + V(2.491, 0, .23), .065, Black, 9, .044);
        for (double x : {-1.106, 1.181})
        {
            V foot = runner + V(x, 0, 0);
            g.Tube(foot, foot + V(0, -s * .661, .681), .079, Gunmetal, 9);
            g.Tube(foot - V(.109, 0, 0), foot + V(.109, 0, 0), .086, Shade, 9);
        }
        g.Box({.303, s * 1.127, .412}, {2.384, .332, .048}, Shade);
        for (int i = 0; i < 9; i++)
            g.Box({-.741 + i * .26, s * 1.162, .44}, {.176, .208, .018}, Tire);
        Seat(g, {1.60, s * .46, 1.12}, Rubber);
        Seat(g, {.258, s * .489, 1.12}, Field);
        Instruments(g, {2.384, s * .447, 1.382}, 3);
        g.Tube({2.151, s * .448, .734}, {1.963, s * .448, 1.255}, .031, Gunmetal, 8);
        g.Tube({1.963, s * .448, 1.255}, {1.992, s * .448, 1.406}, .034, Black, 8);
        g.Box({1.985, s * .448, 1.402}, {.063, .078, .073}, Rubber);
        g.Box({1.948, s * .448, 1.422}, {.014, .024, .021}, Brick);
        g.Beam({1.941, s * .053, 2.137}, {2.218, s * .053, 2.132}, .073, .046, Black);
    }
    g.Beam({3.078, 0, .959}, {2.243, 0, 2.197}, .047, .048, Black);
    g.Beam({3.083, -.663, .958}, {3.083, .663, .958}, .061, .064, Black);
    g.Box({2.566, 0, 1.078}, {.261, 1.737, .347}, Black);
    g.Box({2.189, 0, .974}, {1.195, .336, .664}, Rubber);
    for (int j = 0; j < 7; j++)
        for (int i = -2; i <= 2; i++)
            g.Box({1.888 + j * .074, i * .051, 1.315}, {.048, .036, .031}, i == 1 && j == 4 ? Green : Gunmetal);
    // Belly camera and dorsal rotor shaft.
    g.Tube({2.519, 0, .853}, {2.519, 0, .588}, .164, Shade, 10);
    g.Ball({2.519, 0, .566}, {.196, .196, .183}, Gunmetal, 10, 6);
    g.Tube({2.646, 0, .565}, {2.711, 0, .565}, .117, Glass, 10);
    g.Tube({0, 0, 2.761}, {0, 0, 3.133}, .474, Shade, 14, .292);
    g.Tube({0, 0, 3.133}, {0, 0, 3.408}, .129, Sheet, 12);
    g.Tube({0, 0, 3.276}, {0, 0, 3.344}, .249, Black, 12);
    for (int i = 0; i < 5; i++)
    {
        double a = Tau * i / 5;
        V r(cos(a), sin(a), 0);
        g.Tube(V(0, 0, 3.111) + r * .258, V(0, 0, 3.317) + r * .179, .024, Alloy, 6);
    }
}

void Rotor(FGeo& g)
{
    g.Tube({0, 0, -.191}, {0, 0, .049}, .196, Gunmetal, 12);
    g.Tube({0, 0, .047}, {0, 0, .144}, .301, Field, 12, .175);
    for (int i = 0; i < 4; i++)
    {
        double a = Tau * i / 4;
        V r(cos(a), sin(a), 0), q(-sin(a), cos(a), 0), z(0, 0, 1);
        auto P = [&](double x, double y, double h) { return r * x + q * y + z * h; };
        g.Tube(P(.128, 0, 0), P(.784, 0, 0), .083, Sheet, 8, .066);
        g.Tube(P(.188, -.116, -.198), P(.531, -.159, -.008), .024, Alloy, 6);
        g.Beam(P(.321, 0, 0), P(.755, 0, 0), .327, .074, Gunmetal);
        g.Beam(P(.748, 0, 0), P(5.972, 0, .061), .358, .036, Black);
        g.Beam(P(5.53, 0, .058), P(5.665, 0, .059), .361, .042, Bone);
        g.Beam(P(5.945, 0, .061), P(6.295, -.124, .016), .345, .033, Rubber);
        g.Beam(P(6.283, -.12, .016), P(6.423, -.17, -.017), .343, .034, Amber);
    }
}

void Vehicle(FGeo& g, int type)
{
    switch (type)
    {
    case 1:
        Truck(g);
        break;
    case 2:
        Boat(g);
        break;
    case 3:
        Helicopter(g);
        break;
    default:
        break;
    }
}

static void Wing(FGeo& g, V aft, V front, V rootFront, V rootAft, double deep, C paint)
{
    V dz(0, 0, deep), inner = FMath::Lerp(rootAft, rootFront, .68), outer = FMath::Lerp(aft, front, .68);
    g.Quad(aft, outer + dz * .46, inner + dz, rootAft, paint);
    g.Quad(front, rootFront, inner + dz, outer + dz * .46, Tone(paint, 1.08));
    g.Quad(aft, rootAft, inner - dz * .53, outer - dz * .22, Tone(paint, .88));
    g.Quad(front, outer - dz * .22, inner - dz * .53, rootFront, paint);
    g.Quad(aft, outer - dz * .22, front, outer + dz * .46, paint);
    g.Beam(rootFront, front, deep * .16, deep * .19, Gunmetal);
    g.Beam(aft, rootAft, deep * .086, deep * .079, Sheet);
    for (double f : {.27, .61, .848})
    {
        V p = FMath::Lerp(rootAft, aft, f);
        V d = FMath::Lerp(rootFront, front, f) - p;
        g.Tube(p - d * .023, p + d * .231 - dz * .198, deep * .123, paint, 7, deep * .192);
    }
}

void Plane(FGeo& g)
{
    const C Skin(86, 99, 106, 210), Livery(63, 77, 83), Edge(133, 143, 145, 164);
    const Oval sections[] = {
        {{-15.801, 0, 4.105}, .143, .213},  {{-12.936, 0, 3.588}, .643, .761},  {{-3.49, 0, 1.491}, 2.265, 2.411},
        {{11.888, 0, 1.491}, 2.265, 2.411}, {{13.248, 0, 1.381}, 2.162, 2.214}, {{14.306, 0, 1.162}, 1.979, 1.817},
        {{15.264, 0, 1.023}, 1.677, 1.373}, {{15.794, 0, .95}, 1.236, 1.009},   {{16.191, 0, .847}, .794, .669},
        {{16.388, 0, .808}, .438, .392},    {{16.478, 0, .791}, .139, .148}};
    // Interpolate normals through the nose curves and follow them with the
    // windscreen profile so that it stays flush on the formation aircraft.
    constexpr int facets = 36;
    for (int row = 0; row < 10; row++)
    {
        for (int i = 0; i <= facets; i++)
        {
            double a = Tau * i / facets;
            for (int j = 0; j < 2; j++)
            {
                int k = row + j;
                const Oval& o = sections[k];
                V du = sections[FMath::Min(k + 1, 10)].At(a) - sections[FMath::Max(k - 1, 0)].At(a);
                V dv(0, -o.w * sin(a), o.h * cos(a));
                C paint = row == 0 ? Livery : row >= 7 ? Gunmetal : Skin;
                V p = o.At(a);
                int v = g.V(p, (dv ^ du).GetSafeNormal(), paint, {p.X, a * 2});
                if (i && j)
                {
                    g.Face(v - 3, v - 1, v);
                    g.Face(v - 3, v, v - 2);
                }
            }
        }
    }
    g.Tube({16.475, 0, .79}, {16.494, 0, .79}, .146, Gunmetal, 12);
    g.Tube({-15.87, 0, 4.105}, {-15.797, 0, 4.105}, .178, Black, 10);
    // Aft ramp and shadowed cargo opening.
    g.Beam({-3.245, 0, -.076}, {-5.461, 0, -.703}, 3.995, .209, Livery);
    g.Beam({-3.914, 0, -.287}, {-6.089, 0, 1.144}, 3.919, .225, Black);
    g.Box({-5.371, 0, -.577}, {.162, 3.873, .011}, Amber);
    // High stabilizer, tail flash.
    Foil(g, {-7.919, 0, 3.678}, {-12.829, 0, 10.32}, {-15.745, 0, 10.302}, {-14.179, 0, 3.763}, .617, Skin);
    Foil(g, {-12.468, 0, 9.78}, {-12.848, 0, 10.351}, {-15.791, 0, 10.329}, {-15.612, 0, 9.78}, .66, Livery);
    Foil(g, {-11.861, 0, 8.981}, {-12.052, 0, 9.235}, {-15.501, 0, 9.235}, {-15.421, 0, 8.981}, .648, Amber);
    Foil(g, {-13.737, 0, 4.655}, {-14.842, 0, 9.78}, {-15.611, 0, 9.78}, {-14.396, 0, 4.655}, .64, Livery);
    g.Ball({-14.329, 0, 10.391}, {.171, .166, .096}, Red, 8, 4);
    Shell(g, {-1.921, 3.06, 3.942, 1.584, 1.314, .263}, {5.223, 3.06, 4.018, 1.516, 1.219, .263}, Skin, true, true);
    for (double s : {-1., 1.})
    {
        Wing(g, {-15.533, s * 6.66, 9.899}, {-13.747, s * 6.66, 9.899}, {-11.717, 0, 9.796}, {-15.747, 0, 9.796},
             .298, Livery);
        Wing(g, {-3.317, s * 18.516, 3.498}, {-.978, s * 18.516, 3.498}, {5.687, s * 1.168, 3.807},
             {-1.837, s * 1.168, 3.807}, .772, Skin);
        Foil(g, {-2.996, s * 18.451, 3.459}, {-3.369, s * 18.451, 4.194}, {-2.614, s * 18.451, 4.197},
             {-1.366, s * 18.451, 3.493}, .116, Livery);
        g.Ball({-1.261, s * 18.479, 3.534}, {.231, .124, .086}, s < 0 ? Red : Green, 7, 4);
        // Engine pods and bypass intakes.
        for (int i = 0; i < 2; i++)
        {
            double x = i == 0 ? 3.381 : 1.021, y = s * (i == 0 ? 6.073 : 12.419);
            V o(x, y, 1.868);
            V dx(1, 0, 0);
            g.Beam(o + V(-2.141, 0, 1.811), o + V(1.217, 0, .789), .408, .659, Livery);
            g.Tube(o - dx * 1.89, o + dx * 1.74, .853, Skin, 24, 1.049);
            g.Tube(o + dx * 1.74, o + dx * 1.921, 1.049, Edge, 24, .973);
            g.Tube(o + dx * 1.921, o + dx * 1.94, .894, Joint, 24);
            g.Tube(o + dx * 1.94, o + dx * 2.141, .225, Sheet, 12, .061);
            for (int j = 0; j < 18; j++)
            {
                double a = Tau * j / 18;
                V d(0, cos(a), sin(a));
                V tangent(0, -sin(a), cos(a));
                g.Beam(o + dx * 1.958 + d * .189, o + dx * 1.963 + d * .781 + tangent * .215, .061, .044, Rubber);
            }
            g.Tube(o - dx * 2.806, o - dx * 1.886, .52, Gunmetal, 14, .855);
            g.Tube(o - dx * 2.834, o - dx * 2.802, .478, Joint, 14);
            g.Tube(o - dx * 3.149, o - dx * 2.83, .087, Sheet, 12, .255);
            g.Beam(o + V(-1.789, s * .842, .019), o + V(1.31, s * 1.018, .019), .048, .093, Livery);
        }
        auto Pane = [&](double angle, double f)
        {
            double x = FMath::Lerp(14.619, 15.752, f) - 2.55 * pow(angle / 1.37, 2);
            int row = 3;
            while (row < 9 && sections[row + 1].p.X < x)
                row++;
            const Oval& a = sections[row];
            const Oval& b = sections[row + 1];
            double theta = Tau * .25 - s * angle;
            V p = FMath::Lerp(a.At(theta), b.At(theta), (x - a.p.X) / (b.p.X - a.p.X));
            return p + V(.041, .045 * cos(theta), .045 * sin(theta));
        };
        const double cut[] = {.016, .583, .966, 1.365};
        for (int i = 0; i < 3; i++)
        {
            for (int j = 0; j < 4; j++)
            {
                double a = FMath::Lerp(cut[i], cut[i + 1], j * .25);
                double b = FMath::Lerp(cut[i], cut[i + 1], (j + 1) * .25);
                for (int k = 0; k < 3; k++)
                {
                    double f = k / 3., t = (k + 1) / 3.;
                    g.Quad(Pane(a, f), Pane(b, f), Pane(b, t), Pane(a, t), C(14, 26, 34, 170));
                    if (!j)
                        g.Beam(Pane(a, f), Pane(a, t), .069, .072, Livery);
                    if (i == 2 && j == 3)
                        g.Beam(Pane(b, f), Pane(b, t), .069, .072, Livery);
                }
                for (double h : {0., 1.})
                    g.Beam(Pane(a, h), Pane(b, h), .057, .069, Livery);
            }
        }
        g.Tube({14.426, s * 1.802, 1.172}, {14.75, s * 1.842, 1.161}, .148, Black, 12);
        g.Tube({14.75, s * 1.842, 1.161}, {14.766, s * 1.842, 1.161}, .092, Ice, 12);
        g.Tube({3.691, s * 3.252, 3.848}, {4.681, s * 3.252, 3.881}, .187, Black, 10);
        g.Tube({4.681, s * 3.252, 3.881}, {4.701, s * 3.252, 3.881}, .128, Ice, 10);
        // Undercarriage fairing, crew door and portholes.
        g.Ball({3.237, s * 1.791, .396}, {5.087, .824, .907}, Livery, 16, 8);
        g.Box({3.279, s * 2.436, .301}, {5.161, .217, .227}, Gunmetal);
        g.Box({10.3, s * 2.228, 1.146}, {1.266, .106, 2.232}, Livery);
        g.Box({10.3, s * 2.271, 1.146}, {1.189, .068, 2.113}, Skin);
        for (double x : {-2.189, -.39, 3.707, 7.193, 10.301})
        {
            g.Tube({x, s * 2.116, 1.882}, {x, s * 2.313, 1.882}, .278, Livery, 10);
            g.Tube({x, s * 2.313, 1.882}, {x, s * 2.332, 1.882}, .218, Glass, 10);
        }
        Stencil(g, {8.614, s * 2.279, 1.349}, s, 1.568);
        Stencil(g, {-12.421, s * .33, 7.628}, s, 2.127);
        g.Beam({-3.311, s * 1.989, 1.319}, {-5.244, s * 1.919, -.577}, .077, .077, Gunmetal);
    }
}
} // namespace Fleet

namespace Fleet
{
// Corsair-class patrol frigate. Separate upper and lower hull stations give
// the bow its rake and the clear stern a long, level helicopter landing deck.
void Ship(FGeo& g)
{
    C Hull(72, 87, 95, 175), Upper(94, 109, 117, 185), Brightwork(133, 146, 153, 190), Deck(60, 73, 81, 210),
        Coaming(45, 55, 61), Boot(28, 38, 43, 160), White(183, 195, 197);
    struct Station
    {
        double foot, head, w0, w1, d;
    };
    const Station sections[] = {
        {-50.1, -51, 4.27, 5.93, 3.8}, {-43, -43, 5.82, 6.53, 3.8}, {-28, -28, 6.04, 6.68, 3.8},
        {-7, -7, 6.14, 6.80, 4.13},    {15, 15, 6.14, 6.80, 4.93},  {28, 29, 5.64, 6.34, 5.52},
        {37, 39, 3.87, 5.12, 6.03},    {43, 47, 1.94, 3.29, 6.88},  {46, 54, .09, .07, 8.35}};
    for (int i = 1; i < 9; i++)
    {
        const Station& a = sections[i - 1];
        const Station& b = sections[i];
        g.Quad({a.head, -a.w1, a.d}, {b.head, -b.w1, b.d}, {b.head, b.w1, b.d}, {a.head, a.w1, a.d}, Deck);
        for (double s : {-1., 1.})
        {
            V u(a.foot, s * a.w0, -2.36), v(b.foot, s * b.w0, -2.36), p(a.head, s * a.w1, a.d),
                q(b.head, s * b.w1, b.d);
            V start = FMath::Lerp(u, p, 2.95 / (a.d + 2.36)), end = FMath::Lerp(v, q, 2.95 / (b.d + 2.36));
            g.Quad(u, start, end, v, Boot);
            g.Quad(start, p, q, end, Hull);
            g.Beam(p, q, .196, .214, Brightwork);
            V lip(0, 0, .791);
            g.Tube(p + lip, q + lip, .043, Coaming, 5);
            int count = FMath::CeilToInt((q - p).Size() / 3.1);
            for (int j = 0; j < count; j++)
            {
                V pt = FMath::Lerp(p, q, j / double(count));
                g.Tube(pt, pt + lip, .048, Upper, 5);
            }
        }
    }
    for (int i : {0, 8})
    {
        const Station& a = sections[i];
        g.Quad({a.head, -a.w1, a.d}, {a.head, a.w1, a.d}, {a.foot, a.w0, -2.36}, {a.foot, -a.w0, -2.36}, Hull);
    }
    // Stern flight deck, arrestor markings, lights and hangar bay.
    g.Box({-39, 0, 3.82}, {19.54, 10.971, .068}, Coaming);
    Ring(g, {-39, 0, 3.872}, {4.721, 0, 0}, {0, 4.721, 0}, .108, White, 34);
    g.Box({-39, 0, 3.866}, {.537, 3.29, .033}, Amber);
    for (double s : {-1., 1.})
    {
        g.Box({-39, s * 1.52, 3.866}, {4.05, .578, .033}, Amber);
        g.Box({-39, s * 5.61, 3.843}, {21.31, .123, .052}, White);
        for (int j = 0; j < 6; j++)
        {
            V p(-48.82 + j * 3.92, s * 5.896, 3.912);
            g.Box(p, {.32, .19, .146}, j == 0 ? Red : Green);
        }
    }
    Shell(g, {-28.24, 3.778, 10.751, 5.946, 5.133, .51}, {-11.81, 3.9, 10.78, 5.946, 5.141, .51}, Upper, true, true);
    g.Box({-28.332, 0, 7.025}, {.275, 8.59, 6.41}, Coaming);
    g.Box({-28.47, 0, 6.858}, {.119, 8.21, 6.115}, Gunmetal);
    for (int i = 0; i < 9; i++)
        g.Box({-28.551, 0, 4.381 + i * .62}, {.118, 8.186, .088}, Boot);
    g.Box({-26.38, 0, 10.811}, {4.255, 10.394, .256}, Deck);
    g.Box({-24.583, 0, 11.377}, {3.29, 5.129, 1.334}, Brightwork);
    g.Box({-26.301, 0, 11.384}, {.227, 4.631, .689}, Glass);
    // Uptakes and inset grilles.
    Foil(g, {-10.09, 0, 8.633}, {-12.148, 0, 15.863}, {-6.335, 0, 15.863}, {-4.882, 0, 8.633}, 6.866, Upper);
    Foil(g, {-11.744, 0, 14.683}, {-12.231, 0, 16.201}, {-6.483, 0, 16.201}, {-6.073, 0, 14.683}, 7.014, Boot);
    for (double s : {-1., 1.})
    {
        g.Tube({-8.772, s * 1.565, 15.662}, {-9.339, s * 1.565, 16.741}, 1.262, Coaming, 12, .961);
        g.Box({-8.922, s * 3.445, 12.76}, {3.808, .139, 2.549}, Coaming);
        for (int k = 0; k < 6; k++)
            g.Box({-8.922, s * 3.533, 11.79 + .397 * k}, {3.77, .122, .103}, Sheet);
    }
    Shell(g, {-12.45, 3.763, 9.688, 5.456, 4.683, .497}, {9.86, 4.459, 10.193, 5.49, 4.68, .497}, Hull, true, true);
    // Angular bridge and observation room with canted glazing.
    Shell(g, {1.767, 4.363, 13.13, 5.931, 4.62, .841}, {16.776, 4.851, 13.024, 5.931, 4.61, .841}, Upper, true);
    Shell(g, {16.776, 4.851, 13.024, 5.931, 4.61, .841}, {22.867, 5.216, 7.113, 4.582, 4.112, .454}, Upper, false,
          true);
    g.Box({13.37, 0, 12.646}, {10.442, 12.33, .935}, Deck);
    Shell(g, {8.784, 12.551, 15.253, 4.71, 5.49, .283}, {17.12, 12.551, 15.253, 4.71, 5.49, .283}, Brightwork, true,
          true);
    g.Box({13.161, 0, 15.314}, {9.267, 11.392, .277}, Deck);
    g.Box({17.227, 0, 14.059}, {.372, 10.246, 1.651}, Glass, R(-13, 0, 0));
    for (int i = -5; i <= 5; i++)
        g.Box({17.416, i * .997, 14.092}, {.313, .097, 1.927}, Upper, R(-13, 0, 0));
    // Radar platform, trussed mast, crossbars and antennae.
    Foil(g, {1.131, 0, 11.94}, {4.231, 0, 23.049}, {7.293, 0, 23.049}, {10.512, 0, 11.94}, 4.034, Upper);
    g.Box({5.812, 0, 22.917}, {4.517, 5.517, .512}, Deck);
    g.Tube({5.812, 0, 22.963}, {5.812, 0, 27.353}, .379, Brightwork, 9, .227);
    g.Box({5.812, 0, 26.171}, {1.37, 6.27, .33}, Upper);
    g.Box({5.812, 0, 27.438}, {.762, 3.038, .712}, Coaming, R(0, 31, 0));
    g.Tube({5.812, 0, 27.527}, {5.812, 0, 30.892}, .109, Upper, 7, .069);
    g.Ball({5.812, 0, 30.964}, {.145, .145, .176}, Red, 7, 5);
    for (double s : {-1., 1.})
    {
        g.Beam({5.813, s * 1.917, 20.511}, {5.813, s * 6.177, 20.511}, .651, .27, Brightwork);
        g.Beam({5.813, s * 1.917, 17.716}, {5.813, s * 5.594, 20.483}, .16, .19, Upper);
        g.Beam({5.813, s * 1.937, 23.074}, {5.813, s * .051, 26.264}, .18, .18, Brightwork);
        g.Box({5.812, s * 2.087, 17.111}, {3.44, .267, 3.143}, Sheet);
        g.Box({5.812, s * 2.216, 17.111}, {3.16, .147, 2.832}, Deck);
        g.Tube({5.812, s * 5.67, 20.656}, {5.812, s * 5.67, 24.884}, .072, Sheet, 6, .037);
        g.Tube({5.812, s * 3.222, 20.627}, {5.812, s * 3.222, 22.763}, .127, Upper, 7, .076);
        g.Tube({5.812, s * 3.058, 26.237}, {5.812, s * 3.058, 28.287}, .064, Sheet, 6, .037);
        g.Beam({5.812, s * 2.497, 22.819}, {-21.186, s * 3.301, 12.647}, .045, .045, Sheet);
        // Bridge wings, sidelights, flags and satellite domes.
        g.Box({12.946, s * 5.254, 14.113}, {7.497, .256, 1.779}, Glass, R(0, 0, 16 * s));
        for (int i = 0; i < 8; i++)
            g.Box({9.066 + i * 1.061, s * 5.39, 14.109}, {.126, .223, 1.977}, Upper, R(0, 0, 16 * s));
        g.Box({14.043, s * 6.112, 13.217}, {3.884, .298, .638}, Brightwork);
        g.Box({14.043, s * 6.289, 13.273}, {.757, .177, .316}, s < 0 ? Red : Green);
        g.Tube({11.021, s * 3.578, 15.329}, {11.021, s * 3.578, 16.211}, .484, Hull, 9);
        g.Ball({11.021, s * 3.578, 16.678}, {.971, .971, .947}, White, 10, 6);
        g.Tube({-19.822, s * 3.487, 10.642}, {-19.822, s * 3.487, 12.361}, .584, Deck, 9);
        g.Ball({-19.822, s * 3.487, 13.295}, {1.312, 1.312, 1.273}, White, 10, 6);
        g.Tube({-23.551, s * 4.616, 10.679}, {-24.184, s * 4.616, 16.973}, .073, Sheet, 6, .048);
        // Recessed boat bays, folding davits, flotation canisters.
        g.Box({-4.661, s * 5.277, 6.458}, {10.968, .664, 3.735}, Boot);
        g.Box({-4.661, s * 5.681, 8.383}, {11.198, .773, .307}, Deck);
        g.Tube({-8.579, s * 5.928, 6.032}, {-1.715, s * 5.928, 6.032}, .55, Rubber, 8);
        g.Tube({-1.715, s * 5.928, 6.032}, {-.66, s * 5.928, 6.306}, .55, Rubber, 8, .192);
        for (double x : {-8.779, -2.227})
            g.Beam({x, s * 5.215, 4.551}, {x, s * 6.436, 8.119}, .313, .436, Upper);
        for (int i = 0; i < 5; i++)
        {
            double x = -26.231 + i * 1.426;
            g.Tube({x, s * 5.312, 8.196}, {x, s * 6.201, 8.196}, .431, White, 8);
            g.Tube({x, s * 6.19, 8.196}, {x, s * 6.266, 8.196}, .268, Upper, 8);
        }
        // Hull numbers applied just above the boot stripe.
        V num(7.866, s * 6.699, 2.912);
        for (V d : {V(-.707, 0, 0), V(.818, 0, 0)})
            g.Box(num + d, {.277, .147, 2.003}, White, R(0, 0, 5 * s));
        for (double h : {-.867, .867})
            g.Box(num + V(.041, s * h * .083, h), {1.697, .147, .268}, White);
        g.Box(num + V(s * 1.911, 0, 0), {.302, .152, 2.059}, White, R(0, 0, 5 * s));
        for (int j = 0; j < 8; j++)
            g.Box({4.101 + j * 1.61, s * 5.665, 8.653}, {.823, .258, .567}, Glass, R(0, 0, -8 * s));
    }
    // Weather deck coamings, capstans and low-profile forward housing.
    g.Tube({32.118, 0, 5.627}, {32.118, 0, 6.471}, 2.574, Coaming, 12);
    Shell(g, {29.583, 6.191, 8.978, 2.618, 1.92, .441}, {33.788, 6.191, 8.677, 2.593, 1.862, .421}, Upper, true);
    Shell(g, {33.788, 6.191, 8.677, 2.593, 1.862, .421}, {35.72, 6.191, 7.144, 1.781, 1.449, .214}, Upper, false,
          true);
    g.Box({25.628, 0, 5.636}, {4.128, 6.432, .871}, Hull);
    for (int i = 0; i < 4; i++)
        g.Box({24.132 + i, 0, 6.127}, {.838, 6.338, .162}, Deck);
    for (double x : {41., 44.})
    {
        g.Tube({x, 0, 6.027}, {x, 0, 7.117}, .419, Coaming, 8);
        g.Tube({x, 0, 7.079}, {x, 0, 7.268}, .625, Deck, 8);
    }
    g.Tube({52.793, 0, 7.902}, {52.793, 0, 11.737}, .079, Sheet, 6);
    g.Ball({52.793, 0, 11.771}, {.13, .13, .159}, Ice, 6, 4);
    g.Tube({-50.846, 0, 3.728}, {-51.529, 0, 8.327}, .089, Sheet, 6);
    for (int i = 0; i < 3; i++)
    {
        V p(-51.477 + i * .059, 0, 7.865 - i * .383), h(.059, 0, -.383);
        V q = p + V(-1.21, .227, .157), r = p + V(-2.237, -.193, -.136);
        C paint = i == 0 ? White : i == 1 ? Brick : Deck;
        g.Quad(p, q, q + h, p + h, paint);
        g.Quad(q, r, r + h, q + h, paint);
    }
}
} // namespace Fleet
