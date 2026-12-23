#include "shade.hpp"

// Water impact in sprite-space units. Rising jets, the folding liquid sheet and
// the detached spray have separate transport, opacity and lighting responses.
struct Parcel{
    Vec origin;
    Vec velocity;
    float start;
    float drag;
    float gravity;
    float radius;
    float weight;
    float phase;
    Vec position(float age)const{
        const float k=age/(1.f+drag*age);
        const float sway=.0137f*(1.f-std::exp(-age*8.f));
        return origin+xyz(velocity.x*k+sway*std::sin(12.18f*age+phase),
                          velocity.y*k+sway*std::cos(10.73f*age+phase),
                          velocity.z*age-.5f*gravity*age*age);
    }
};
class Splash{
    static constexpr float pivot=.74f;
    const Grid g;
    const Turbulence& noise;
    const int side;
    const float sn=std::sin(.196f),cs=std::cos(.196f);
    float time=0.f;
    std::vector<Vec> field;
    std::vector<Vec> volume;
    std::vector<Vec> normals;
    std::vector<Parcel> parcels,drops;
    const Vec sun=unit(xyz(-.61f,-.41f,1.f));
    const Vec halfLight=unit(sun+xyz(0.f,-cs,sn));

    void generate(int seed){
        Random r(seed);
        // Correlated bundles of carrier droplets break into separate fingers.
        for(int j=0;j<39;++j){
            const bool center=j<18;
            const float angle=2.394f*j+r(-.193f,.18f);
            const float delay=center?r(.009f,.164f):r(.001f,.063f);
            const float duration=center?r(.052f,.193f):r(.027f,.139f);
            const float radial=center?r(.053f,.476f):r(.431f,1.279f);
            const float lift=center?r(1.591f,2.794f):r(1.031f,2.516f);
            const float drag=center?r(.36f,.81f):r(1.08f,1.91f);
            const float gravity=6.93f;
            const float swirl=r(.139f,.556f);
            const float burst=r(.74f,1.26f);
            const float thickness=center?r(.009f,.021f):r(.0076f,.0164f);
            const int count=center?491:182;
            for(int k=0;k<count;++k){
                const float f=r();
                const float a=angle+swirl*(f-.5f)+r(-.141f,.167f);
                const Vec radialDir=xyz(std::cos(a),std::sin(a),0.f);
                const Vec tangent=xyz(-radialDir.y,radialDir.x,0.f);
                const float dist=center?r(.003f,.047f):r(.024f,.067f);
                const Vec source=radialDir*dist+tangent*r(-.011f,.013f)+xyz(0,0,.0013f);
                const float factor=.43f+.596f*std::sqrt(f);
                const float barrel=radial*factor+r(-.076f,.108f);
                const Vec v=radialDir*barrel+tangent*r(-.152f,.171f)+xyz(0,0,lift*factor+r(-.09f,.084f));
                const float birth=delay+duration*(.77f*(1.f-f)+.23f*r());
                const float size=thickness*r(.59f,1.17f);
                const float weight=burst*r(.091f,.246f);
                parcels.push_back({source,v,birth,drag,gravity,size,weight,angle+r(-.733f,.521f)});
            }
        }
        // Detached water beads travel independently under gravity.
        for(int j=0;j<1327;++j){
            const float a=r(-pi,pi);
            const Vec dir=xyz(std::cos(a),std::sin(a),0);
            const float launch=r(.002f,.173f);
            const float radial=r(.173f,1.386f);
            const float lift=r(.723f,3.012f);
            const Vec velocity=dir*radial+xyz(0,0,lift);
            const float radius=.000683f+.003963f*sq(sq(r()));
            drops.push_back({dir*r(.011f,.064f),velocity,launch,r(.941f,2.416f),7.51f,radius,r(.39f,1.031f),a+r(-.415f,.413f)});
        }
    }

    // Scatter into a world-space volume. The three channels describe liquid,
    // entrained foam and suspended mist. W is reserved for sunlight.
    void deposit(Vec p,float radius,Vec value){
        const Vec q=g.index(p);
        const float r=std::max(1.179f,radius*g.n);
        const float inv=1.f/(r*r);
        const int ax=std::max(0,int(q.x-r)),bx=std::min(g.n-1,int(q.x+r)+1);
        const int ay=std::max(0,int(q.y-r)),by=std::min(g.n-1,int(q.y+r)+1);
        const int az=std::max(0,int(q.z-r)),bz=std::min(g.h-1,int(q.z+r)+1);
        for(int z=az;z<=bz;++z)for(int y=ay;y<=by;++y)for(int x=ax;x<=bx;++x){
            const Vec d=xyz(x,y,z)-q;
            const float f=1.f-len2(d)*inv;
            if(f<=0.f)continue;
            field[g.at(x,y,z)]+=value*(f*f);
        }
    }

