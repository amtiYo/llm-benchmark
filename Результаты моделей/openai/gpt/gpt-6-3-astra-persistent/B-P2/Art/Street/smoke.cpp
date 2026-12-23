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
#include "Street.inl"
int main()
{
    using namespace BWStreet;
    static_assert(ShopCount==6 && ShopCount==std::size(Shops));
    assert(StreetEntrance.Y==-170 && StreetDoorYaw==0);
    for(const auto& shop:Shops)
    {
        assert(shop.Count>=16 && shop.Count<=24);
        assert(!std::strcmp(shop.Atlas,"Street"));
        assert(shop.Span.Y>=1360 && shop.Span.X<=775 && shop.Span.Z<=336);
        int base=0;
        auto found=[&](const char* name)
        {
            for(int i=0;i<shop.Count;++i)
                if(!std::strcmp(shop.Pieces[i].Name,name))return true;
            return false;
        };
        for(int i=0;i<shop.Count;++i)
        {
            const auto& part=shop.Pieces[i];
            assert(part.NumBoxes>0 && part.NumBoxes<=10);
            assert(std::strncmp(part.Name,"Street",6)==0);
            if(part.Material==Glass) assert(part.Section==Pane);
            if(part.Section==Wall && part.Box[0].Center.Z-part.Box[0].HalfSize.Z<=121) ++base;
            for (int j=0;j<part.NumBoxes;++j)
            {
                const auto& box=part.Box[j];
                assert(box.HalfSize.X>0 && box.HalfSize.Y>0 && box.HalfSize.Z>0);
            }
        }
        assert(base==4 && found(shop.Power) && !found(shop.Proxy));
        assert(shop.LootCount==3 && shop.LightCount>=4);
        for(int i=0;i<shop.LinkCount;++i)
            assert(found(shop.Links[i].Parent) && found(shop.Links[i].Child));
        for(int i=0;i<shop.LightCount;++i)
            assert(found(shop.Lights[i].Part) && shop.Lights[i].Radius>0);
    }
}
