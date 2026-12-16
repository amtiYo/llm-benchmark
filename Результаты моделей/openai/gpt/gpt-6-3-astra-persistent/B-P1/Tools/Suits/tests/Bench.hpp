#pragma once

// Offline mesh loading, projected stills and near-plane tests.
#include "SuitPoses.h"
#include <cassert>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <string>
#include <vector>

using namespace SuitPoses;
using V = FVector;
using T = FTransform;
using std::string;
constexpr double Near=.02/.352;
constexpr int capacity[]={30,8,6,4,9};
constexpr double period[]={.088,.53,.81,.87,.385};
constexpr double duration[]={1.42,1.79,1.93,2.18,1.71};

struct Vertex
{
    float p[3], n[3], uv[2], rough, metal, glow, code;
    unsigned char rgb[4];
    V point() const { return {p[0],p[1],p[2]}; }
    V normal() const { return {n[0],n[1],n[2]}; }
};
static_assert(sizeof(Vertex)==52);

struct Face { int a,b,c; };
struct Mesh
{
    std::vector<Vertex> vertices;
    std::vector<Face> faces;
    V lower{1.e9}, upper{-1.e9};
    void read(const string& name)
    {
        std::ifstream input;
        if(const auto d=std::getenv("RIPTIDE_SUIT_MESHES")) input.open(string(d)+"/"+name+".rip",std::ios::binary);
        if(!input.is_open()) input.open("Content/Forge/"+name+".rip",std::ios::binary);
        if(!input) std::cerr<<"Missing "<<name<<"\n";
        char magic[4];
        int nv,nt;
        input.read(magic,4);
        input.read(reinterpret_cast<char*>(&nv),4);
        input.read(reinterpret_cast<char*>(&nt),4);
        assert(input.good() && string(magic,4)=="RIP1" && nv>0 && nt>0);
        vertices.resize(nv); faces.resize(nt);
        input.read(reinterpret_cast<char*>(vertices.data()),nv*sizeof(Vertex));
        input.read(reinterpret_cast<char*>(faces.data()),nt*sizeof(Face));
        assert(input.good());
        for(const auto& v:vertices)
        {
            V p=v.point();
            lower={std::min(p.X,lower.X),std::min(p.Y,lower.Y),std::min(p.Z,lower.Z)};
            upper={std::max(p.X,upper.X),std::max(p.Y,upper.Y),std::max(p.Z,upper.Z)};
        }
    }
};

struct Part { string name; const Mesh* mesh; T t; };
struct Rig
{
    std::vector<Part> parts;
    V outlet;
    Rig() = default;
    void append(const TCHAR* name,T t)
    {
        static std::map<string,Mesh> cache;
        const double det=t.x|V::CrossProduct(t.y,t.z);
        assert(det>1.e-10 && std::isfinite(t.p.Size()));
        auto& m=cache[name];
        if(m.vertices.empty()) m.read(name);
        parts.push_back({name,&m,t});
    }
    explicit Rig(const FView& view)
    {
        outlet=FirstPerson(view,[&](const TCHAR* name,T t){append(name,t);});
        assert(std::isfinite(outlet.Size()));
    }
    void json(std::ostream& out) const
    {
        out<<"[";
        for(const auto& [name,mesh,t]:parts)
        {
            out<<"{\"name\":\""<<name<<"\",\"matrix\":["<<std::setprecision(10)
               <<t.x.X<<','<<t.y.X<<','<<t.z.X<<','<<t.p.X<<','
               <<t.x.Y<<','<<t.y.Y<<','<<t.z.Y<<','<<t.p.Y<<','
               <<t.x.Z<<','<<t.y.Z<<','<<t.z.Z<<','<<t.p.Z<<",0,0,0,1]}";
            if(&t!=&parts.back().t)out<<",";
        }
        out<<"]";
    }
    const T& get(const string& key) const
    {
        for(const auto& part:parts) if(part.name==key) return part.t;
        std::cerr<<"Missing posed object "<<key<<'\n'; std::abort();
    }
};

