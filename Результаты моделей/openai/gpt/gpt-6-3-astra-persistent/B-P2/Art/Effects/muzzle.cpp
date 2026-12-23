#include "shade.hpp"

// A short, emissive gas pulse. Axial and profile views are sampled from the same
// 3D gas distribution and the same set of glowing trajectories.
struct Lobe{
    Vec origin;
    Vec axis;
    float length;
    float width;
    float power;
    float fan;
};
struct Streak{
    Vec origin;
    Vec velocity;
    float scale;
    float gain;
    float launch;
};

class Pulse{
    const Turbulence& noise;
    int side;
    int frame;
    bool front;
    float heat,advance,evaporate;
    Vec seed;
    std::vector<Lobe> vents;
    std::vector<Streak> sparks;
    static constexpr float width=.726f;
    static constexpr float anchor=.13f;

    inline Vec point(float u,float v,float d)const{
        return front?xyz(d,(u-.5f)*width,(.5f-v)*width):xyz(u-anchor,d,.5f-v);
    }
    inline Vec project(Vec p)const{
        return front?xyz(side*(.5f+p.y/width),side*(.5f-p.z/width),p.x):
                     xyz(side*(anchor+p.x),side*(.5f-p.z),p.y);
    }

    inline void optical(Vec p,Vec& energy,float& sigma)const{
        const float radial2=p.y*p.y+p.z*p.z;
        if(p.x<-.109f||p.x>.814f||radial2>.112f)return;
        // Transport fine turbulence outward down the main plume and away from
        // the origin around the short side jets.
        const float dist=std::sqrt(radial2);
        const float axial=sm(.047f,.231f,p.x);
        const Vec tracing=mix(p*(1.f-.155f*frame),p-xyz(advance,0,0),axial);
        const Vec m=noise.spun(tracing*3.721f+seed);
        const Vec n=noise.at(tracing*7.341f+seed*.611f);
        const Vec a=noise.at(tracing*1.561f+seed);
        const float distWeight=sm(.013f,.278f,dist+p.x*.491f);
        const float warp=distWeight*(1.f+.231f*frame)+.119f;
        const Vec q=p+xyz(m*.0141f+n*.00631f+a*.0176f)*warp;
        const float n0=.611f*m.w+.362f*n.w+.422f*a.w;
        const float haze=std::max(0.f,.703f+.31f*m.y+.36f*a.z+.28f*n0);
        float flux=0.f;
        float vapor=0.f;
        float core=0.f;
        for(const auto& l:vents){
            const Vec z=q-l.origin;
            const float length=dot(z,l.axis);
            const float f=length/l.length;
            if(f<=-.063f||f>=1.114f)continue;
            const float gate=sm(-.037f,.11f,f)*sm(1.09f,.698f,f);
            const float taper=sm(1.23f,l.fan,f);
            const float spread=(.311f+.689f*sm(-.029f,l.fan,f))*taper;
            const float radius=l.width*(.174f+.826f*spread);
            const float crossRadius=len2(z-l.axis*length)/(radius*radius+.00001f);
            if(crossRadius>12.76f)continue;
            const float axisDimming=.41f+.836f*sm(1.031f,.231f,f);
            const float lip=clamp(.992f+.219f*n0-.151f*a.y,.61f,1.49f);
            const float jet=std::exp(-1.961f*crossRadius)*gate*axisDimming*lip;
            flux+=jet*l.power;
            core+=gate*std::exp(-5.641f*crossRadius)*l.power*sm(.967f,.133f,f)*(.911f+.13f*m.z);
            vapor+=std::exp(-.541f*crossRadius)*gate*gate;
        }
        // A very hot thin core connects the incandescent gases to the exit.
        if(frame==0&&p.x>-.016f){
            const float throat=sm(-.016f,.016f,p.x)*sm(.221f,.042f,p.x);
            const float hot=throat*std::exp(-radial2*2511.f);
            flux+=hot*.924f;core+=hot;
        }
        flux=std::max(0.f,flux*(1.f+.491f*n0+.207f*a.x));
        const float burn=heat*flux;
        const float T=clamp(.126f+.983f*std::sqrt(std::min(1.57f,burn))+.368f*heat*core,0.f,1.623f);
        const float flameDepth=heat*21.23f*sm(.028f,.536f,flux);
        const float scattering=evaporate*vapor*haze;
        if(flameDepth+scattering<.0001f)return;
        const Vec radiation=incandescence(T)*xyz(1.16f,1.193f,1.061f);
        const Vec glare=xyz(.271f,.147f,.041f)*(.58f*heat*sm(.021f,.711f,flux));
        const Vec smoke=xyz(.208f,.211f,.219f)*clamp(.936f+.361f*a.z+.231f*n0,.391f,1.47f)+glare;
        energy+=flameDepth*radiation+smoke*scattering;
        sigma+=flameDepth+scattering;
    }

