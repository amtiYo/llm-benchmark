#pragma once
#include "smoke.hpp"

struct Layer{
    float nearDepth=.49f;
    float deepDepth=.49f;
};

class Debris{
    const Config& cfg;
    const Plume& sim;
    std::vector<Vec>& hdr;
    const std::vector<Layer>& layers;
    const float sn,cs;
    inline Vec project(Vec p)const{
        return xyz((p.x+.5f)*cfg.side,(cfg.pivot-p.z*cs-p.y*sn)*cfg.side,p.y);
    }

    void mark(Vec p0,Vec p1,float r,float opacity,Vec color,bool incandescent,float spin){
        const Vec a=project(p0);
        const Vec b=project(p1);
        const Vec v=b-a;
        const float width=std::sqrt(r*r+.326f);
        const float dist=std::sqrt(v.x*v.x+v.y*v.y);
        const float inv=1.f/(dist*dist+.00001f);
        const float pad=width*(incandescent?4.7f:2.f)+1.f;
        const int sx=std::max(0,int(std::min(a.x,b.x)-pad));
        const int ex=std::min(cfg.side-1,int(std::max(a.x,b.x)+pad));
        const int sy=std::max(0,int(std::min(a.y,b.y)-pad));
        const int ey=std::min(cfg.side-1,int(std::max(a.y,b.y)+pad));
        const float strength=opacity*clamp(r/width)*clamp((1.67f+5.73f*r)/std::max(.01f,dist));
        const float tiltX=std::sin(spin),tiltY=std::cos(spin);
        for(int y=sy;y<=ey;++y)for(int x=sx;x<=ex;++x){
            const int i=x+y*cfg.side;
            const Vec p=xyz(x+.5f-a.x,y+.5f-a.y,0.f);
            const float s=clamp(dot(p,v)*inv);
            const float depth=a.z+s*v.z;
            const float veil=1.f-hdr[i].w*sm(layers[i].nearDepth-.038f,layers[i].deepDepth+.026f,depth);
            if(veil<.003f)continue;
            const Vec q=xyz(p.x-v.x*s,p.y-v.y*s,0.f)/width;
            if(incandescent){
                const float d=len2(q);
                const float glow=std::exp(-d*.287f)*.057f;
                const float core=std::exp(-d*(2.37f-.61f*s));
                const float motion=(.69f+.31f*s)*(1.f-.36f*s);
                const float gain=opacity*clamp(r/width)*motion*veil;
                hdr[i]+=color*(core+glow)*gain;
            }
            else{
                // Small clods have a tumbling, irregular silhouette and a sun-facing edge.
                const float u=tiltX*q.x-tiltY*q.y;
                const float w=tiltY*q.x+tiltX*q.y;
                const float silhouette=std::max(std::abs(w)*.924f+std::abs(u)*.284f,
                                                std::abs(u)*1.28f-.146f*w);
                const float coverage=sm(1.f,.23f,silhouette);
                const float alpha=strength*coverage*veil;
                Vec material=color*clamp(1.07f-.41f*q.x-.216f*q.y,.29f,1.71f);
                hdr[i]=mix(hdr[i],setW(material,1.f),alpha);
            }
        }
    }

    void fragments(bool hot,int count,Random& rng){
        const float time=sim.time;
        const bool dirt=cfg.event==Event::Dust;
        for(int j=0;j<count;++j){
            const auto& parent=sim.ejecta[(j*19+3)%sim.ejecta.size()];
            const bool grouped=rng()<.581f;
            const float start=grouped?parent.start+rng(-.006f,.041f):rng(.002f,.123f);
            const float drag=hot?rng(4.44f,10.36f):rng(3.21f,9.81f);
            Vec dir;
            if(grouped){
                dir=unit(unit(parent.velocity)+xyz(rng.sample())*rng(.039f,.337f));
            }
            else{
                const float yaw=rng(-pi,pi);
                const float elevation=rng(.046f,1.398f);
                dir=xyz(std::cos(yaw)*std::cos(elevation),std::sin(yaw)*std::cos(elevation),std::sin(elevation));
            }
            dir.z=std::abs(dir.z);
            const float reach=std::min(.456f/std::max(.563f,std::abs(dir.x)),
                                       rng(hot?.319f:.174f,hot?.712f:.649f));
            const Vec launch=centered(rng,.018f)+xyz(0,0,rng(.022f,.071f));
            const Vec velocity=dir*(reach*drag);
            const float gravity=hot?rng(.512f,1.199f):rng(.914f,1.843f);
            const float life=hot?rng(.193f,.683f):rng(.417f,1.132f);
            const float shutter=hot?rng(.0089f,.027f):rng(.0041f,.0086f);
            const float radius=cfg.side*(hot?mix(.00052f,.00231f,sq(rng())):mix(.00083f,.00528f,sq(sq(rng()))));
            const float luminance=hot?rng(1.84f,9.96f):rng(.0051f,.052f);
            const float spin=rng(-pi,pi)+time*rng(-69.f,69.f);
            const float age=time-start;
            const float q=age/life;
            if(q<0.f||q>1.f)continue;
            auto at=[&](float t){
                return launch+velocity*((1.f-std::exp(-drag*t))/drag)-xyz(0,0,.5f*gravity*t*t);
            };
            const Vec p=at(age);
            const Vec tail=at(std::max(0.f,age-shutter));
            if(p.z<.002f||p.z>.798f||std::abs(p.x)>.471f)continue;
            const float env=sm(.0f,.031f,q)*sm(1.f,.646f,q);
            if(hot){
                const float temperature=std::max(0.f,1.f-q);
                const Vec color=xyz(1.f,.089f+.41f*temperature,.013f+.134f*sq(temperature));
                const float gain=luminance*env*(.247f+.753f*temperature);
                mark(tail,p,radius,gain,color,true,spin);
            }
            else{
                const float heat=dirt?0.f:.089f*sm(.513f,.057f,time);
                const Vec color=xyz(1.f,.83f,.61f)*luminance+xyz(1.f,.184f,.043f)*heat;
                mark(tail,p,radius,.976f*env,color,false,spin);
            }
        }
    }
    static inline Vec centered(Random& r,float width){
        return xyz(r.sample())*width;
    }

