#pragma once
#include "TideWorld.h"

// A driver sees a centre line, its own motion and the bends ahead. The output
// goes through Drive and MoveRide with the same limits as human controls.
namespace Tide::Traffic
{
struct FGuidance
{
    V Target=V::ZeroVector,Nearest=V::ZeroVector;
    double Progress=.0,Remaining=.0,Offset=.0,Limit=.0;
};

inline FGuidance Follow(const FVehicle& Unit,FInput& Input,FDrivePath& Plan,double Lane=.0)
{
    const auto& P=Plan.Points;
    const auto& Length=Plan.Length;
    const int Last=P.Num()-1;
    FGuidance Result;
    if(Last<1)return Result;
    bool Bike=Unit.Kind==EVehicle::Bike;
    const double Speed=FMath::Max(.0,Unit.Speed);
    const double Cruise=Bike?35.9:28.;
    int Best=FMath::Clamp(Plan.Section,0,Last-1);
    double D=1.e12;
    for(int K=FMath::Max(0,Plan.Section-1);K<=FMath::Min(Last-1,Plan.Section+10);++K)
    {
        const V StepV=Flat(P[K+1]-P[K]);
        double U=Sat(((Unit.P-P[K])|StepV)/FMath::Max(.0001,StepV.SizeSquared2D()));
        V Point=FMath::Lerp(P[K],P[K+1],U);
        double Error=V::DistSquared2D(Unit.P,Point);
        if(Error>D)continue;
        D=Error;
        Result.Nearest=Point;Best=K;
        Result.Progress=Mix(Length[K],Length[K+1],U);
    }
    Plan.Section=Best;
    Result.Remaining=Length[Last]-Result.Progress;
    Result.Offset=FMath::Sqrt(D);
    auto Sample=[&](double Ahead)
    {
        double Along=Result.Progress+Ahead;
        int K=Best;
        while(K<Last-1&&Length[K+1]<Along)++K;
        while(K>0&&Length[K]>Along)--K;
        double U=(Along-Length[K])/FMath::Max(.01,Length[K+1]-Length[K]);
        V Point=FMath::Lerp(P[K],P[K+1],U);
        if(Lane!=0.)Point+=Side((P[K+1]-P[K]).GetSafeNormal2D())*Lane;
        return Point;
    };

    double Look=4.+Speed*(Bike?.40:.48);
    V Projected=Unit.P+Flat(Unit.Vel)*(Bike?.078:.135);
    Result.Target=Sample(Look);
    double Heading=R::NormalizeAxis(AngleTo(Result.Target-Projected)-Unit.Yaw);
    double Grip=Bike?123.:94.;
    double Rate=Grip*(.29+.88*Step(0.,6.,Speed))*(1.-(Bike?.4:.27)*Sat(Speed/Cruise));
    double Preview=FMath::Max(2.4,V::Dist2D(Projected,Result.Target));
    double Command=FMath::RadiansToDegrees(2.*FMath::Sin(FMath::DegreesToRadians(Heading))*FMath::Max(4.,Speed)/Preview);
    if(FMath::Abs(Heading)>66.)Command=FMath::Sign(Heading)*Rate;
    Input.Right=FMath::Clamp(Command/Rate,-1.,1.);

    // Estimate curvature over short chords; work backwards from the bend at
    // the braking rate available to this chassis. Tight turns on the near
    // side matter more than a turn after another 40 metres of straight road.
    double Limit=Cruise*1.14;
    V Prev=Sample(-5.),Next=Sample(0.);
    for(int K=0;K<12;++K)
    {
        double At=K*5.;
        V End=Sample(At+5.);
        V Along=Next-Prev,Forth=End-Next;
        double Curvature=(Along.GetSafeNormal2D()-Forth.GetSafeNormal2D()).Size2D()*.2;
        double Corner=FMath::Max(31.,(Bike?14.1:12.9)/FMath::Max(.001,Curvature));
        double Steep=FMath::Abs(End.Z-Prev.Z)/10.;
        if(Steep>.19)Corner=FMath::Min(Corner,FMath::Square(Mix(23.,10.,Step(.19,.52,Steep))));
        double BrakePath=FMath::Max(.0,At-.26*Speed-2.8);
        Limit=FMath::Min(Limit,FMath::Sqrt(Corner+BrakePath*(Bike?37.:39.)));
        Prev=Next;Next=End;
    }
    Limit=FMath::Min(Limit,Mix(50.,5.3,Step(12.,64.,FMath::Abs(Heading))));
    Limit=FMath::Min(Limit,Mix(49.,7.1,Step(1.33,4.,Result.Offset)));
    if(Result.Remaining<26.)Limit=FMath::Min(Limit,FMath::Sqrt(100.+Result.Remaining*32.));
    Result.Limit=Limit;
    Input.Run=Limit>Cruise+1.3&&Unit.Boost>.12;
    const double Want=Limit/(Cruise*(Input.Run?1.46:1.));
    Input.Forward=FMath::Clamp(Want+(Limit-Speed)*.053,.0,1.);
    Input.Crouch=Speed>Limit+3.1;
    return Result;
}
}
