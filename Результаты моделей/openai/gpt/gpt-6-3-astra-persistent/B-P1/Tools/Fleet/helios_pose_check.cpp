// Compile against the local vector and transform test stubs, outside Unreal.
#include "HeliosPoses.h"
#include <iomanip>
#include <iostream>

int main()
{
    double Time = 0., RangeSq = 0.;
    std::cout << std::setprecision(17);
    while (std::cin >> Time >> RangeSq)
    {
        Tide::HeliosPoses::Draw(Time, RangeSq, [](const TCHAR* Name, const FTransform& Pose)
        {
            std::cout << Name;
            for (const FVector& A : {Pose.x, Pose.y, Pose.z, Pose.p})
                std::cout << ' ' << A.X << ' ' << A.Y << ' ' << A.Z;
            std::cout << '\n';
        });
    }
}
