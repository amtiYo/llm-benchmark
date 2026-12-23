// Small offline contact-occlusion baker and look-development ray caster.
// Usage through forge.save() or look.py. All distances are centimetres.
#include <cstdint>
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <fstream>
#include <vector>
#include <array>
#include <thread>
#include <atomic>
#include <string>
#include <numeric>
#include <iostream>
#include <iomanip>
using namespace std;
struct Vec {
    float x=0,y=0,z=0;
    float &operator[](int i){return (&x)[i];}
    float operator[](int i)const{return (&x)[i];}
    Vec operator+(Vec b)const{return {x+b.x,y+b.y,z+b.z};}
    Vec operator-(Vec b)const{return {x-b.x,y-b.y,z-b.z};}
    Vec operator*(Vec b)const{return {x*b.x,y*b.y,z*b.z};}
    Vec operator*(float s)const{return {x*s,y*s,z*s};}
    Vec operator/(float s)const{return *this*(1.f/s);}
    Vec &operator+=(Vec b){return *this=*this+b;}
    Vec cross(Vec b)const{return {y*b.z-b.y*z,z*b.x-b.z*x,x*b.y-b.x*y};}
    float dot(Vec b)const{return x*b.x+y*b.y+z*b.z;}
    float length()const{return sqrtf(dot(*this));}
    Vec unit()const{return *this/(length()+1.e-12f);}
};
constexpr Vec X{1,0,0},Y{0,1,0},Z{0,0,1},ONE{1,1,1};
constexpr float PI=3.14159265359f;
Vec mix(Vec a,Vec b,float t){return a+(b-a)*t;}
Vec lo(Vec a,Vec b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
Vec hi(Vec a,Vec b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
float sat(float v){return min(1.f,max(0.f,v));}
uint32_t hash32(uint32_t p){p^=p>>16;p*=0x7feb352du;p^=p>>15;p*=0x846ca68bu;p^=p>>16;return p;}
float rng(uint32_t i){return (hash32(i)>>8)*.000000059604644775390625f;}
struct Vertex {
  Vec p,n; float u,v; unsigned char rgba[4]; float rough,metal,glow,detail;
};
static_assert(sizeof(Vertex)==52);
struct Tri {
    Vec a,ab,ac;
    uint32_t i,j,k;
    Vec cntr;
    Vec low,high;
};
struct BV {
    Vec l=ONE*1.e9f,h=ONE*-1.e9f;
    int start=0,count=0,left=0,right=0;
    void add(Vec p){l=lo(l,p);h=hi(h,p);}
    bool hit(Vec o,Vec inv,float maxdist)const{
        Vec a=(l-o)*inv,b=(h-o)*inv;
        Vec v=lo(a,b),w=hi(a,b);
        // Distant coplanar cargo panels may project to one float interval.
        return max(max(v.x,v.y),max(0.f,v.z))<=min(min(w.x,w.y),min(w.z,maxdist));
    }
};
struct Hit{
    float t,u=0,v=0;
    int tri=-1;
};
struct Scene {
    vector<Vertex> vv;
    vector<uint32_t> ii;
    vector<Tri> tt;
    vector<BV> nodes;
    void load(const string& path,Vec shift={}){
        ifstream f(path,ios::binary);
        uint32_t sig,n,nt;
        f.read((char*)&sig,4);f.read((char*)&n,4);f.read((char*)&nt,4);
        if(!f||sig!=0x314d5742)throw runtime_error("Invalid BWM: "+path);
        uint32_t a=vv.size(),b=ii.size();
        vv.resize(a+n);ii.resize(b+nt);
        f.read((char*)&vv[a],sizeof(Vertex)*n);f.read((char*)&ii[b],sizeof(uint32_t)*nt);
        if(!f)throw runtime_error("Truncated BWM: "+path);
        for(unsigned i=a;i<a+n;++i)vv[i].p+=shift;
        for(unsigned i=b;i<b+nt;++i)ii[i]+=a;
    }
    void save(const string& path){
        ofstream f(path,ios::binary);
        uint32_t head[3]={0x314d5742,uint32_t(vv.size()),uint32_t(ii.size())};
        f.write((char*)head,12);f.write((char*)vv.data(),vv.size()*sizeof(Vertex));f.write((char*)ii.data(),ii.size()*4);
    }
    void prepare(){
        for(size_t t=0;t<ii.size();t+=3){
            uint32_t i=ii[t],j=ii[t+1],k=ii[t+2];
            Vec a=vv[i].p,b=vv[j].p,c=vv[k].p;
            tt.push_back({a,b-a,c-a,i,j,k,(a+b+c)/3,lo(a,lo(b,c)),hi(a,hi(b,c))});
        }
        build(0,(int)tt.size());
    }
    int build(int start,int count){
        int idx=(int)nodes.size();
        BV box,c;
        for(int i=start;i<start+count;++i){auto& t=tt[i];box.add(t.low);box.add(t.high);c.add(t.cntr);}
        box.l=box.l-ONE*.008f;box.h=box.h+ONE*.008f;
        nodes.push_back(box);
        if(count<=6){
            nodes[idx].start=start;nodes[idx].count=count;
            return idx;
        }
        Vec d=c.h-c.l;int ax=d.x>d.y?0:1;if(d.z>d[ax])ax=2;
        int split=count/2;
        nth_element(tt.begin()+start,tt.begin()+start+split,tt.begin()+start+count,[ax](const Tri&a,const Tri&b){return a.cntr[ax]<b.cntr[ax];});
        int l=build(start,split),r=build(start+split,count-split);
        nodes[idx].start=ax;nodes[idx].left=l;nodes[idx].right=r;
        return idx;
    }
    Hit cast(Vec o,Vec dir,float maxdist,bool any=false,bool backface=false)const{
        Vec inv={1.f/(dir.x+1e-19f),1.f/(dir.y+1e-19f),1.f/(dir.z+1e-19f)};
        Hit h{maxdist};
        int stack[80]={0};int size=1;
        while(size){
            const auto& node=nodes[stack[--size]];
            if(!node.hit(o,inv,h.t))continue;
            if(!node.count){
                bool pos=dir[node.start]>0;
                stack[size++]=pos?node.right:node.left;stack[size++]=pos?node.left:node.right;
                continue;
            }
            for(int i=node.start;i<node.start+node.count;++i){
                auto& t=tt[i];Vec p=dir.cross(t.ac);
                float det=t.ab.dot(p);
                if(fabsf(det)<1.e-10f||(backface&&det>0))continue;
                Vec d=o-t.a;float u=d.dot(p)/det;if(u<0||u>1)continue;
                Vec q=d.cross(t.ab);float v=dir.dot(q)/det;if(v<0||u+v>1)continue;
                float dst=t.ac.dot(q)/det;
                if(dst<.0009f||dst>=h.t)continue;
                h={dst,u,v,i};if(any)return h;
            }
        }
        return h;
    }
};
template<class F> void parallel_for(int n,F f){
    atomic<int> pos{0};
    auto worker=[&]{for(;;){int i=pos.fetch_add(8);if(i>=n)break;for(int j=i;j<min(i+8,n);++j)f(j);}};
    thread a(worker),b(worker);worker();a.join();b.join();
}
void bake(Scene &s,int count,float depth,float strength){
    // Offset samples a few mm toward their face centres to avoid self-intersection at bevels.
    vector<Vec> pull(s.vv.size());
    vector<float> wt(s.vv.size());
    for(const auto&t:s.tt){
        for(int i:{t.i,t.j,t.k}){
            Vec d=t.cntr-s.vv[i].p;
            float w=min(.35f,d.length()*.18f);
            pull[i]+=d.unit()*w;wt[i]+=1;
        }
    }
    parallel_for((int)s.vv.size(),[&](int i){
        Vertex &v=s.vv[i];
        if(v.glow>.8f)return;
        Vec w=v.n.unit(),u=w.cross(fabsf(w.z)<.88f?Z:X).unit(),q=w.cross(u);
        Vec p=v.p+w*.046f+pull[i]/max(1.f,wt[i]);
        float occlusion=0;
        float start=rng(i)*PI*2;
        for(int j=0;j<count;++j){
            float z=(j+.5f)/count,r=sqrtf(z),a=start+j*2.39996323f;
            Vec dir=w*sqrtf(1-z)+(u*cosf(a)+q*sinf(a))*r;
            auto hit=s.cast(p,dir,depth);
            if(hit.tri!=-1){
                float occ=1-hit.t/depth;
                occlusion+=occ*occ;
            }
        }
        float scale=1-strength*occlusion/count;
        for(int c=0;c<3;c++)v.rgba[c]=(unsigned char)roundf(v.rgba[c]*scale);
    });
}
struct Light{Vec p,c;float radius;};
struct Camera{
    Vec pos,target,sky,sun,dir,background;
    vector<Light> lights;
    int w,h,samples,dims;
    float fov,exposure;
    vector<unsigned char> texture,secondary;
    int secondWidth=0;
    Vec tex(float u,float v)const{
        const bool alt=u>1.5f && secondWidth>0;
        const auto& page=alt?secondary:texture;
        int side=alt?secondWidth:dims;
        if(alt)u-=2;
        int x=clamp(int(u*side),0,side-1),y=clamp(int(v*side),0,side-1);
        int i=(y*side+x)*3;
        return Vec{float(page[i]),float(page[i+1]),float(page[i+2])}/255.f;
    }
    float tonemap(float v){
        v*=exposure;
        float c=(v*(2.51f*v+.03f))/(v*(2.43f*v+.59f)+.14f);
        return powf(sat(c),.4545f);
    }
    Vec shade(const Scene&s,Vec eye,Vec ray) const{
        auto hit=s.cast(eye,ray,1000000,false,true);
        if(hit.tri<0)return background*(.87f+.4f*ray.z);
        const auto&t=s.tt[hit.tri];
        const Vertex&A=s.vv[t.i],&B=s.vv[t.j],&C=s.vv[t.k];
        float a=1-hit.u-hit.v,b=hit.u,c=hit.v;
        Vec n=(A.n*a+B.n*b+C.n*c).unit();
        Vec p=eye+ray*hit.t+n*.026f;
        Vec alb;
        for(int i=0;i<3;i++)alb[i]=(A.rgba[i]*a+B.rgba[i]*b+C.rgba[i]*c)/255.f;
        alb=alb*tex(A.u*a+B.u*b+C.u*c,A.v*a+B.v*b+C.v*c);
        for(int i=0;i<3;i++)alb[i]=powf(alb[i],2.2f);
        float rough=A.rough,metal=A.metal,emit=A.glow;
        float nv=sat(-n.dot(ray));
        Vec f0=mix(ONE*.04f,alb,metal);
        float fres=powf(1.f-nv,5);
        Vec indirect=sky*(.76f+.24f*n.z);
        Vec ref=ray+n*(2*nv);
        Vec rgb=alb*emit+indirect*alb*(1.f-metal);
        rgb+=sky*mix(f0,ONE,fres*.65f)*(1.f-.57f*rough)*(.66f+.48f*ref.z);
        auto eval=[&](Vec to,Vec brightness,float dst){
            float nl=n.dot(to);
            if(nl<=0||s.cast(p,to,dst,true).tri>=0)return;
            Vec h=(to-ray).unit();
            float nh=sat(n.dot(h)),vh=sat(to.dot(h));
            float alpha=max(.002f,rough*rough*rough*rough);
            float denom=nh*nh*(alpha-1)+1;
            float D=alpha/(denom*denom+.00001f);
            float k=(rough+1)*(rough+1)*.125f;
            float G=.25f/((nl*(1-k)+k)*(nv*(1-k)+k));
            Vec F=mix(f0,ONE,powf(1-vh,5));
            rgb+=brightness*(alb*(1-metal)+F*(D*G))*nl;
        };
        eval(dir,sun,99999.f);
        for(auto& light:lights){
            Vec d=light.p-p;float distance=d.length();
            if(distance>light.radius)continue;
            float atten=1-distance/light.radius;
            atten=atten*atten/(.3f+distance*distance*.0001f);
            eval(d.unit(),light.c*atten,distance-.25f);
        }
        return rgb;
    }
    void render(const Scene&s,const string& file){
        vector<unsigned char> data(w*h*3);
        Vec f=(target-pos).unit(),r=Z.cross(f).unit(),u=f.cross(r);
        float k=tanf(fov*PI/360.f)*2.f/w;
        parallel_for(h,[&](int j){
            for(int i=0;i<w;i++){
                Vec col{};
                for(int t=0;t<samples;t++){
                    int seed=(i+j*w)*samples*2+2*t;
                    float a=i+rng(seed)-w*.5f,b=h*.5f-j-rng(seed+1);
                    Vec ray=(f+r*(a*k)+u*(b*k)).unit();
                    col+=shade(s,pos,ray);
                }
                for(int n=0;n<3;n++)data[(j*w+i)*3+n]=int(tonemap(col[n]/samples)*255+.5f);
            }
        });
        ofstream f1(file,ios::binary);f1.write((char*)data.data(),data.size());
    }
};
istream& operator>>(istream& stream,Vec& v){return stream>>v.x>>v.y>>v.z;}
int main(int argc,char**argv){
    Scene scene;
    if(argc>1&&string(argv[1])=="ao"){
        scene.load(argv[2]);scene.prepare();bake(scene,atoi(argv[4]),atof(argv[5]),atof(argv[6]));scene.save(argv[3]);return 0;
    }
    Camera cam;
    int n=0;cin>>n;
    for(int i=0;i<n;++i){
        string file;Vec pos;int page=0;
        cin>>quoted(file)>>pos>>page;
        auto base=scene.vv.size();
        scene.load(file,pos);
        if(page!=0)for(size_t k=base;k<scene.vv.size();++k)scene.vv[k].u+=2;
    }
    scene.prepare();
    string path;cin>>quoted(path)>>cam.dims;
    cam.texture.resize(cam.dims*cam.dims*3);
    ifstream f(path,ios::binary);f.read((char*)cam.texture.data(),cam.texture.size());
    if(!f)throw runtime_error("Bad sheet");
    cin>>cam.w>>cam.h>>cam.samples>>cam.fov>>cam.exposure;
    cin>>cam.pos>>cam.target>>cam.sky>>cam.sun>>cam.dir>>cam.background;
    cam.dir=cam.dir.unit();
    cin>>n;
    for(int i=0;i<n;i++){Light l;cin>>l.p>>l.c>>l.radius;cam.lights.push_back(l);}
    if(cin>>quoted(path)>>cam.secondWidth && cam.secondWidth>0){
        cam.secondary.resize(cam.secondWidth*cam.secondWidth*3);
        ifstream alt(path,ios::binary);
        alt.read((char*)cam.secondary.data(),cam.secondary.size());
        if(!alt)throw runtime_error("Bad secondary sheet");
    }
    cam.render(scene,argv[2]);
    return 0;
}
