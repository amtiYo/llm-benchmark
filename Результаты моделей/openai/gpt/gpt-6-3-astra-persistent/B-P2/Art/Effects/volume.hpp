#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <chrono>
#include <cstring>
#include <filesystem>
#include <limits>
#include <string>
#include <thread>
#include <vector>

// Coordinates for all the effects are in units of the sprite's nominal width.
// The camera looks towards the positive Y axis, with X to screen right and Z up.
using Vec = float __attribute__((ext_vector_type(4)));
constexpr float pi = 3.14159265358979323846f;
constexpr float tau = 2*pi;
inline Vec xyz(float x, float y, float z){return Vec{x,y,z,0.f};}
inline Vec xyz(Vec p){return Vec{p.x,p.y,p.z,0.f};}
inline Vec all(float s){return Vec{s,s,s,s};}
inline Vec splat(float s){return Vec{s,s,s,0.f};}
inline Vec setW(Vec a,float w){a.w=w;return a;}
inline float max3(Vec a){return std::max(a.x,std::max(a.y,a.z));}
inline float min3(Vec a){return std::min(a.x,std::min(a.y,a.z));}
inline float dot(Vec a, Vec b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline Vec cross(Vec a,Vec b){return a.yzxw*b.zxyw-a.zxyw*b.yzxw;}
inline float len2(Vec a){return dot(a,a);}
inline float len(Vec a){return std::sqrt(len2(a));}
inline Vec unit(Vec a){return a*(1.f/std::sqrt(dot(a,a)+1.e-14f));}
inline Vec vmin(Vec a,Vec b){return a<b?a:b;}
inline Vec vmax(Vec a,Vec b){return a>b?a:b;}
inline Vec vclamp(Vec a,Vec b,Vec c){return vmin(vmax(a,b),c);}
inline float clamp(float a,float l=0.f,float h=1.f){return std::min(std::max(a,l),h);}
template<typename T> inline T mix(T a,T b,float f){return a+(b-a)*f;}
inline Vec blend(Vec a,Vec b,Vec f){return a+(b-a)*f;}
template<typename T> inline T sq(T a){return a*a;}
inline float pulse(float k){return std::exp(-k*k);}
inline float sm(float a,float b,float x){
    x=clamp((x-a)/(b-a));return x*x*(3.f-2.f*x);
}
inline float softmax(float a,float b,float k){
    const float h=std::max(0.f,k-std::abs(a-b));return std::max(a,b)+.25f*h*h/k;
}
inline uint32_t hash32(uint32_t x){
    x ^= x >> 16; x *= 0x7feb352du; x ^= x >> 15; x *= 0x846ca68bu; x ^= x >> 16;return x;
}
inline float rand01(uint32_t s){return float(hash32(s)>>8)*(1.f/16777216.f);}
struct Random{
    uint32_t seed;
    explicit Random(uint32_t s):seed(s){}
    float operator()(){return rand01(seed++);}
    float operator()(float a,float b){return mix(a,b,operator()());}
    Vec sample(){
        return Vec{operator()(-1.f,1.f),operator()(-1.f,1.f),operator()(-1.f,1.f),operator()(-1.f,1.f)};
    }
};

inline double seconds(){
    using namespace std::chrono;
    return duration<double>(steady_clock::now().time_since_epoch()).count();
}
inline int workers=2;
template<typename Fn> inline void parallel(int lo,int hi,Fn f){
    if(workers==1||hi-lo<6){for(int i=lo;i<hi;++i)f(i);return;}
    std::atomic<int> next{lo};
    auto go=[&](){
        for(;;){
            const int i=next.fetch_add(1,std::memory_order_relaxed);
            if(i>=hi)return;
            f(i);
        }
    };
    std::thread second(go);
    if(workers==3){std::thread third(go);go();third.join();}
    else go();
    second.join();
}

// The interpolation stencil is shared by velocity, transported scalar and rest coordinates.
struct Tap{int index;float x,y,z;};
struct Grid{
    const int n,n2,h,size;
    const float dx;
    explicit Grid(int N,int H=0):n(N),n2(n*n),h(H?H:n),size(n2*h),dx(1.f/n){}
    inline int at(int x,int y,int z)const{return x+n*y+n2*z;}
    inline Vec world(int x,int y,int z)const{return xyz((x+.5f)*dx-.5f,(y+.5f)*dx-.5f,(z+.5f)*dx);}
    inline Vec index(Vec p)const{return p*float(n)+xyz(.5f*n-.5f,.5f*n-.5f,-.5f);}
    inline Tap tap(Vec q)const{
        q=vclamp(q,Vec{},xyz(n-1.0001f,n-1.0001f,h-1.0001f));
        const int x=(int)q.x,y=(int)q.y,z=(int)q.z;
        return Tap{at(x,y,z),q.x-x,q.y-y,q.z-z};
    }
    template<typename T> inline T sample(const T* data,Tap t)const{
        const T* a=data+t.index;
        const T* b=a+n2;
        return mix(
            mix(mix(a[0],a[1],t.x),mix(a[n],a[n+1],t.x),t.y),
            mix(mix(b[0],b[1],t.x),mix(b[n],b[n+1],t.x),t.y),t.z);
    }
    template<typename T> inline T sample(const std::vector<T>& data,Tap t)const{
        return sample(data.data(),t);
    }
    template<typename T> inline T sample(const std::vector<T>& data,Vec q)const{
        return sample(data.data(),tap(q));
    }
    inline Vec minmax(const std::vector<Vec>& field,Tap t)const{
        const Vec* a=field.data()+t.index;
        const Vec* b=a+n2;
        Vec x{a[0].w,a[1].w,a[n].w,a[n+1].w};
        Vec y{b[0].w,b[1].w,b[n].w,b[n+1].w};
        Vec lo=vmin(x,y),hi=vmax(x,y);
        return Vec{std::min(min3(lo),lo.w),std::max(max3(hi),hi.w),0.f,0.f};
    }
};

// A small tile of pre-integrated, isotropic turbulence. The lookup is continuous
// across every tile boundary. Arbitrary rotation is applied in the rest fields.
class Turbulence{
    static constexpr int Side=128;
    std::vector<Vec> field;
    template<int K> static inline Vec lattice(const Vec* data,Vec p){
        const int i=(int)p.x,j=(int)p.y,k=(int)p.z;
        const Vec t=p-xyz(i,j,k);
        const int x=i&(K-1),y=j&(K-1),z=k&(K-1);
        const int dx=((x+1)&(K-1))-x,dy=(((y+1)&(K-1))-y)*K,dz=(((z+1)&(K-1))-z)*K*K;
        const Vec* a=data+x+K*(y+K*z);
        const Vec* b=a+dz;
        const Vec s=K==Side?t:t*t*(3.f-2.f*t);
        return mix(mix(mix(a[0],a[dx],s.x),mix(a[dy],a[dy+dx],s.x),s.y),
                   mix(mix(b[0],b[dx],s.x),mix(b[dy],b[dy+dx],s.x),s.y),s.z);
    }
public:
    explicit Turbulence(uint32_t seed):field(Side*Side*Side){
        std::vector<Vec> corn(64*64*64);Random rng(seed);
        for(auto& q:corn)q=rng.sample();
        parallel(0,Side,[&](int z){
            for(int y=0;y<Side;++y)for(int x=0;x<Side;++x){
                Vec p=xyz(x,y,z)/float(Side);
                Vec low=lattice<4>(corn.data(),p*4.f+xyz(.27f,.392f,.612f));
                Vec mid=lattice<8>(corn.data(),p.zxyw*8.f+xyz(2.121f,1.92f,6.21f)).yzwx;
                Vec high=lattice<16>(corn.data(),p.yzxw*16.f+xyz(1.13f,3.167f,.32f)).zxyw;
                Vec fine=lattice<32>(corn.data(),p*32.f+xyz(.29f,.638f,.319f)).wyzx;
                Vec micro=lattice<64>(corn.data(),p.zxyw*64.f+xyz(3.21f,5.792f,.982f)).zwyx;
                Vec out=low+.587f*mid+.342f*high+.203f*fine+.119f*micro;
                out.w=.61f*low.w+.731f*mid.w+.59f*high.w+.463f*fine.w+.31f*micro.w;
                field[x+Side*(y+Side*z)]=out;
            }
        });
    }
    inline Vec at(Vec p)const{
        return lattice<Side>(field.data(),(p+32.f)*float(Side));
    }
    inline Vec spun(Vec p)const{
        return at(xyz(.36f*p.x-.48f*p.y+.8f*p.z,.8f*p.x+.60f*p.y,-.48f*p.x+.64f*p.y+.60f*p.z)+xyz(.521f,.773f,.147f));
    }
};

enum class Event{ Blast,Flame,Dust,Smoke,Signal };
inline bool column(Event e){return e==Event::Smoke||e==Event::Signal;}
struct Config{
    int n=80;
    int side=192;
    int count=64;
    int start=0,end=64,stride=1;
    int aa=1;
    int pre=0;
    int seed=28191;
    float fps=24.f;
    float tilt=.156f;
    float pivot=.835f;
    float quality=1.f;
    Event event=Event::Blast;
    std::string folder="work/test";
};