    void jets(){
        for(const auto& item:parcels){
            const float t=time-item.start;
            if(t<0.f)continue;
            const Vec p=item.position(t);
            if(p.z<.0f||p.z>.739f)continue;
            const float v=item.velocity.z-item.gravity*t;
            const float broken=sm(.063f,.37f,t);
            const float twinkle=.791f+.201f*std::sin(item.phase*1.49f+t*9.38f);
            const float fall=sm(.069f,.003f,p.z)*sm(.314f,-1.474f,v);
            const float radius=item.radius*(.931f+.523f*broken);
            const float weight=item.weight*twinkle*(1.f-.473f*broken);
            const float foam=clamp(.243f+broken*.609f+fall*.41f);
            deposit(p,radius,xyz(1.f-foam*.491f,foam,.09f+broken*.334f)*weight);
            if(item.phase>8.f&&twinkle>.809f)deposit(p,radius*1.91f,xyz(0,0,.116f*weight));
            if(fall>.023f){
                const Vec root=xyz(p.x,p.y,.013f);
                deposit(root,.023f+item.radius,xyz(.03f,.061f,.037f)*fall);
            }
        }
    }

    void crown(){
        if(time>.691f)return;
        const float progress=1.f-std::exp(-7.93f*time);
        const float envelope=sm(.0f,.114f,time)*sm(.566f,.096f,time);
        const float sink=sm(.129f,.493f,time);
        for(int i=0;i<211;++i){
            const float theta=tau*i/211.f;
            const Vec axis=xyz(std::cos(theta),std::sin(theta),0);
            const Vec n=noise.at(axis*.381f+xyz(.171f,.367f,time*.73f));
            const Vec m=noise.spun(axis*.74f-xyz(.193f*time,0,0));
            const float k=clamp(.291f*std::cos(7.f*theta+.713f)+.227f*std::cos(17.f*theta-.17f)+.539f*n.w+.317f);
            const float height=(.039f+.116f*k+.033f*m.y)*envelope;
            const float edge=clamp(.65f+.597f*n.y-.147f*m.y);
            for(int j=0;j<17;++j){
                const float q=j/16.f;
                const float tear=sm(.119f,.296f,time)*sm(.342f,.926f,q);
                if(n.x*.551f+m.w*.633f>.917f-tear*1.04f)continue;
                const float radius=.054f+(.077f+.148f*q+.081f*sq(q))*progress+.034f*n.z+.021f*m.w*q;
                const float h=.002f+std::max(.0f,height*q*(.794f+.257f*q)-sink*.027f);
                const float crest=sm(.621f,1.f,q);
                const float strength=(.077f+.181f*crest)*sm(.589f,.119f,time)*edge;
                deposit(axis*radius+xyz(0,0,h),.014f+crest*.006f,xyz(1.f,.31f+.813f*crest,.171f*crest)*strength);
            }
        }
    }

