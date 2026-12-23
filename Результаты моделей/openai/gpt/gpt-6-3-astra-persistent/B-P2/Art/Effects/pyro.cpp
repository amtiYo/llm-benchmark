#include "shade.hpp"

int main(int argc,char** argv){
    Config cfg;
    for(int i=1;i<argc;++i){
        std::string flag=argv[i];
        if(i+1==argc){std::fprintf(stderr,"Missing value %s\n",argv[i]);return 2;}
        std::string arg=argv[++i];
        if(flag=="--grid")cfg.n=std::stoi(arg);
        else if(flag=="--size")cfg.side=std::stoi(arg);
        else if(flag=="--stride")cfg.stride=std::stoi(arg);
        else if(flag=="--start")cfg.start=std::stoi(arg);
        else if(flag=="--end")cfg.end=std::stoi(arg);
        else if(flag=="--aa")cfg.aa=std::stoi(arg);
        else if(flag=="--pre")cfg.pre=std::stoi(arg);
        else if(flag=="--fps")cfg.fps=std::stof(arg);
        else if(flag=="--quality")cfg.quality=std::stof(arg);
        else if(flag=="--workers")workers=std::clamp(std::stoi(arg),1,3);
        else if(flag=="--folder")cfg.folder=arg;
        else if(flag=="--seed")cfg.seed=std::stoi(arg);
        else if(flag=="--event"){
            if(arg=="flame"){cfg.event=Event::Flame;cfg.pivot=.898f;cfg.tilt=.115f;}
            else if(arg=="dust"){cfg.event=Event::Dust;cfg.pivot=.749f;cfg.tilt=.17f;}
            else if(arg=="smoke"||arg=="signal"){
                cfg.event=arg=="smoke"?Event::Smoke:Event::Signal;
                cfg.pivot=.90f;cfg.tilt=.088f;cfg.fps=16.f;
            }
        }
        else {std::fprintf(stderr,"Unknown flag %s\n",flag.c_str());return 2;}
    }
    const double begin=seconds();
    std::filesystem::create_directories(cfg.folder);
    const Turbulence noise(cfg.seed);
    Plume sim(cfg,noise);
    const double mb=double(sim.g.size)*(7*sizeof(Vec)+3*sizeof(float))/(1024.*1024.)+32.;
    std::printf("grid=%d side=%d storage=%.1f MiB init=%.2fs\n",cfg.n,cfg.side,mb,seconds()-begin);
    std::fflush(stdout);
    double physics=0.,draw=0.;
    for(int i=-cfg.pre;i<cfg.end;++i){
        double start=seconds();
        sim.advance((i+cfg.pre+.486f)/cfg.fps);
        physics+=seconds()-start;
        if(i<cfg.start||(i-cfg.start)%cfg.stride!=0)continue;
        start=seconds();
        Shade sh(cfg,noise,sim);
        auto hdr=sh.render();
        auto pixels=sh.finish(hdr);
        draw+=seconds()-start;
        char path[512];
        std::snprintf(path,sizeof path,"%s/%03d.rgba",cfg.folder.c_str(),i);
        FILE* file=std::fopen(path,"wb");
        if(!file){std::perror(path);return 3;}
        if(std::fwrite(pixels.data(),sizeof(Pixel),pixels.size(),file)!=pixels.size())return 4;
        std::fclose(file);
        std::printf("%3d  %.4fs   render=%.3fs   total=%.2fs   solver=%.2fs   light+march=%.2fs\n",i,sim.time,seconds()-start,seconds()-begin,physics,draw);
        std::fflush(stdout);
    }
    return 0;
}
