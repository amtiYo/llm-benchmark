// Offline hemisphere occlusion bake and camera framing tests. Build through previews.py.
#include <algorithm>
#include <array>
#include <vector>
#include <cmath>
#include <cstdint>
#include <thread>
#include <cstring>

struct V {
    float x,y,z;
    float& operator[](int i){return (&x)[i];}
    float operator[](int i)const{return (&x)[i];}
    V operator+(const V& b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(const V& b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(const V& b)const{return {x*b.x,y*b.y,z*b.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    V operator/(float s)const{return *this*(1.f/s);}
};
inline V vmin(const V&a,const V&b){return{std::min(a.x,b.x),std::min(a.y,b.y),std::min(a.z,b.z)};}
inline V vmax(const V&a,const V&b){return{std::max(a.x,b.x),std::max(a.y,b.y),std::max(a.z,b.z)};}
constexpr V white{1,1,1},black{0,0,0};
inline float dot(const V&a,const V&b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(const V&a,const V&b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline V unit(V a){return a/std::sqrt(std::max(1e-14f,dot(a,a)));}
inline float sat(float x){return std::clamp(x,0.f,1.f);}
inline V mix(const V&a,const V&b,float k){return a+(b-a)*k;}
struct Vertex {
    V p,n;
    float u,v;
    uint8_t rgba[4];
    float rough,metal,glow,detail;
    V linear()const{return {float(rgba[0]),float(rgba[1]),float(rgba[2])};}
};
static_assert(sizeof(Vertex)==52);
struct Tri{
    V a,b,c,mid;
    uint32_t i,j,k;
};
struct Ray {
    V o,d,inv;
    Ray(V p,V v):o(p),d(v),inv{1.f/(v.x+1e-25f),1.f/(v.y+1e-25f),1.f/(v.z+1e-25f)}{}
};
struct Hit{
    float t,u,v;
    int index;
};
struct Node{
    V lo,hi;
    int start,end,left,right,axis;
    bool intersects(const Ray& r,float limit)const{
        const V p=(lo-r.o)*r.inv,q=(hi-r.o)*r.inv;
        const V a=vmin(p,q),b=vmax(p,q);
        const float h=std::min(std::min(b.x,b.y),std::min(b.z,limit));
        const float l=std::max(std::max(a.x,a.y),std::max(a.z,0.f));
        return h>=l;
    }
};
class Scene{
    std::vector<Tri> ts;
    std::vector<Node> tree;
public:
    const Vertex* verts;
    Scene(const Vertex* v,int n,const uint32_t* i,int count):verts(v){
        ts.reserve(count);
        for(int j=0;j<count;j++){
            uint32_t a=i[j*3],b=i[j*3+1],c=i[j*3+2];
            V A=v[a].p,B=v[b].p,C=v[c].p;
            ts.push_back({A,B-A,C-A,(A+B+C)*(1.f/3),a,b,c});
        }
        tree.reserve(count);
        build(0,count);
    }
    int build(int s,int e){
        V lo=white*1e8f,hi=white*(-1e8f),clo=lo,chi=hi;
        for(int j=s;j<e;j++){
            const Tri& t=ts[j];
            V a=t.a,b=a+t.b,c=a+t.c;
            lo=vmin(lo,vmin(a,vmin(b,c)));
            hi=vmax(hi,vmax(a,vmax(b,c)));
            clo=vmin(clo,t.mid);chi=vmax(chi,t.mid);
        }
        int id=int(tree.size());
        tree.push_back({lo-white*.0001f,hi+white*.0001f,s,e,-1,-1,0});
        if(e-s<=5)return id;
        V span=chi-clo;
        int k=(span.x>span.y)?0:1;
        if(span.z>span[k])k=2;
        float split=(chi[k]+clo[k])*.5f;
        auto it=std::partition(ts.begin()+s,ts.begin()+e,[k,split](const Tri&t){return t.mid[k]<split;});
        int mid=int(it-ts.begin());
        if(mid<=s||mid>=e)mid=(s+e)/2;
        int left=build(s,mid),right=build(mid,e);
        tree[id].left=left;tree[id].right=right;tree[id].axis=k;
        return id;
    }
    Hit trace(const Ray& r,float limit=10000.f)const{
        Hit h{limit,0,0,-1};
        int stack[80]={0};int size=1;
        while(size){
            const Node& n=tree[stack[--size]];
            if(!n.intersects(r,h.t))continue;
            if(n.left>=0){
                bool forward=r.d[n.axis]>=0;
                stack[size++]=forward?n.right:n.left;
                stack[size++]=forward?n.left:n.right;
            }else{
                for(int j=n.start;j<n.end;j++){
                    const Tri& t=ts[j];
                    const V p=cross(r.d,t.c);
                    const float det=dot(t.b,p);
                    if(std::abs(det)<1e-10f)continue;
                    float inv=1.f/det;
                    V a=r.o-t.a;
                    float u=dot(a,p)*inv;
                    if(u<0.f||u>1.f)continue;
                    V q=cross(a,t.b);
                    float v=dot(r.d,q)*inv;
                    if(v<0.f||u+v>1.f)continue;
                    float depth=dot(t.c,q)*inv;
                    if(depth>.0003f&&depth<h.t)h={depth,u,v,j};
                }
            }
        }
        return h;
    }
    const Tri& face(int j)const{return ts[j];}
};
template<class F> void parallel(int n,int threads,const F& f){
    std::vector<std::thread> v;
    for(int t=0;t<threads;t++)v.emplace_back([=,&f](){for(int j=t;j<n;j+=threads)f(j);});
    for(auto& t:v)t.join();
}
extern "C" void bake(const Vertex* vs,int nv,const uint32_t* is,int count,int samples,float radius,float* output,int threads){
    const Scene scene(vs,nv,is,count);
    std::vector<V> dirs(samples);
    for(int i=0;i<samples;i++){
        float p=(i+.5f)/samples,a=i*2.39996323f,r=std::sqrt(p);
        dirs[i]={r*std::cos(a),r*std::sin(a),std::sqrt(1.f-p)};
    }
    parallel(nv,threads,[&](int i){
        V n=vs[i].n,origin=vs[i].p+n*.017f;
        V y=unit(cross(n,std::abs(n.z)<.95f?V{0,0,1}:V{0,1,0})),z=cross(n,y);
        float occluded=0;
        for(auto& w:dirs){
            V d=y*w.x+z*w.y+n*w.z;
            Hit h=scene.trace(Ray(origin,d),radius);
            if(h.index>=0){
                float k=1.f-h.t/radius;
                occluded+=k*(.37f+.63f*k);
            }
        }
        output[i]=occluded/samples;
    });
}
struct Frame{
    V origin,fwd,right,up,sun;
    float fov,exposure;
    int width,height,aa;
};
inline float curve(float x){
    x=std::max(0.f,x);
    float v=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);
    return std::pow(sat(v),1.f/2.2f);
}
inline float pow5(float v){float p=v*v;return p*p*v;}
inline V skyColor(V d){
    float m=sat(d.z*2.3f+.56f);
    V sky=mix({1.17f,1.31f,1.45f},{.32f,.58f,.78f},m);
    V soil=mix({.17f,.155f,.11f},{.37f,.37f,.255f},sat(1.f+2.f*d.z));
    return mix(soil,sky,sat(d.z*13.f+.6f));
}
extern "C" void render(const Vertex*vs,int nv,const uint32_t*is,int count,const uint8_t* tex,const Frame* f,uint8_t* output,int threads){
    const Scene scene(vs,nv,is,count);
    const int w=f->width,h=f->height,aa=f->aa;
    const V l=unit(f->sun),sunlight={2.84f,2.52f,2.11f};
    const float fo=std::tan(f->fov*float(M_PI/360))*2.f/w;
    auto read=[&](int x,int y){
        const auto* t=tex+(std::clamp(y,0,4095)*4096+std::clamp(x,0,4095))*3;
        return V{float(t[0]),float(t[1]),float(t[2])};
    };
    auto sample=[&](float x,float y){
        x=x*4096-.5f;y=y*4096-.5f;
        int a=int(x),b=int(y);
        return mix(mix(read(a,b),read(a+1,b),x-a),mix(read(a,b+1),read(a+1,b+1),x-a),y-b);
    };
    parallel(h,threads,[&](int y){
        for(int x=0;x<w;x++){
            V total{};int hits=0;
            for(int sy=0;sy<aa;sy++)for(int sx=0;sx<aa;sx++){
                V d=unit(f->fwd+f->right*((x+(sx+.5f)/aa-.5f*w)*fo)+f->up*((.5f*h-y-(sy+.5f)/aa)*fo));
                Ray r(f->origin,d);
                Hit hit=scene.trace(r);
                if(hit.index<0){total=total+skyColor(d)*.7f;continue;}
                hits++;
                const Tri& t=scene.face(hit.index);
                const Vertex& a=vs[t.i];const Vertex& b=vs[t.j];const Vertex& c=vs[t.k];
                const float v0=1.f-hit.u-hit.v,v1=hit.u,v2=hit.v;
                V p=r.o+r.d*hit.t,n=unit(a.n*v0+b.n*v1+c.n*v2);
                if(dot(n,d)>0)n=n*(-1.f);
                V base=a.linear()*v0+b.linear()*v1+c.linear()*v2;
                float u=a.u*v0+b.u*v1+c.u*v2,v=a.v*v0+b.v*v1+c.v*v2;
                V srgb=base*sample(u,v)*(1.f/65025);
                V linear{std::pow(srgb.x,2.2f),std::pow(srgb.y,2.2f),std::pow(srgb.z,2.2f)};
                float rough=a.rough,metal=a.metal;
                V view=d*(-1.f),refl=d-n*(2.f*dot(n,d));
                float NoV=std::max(.0001f,dot(n,view)),NoL=sat(dot(n,l));
                V amb=mix({.24f,.218f,.188f},{.68f,.78f,.96f},.5f+.5f*n.z);
                V F0=mix(white*.04f,linear,metal);
                V diffuse=linear*(1.f-metal);
                float edge=pow5(1.f-NoV);
                V env=skyColor(refl);
                V indirect=diffuse*amb+env*mix(F0,white*std::max(.04f,1.f-rough),edge)*(.58f-.38f*rough);
                V direct{};
                if(NoL>.0001f&&scene.trace(Ray(p+n*.012f,l)).index<0){
                    V hv=unit(view+l);
                    float NoH=sat(dot(n,hv)),VoH=sat(dot(view,hv));
                    float rr=std::max(.12f,rough);
                    float a2=rr*rr*rr*rr;
                    float q=NoH*NoH*(a2-1)+1;
                    float den=a2/(q*q);
                    float k=(rr+1)*(rr+1)*.125f;
                    float vis=.25f/((NoV*(1-k)+k)*(NoL*(1-k)+k));
                    V spec=mix(F0,white,pow5(1-VoH))*(den*vis);
                    direct=(diffuse+spec)*sunlight*NoL;
                }
                V light=(indirect+direct)+linear*a.glow;
                total=total+light;
            }
            total=total*(f->exposure/(aa*aa));
            auto* out=output+(x+y*w)*4;
            for(int c=0;c<3;c++)out[c]=uint8_t(curve(total[c])*255+.5f);
            out[3]=uint8_t(255.f*hits/(aa*aa)+.5f);
        }
    });
}