    void lightVolume(){
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const Vec a=field[i];
                const float a0=1.f-std::exp(-a.x*.786f);
                const float a1=1.f-std::exp(-a.y*.872f);
                const float a2=1.f-std::exp(-a.z*.816f);
                volume[i]=Vec{a0,a1,a2,1.f};
            }
        });
        for(int z=g.h-2;z>=0;--z)for(int y=1;y<g.n-1;++y)for(int x=1;x<g.n-1;++x){
            const int i=g.at(x,y,z);
            const int j=i+g.n2;
            const float light=mix(mix(volume[j].w,volume[j-1].w,.61f),mix(volume[j-g.n].w,volume[j-g.n-1].w,.61f),.41f);
            const Vec d=volume[i];
            volume[i].w=light*std::exp(-g.dx*(d.x*29.57f+d.y*16.83f+d.z*7.76f));
        }
        parallel(0,g.h-1,[&](int z){
            for(int y=1;y<g.n-1;++y)for(int x=1;x<g.n-1;++x){
                const int i=g.at(x,y,z);
                auto gradient=[](Vec a){return a.x+.47f*a.y+.29f*a.z;};
                normals[i]=unit(xyz(gradient(volume[i-1]-volume[i+1]),gradient(volume[i-g.n]-volume[i+g.n]),
                                    gradient(volume[i-(z?g.n2:0)]-volume[i+g.n2])));
            }
        });
    }

    Vec surface(float x,float y)const{
        const float r=std::sqrt(x*x+y*y+.000001f);
        if(r>.46f)return Vec{};
        const Vec u=xyz(x,y,0);
        const Vec n=noise.at(u*4.81f-xyz(0,0,time*.426f));
        const Vec m=noise.spun(u*11.37f+xyz(0,0,time*.214f));
        const float width=.021f+.017f*sm(.014f,.733f,time);
        const float radius=.061f+.263f*(1.f-std::exp(-5.22f*time))+.099f*time;
        const float q=(r-radius+.014f*n.y+.004f*m.z)/width;
        const float front=pulse(q*2.83f)*sm(.0f,.11f,time)*sm(1.24f,.472f,time);
        const float echo=pulse((r-.416f*(time-.166f)+.011f*n.x)*66.76f)*sm(.309f,.687f,time);
        const float crest=front+echo*.531f;
        const float cut=sm(.477f,.36f,r);
        const float wisps=clamp(.327f+.51f*n.w+.31f*m.y);
        const float breakage=sm(.011f,.287f,time)*sm(1.169f,.511f,time);
        const float foam=clamp(.77f*wisps+.349f*crest)*sm(.82f,-2.f,q)*breakage;
        const float ripple=sm(.65f,-.23f,q)*sm(.079f,.238f,time)*(.146f+.246f*std::sin(119.f*r-41.6f*time+2.23f*n.x));
        const float alpha=clamp((.373f*crest+foam+.331f*ripple)*cut);
        const Vec tint=xyz(.34f,.526f,.611f)+xyz(.853f,.931f,.981f)*clamp(foam+.661f*crest+.149f*m.w);
        return setW(tint*alpha,alpha);
    }

    Vec march(float x,float y,float jitter)const{
        const float u=x-.5f;
        const float screenHeight=pivot-y;
        if(std::abs(u)>.47f||screenHeight<-.11f)return Vec{};
        Vec front{};float trans=1.f;
        const float dy=g.dx*.69f;
        const float ds=dy/cs;
        for(float depth=-.47f+jitter*dy;depth<.47f;){
            const float height=(screenHeight-depth*sn)/cs;
            if(height<.0f)break;
            if(height>=g.h*g.dx-.012f){depth+=2.f*dy;continue;}
            const Vec p=xyz(u,depth,height);
            const Vec index=g.index(p);
            const int i=g.at(int((u+.5f)*g.n),int((depth+.5f)*g.n),int(height*g.n));
            const Vec base=volume[i];
            if(base.x+base.y+base.z<.00091f){depth+=1.46f*dy;continue;}
            const Vec advect=p-xyz(.017f*time,.066f*time,.737f*time-.584f*time*time);
            const Vec n=noise.at(advect*5.363f);
            const Vec m=noise.spun(advect*10.121f);
            const Tap t=g.tap(index+xyz(.00687f*n+.00387f*m)*float(g.n));
            const Vec data=g.sample(volume,t);
            const Vec normal=unit(g.sample(normals,t)+xyz(n)*.33f+xyz(m)*.24f);
            const float erosion=.136f*n.w+.187f*m.x;
            const float liquid=std::max(.0f,data.x-.028f+sm(.022f,.179f,data.x)*erosion);
            const float foam=std::max(.0f,data.y-.017f+sm(.017f,.192f,data.y)*erosion);
            const float mist=std::max(.0f,data.z-.013f+.053f*n.z*sm(.013f,.064f,data.z));
            const float sigma=liquid*117.f+foam*89.f+mist*17.f;
            if(sigma>.0001f){
                const float ray=std::max(.0f,dot(normal,sun));
                const float shine=std::pow(std::max(.0f,dot(normal,halfLight)),23.f);
                const float froth=clamp(.227f+.371f*data.w+.313f*ray+.273f*erosion);
                const float glow=.302f+.991f*data.w+.69f*ray*data.w+shine*3.17f;
                const Vec sky=xyz(.391f,.62f,.72f);
                const Vec sea=xyz(.038f,.127f,.21f);
                const Vec white=xyz(.843f,.961f,1.062f)*glow;
                const Vec clear=mix(sea,sky,sm(-.537f,.764f,normal.z))+xyz(1.37f,1.41f,1.322f)*shine;
                const Vec colored=mix(clear,white,froth);
                const Vec energy=colored*(117.f*liquid)+white*(89.f*foam+17.f*mist);
                const float pass=std::exp(-sigma*ds);
                front+=energy*((1.f-pass)*trans/sigma);
                trans*=pass;
                if(trans<.005f)break;
            }
            depth+=dy;
        }
        const Vec floor=surface(u,screenHeight/sn);
        return setW(front+floor*trans,1.f-trans+floor.w*trans);
    }
    inline Vec project(Vec p)const{
        return xyz((.5f+p.x)*side,(pivot-cs*p.z-sn*p.y)*side,p.y);
    }

    void drawDrops(std::vector<Vec>& hdr)const{
        for(auto& d:drops){
            const float age=time-d.start;
            if(age<0.f)continue;
            const Vec p=d.position(age);
            if(p.z<.001f||std::abs(p.x)>.456f)continue;
            const Vec now=project(p);
            const Vec then=project(d.position(std::max(.0f,age-.0096f)));
            const Vec line=xyz(now.x-then.x,now.y-then.y,0);
            const float r=std::sqrt(sq(d.radius*side)+.179f);
            const float inv=1.f/(len2(line)+.0001f);
            const float brightness=.83f+1.96f*std::pow(.5f+.5f*std::sin(13.f*time+13.36f*d.phase),9.f);
            const float strength=d.weight*sm(.0f,.127f,age)*sm(.0f,.046f,p.z)*clamp(d.radius*side/r);
            const Vec tint=xyz(.701f,.889f,.966f)*brightness;
            const float pad=2.f*r+1.f;
            for(int y=std::max(0,int(std::min(now.y,then.y)-pad));y<=std::min(side-1,int(std::max(now.y,then.y)+pad));++y)
            for(int x=std::max(0,int(std::min(now.x,then.x)-pad));x<=std::min(side-1,int(std::max(now.x,then.x)+pad));++x){
                const Vec at=xyz(x+.5f-then.x,y+.5f-then.y,0);
                const float q=clamp(dot(at,line)*inv);
                const float dist=len2(at-line*q)/(r*r);
                const float intensity=strength*std::exp(-1.351f*dist)*(.721f+.279f*q);
                const int i=x+y*side;
                hdr[i]=mix(hdr[i],setW(tint,1.f),clamp(intensity));
            }
        }
    }

