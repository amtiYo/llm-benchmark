#pragma once
#include "grit.hpp"

struct Pixel{
    uint8_t r=0,g=0,b=0,a=0;
};
inline float srgb(float v){
    return v<=.0031308f?v*12.92f:1.055f*std::pow(v,1.f/2.4f)-.055f;
}
inline uint8_t byte(float v){return uint8_t(clamp(v)*255.f+.5f);}
inline Pixel quantize(Vec color,float alphaScale){
    // Linear premultiplied samples become straight-alpha sRGB after tone mapping.
    const float alpha=clamp(std::max(color.w,1.f-std::exp(-.411f*max3(color))));
    const uint8_t a=byte(alpha*alphaScale);
    if(a==0)return Pixel{};
    Vec c=xyz(color)/std::max(.0001f,alpha);
    auto encode=[](float x){return byte(srgb(1.f-std::exp(-std::max(0.f,x))));};
    return Pixel{encode(c.x),encode(c.y),encode(c.z),a};
}
inline Vec incandescence(float t){
    // Continuous controls over the progression from dull red to a white core.
    const float x=clamp((t-.074f)*1.029f,0.f,1.81f);
    const float x2=x*x,x3=x2*x,x5=x3*x2;
    return xyz(10.47f*x3*std::sqrt(x),2.13f*x5,.294f*x5*x2);
}

class Shade{
    const Config& cfg;
    const Turbulence& noise;
    Plume& sim;
    const Grid& g;
    const float cs,sn;
    const bool flame,earth;
    const float time;
    const int block,nb;
    std::vector<uint8_t> occupied;
    const float smokeTime,ring,ringWidth;
    const float mistStrength;

