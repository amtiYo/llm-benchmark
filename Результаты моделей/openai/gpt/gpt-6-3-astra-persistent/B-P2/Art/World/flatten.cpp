// Orthographic baker for the distant tree atlas. No external geometry or renderer.
#include <cstdint>
#include <vector>
#include <cmath>
#include <algorithm>
#include <cstdio>

struct Vertex {
    float x,y,z,nx,ny,nz,u,v;
    uint8_t c[4];
    float layer,strength,weight,tint;
};
struct RGBA { uint8_t r,g,b,a; };
struct XY {float x,y,z;};
static constexpr int N=1536;
int main(int argc,char** argv){
    if(argc!=9)return 1;
    auto read=[](const char* path,void* dst,size_t count){
        auto* f=fopen(path,"rb");if(!f || fread(dst,1,count,f)!=count) std::exit(2);
        fclose(f);
    };
    std::vector<RGBA> branches(4096*2048),bark(1024*1024);
    read(argv[1],branches.data(),branches.size()*4);read(argv[2],bark.data(),bark.size()*4);
    FILE* f=fopen(argv[3],"rb");int hdr[3];fread(hdr,4,3,f);
    std::vector<Vertex> vert(hdr[1]);std::vector<int> idx(hdr[2]);
    fread(vert.data(),sizeof(Vertex),vert.size(),f);fread(idx.data(),4,idx.size(),f);fclose(f);
    int view=atoi(argv[4]);
    float radius=atof(argv[5]),bottom=atof(argv[6]),height=atof(argv[7]);
    std::vector<RGBA> dest(N*N);
    std::vector<float> depth(N*N,-10000.f);
    auto project=[&](const Vertex& v){
        float x=view==0?v.y:view==1?-v.x:v.x;
        float y=view==2?v.y:v.z;
        float z=view==0?v.x:view==1?v.y:v.z;
        return XY{(x/(radius*2)+.5f)*N,(1.f-(y-bottom)/height)*N,z};
    };
    for(int k=0;k<int(idx.size());k+=3){
        const Vertex& a=vert[idx[k]];const Vertex& b=vert[idx[k+1]];const Vertex& c=vert[idx[k+2]];
        XY p=project(a),q=project(b),r=project(c);
        float ax=q.x-p.x,bx=r.x-p.x,ay=q.y-p.y,by=r.y-p.y;
        float det=ax*by-ay*bx;if(fabsf(det)<.01f)continue;
        int x0=std::max(0,int(std::min({p.x,q.x,r.x})));
        int x1=std::min(N-1,int(std::max({p.x,q.x,r.x})));
        int y0=std::max(0,int(std::min({p.y,q.y,r.y})));
        int y1=std::min(N-1,int(std::max({p.y,q.y,r.y})));
        for(int y=y0;y<=y1;++y)for(int x=x0;x<=x1;++x){
            float s=(by*(x+.5f-p.x)-bx*(y+.5f-p.y))/det;
            float t=(ax*(y+.5f-p.y)-ay*(x+.5f-p.x))/det;
            float f=1.f-s-t;
            if(f<0||s<0||t<0)continue;
            int pixel=x+y*N;float z=f*p.z+s*q.z+t*r.z;
            if(z<depth[pixel])continue;
            float u=f*a.u+s*b.u+t*c.u;u-=floorf(u);
            float v=f*a.v+s*b.v+t*c.v;v-=floorf(v);
            RGBA color=(a.layer>.5f)?branches[int(u*4096)+int(v*2048)*4096]:bark[int(u*1024)+int(v*1024)*1024];
            if(color.a<76)continue;
            auto shade=[&](int i,uint8_t l){
                float facing=.79f+.15f*(f*a.nz+s*b.nz+t*c.nz)+.1f*std::clamp(z/std::min(radius,height),-.7f,1.f);
                return uint8_t(std::clamp(l*facing*(f*a.c[i]+s*b.c[i]+t*c.c[i])/228.f,0.f,255.f));
            };
            dest[pixel]={shade(0,color.r),shade(1,color.g),shade(2,color.b),255};
            depth[pixel]=z;
        }
    }
    f=fopen(argv[8],"wb");fwrite(dest.data(),4,dest.size(),f);fclose(f);
}
