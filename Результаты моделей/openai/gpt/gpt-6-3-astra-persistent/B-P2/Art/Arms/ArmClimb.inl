#pragma once
#include <cmath>

// Body-local positions in cm, +X from feet toward ladder, +Z vertical.
// Apply the five transforms to a common root with the body's yaw only.
struct FClimbState
{
    float Time = 0.f;
    float Height = 0.f;     // feet above bottom of ascent
    float Reach = 57.f;     // horizontal X at the rungs
    float Rung = 30.5f;
    bool Boarding = false;
    float Total = 364.f;    // deck height above bottom of ascent
    float Mount = 1.f;      // 0..1 acquisition
    float Dismount = 0.f;   // 0..1 stepping onto the deck
    float Speed = 0.f;      // signed vertical cm/s
};
struct FClimbPose
{
    FTransform Left,Right,UpperLeft,UpperRight,Chest;
};

inline const TCHAR* ClimbMesh(bool Left)
{
    return Left ? TEXT("ArmClimbL") : TEXT("ArmClimbR");
}
inline const TCHAR* ClimbUpperMesh(bool Left)
{
    return Left ? TEXT("ArmClimbUpperL") : TEXT("ArmClimbUpperR");
}
inline const TCHAR* ClimbChestMesh() { return TEXT("ArmClimbChest"); }
namespace BWClimb
{
    constexpr double ToDegrees=57.29577951308232;
    inline double Ease(double T,double A,double B)
    {
        const double U=FMath::Clamp((T-A)/(B-A),0.,1.);
        return U*U*(3.-2.*U);
    }
    inline double Bend(double D,double L,double U)
    {
        double V=(D*D+L*L-U*U)/FMath::Max(.01,2.*L*D);
        // A soft reach limit prevents a singular snap near elbow extension.
        if(V>.863) V=1.-.137*std::exp(-FMath::Min(40.,(V-.863)/.137));
        return std::acos(FMath::Clamp(V,-1.,1.))*ToDegrees;
    }
    inline double Length(double A,double B)
    {
        return std::sqrt(A*A+B*B);
    }
    inline double UpperProjection(double Side)
    {
        return std::sqrt(FMath::Max(.01,31.8*31.8-Side*Side));
    }
    struct FGrip
    {
        FVector Point;
        double Rail;
    };
    inline FGrip Grip(const FClimbState& S,double Side,double Deck,double Z)
    {
        const bool Tower=S.Reach<53.f;
        const double Top=Tower ? Deck-2. : Deck;
        if(Z<=Top+1.)
        {
            // The tower has a wider, square tread with a lip on the near side.
            return {FVector(S.Reach-(Tower ? 1.53 : 0.),Side*20.3,Z),0.};
        }
        // Each existing ladder family has a distinct reach and pair of handrails.
        const bool Ship=S.Reach>64.f;
        const bool Pier=S.Reach>56.f && S.Reach<58.f;
        const double Width=Ship || S.Boarding ? 34. : Tower ? 48. : Pier ? 44. : S.Reach>61.f ? 39.6 : 42.;
        const double Limit=S.Boarding ? 75. : Ship ? 38. : Tower ? 61. : Pier ? 56. : 94.;
        const double Inset=Ship ? .87 : Pier ? 1.78 : Tower ? .48 : 1.54;
        return {FVector(S.Reach-Inset,Side*Width,Deck+FMath::Min(Z-Top+1.6,Limit)),1.};
    }

