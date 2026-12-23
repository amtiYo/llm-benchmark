#pragma once
#include <cmath>
// Ponte Alto. Include Airbase.inl first. Units are cm, +X along the road,
// +Y across to the right, and Z=0 at the driving surface.
namespace BWCrossing
{
    static constexpr const TCHAR* Atlas=TEXT("Cross");
    static constexpr double SpanLength=2400.,RampLength=1200.,BayLength=600.;
    static constexpr double RoadHalf=350.,DeckHalf=525.,WalkY=431.,WalkZ=5.;
    static constexpr double PierBase=-1160.,FootLength=600.,ClearZ=-136.;
    static constexpr double LiftDegrees=65.,GateDegrees=89.92;
    struct FModule
    {
        const BWAero::FPiece* Pieces;
        int Count;
        const TCHAR* Low;
        FVector Center;
        FVector HalfSize;
    };
}
#include "CrossingData.inl"

namespace BWCrossing
{
    // Fixed(1) appends two lights to the 36 ordinary pieces. Each bay uses
    // nine consecutive pieces, in order of increasing X. The ramp has two
    // bays of seven and no built-in support or gradient.
    static inline const FModule& Fixed(int Variant=0) { return Variant?LightData:FixedData; }
    static inline const FModule& Ramp() { return RampData; }
    static inline const FModule& Pier() { return PierData; }
    static inline const FModule& Foot() { return FootData; }
    static inline const FModule& Pivot(){ return PivotData; }
    static inline const FModule& Switch(){ return SwitchData; }
    static inline int BayIndex(int Piece,bool Incline=false)
    {
        const int N=Incline?7:9;
        return Piece<0 || Piece>=N*(Incline?2:4)?-1:Piece/N;
    }

    inline const FVector Lights[]={ FVector(1200,-268,634),FVector(1200,268,634) };
    inline const FVector Perches[]={ FVector(444,-502,339),FVector(774,502,339),
                                     FVector(1676,-502,339),FVector(1956,502,339) };
    inline const FVector WalkLoot[]={ FVector(293,-431,5),FVector(2067,431,5) };
    static inline FVector SwitchMount(){ return FVector(-492,364,0); }
    static inline FVector SwitchContact(){ return FVector(-24,0,119); }
    static inline FVector GateHinge(){ return FVector(-312,-348,111); }
    static inline FVector Signal(){ return FVector(-393,-364,276); }
    static inline FVector RamBase(){ return FVector(162,0,-639); }
    static inline FVector RamLug(){ return FVector(456,0,-135); }
    static inline FVector Hinge(int End){ return FVector(End?2400:0,0,0); }
    static inline FQuat Direction(int End){ return End?FQuat(0,0,1,0):FQuat(0,0,0,1); }
    // Place one Pivot instead of a Pier at each Hinge, with this transform
    // relative to the 24 m opening. SwitchMount is relative to each Pivot.
    static inline FTransform PivotPose(int End){ return FTransform(Direction(End),Hinge(End)); }
    static inline double Unit(double T){return T<0.?0.:T>1.?1.:T;}
    static inline FQuat Raise(double D)
    {
        const double A=D*.00872664625997164788;
        return FQuat(0.,-std::sin(A),0.,std::cos(A));
    }
    static inline FQuat Across(double D)
    {
        const double A=D*.00872664625997164788;
        return FQuat(std::sin(A),0.,0.,std::cos(A));
    }

    // Center and HalfSize are local to the individual moving model. Transform
    // them by the returned Pose. The two leaf boxes run to Z=0. Decorative
    // rails and the rams are outside these simple deck collision envelopes.
    struct FMoving
    {
        const TCHAR* Name=nullptr;
        FTransform Pose=FTransform(FQuat(0,0,0,1),FVector(0,0,0));
        FVector Center=FVector(0,0,0), HalfSize=FVector(0,0,0);
    };
    struct FLift { int Count=10; FMoving Part[10]; };
    // Optional edge cap when a neighbouring lane slab falls. Attach to the
    // surviving slab. Side is -1 or +1. Edge 0,1,2,3 faces +X,-X,+Y,-Y.
    // The returned bounds cover the decoration only. No collision is needed.
    static inline FMoving FracturePose(int Bay,int Side,int Edge,bool Low=false)
    {
        const bool AcrossRoad=Edge<2;
        const double Sign=(Edge&1)?-1.:1.;
        const double Half=AcrossRoad?175.:300.;
        const auto O=FVector(Bay*600.+300.+(AcrossRoad?300.*Sign:0.),
                             (Side<0?-175.:175.)+(AcrossRoad?0.:175.*Sign),0.);
        const auto R=AcrossRoad?Direction(Edge&1):FQuat(0.,0.,.7071067811865475*Sign,.7071067811865475);
        const auto Name=AcrossRoad?(Low?TEXT("CrossFractureLow"):TEXT("CrossFracture")):
                                  (Low?TEXT("CrossSplitLow"):TEXT("CrossSplit"));
        return {Name,FTransform(R,O),FVector(0,0,-44.),FVector(100.,Half,62.)};
    }
    static constexpr const TCHAR* ClosedLow=TEXT("CrossClosedLow");
    static constexpr const TCHAR* OpenLow=TEXT("CrossOpenLow");
    // Open 0 is level, 1 fully raised. GateOpen 0 stops traffic, 1 clears it.
    // 0,1 decks / 2,3 arms / 4,5 paired housings / 6,7 paired rods / 8,9 lights.
    // Keep the pivot supports in place. ClosedLow and OpenLow are optional
    // single-draw replacements for all ten moving parts at the two end states.
    static inline FLift Pose(double Opening,double GateOpen,bool Low=false)
    {
        const double T=Unit(Opening),G=Unit(GateOpen);
        const auto Leaf=Raise(T*LiftDegrees),Gate=Across(G*GateDegrees);
        const auto Pin=Leaf.RotateVector(RamLug());
        const auto A=RamBase();
        const auto Slope=Raise(std::atan2(Pin.Z-A.Z,Pin.X-A.X)*57.29577951308232);
        const bool Stop=T>.0001 || G<.001;
        const TCHAR* Lamp=Stop?TEXT("CrossStop"):G<.999?TEXT("CrossCaution"):TEXT("CrossGo");
        FLift P;
        for(int I=0;I<2;++I)
        {
            const auto Q=Direction(I);
            const auto H=Hinge(I);
            P.Part[I]={Low?TEXT("CrossLeafLow"):TEXT("CrossLeaf"),FTransform(Q*Leaf,H),
                       FVector(600,0,-42),FVector(600,486,42)};
            P.Part[2+I]={Low?TEXT("CrossGateLow"):TEXT("CrossGate"),FTransform(Q*Gate,H+Q.RotateVector(GateHinge())),
                         FVector(0,343,0),FVector(14,356,12)};
            P.Part[4+I]={Low?TEXT("CrossRamLow"):TEXT("CrossRam"),FTransform(Q*Slope,H+Q.RotateVector(A)),
                         FVector(260,0,0),FVector(288,316,31)};
            P.Part[6+I]={Low?TEXT("CrossRodLow"):TEXT("CrossRod"),FTransform(Q*Slope,H+Q.RotateVector(Pin)),
                         FVector(-256,0,0),FVector(284,312,29)};
            P.Part[8+I]={Lamp,FTransform(Q,H+Q.RotateVector(Signal())),
                         FVector(0,0,0),FVector(26,23,56)};
        }
        return P;
    }
}
