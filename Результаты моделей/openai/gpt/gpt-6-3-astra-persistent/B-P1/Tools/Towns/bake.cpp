// Vertex occlusion and material variation baker for the coastal architecture kit.
// Build the whole prefab's BVH once. Section boundaries stay visually connected,
// while destruction can still remove a wall without rebuilding a runtime mesh.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

struct V {
    float x,y,z;
    float operator[](int a) const { return a==0 ? x : a==1 ? y : z; }
    V operator+(V v) const { return {x+v.x,y+v.y,z+v.z}; }
    V operator-(V v) const { return {x-v.x,y-v.y,z-v.z}; }
    V operator*(float s) const { return {x*s,y*s,z*s}; }
    V operator*(V v) const { return {x*v.x,y*v.y,z*v.z}; }
    V reciprocal() const {
        auto safe = [](float s) { return 1.f/(abs(s) < 1e-9f ? copysignf(1e-9f,s) : s); };
        return {safe(x),safe(y),safe(z)};
    }
    V smaller(V v) const { return {min(x,v.x),min(y,v.y),min(z,v.z)}; }
    V larger(V v) const { return {max(x,v.x),max(y,v.y),max(z,v.z)}; }
    float lo() const { return min(x,min(y,z)); }
    float hi() const { return max(x,max(y,z)); }
    V cross(V v) const { return {y*v.z-z*v.y, z*v.x-x*v.z, x*v.y-y*v.x}; }
    float dot(V v) const { return x*v.x+y*v.y+z*v.z; }
    V normalized() const { return *this * (1.f/sqrtf(max(1.e-16f,dot(*this)))); }
};
struct Vertex {
    V pos,n;
    float u,v,rough,metal,glow,texture;
    unsigned char rgba[4];
};
struct Header {
    char magic[4];
    uint32_t nv,nt;
};
static_assert(sizeof(Vertex)==52 && sizeof(Header)==12);
struct Part {
    string filename;
    vector<Vertex> verts;
};
struct Tri {
    V a,b,c;
    V center() const { return (a+b+c)*(1.f/3.f); }
    // b,c are edge vectors once the tree has been built.
    float hit(V p,V d,float top) const {
        V dir = d.cross(c);
        float det = dir.dot(b);
        if (abs(det)<1e-11f) return top;
        float idet = 1.f/det;
        V offset = p-a;
        float u = offset.dot(dir)*idet;
        if (u<0 || u>1) return top;
        V vdir = offset.cross(b);
        float v = d.dot(vdir)*idet;
        if (v<0 || u+v>1) return top;
        float distance = c.dot(vdir)*idet;
        return distance>.0015f && distance<top ? distance : top;
    }
};
struct Box {
    V lo{1e6f,1e6f,1e6f},hi{-1e6f,-1e6f,-1e6f};
    void include(V v) {
        lo = lo.smaller(v);
        hi = hi.larger(v);
    }
    float area() const {
        V s=hi-lo;
        return s.x*s.y+s.y*s.z+s.z*s.x;
    }
    bool touches(V p,V r,float far) const {
        V a = (lo-p)*r;
        V b = (hi-p)*r;
        return max(.0f,a.smaller(b).hi()) <= min(far,a.larger(b).lo());
    }
};
struct Node {
    Box bounds;
    int start = -1;
    int count = 0;
    int axis = 0;
    int l = -1,r = -1;
};
struct BVH {
    vector<Tri> faces;
    vector<Node> nodes;
    int build(int begin,int end) {
        Node node;
        int idx = (int)nodes.size();
        nodes.emplace_back();
        Box centers;
        for(int i=begin;i<end;++i) {
            const Tri& t = faces[i];
            node.bounds.include(t.a);
            node.bounds.include(t.b);
            node.bounds.include(t.c);
            centers.include(t.center());
        }
        V eps{.00005f,.00005f,.00005f};
        node.bounds.lo = node.bounds.lo-eps;
        node.bounds.hi = node.bounds.hi+eps;
        if (end-begin<=6 || (centers.hi-centers.lo).hi()<1e-4f) {
            node.start=begin;
            node.count=end-begin;
            for (int i=begin;i<end;++i) {
                faces[i].b=faces[i].b-faces[i].a;
                faces[i].c=faces[i].c-faces[i].a;
            }
        } else {
            // Binned surface area heuristic for structures with both large planes and bevels.
            float cost = 1e30f, cut = 0;
            int axis = 0;
            constexpr int N = 12;
            for(int ax=0; ax<3; ++ax) {
                float extent = (centers.hi-centers.lo)[ax];
                if (extent<1e-4) continue;
                float scale = N/extent;
                array<Box,N> bins{};
                array<int,N> counts{};
                for(int i=begin;i<end;++i) {
                    const Tri& t=faces[i];
                    int bucket=clamp(int((t.center()[ax]-centers.lo[ax])*scale),0,N-1);
                    bins[bucket].include(t.a);
                    bins[bucket].include(t.b);
                    bins[bucket].include(t.c);
                    counts[bucket]++;
                }
                array<float,N> back;
                Box bounds;
                int total=0;
                for(int i=N-1;i>=0;--i) {
                    if(counts[i]) {
                        bounds.include(bins[i].lo);
                        bounds.include(bins[i].hi);
                        total+=counts[i];
                    }
                    back[i]=total*bounds.area();
                }
                bounds=Box{};
                total=0;
                for(int i=0;i<N-1;++i) {
                    if(!counts[i]) continue;
                    bounds.include(bins[i].lo);
                    bounds.include(bins[i].hi);
                    total+=counts[i];
                    float price=total*bounds.area()+back[i+1];
                    if(price<cost) {
                        axis=ax;
                        cost=price;
                        cut=centers.lo[ax]+(i+1)/scale;
                    }
                }
            }
            int mid=partition(faces.begin()+begin,faces.begin()+end,
                [axis,cut](const Tri& t){ return t.center()[axis] < cut; })-faces.begin();
            if(mid<=begin||mid>=end) mid=(begin+end)/2;
            node.axis=axis;
            node.l=build(begin,mid);
            node.r=build(mid,end);
        }
        nodes[idx]=node;
        return idx;
    }
    float intersect(V p,V d,float top) const {
        V inverse=d.reciprocal();
        int stack[128] = {0}, size=1;
        while(size) {
            const Node& n=nodes[stack[--size]];
            if(!n.bounds.touches(p,inverse,top)) continue;
            if(n.count) {
                for(int i=n.start;i<n.start+n.count;++i)
                    top=faces[i].hit(p,d,top);
            } else {
                bool nearLeft=d[n.axis]>0;
                stack[size++]=nearLeft?n.r:n.l;
                stack[size++]=nearLeft?n.l:n.r;
            }
        }
        return top;
    }
};
static float fract(float a) { return a-floorf(a); }
static float hashPoint(V v) {
    v={fract(v.x*.1031f),fract(v.y*.1031f),fract(v.z*.1031f)};
    float d=v.dot(V{v.y,v.z,v.x}+V{33.33f,33.33f,33.33f});
    return fract((v.x+v.y+2*d)*(v.z+d));
}
static float grain(V v) {
    V a{floorf(v.x),floorf(v.y),floorf(v.z)}, t=v-a;
    t=t*t*(V{3,3,3}-t*2);
    float sum=0;
    for(int i=0;i<8;i++){
        V offs{float(i&1),float((i>>1)&1),float((i>>2)&1)};
        V w=(offs*t)+(V{1,1,1}-offs)*(V{1,1,1}-t);
        sum+=w.x*w.y*w.z*hashPoint(a+offs);
    }
    return sum-.5f;
}
int main(int argc,char**argv){
    if(argc<4) return 1;
    int samples = atoi(argv[1]);
    float ground = atof(argv[2]);
    vector<Part> jobs;
    BVH scene;
    for(int i=3;i<argc;++i) {
        Part part;
        part.filename=argv[i];
        ifstream input(part.filename,ios::binary);
        Header header{};
        input.read((char*)&header,sizeof(Header));
        if(!input || memcmp(header.magic,"RIP1",4)) return 2;
        part.verts.resize(header.nv);
        input.read((char*)part.verts.data(),header.nv*sizeof(Vertex));
        for(int f=0;f<header.nt;++f) {
            uint32_t triangle[3];
            input.read((char*)triangle,12);
            scene.faces.push_back({part.verts[triangle[0]].pos,part.verts[triangle[1]].pos,part.verts[triangle[2]].pos});
        }
        if(!input || !header.nv || !header.nt) return 3;
        jobs.push_back(std::move(part));
    }
    scene.build(0,(int)scene.faces.size());
    vector<V> hemi;
    for(int i=0;i<samples;++i) {
        float a=(i+.5f)*2.39996323f;
        float r=sqrtf((i+.5f)/samples);
        hemi.push_back({r*cosf(a),r*sinf(a),sqrtf(1-r*r)});
    }
    for(Part& part:jobs) {
        for(Vertex& v:part.verts) {
            if(v.glow>=1) continue;
            V up=v.n, side=up.cross(abs(up.z)<.83f?V{0,0,1}:V{0,1,0}).normalized(), other=up.cross(side);
            V start=v.pos+v.n*.006f;
            float ao=0, sum=0;
            for(V point:hemi) {
                V d=up*point.z+side*point.x+other*point.y;
                float far=6;
                if(d.z<-.01f && start.z>ground) far=min(far,(ground-start.z)/d.z);
                float t=scene.intersect(start,d,far);
                float weight=.9f+max(.0f,d.z)*.65f;
                float strength=.45f/(1+24*t)+.34f/(1+1.6f*t)+.21f*(1.f-t/6.f);
                ao+=weight*strength;
                sum+=weight;
            }
            ao=ao/max(1e-6f,sum);
            float occ=clamp(1.02f-ao*.93f,.39f,1.f);
            V p=v.pos;
            int texture=(int)v.texture;
            float v0=grain(p*.72f+V{11,8,7}),v1=grain(p*V{3.1f,3.8f,.78f}+V{15,4,0}),v2=grain(p*18);
            float amt=(texture==1 || texture==4 || texture==6 || texture==7)?1.f:texture==2?.8f:.28f;
            float shade=1.f+(v0*.14f+v1*.16f+v2*.085f)*amt;
            float stain=max(0.f,v1+v2*.38f+.03f)*amt;
            float feet=clamp(1-(p.z-ground)/.45f,0.f,1.f);
            if(texture==5) {
                shade=1;
                stain=0;
            }
            float imp=occ*shade*(1-feet*.16f);
            v.rgba[0]=(unsigned char)clamp(lroundf(v.rgba[0]*imp*(1-stain*.02f)),0L,255L);
            v.rgba[1]=(unsigned char)clamp(lroundf(v.rgba[1]*imp*(1-stain*.095f)),0L,255L);
            v.rgba[2]=(unsigned char)clamp(lroundf(v.rgba[2]*imp*(1-stain*.17f)),0L,255L);
            v.rough=clamp(v.rough+stain*.14f+v2*.06f,.06f,1.f);
        }
        fstream file(part.filename,ios::in|ios::out|ios::binary);
        file.seekp(sizeof(Header));
        file.write((char*)part.verts.data(),part.verts.size()*sizeof(Vertex));
        if(!file) return 4;
    }
    return 0;
}
