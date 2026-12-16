// Compile outside UE against Tools/Suits/tests/PoseMath.hpp.
#include "InstrumentPoses.h"
#include <iomanip>
#include <iostream>

namespace
{
void Print(const TCHAR* Name, const FTransform& Pose)
{
    std::cout << Name;
    for (const FVector& A : {Pose.x, Pose.y, Pose.z, Pose.p})
        std::cout << ' ' << A.X << ' ' << A.Y << ' ' << A.Z;
    std::cout << '\n';
}
}

int main(int argc, char**)
{
    using namespace Tide::InstrumentPoses;
    FState State;
    std::cout << std::setprecision(17);
    while (std::cin >> State.Kind >> State.Steer >> State.Thrust >> State.Speed >> State.Charge
                    >> State.Hull >> State.Pitch >> State.Roll >> State.Climb >> State.Altitude
                    >> State.Boosting >> State.Heading)
    {
        if (argc > 1)
        {
            double RangeSq = 0.;
            if (!(std::cin >> RangeSq)) return 1;
            Trim(State, Print, RangeSq);
            continue;
        }
        Print("eye", FTransform(Eye(State.Kind)));
        Print("grip_l", Grip(false, State));
        Print("grip_r", Grip(true, State));
        Print("pedal_l", Pedal(false, State));
        Print("pedal_r", Pedal(true, State));
        Draw(State, Print);
    }
    return 0;
}
