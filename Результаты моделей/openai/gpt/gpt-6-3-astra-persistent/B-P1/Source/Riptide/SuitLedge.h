#pragma once

#include "SuitRider.h"
#include <initializer_list>

// A level edge frame, in metres. +X crosses the lip, +Y goes right, +Z is up.
// The origin is at the top of the near face. The two palm targets sit on the
// surface. All input and output transforms use this one unscaled frame.
namespace SuitPoses
{
struct FLedge
{
    double Progress = 0.;    // full traverse, 0 to 1
    double Rise = 1.15;      // from entry floor to edge
    double Approach = .56;   // entry floor centre to near face
    double Advance = .64;    // exit centre beyond the far face or onto the deck
    double Depth = 0.;       // nonzero to clear a narrow barrier
    double Drop = 0.;        // from the far edge to the landing for a vault
    FVector Left = FVector(.067, -.312, .0);
    FVector Right = FVector(.088, .316, .0);
    bool bRight = true;      // knee that clears first
};

struct FLedgePath
{
    FVector Feet;
    FVector Eye;
    double Pitch, Roll;
    double Focus, Stow;
};

namespace Traverse
{
using Detail::Ease;
using Detail::Sat;
using Detail::Mix;
using Detail::BlendPoint;
using Detail::Between;

// Shape-preserving Hermite segments. Preserve velocity through intermediate
// keys, settling into zero speed only at planted contacts and extrema.
struct FKey
{
    double T, V;
};

inline double Slope(double A, double B)
{
    return A * B > 0. ? 2. * A * B / (A + B) : 0.;
}

inline double Track(double T, std::initializer_list<FKey> Keys)
{
    const FKey* First = Keys.begin();
    const FKey* Last = Keys.end() - 1;
    if (T <= First->T) return First->V;
    if (T >= Last->T) return Last->V;
    const FKey* A = First;
    while ((A+1)->T < T) ++A;
    const FKey* B = A+1;
    const double Span = B->T - A->T;
    const double R = (B->V - A->V) / Span;
    const double U = (T - A->T) / Span;
    const double D0 = A == First ? 0. : Slope(R, (A->V - (A-1)->V) / (A->T - (A-1)->T));
    const double D1 = B == Last ? 0. : Slope(R, ((B+1)->V - B->V) / ((B+1)->T - B->T));
    return Mix(A->V, B->V, U*U*(3.-2.*U)) + U*(1.-U)*Span*((1.-U)*D0-U*D1);
}

struct FRoute
{
    double T, H, A, B, D, Drop, High, Side;
    bool Vault;

    explicit FRoute(const FLedge& Edge)
    {
        T = Sat(Edge.Progress);
        H = FMath::Clamp(Edge.Rise, .60, 2.10);
        A = FMath::Clamp(Edge.Approach, .343, .92);
        B = FMath::Clamp(Edge.Advance, .44, 1.05);
        Vault = Edge.Depth > .0;
        D = Vault ? FMath::Clamp(Edge.Depth, .14, 1.10) : 0.;
        Drop = Vault ? FMath::Clamp(Edge.Drop, 0., 1.35) : 0.;
        High = Ease(.68, 2.06, H);
        Side = Edge.bRight ? 1. : -1.;
    }

