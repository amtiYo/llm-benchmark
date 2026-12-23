// Ferry metadata tests run independently of the engine, taking one model directory argument.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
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
};
#include "../Airbase/Airbase.inl"
#ifdef TEMP_FERRY
#include ".cache/Ferry.inl"
#else
#include "Ferry.inl"
#endif
using namespace BWFerry;
constexpr double radians=3.14159265358979323846/180.;
std::set<std::string> errors;
std::map<std::string,int> visited;
std::map<std::string,BWAero::ESection> modules;
void fail(const std::string& tag,const FVector& p) {
    if(errors.insert(tag).second)
        std::cerr<<tag<<" at "<<p.X<<", "<<p.Y<<", "<<p.Z<<"\n";
}
void within(const std::string& tag,const FVector& p) {
    if(std::abs(p.X-Center.X)>HalfSize.X || std::abs(p.Y-Center.Y)>HalfSize.Y ||
       std::abs(p.Z-Center.Z)>HalfSize.Z)fail(tag+" outside bounds",p);
}
void sample(const std::string& tag,const FVector& p,double radius=35.,double height=186.,double step=23.,bool support=true) {
    ++visited[tag];
    within(tag,p);
    bool floor=false;
    for(const auto& part:Pieces)for(int j=0;j<part.NumBoxes;++j) {
        const auto& b=part.Box[j];
        const double a=b.Yaw*radians;
        const double dx=p.X-b.Center.X,dy=p.Y-b.Center.Y;
        const double x=dx*std::cos(a)+dy*std::sin(a),y=dy*std::cos(a)-dx*std::sin(a);
        const double u=std::max(0.,std::abs(x)-b.HalfSize.X);
        const double v=std::max(0.,std::abs(y)-b.HalfSize.Y);
        const double z=b.Center.Z+std::clamp(x,-b.HalfSize.X,b.HalfSize.X)*b.Rise;
        if(std::abs(z+b.HalfSize.Z-p.Z)<.25 && u*u+v*v<=.25)floor=true;
        if(u*u+v*v<radius*radius && z+b.HalfSize.Z>p.Z+step+.25 && z-b.HalfSize.Z<p.Z+height-.25)
            fail(tag+" blocked by "+part.Name,p);
    }
    if(!floor && support)fail(tag+" has no floor",p);
}
void route(const char* tag,std::vector<FVector> nodes, double radius=35.,double height=186.,bool support=true) {
    for(std::size_t i=1;i<nodes.size();++i) {
        const auto a=nodes[i-1],b=nodes[i];
        const int steps=1+int(std::max({std::abs(b.X-a.X),std::abs(b.Y-a.Y),std::abs(b.Z-a.Z)})/3.);
        for(int j=0;j<=steps;++j) {
            double f=double(j)/steps;
            sample(tag,FVector(a.X+(b.X-a.X)*f,a.Y+(b.Y-a.Y)*f,a.Z+(b.Z-a.Z)*f),radius,height,23.,support);
        }
    }
}
int main(int argc,char** argv) {
    int boxes=0,glass=0,dynamic=0,triangles=0,vertices=0;
    assert(argc==2 && PieceCount<111 && Span.X==2.*HalfSize.X && Span.Y==2.*HalfSize.Y && Span.Z==2.*HalfSize.Z);
    auto model=[&](const std::string& name){
        std::ifstream file(std::string(argv[1])+"/"+name+".bwm",std::ios::binary);
        uint32_t header[3]={};
        file.read(reinterpret_cast<char*>(header),12);
        assert(file && header[0]==0x314d5742 && header[1] && header[2] && header[2]%3==0);
        std::vector<float> data(13*header[1]);
        file.read(reinterpret_cast<char*>(data.data()),header[1]*52);
        assert(file);
        for(unsigned i=0;i<header[1];++i)within(name,{data[13*i],data[13*i+1],data[13*i+2]});
        triangles+=header[2]/3;
        vertices+=header[1];
    };
    for(const auto& part:Pieces) {
        assert(part.Name && part.NumBoxes>0 && part.NumBoxes<=4);
        assert(modules.emplace(part.Name,part.Section).second);
        assert((part.Section==BWAero::Pane)==(part.Material==BWAero::Glass));
        glass+=part.Section==BWAero::Pane;
        dynamic+=part.Section!=BWAero::Foundation;
        for(int j=0;j<part.NumBoxes;++j) {
            const auto& b=part.Box[j];
            assert(b.HalfSize.X>0 && b.HalfSize.Y>0 && b.HalfSize.Z>0);
            assert(std::abs(b.Rise)<.62 && std::abs(b.Yaw)<=180.);
            within(part.Name,b.Center);
            ++boxes;
        }
        model(part.Name);
    }
    assert(boxes<=310);
    std::cout<<PieceCount<<" parts, "<<dynamic<<" breakable including "<<glass<<" glass, "<<boxes<<" blockers\n";
    std::cout<<triangles<<" triangles, "<<vertices<<" vertices nearby\n";
    triangles=vertices=0;
    model(Low);
    std::cout<<triangles<<" triangles, "<<vertices<<" vertices at distance\n";
    for(const auto& glow:Lights) {
        within(glow.Part,glow.Center);
        assert(glow.Radius>0 && modules.at(glow.Part)==BWAero::Foundation);
    }
    std::set<std::string> linked;
    for(const auto& link:Links) {
        assert(modules.at(link.Parent)==BWAero::Wall && modules.at(link.Child)==BWAero::Pane);
        assert(linked.emplace(link.Child).second);
    }
    for(const auto& pipe:Exhaust)within("exhaust",pipe);
    for(const auto& p:Loot)sample("loot",p,76.,186.,0.);
    route("vehicle center",{{0,0,QuayZ},{RampEnd,0,CarZ},{7300,0,CarZ}},210.,412.);
    for(int s:{-1,1}) {
        const double y=413.*s;
        route("vehicle edges",{{0,y,QuayZ},{RampEnd,y,CarZ},{7300,y,CarZ}},24.,412.);
    }
    for(int j=0;j<720;++j) {
        const auto a=j*.5*radians;
        sample("turnaround",{5680+745.*std::cos(a),745.*std::sin(a),CarZ},3.,412.);
    }
    for(const auto& rail:Ladders) {
        assert(rail.Radius>35 && rail.Bottom.Z<0 && rail.Top.Z==PromenadeZ);
        route("swimmer",{rail.Bottom,rail.Top,rail.Exit},35.,186.,false);
        sample("swimmer exit",rail.Exit);
    }
    route("aft steps",{{1400,0,340},{1400,680,340},{1550,680,340},{2286,680,784},{2370,680,820},{2490,680,820},{2490,0,820}});
    route("fore steps",{{7570,0,340},{7570,-680,340},{7440,-680,340},{6704,-680,784},{6620,-680,820},{6480,-680,820},{6480,0,820}});
    route("sun aft",{{1850,0,820},{1850,-320,820},{2090,-320,820},{2586,-320,1124},{2670,-320,1160},{2800,-320,1160},{2800,0,1160}});
    route("sun fore",{{7630,0,820},{7630,330,820},{7450,330,820},{6954,330,1124},{6870,330,1160},{6760,330,1160},
            {6760,653,1160},{5300,653,1160},{5300,0,1160},{6000,0,1160}});
    route("sun deck",{{2800,0,1160},{6000,0,1160},{6150,0,1160}});
    const FVector bow[]={{7340,942,0},{7870,864,0},{8420,682,0},{8780,441,0},{8960,204,0},{9025,42,0}};
    for(unsigned i=1;i<std::size(bow);++i) {
        const auto a=bow[i-1],b=bow[i];
        for(double x=std::max(7760.,a.X);x<b.X;x+=7.) {
            double span=a.Y+(b.Y-a.Y)*(x-a.X)/(b.X-a.X)-34.;
            for(double y=-span;y<=span;y+=11.)sample("foredeck support",{x,y,820.},.0);
        }
    }
    for(int s:{-1,1}) {
        const double y=151.*s,w=681.*s;
        route("saloon",{{1230,0,820},{4100,0,820},{4250,y,820},{4780,y,820},{4920,0,820},{8700,0,820}});
        route("side decks",{{3100,w,820},{5970,w,820}});
        route("side doors",{{4530,w,820},{4530,y,820}});
        route("passage aft",{{2810,w,820},{3000,w,820},{3150,w,820}});
    }
    int total=0;
    for(auto& q:visited)total+=q.second;
    std::cout<<total<<" samples on "<<visited.size()<<" routes and placement sets\n";
    if(!errors.empty())return 1;
    std::cout<<"Ship bounds, hull, ramps, stairs, ladders, equipment and links verified.\n";
}
