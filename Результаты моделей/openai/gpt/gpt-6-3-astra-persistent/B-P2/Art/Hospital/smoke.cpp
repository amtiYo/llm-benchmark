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
#include "Hospital.inl"
int main()
{
    using namespace BWHospital;
    static_assert(HospitalCount==int(std::size(Hospital)));
    static_assert(std::size(HospitalLoot)>=6 && std::size(HospitalDoors)==4);
    int base=0;
    for(const auto& part: Hospital){
        assert(part.NumBoxes>0 && part.NumBoxes<=10);
        assert(std::strncmp(part.Name,"Hospital",8)==0);
        assert(part.Section!=Foundation);
        if(part.Section==Wall && part.Box[0].Center.Z-part.Box[0].HalfSize.Z<=121)++base;
        for(int i=0;i<part.NumBoxes;++i){
            auto& box=part.Box[i];
            assert(box.HalfSize.X>0 && box.HalfSize.Y>0 && box.HalfSize.Z>0);
        }
    }
    assert(base==10);
    for(const auto& d:HospitalDoors){
        assert(d.Center.Z==0 && std::abs(d.Yaw)<=180);
    }
}
