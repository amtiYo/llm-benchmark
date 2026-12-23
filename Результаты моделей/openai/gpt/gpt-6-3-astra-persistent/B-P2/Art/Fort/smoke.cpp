// Verify the exported header outside Unreal with only the required value types.
#include <cassert>
#include <cmath>
#include <cstring>
#include <iterator>
using TCHAR = char;
#define TEXT(x) x
struct FVector
{
    double X,Y,Z;
    FVector(double x,double y,double z):X(x),Y(y),Z(z) {}
};
#include "Fort.inl"
int main()
{
    using namespace BWFort;
    static_assert(FortCount==int(std::size(Fort)));
    static_assert(std::size(FortLoot)==12 && std::size(FortDoors)==3);
    static_assert(std::size(FortStairs)==2);
    int base=0;
    for (const auto& part: Fort)
    {
        assert(part.NumBoxes>0 && part.NumBoxes<=10);
        assert(std::strncmp(part.Name,"Fort",4)==0);
        assert(part.Section!=Foundation);
        if (part.Section==Wall && part.Box[0].Center.Z-part.Box[0].HalfSize.Z<=121) ++base;
        for (int i=0;i<part.NumBoxes;++i)
        {
            auto& box=part.Box[i];
            assert(box.HalfSize.X>0 && box.HalfSize.Y>0 && box.HalfSize.Z>0);
        }
    }
    assert(base==24);
    for (const auto& d:FortDoors)
    {
        assert(d.Center.Z==0 && std::abs(d.Yaw)<=180);
    }
    auto present=[](const char* name) {
        for (const auto& p:Fort) if (!std::strcmp(p.Name,name)) return true;
        return false;
    };
    for (const auto& lamp:FortLights) assert(present(lamp.Part));
    for (const auto& link:FortLinks) assert(present(link.Parent) && present(link.Child));
    for (const auto& stair:FortStairs)
    {
        assert(stair.Top.Z==FortDeckZ && stair.Bottom.Z==0 && stair.Width>140);
        assert(std::abs(stair.Top.Y-stair.Bottom.Y)>700);
    }
    assert(FortSpan.Z>=FortRoofZ);
}
