// Verify clearance on straight and rotated 42 cm walking grids.
// Every direction starts on the adjoining flat landing, clear of the stair.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <iostream>
#include <string>
#include <vector>
#include <deque>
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
constexpr int width=31;
constexpr double radians=3.14159265358979323846/180.;
struct Band {
    double low,high;
    bool rise;
};
struct Lane {
    int used=0;
    bool seen=false;
    double x=0,y=0;
    std::array<Band,20> bands;
    void add(double a,double b,bool r) {
        assert(used<20);
        bands[used++]={a,b,r};
    }
    double height(double level) const {
        double base=-114.,roof=1.e7;
        for(int i=0;i<used;++i) {
            auto& b=bands[i];
            if(b.high<=level+(b.rise?55.:38.2))base=std::max(base,b.high);
            else roof=std::min(roof,b.low);
        }
        if(roof-base<173. || level-base>49.)return -1.;
        return base;
    }
};
struct Rect {
    BWAero::FBlock b;
    double ca,sa;
    void add(Lane& lane,double x,double y)const {
        double u=ca*(x-b.Center.X)+sa*(y-b.Center.Y);
        double v=ca*(y-b.Center.Y)-sa*(x-b.Center.X);
        double a=std::max(0.,std::abs(u)-b.HalfSize.X);
        double q=std::max(0.,std::abs(v)-b.HalfSize.Y);
        if(a*a+q*q>33*33)return;
        double z=b.Center.Z+b.Rise*std::clamp(u,-b.HalfSize.X,b.HalfSize.X);
        lane.add(z-b.HalfSize.Z,z+b.HalfSize.Z,b.Rise!=0.f);
    }
};
struct Step {
    double x0,x1,y,z0,z1;
    std::array<Lane,width*width> grid;
    std::vector<Rect> bounds;
    Step(double a,double b,double c,double d,double e):x0(a),x1(b),y(c),z0(d),z1(e) {
        for(const auto& part:Pieces)for(int j=0;j<part.NumBoxes;++j) {
            auto& box=part.Box[j];
            double ca=std::cos(box.Yaw*radians),sa=std::sin(box.Yaw*radians);
            double dx=std::abs(ca)*box.HalfSize.X+std::abs(sa)*box.HalfSize.Y;
            double dy=std::abs(sa)*box.HalfSize.X+std::abs(ca)*box.HalfSize.Y;
            if(std::abs(box.Center.Y-y)>dy+138.)continue;
            if(std::abs(box.Center.X-(x0+x1)*.5)>dx+std::abs(x0-x1)*.5+182.)continue;
            bounds.push_back({box,ca,sa});
        }
    }
    void sample(double yaw,double du,double dv) {
        double ca=std::cos(yaw*radians),sa=std::sin(yaw*radians);
        for(int i=0;i<width*width;++i) {
            double u=(i%width-width/2)*42.+du,v=(i/width-width/2)*42.+dv;
            Lane& l=grid[i];
            l.x=ca*u+sa*v;
            l.y=ca*v-sa*u;
            l.used=0;
            if(std::abs(l.x)>std::abs(x1-x0)*.5+149. || std::abs(l.y)>96.)continue;
            const double x=(x0+x1)*.5+(x1>x0?l.x:-l.x);
            for(auto& b:bounds)b.add(l,x,y+l.y);
        }
    }
    bool sweep(bool up) {
        std::deque<std::pair<int,double>> open;
        const double half=.5*std::abs(x0-x1),sign=up?1.:-1.;
        const double a=up?z0:z1,b=up?z1:z0;
        for(int i=0;i<width*width;++i) {
            Lane& l=grid[i];l.seen=false;
            if(l.used && std::abs(l.x+sign*(half+89.))<31. && std::abs(l.y)<57. && std::abs(l.height(a)-a)<1.) {
                open.push_back({i,a});l.seen=true;
            }
        }
        while(!open.empty()) {
            auto [i,z]=open.front();open.pop_front();
            const auto& here=grid[i];
            if(sign*here.x>=half+56. && std::abs(z-b)<.24)return true;
            for(int dy:{-1,0,1})for(int dx:{-1,0,1}) {
                int j=i+dy*width+dx;
                auto& next=grid[j];
                if(!next.used || next.seen)continue;
                double surface=next.height(z);
                if(surface<0.)continue;
                if(dx && dy && grid[i+dx].height(z)<0. && grid[i+width*dy].height(z)<0.)continue;
                next.seen=true;open.push_back({j,surface});
            }
        }
        return false;
    }
};
int main(){
    std::array<Step,4> flights={Step(1550,2370,680,340,820),Step(7440,6620,-680,340,820),
                                Step(2090,2670,-320,820,1160),Step(7450,6870,330,820,1160)};
    int errors=0;
    for(auto& q:flights) {
        int ok=0,bad=0;
        for(int angle=0;angle<90;angle+=3)for(int du=-20;du<=20;du+=4)for(int dv=-18;dv<=18;dv+=9) {
            q.sample(angle,du,dv);
            for(bool up:{true,false}) {
                if(q.sweep(up))++ok;
                else {
                    if(bad<8)std::cerr<<(up?"up":"down")<<" at yaw "<<angle<<" and offsets "<<du<<" "<<dv<<"\n";
                    ++bad;
                }
            }
        }
        errors+=bad;
        std::cout<<"stair at "<<q.x0<<", "<<q.y<<": "<<ok<<" clear routes, "<<bad<<" blocked\n";
    }
    return errors?1:0;
}