    Vec march(float u,float v,float jitter)const{
        if(front&&sq(u-.5f)+sq(v-.5f)>.231f)return Vec{};
        if(!front&&std::abs(v-.5f)>.348f)return Vec{};
        const float dw=.00361f;
        const float begin=front?-.11f:-.331f;
        const float end=front?.818f:.331f;
        Vec value{};
        float trans=1.f;
        for(float d=begin+jitter*dw;d<end;d+=dw){
            const Vec p=point(u,v,d);
            Vec light{};float sigma=0.f;
            optical(p,light,sigma);
            if(sigma>.0001f){
                const float pass=std::exp(-sigma*dw);
                value+=light*(trans*(1.f-pass)/sigma);
                trans*=pass;
                if(trans<.0053f)break;
            }
        }
        value.w=1.f-trans;
        return value;
    }

    void particle(std::vector<Vec>& hdr,const Streak& s)const{
        const float stage=frame+.668f;
        const float t0=std::max(0.f,stage-.157f-s.launch);
        const float t1=std::max(0.f,stage-s.launch);
        if(t1<=0.f)return;
        auto at=[&](float t){
            const float f=1.f-std::exp(-1.241f*t);
            return s.origin+s.velocity*f-xyz(0.f,0.f,.0016f*t*t);
        };
        Vec a=project(at(t0)),b=project(at(t1));
        const Vec v=xyz(b.x-a.x,b.y-a.y,0);
        const float inv=1.f/(len2(v)+1.e-6f);
        const float width=std::sqrt(.171f+sq(s.scale*side));
        const float exposure=s.gain*std::exp(-1.24f*t1);
        const float pad=std::max(3.f,width*4.27f);
        const int ax=std::max(0,int(std::min(a.x,b.x)-pad)),ay=std::max(0,int(std::min(a.y,b.y)-pad));
        const int bx=std::min(side-1,int(std::max(a.x,b.x)+pad)),by=std::min(side-1,int(std::max(a.y,b.y)+pad));
        for(int y=ay;y<=by;++y)for(int x=ax;x<=bx;++x){
            const Vec delta=xyz(x+.5f-a.x,y+.5f-a.y,0.f);
            const float q=clamp(dot(delta,v)*inv);
            const float d=len2(delta-v*q)/(width*width);
            const float h=.761f+.239f*q;
            const Vec color=xyz(1.f,.221f+.159f*q,.032f+.081f*q);
            const float peak=std::exp(-d*1.33f)*h;
            const float halo=.068f*std::exp(-d*.211f);
            hdr[x+y*side]+=color*(exposure*(peak+halo));
        }
    }

