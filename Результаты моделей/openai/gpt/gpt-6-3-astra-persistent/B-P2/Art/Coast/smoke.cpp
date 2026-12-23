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
namespace FMath
{
    static double Cos(double x) { return std::cos(x); }
    static double Sin(double x) { return std::sin(x); }
}
#include "Coast.inl"
int main()
{
    using namespace BWCoast;
    static_assert(LighthouseCount==int(std::size(Lighthouse)));
    static_assert(ChapelCount==int(std::size(Chapel)));
    static_assert(std::size(LighthouseLoot)>=3 && std::size(ChapelLoot)>=3);
    auto inspect=[](const FPiece& part){
        assert(part.NumBoxes>=0 && part.NumBoxes<=10);
        assert(std::strncmp(part.Name,"Coast",5)==0);
        for(int i=0;i<part.NumBoxes;++i){
            auto& box=part.Box[i];
            assert(box.HalfSize.X>0 && box.HalfSize.Y>0 && box.HalfSize.Z>0);
        }
    };
    for(auto& p:Lighthouse)inspect(p);
    for(auto& p:Chapel)inspect(p);
    assert(std::strcmp(Lighthouse[LighthouseLampIndex].Name,"CoastLLamp")==0);
    assert(std::abs(LighthouseBeam(0).X-1.)<.001);
    assert(std::abs(LighthouseBeam(3).Y-1.)<.001);
    assert(std::abs(LighthouseBeam(6).X+1.)<.001);
    assert(LighthouseBeamYaw(3)==90.);
    assert(ChapelLadder.Exit.Z==ChapelDeckZ);
    assert(LighthouseLadder.Exit.Z==LighthouseDeckZ);
}