    FLedgePath Sample() const
    {
        FLedgePath Path;
        // The collision base stays on the approach side until above the top,
        // and beyond the far side before coming down. Its XY radius is .343.
        const double Push = -.359 - .068 * (A - .343);
        const double Lift = .118 * High;
        const double X = Vault
            ? Track(T,{{0.,-A},{.22,Push},{.423,-.352},{.553,.014+.154*D},
                       {.654,.194+.68*D},{.746,D+.353},{.93,D+.84*B+.047},{1.,D+B}})
            : Track(T,{{0.,-A},{.218,Push},{.494,-.354},{.636,-.069},
                       {.77,.40*B},{.921,.845*B},{1.,B}});
        const double Z = Vault
            ? Track(T,{{0.,-H},{.087,-H+.26*Lift},{.217,-.88*H+Lift},{.324,-.438*H},
                       {.417,.016},{.605,.205},{.743,.021},{.942,-Drop},{1.,-Drop}})
            : Track(T,{{0.,-H},{.092,-H+.28*Lift},{.226,-.88*H+Lift},{.347,-.467*H},
                       {.485,.022},{.602,.119},{.83,0.},{1.,0.}});
        Path.Feet = FVector(X,0.,Z);

        // A separate head track keeps the initial jump, wrist loading, hip
        // transfer and landing compression intact across the capsule sweep.
        const double Dip = Track(H,{{.6,.651},{.9,.53},{1.31,.282},{1.73,.019},{2.1,-.155}});
        const double Catch = -.334 - .062 * High - .066 * (A - .56);
        const double Ex = Vault
            ? Track(T,{{0.,-A},{.182,Catch},{.317,-.271},{.416,-.172},
                       {.56,.171+.18*D},{.679,.287+.743*D},{.803,D+.397},{1.,D+B}})
            : Track(T,{{0.,-A},{.19,Catch},{.338,-.271},{.455,-.143},
                       {.608,.092},{.733,.482*B},{.886,.789*B},{1.,B}});
        const double Ez = Vault
            ? Track(T,{{0.,1.61-H},{.073,Mix(1.61-H,Dip,.327)-.028},
                       {.188,Dip},{.242,Dip-.057},{.355,.632-.538*High},
                       {.462,.744-.275*High},{.597,.977-.035*High},
                       {.702,1.241-.221*Drop},{.77,1.374-.468*Drop},
                       {.876,1.488-.926*Drop},{.908,1.463-Drop},{1.,1.61-Drop}})
            : Track(T,{{0.,1.61-H},{.074,Mix(1.61-H,Dip,.314)-.027},
                       {.19,Dip},{.25,Dip-.061},{.353,.617-.577*High},
                       {.454,.696-.328*High},{.571,.856-.095*High},
                       {.697,1.085},{.822,1.414},{.887,1.39},{1.,1.61}});
        const double Ey = Side*Track(T,{{0.,0.},{.184,.021},{.29,-.017},
                                {.491,-.059},{.663,.034},{.794,.022},{.917,-.021},{1.,0.}});
        const double Back = (.127-.052*High)*(Ease(.037,.193,T)-Ease(.648,.899,T));
        Path.Eye = FVector(Ex-Back,Ey,Ez);
        const double Look = Track(H,{{.6,-41.},{.96,-36.},{1.4,-21.},{1.72,.5},{2.1,14.}});
        Path.Pitch = Track(T,{{0.,Look*.33},{.158,Look},{.239,Look+1.3},
                            {.395,-35.+16.*High},{.581,Vault?-39.:-42.},{.705,-32.},
                            {.844,-7.},{.928,-10.},{1.,-1.}});
        Path.Roll = Side*Track(T,{{0.,.0},{.17,1.86},{.274,-1.2},
                             {.445,-3.15},{.65,Vault?3.7:2.33},{.803,.67},{.924,-1.61},{1.,0.}});
        Path.Focus = (.81 + .09*High) * (Ease(.02,.179,T) - Ease(.674,.984,T));
        Path.Stow = Ease(.0,.096,T) - Ease(.781,.991,T);
        return Path;
    }
};
} // namespace Traverse

inline double LedgeDuration(const FLedge& Edge)
{
    const Traverse::FRoute Route(Edge);
    return .725 + .189 * (Route.H - .60) + .189 * Route.High
              + .105 * (Route.A - .343) + .061 * (Route.B - .44)
              + .154 * Route.D + .173 * Route.Drop;
}

inline FLedgePath LedgePath(const FLedge& Edge)
{
    return Traverse::FRoute(Edge).Sample();
}
namespace Traverse
{
// The hips stay outside the wall until the leading knee has room to fold.
// Both perspectives share this pelvis, the exact shoe poses and the wrist
// anchors. The first-person belt alone sits slightly behind the camera.
struct FMove : FRoute
{
    FLedgePath Path;
    FVector Hips;
    FTransform Torso;
    FRotator Belt;

