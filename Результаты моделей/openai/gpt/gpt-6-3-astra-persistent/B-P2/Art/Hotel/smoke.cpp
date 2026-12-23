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
#include "Hotel.inl"
int main()
{
    using namespace BWHotel;
    static_assert(HotelCount==int(std::size(Hotel)));
    static_assert(std::size(HotelLoot)==29 && std::size(HotelDoors)==4);
    static_assert(std::size(HotelTrees)==5 && std::size(HotelProps)==16);
    static_assert(std::size(HotelStairs)==14);
    static_assert(HotelCount==214 && std::size(HotelLinks)==168);
    static_assert(std::size(HotelLights)==17 && std::size(HotelFloorZ)==6);
    int base=0;
    for (const auto& part: Hotel)
    {
        assert(part.NumBoxes>0 && part.NumBoxes<=10);
        assert(std::strncmp(part.Name,"Hotel",5)==0);
        assert(part.Section!=Foundation);
        if (part.Section==Wall && part.Box[0].Center.Z-part.Box[0].HalfSize.Z<=121) ++base;
        for (int i=0;i<part.NumBoxes;++i)
        {
            auto& box=part.Box[i];
            assert(box.HalfSize.X>0 && box.HalfSize.Y>0 && box.HalfSize.Z>0);
        }
    }
    assert(base==9);
    for (const auto& d:HotelDoors)
    {
        assert(d.Center.Z==0 && std::abs(d.Yaw)<=180);
    }
    assert(HotelDoors[0].Center.X==1560 && HotelDoors[0].Yaw==0);
    assert(HotelLoot[2].Z==HotelRoofZ);
    auto present=[](const char* name) {
        for (const auto& p:Hotel) if (!std::strcmp(p.Name,name)) return true;
        return false;
    };
    assert(present("HotelPower"));
    for (const auto& lamp:HotelLights) assert(present(lamp.Part));
    for (const auto& link:HotelLinks) assert(present(link.Parent) && present(link.Child));
    for (const auto& stair:HotelStairs)
    {
        assert(stair.Top.Z>stair.Bottom.Z && stair.Width>140);
        double length=std::hypot(stair.Top.Y-stair.Bottom.Y,stair.Top.X-stair.Bottom.X);
        assert(length>=205 && (stair.Top.Z-stair.Bottom.Z)/length<.61);
    }
    for (const auto& prop:HotelProps)
        assert(!std::strncmp(prop.Name,"Kit",3) && (prop.Center.Z==0 || prop.Center.Z==HotelPoolZ));
    assert(HotelSpan.Z>=HotelRoofZ);
}
