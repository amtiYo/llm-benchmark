// Standalone validation for the local collision data, independent of the runtime.
#include <cassert>
#include <cmath>
#include <iostream>
#include <fstream>
#include <string>
#include <set>
using TCHAR=char;
#define TEXT(x) x
struct FVector {
    double X,Y,Z;
    FVector(double a,double b,double c):X(a),Y(b),Z(c){}
};
#include "Airbase.inl"
using BWAero::FBlock;
bool blocked(const FVector p,const FBlock& b,double pad=0.,double height=175.){
    const double r=b.Yaw*.017453292519943295;
    const double x=p.X-b.Center.X, y=p.Y-b.Center.Y;
    const double dx=x*std::cos(r)+y*std::sin(r);
    const double dy=y*std::cos(r)-x*std::sin(r);
    const double dz=p.Z-b.Center.Z-dx*b.Rise;
    return std::abs(dx)<b.HalfSize.X+pad && std::abs(dy)<b.HalfSize.Y+pad &&
           dz<b.HalfSize.Z-.01 && dz+height>-b.HalfSize.Z;
}
template<class T>
void clear(const T& building,const FVector& p,double pad=34.){
    for(auto& part:building){
        for(int i=0;i<part.NumBoxes;i++){
            if(blocked(p,part.Box[i],pad)){
                std::cerr<<"Blocked at "<<p.X<<", "<<p.Y<<", "<<p.Z<<" by "<<part.Name<<"\n";
                std::abort();
            }
        }
    }
}
int main(int argc,char** argv){
    using namespace BWAero;
    std::set<std::string> meshes;
    auto verify=[&](auto& building){
        int sum=0;
        for(auto& piece:building){
            assert(piece.Name && piece.NumBoxes>0 && piece.NumBoxes<=10);
            assert(meshes.emplace(piece.Name).second);
            for(int i=0;i<piece.NumBoxes;i++){
                auto s=piece.Box[i].HalfSize;
                assert(s.X>0 && s.Y>0 && s.Z>0);
            }
            sum+=piece.NumBoxes;
        }
        std::cout<<sum<<" collision boxes verified.\n";
    };
    verify(Hangar);verify(Tower);
    for(auto p:HangarLoot)clear(Hangar,p);
    for(auto p:TowerLoot)clear(Tower,p);
    for(int x=-1550;x<=1550;x+=10)clear(Hangar,FVector(x,0,0));
    for(int x=0;x<=480;x+=10)clear(Tower,FVector(x,0,0));
    for(int y=0;y>=-141;y--)clear(Tower,FVector(0,y,0));
    for(int x=-266;x<=0;x++)clear(Tower,FVector(x,-141,0));
    for(int z=0;z<=960;z++)clear(Tower,FVector(-266,-141,z));
    for(int x=-266;x<=100;x++)clear(Tower,FVector(x,-141,960));
    for(int x=-506;x<=0;x++)clear(Tower,FVector(x,239,960));
    for(int x=-510;x<=510;x++){
        clear(Tower,FVector(x,592,960));
        clear(Tower,FVector(x,-592,960));
    }
    for(int y=-592;y<=592;y++){
        clear(Tower,FVector(-510,y,960));
        clear(Tower,FVector(510,y,960));
    }
    std::cout<<"Walkable clearances, ladder, both entrances, balcony and loot sites verified.\n";
    std::cout<<HangarCount<<" hangar pieces and "<<TowerCount<<" tower pieces.\n";
    if(argc>1){
        bool failed=false;
        for(auto& name:meshes){
            std::ifstream file(std::string(argv[1])+"/"+name+".bwm",std::ios::binary);
            if(!file){std::cout<<"Missing "<<name<<"\n";failed=true;}
        }
        if(failed)return 1;
        std::cout<<"All meshes present.\n";
    }
}
