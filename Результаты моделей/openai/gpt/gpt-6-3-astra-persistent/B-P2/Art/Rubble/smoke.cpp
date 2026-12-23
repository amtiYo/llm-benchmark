// Compile placement tables in isolation, independent of engine binaries.
#define TEXT(value) value
using TCHAR=char;
struct FVector{double X,Y,Z;FVector(double x,double y,double z):X(x),Y(y),Z(z){}};
enum class EStuff{Concrete,Plaster,Stone,Roof,Timber,Metal};
#include "Rubble.inl"
static_assert(BWRubble::PileCount==8 && BWRubble::ChunkCount==14);
int main(){
    for(const auto& item:BWRubble::Piles){
        if(!item.Name || item.Size.X<250 || item.Size.Z>65 || item.Radius<100)return 1;
    }
    for(const auto& item:BWRubble::Chunks){
        if(!item.Name || item.Size.X>55 || item.Radius>45)return 2;
    }
}
