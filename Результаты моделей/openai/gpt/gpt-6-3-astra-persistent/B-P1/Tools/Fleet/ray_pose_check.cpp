// Offline Draw parity reader, linked only by ray_check.py.
#include "RayPoses.h"
#include <iomanip>
#include <iostream>

namespace
{
void Print(const TCHAR* Name, const FTransform& T)
{
    std::cout << Name;
    for (const FVector& Column : {T.x, T.y, T.z, T.p})
        std::cout << ' ' << Column.X << ' ' << Column.Y << ' ' << Column.Z;
    std::cout << '\n';
}
}

int main()
{
    using namespace Tide::RayPoses;
    FState State;
    std::cout << std::setprecision(17);
    while (std::cin >> State.Steer >> State.Thrust >> State.Spin >> State.Lift
                    >> State.Speed >> State.Charge >> State.Cockpit >> State.Boosting)
    {
        Print("mount", Mount(State, FTransform::Identity));
        Print("eye", FTransform(Eye()));
        Print("hip", Hip());
        Print("pedal_l", Pedal(false));
        Print("pedal_r", Pedal(true));
        Print("grip_l", Grip(false, State));
        Print("grip_r", Grip(true, State));
        Draw(State, Print);
    }
    return 0;
}
