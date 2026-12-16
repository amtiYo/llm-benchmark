// Bake the final tree LOD from the original mesh and leaf atlas.
// clang++ -O3 -std=c++17 Tools/Nature/Woodline.cpp -o Saved/Woodline && ./Saved/Woodline
// Run from the project directory after rebuilding any of the tree families.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

namespace {
constexpr int Pitch=128, Samples=4, Size=Pitch*Samples, Edge=Pitch*16;
constexpr float Tau=6.28318530718f;
using Byte=std::uint8_t;
float sat(float v){return std::clamp(v,0.f,1.f);}
struct V {
    float x=0,y=0,z=0;
    V operator+(V a) const {return {x+a.x,y+a.y,z+a.z};}
    V operator-(V a) const {return {x-a.x,y-a.y,z-a.z};}
    V operator*(float a) const {return {x*a,y*a,z*a};}
    V color(V a) const {return {x*a.x,y*a.y,z*a.z};}
    float dot(V a) const {return x*a.x+y*a.y+z*a.z;}
    V cross(V a) const {return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
    float length() const {return std::sqrt(dot(*this));}
    V unit() const {return (*this)*(1/std::max(.00001f,length()));}
};
struct RGBA { Byte b=0,g=0,r=0,a=0; };
Byte channel(float f){return Byte(255*sat(f)+.5f);}
float linear(Byte b){
    float f=b/255.f;
    return f<=.04045f?f/12.92f:std::pow((f+.055f)/1.055f,2.4f);
}
Byte gamma(float f){
    return channel(f<.0031308f?f*12.92f:1.055f*std::pow(sat(f),1.f/2.4f)-.055f);
}
V albedo(RGBA p){return {linear(p.r),linear(p.g),linear(p.b)};}
void require(bool ok,const std::string& msg){
    if(!ok){std::cerr<<"Woodline "<<msg<<"\n";std::exit(1);}
}
struct Texture {
    int w,h;
    std::vector<RGBA> pixels;
    Texture(int side): w(side),h(side),pixels(w*h){}
    Texture(const std::string& name){
        std::ifstream in("Tools/Surfaces/Generated/"+name+".bin",std::ios::binary);
        in.read((char*)&w,4);in.read((char*)&h,4);
        require(in.good()&&w>=1&&h>=1&&w<=8192&&h<=8192,name);
        pixels.resize(w*h);
        in.read((char*)pixels.data(),w*h*4);
        require(in.good(),name);
    }
    RGBA get(float u,float v) const {
        int x=int((u-std::floor(u))*w);
        int y=int((v-std::floor(v))*h);
        return pixels[std::min(w-1,x)+w*std::min(h-1,y)];
    }
    void save(const std::string& name){
        std::ofstream out("Tools/Surfaces/Generated/"+name+".bin",std::ios::binary);
        out.write((char*)&w,4);out.write((char*)&h,4);
        out.write((char*)pixels.data(),w*h*4);
        require(out.good(),name);
    }
};
struct Vertex {
    V p,n;
    float u,v,rough,metal,wind,key;
    Byte r,g,b,a;
};
struct Tri { std::uint32_t a,b,c; };
static_assert(sizeof(Vertex)==52&&sizeof(Tri)==12);
struct Sample {
    V base,normal;
    float cover=0;
    float depth=-10000;
};
struct Tree {
    std::vector<Vertex> vertices;
    std::vector<Tri> triangles;
    std::vector<V> tint;
    V center;
    float diameter=1;
    std::string name;
    Tree(const std::string& key):name(key){
        std::ifstream in("Content/Forge/"+key+".rip",std::ios::binary);
        std::uint32_t header[3];
        in.read((char*)header,12);
        require(in.good()&&header[0]==0x31504952u&&header[1]<500000&&header[2]<500000,key);
        vertices.resize(header[1]);triangles.resize(header[2]);
        in.read((char*)vertices.data(),52*vertices.size());
        in.read((char*)triangles.data(),12*triangles.size());
        require(in.good(),key);
        V lo{1000,1000,1000},hi{-1000,-1000,-1000};
        for(auto& q:vertices){
            lo={std::min(lo.x,q.p.x),std::min(lo.y,q.p.y),std::min(lo.z,q.p.z)};
            hi={std::max(hi.x,q.p.x),std::max(hi.y,q.p.y),std::max(hi.z,q.p.z)};
            tint.push_back({linear(q.r),linear(q.g),linear(q.b)});
        }
        center=(lo+hi)*.5f;
        for(auto& q:vertices)diameter=std::max(diameter,2.18f*(q.p-center).length());
    }
    void card(int id){
        const std::string base="Content/Forge/"+name;
        const bool fourth=!(name.find("palm")!=std::string::npos||name.find("crown")!=std::string::npos);
        const std::string path=base+(fourth?"_lod4.rip":"_lod3.rip");
        std::ofstream out(path,std::ios::binary);
        std::uint32_t header[]={0x31504952u,4,2};
        out.write((char*)header,12);
        // Vertex offsets are small so the last LOD never enlarges visibility
        // bounds. The plane opens toward the eye in the vertex shader.
        for(int i=0;i<4;i++){
            float u=float(i%2),v=float(i/2);
            Vertex a{center+V{u-.5f,v-.5f,0}*.12f,{0,0,1},u,v,diameter,float(id),0,0,255,255,255,255};
            out.write((char*)&a,sizeof(a));
        }
        Tri pair[]={{0,1,3},{0,3,2}};
        out.write((char*)pair,24);
        require(out.good(),path);
        std::printf("%-26s width %5.2f m, %6zu tris to 2, views %d to %d\n",name.c_str(),diameter,triangles.size(),id*21,id*21+20);
    }
};
struct Bake {
    Texture leaves{"T_Leaves"},bark{"T_Bark"},base{Edge},vectors{Edge};
    std::array<Sample,Pitch*Pitch> resolved;
    std::vector<Sample> film;
    Bake():film(Size*Size){}
    void render(const Tree& tree,int slot,float azimuth,float elevation){
        V to{std::cos(azimuth)*std::cos(elevation),std::sin(azimuth)*std::cos(elevation),std::sin(elevation)};
        V right{std::sin(azimuth),-std::cos(azimuth),0};
        V up=right.cross(to);
        std::fill(film.begin(),film.end(),Sample{});
        std::vector<V> px;
        for(auto& q:tree.vertices){
            V t=(q.p-tree.center)*(1.f/tree.diameter);
            px.push_back({(.5f+right.dot(t))*Size-.5f,(.5f-up.dot(t))*Size-.5f,t.dot(to)});
        }
        for(auto f:tree.triangles){
            V a=px[f.a],b=px[f.b],c=px[f.c];
            auto& p0=tree.vertices[f.a];auto& p1=tree.vertices[f.b];auto& p2=tree.vertices[f.c];
            V db=b-a,dc=c-a;
            float denom=db.x*dc.y-db.y*dc.x;
            if(std::abs(denom)<.00001f)continue;
            int x0=std::max(0,int(std::ceil(std::min({a.x,b.x,c.x}))));
            int y0=std::max(0,int(std::ceil(std::min({a.y,b.y,c.y}))));
            int x1=std::min(Size-1,int(std::max({a.x,b.x,c.x})));
            int y1=std::min(Size-1,int(std::max({a.y,b.y,c.y})));
            const int k=std::clamp(int(p0.key+.5f),0,7);
            const bool wood=p0.key<-.5f;
            for(int y=y0;y<=y1;++y)for(int x=x0;x<=x1;++x){
                float s=((x-a.x)*dc.y-(y-a.y)*dc.x)/denom;
                float t=((y-a.y)*db.x-(x-a.x)*db.y)/denom;
                float r=1-s-t;
                if(s<0||t<0||r<0)continue;
                float z=a.z+s*db.z+t*dc.z;
                Sample& dst=film[x+y*Size];
                if(z<=dst.depth)continue;
                float u=p0.u*r+p1.u*s+p2.u*t,v=p0.v*r+p1.v*s+p2.v*t;
                V mult;
                if(wood){
                    float grey=.24f+1.6f*bark.get(u,v).b/255.f;
                    mult={grey*.94f,grey*.94f,grey*.87f};
                }else{
                    auto leaf=leaves.get(((k%4)+sat(u))*.25f,((k/4)+sat(v))*.5f);
                    if(leaf.a<92)continue;
                    mult=albedo(leaf).color({.71f,.81f,.74f});
                }
                V col=tree.tint[f.a]*r+tree.tint[f.b]*s+tree.tint[f.c]*t;
                V n=(p0.n*r+p1.n*s+p2.n*t).unit();
                if(n.dot(to)<0)n=n*(-1.f);
                float rise=sat(1.f-y/float(Size));
                V foliage=V{(p0.p.x-tree.center.x)/tree.diameter,(p0.p.y-tree.center.y)/tree.diameter,.28f}.unit();
                if(!wood)n=(n*.73f+foliage*.39f).unit();
                float shade=.86f+.24f*rise+.16f*z;
                dst={col.color(mult)*((.79f+.23f*col.y)*shade),n,1.f,z};
            }
        }
        for(int y=0;y<Pitch;y++)for(int x=0;x<Pitch;x++){
            Sample out;
            for(int j=0;j<Samples;j++)for(int i=0;i<Samples;i++){
                const auto& cell=film[x*Samples+i+Size*(y*Samples+j)];
                out.normal=out.normal+cell.normal;
                out.base=out.base+cell.base;
                out.cover+=cell.cover;
            }
            if(out.cover>0){
                out.normal=out.normal.unit();
                out.base=out.base*(1.f/out.cover);
                out.cover=sat(out.cover*(1.145f/(Samples*Samples)));
                out.depth=1.f;
            }
            resolved[x+Pitch*y]=out;
        }
        // Pull the closest colour and normal across transparent edges for
        // downsampling. Keep the coverage independent from the padding.
        for(int it=0;it<10;++it){
            for(int y=0;y<Pitch;y++)for(int x=0;x<Pitch;x++){
                int k=x+Pitch*y;
                auto& cell=resolved[k];
                if(cell.depth>0)continue;
                int count=0;
                for(int d:{-1,1,-Pitch,Pitch}){
                    int q=k+d;
                    if(q<0||q>=Pitch*Pitch||(d==-1&&x==0)||(d==1&&x==Pitch-1))continue;
                    auto& other=resolved[q];
                    if(other.depth<0||other.depth>1.f+it)continue;
                    cell.base=cell.base+other.base;
                    cell.normal=cell.normal+other.normal;
                    ++count;
                }
                if(count){cell.normal=cell.normal.unit();cell.base=cell.base*(1.f/count);cell.depth=2.f+it;}
            }
        }
        for(int y=0;y<Pitch;y++)for(int x=0;x<Pitch;x++){
            auto& cell=resolved[x+Pitch*y];
            int i=(slot%16)*Pitch+x+((slot/16)*Pitch+y)*Edge;
            V c=cell.base;
            V n=cell.normal*.5f+V{.5f,.5f,.5f};
            base.pixels[i]={gamma(c.z),gamma(c.y),gamma(c.x),channel(cell.cover)};
            vectors.pixels[i]={channel(n.z),channel(n.y),channel(n.x),255};
        }
    }
    void run(){
        int index=0;
        for(const char* type:{"crown0","crown1","crown2","palm0","palm1","banyan0","banyan1",
                              "coastmangrove0","coastmangrove1","coastpandanus0","coastpandanus1"}){
            Tree tree(std::string("leaf_")+type);
            tree.card(index);
            int k=index*21;
            for(int ring=0;ring<4;++ring){
                float angle=(ring==0?1.f:ring==1?31.f:ring==2?61.f:90.f)*Tau/360.f;
                int count=ring<2?8:ring==2?4:1;
                for(int i=0;i<count;++i)render(tree,k++,i*Tau/count,angle);
            }
            ++index;
        }
        base.save("T_Woodline");
        vectors.save("T_WoodlineN");
    }
};
}
int main(){Bake bake;bake.run();return 0;}