public:
    Splash(int n,const Turbulence& noise,int side,int seed):
        g(n,int(.866f*n)),noise(noise),side(side),field(g.size),volume(g.size),normals(g.size){generate(seed);}
    std::vector<Pixel> render(int frame,int samples){
        time=(frame+.573f)/24.f;
        std::fill(field.begin(),field.end(),Vec{});
        jets();
        crown();
        lightVolume();
        std::vector<Vec> hdr(side*side);
        parallel(0,side,[&](int y){
            for(int x=0;x<side;++x){
                const int i=x+y*side;
                Vec sum{};
                for(int s=0;s<samples;++s){
                    const float u=(x+std::fmod(.241f+s*.5117f,1.f))/side;
                    const float v=(y+std::fmod(.719f+s*.327f,1.f))/side;
                    sum+=march(u,v,rand01(i+5713*s));
                }
                hdr[i]=sum/float(samples);
            }
        });
        drawDrops(hdr);
        std::vector<Pixel> out(side*side);
        for(int y=0;y<side;++y)for(int x=0;x<side;++x){
            const int i=x+y*side;
            const float margin=float(std::min(std::min(x,y),std::min(side-1-x,side-1-y)))/side;
            out[i]=quantize(hdr[i],sm(.026f,.077f,margin)*sm(1.339f,.794f,time));
        }
        return out;
    }
};

int main(int argc,char** argv){
    if(argc!=6){std::fprintf(stderr,"Usage: splash folder side samples workers grid\n");return 2;}
    const std::string folder=argv[1];
    const int side=std::atoi(argv[2]);
    const int samples=std::atoi(argv[3]);
    workers=std::clamp(std::atoi(argv[4]),1,3);
    const int n=std::atoi(argv[5]);
    std::filesystem::create_directories(folder);
    const double start=seconds();
    Turbulence noise(672991u);
    Splash splash(n,noise,side,782941);
    for(int frame=0;frame<32;++frame){
        auto pixels=splash.render(frame,samples);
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
