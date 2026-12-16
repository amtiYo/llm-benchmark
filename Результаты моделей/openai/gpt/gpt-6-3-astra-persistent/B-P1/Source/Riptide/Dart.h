#pragma once
#include "TideWorld.h"
#include "DartPoses.h"

namespace Tide
{
inline DartPoses::FState BikeFrame(const FVehicle& Unit,bool Cockpit)
{
    DartPoses::FState State;
    State.Steer=Unit.Steer*(1.-.76*Sat(FMath::Abs(Unit.Speed)/21.));
    State.Spin=Unit.Spin;State.Speed=Unit.Speed;State.Charge=Unit.Boost;
    State.Front=Unit.Forks;State.Rear=Unit.Damper;
    State.Cockpit=Cockpit;State.Boosting=Unit.Boosting;
    State.Parked=Unit.Driver<0&&FMath::Abs(Unit.Speed)<.15;
    return State;
}
}