    void fireflies(Random& rng){
        const float time=sim.time;
        // Brief, dim particles entrained in the rolling hot gases.
        for(int j=0;j<96;++j){
            const float start=rng(.093f,.627f);
            const float life=rng(.152f,.693f);
            const float dt=time-start;
            const Vec origin=xyz(rng(-.246f,.243f),rng(-.273f,-.161f),rng(.037f,.294f));
            const Vec v=xyz(origin.x*rng(-.52f,1.09f),rng(-.221f,.148f),rng(.131f,.513f));
            const float ph=rng(0.f,tau);
            const float rad=cfg.side*rng(.00063f,.001449f);
            const float strength=rng(.37f,2.77f);
            if(dt<0.f||dt>life)continue;
            auto pos=[&](float t){
                return origin+v*t+xyz(.017f*std::sin(ph+t*9.f),.01f*std::sin(ph+t*3.1f),.013f*std::sin(ph+t*12.11f));
            };
            const float q=dt/life;
            const float env=sm(.0f,.167f,q)*sm(1.f,.369f,q);
            mark(pos(dt-.018f),pos(dt),rad,env*strength,xyz(1.f,.168f,.016f),true,ph);
        }
    }

public:
    Debris(const Config& cfg,const Plume& sim,std::vector<Vec>& hdr,const std::vector<Layer>& layers):
        cfg(cfg),sim(sim),hdr(hdr),layers(layers),sn(std::sin(cfg.tilt)),cs(std::cos(cfg.tilt)){}
    void cinders(){
        Random rng(cfg.seed+5291u);
        for(int i=0;i<27;++i){
            const float age=std::fmod(sim.time*.75f+rng(),1.f);
            const float life=rng(.263f,.679f);
            const float x=rng(-.221f,.182f);
            const float vx=rng(-.14f,.22f);
            const float vy=rng(-.088f,.061f);
            const float z=rng(.021f,.216f);
            const float end=rng(.491f,.811f);
            const float radius=cfg.side*rng(.00091f,.00237f);
            const float hot=rng(.87f,2.77f);
            if(age>life)continue;
            const float q=age/life;
            auto at=[&](float t){
                return xyz(x+vx*t+.027f*std::sin(4.761f*t+i),-.216f+vy*t,mix(z,end,t));
            };
            const float power=sm(.0f,.196f,q)*sm(1.f,.354f,q)*hot;
            mark(at(q-.022f),at(q),radius,power,xyz(1.f,.139f,.008f),true,1.f);
        }
    }

    void draw(){
        Random grit(cfg.seed+7619u);
        Random light(cfg.seed+8321u);
        const bool dust=cfg.event==Event::Dust;
        if(sim.time<1.38f)fragments(false,dust?427:251,grit);
        if(!dust&&sim.time<1.37f){
            fragments(true,119,light);
            fireflies(light);
        }
    }
};

// Soft scatter around intense pixels. The radius is specified in sprite units.
inline void scatter(std::vector<Vec>& hdr,int side,float radius,float gain,float threshold){
    if(gain<.0001f)return;
    const int taps=std::max(1,int(radius*side));
    std::vector<Vec> a(hdr.size()),b(hdr.size());
    for(size_t i=0;i<a.size();++i){
        Vec q=xyz(hdr[i]);
        const float energy=max3(q);
        const float factor=clamp((energy-threshold)/std::max(.0001f,energy));
        a[i]=q*(factor*clamp(3.8f/std::max(.0001f,energy)));
    }
    // Three successive box pairs approximate the optical point spread function.
    for(int pass=0;pass<3;++pass){
        for(int axis=0;axis<2;++axis){
            const int stride=axis?side:1;
            const int base=axis?1:side;
            parallel(0,side,[&](int row){
                int first=base*row;
                Vec sum{};
                for(int i=0;i<taps;++i)sum+=a[first+i*stride];
                for(int k=0;k<side;++k){
                    if(k+taps<side)sum+=a[first+(k+taps)*stride];
                    if(k-taps>0)sum-=a[first+(k-taps-1)*stride];
                    b[first+k*stride]=sum*(1.f/(2*taps+1));
                }
            });
            a.swap(b);
        }
    }
    for(size_t i=0;i<a.size();++i)hdr[i]+=vmax(Vec{},a[i])*gain;
}
