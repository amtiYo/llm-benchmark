#pragma once

// A standalone, double-precision reference for the subset of vector math
// used by the pose header. It is included only by the offline test script.
#include <algorithm>
#include <cmath>

using int32 = int;
#ifdef RIPTIDE_POSE_VEHICLES
using uint8 = unsigned char;
#endif
using TCHAR = char;
#define TEXT(x) x

namespace FMath
{
    constexpr double Radian = 3.14159265358979323846 / 180.;
    template<class T> T Clamp(T x, T a, T b) { return std::clamp(x, a, b); }
    template<class T> T Max(T x, T y) { return std::max(x, y); }
    template<class T> T Min(T x, T y) { return std::min(x, y); }
    inline double Abs(double a) { return std::abs(a); }
    inline double Cos(double a) { return std::cos(a); }
    inline double Sin(double a) { return std::sin(a); }
    inline double Tan(double a) { return std::tan(a); }
    inline double Sqrt(double a) { return std::sqrt(a); }
    inline double Atan2(double a, double b) { return std::atan2(a, b); }
#ifdef RIPTIDE_POSE_VEHICLES
    inline double Asin(double a) { return std::asin(a); }
    inline int32 RoundToInt(double a) { return int32(std::floor(a+.5)); }
#endif
    inline double Fmod(double a, double b) { return std::fmod(a, b); }
    inline double RadiansToDegrees(double x) { return x / Radian; }
    inline double DegreesToRadians(double x) { return x * Radian; }
}

struct FRotator;

struct FVector
{
    double X=0., Y=0., Z=0.;
    FVector() = default;
    FVector(double a, double b, double c) : X(a), Y(b), Z(c) {}
    explicit FVector(double a) : FVector(a,a,a) {}
    FVector operator+(FVector v) const { return {X+v.X,Y+v.Y,Z+v.Z}; }
    FVector operator-(FVector v) const { return {X-v.X,Y-v.Y,Z-v.Z}; }
    FVector operator-() const { return {-X,-Y,-Z}; }
    FVector operator*(FVector v) const { return {X*v.X,Y*v.Y,Z*v.Z}; }
    FVector operator*(double t) const { return {X*t,Y*t,Z*t}; }
    FVector operator/(double t) const { return {X/t,Y/t,Z/t}; }
    double operator|(FVector b) const { return DotProduct(*this, b); }
    FVector& operator+=(FVector v) { X+=v.X; Y+=v.Y; Z+=v.Z; return *this; }
    FRotator Rotation() const;
    double Size() const { return std::sqrt(X*X+Y*Y+Z*Z); }
    FVector GetSafeNormal() const { return *this/std::max(1.e-9, Size()); }
    static double DotProduct(FVector a,FVector b) { return a.X*b.X+a.Y*b.Y+a.Z*b.Z; }
    static FVector CrossProduct(FVector a,FVector b)
    {
        return {a.Y*b.Z-a.Z*b.Y,a.Z*b.X-a.X*b.Z,a.X*b.Y-a.Y*b.X};
    }
    static const FVector ForwardVector, UpVector, RightVector, ZeroVector;
};
inline const FVector FVector::ForwardVector(1.,0.,0.), FVector::UpVector(0.,0.,1.);
inline const FVector FVector::RightVector(0.,1.,0.), FVector::ZeroVector;

struct FRotator
{
    double Pitch=0., Yaw=0., Roll=0.;
    FRotator() = default;
    FRotator(double p,double y,double r) : Pitch(p),Yaw(y),Roll(r) {}
    static const FRotator ZeroRotator;
    FVector RotateVector(FVector v) const
    {
        using namespace FMath;
        const double p=Pitch*Radian, y=Yaw*Radian, r=Roll*Radian;
        FVector a(v.X,Cos(r)*v.Y+Sin(r)*v.Z,-Sin(r)*v.Y+Cos(r)*v.Z);
        FVector b(Cos(p)*a.X-Sin(p)*a.Z,a.Y,Sin(p)*a.X+Cos(p)*a.Z);
        return {Cos(y)*b.X-Sin(y)*b.Y,Sin(y)*b.X+Cos(y)*b.Y,b.Z};
    }
};
inline const FRotator FRotator::ZeroRotator;
inline FRotator FVector::Rotation() const
{
    return {std::atan2(Z,std::hypot(X,Y))/FMath::Radian,std::atan2(Y,X)/FMath::Radian,0.};
}