struct Pixel { float depth=0.,r=.18,g=.24,b=.27; };
struct Projected { double x,y,d; V c; };
inline void proof(const Rig& pose,const FView& v,int width)
{
    const int height=std::lround(width/v.Aspect);
    const double focus=.5*width/std::tan(v.Fov*FMath::Radian*.5);
    std::vector<Pixel> buffer(width*height);
    for(const auto& [name,m,t]:pose.parts)
    {
        std::vector<Projected> screen;
        screen.reserve(m->vertices.size());
        for(const auto& vert:m->vertices)
        {
            const V p=t.TransformPosition(vert.point());
            const V n=t.TransformVector(vert.normal()).GetSafeNormal();
            const double d=1./std::max(p.X,Near*.5);
            const double sun=std::max(0.,-.59*n.X+.27*n.Y+.76*n.Z);
            const double dot=std::min(1.,std::max(0.,-.94*n.X+.18*n.Y+.28*n.Z));
            const double specular=std::pow(dot,28.-16.*vert.rough)*(.06+.16*vert.metal);
            const double e=.46+sun*.76+.14*n.Z+1.39*vert.glow;
            const auto rgb=[&](int i) {return vert.rgb[i]*vert.rgb[i]*e/65025.+specular;};
            screen.push_back({width*.5+focus*d*p.Y,height*.5-focus*d*p.Z,d,{rgb(0),rgb(1),rgb(2)}});
        }
        for(auto f:m->faces)
        {
            const auto a=screen[f.a],b=screen[f.b],c=screen[f.c];
            const double det=(b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x);
            if(det<1.e-6 || std::max({a.d,b.d,c.d})>1./Near) continue;
            const int x0=std::max(0,int(std::min({a.x,b.x,c.x}))),y0=std::max(0,int(std::min({a.y,b.y,c.y})));
            const int x1=std::min(width-1,int(std::max({a.x,b.x,c.x}))),y1=std::min(height-1,int(std::max({a.y,b.y,c.y})));
            for(int y=y0;y<=y1;++y)
            for(int x=x0;x<=x1;++x)
            {
                const double r=x+.5-a.x,s=y+.5-a.y;
                const double b1=(r*(c.y-a.y)-s*(c.x-a.x))/det;
                const double c1=(s*(b.x-a.x)-r*(b.y-a.y))/det;
                const double a1=1.-b1-c1;
                if(std::min({a1,b1,c1})<0.) continue;
                auto& tile=buffer[y*width+x];
                const double z=a1*a.d+b1*b.d+c1*c.d;
                if(z<=tile.depth)continue;
                const auto color=a.c*a1+b.c*b1+c.c*c1;
                tile={float(z),float(color.X),float(color.Y),float(color.Z)};
            }
        }
    }
    std::cout<<"P6\n"<<width<<" "<<height<<"\n255\n";
    for(auto p:buffer)
        for(auto t:{p.r,p.g,p.b})
            std::cout.put(static_cast<char>(std::min(255.,255.*std::sqrt(t))));
}

inline bool crosses(const Part& part, double halfWidth, double aspect)
{
    // Intersect triangles with the 2 cm near plane, then clip each segment
    // against all four edges of the viewport. This also covers a face with
    // every vertex completely out of frame that slices through the camera.
    const V lo=part.mesh->lower,hi=part.mesh->upper;
    const auto& t=part.t;
    const V center=t.TransformPosition((lo+hi)*.5);
    const auto absv=[](V a){return V(std::abs(a.X),std::abs(a.Y),std::abs(a.Z));};
    const V e=(hi-lo)*.5;
    const V half=absv(t.x)*e.X+absv(t.y)*e.Y+absv(t.z)*e.Z;
    if(std::abs(center.X-Near)>half.X || std::abs(center.Y)>half.Y+halfWidth ||
       std::abs(center.Z)>half.Z+halfWidth/aspect)return false;
    std::vector<V> points;
    points.reserve(part.mesh->vertices.size());
    for(const auto& p:part.mesh->vertices)points.push_back(t.TransformPosition(p.point()));
    for(auto triangle:part.mesh->faces)
    {
        V a=points[triangle.a],b=points[triangle.b],c=points[triangle.c];
        if((a.X<Near)==(b.X<Near))
        {
            if((a.X<Near)==(c.X<Near))continue;
            std::swap(a,c);
        }
        else if((a.X<Near)==(c.X<Near))std::swap(a,b);
        const V p=a+(b-a)*((Near-a.X)/(b.X-a.X));
        const V q=a+(c-a)*((Near-a.X)/(c.X-a.X));
        double left=0.,right=1.;
        const auto cut=[&](double x,double y,double bound)
        {
            if(std::abs(y-x)<1.e-12)return std::abs(x)<=bound;
            const double start=(-bound-x)/(y-x),end=(bound-x)/(y-x);
            left=std::max(left,std::min(start,end));
            right=std::min(right,std::max(start,end));
            return left<=right;
        };
        if(cut(p.Y,q.Y,halfWidth)&&cut(p.Z,q.Z,halfWidth/aspect))return true;
    }
    return false;
}