    void initialize(int variant,int t){
        Random rng(17464u+4769u*variant);
        seed=xyz(rng.sample());
        const int petals[]={5,4,3,6};
        const float spread[]={.236f,.193f,.153f,.257f};
        const float mainLength[]={.617f,.711f,.481f,.573f};
        const float mainRadius[]={.077f,.052f,.074f,.089f};
        const float peak[]={1.02f,.97f,.893f,1.15f};
        const float phaseHeat[]={1.f,.419f,.061f,.004f};
        const float mist[]={.219f,.461f,.869f,.519f};
        heat=peak[variant]*phaseHeat[t];
        evaporate=mist[t];
        advance=.064f*t+.009f*t*t;
        const float creep=.017f*t;
        const float disperse=1.f+.217f*t;
        const float len=mainLength[variant]-.073f*t;
        const float radius=mainRadius[variant]*disperse;
        const float angle=rng(-pi,pi);
        vents.push_back({xyz(advance,0,0),unit(xyz(1.f,rng(-.043f,.061f),rng(-.051f,.073f))),len,radius,.887f,.461f});
        for(int k=0;k<4;++k){
            const float a=angle+k*1.617f;
            const float lateral=rng(.093f,.293f);
            const Vec axis=unit(xyz(1.f,lateral*std::cos(a),lateral*std::sin(a)));
            const Vec begin=xyz(.031f+advance,0.f,0.f);
            vents.push_back({begin,axis,len*rng(.374f,.861f),radius*rng(.196f,.481f),rng(.581f,1.057f),rng(.371f,.682f)});
        }
        const int count=petals[variant];
        for(int k=0;k<count;++k){
            const float a=angle+k*tau/count+rng(-.291f,.274f);
            const float axial=rng(-.243f,.456f);
            const Vec axis=unit(xyz(axial,std::cos(a),std::sin(a)));
            const float length=spread[variant]*rng(.651f,1.263f)*(1.f-.123f*t);
            const Vec start=xyz(rng(.017f,.073f)+creep,0,0)+axis*(.003f+.027f*t);
            vents.push_back({start,axis,length,rng(.022f,.051f)*disperse,rng(.686f,1.211f),rng(.174f,.381f)});
        }
        for(int k=0;k<23;++k){
            const float a=angle+k*2.39f+rng(-.436f,.411f);
            const float impulse=rng(.079f,.331f);
            const float x=k%3?rng(.091f,.784f):rng(-.086f,.141f);
            const Vec direction=xyz(x,impulse*std::cos(a),impulse*std::sin(a));
            const Vec p=xyz(.021f,0,0)+xyz(rng.sample())*.024f;
            sparks.push_back({p,direction,rng(.000761f,.00196f),rng(1.56f,7.77f),rng(-.19f,.937f)});
        }
    }
public:
    Pulse(const Turbulence& noise,int side,int row,int frame,bool front):
        noise(noise),side(side),frame(frame),front(front){
        initialize(row,frame);
    }
    std::vector<Pixel> render(int aa)const{
        std::vector<Vec> hdr(side*side);
        parallel(0,side,[&](int y){
            for(int x=0;x<side;++x){
                const int i=x+y*side;
                Vec sum{};
                for(int s=0;s<aa;++s){
                    const float u=(x+std::fmod(.241f+s*.5117f,1.f))/side;
                    const float v=(y+std::fmod(.719f+s*.327f,1.f))/side;
                    sum+=march(u,v,rand01(i+5713*s));
                }
                hdr[i]=sum/float(aa);
            }
        });
        if(frame<3)for(const auto& s:sparks)particle(hdr,s);
        scatter(hdr,side,.019f,.214f*heat,.327f);
        scatter(hdr,side,.051f,.093f*heat,.714f);
        std::vector<Pixel> result(hdr.size());
        for(int y=0;y<side;++y)for(int x=0;x<side;++x){
            const int i=x+y*side;
            const float margin=float(std::min(std::min(x,y),std::min(side-1-x,side-1-y)))/side;
            result[i]=quantize(hdr[i],sm(.024f,.086f,margin));
        }
        return result;
    }
};

int main(int argc,char** argv){
    if(argc!=6){std::fprintf(stderr,"Usage: muzzle [muzzle|jet] folder side samples workers\n");return 2;}
    const bool front=std::string(argv[1])=="muzzle";
    const std::string folder=argv[2];
    const int side=std::atoi(argv[3]);
    const int samples=std::atoi(argv[4]);
    workers=std::clamp(std::atoi(argv[5]),1,3);
    std::filesystem::create_directories(folder);
    const double start=seconds();
    Turbulence noise(5713u);
    for(int row=0;row<4;++row)for(int frame=0;frame<4;++frame){
        Pulse pulse(noise,side,row,frame,front);
        auto pixels=pulse.render(samples);
        char name[512];
        std::snprintf(name,sizeof name,"%s/%03d.rgba",folder.c_str(),row*4+frame);
        FILE* file=std::fopen(name,"wb");
        if(!file){std::perror(name);return 3;}
        if(std::fwrite(pixels.data(),sizeof(Pixel),pixels.size(),file)!=pixels.size())return 4;
        std::fclose(file);
        std::printf("row %d frame %d elapsed %.3fs\n",row,frame,seconds()-start);
        std::fflush(stdout);
    }
}