#ifdef RIPTIDE_POSE_VEHICLES
// Vehicle anchors additionally use axis-angle rotations. Retain the basis
// vectors so a test can inspect them directly, including after composition.
struct FQuat
{
    FVector x{1.,0.,0.}, y{0.,1.,0.}, z{0.,0.,1.};
    FQuat() = default;
    FQuat(FVector a,FVector b,FVector c) : x(a),y(b),z(c) {}
    FQuat(FVector axis,double radians)
    {
        const double c = std::cos(radians), s = std::sin(radians);
        auto turn = [&](FVector v)
        {
            return v*c + FVector::CrossProduct(axis,v)*s + axis*((axis|v)*(1.-c));
        };
        x=turn(x);
        y=turn(y);
        z=turn(z);
    }
    static FQuat FindBetweenNormals(FVector a,FVector b)
    {
        const FVector normal = FVector::CrossProduct(a,b);
        if (normal.Size()<1.e-10)
        {
            const FVector ref = std::abs(a.Z)>.9 ? FVector::RightVector : FVector::UpVector;
            return (a|b)>0. ? FQuat() : FQuat(FVector::CrossProduct(a,ref).GetSafeNormal(),180.*FMath::Radian);
        }
        return FQuat(normal.GetSafeNormal(),std::atan2(normal.Size(),a|b));
    }
    FVector RotateVector(FVector q) const { return x*q.X+y*q.Y+z*q.Z; }
    static const FQuat Identity;
};
inline const FQuat FQuat::Identity;
#endif

struct FTransform
{
    FVector x{1.,0.,0.}, y{0.,1.,0.}, z{0.,0.,1.}, p{};
    FTransform() = default;
    explicit FTransform(FVector pos) : p(pos) {}
#ifdef RIPTIDE_POSE_VEHICLES
    FTransform(FQuat q, FVector pos, FVector scale=FVector(1.))
        : x(q.x*scale.X), y(q.y*scale.Y), z(q.z*scale.Z), p(pos) {}
    void AddToTranslation(FVector delta) { p+=delta; }
    FQuat GetRotation() const { return {x.GetSafeNormal(),y.GetSafeNormal(),z.GetSafeNormal()}; }
    FRotator Rotator() const
    {
        FRotator out=x.Rotation();
        out.Roll=FMath::RadiansToDegrees(std::atan2(-y.Z,z.Z));
        return out;
    }
#endif
    FTransform(FRotator rot, FVector pos, FVector scale=FVector(1.))
        : x(rot.RotateVector({scale.X,0.,0.})), y(rot.RotateVector({0.,scale.Y,0.})),
          z(rot.RotateVector({0.,0.,scale.Z})), p(pos) {}
    FVector TransformPosition(FVector q) const { return TransformVector(q)+p; }
    FVector TransformVector(FVector q) const { return x*q.X+y*q.Y+z*q.Z; }
    FVector GetTranslation() const { return p; }
    FTransform operator*(const FTransform& parent) const
    {
        FTransform out;
        out.x=parent.TransformVector(x);
        out.y=parent.TransformVector(y);
        out.z=parent.TransformVector(z);
        out.p=parent.TransformPosition(p);
        return out;
    }

    // Unit-scale rotation interpolation. Form the relative quaternion,
    // normalize the weighted mean and transport the starting basis.
    void Blend(const FTransform& a, const FTransform& b, double weight)
    {
        p = a.p+(b.p-a.p)*weight;
        const auto relative = [&](FVector v)
        {
            return FVector(FVector::DotProduct(v,a.x),FVector::DotProduct(v,a.y),FVector::DotProduct(v,a.z));
        };
        const auto bx=relative(b.x), by=relative(b.y), bz=relative(b.z);
        double w=.5*std::sqrt(std::max(0.,1.+bx.X+by.Y+bz.Z));
        FVector r;
        if(w>1.e-6)
            r=FVector(by.Z-bz.Y,bz.X-bx.Z,bx.Y-by.X)/(4.*w);
        else
        {
            if(bx.X>=by.Y && bx.X>=bz.Z) r=FVector(bx.X+1.,bx.Y,bx.Z);
            else if(by.Y>=bz.Z) r=FVector(by.X,by.Y+1.,by.Z);
            else r=FVector(bz.X,bz.Y,bz.Z+1.);
            r=r.GetSafeNormal();
        }
        r=r*weight;
        w=1.-weight+w*weight;
        const double n=std::sqrt(w*w+FVector::DotProduct(r,r));
        r=r/n;
        w=w/n;
        const auto rotate = [&](FVector v)
        {
            const auto temp=FVector::CrossProduct(r,v)*2.;
            return a.TransformVector(v+temp*w+FVector::CrossProduct(r,temp));
        };
        x=rotate({1.,0.,0.});
        y=rotate({0.,1.,0.});
        z=rotate({0.,0.,1.});
    }
    static const FTransform Identity;
};
inline const FTransform FTransform::Identity;