    explicit FMove(const FLedge& Edge) : FRoute(Edge), Path(Sample())
    {
        const double Plant = Track(H,{{.6,.046},{.9,-.067},{1.31,-.302},{1.73,-.621},{2.1,-.825}});
        const double Brace = -.615 + .125*High - .09*(A-.56);
        const double Set = -.508 + .085*High - .49*(A-.49);
        const double X = Vault
            ? Track(T,{{0.,-A},{.085,Set},{.195,Brace},{.247,Brace-.009},
                       {.352,-.548+.043*High},{.436,-.411},{.545,-.091+.143*D},
                       {.685,.182+.706*D},{.798,D+.34},{.904,D+.853*B},{1.,D+B}})
            : Track(T,{{0.,-A},{.089,Set},{.194,Brace},{.254,Brace-.012},
                       {.378,-.556+.04*High},{.469,-.456},{.598,-.194},
                       {.719,.26*B},{.892,.771*B},{1.,B}});
        const double Z = Vault
            ? Track(T,{{0.,.917-H},{.076,Mix(.917-H,Plant,.341)-.034},
                       {.18,Plant},{.234,Plant-.053},{.342,.157-.614*High},
                       {.448,.304-.281*High},{.535,.453-.073*High},
                       {.685,.672-.167*Drop},{.776,.832-.491*Drop},
                       {.899,.769-Drop},{.925,.735-Drop},{1.,.917-Drop}})
            : Track(T,{{0.,.917-H},{.081,Mix(.917-H,Plant,.357)-.039},
                       {.187,Plant},{.244,Plant-.064},{.343,.139-.673*High},
                       {.437,.206-.381*High},{.517,.288-.171*High},
                       {.613,.411-.047*High},{.737,.621},{.852,.802},
                       {.891,.764},{1.,.917}});
        const double Y = Side*Track(T,{{0.,.0},{.183,.024},{.271,-.023},
                              {.508,-.067},{.698,.049},{.831,.035},{.911,-.022},{1.,.0}});
        Hips = FVector(X,Y,Z);
        const double Lean = Track(T,{{0.,-5.},{.096,-27.+19.*High},
                            {.18,-34.+25.*High},{.253,-31.+26.*High},
                            {.345,-38.+21.*High},{.467,-39.+7.*High},
                            {.552,-26.},{.653,Vault?-25.:-32.},{.773,-23.},
                            {.843,-12.},{.919,-21.},{1.,-5.}});
        const double Twist = Side*Track(T,{{0.,4.},{.159,-9.6},{.264,1.3},
                            {.45,11.},{.59,16.},{.731,-9.},{.87,-7.},{1.,4.}});
        const double Sway = Side*Track(T,{{0.,.0},{.174,7.2},{.281,-3.3},
                            {.477,-9.7},{.592,-4.7},{.749,6.},{.902,-4.2},{1.,.0}});
        Torso = FTransform(FRotator(Lean, Twist, Sway), Hips);
        Belt = FRotator(.26*Lean, -.78*Twist, .47*Sway);
    }

    FVector Hip(double Sign) const
    {
        return Hips + Belt.RotateVector(FVector(.0,.099*Sign,.0));
    }

