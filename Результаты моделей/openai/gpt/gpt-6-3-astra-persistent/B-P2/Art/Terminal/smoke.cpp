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
#include "Terminal.inl"
int main()
{
    using namespace BWTerminal;
    static_assert(TerminalCount==int(std::size(Terminal)));
    static_assert(std::size(TerminalLoot)==14 && std::size(TerminalDoors)==5);
    static_assert(std::size(TerminalStairs)==2);
    int base=0;
    for (const auto& part: Terminal)
    {
        assert(part.NumBoxes>0 && part.NumBoxes<=10);
        assert(std::strncmp(part.Name,"Terminal",8)==0);
        assert(part.Section!=Foundation);
        if (part.Material==Glass) assert(part.Section==Pane);
        if (part.Section==Wall && part.Box[0].Center.Z-part.Box[0].HalfSize.Z<=121) ++base;
        for (int i=0;i<part.NumBoxes;++i)
        {
            auto& box=part.Box[i];
            assert(box.HalfSize.X>0 && box.HalfSize.Y>0 && box.HalfSize.Z>0);
        }
    }
    assert(base==22);
    for (const auto& d:TerminalDoors)
    {
        assert(d.Center.Z==0 && std::abs(d.Yaw)<=180);
    }
    auto present=[](const char* name) {
        for (const auto& p:Terminal) if (!std::strcmp(p.Name,name)) return true;
        return false;
    };
    for (const auto& lamp:TerminalLights) assert(present(lamp.Part));
    for (const auto& link:TerminalLinks) assert(present(link.Parent) && present(link.Child));
    for (const auto& stair:TerminalStairs)
    {
        assert(stair.Top.Z==TerminalDeckZ && stair.Bottom.Z==0 && stair.Width>140);
        assert(std::hypot(stair.Top.X-stair.Bottom.X,stair.Top.Y-stair.Bottom.Y)>700);
    }
    assert(TerminalSpan.Z>=TerminalRoofZ);
    assert(present("TerminalPower"));
}
