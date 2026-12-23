// Fast cloth, silhouette and pose checks for the production pose code. Uses
// the same transforms and BWM data as the game. Outputs raw RGB contact sheets.
#define main offline_pose_main
#include "pose.cpp"
#undef main
#include <algorithm>
#include <vector>
#include <array>
#include <map>
#include <memory>
#include <cstdint>
#include <cstring>

struct Vertex {
  float xyz[3], n[3], uv[2];
  unsigned char color[4];
  float r,m,e,d;
};
struct VertexOut{
  float x,y,z;
  float r,g,b;
};
static_assert(sizeof(Vertex)==52);
struct Part {
    std::vector<Vertex> v;
    std::vector<unsigned> idx;
};
struct Frame {
    int w,h;
    double span,camYaw,camPitch;
    bool first=false;
    FVector focus;
    std::vector<float> z;
    std::vector<uint8_t> rgb;
    Frame(int w_,int h_):w(w_),h(h_),z(w*h,-1e9),rgb(w*h*3,0){}
};
Part read(const char* root,const char* name){
    std::string path=std::string(root)+"/"+name+".bwm";
    FILE* fp=fopen(path.c_str(),"rb");
    if(!fp){fprintf(stderr,"Missing %s\n",path.c_str());exit(1);}
    unsigned buf[3];fread(buf,4,3,fp);
    Part p;p.v.resize(buf[1]);p.idx.resize(buf[2]);
    fread(p.v.data(),52,buf[1],fp);fread(p.idx.data(),4,buf[2],fp);fclose(fp);
    return p;
}
void draw(const Part& p,FTransform tr,Frame& screen){
    using namespace BWInfantry;
    Q q(tr.Q.W,V(tr.Q.X,tr.Q.Y,tr.Q.Z));
    V ori(tr.V.X,tr.V.Y,tr.V.Z);
    V focus(screen.focus.X,screen.focus.Y,screen.focus.Z);
    V a=(Yaw(screen.camYaw)*Pitch(screen.camPitch))*V(1,0,0);
    V b=Yaw(screen.camYaw)*V(0,-1,0);
    V c=a.Cross(b);
    double scale=screen.first?screen.w*.5/std::tan(screen.span*Deg*.5):screen.h/screen.span;
    V light=(a*.44+b*-.55+V(0,0,1.1)).Unit();
    auto& z=screen.z;
    auto& rgb=screen.rgb;
    std::vector<VertexOut> v(p.v.size());
    size_t i=0;
    for(const Vertex& vert:p.v){
        V t=ori+q*V(tr.Scale.X*vert.xyz[0],tr.Scale.Y*vert.xyz[1],tr.Scale.Z*vert.xyz[2])-focus;
        V n=q*V(vert.n[0],vert.n[1],vert.n[2]);
        VertexOut r;
        r.z=t.Dot(a);
        float s=screen.first?scale/std::max(-r.z,.01f):scale;
        r.x=t.Dot(b)*s+screen.w*.5;
        r.y=t.Dot(c)*s+screen.h*.5;
        float k=.51+.6*std::max(n.Dot(light),0.);
        float x=vert.uv[0],y=vert.uv[1];
        float f=x<.5f&&y<.5f?.57f:y<.25?.53f:y<.5?.38f:
            y<.75?(x<.25?.88f:x<.5?.24f:.43f):.33f;
        r.r=k*f*vert.color[0];r.g=k*f*vert.color[1];r.b=k*f*vert.color[2];
        v[i++]=r;
    }
    for(size_t j=0;j<p.idx.size();j+=3){
        auto A=v[p.idx[j]],B=v[p.idx[j+1]],C=v[p.idx[j+2]];
        if(screen.first && (A.z>-1 || B.z>-1 || C.z>-1))continue;
        int x0=std::max(0,(int)std::ceil(std::min(std::min(A.x,B.x),C.x)));
        int x1=std::min(screen.w-1,(int)std::floor(std::max(std::max(A.x,B.x),C.x)));
        int y0=std::max(0,(int)std::ceil(std::min(std::min(A.y,B.y),C.y)));
        int y1=std::min(screen.h-1,(int)std::floor(std::max(std::max(A.y,B.y),C.y)));
        float dx1=B.x-A.x,dy1=B.y-A.y,dx2=C.x-A.x,dy2=C.y-A.y;
        float area=dx1*dy2-dx2*dy1;
        if(std::abs(area)<1.e-6f)continue;
        float ia=1.f/area;
        for(int y=y0;y<=y1;++y){
            for(int x=x0;x<=x1;++x){
                float u=((x-A.x)*dy2-(y-A.y)*dx2)*ia;
                float t=((y-A.y)*dx1-(x-A.x)*dy1)*ia;
                if(u<0||t<0||u+t>1.00001f)continue;
                int id=y*screen.w+x;
                float d=A.z+(B.z-A.z)*u+(C.z-A.z)*t;
                if(d<z[id])continue;
                z[id]=d;
                rgb[id*3]=std::clamp(A.r+(B.r-A.r)*u+(C.r-A.r)*t,0.f,255.f);
                rgb[id*3+1]=std::clamp(A.g+(B.g-A.g)*u+(C.g-A.g)*t,0.f,255.f);
                rgb[id*3+2]=std::clamp(A.b+(B.b-A.b)*u+(C.b-A.b)*t,0.f,255.f);
            }
        }
    }
}
int main(int argc,char** argv){
    if(argc!=4)return 1;
    const char* root=argv[1];
    std::map<std::string,Part> parts;
    auto mesh=[&](const char* name)->const Part&{
        auto it=parts.find(name);
        if(it!=parts.end())return it->second;
        return parts.emplace(name,read(root,name)).first->second;
    };
    int w=atoi(argv[2]),h=atoi(argv[3]);
    while(1){
        Frame frame(w,h);
        double p[PoseArgs+7]={};
        double* cam=p+PoseArgs;
        if(fread(p,sizeof(double),PoseArgs+7,stdin)!=PoseArgs+7)break;
        FManState s=parseState(p,PoseArgs);
        frame.camYaw=cam[0];frame.camPitch=cam[1];frame.span=cam[2];frame.focus=FVector(cam[3],cam[4],cam[5]);
        frame.first=cam[6]==3;
        FManPose out=ManPose(s);
        for(int i=0;i<w*h;++i){
            frame.rgb[i*3]=203;frame.rgb[i*3+1]=211;frame.rgb[i*3+2]=218;
            int y=i/w;
            if(frame.first||y>h*(.5+cam[5]/cam[2]))frame.rgb[i*3]=frame.rgb[i*3+1]=frame.rgb[i*3+2]=179;
        }
        if(frame.first){
            for(int i=0;i<ManParts;++i)if(i==ManPelvis||i>=ManThighL)draw(mesh(ManMesh(i)),out.Part[i],frame);
        }
        else if(cam[6]==2)draw(mesh(ManFarMesh(ManFarKey(s))),FTransform{},frame);
        else{
            bool low=cam[6]==1;
            for(int i=0;i<ManParts;++i)draw(mesh(ManMesh(i,low,ManStyle(s))),out.Part[i],frame);
            if(s.Armed && (s.Mode==EManMode::Ground||s.Mode==EManMode::Fallen))draw(mesh(weaponName(s.Weapon)),out.Rifle,frame);
            if(out.bGrenade)draw(mesh("ArmFragLow"),out.Grenade,frame);
            if(s.Mode==EManMode::Canopy)draw(mesh(low?"ManChuteLow":"ManChute"),out.Chute,frame);
        }
        fwrite(frame.rgb.data(),1,w*h*3,stdout);
    }
    return 0;
}