    FTransform Shoe(double Sign) const
    {
        const bool Lead = Sign == Side;
        const double Entry = -A + (Lead ? .072 : -.093);
        const double Exit = D+B+(Lead == Vault ? .085 : -.131);
        const double Heel = -.082 + .019*(B-.61);
        const double Step = .199+.229*(B-.64);
        const double StartZ = .082-H;
        const double Delay = .071*High;
        const double EndZ = .082-Drop;
        double X, Z, Pitch;
        if (Lead)
        {
            // Tuck, lift the toe clear of the face and seat the whole sole.
            if (Vault)
            {
                X = Track(T,{{0.,Entry},{.052,Entry},{.164,-.341},{.257,-.237},
                           {.365+Delay,-.227},{.433+Delay,-.219},{.56+.46*Delay,.188+.266*D},
                           {.719,D+.264},{.909,Exit},{1.,Exit}});
                Z = Track(T,{{0.,StartZ},{.054,StartZ},{.195,FMath::Max(StartZ+.06,Hips.Z-.641)},
                           {.325+.94*Delay,-.234-.121*High},{.427+Delay,.168},{.547+.58*Delay,.282},
                           {.679,.255},{.739,.151-.048*Drop},{.898,EndZ},{1.,EndZ}});
                Pitch = Track(T,{{0.,.0},{.062,.0},{.193,-31.},{.321,-27.},
                               {.428,-14.},{.569,9.},{.731,16.},{.842,6.8},{.898,.0},{1.,.0}});
            }
            else
            {
                X = Track(T,{{0.,Entry},{.052,Entry},{.177,-.351},{.263,-.223},
                           {.405+Delay,-.226},{.462+Delay,-.217},{.546+.522*Delay,Heel},{.639,Step},
                           {.759,Step},{.859,.45*Step+.55*Exit},{.981,Exit},{1.,Exit}});
                Z = Track(T,{{0.,StartZ},{.056,StartZ},{.2,FMath::Max(StartZ+.06,Hips.Z-.648)},
                           {.35+.811*Delay,-.197-.16*High},{.466+Delay,.156},{.543+.442*Delay,.216},
                           {.636,EndZ},{.761,EndZ},{.859,.184},{.979,EndZ},{1.,EndZ}});
                Pitch = Track(T,{{0.,.0},{.061,.0},{.203,-28.},{.346,-31.},
                               {.47,-12.},{.564,7.4},{.636,.0},{.761,.0},
                               {.839,-18.},{.928,4.7},{.98,.0},{1.,.0}});
            }
        }
        else
        {
            // The trailing foot pushes away, sweeps back and clears last.
            if (Vault)
            {
                X = Track(T,{{0.,Entry},{.126,Entry},{.254,-.589},{.388,-.477},
                           {.52,-.251},{.563,-.211},{.642,.176+.405*D},
                           {.763,D+.217},{.992,Exit},{1.,Exit}});
                Z = Track(T,{{0.,StartZ},{.124,StartZ},{.241,FMath::Max(StartZ+.083,Hips.Z-.811)},
                           {.378,-.479-.432*High},{.495,-.147},{.558,.183},
                           {.647,.251},{.752,.157-.049*Drop},{.843,.112-.674*Drop},{.962,EndZ},{1.,EndZ}});
                Pitch = Track(T,{{0.,.0},{.122,.0},{.224,-32.},{.416,-47.},
                               {.558,-22.},{.69,-13.},{.769,-16.},{.946,.0},{1.,.0}});
            }
            else
            {
                X = Track(T,{{0.,Entry},{.136,Entry},{.243,-.596},{.405,-.55},
                           {.543,-.371},{.641,-.242},{.68,-.215},{.774,.433*B},
                           {.891,Exit},{1.,Exit}});
                Z = Track(T,{{0.,StartZ},{.131,StartZ},{.247,FMath::Max(StartZ+.081,Hips.Z-.811)},
                           {.393,-.565-.421*High},{.541,-.433-.068*High},
                           {.592,-.225},{.679,.186},{.757,.217},{.868,EndZ},{1.,EndZ}});
                Pitch = Track(T,{{0.,.0},{.13,.0},{.216,-31.},{.438,-45.},{.605,-32.},
                               {.68,-16.},{.797,14.},{.867,.0},{1.,.0}});
            }
        }
        const double Pass = Lead
            ? Ease(.084,.324,T)-Ease(.465,.628,T)
            : Ease(.143,.402,T)-Ease(.638,.838,T);
        const double Tuck = Ease(.356,.492,T)-Ease(.542,.621,T);
        const double Splay = Lead ? .159+.107*Pass-.105*Tuck : .155+.049*Pass;
        const double Y = Sign*Splay;
        const double Angle = Sign*(6.+Pass*(Lead ? 17. : 9.));
        const double Radians = Pitch*.0174532925199433;
        const double S = FMath::Sin(Radians);
        const double Sole = .082*FMath::Cos(Radians)+FMath::Max(.098*S,-.202*S);
        // Keep the entire footprint clear, including the raised toe during
        // heel contact. A narrow edge receives a full swing on both sides.
        const double NearSide = Ease(-.224,-.197,X);
        const double FarSide = Vault ? Ease(D+.116,D+.182,X) : 0.;
        const double Surface = -H*(1.-NearSide)-Drop*FarSide;
        Z = FMath::Max(Z,Surface+Sole);
        const FVector Anchor = Hip(Sign);
        FVector Position(X,Y,Z);
        const FVector Link = Position-Anchor;
        const double Slack = Link.Size()-.887;
        if (Slack > 0.) Position = Anchor + Link*((.887+.05*Slack/(.05+Slack))/(Slack+.887));
        return FTransform(FRotator(Pitch,Angle,.0),Position);
    }
    // A lateral hinge supplies the roll reference when a flexed arm or
    // thigh points straight out to the side. The two short arcs stay clear
    // of their antipodes through the complete catch and tuck.
    static FTransform Hinge(const FVector& A, const FVector& B, double Sign, double Length)
    {
        const FVector Axis = Length > .4 ? FVector(.17,.217*Sign,-.976) : FVector(0.,.902*Sign,-.43174);
        const FVector Link = B-A;
        const double Scale = FMath::Clamp(Link.Size()/Length,.86,1.15);
        const FVector Pivot = Axis.GetSafeNormal();
        const FTransform Rest(FQuat::FindBetweenNormals(-FVector::UpVector,Pivot),
                              FVector::ZeroVector,FVector(1.,1.,Scale));
        return Rest*FTransform(FQuat::FindBetweenNormals(Pivot,Link.GetSafeNormal()),A);
    }

