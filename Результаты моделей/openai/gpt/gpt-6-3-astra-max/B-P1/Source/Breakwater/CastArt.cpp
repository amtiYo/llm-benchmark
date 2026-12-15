#include "CastArt.h"

namespace CastArt
{
namespace Detail
{
using V = FVector;
using R = FRotator;
using Col = FColor;

const Col Rubber = C(0x1C2022);
const Col Tyre = C(0x26292B);
const Col Charcoal = C(0x353B3B,180);
const Col Black = C(0x101518,185);
const Col Steel = C(0x515C5D,132);
const Col Silver = C(0x9EAAAA,114);
const Col Orange = C(0xE2541D,184);
const Col Ivory = C(0xDFE0D2,215);
const Col Mint = C(0x58FBE6,0);
const Col Yellow = C(0xFF9427,0);
const Col Red = C(0xFF2C18,0);
const Col White = C(0xF5FFD9,0);

inline Col Tint(Col Colour,double Multiplier)
{
    auto Scale=[Multiplier](uint8 U){return uint8(FMath::Clamp(int(U*Multiplier),0,255));};
    return Col(Scale(Colour.R), Scale(Colour.G), Scale(Colour.B), Colour.A);
}

// A surface swept between superellipse sections. The two radii are in the plane
// normal to the principal axis. Centre offsets allow bends and asymmetric ridges.
struct FSection
{
    double X,Y,Z,A,B;
    double Light=1.0;
};

inline double Curve(double X, double Shape)
{
    if (Shape==1) return X;
    if (FMath::Abs(X)<1.e-7) return 0;
    return FMath::Sign(X)*FMath::Pow(FMath::Abs(X),Shape);
}

template<bool AlongX>
void Shell(FGeo& G, Col Colour, std::initializer_list<FSection> Sections, int Sides=10, double Shape=1, bool Close=true)
{
    const FSection* S=Sections.begin();
    const int Count=int(Sections.size());
    const int Start=G.P.Num();
    double U[32], W[32];
    for(int A=0;A<Sides;++A)
    {
        const double Angle=(A+0.5)*UE_DOUBLE_TWO_PI/Sides;
        U[A]=Curve(FMath::Cos(Angle),Shape);
        W[A]=Curve(FMath::Sin(Angle),Shape);
    }
    auto Point=[&](int Row,int A)
    {
        const FSection& F=S[Row];
        return V(F.X,F.Y,F.Z)+(AlongX?V(0,F.A*U[A],F.B*W[A]):V(F.A*U[A],F.B*W[A],0));
    };
    for(int Row=0;Row<Count;++Row)
    {
        for(int A=0;A<Sides;++A)
        {
            const int B=(A+1)%Sides;
            const V P=Point(Row,A);
            const V Around=Point(Row,B)-Point(Row,(A+Sides-1)%Sides);
            const V Along=Point(FMath::Min(Count-1,Row+1),A)-Point(FMath::Max(0,Row-1),A);
            const V N=(Around^Along).GetSafeNormal();
            G.Vert(P,N,Tint(Colour,S[Row].Light),FVector2D((AlongX?P.X:P.Z)*.025,(A+.5)/Sides));
            if(Row>0)
            {
                const int From=Start+(Row-1)*Sides;
                G.I.Append({From+A,From+A+Sides,From+B, From+B,From+A+Sides,From+B+Sides});
            }
        }
    }
    if(!Close) return;
    for(int Sign:{-1,1})
    {
        const int J=Sign>0?Count-1:0;
        const int First=G.P.Num();
        for(int A=0;A<Sides;++A)
            G.Vert(Point(J,A),AlongX?V(Sign,0,0):V(0,0,Sign),Tint(Colour,S[J].Light),FVector2D(U[A],W[A]));
        for(int A=1;A+1<Sides;++A)
        {
            if(Sign>0) G.I.Append({First,First+A+1,First+A});
            else       G.I.Append({First,First+A,First+A+1});
        }
    }
}
inline void Long(FGeo& G, Col Colour, std::initializer_list<FSection> Rows, int Sides=10, double Shape=1,bool Close=true)
{
    Shell<true>(G,Colour,Rows,Sides,Shape,Close);
}
inline void Upright(FGeo& G, Col Colour, std::initializer_list<FSection> Rows, int Sides=10,double Shape=1,bool Close=true)
{
    Shell<false>(G,Colour,Rows,Sides,Shape,Close);
}

// Chamfered extrusion, especially for body panels and upholstered kit.
inline void Block(FGeo& G,V At,V Size,Col Colour,double Edge=1.1)
{
    const double X=At.X, Y=At.Y, Z=At.Z;
    const double A=Size.X*.5, B=Size.Y*.5, H=Size.Z*.5;
    const double D=FMath::Min(Edge,.65*FMath::Min3(A,B,H));
    Upright(G,Colour,{{X,Y,Z-H,A-D,B-D,.72},{X,Y,Z-H+D,A,B,.84},
                        {X,Y,Z+H-D,A,B},{X,Y,Z+H,A-D,B-D,1.08}},8,.19);
}

inline void Panel(FGeo& G,V A,V B,V D,V E,V Out,Col Colour)
{
    if((((B-A)^(D-A))|Out)<0) G.Quad(A,E,D,B,Colour);
    else G.Quad(A,B,D,E,Colour);
}

inline void Band(FGeo& G,V A,V B,double Radius,Col Colour,int Sides=10)
{
    G.Tube(A,B,Radius,Colour,Sides,-1,false);
}

inline V Side(V Pos,double Sign)
{
    return V(Pos.X,Pos.Y*Sign,Pos.Z);
}

inline void Dot(FGeo& G,V Pos,Col Colour,double Radius=1.25)
{
    G.Tube(Pos,Pos+V(.65,0,0),Radius,Colour,6);
}
}

FColor Accent(int32 Kind)
{
    static const FColor Colours[]={
        C(0xBED6E3,0), C(0x3BEEBD,0), C(0xFF952E,0), C(0xCD79FF,0),
        C(0x43A3FF,0), C(0xFF4955,0), C(0xEEDE56,0)
    };
    return Colours[FMath::Clamp(Kind,0,6)];
}

FTransform Stride(int32 Part,double Cycle,float Run,bool Air)
{
    const bool Right=(Part%2)==0;
    const double Phase=Cycle+(Right?UE_DOUBLE_PI:0.);
    const double Power=Air?0.:FMath::Clamp(double(Run),0.,1.);
    const double Beat=FMath::Sin(Phase);
    const double Recovery=FMath::Max(0.,FMath::Cos(Phase));
    const double Bounce=(1.25-2.8*FMath::Cos(2*Cycle))*Power;
    const FVector Offset(0,0,Bounce);
    if(Part==3) return FTransform::Identity;
    if(Part==0)
    {
        FQuat Q=FRotator(Air?-5:-5.5*Power,-5*Beat*Power,2.4*Beat*Power).Quaternion();
        const FVector Pivot(0,0,92);
        return FTransform(Q,Offset+Pivot-Q.RotateVector(Pivot));
    }
    const bool Simple=Part<=2;
    const FVector H=Hip(Right), K=Knee(Right);
    const double Lift=Air?(Right?26.:35.):Power*(Beat*(Simple?25.:33.)+(Simple?1.:5.)+Recovery*13.);
    const double Bend=Air?(Right?-33.:-51.):-Power*(Recovery*49.+4.);
    const FQuat Upper=FRotator(Lift,0,0).Quaternion();
    const FQuat Lower=FRotator(Part>=6?Bend:0.,0,0).Quaternion();
    return FTransform(Upper*Lower,Offset+H-Upper.RotateVector(H)+Upper.RotateVector(K-Lower.RotateVector(K)));
}

// Mesh generators live beside this file so all the small surface helpers stay internal.
#include "CastPickups.inl"
#include "CastOperative.inl"
#include "CastVehicles.inl"
}
