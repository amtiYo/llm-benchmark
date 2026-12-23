#include "shade.hpp"

// Top-down aerated water. V runs from the transom towards the trailing wake.
// Integer translations through periodic fields keep every layer phase-continuous.
class Wake{
    const Turbulence& turbulence;
    const int size;
    static float bubbles(float x,float y){
        const int ax=(int)std::floor(x),ay=(int)std::floor(y);
        float near=9.f,far=11.f;
        for(int j=ay-1;j<=ay+1;++j)for(int i=ax-1;i<=ax+1;++i){
            const uint32_t key=uint32_t(i)*93868371u+uint32_t(j&31)*7293491u+1377149u;
            const float dx=x-i-.117f-.766f*rand01(key);
            const float dy=y-j-.117f-.766f*rand01(key^0x7f37cbb1u);
            const float d=dx*dx+dy*dy;
            if(d<near){far=near;near=d;}
            else if(d<far)far=d;
        }
        const float gap=std::sqrt(far)-std::sqrt(near);
        return sm(.241f,.021f,gap);
    }

    Vec shade(float x,float v,float time)const{
        if(v<.021f||v>.979f||std::abs(x)>.476f)return Vec{};
        const float y=v-.064f;
        const float side=x<0.f?-1.f:1.f;
        const float a=std::abs(x);
        const float theta=tau*time;
        const float drift=.086f*std::sin(theta);
        const float rad=.061f+.537f*y-.166f*y*y
                        +(.005f+.006f*y)*std::sin(12.37f*y-theta+side*.88f);
        const float fx=a-rad;
        const float broad=std::max(.037f,.041f+.069f*y);
        const Vec primary=turbulence.at(xyz(5.137f*fx+.098f*side,2.273f*v-2.f*time,.451f*side+drift));
        const Vec crest=turbulence.at(xyz(8.314f*fx+.131f*side,3.664f*v-3.f*time,.866f*side-.061f*std::cos(theta)));
        const Vec fracture=turbulence.at(xyz(14.931f*fx+.064f*primary.x,4.713f*v-4.f*time,.367f+.133f*primary.y));
        const Vec prop=turbulence.at(xyz(x*8.112f,2.871f*v-3.f*time,.283f+.088f*std::cos(theta)));
        const Vec eddy=turbulence.at(xyz(x*3.49f+.13f*prop.y,1.128f*v-time,.017f+.091f*prop.w));
        const float foamCells=bubbles((x-.071f*side*v)*56.f+primary.z*.619f,
                                       38.371f*v-32.f*time+crest.y*.619f+.161f*side);
        const float roll=std::cos(16.221f*v-2.f*theta+.66f*side+primary.y);
        const float edge=fx+broad*(.411f*primary.z+.197f*crest.w+.156f*roll);
        const float u=edge/broad;
        const float whitecap=pulse((u+.151f)*2.39f);
        const float frothing=pulse((u+.48f)*1.17f)*sm(1.13f,.181f,v);
        const float split=sm(.17f,.891f,v);
        const float breakup=.61f*primary.w+.316f*crest.y+.521f*fracture.w+.201f*roll;
        const float crestMass=whitecap*clamp(.853f+.419f*breakup-.521f*split)+frothing*.246f;
        const float secondary=pulse((u+1.031f+.217f*roll+.163f*eddy.z)*4.39f)*sm(.101f,.481f,v);
        const float seam=secondary*sm(-.781f,.372f,breakup-.197f*crest.y)*.537f;
        const float ribbons=sm(.836f,-.163f,u)*sm(-2.163f,-.37f,u);
        const float cellMask=sm(-.743f,.539f,breakup-.341f*split);
        const float bubbleMask=ribbons*cellMask*(.193f+.491f*foamCells);
        const float rim=sm(-.039f,.051f,edge)*pulse((u-.61f)*1.81f);
        const float spray=rim*sm(.36f,.759f,crest.w+.36f*fracture.x)*.683f;
        const float center=x+.023f*eddy.x+.038f*v*primary.w+.014f*v*std::sin(13.13f*v-theta);
        const float propWidth=.061f+.148f*v+.031f*eddy.z;
        const float lane=pulse(center/std::max(.033f,propWidth));
        const float churn=lane*sm(1.163f,.317f,v)*clamp(.783f+.391f*prop.x+.461f*eddy.w+.39f*foamCells-.294f*fracture.y);
        const float wavePhase=tau*(6.78f*v+2.861f*a*a/(.121f+v)-2.f*time)+1.089f*eddy.z;
        const float wave=std::pow(clamp(.5f+.5f*std::sin(wavePhase)),4.27f);
        const float trough=sm(.66f,-.321f,u)*sm(.021f,.177f,v)*sm(.979f,.46f,v);
        const float wavelets=trough*clamp(wave*.183f+.151f+.147f*primary.z+.056f*crest.w);
        const float vapor=clamp(crestMass+seam+bubbleMask+spray+.969f*churn);
        const float envelope=sm(.029f,.101f,v)*sm(.972f,.591f,v)*sm(.474f,.392f,a);
        const float opacity=clamp(.851f*vapor+wavelets*.564f)*envelope;
        const float shine=clamp(.721f+.221f*primary.z+.149f*eddy.x+.381f*foamCells,.471f,1.371f);
        const float channels=clamp(.319f+vapor*.734f+.137f*crest.z-.131f*eddy.w);
        const Vec teal=xyz(.054f,.227f,.297f);
        const Vec white=xyz(.902f,1.16f,1.197f)*shine;
        Vec tint=mix(teal,white,channels);
        tint+=xyz(.066f,.094f,.116f)*wavelets;
        return setW(tint*opacity,opacity);
    }
public:
    Wake(const Turbulence& t,int n):turbulence(t),size(n){}
    std::vector<Pixel> render(int frame,int aa)const{
        const float time=frame/32.f;
        std::vector<Pixel> out(size*size);
        parallel(0,size,[&](int y){
            for(int x=0;x<size;++x){
                Vec color{};
                for(int j=0;j<aa;++j)for(int i=0;i<aa;++i){
                    const float u=(x+(i+.5f)/aa)/size-.5f;
                    const float v=(y+(j+.5f)/aa)/size;
                    color+=shade(u,v,time);
                }
                out[x+y*size]=quantize(color/float(aa*aa),1.f);
            }
        });
        return out;
    }
};

int main(int argc,char** argv){
    if(argc!=5){std::fprintf(stderr,"Usage: wake folder side samples workers\n");return 2;}
    const std::string folder=argv[1];
    const int side=std::atoi(argv[2]);
    const int samples=std::atoi(argv[3]);
    workers=std::clamp(std::atoi(argv[4]),1,3);
    std::filesystem::create_directories(folder);
    const double start=seconds();
    Turbulence noise(429719u);
    Wake wake(noise,side);
    for(int frame=0;frame<32;++frame){
        auto pixels=wake.render(frame,samples);
        char name[512];
        std::snprintf(name,sizeof name,"%s/%03d.rgba",folder.c_str(),frame);
        FILE* file=std::fopen(name,"wb");
        if(!file){std::perror(name);return 3;}
        if(std::fwrite(pixels.data(),sizeof(Pixel),pixels.size(),file)!=pixels.size())return 4;
        std::fclose(file);
        std::printf("frame %d elapsed %.3fs\n",frame,seconds()-start);
        std::fflush(stdout);
    }
}
