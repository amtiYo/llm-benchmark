#include "Match.h"
#include "StaticMeshAttributes.h"
#include "MeshDescription.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Camera/CameraComponent.h"
#include "Engine/Texture2D.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"

UStaticMesh* FMatch::Asset(int key)
{
    if (auto m = library.Find(key))
        return *m;
    FGeo g;
    if (key >= 260)
        Harbor::Prop(g, key - 260);
    else if (key == 250)
        Fleet::Ship(g);
    else if (key >= 240)
        Kit::Rig(g, key - 240);
    else if (key < 100)
        Sites::Building(g, key / 6, key % 6);
    else if (key < 200)
        Sites::Prop(g, key - 100);
    else if (key < 210)
        Grove::Plant(g, key - 200);
    else if (key < 220)
        Kit::Soldier(g, key - 210);
    else if (key < 224)
        Kit::View(g, key - 220);
    else if (key == 225)
        Kit::Canopy(g);
    else if (key <= 233)
        Fleet::Vehicle(g, key - 230);
    else if (key == 234)
        Fleet::Rotor(g);
    else if (key == 235)
        Fleet::Plane(g);
    else if (key == 236)
        Fleet::Cabin(g);
    else if (key == 237)
    {
        for (int i : {-1, 1})
        {
            g.Beam(V(.18, .22 * i, -.37), V(.05, .37 * i, .51), .038, .015, C(55, 58, 43));
            g.Beam(V(.05, .37 * i, .51), V(-.12, .41 * i, 1.2), .024, .012, C(72, 73, 53));
            g.Box(V(.13, .28 * i, -.018), V(.057, .053, .088), C(101, 95, 69));
        }
    }
    else if (key == 238)
    {
        g.Box({0, 0, .62}, {1.4, 1.4, 1.24}, C(75, 84, 66));
        for (double i : {-.5, .5})
        {
            g.Box({i, 0, .65}, {.09, 1.45, 1.31}, C(218, 108, 33));
            g.Box({0, i, .65}, {1.45, .09, 1.31}, C(215, 102, 33));
        }
        Kit::Canopy(g);
    }
    check(g.P.Num());
    FMeshDescription md;
    FStaticMeshAttributes attr(md);
    attr.Register();
    auto uv = attr.GetVertexInstanceUVs();
    uv.SetNumChannels(1);
    auto normal = attr.GetVertexInstanceNormals();
    auto tangent = attr.GetVertexInstanceTangents();
    auto sign = attr.GetVertexInstanceBinormalSigns();
    auto color = attr.GetVertexInstanceColors();
    auto pos = attr.GetVertexPositions();
    md.ReserveNewVertices(g.P.Num());
    md.ReserveNewVertexInstances(g.P.Num());
    md.ReserveNewTriangles(g.I.Num() / 3);
    md.ReserveNewPolygons(g.I.Num() / 3);
    md.ReserveNewEdges(g.I.Num());
    FPolygonGroupID group = md.CreatePolygonGroup();
    for (int i = 0; i < g.P.Num(); ++i)
    {
        auto v = md.CreateVertex();
        pos[v] = FVector3f(g.P[i]);
        auto a = md.CreateVertexInstance(v);
        FVector3f n = FVector3f(g.N[i]);
        normal[a] = n;
        tangent[a] = (FMath::Abs(n.Z) > .9f ? FVector3f(1, 0, 0) ^ n : FVector3f(0, 0, 1) ^ n).GetSafeNormal();
        sign[a] = 1;
        uv.Set(a, 0, FVector2f(g.UV[i]));
        auto c = g.C[i];
        // Runtime static meshes convert their colour buffer to sRGB on upload.
        // Leave the alpha material channel linear.
        auto Tone = [key](int x)
        {
            float t = x / 255.f;
            float exponent = key == 263 || key == 206 || key == 205 ? 2.15f : key >= 200 && key < 205 ? 1.13f : 1.55f;
            return FMath::Pow(t, exponent);
        };
        color[a] = FVector4f(Tone(c.R), Tone(c.G), Tone(c.B), c.A / 255.f);
    }
    for (int i = 0; i < g.I.Num(); i += 3)
    {
        FVertexInstanceID ids[] = {FVertexInstanceID(g.I[i]), FVertexInstanceID(g.I[i + 1]),
                                   FVertexInstanceID(g.I[i + 2])};
        md.CreateTriangle(group, ids);
    }
    auto* m = NewObject<UStaticMesh>(mode);
    m->GetStaticMaterials().Add(FStaticMaterial(key >= 200 && key <= 204 ? leaves : metal));
    m->SetNumSourceModels(1);
    m->GetSourceModel(0).BuildSettings.bUseFullPrecisionUVs = true;
    UStaticMesh::FBuildMeshDescriptionsParams params;
    params.bFastBuild = true;
    params.bCommitMeshDescription = false;
    params.bMarkPackageDirty = false;
    m->BuildFromMeshDescriptions({&md}, params);
    mode->Bank.Add(m);
    library.Add(key, m);
    UE_LOG(LogTemp, Display, TEXT("FORGE %d | %d triangles"), key, g.I.Num() / 3);
    return m;
}
SM* FMatch::Place(int key, V p, R r, double size, double limit)
{
    SM* m = Part<SM>();
    m->SetStaticMesh(Asset(key));
    Pose(m, p, r, size);
    if (limit > 0)
        m->SetCullDistance(limit * 100.);
    return m;
}
ISM* FMatch::Batch(int key, double far)
{
    auto* m = Part<ISM>();
    m->SetStaticMesh(Asset(key));
    if (far)
        m->SetCullDistances(far * 80, far * 100);
    return m;
}
void FMatch::Surface(PM* mesh, FGeo& g, UMaterialInterface* mat)
{
    mesh->CreateMeshSection(0, g.P, g.I, g.N, g.UV, g.C, {}, false);
    mesh->SetMaterial(0, mat);
}
void FMatch::Setup()
{
    auto Material = [&](const TCHAR* path)
    {
        auto* mat = LoadObject<UMaterialInterface>(nullptr, path);
        mode->Bank.Add(mat);
        return mat;
    };
    metal = Material(TEXT("/Game/M_Forge.M_Forge"));
    land = Material(TEXT("/Game/M_Island.M_Island"));
    sky = Material(TEXT("/Game/M_Cloud.M_Cloud"));
    water = Material(TEXT("/Game/M_Ocean.M_Ocean"));
    mist = Material(TEXT("/Game/M_Mist.M_Mist"));
    leaves = Material(TEXT("/Game/M_Flora.M_Flora"));
    if (!leaves)
        leaves = metal;
    camera = world->SpawnActor<ACameraActor>();
    pc->bAutoManageActiveCameraTarget = false;
    pc->SetViewTarget(camera);
    pc->bShowMouseCursor = false;
    pc->SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
    pc->ConsoleCommand(TEXT("DisableAllScreenMessages"));
    auto* cam = camera->GetCameraComponent();
    cam->bConstrainAspectRatio = false;
    auto& pp = cam->PostProcessSettings;
#define SETPP(name, value)                                                                                           \
    pp.bOverride_##name = true;                                                                                      \
    pp.name = value
    SETPP(AutoExposureMethod, AEM_Manual);
    SETPP(AutoExposureApplyPhysicalCameraExposure, false);
    SETPP(AutoExposureBias, 0.f);
    SETPP(VignetteIntensity, .38f);
    SETPP(BloomIntensity, .28f);
    SETPP(AmbientOcclusionIntensity, 1.3f);
    SETPP(AmbientOcclusionRadius, 70.f);
    SETPP(ColorSaturation, FVector4(1, 1, 1, .91));
    SETPP(ColorContrast, FVector4(1, 1, 1, 1.055));
    SETPP(SceneFringeIntensity, .18f);
#undef SETPP
    dome = Part<PM>();
    dome->SetCastShadow(false);
    FGeo s;
    for (int y = 0; y <= 48; y++)
        for (int x = 0; x <= 96; x++)
        {
            double u = x / 96., v = y / 48.;
            V n = R(90 - v * 180, u * 360 - 180, 0).Vector();
            int k = s.V(n * 12500., -n, C::White, {u, v});
            if (x && y)
            {
                s.Face(k - 98, k - 97, k);
                s.Face(k - 98, k, k - 1);
            }
        }
    Surface(dome, s, sky);
    auto* sun = Part<UDirectionalLightComponent>();
    sun->SetWorldRotation(R(-36., -134., 0));
    sun->SetIntensity(4.7f);
    sun->SetLightColor(FLinearColor(1, .876, .74));
    sun->SetLightSourceAngle(1.7);
    sun->SetDynamicShadowDistanceMovableLight(18000.f);
    sun->SetDynamicShadowCascades(3);
    auto* fog = Part<UExponentialHeightFogComponent>();
    fog->SetFogDensity(.021);
    fog->SetFogHeightFalloff(.24);
    fog->SetFogInscatteringColor(FLinearColor(.49, .65, .76));
    fog->SetStartDistance(4200);
    fog->SetFogCutoffDistance(900000);
    fog->SetDirectionalInscatteringColor(FLinearColor(.86, .64, .44));
    skylight = Part<USkyLightComponent>();
    skylight->SetIntensity(.64f);
    skylight->SetLowerHemisphereColor(FLinearColor(.19, .178, .155));
    skylight->RecaptureSky();
    ocean = Part<PM>();
    ocean->SetCastShadow(false);
    storm = Part<PM>();
    storm->SetCastShadow(false);
    fx = Part<PM>();
    fx->SetCastShadow(false);
    streak = Part<PM>();
    streak->SetCastShadow(false);
    for (int i = 0; i < 6; i++)
    {
        auto* l = Part<UPointLightComponent>();
        l->SetUseInverseSquaredFalloff(false);
        l->SetLightFalloffExponent(3.0f);
        l->SetCastShadows(false);
        l->SetAttenuationRadius(i == 5 ? 330 : 480);
        l->SetLightColor(i == 0   ? FLinearColor(1, .045, .009)
                         : i == 1 ? FLinearColor(.12, 1., .51)
                         : i == 5 ? FLinearColor(1, .45, .11)
                                  : FLinearColor(.72, .86, 1));
        l->SetIntensity(i == 5 ? 0 : i < 2 ? 10. : 2.6);
        lights.Add(l);
    }
    flash = lights[5];
}
static int GridIndex(int x, int y)
{
    return FMath::Clamp(x, 0, Grid) + FMath::Clamp(y, 0, Grid) * (Grid + 1);
}
double FMatch::H(double x, double y) const
{
    double a = x * .5 + Half, b = y * .5 + Half;
    int i = FMath::FloorToInt(a), j = FMath::FloorToInt(b);
    auto f = [&](int k)
    { return FMath::Lerp(double(heights[GridIndex(i, k)]), double(heights[GridIndex(i + 1, k)]), a - i); };
    return FMath::Lerp(f(j), f(j + 1), b - j);
}
void FMatch::Chunk(int x, int y)
{
    FGeo g;
    for (int j = y * 64; j <= y * 64 + 64; j++)
        for (int i = x * 64; i <= x * 64 + 64; i++)
        {
            int k = GridIndex(i, j);
            double h = heights[k];
            V n = V(heights[GridIndex(i - 1, j)] - heights[GridIndex(i + 1, j)],
                    heights[GridIndex(i, j - 1)] - heights[GridIndex(i, j + 1)], 4)
                      .GetSafeNormal();
            double rock = Smooth(.994, .917, n.Z);
            double shore = Smooth(4.5, 1.2, h);
            V p((i - Half) * 2., (j - Half) * 2., h);
            double a = .76 + .23 * FMath::PerlinNoise2D({p.X * .04, p.Y * .04});
            int v = g.V(p, n,
                        C(255 * rock, 255 * shore, 255 * FMath::Max(roads[k], scars[k]),
                          255 * Clamp01(a * Smooth(-.25, 1.25, h))),
                        {p.X, p.Y});
            if (i > x * 64 && j > y * 64)
            {
                g.Face(v - 66, v - 65, v);
                g.Face(v - 66, v, v - 1);
            }
        }
    auto* m = soil[x + y * 8];
    Surface(m, g, land);
}
void FMatch::Terrain()
{
    V offset(Rand(-512, 512), Rand(-512, 512), 0);
    auto noise = [offset](V p, double f) { return FMath::PerlinNoise2D({p.X * f + offset.X, p.Y * f + offset.Y}); };
    heights.SetNumZeroed((Grid + 1) * (Grid + 1));
    roads.SetNumZeroed(heights.Num());
    scars.SetNumZeroed(heights.Num());
    for (int j = 0; j <= Grid; j++)
        for (int i = 0; i <= Grid; i++)
        {
            V p((i - Half) * 2., (j - Half) * 2., 0);
            double d = p.Size() + noise(p, .005) * 128 + noise(p, .014) * 39 + noise(p, .043) * 14;
            double angle = atan2(p.Y, p.X);
            d += Smooth(220., 370., p.Size()) * (29 * sin(angle * 3 + offset.X) + 18 * cos(angle * 5 + offset.Y));
            d = FMath::Max(d, p.Size() * 2 - 482.);
            double coast = FMath::Clamp((411 - d) * .18, -19., 12.);
            double h = coast + Smooth(380, 200, d) * (31 + noise(p, .0045) * 48 + noise(p, .011) * 22) +
                       Smooth(404, 328, d) * (noise(p, .025) * 8 + noise(p, .051) * 2.1 + noise(p, .135) * .68);
            heights[GridIndex(i, j)] = h;
        }
    towns.Add(Ground(V(Rand(-38, 38), Rand(-38, 38), 0)));
    double rot = Rand(0, 42);
    for (int i = 0; i < 8; i++)
    {
        V v = Dir(rot + i * 45 + Rand(-8, 8));
        double dist = Rand(210, 315);
        if (i == 3 || i == 6)
            dist = 375;
        while (H(v * dist) < 8 && dist > 150)
            dist -= 4;
        towns.Add(Ground(v * dist));
    }
    safe = Flat(towns[Pick(9)]) * .52;
    for (int j = 0; j <= Grid; j++)
        for (int i = 0; i <= Grid; i++)
        {
            V p((i - Half) * 2., (j - Half) * 2., 0);
            int k = GridIndex(i, j);
            double h = heights[k];
            for (int t = 0; t < towns.Num(); t++)
            {
                V a = towns[t];
                double d = Dist(p, a);
                h = FMath::Lerp(h, a.Z, Smooth(78, 36, d));
                if (t == 0)
                    continue;
                for (int q = 0; q < 2; q++)
                {
                    V b = towns[q ? (t % 8 + 1) : 0], v = Flat(b - a);
                    double s = Clamp01(((p - a) | v) / v.SizeSquared());
                    double w = Dist(p, a + v * s);
                    if (w < 6 && d > 30 && Dist(p, b) > 30 && h > 2.2)
                    {
                        roads[k] = FMath::Max(roads[k], float(Smooth(5, 2.1, w)));
                    }
                }
            }
            heights[k] = h;
        }
    FGeo sea;
    for (int j = -1; j <= 257; ++j)
        for (int i = -1; i <= 257; i++)
        {
            double x = i < 0     ? -8000.
                       : i > 256 ? 8000.
                                 : (i - 128) * 4.,
                   y = j < 0     ? -8000.
                       : j > 256 ? 8000.
                                 : (j - 128) * 4.;
            double h = H(x, y);
            int k = sea.V({x, y, 0}, V::UpVector, C(255 * Smooth(-9, 0, h), 255 * Smooth(-2., .15, h), 0), {x, y});
            if (i >= 0 && j >= 0)
            {
                sea.Face(k - 260, k - 259, k);
                sea.Face(k - 260, k, k - 1);
            }
        }
    Surface(ocean, sea, water);
    for (int i = 0; i < 64; i++)
    {
        soil.Add(Part<PM>());
        Chunk(i % 8, i / 8);
    }
}
void FMatch::Crater(V p, double r)
{
    if (H(p) < .2)
        return;
    int a = FMath::RoundToInt(Half + p.X * .5), b = FMath::RoundToInt(Half + p.Y * .5);
    int n = FMath::CeilToInt(r * .6);
    for (int j = b - n; j <= b + n; j++)
        for (int i = a - n; i <= a + n; i++)
        {
            int k = GridIndex(i, j);
            double f = Dist(p, {(i - Half) * 2., (j - Half) * 2., 0}) / r;
            heights[k] -=
                (1. - scars[k] * .97) * r * (.34 * Smooth(.97, 0, f) - .045 * Smooth(.24, 0, FMath::Abs(f - .86)));
            scars[k] = FMath::Max(scars[k], float(Smooth(1.16, .65, f)));
        }
    for (int j = FMath::Max(0, (b - n - 2) / 64); j <= FMath::Min(7, (b + n + 2) / 64); j++)
        for (int i = FMath::Max(0, (a - n - 2) / 64); i <= FMath::Min(7, (a + n + 2) / 64); i++)
            Chunk(i, j);
}
int FMatch::Obstacle(V p, V e, SM* m, int house, int part, double hp)
{
    return boxes.Add({p - e, p + e, m, house, part, hp});
}
void FMatch::Collect(V p, int gun, bool rare)
{
    SM* crate = Place(100 + 16 * (rare ? 2 : gun % 2), p, R::ZeroRotator, 1, 160);
    loot.Add({p, gun, crate, rare});
}
void FMatch::City()
{
    auto Vehicle = [&](V p, int type, double yaw)
    {
        auto& v = craft.AddDefaulted_GetRef();
        v.type = type;
        v.p = p;
        v.yaw = yaw;
        v.hp = type == 1 ? 255 : 190;
        v.body = Place(230 + type, p, R(0, yaw, 0));
        if (type == 3)
            v.blades = Place(234, p + V(0, 0, 3.54));
    };
    auto Prop = [&](V p, int type, V size, double hp)
    {
        SM* mesh = Place(100 + type, p);
        Obstacle(p + V(0, 0, size.Z * .5), .5 * size, mesh, -1, 10 + type, hp);
    };
    for (int t = 0; t < towns.Num(); t++)
    {
        V a = towns[t];
        auto placeSolid = [&](int kind, V where, V size, double hp)
        {
            SM* obj = Place(260 + kind, where);
            Obstacle(where + V(0, 0, size.Z * .5), .5 * size, obj, -1, 50 + kind, hp);
        };
        if (t != 8)
        {
            for (int j = -2; j <= 2; j++)
                Place(263, a + V(.0, j * 10., .044), R(0, 90, 0));
            for (int side : {-1, 1})
                for (int y : {-7, 5, 21})
                {
                    if ((side == -1 && y != -7) || (side == 1 && y < 0))
                        continue;
                    placeSolid(4, a + V(side * 5.2, y * 1., 0), V(.29, .29, 9.5), 61);
                }
        }
        if (t % 2 == 0)
            placeSolid(5, a + V(-6.5, 19, 0), V(5, 5, 3.55), 145);
        placeSolid(6, a + V(9, 8, .01), V(5.4, 2.2, 1.98), 95);
        if (t == 3 || t == 6 || t == 8)
        {
            V tent = a + V(0, 27, 0);
            SM* obj = Place(267, tent);
            for (double sign : {-1., 1.})
            {
                Obstacle(tent + V(0, sign * 2.96, 1.2), V(4, .05, 1.2), obj, -1, 57, 58);
                for (double f : {-1., 1.})
                    Obstacle(tent + V(sign * 4, f * 2, 1.2), V(.06, 1, 1.2), obj, -1, 57, 58);
            }
            Obstacle(tent + V(0, 0, 2.85), V(4, 3, .44), obj, -1, 57, 55);
            Collect(tent, 1 + Pick(3));
        }
        int landMark = t == 4 ? 4 : t == 3 || t == 0 ? 3 : t % 2 ? 7 : 6;
        Prop(a + V(-8, 9, 0), landMark,
             landMark == 4   ? V(6, 6, 25)
             : landMark == 3 ? V(2, 2, 31)
             : landMark == 6 ? V(7, 7, 6.8)
                             : V(4, 4, 10),
             landMark == 6 ? 85 : 540);
        Collect(a + V(1, 6, .05), 1 + Pick(3), true);
        for (int j = 0; j < 6; j++)
        {
            if (j > 2 && Rand() < .22)
                continue;
            V p = a + V(j % 2 ? -20 : 20, (j / 2 - 1) * 15, 0);
            int house = houses.Add(boxes.Num());
            int type = ((j + 2 * t + Pick(2)) % 4) + Pick(2) * 4;
            auto O = [&](V c, V s, SM* m, int i) { Obstacle(p + c, s * .5, m, house, i, i == 5 ? 185 : 92); };
            for (int i = 0; i < 6; i++)
            {
                SM* m = Place(type * 6 + i, p);
                if (i == 0)
                {
                    O({0, 0, -.55}, {10, 8, 1.16}, m, 0);
                    continue;
                }
                if (i == 5)
                {
                    O({0, 0,
                       3.65 + (type % 4 == 0   ? .46
                               : type % 4 == 2 ? .29
                                               : 0.)},
                      {10.4, 8.4,
                       .38 + (type % 4 == 0   ? .92
                              : type % 4 == 2 ? .58
                                              : 0.)},
                      m, i);
                    continue;
                }
                if (i < 3)
                {
                    double x = i == 1 ? -4.87 : 4.87;
                    for (int s : {-1, 1})
                        O({x, s * 2.55, 1.8}, {.26, 2.9, 3.6}, m, i);
                    O({x, 0, 3.05}, {.26, 2.2, 1.1}, m, i);
                }
                else
                {
                    double y = i == 3 ? -3.87 : 3.87;
                    O({0, y, .525}, {10, .26, 1.05}, m, i);
                    O({0, y, 3.}, {10, .26, 1.2}, m, i);
                    O({0, y, 1.72}, {2.6, .26, 1.35}, m, i);
                    for (int s : {-1, 1})
                        O({s * 4.35, y, 1.72}, {1.3, .26, 1.35}, m, i);
                }
            }
            Collect(p + V(Rand(-1, 1), 2, .05), 1 + Pick(3));
            Prop(p + V(j % 2 ? 9 : -9, 4, 0), Pick(2) ? 2 : 5, {3, .6, 1.1}, 85);
        }
        Prop(a + V(-6, -19, 0), 1, {6, 2.5, 2.6}, 185);
        Prop(a + V(-5, -14, 0), 1, {6, 2.5, 2.6}, 185);
        Collect(a + V(-5, -9, 0), 1 + Pick(3));
        Collect(a + V(6, 1, 0), 1 + Pick(3));
        Vehicle(a + V(-7, 0, .08), 1, 0);
        if (t == 0 || t == 3 || t == 5 || t == 7)
            Vehicle(a + V(5, -16, .09), 3, -90);
        if (t == 0)
            continue;
        V d = a.GetSafeNormal2D();
        V b = d * 485;
        while (H(b) < -.9 && b.Size2D() > 150)
            b -= d * 2.;
        if (b.Size2D() > 151)
        {
            Vehicle(Flat(b + d * 7), 2, d.Rotation().Yaw + 90);
            Collect(Ground(b - d * 13), 1 + Pick(3));
        }
    }
    for (int i = 0; i < 4; i++)
    {
        V q = Dir(i * 90. + Rand(-27, 27)) * Rand(507., 592.);
        R r(0, q.Rotation().Yaw + 93., 0);
        Place(250, q, r);
        for (int x = -46; x <= 46; x += 6)
        {
            V section = q + r.RotateVector({double(x), 0, 1.35});
            double beam = x < 30 ? 5.8 : 5.8 - (x - 30) * .16;
            Obstacle(section, V(beam, beam, 2.4), nullptr, -1, 63, 1.e6);
        }
        V pad = q + r.RotateVector({-39, 0, 3.8});
        Place(233, pad, r);
        Place(234, pad + V(0, 0, 3.54), r);
    }
    // Port districts align with the shoreline and have usable raised decks.
    for (double sign : {-1., 1.})
        for (int h = 0; h < 3; h++)
        {
            V shore(sign * 489., (h - 1) * 178. + Rand(-35, 35), 0.);
            while (H(shore) < 1. && FMath::Abs(shore.X) > 190.)
                shore.X -= sign;
            shore.Z = 1.28;
            R yaw(0, sign < 0 ? 180 : 0, 0);
            V pier = shore + V(3.2 * sign, 0, 0);
            SM* deck = Place(260, pier, yaw);
            Obstacle(pier - V(0, 0, .18), V(9., 2.5, .18), deck, -1, 60, 225);
            Collect(pier + V(sign * 7., 1, 0), 1 + Pick(3), true);
            Vehicle(Flat(pier) + V(6. * sign, -5., 0), 2, yaw.Yaw);
            if (h != 1)
            {
                V crane = pier + V(-4. * sign, 1, 0);
                SM* base = Place(261, crane, yaw);
                Obstacle(crane + V(0, 0, 5.), V(1.9, 1.9, 5.), base, -1, 61, 420);
            }
            else
            {
                V p = shore + V(3. * sign, 8., 0.);
                SM* obj = Place(262, p, yaw);
                for (double side : {-1., 1.})
                {
                    Obstacle(p + V(0, side * 3.9, 1.89), V(10, .11, 1.89), obj, -1, 62, 220);
                    for (double f : {-1., 1.})
                        Obstacle(p + V(side * 9.9, f * 3, 1.89), V(.11, 1, 1.89), obj, -1, 62, 220);
                }
                Obstacle(p + V(0, 0, 4.24), V(10, 4, .44), obj, -1, 62, 220);
                Obstacle(p - V(0, 0, .25), V(10., 4, .25), obj, -1, 62, 220);
                Collect(p, 3, true);
            }
        }
    // Smaller field sites give wilderness landings a second route to supplies.
    TArray<V> bivouacs;
    for (int k = 0; k < 1100 && bivouacs.Num() < 38; k++)
    {
        V p = Ground({Rand(-369, 369), Rand(-369, 369), 0});
        if (p.Z < 3. || roads[GridIndex(Half + p.X * .5, Half + p.Y * .5)] > .17)
            continue;
        if (towns.ContainsByPredicate([p](V q) { return Dist(p, q) < 54; }))
            continue;
        if (bivouacs.ContainsByPredicate([p](V q) { return Dist(p, q) < 54; }))
            continue;
        if (FMath::Abs(H(p + V(2, 0, 0)) - H(p - V(2, 0, 0))) > .52 ||
            FMath::Abs(H(p + V(0, 2, 0)) - H(p - V(0, 2, 0))) > .56)
            continue;
        bivouacs.Add(p);
        Collect(p, 1 + Pick(3), Pick(7) == 0);
        Prop(Ground(p + V(0, -1.45, 0)), 5, V(3, .6, 1.1), 82);
        if (Pick(3) == 0)
            Prop(Ground(p + V(0, 3.8, 0)), 1, V(6, 2.5, 2.6), 166);
    }
    // Foliage is batched by species. Expensive understory is distance culled.
    for (int i = 0; i <= 6; i++)
    {
        auto* group = Batch(200 + i, i == 4 ? 54 : i == 5 ? 90 : i == 3 ? 190 : 0);
        if (i == 4 || i == 5)
            group->SetCastShadow(false);
        TArray<FTransform> list;
        int count = i < 3 ? 860 : i == 3 ? 6450 : i == 4 ? 46500 : i == 5 ? 6600 : 865;
        for (int k = 0; k < count; k++)
        {
            V p = Ground({Rand(-425, 425), Rand(-425, 425), 0});
            if ((i == 2 && p.Z > 19) || p.Z < (i >= 5 ? -1.5 : 2.) ||
                roads[GridIndex(Half + p.X * .5, Half + p.Y * .5)] > .1)
                continue;
            bool inside = false;
            for (auto a : towns)
                if (Dist(a, p) < (i == 4 ? 27. : 35.))
                {
                    inside = true;
                    break;
                }
            if (inside || (i != 4 && bivouacs.ContainsByPredicate([p](V q) { return Dist(p, q) < 5.4; })))
                continue;
            if (i == 6 && Rand() < .24)
                continue;
            double scale = Rand(.64, 1.4);
            if (i < 4 && FMath::PerlinNoise2D({p.X * .017, p.Y * .017}) < -.22)
                continue;
            if (i == 6)
            {
                scale *= Rand(.57, 1.47);
                Obstacle(p + V(0, 0, .74 * scale), V(1.38, 1.38, 1.02) * scale, nullptr, -1, 30, 1e6);
            }
            if (i < 3)
            {
                Obstacle(p + V(0, 0, 1.8), V(.145, .145, 2) * scale, nullptr, -1, 31, 1e6);
            }
            V n(H(p - V(.5, 0, 0)) - H(p + V(.5, 0, 0)), H(p - V(0, .5, 0)) - H(p + V(0, .5, 0)), 1);
            FQuat tilt = FQuat::FindBetweenNormals(V::UpVector, n.GetSafeNormal());
            list.Add(FTransform((i < 3 ? FQuat::Identity : tilt) * R(0, Rand(-180, 180), 0).Quaternion(),
                                (p - V(0, 0, i < 3 ? .28 : .035)) * 100., V(scale)));
        }
        if (i < 6)
            for (auto a : towns)
            {
                int n = i == 4 ? 470 : i < 3 ? 6 : 38;
                for (int j = 0; j < n; j++)
                {
                    V p = V(Rand(-29, 29), Rand(-29, 29), 0.);
                    double x = FMath::Abs(p.X), y = FMath::Abs(p.Y);
                    if ((x > 13.7 && x < 26. && FMath::Abs(p.Y - round(p.Y / 15.) * 15.) < 4.2) || x < 5.2)
                        continue;
                    if (i < 4 && (x < 14. || y < 5.5))
                        continue;
                    if (x <= 14 && i == 4 && Rand() < .82)
                        continue;
                    if (i < 3 && x < 17.)
                        continue;
                    if (x > 13 && x < 25 && y > 20 && i < 3 && Rand() < .55)
                        continue;
                    V q = Ground(p + a);
                    double sz = i < 3 ? Rand(.62, .95) : Rand(.41, .92);
                    if (i == 4)
                        sz *= .84;
                    list.Add(FTransform(R(0, Rand(-180, 180), 0).Quaternion(),
                                        (q - V(0, 0, i < 3 ? .2 : .023)) * 100., V(sz)));
                }
            }
        group->AddInstances(list, false);
    }
}
void FMatch::Chart()
{
    TArray<C> pix;
    for (int y = 0; y < 512; y++)
        for (int x = 0; x < 512; x++)
        {
            int k = GridIndex(511 - y, x);
            double h = heights[k], light = FMath::Clamp(.91 + .21 * (heights[k + 1] - h), .42, 1.18);
            if (h > 0 && FMath::FloorToInt(h / 8.) != FMath::FloorToInt(heights[k + 1] / 8.))
                light *= .76;
            C c = h < 0            ? C(22, 44 + 21 * Smooth(-16, 0, h), 59 + 18 * Smooth(-14, 0, h))
                  : h < 2          ? C(154, 154, 129)
                  : roads[k] > .72 ? C(141, 150, 149)
                                   : C((75 + h) * light, (99 + h * .73) * light, (90 + h * .59) * light);
            pix.Add(c);
        }
    for (auto& box : boxes)
        if ((box.house >= 0 && box.part == 0) || box.part == 62)
        {
            for (int y = FMath::Max(0, int(255 - box.hi.X * .5)); y <= FMath::Min(511, int(255 - box.lo.X * .5)); y++)
                for (int x = FMath::Max(0, int(256 + box.lo.Y * .5)); x <= FMath::Min(511, int(256 + box.hi.Y * .5));
                     x++)
                    pix[512 * y + x] = C(179, 181, 160);
        }
    chart = UTexture2D::CreateTransient(512, 512, PF_B8G8R8A8, NAME_None,
                                        TArrayView64<const uint8>((uint8*)pix.GetData(), pix.Num() * 4));
    chart->SRGB = true;
    chart->UpdateResource();
    mode->Bank.Add(chart);
}
