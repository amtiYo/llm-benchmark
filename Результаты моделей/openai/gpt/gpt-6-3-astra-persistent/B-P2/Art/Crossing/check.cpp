// Standalone metadata and motion tests. No editor or engine process is required.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using TCHAR=char;
#define TEXT(x) x
struct FVector {
    double X,Y,Z;
    FVector(double a,double b,double c):X(a),Y(b),Z(c){}
    FVector operator+(const FVector& q)const{return {X+q.X,Y+q.Y,Z+q.Z};}
    FVector operator-(const FVector& q)const{return {X-q.X,Y-q.Y,Z-q.Z};}
    FVector operator*(double t)const{return {X*t,Y*t,Z*t};}
    double dot(const FVector& q)const{return X*q.X+Y*q.Y+Z*q.Z;}
    FVector cross(const FVector& q)const{return {Y*q.Z-Z*q.Y,Z*q.X-X*q.Z,X*q.Y-Y*q.X};}
    double length()const{return std::sqrt(dot(*this));}
};
struct FQuat {
    FVector V;
    double W;
    FQuat(double x,double y,double z,double w):V(x,y,z),W(w){}
    FQuat(const FVector& v,double w):V(v),W(w){}
    FQuat operator*(const FQuat& q)const{return {V*q.W+q.V*W+V.cross(q.V),W*q.W-V.dot(q.V)};}
    FVector RotateVector(const FVector& v)const{return v+V.cross(V.cross(v)+v*W)*2.;}
};
struct FTransform {
    FQuat Q;
    FVector P;
    FTransform(const FQuat& q,const FVector& p):Q(q),P(p){}
    FVector point(const FVector& p)const{return P+Q.RotateVector(p);}
};
#include "../Airbase/Airbase.inl"
#include "Crossing.inl"
using namespace BWCrossing;
constexpr double radians=3.14159265358979323846/180.;
std::set<std::string> meshes;
std::map<std::string,int> samples;
int motions=0;
FVector x(1.,0.,0.),y(0.,1.,0.),z(0.,0.,1.);
std::ostream& operator<<(std::ostream& o,const FVector& p){return o<<p.X<<' '<<p.Y<<' '<<p.Z;}
void print(const FMoving& part){
    std::cout<<std::setprecision(15);
    auto t=part.Pose;
    std::cout<<part.Name<<' '<<t.P<<' '<<t.Q.RotateVector(x)<<' '<<t.Q.RotateVector(y)<<' '<<t.Q.RotateVector(z)<<'\n';
}
void print(const FLift& p){
    for(const auto& part:p.Part)print(part);
}
void motion(double o,double g,bool low){
    auto p=Pose(o,g,low);
    assert(p.Count==10);
    for(int i=0;i<10;++i){
        auto& m=p.Part[i];auto& r=m.Pose;
        assert(std::abs(r.Q.V.dot(r.Q.V)+r.Q.W*r.Q.W-1.)<1.e-10);
        assert(m.Name && std::isfinite(r.P.X+r.P.Y+r.P.Z));
        assert(m.HalfSize.X>0 && m.HalfSize.Y>0 && m.HalfSize.Z>0);
        meshes.emplace(m.Name);
    }
    for(int i=0;i<2;++i){
        auto& leaf=p.Part[i].Pose;
        auto& gate=p.Part[2+i].Pose;
        auto& barrel=p.Part[4+i].Pose;
        auto& rod=p.Part[6+i].Pose;
        auto& signal=p.Part[8+i].Pose;
        assert((leaf.P-Hinge(i)).length()<1.e-8);
        assert((gate.P-PivotPose(i).point(GateHinge())).length()<1.e-8);
        assert((signal.P-PivotPose(i).point(Signal())).length()<1.e-8);
        assert((barrel.P-PivotPose(i).point(RamBase())).length()<1.e-8);
        assert((rod.P-leaf.point(RamLug())).length()<1.e-8);
        auto d=rod.P-barrel.P;auto n=barrel.Q.RotateVector(x);
        assert((n-rod.Q.RotateVector(x)).length()<1.e-8);
        assert((d-n*d.length()).length()<1.e-7);
        // Keep a minimum of 55 cm of rod inside the housing and leave the
        // rear hinge clear, including the two endpoints.
        assert(d.length()>575. && d.length()<1031.);
        const auto tip=leaf.point({1196.,0.,-50.});
        assert(i?tip.X>1200.:tip.X<1200.);
        const auto arm=gate.point({0.,696.,0.});
        assert(arm.Z>=111. && std::abs(arm.Y)<=349.);
    }
    ++motions;
}
void visit(const std::string& tag,const FModule& m,const FVector& p,double radius,double height,bool floor=true){
    ++samples[tag];
    bool supported=false;
    for(int i=0;i<m.Count;++i){
        auto& q=m.Pieces[i];
        for(int j=0;j<q.NumBoxes;++j){
            auto& b=q.Box[j];auto d=p-b.Center;
            auto a=b.Yaw*radians;
            double u=d.X*std::cos(a)+d.Y*std::sin(a);
            double v=d.Y*std::cos(a)-d.X*std::sin(a);
            double dz=d.Z-std::clamp(u,-b.HalfSize.X,b.HalfSize.X)*b.Rise;
            double dx=std::max(0.,std::abs(u)-b.HalfSize.X);
            double dy=std::max(0.,std::abs(v)-b.HalfSize.Y);
            if(std::abs(dz-b.HalfSize.Z)<.25 && dx*dx+dy*dy<=.25)supported=true;
            if(dx*dx+dy*dy<radius*radius && dz+height> -b.HalfSize.Z && dz+20.<b.HalfSize.Z){
                std::cerr<<tag<<" blocked in "<<q.Name<<" at "<<p<<'\n';assert(false);
            }
        }
    }
    assert(!floor || supported);
}
void route(){
    for(auto m:{Fixed(),Fixed(1),Ramp()}){
        const auto l=m.Count==14?1200.:2400.;
        for(int k=0;k<=l;++k)for(int side:{-1,1}){
            visit("Pedestrians",m,{double(k),side*WalkY,WalkZ},42.,191.);
            visit("Traffic",m,{double(k),side*173.,0.},162.,414.);
            visit("Heavy",m,{double(k),0.,0.},234.,426.);
        }
        for(int k=-900;k<=900;k+=3)
            visit("Boat overhead",m,{l*.5,double(k),-980.},230.,610.,false);
    }
    for(int s:{-1,1}){
        for(int k=-650;k<=140;++k){
            visit("Gate walkway",Pivot(),{double(k),s*WalkY,WalkZ},42.,191.,false);
            visit("Upright gate",Pivot(),{double(k),s*173.,0.},162.,414.,false);
        }
        for(int k=-900;k<=900;k+=3)visit("Boat pier clearance",Pivot(),{1200.,double(k),-980.},842.,610.,false);
    }
}
int read(const std::string& root,const std::string& name,const FModule* m=nullptr){
    std::ifstream file(root+"/"+name+".bwm",std::ios::binary);
    uint32_t header[3]={};
    file.read(reinterpret_cast<char*>(header),12);
    if(!file){std::cerr<<"Missing "<<name<<'\n';assert(false);}
    assert(header[0]==0x314d5742 && header[1] && header[2] && header[2]%3==0);
    std::vector<float> data(13*header[1]);
    file.read(reinterpret_cast<char*>(data.data()),header[1]*52);
    assert(file);
    if(m)for(unsigned i=0;i<header[1];++i){
        auto f=&data[13*i];auto q=FVector(f[0],f[1],f[2])-m->Center;
        if(std::abs(q.X)>m->HalfSize.X+.01 || std::abs(q.Y)>m->HalfSize.Y+.01 || std::abs(q.Z)>m->HalfSize.Z+.01){
            std::cerr<<name<<" out of bounds at "<<q+m->Center<<'\n';assert(false);
        }
    }
    return int(header[2])/3;
}
int main(int argc,char** argv){
    if(argc==6 && std::string(argv[1])=="--fracture"){
        print(FracturePose(std::stoi(argv[2]),std::stoi(argv[3]),std::stoi(argv[4]),std::stoi(argv[5])!=0));return 0;
    }
    if(argc==5 && std::string(argv[1])=="--pose"){
        print(Pose(std::stod(argv[2]),std::stod(argv[3]),std::stoi(argv[4])!=0));return 0;
    }
    if(argc==4 && std::string(argv[1])=="--sweep"){
        const int steps=std::stoi(argv[2]);assert(steps>0);
        for(int i=0;i<=steps;++i)print(Pose(double(i)/steps,double(steps-i)/steps,std::stoi(argv[3])!=0));
        return 0;
    }
    for(auto m:{Fixed(),Fixed(1),Ramp(),Pier(),Foot(),Pivot(),Switch()}){
        assert(m.Count>0 && m.Count<=45);
        meshes.insert(m.Low);
        std::set<std::string> names;
        int boxes=0;
        for(int i=0;i<m.Count;++i){
            auto& p=m.Pieces[i];
            assert(p.Name && p.NumBoxes>=1 && p.NumBoxes<=10);
            assert(names.insert(p.Name).second);
            meshes.insert(p.Name);
            for(int j=0;j<p.NumBoxes;++j){
                auto& b=p.Box[j];
                assert(b.HalfSize.X>0 && b.HalfSize.Y>0 && b.HalfSize.Z>0);
                assert(std::abs(b.Yaw)<=180. && std::abs(b.Rise)<=1.4);
                ++boxes;
            }
        }
        std::cout<<m.Low<<" / "<<m.Count<<" pieces / "<<boxes<<" blocks";
        if(argc==2){
            auto low=read(argv[1],m.Low,&m);assert(low<=12000);
            int high=0;for(auto& n:names)high+=read(argv[1],n,&m);
            std::cout<<" / "<<high<<" near / "<<low<<" distant triangles";
        }
        std::cout<<'\n';
    }
    for(int i=0;i<=8000;++i)motion(i/8000.,.5+.62*std::cos(i*.013),i%2);
    motion(.0,1.,false);motion(.0,.5,true);motion(.0,.0,false);
    route();
    int seams=0;
    for(bool low:{true,false})for(int b=0;b<4;b++)for(int s:{-1,1})for(int edge=0;edge<4;edge++){
        auto p=FracturePose(b,s,edge,low);
        const auto& slab=Fixed().Pieces[9*b+(s<0?0:4)].Box[0];
        auto n=(edge>=2?y:x)*(edge%2?-1.:1.);
        auto origin=slab.Center+z*slab.HalfSize.Z+n*(edge>=2?slab.HalfSize.Y:slab.HalfSize.X);
        assert((p.Pose.Q.RotateVector(x)-n).length()<1.e-9);
        assert((p.Pose.P-origin).length()<1.e-9);
        if(meshes.emplace(p.Name).second && argc==2){
            const FModule bounds={nullptr,0,p.Name,p.Center,p.HalfSize};
            read(argv[1],p.Name,&bounds);
        }
        ++seams;
    }
    std::cout<<seams<<" matched damage seams\n";
    meshes.insert(ClosedLow);meshes.insert(OpenLow);
    if(argc==2)for(auto& m:meshes){
        auto n=read(argv[1],m);
        if(m==ClosedLow || m==OpenLow)assert(n<=12000);
    }
    if(argc==2)for(bool low:{true,false})for(double gate:{0.,.5,1.}){
        const auto lift=Pose(.0,gate,low);
        for(int i=2;i<lift.Count;i++){
            const auto& p=lift.Part[i];
            const FModule bounds={nullptr,0,p.Name,p.Center,p.HalfSize};
            read(argv[1],p.Name,&bounds);
        }
    }
    std::cout<<motions<<" paired leaf, arm, rod and stroke checks. "<<meshes.size()<<" unique mesh references.\n";
    for(auto& t:samples)std::cout<<t.first<<" / "<<t.second<<" clear samples\n";
}
