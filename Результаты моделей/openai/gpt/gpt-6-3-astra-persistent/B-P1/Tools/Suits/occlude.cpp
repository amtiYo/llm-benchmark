// Bake cosine-weighted, distance-limited vertex occlusion into our gear.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <vector>

using namespace std;
struct Vec {
    float x,y,z;
    float operator[](int a) const {return (&x)[a];}
    Vec operator+(Vec r) const {return {x+r.x,y+r.y,z+r.z};}
    Vec operator-(Vec r) const {return {x-r.x,y-r.y,z-r.z};}
    Vec operator*(float s) const {return {x*s,y*s,z*s};}
    Vec operator*(Vec r) const {return {x*r.x,y*r.y,z*r.z};}
};
float dot(Vec a, Vec b){return a.x*b.x+a.y*b.y+a.z*b.z;}
Vec cross(Vec a, Vec b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
Vec norm(Vec a){return a*(1/sqrtf(dot(a,a)));}
Vec vmin(Vec a,Vec b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
Vec vmax(Vec a,Vec b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
struct Vertex {
    Vec p,n;
    float s,t,rough,metal,glow,texture;
    uint8_t c[4];
};
struct Tri {
    Vec p,e,f,mid;
    Tri(Vec p, Vec q, Vec r):p(p),e(q-p),f(r-p),mid((p+q+r)*(1.f/3)){}
};
struct Box {
    Vec lo={1e7f,1e7f,1e7f}, hi={-1e7f,-1e7f,-1e7f};
    void add(Vec p){lo=vmin(lo,p);hi=vmax(hi,p);}
};
struct Node {
    Box box;
    int a,b,start,end;
};
struct Tree {
    vector<Tri> faces;
    vector<Node> nodes;
    int build(int s,int e){
        int id=(int)nodes.size();
        nodes.emplace_back();
        Node n{};
        Box bounds;
        for(int i=s;i<e;i++){
            const Tri& t=faces[i];
            n.box.add(t.p); n.box.add(t.p+t.e); n.box.add(t.p+t.f);
            bounds.add(t.mid);
        }
        n.start=s; n.end=e;
        if(e-s>7){
            Vec size=bounds.hi-bounds.lo;
            int k=(size.x>=size.y && size.x>=size.z)?0:((size.y>=size.z)?1:2);
            int m=(s+e)>>1;
            nth_element(faces.begin()+s,faces.begin()+m,faces.begin()+e,[k](const Tri& a,const Tri& b){return a.mid[k]<b.mid[k];});
            n.a=build(s,m); n.b=build(m,e);
        }
        nodes[id]=n;
        return id;
    }
    float trace(Vec o, Vec d, float dist) const {
        Vec inv={1/(d.x+1e-10f),1/(d.y+1e-10f),1/(d.z+1e-10f)};
        int todo[64]={0}, n=1;
        while(n){
            const Node& h=nodes[todo[--n]];
            Vec l=(h.box.lo-o)*inv, u=(h.box.hi-o)*inv;
            Vec t0=vmin(l,u),t1=vmax(l,u);
            if(max(max(t0.x,t0.y),max(t0.z,.000016f))>min(min(t1.x,t1.y),min(t1.z,dist))) continue;
            if(h.a){todo[n++]=h.a;todo[n++]=h.b;continue;}
            for(int j=h.start;j<h.end;++j){
                const Tri& t=faces[j];
                Vec p=cross(d,t.f);
                float det=dot(p,t.e);
                if(fabs(det)<1e-14f) continue;
                float r=1/det;
                Vec s=o-t.p;
                float v=dot(s,p)*r;
                if(v<0 || v>1) continue;
                Vec q=cross(s,t.e);
                float w=dot(d,q)*r;
                if(w<0 || v+w>1) continue;
                float x=dot(t.f,q)*r;
                if(x>.000018f && x<dist) dist=x;
            }
        }
        return dist;
    }
};

int main(int argc,char**argv){
    if(argc!=5) return 1;
    auto f=fopen(argv[1],"r+b"); if(!f) return 1;
    int samples=atoi(argv[2]);
    float reach=atof(argv[3]), weight=atof(argv[4]);
    uint32_t header[3];
    if(fread(header,sizeof(header),1,f)!=1 || header[0]!=0x31504952u) return 2;
    vector<Vertex> verts(header[1]);
    vector<array<uint32_t,3>> faces(header[2]);
    if(fread(verts.data(),sizeof(Vertex),verts.size(),f)!=verts.size()) return 3;
    if(fread(faces.data(),sizeof(faces[0]),faces.size(),f)!=faces.size()) return 4;
    Tree tree;
    for(auto& t:faces) tree.faces.emplace_back(verts[t[0]].p,verts[t[1]].p,verts[t[2]].p);
    tree.build(0,(int)faces.size());
    vector<Vec> rays;
    for(int s=0;s<samples;++s) {
        float a=s*2.39996323f,r=(s+.55f)/samples;
        rays.push_back({sqrtf(r)*cosf(a),sqrtf(r)*sinf(a),sqrtf(1-r)});
    }
    Vec prevP={1e5f,1e5f,1e5f},prevN={};
    float occ=0.f;
    float bias=max(.000042f,min(.00028f,reach*.0016f));
    for(auto& v:verts){
        if(v.glow>=1.f) continue;
        if(dot(v.p-prevP,v.p-prevP)>1.e-14f || dot(v.n-prevN,v.n-prevN)>1.e-8f){
            Vec n=v.n;
            Vec ax=(fabs(n.z)>.85f)?Vec{1,0,0}:Vec{0,0,1};
            Vec t=norm(cross(n,ax)),b=cross(n,t);
            Vec p=v.p+n*bias;
            float ao=0;
            for(Vec ray:rays){
                float d=tree.trace(p,t*ray.x+b*ray.y+n*ray.z,reach);
                float loss=1.f-d/reach;
                ao+=loss*loss;
            }
            occ=ao/samples;
            prevP=v.p;prevN=v.n;
        }
        float k=1.f-weight*occ;
        for(int i=0;i<3;i++) v.c[i]=(uint8_t)roundf(v.c[i]*k);
    }
    fseek(f,sizeof(header),SEEK_SET);
    bool ok=fwrite(verts.data(),sizeof(Vertex),verts.size(),f)==verts.size();
    fclose(f);
    return ok?0:5;
}