    FTransform Cuff(double Sign, const FVector& Wrist, const FVector& Joint, double Roll) const
    {
        const FVector Axis = FVector(.83,-Sign*.533,.147).GetSafeNormal();
        const FVector Link = Wrist-Joint;
        const FTransform Twist(FRotator(.0,.0,Roll),FVector::ZeroVector,
                               FVector(Link.Size()/.451,.932,.932));
        const FTransform Rest(FQuat::FindBetweenNormals(FVector::ForwardVector,Axis),FVector::ZeroVector);
        return Twist*Rest*FTransform(FQuat::FindBetweenNormals(Axis,Link.GetSafeNormal()),Wrist);
    }

    FVector Knee(double Sign, const FVector& HipPoint, const FVector& Ankle) const
    {
        const bool Lead = Sign == Side;
        const double Bend = Lead
            ? Ease(.103,.355,T)-Ease(.501,.665,T)
            : Ease(Vault?.232:.296,Vault?.441:.534,T)-Ease(.683,.867,T);
        const double Clear = Lead
            ? Ease(.274,.461,T)-Ease(.682,.874,T)
            : Ease(.444,.641,T)-Ease(.732,.869,T);
        const double Tuck = Lead ? Ease(.314,.458,T)-Ease(.537,.622,T) : .0;
        const FVector Pole(1.-(Lead?.41:.84)*Bend, Sign*(.207+.86*Bend+.371*Tuck), .92*Clear-.497*Tuck);
        const double Fit = FMath::Clamp(((HipPoint-Ankle).Size()+.011)/.854,1.,1.142);
        return Detail::Joint(HipPoint,Ankle,Pole,.440*Fit,.414*Fit);
    }

    FVector Shoulder(double Sign) const
    {
        return Torso.TransformPosition(FVector(.008,.213*Sign,.505));
    }