    inline int brick(int x,int y,int z)const{return x+nb*(y+nb*z);}
    void occupancy(){
        for(int z=0;z<g.h;++z)for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
            int i=g.at(x,y,z);
            if(sim.work[i].x+sim.work[i].y>.018f)occupied[brick(x/block+1,y/block+1,z/block+1)]=1;
        }
        // One neighboring block reserves room for displacement by fine turbulence.
        auto active=occupied;
        for(int z=1;z<nb-1;++z)for(int y=1;y<nb-1;++y)for(int x=1;x<nb-1;++x){
            if(!active[brick(x,y,z)])continue;
            for(int j=-1;j<2;++j)for(int k=-1;k<2;++k)for(int l=-1;l<2;++l)occupied[brick(x+j,y+k,z+l)]=1;
        }
    }

    // Deep shadow maps from the key light and the sky, followed by short-range
    // radiative transfer from incandescent gas to the surrounding cold smoke.
    void lighting(){
        auto& optical=sim.temp.flow;
        auto& light=sim.temp.rest0;
        auto& energy=sim.pressureGoal;
        auto& bounce=sim.pressureB;
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const float t=column(cfg.event)?0.f:sim.current.flow[i].w;
                const float d=sim.current.rest0[i].w;
                const float sigma=(d*(1.f-.743f*sm(.17f,.68f,t))*68.f*smokeTime+t*9.f)*g.dx;
                const float e=sq(sq(clamp(t,0.f,1.22f)))*1.34f;
                optical[i]=Vec{t,d,std::exp(-sigma),e};
                light[i]=Vec{1,1,0,0};
                energy[i]=e;
                bounce[i]=0.f;
            }
        });
        for(int z=g.h-2;z>=0;--z){
            for(int y=1;y<g.n-1;++y)for(int x=1;x<g.n-1;++x){
                const int i=g.at(x,y,z);
                const int j=i+g.n2;
                const float sun=mix(mix(light[j].x,light[j-1].x,.72f),mix(light[j-g.n].x,light[j-g.n-1].x,.72f),.426f);
                const float sky=.336f*light[j].y+.166f*(light[j-1].y+light[j+1].y+light[j-g.n].y+light[j+g.n].y);
                const float a=optical[i].z;
                light[i].x=sun*a;
                light[i].y=sky*(.644f+.356f*a);
            }
        }
        if(!earth&&!column(cfg.event)){
            const int passes=g.n<108?10:16;
            float* a=energy.data();
            float* b=bounce.data();
            for(int pass=0;pass<passes;++pass){
                parallel(0,g.h-1,[&](int z){
                    const int back=z?g.n2:0;
                    for(int y=1;y<g.n-1;++y){
                        const int s=g.at(0,y,z);
                        for(int i=s+1;i<s+g.n-1;++i){
                            const float incoming=(a[i+1]+a[i-1]+a[i+g.n]+a[i-g.n]+a[i+g.n2]+a[i-back])*(1.f/6.f);
                            b[i]=incoming*(.794f+.139f*optical[i].z)+.196f*optical[i].w;
                        }
                    }
                });
                std::swap(a,b);
            }
        }
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const float occ=cfg.event==Event::Signal?
                    (.298f+.463f*light[i].y+.891f*light[i].x):
                    (.0083f+.034f*light[i].y+.191f*light[i].x);
                sim.work[i]=Vec{optical[i].x,optical[i].y,occ,energy[i]};
            }
        });
        occupancy();
    }

    inline void atPoint(Vec p,Vec index,bool inCloud,Vec& energy,float& sigma)const{
        const float basis=sim.restBlend;
        if(inCloud){
            const Tap stencil=g.tap(index);
            const Vec a=g.sample(sim.current.rest0,stencil);
            const Vec b=g.sample(sim.current.rest1,stencil);
            const Vec n0=noise.at(a*3.666f);
            const Vec n1=noise.spun(b*3.666f);
            const Vec n=mix(n0,n1,basis);
            const Vec m=mix(noise.spun(a*8.371f),noise.at(b*8.371f),basis);
            const float scale=1.f+.295f*4.f*basis*(1.f-basis);
            const float broad=column(cfg.event)?.013f+.022f*sm(.07f,.73f,p.z):.0228f;
            Vec curl=(n*broad+m*.0067f)*scale;
            if(column(cfg.event)){
                const Vec swell=mix(noise.spun(a*1.418f),noise.at(b*1.418f),basis);
                curl+=swell*(.049f*sm(.011f,.379f,p.z));
            }
            const Vec sample=g.sample(sim.work,index+xyz(curl)*float(g.n));
            const float plume=column(cfg.event)?
                sm(.451f,.318f,std::abs(p.x))*sm(.856f,.566f,p.z+.087f*n.x+.037f*m.z):
                sm(.484f,.392f,std::abs(p.x))*sm(.862f,.684f,p.z);
            const float quench=flame?sm(.832f,.532f,p.z+.091f*n.z+.053f*m.y):1.f;
            const float raw=sample.x*plume*quench,soot=sample.y*plume*quench;
            const float erosion=(n.w*.121f+m.w*.073f)*scale;
            const float d=std::max(0.f,soot-.028f+sm(.012f,.211f,soot)*erosion);
            const float t=std::max(0.f,raw+sm(.071f,.279f,raw)*(erosion*.711f+.079f*n.z));
            const float flameDepth=44.81f*clamp(t*1.436f)*sm(.186f,.682f,t);
            if(column(cfg.event)){
                if(d<.001f)return;
                const bool marker=cfg.event==Event::Signal;
                const float coefficient=marker?53.7f:49.6f;
                const Vec offset=g.sample(sim.work,index+(xyz(curl)+xyz(-.022f,-.013f,.031f))*float(g.n));
                const float rim=clamp(1.017f+(soot-offset.y)*1.64f,.519f,1.66f);
                const float edge=clamp(1.012f-.157f*n.z-.184f*erosion,.571f,1.41f);
                const float shade=sample.z*edge*rim;
                const Vec color=marker?splat(shade+.081f):xyz(1.049f,1.017f,.992f)*shade+xyz(.001f,.002f,.003f);
                const float thickness=coefficient*d*sm(.0f,.029f,p.z);
                energy+=color*thickness;
                sigma+=thickness;
                return;
            }
            const float sootDepth=73.73f*d*(1.f-.973f*sm(.20f,.698f,t))*smokeTime;
            if(sootDepth+flameDepth>.0001f){
                const Vec toward=xyz(-.719f,-.423f,1.f);
                const Vec offset=g.sample(sim.work,index+(xyz(curl)+toward*.018f)*float(g.n));
                const float rim=clamp(.963f+(soot-offset.y)*1.167f,.531f,1.51f);
                const float shade=sample.z*rim*(earth?.91f:.894f)*clamp(.984f-.167f*n.z-.272f*erosion,.587f,1.37f);
                const float ambient=sample.w*(.53f+.47f*sm(.062f,.449f,t));
                Vec smoke=(earth?xyz(1.75f,1.174f,.753f):xyz(1.08f,.958f,.86f))*shade;
                smoke+=xyz(.0003f,.0014f,.0029f)+xyz(1.68f,.367f,.068f)*ambient;
                Vec fire=incandescence(flame?std::min(t*1.021f,1.282f):t);
                if(flame)fire*=xyz(1.11f,1.142f,.442f);
                fire+=xyz(.78f,.116f,.024f)*ambient;
                sigma+=flameDepth+sootDepth;
                energy+=fire*flameDepth+smoke*sootDepth;
            }
        }
        if(mistStrength>0.f&&p.z<.159f){
            const float r=std::sqrt(p.x*p.x+p.y*p.y);
            if(r>ring+ringWidth*2.7f||r<ring-ringWidth*3.4f)return;
            const Vec dir=xyz(p.x,p.y,0.f)/std::max(.005f,r);
            const Vec advect=p-dir*(.769f*ring)-xyz(0,0,.074f*time);
            const Vec n=noise.at(advect*3.794f);
            const Vec m=noise.spun(advect*1.691f+dir*.371f);
            const float h=.026f+.044f*sm(.074f,.517f,time)+.021f*sm(.53f,1.13f,time);
            const float shift=(r-ring+.033f*m.y+.019f*n.w)/ringWidth;
            const float z=(p.z+.014f*n.y-.015f*m.x)/h;
            const float shape=pulse(shift*.898f)*pulse(z*1.08f);
            const float dens=std::max(0.f,shape*(.773f+.56f*n.z+.795f*m.w)-.048f);
            const float dustDepth=mistStrength*dens;
            const float warm=earth?0.f:sm(.527f,.069f,time)*sm(.37f,.156f,r);
            const float daylight=clamp(.11f+z*.095f-n.z*.043f,.049f,.302f);
            const Vec dust=xyz(1.291f,.893f,.593f)*daylight+xyz(.451f,.122f,.026f)*warm;
            sigma+=dustDepth;
            energy+=dust*dustDepth;
        }
    }

    Vec march(int x,int y,float ox,float oy,float jitter,Layer& layer)const{
        const float u=(x+ox)/cfg.side-.5f;
        const float zscreen=cfg.pivot-(y+oy)/cfg.side;
        if(zscreen<-.143f||zscreen>.939f||std::abs(u)>.49f)return Vec{};
        const float dy=.709f*g.dx*cs/cfg.quality;
        const float ds=dy/cs;
        Vec value{};
        float trans=1.f;
        const float start=-.491f+jitter*dy;
        const int ix=std::max(0,int((u+.5f)*g.n))/block+1;
        for(float depth=start;depth<.491f;){
            const float h=(zscreen-sn*depth)/cs;
            if(h<0.f)break;
            if(h>g.h*g.dx-.003f){depth+=dy*2.f;continue;}
            const int by=int((depth+.5f)*g.n)/block+1;
            const int bz=int(h*g.n)/block+1;
            const bool inCloud=occupied[brick(ix,by,bz)];
            const bool low=mistStrength>.001f&&h<.159f;
            if(!inCloud&&!low){depth+=dy*2.f;continue;}
            const Vec p=xyz(u,depth,h);
            Vec energy{};float sigma=0.f;
            atPoint(p,g.index(p),inCloud,energy,sigma);
            if(sigma>.0001f){
                const float pass=std::exp(-sigma*ds);
                value+=energy*((1.f-pass)*trans/sigma);
                trans*=pass;
                if(trans<.811f)layer.nearDepth=std::min(layer.nearDepth,depth);
                if(trans<.266f)layer.deepDepth=std::min(layer.deepDepth,depth);
                if(trans<.0017f)break;
            }
            depth+=dy;
        }
        value.w=1.f-trans;
        return value;
    }

