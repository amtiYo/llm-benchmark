#pragma once
#include "TideWorld.h"
#include "RayPoses.h"

namespace Tide
{
inline RayPoses::FState RayFrame(const FVehicle& Unit,bool Cockpit)
{
    RayPoses::FState State;
    State.Steer=Unit.Steer;State.Thrust=Unit.Thrust;State.Spin=Unit.Spin;
    State.Lift=Unit.Bound;State.Speed=Unit.Speed;State.Charge=Unit.Boost;
    State.Cockpit=Cockpit;State.Boosting=Unit.Boosting;
    return State;
}
}
