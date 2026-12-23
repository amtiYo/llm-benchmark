// Small, deterministic offline vertex occlusion baker. Geometric detail and
// panel seams stay legible in the unshadowed interior and at distance.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

struct V {
    float x=0,y=0,z=0;
    float operator[](int a) const {return a==0?x:a==1?y:z;}
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float f)const{return {x*f,y*f,z*f};}
    float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    V unit() const { return *this*(1.f/std::sqrt(std::max(dot(*this),1.e-19f))); }
};
V min3(V a,V b){return {std::min(a.x,b.x),std::min(a.y,b.y),std::min(a.z,b.z)};}
V max3(V a,V b){return {std::max(a.x,b.x),std::max(a.y,b.y),std::max(a.z,b.z)};}
struct Vert{V p,n;float tex[2];uint8_t color[4];float prop[4];};
static_assert(sizeof(Vert)==52);

struct Ray{
    V p,d,inv;
    float closest;
    Ray(V p_,V d_,float r):p(p_),d(d_),inv{1.f/(d.x+1.e-24f),1.f/(d.y+1.e-24f),1.f/(d.z+1.e-24f)},closest(r){}
};
struct Box{
    V lo{1.e30f,1.e30f,1.e30f},hi{-1.e30f,-1.e30f,-1.e30f};
    void add(V p){lo=min3(lo,p);hi=max3(hi,p);}
    int axis()const{V d=hi-lo;return d.x>d.y?(d.x>d.z?0:2):(d.y>d.z?1:2);}
    bool touches(const Ray& r) const {
        float near=.0007f,far=r.closest;
        for(int i=0;i<3;++i){
            float a=(lo[i]-r.p[i])*r.inv[i],b=(hi[i]-r.p[i])*r.inv[i];
            near=std::max(near,std::min(a,b));far=std::min(far,std::max(a,b));
        }
        return far>=near;
    }
};
struct Tri{
    V p,u,v,center;
    Tri(V a,V b,V c):p(a),u(b-a),v(c-a),center((a+b+c)*(1.f/3)){}
    void intersect(Ray& r)const{
        V h=r.d.cross(v);
        float det=u.dot(h);
        if(std::abs(det)<1.e-9f)return;
        float id=1.f/det;
        V a=r.p-p;
        float s=a.dot(h)*id;
        if(s<0||s>1)return;
        V q=a.cross(u);
        float t=r.d.dot(q)*id;
        if(t<0||s+t>1)return;
        float d=v.dot(q)*id;
        if(d>0.0007f&&d<r.closest)r.closest=d;
    }
};
struct Tree{
    Box box;
    int offset=0,len=0,left=-1,right=-1,split=0;
};
struct BVH{
    std::vector<Tri> faces;
    std::vector<Tree> nodes;
    int build(int begin,int end){
        int id=(int)nodes.size();
        nodes.emplace_back();
        Tree n;
        Box centers;
        for(int i=begin;i<end;++i){
            auto& tri=faces[i];
            n.box.add(tri.p);n.box.add(tri.p+tri.u);n.box.add(tri.p+tri.v);
            centers.add(tri.center);
        }
        if(end-begin<=6){n.offset=begin;n.len=end-begin;}
        else{
            int a=centers.axis(),m=(begin+end)/2;
            std::nth_element(faces.begin()+begin,faces.begin()+m,faces.begin()+end,[a](const Tri& A,const Tri& B){
                return A.center[a]<B.center[a];
            });
            n.left=build(begin,m);n.right=build(m,end);n.split=a;
        }
        nodes[id]=n;
        return id;
    }
    void trace(Ray& r,int idx=0)const{
        const Tree& n=nodes[idx];
        if(!n.box.touches(r))return;
        if(n.len){for(int i=n.offset;i<n.offset+n.len;++i)faces[i].intersect(r);}
        else{
            bool pos=r.d[n.split]>0;
            trace(r,pos?n.left:n.right);trace(r,pos?n.right:n.left);
        }
    }
};
int main(int argc,char** argv){
    if(argc<3){fprintf(stderr,"Usage: bake raw.bwm finished.bwm [radius] [amount] [samples]\n");return 2;}
    float radius=argc>3?std::atof(argv[3]):7.5f;
    float amount=argc>4?std::atof(argv[4]):.53f;
    int count=argc>5?std::atoi(argv[5]):96;
    FILE* fp=fopen(argv[1],"rb");if(!fp)return 1;
    unsigned h[3];if(fread(h,4,3,fp)!=3||std::memcmp(h,"BWM1",4)||h[2]%3)return 1;
    std::vector<Vert> vertices(h[1]);
    std::vector<uint32_t> indices(h[2]);
    if(fread(vertices.data(),sizeof(Vert),h[1],fp)!=h[1])return 1;
    if(fread(indices.data(),4,h[2],fp)!=h[2])return 1;
    fclose(fp);
    BVH accel;
    for(unsigned i=0;i<h[2];i+=3){
        accel.faces.emplace_back(vertices.at(indices[i]).p,vertices.at(indices[i+1]).p,vertices.at(indices[i+2]).p);
    }
    accel.build(0,(int)accel.faces.size());
    std::vector<V> disk;
    for(int i=0;i<count;++i){
        float az=2.39996323f*i,r=std::sqrt((i+.5f)/count);
        disk.push_back({std::cos(az)*r,std::sin(az)*r,std::sqrt(1-r*r)});
    }
    float minShade=1,maxShade=0,avg=0;
    for(auto& q:vertices){
        V k=q.n.unit();
        V i=k.cross(std::abs(k.z)<.88f?V{0,0,1}:V{0,1,0}).unit();
        V j=k.cross(i);
        float blocked=0;
        V pos=q.p+k*std::min(.032f,radius*.0032f);
        for(V d:disk){
            Ray r(pos,i*d.x+j*d.y+k*d.z,radius);
            accel.trace(r);
            float near=1-r.closest/radius;
            blocked+=near*near;
        }
        float shade=std::clamp(1-amount*(blocked/count),0.f,1.f);
        for(int a=0;a<3;++a)q.color[a]=static_cast<uint8_t>(q.color[a]*shade+.5f);
        avg+=shade;
        minShade=std::min(minShade,shade);maxShade=std::max(maxShade,shade);
    }
    FILE* dst=fopen(argv[2],"wb");if(!dst)return 1;
    fwrite(h,4,3,dst);
    fwrite(vertices.data(),sizeof(Vert),h[1],dst);fwrite(indices.data(),4,h[2],dst);fclose(dst);
    std::printf("AO %s [%.3f,%.3f] mean %.3f\n",argv[1],minShade,maxShade,avg/vertices.size());
    return 0;
}