    FTransform Hand(const FLedge& Edge, double Sign) const
    {
        const bool Lead = Sign == Side;
        const double Plant = Lead ? .17 : .225;
        const double Release = Lead ? (Vault ? .347 : .384) : (Vault ? .414 : .473);
        const double Reach = Ease(Lead?.008:.034,Plant,T);
        const double Leave = Ease(Release,Release+(Lead ? .173 : .21),T);
        const double Load = Reach-Leave;
        const double Press = Ease(Plant,Plant+.046,T)-Ease(Release-.036,Release,T);
        const FVector Socket = Sign < 0. ? Edge.Left : Edge.Right;
        const double Rock = Track(T,{{.0,.0},{.153,.4},{.257,-.75},{.406,.72},{.589,.0},{1.,.0}});
        const FRotator Palm(.0,-Sign*(6.4+1.3*Press+Rock),.0);
        const FVector Offset = Palm.RotateVector(FVector(.110,.0,-.0451+.0005*Press));
        const FTransform Contact(Palm,Socket-Offset);
        const double Swing = Track(T,{{0.,.0},{.431,.0},{.55,1.},
                                  {.669,.73},{.789,-.68},{.906,.37},{1.,.0}});
        const double Spin = Swing*Side*Sign;
        const double Fan = Lead ? Ease(.351,.486,T)-Ease(.608,.726,T)
                                : Ease(.457,.604,T)-Ease(.798,.873,T);
        const FVector Loose = Hips + FVector((Lead?.137:.124)+.181*Spin+.065*Fan,
            Sign*(.311+.093*FMath::Abs(Swing)+(Lead?.252:.206)*Fan),
            .064+.146*FMath::Abs(Swing)-.103*Spin+.11*High*(1.-Reach)+.169*Fan);
        const FRotator Neutral(-52.+88.*High*(1.-Reach)+33.*Spin,Sign*(7.+19.*Spin),
                               Sign*(-39.+13.*Swing));
        const FTransform Grip = Between(FTransform(Neutral,Loose),Contact,Load);
        const double Lift = FMath::Sin(3.14159265358979 * Load);
        const double Pre = T < Release ? 1. : 0.;
        const FVector Arc(-.053-.081*High*Pre,Sign*(.079+.046*Pre),.199+.041*Pre+.052*High*Pre);
        const FTransform Open(FRotator((17.+(22.+18.*High)*Pre)*Lift,0.,0.),FVector::ZeroVector);
        return Open*Grip*FTransform(Arc*Lift);
    }

