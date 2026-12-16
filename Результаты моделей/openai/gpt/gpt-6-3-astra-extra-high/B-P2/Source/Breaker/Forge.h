#pragma once
#include "CoreMinimal.h"

struct FGeo
{
    TArray<FVector> P, N;
    TArray<int32> I;
    TArray<FVector2D> UV;
    TArray<FColor> C;
    int V(FVector p, FVector n, FColor col, FVector2D uv)
    {
        P.Add(p * 100.);
        N.Add(n);
        UV.Add(uv);
        return C.Add(col);
    }
    void Face(int a, int b, int c)
    {
        I.Add(a);
        I.Add(c);
        I.Add(b);
    }
    void Polygon(FVector a, FVector b, FVector c, FVector d, FColor col, bool quad)
    {
        FVector n = ((b - a) ^ (c - a)).GetSafeNormal(1.e-20);
        if (n.IsNearlyZero())
            n = ((c - a) ^ (d - a)).GetSafeNormal(1.e-20);
        if (n.IsNearlyZero())
            return;
        FVector u = FMath::Abs(n.Z) > .72 ? FVector(1, 0, 0) : FVector(-n.Y, n.X, 0).GetSafeNormal(1.e-20);
        FVector v = n ^ u;
        auto Add = [&](FVector p) { return V(p, n, col, {p | u, p | v}); };
        int k = Add(a);
        Add(b);
        Add(c);
        Face(k, k + 1, k + 2);
        if (quad)
        {
            Add(d);
            Face(k, k + 2, k + 3);
        }
    }
    void Quad(FVector a, FVector b, FVector c, FVector d, FColor col) { Polygon(a, b, c, d, col, true); }
    void Tri(FVector a, FVector b, FVector c, FColor col) { Polygon(a, b, c, c, col, false); }
    void Box(FVector p, FVector size, FColor col, FRotator rot = FRotator::ZeroRotator)
    {
        FVector x = rot.RotateVector({size.X * .5, 0, 0}), y = rot.RotateVector({0, size.Y * .5, 0}),
                z = rot.RotateVector({0, 0, size.Z * .5});
        for (double s : {1., -1.})
        {
            FVector q = p + z * s;
            Quad(q - x - y * s, q + x - y * s, q + x + y * s, q - x + y * s, col);
            q = p + x * s;
            Quad(q - y - z * s, q + y - z * s, q + y + z * s, q - y + z * s, col);
            q = p + y * s;
            Quad(q - z - x * s, q + z - x * s, q + z + x * s, q - z + x * s, col);
        }
    }
    void Beam(FVector a, FVector b, double w, double h, FColor c)
    {
        Box((a + b) * .5, {(b - a).Size(), w, h}, c, (b - a).Rotation());
    }
    void VaryTubeNormals(int start, FVector u, FVector v, FVector slope)
    {
        N[start] = N[start + 3] = (u + slope).GetSafeNormal();
        N[start + 1] = N[start + 2] = (v + slope).GetSafeNormal();
    }
    void Tube(FVector a, FVector b, double r, FColor c, int sides = 10, double end = -1)
    {
        if (end < 0)
            end = r;
        FVector z = (b - a).GetSafeNormal(1.e-20), x, y;
        z.FindBestAxisVectors(x, y);
        y = z ^ x;
        auto Rad = [&](double i)
        {
            double t = i * 2 * PI / sides;
            return x * cos(t) + y * sin(t);
        };
        FVector u = x;
        for (int j = 1; j <= sides; j++)
        {
            FVector v = Rad(j);
            int start = P.Num();
            Quad(a + u * r, a + v * r, b + v * end, b + u * end, c);
            if (sides >= 9 && P.Num() == start + 4)
            {
                VaryTubeNormals(start, u, v, z * ((r - end) / FMath::Max(.0001, (a - b).Size())));
            }
            if (j > 1 && j < sides)
            {
                Tri(a + x * r, a + v * r, a + u * r, c);
                Tri(b + x * end, b + u * end, b + v * end, c);
            }
            u = v;
        }
    }
    void Ball(FVector p, FVector r, FColor c, int sides = 10, int rings = 6, FRotator rot = FRotator::ZeroRotator)
    {
        int k = P.Num();
        for (int j = 0; j <= rings; j++)
            for (int i = 0; i <= sides; i++)
            {
                double a = i * 2. * PI / sides, b = PI * (j / double(rings) - .5);
                FVector n(cos(a) * cos(b), sin(a) * cos(b), sin(b));
                int id = V(p + rot.RotateVector(n * r), rot.RotateVector(n), c, {a * r.X, b * r.Z});
                if (i && j)
                {
                    if (j > 1)
                        Face(id - sides - 2, id - sides - 1, id);
                    if (j < rings)
                        Face(id - sides - 2, id, id - 1);
                }
            }
        (void)k;
    }
};
namespace Fleet
{
void Vehicle(FGeo&, int);
void Cabin(FGeo&);
void Plane(FGeo&);
void Rotor(FGeo&);
} // namespace Fleet
namespace Sites
{
void Building(FGeo&, int, int);
void Prop(FGeo&, int);
} // namespace Sites
namespace Kit
{
void View(FGeo&, int);
void Soldier(FGeo&, int);
void Canopy(FGeo&);
FVector Aim(int);
FVector Tip(int);
} // namespace Kit
namespace Kit
{
void Rig(FGeo&, int);
}
namespace Fleet
{
void Ship(FGeo&);
}
namespace Harbor
{
void Prop(FGeo&, int);
}
