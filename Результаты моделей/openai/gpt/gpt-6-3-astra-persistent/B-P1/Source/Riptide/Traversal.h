#pragma once
#include "TideWorld.h"
#include "SuitLedge.h"

namespace Tide::Climbing
{
inline SuitPoses::FLedge Pose(const FMantle& Grip,double Time)
{
    SuitPoses::FLedge Edge;
    Edge.Rise=Grip.Rise;Edge.Advance=Grip.Advance;Edge.Approach=Grip.Approach;
    Edge.Depth=Grip.Depth;Edge.Drop=Grip.Drop;Edge.Left=Grip.Left;Edge.Right=Grip.Right;
    Edge.bRight=Grip.RightKnee;Edge.Progress=Grip.Duration>.0?Sat((Time-Grip.Start)/Grip.Duration):.0;
    return Edge;
}
inline T Frame(const FMantle& Grip){return T(R(.0,AngleTo(Grip.Axis),.0),Grip.Lip);}
inline V World(const FMantle& Grip,V Offset){return Grip.Lip+Rot(Offset,Grip.Axis);}
}