    FVector Elbow(double Sign, const FVector& ShoulderPoint, const FVector& Wrist, bool Camera = false, double Draw = 0.) const
    {
        const double Press = (Camera ? .24 : 1.) * (Ease(.165,.279,T) - Ease(.758,.922,T));
        const FVector Push(-1.37+1.147*Press,Sign*(.326+.913*Press),-.39+.936*Press);
        const FVector Pole = BlendPoint(Push,FVector(-.419,Sign*.93,-.918),Draw);
        const double Reach = .318+.025*Draw;
        const double Fit = FMath::Clamp(((Wrist-ShoulderPoint).Size()+.009)/(.308+Reach),1.,1.133);
        return Detail::Joint(ShoulderPoint,Wrist,Pole,.308*Fit,Reach*Fit);
    }

};
} // namespace Traverse
// The camera argument is the actual eye pose in the lip frame, at scale 1.
// Replace both normal first-person passes while traversing. Hands and boots
// are world-sized here so they can be registered directly to the surface.
template<typename FEmit>
inline FVector LedgeView(const FLedge& Edge, const FView& View, const FTransform& Eye, FEmit&& Emit)
{
    using namespace Traverse;
    const FMove Move(Edge);
    const double T = Move.T;
    const double Stored = Move.Path.Stow;
    const bool Reaching = Stored > .89;
    const double Fold = Ease(.0,.207,T) - Ease(.766,.975,T);
    const double Wall = Move.Vault ? Ease(.661,.809,T)*Ease(.43,.025,Move.Hips.Z) : .0;
    const double Front = Move.Hips.X-Move.D;
    const double Offset = -.306+.279*Fold;
    const double Back = Mix(Offset,FMath::Max(Offset,-.157*FMath::Max(.0,Front)),Wall);
    const double Tail = Mix(1.,FMath::Clamp((Front+Back-.099)/.492,.325,1.),Wall);
    const FVector Adjust(Back,0.,-.017*(1.-Fold));
    Emit(TEXT("suit_fp_belt"),FTransform(Move.Belt,Move.Hips+Adjust,FVector(Tail,1.,1.)));
    for (int32 I=0; I<2; ++I)
    {
        const double Sign = I ? 1. : -1.;
        const FTransform Shoe = Move.Shoe(Sign);
        const FVector Ankle = Shoe.GetTranslation();
        const FVector Hip = Move.Hip(Sign)+Adjust;
        const FVector Knee = Move.Knee(Sign,Hip,Ankle);
        Emit(Lower::Thigh(I!=0),FMove::Hinge(Hip,Knee,Sign,.440));
        Emit(TEXT("suit_fp_shin"),Detail::Segment(Knee,Ankle,.414));
        Emit(Lower::Boot(I!=0),Shoe);
        if (!Reaching) continue;

        const FTransform Hand = Move.Hand(Edge,Sign);
        const FVector Wrist = Hand.GetTranslation();
        FVector Shoulder = Move.Shoulder(Sign);
        Shoulder.X = FMath::Min(Shoulder.X,Eye.GetTranslation().X-.166);
        Shoulder.Z = FMath::Min(Shoulder.Z,Eye.GetTranslation().Z-.192);
        const FVector Reach = Shoulder-Wrist;
        if (Reach.Size() > .678) Shoulder = Wrist+Reach.GetSafeNormal()*.678;
        const FVector Elbow = Move.Elbow(Sign,Shoulder,Wrist,true);
        const FTransform Upper = FMove::Hinge(Shoulder,Elbow,Sign,.308);
        const FTransform Fit(FRotator::ZeroRotator,FVector::ZeroVector,FVector(.88,.88,1.));
        Emit(Detail::RunnerPart(0,false,0),Fit*Upper);
        const double Roll = -Sign*(17.-9.*Fold+6.*FMath::Sin(11.*T));
        Detail::Forearm(Emit,I==0,Move.Cuff(Sign,Wrist,Elbow,Roll),View);
        Emit(I ? TEXT("suit_ledge_r") : TEXT("suit_ledge_l"),Hand);
    }
    if (!Reaching)
    {
        FView Drawing = View;
        Drawing.Swap = FMath::Max(View.Swap,float(Stored));
        Drawing.Aim *= float(1.-Stored);
        const double Scale = T < .5 ? FMath::Clamp((-Eye.GetTranslation().X-.012)/1.124,.225,.352) : .352;
        const FTransform Pocket(FRotator::ZeroRotator,FVector(.0,.0,-.136*Ease(.49,.89,Stored)),FVector(Scale));
        const FTransform Frame = Pocket*Eye;
        const FVector Outlet = FirstPerson(Drawing,[&](const TCHAR* Name,const FTransform& Pose)
        {
            Emit(Name,Pose*Frame);
        });
        return Frame.TransformPosition(Outlet);
    }
    return Eye.TransformPosition(FVector(.182,0.,0.));
}

// Emit a rival or the player's shadow in the very same edge frame.
template<typename FEmit>
inline void LedgePilot(const FLedge& Edge, const FRunner& Pilot, FEmit&& Emit)
{
    using namespace Traverse;
    const FMove Move(Edge);
    const bool Mid = Pilot.Distance > 25.f;
    const bool Far = Pilot.Distance > 112.f;
    auto Piece = [&](int32 Id,const FTransform& Pose)
    {
        Emit(Detail::RunnerPart(Id,Mid,Pilot.Variant),Pose);
    };

    const double T = Move.T;
    const double Focus = Move.Path.Focus;
    const double Pitch = Mix(FMath::Clamp(double(Pilot.AimPitch),-50.,53.),Move.Path.Pitch,Focus);
    const double Nod = Track(T,{{.0,.0},{.21,.5},{.254,-6.8},{.478,6.},{.673,-1.7},
                              {.799,5.},{.914,-6.},{1.,.0}});
    const double Look = Move.Side*Track(T,{{.0,.0},{.164,7.3},{.271,-5.},{.532,-3.3},
                              {.65,7.},{.86,.8},{1.,.0}});
    const FVector Neck = Move.Torso.TransformPosition(FVector(.012,0.,.595));
    Piece(5,Move.Torso);
    Piece(9,FTransform(FRotator(.65*Pitch+Nod,Look,Move.Path.Roll),Neck));
    if (!Mid) Riding::Vest(Emit,Move.Torso,Pilot.Variant);

    // Return the instrument over the outside shoulder, passing clear of
    // the shoulder plate. Both gloves recover into their normal carry sockets.
    const double Draw = Pilot.Gear < 0 || Far ? .0 : Ease(.782,.994,T);
    FVector Support = FVector::ZeroVector;
    FVector Cuff = FVector::ZeroVector;
    FTransform Carry = FTransform::Identity;
    if (Pilot.Gear >= 0 && !Far)
    {
        const double Swing = Ease(.612,.77,T)*Ease(.62,1.32,Move.Drop);
        const FRotator Attach = Pilot.Gear == 4 ? FRotator(0.,180.,-8.) : FRotator(76.+21.*Swing,-129.,32.);
        const FVector Point = Pilot.Gear == 4 ? FVector(-.314,.08,.314+.118*Swing) : FVector(-.282,.116,.166+.17*Swing);
        const FTransform Stowed = FTransform(Attach,Point)*Move.Torso;
        Carry = Stowed;
        if (Draw > .0)
        {
            const Detail::FBody Ready(Pilot);
            const FTransform Feet(Move.Path.Feet);
            const FTransform Held = Ready.Device*Feet;
            const double Arc = FMath::Sin(3.14159265358979*Draw);
            const FVector Guide(.042*Arc,.344*Arc,.142*Arc);
            Carry = Between(Stowed,Held,Draw)*FTransform(Guide);
            Support = Feet.TransformPosition(Ready.Hand(Pilot,-1.));
            if (Pilot.Gear == 4) Cuff = Held.TransformPosition(Detail::LoopElbow());
        }
        Emit(GearMesh(Pilot.Gear),Carry);
    }
    for (int32 I=0; I<2; ++I)
    {
        const double Sign = I ? 1. : -1.;
        const FTransform Shoe = Move.Shoe(Sign);
        const FVector Hip = Move.Hip(Sign);
        const FVector Ankle = Shoe.GetTranslation();
        const FVector Knee = Move.Knee(Sign,Hip,Ankle);
        Piece(2,FMove::Hinge(Hip,Knee,Sign,.440));
        Piece(3,Detail::Segment(Knee,Ankle,.414));
        Piece(4,Shoe);

        const FTransform Hand = Move.Hand(Edge,Sign);
        const FVector Wrist = Hand.GetTranslation();
        const FVector Shoulder = Move.Shoulder(Sign);
        const double Take = I ? Ease(.0,.267,Draw) : Ease(.382,.955,Draw);
        FVector Target = Wrist;
        FVector Elbow = Move.Elbow(Sign,Shoulder,Wrist);
        if (Take > 0.)
        {
            const FVector Grip = Pilot.Gear==4 ? FVector(-.078,.011,-.13) : FVector(-.004,.011,-.091);
            const FVector Seat = I ? Carry.TransformPosition(Grip) : Support;
            Target = BlendPoint(Wrist,Seat,Take) + FVector(-.081,.177*Sign,.112)*FMath::Sin(3.14159265358979*Take);
            Elbow = Move.Elbow(Sign,Shoulder,Target,false,Take);
            if (Pilot.Gear==4 && I)
            {
                Elbow = BlendPoint(Elbow,Cuff,Ease(.751,.985,Draw));
            }
        }
        Piece(0,FMove::Hinge(Shoulder,Elbow,Sign,.308));
        if (Far || Take > .32)
        {
            Piece(1,Detail::Segment(Elbow,Target,Far ? .314 : .343));
        }
        else
        {
            Emit(Mid ? TEXT("suit_runner_wrist_mid") : TEXT("suit_runner_wrist"),
                 Detail::Segment(Elbow,Target,.31));
            Emit(I ? TEXT("suit_ledge_palm_r") : TEXT("suit_ledge_palm_l"),Hand*FTransform(Target-Wrist));
        }
    }
}

} // namespace SuitPoses