    inline void Arm(const FClimbState& S,bool Left,FTransform& Hand,FTransform& Upper)
    {
        const double Side=Left ? -1. : 1.;
        const double R=FMath::Clamp(double(S.Rung),22.,39.);
        const double Deck=FMath::Max(0.,double(S.Total)-double(S.Height));
        const double Bias=S.Reach<53.f ? 2. : 0.;
        // The deck is the rung datum, including on ladders extending underwater.
        // On each arm one grip stays fixed while the opposite hand reaches.
        double F=(Bias-Deck)/(2.*R)+(Left ? .5 : 0.);
        F-=std::floor(F);
        const double Advance=Ease(F,.545,1.);
        const double Z=R*(6.-2.*F);
        const auto A=Grip(S,Side,Deck,Z);
        const auto B=Grip(S,Side,Deck,Z+2.*R);
        const double Travel=FMath::Min(1.,std::abs(B.Point.Z-A.Point.Z)/(1.31*R)+.68*(B.Rail-A.Rail));
        const double Pull=(Ease(F,.518,.688)-Ease(F,.829,1.))*Travel;
        const double Loose=Ease(Deck,63.+4.*Side,18.+5.*Side);
        const double Enter=Ease(S.Mount,Left ? .026 : .111,Left ? .848 : .991);
        const double Leave=Ease(S.Dismount,Left ? .037 : .0,Left ? .773 : .671);
        const double Tuck=1.-Enter*(1.-Leave);
        const double Drive=Ease(std::abs(S.Speed),16.,283.);
        const double Load=Ease(S.Speed,-281.,226.);
        const double Arc=Pull*(1.-Loose);
        const double Rail=(A.Rail+(B.Rail-A.Rail)*Advance)*(1.-Loose)*(1.-Tuck);
        FVector P=A.Point+(B.Point-A.Point)*Advance;
        P+=FVector(-Arc*(11.17+2.2*Drive),Side*Arc*2.39,Arc*(2.84+Load));
        P=FMath::Lerp(P,FVector(31.3,Side*29.4,109.),Loose);
        P=FMath::Lerp(P,FVector(13.,Side*24.1,81.4),Tuck);
        P+=FVector(-4.3,Side*6.37,9.3)*(4.*Tuck*(1.-Tuck));

        // Solve elbow flexion around the rung axis. Only the shoulder and
        // forearm angle respond to breathing while a glove is planted.
        const double High=Ease(P.Z,146.,184.);
        const double Long=Ease(S.Reach,54.,69.);
        const double Breath=std::sin(S.Time*2.27+Side*.76);
        const FVector Shoulder(-1.63+5.61*High+5.8*Long+2.11*Rail,
                               Side*(19.77+2.34*Rail+1.31*High),
                               142.37+8.8*High+.47*Breath);
        const FVector LocalElbow(-36.4,Side*6.8,-14.5);
        const FVector Delta=P-Shoulder;
        const double Roll=Side*(90.*Rail-7.43*Arc+8.3*Tuck);
        const FVector E=FRotator(0.,0.,Roll).RotateVector(LocalElbow);
        const double SwingYaw=Side*(3.74*Arc+4.1*Tuck);
        const FVector D=FRotator(0.,-SwingYaw,0.).RotateVector(Delta);
        const double Fwd=Length(D.X,D.Z);
        const double Radius=Length(E.X,E.Z);
        const double ArmAngle=ToDegrees*std::atan2(D.Z,D.X);
        const double ForeAngle=ToDegrees*std::atan2(-E.Z,-E.X);
        const double ElbowAngle=Bend(Fwd,Radius,UpperProjection(D.Y+E.Y));
        const double Pitch0=FMath::Clamp(ArmAngle+ElbowAngle-ForeAngle,-71.,52.);
        // At the deck, the hand rolls from a horizontal rung to a vertical
        // rail. Elbow swing in azimuth then replaces most of the wrist pitch.
        const double Pitch1=FMath::Clamp((P.Z-132.)*.86,-25.,0.);
        const double Pitch=Pitch0+(Pitch1-Pitch0)*Rail;
        const FVector Q=FRotator(Pitch,0.,0.).RotateVector(E);
        const double Spread=Bend(Length(Delta.X,Delta.Y),Length(Q.X,Q.Y),UpperProjection(Delta.Z+Q.Z));
        const double Yaw1=ToDegrees*(std::atan2(Delta.Y,Delta.X)-std::atan2(-Q.Y,-Q.X))-Side*Spread;
        const double Yaw=SwingYaw+(FMath::Clamp(Yaw1,-42.,42.)-SwingYaw)*Rail;
        const FRotator Rotation(Pitch,Yaw,Roll);
        Hand=FTransform(Rotation,P);
        const FVector Elbow=P+Rotation.RotateVector(LocalElbow);
        const FVector V=Elbow-Shoulder;
        const double Tilt=ToDegrees*std::atan2(V.Z,Length(V.X,V.Y));
        const double Turn=ToDegrees*std::atan2(V.Y,V.X);
        Upper=FTransform(FRotator(Tilt,Turn,Side*7.9),Elbow);
    }
}

inline FClimbPose ClimbPose(const FClimbState& S)
{
    FClimbPose Result;
    BWClimb::Arm(S,true,Result.Left,Result.UpperLeft);
    BWClimb::Arm(S,false,Result.Right,Result.UpperRight);
    const double Bob=BWClimb::Ease(std::abs(S.Speed),16.,283.);
    const double Phase=3.141592653589793*S.Height/FMath::Max(22.,double(S.Rung));
    const double Rock=Bob*std::sin(Phase);
    const double Rise=Bob*std::cos(2.*Phase);
    Result.Chest=FTransform(FRotator(0.,2.14*Rock,0.),
        FVector(.41*Rise,.88*Rock,.38*Rise+.236*std::sin(S.Time*2.7)));
    return Result;
}

// Widen the hook during the transfer onto the thicker vertical handrails.
// The mesh change takes place at maximum clearance from either surface.
inline const TCHAR* ClimbMesh(bool Left,const FClimbState& S)
{
    const double R=FMath::Clamp(double(S.Rung),22.,39.);
    const double Deck=FMath::Max(0.,double(S.Total)-double(S.Height));
    const double Top=Deck-(S.Reach<53.f ? 2. : 0.);
    const double T=-Top/(2.*R)+(Left ? .5 : 0.);
    const double F=T-std::floor(T);
    if(R*(6.-2.*F+(F>.771 ? 2. : 0.))>Top+1.)
        return Left ? TEXT("ArmClimbRailL") : TEXT("ArmClimbRailR");
    return ClimbMesh(Left);
}