public:
    Shade(const Config& cfg,const Turbulence& noise,Plume& sim):
        cfg(cfg),noise(noise),sim(sim),g(sim.g),cs(std::cos(cfg.tilt)),sn(std::sin(cfg.tilt)),
        flame(cfg.event==Event::Flame),earth(cfg.event==Event::Dust),time(sim.time),
        block(std::max(3,(g.n+15)/16)),nb((g.n+block-1)/block+2),occupied(nb*nb*nb),
        smokeTime(column(cfg.event)?.717f:flame?.047f:(earth?1.f:mix(.412f,1.f,sm(.084f,.41f,time)))*(1.f-.72f*sm(1.165f,2.689f,time))),
        ring(.057f+.261f*(1.f-std::exp(-6.19f*time))),ringWidth(.021f+.039f*sm(.051f,.437f,time)),
        mistStrength((flame||column(cfg.event))?0.f:31.6f*sm(.027f,.126f,time)*sm(1.168f,.184f,time))
    {}
    std::vector<Vec> render(){
        lighting();
        std::vector<Vec> result(cfg.side*cfg.side);
        std::vector<Layer> layers(result.size());
        parallel(0,cfg.side,[&](int y){
            for(int x=0;x<cfg.side;++x){
                const int i=x+y*cfg.side;
                Vec value{};
                const float jitter=rand01(i+12311u);
                for(int sample=0;sample<cfg.aa;++sample){
                    const float ox=cfg.aa==1?.5f:std::fmod(.241f+sample*.5117f,1.f);
                    const float oy=cfg.aa==1?.5f:std::fmod(.719f+sample*.327f,1.f);
                    value+=march(x,y,ox,oy,std::fmod(jitter+.618f*sample,1.f),layers[i]);
                }
                result[i]=value/float(cfg.aa);
            }
        });
        if(column(cfg.event))return result;
        if(!flame)Debris(cfg,sim,result,layers).draw();
        else Debris(cfg,sim,result,layers).cinders();
        if(!earth){
            const float flash=flame?0.f:sm(.213f,.011f,time);
            if(flash>0.f){
                for(int y=0;y<cfg.side;++y)for(int x=0;x<cfg.side;++x){
                    const float u=(x+.5f)/cfg.side-.5f;
                    const float h=cfg.pivot-(y+.5f)/cfg.side;
                    const float pool=std::exp(-sq(u*5.736f)-sq((h-.078f)*9.49f));
                    result[x+y*cfg.side]+=xyz(.731f,.324f,.092f)*(pool*flash);
                }
            }
            scatter(result,cfg.side,.017f,flame?.034f:(.043f+.109f*flash)*sm(1.01f,.56f,time),.63f);
        }
        return result;
    }

    std::vector<Pixel> finish(const std::vector<Vec>& hdr)const{
        std::vector<Pixel> pixels(cfg.side*cfg.side);
        const float tail=(flame||column(cfg.event))?1.f:(earth?sm(1.361f,.718f,time):sm(2.679f,1.818f,time));
        parallel(0,cfg.side,[&](int y){
            for(int x=0;x<cfg.side;++x){
                const int i=x+y*cfg.side;
                const float margin=float(std::min(std::min(x,y),std::min(cfg.side-1-x,cfg.side-1-y)))/cfg.side;
                pixels[i]=quantize(hdr[i],tail*sm(.023f,.069f,margin));
            }
        });
        return pixels;
    }
};
