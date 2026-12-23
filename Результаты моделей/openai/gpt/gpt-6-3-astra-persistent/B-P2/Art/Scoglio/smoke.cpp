// Standalone C++ ABI sanity check. No engine build is required.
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
#include "Scoglio.inl"
int main()
{
    using namespace BWScoglio;
    static_assert(ScoglioCount==int(std::size(Scoglio)));
    static_assert(std::size(ScoglioLoot)==20 && std::size(ScoglioDoors)==3);
    static_assert(std::size(ScoglioTrees)==4 && std::size(ScoglioProps)==15);
    static_assert(std::size(ScoglioStairs)==5);
    int base=0;
    for (const auto& part: Scoglio)
    {
        assert(part.NumBoxes>0 && part.NumBoxes<=10);
        assert(std::strncmp(part.Name,"Scoglio",7)==0);
        assert(part.Section!=Foundation);
        if (part.Section==Wall && part.Box[0].Center.Z-part.Box[0].HalfSize.Z<=121) ++base;
        for (int i=0;i<part.NumBoxes;++i)
        {
            auto& box=part.Box[i];
            assert(box.HalfSize.X>0 && box.HalfSize.Y>0 && box.HalfSize.Z>0);
        }
    }
    assert(base>30);
    for (const auto& d:ScoglioDoors)
    {
        assert(d.Center.Z==0 && std::abs(d.Yaw)<=180);
    }
    assert(ScoglioDoors[0].Center.X==-2660 && ScoglioDoors[0].Yaw==180);
    assert(ScoglioLoot[2].Z==ScoglioTowerZ);
    auto present=[](const char* name) {
        for (const auto& p:Scoglio) if (!std::strcmp(p.Name,name)) return true;
        return false;
    };
    assert(present("ScoglioPower"));
    for (const auto& lamp:ScoglioLights) assert(present(lamp.Part));
    for (const auto& link:ScoglioLinks) assert(present(link.Parent) && present(link.Child));
    for (const auto& stair:ScoglioStairs)
    {
        assert(stair.Top.Z>stair.Bottom.Z && stair.Width>140);
        double length=std::hypot(stair.Top.Y-stair.Bottom.Y,stair.Top.X-stair.Bottom.X);
        assert(length>=640 && (stair.Top.Z-stair.Bottom.Z)/length<.61);
    }
    for (const auto& prop:ScoglioProps)
        assert(!std::strncmp(prop.Name,"Kit",3) && prop.Center.Z==0);
    assert(ScoglioSpan.Z>=ScoglioTowerZ);
}
