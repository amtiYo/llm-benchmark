#pragma once
#include "volume.hpp"

// Heat, soot and a slower-burning tracer occupy the fourth components.
// The other components are velocity and two advected rest positions.
struct State{
    std::vector<Vec> flow,rest0,rest1;
    explicit State(int cells):flow(cells),rest0(cells),rest1(cells){}
};

class Source{
    Grid g;
    std::vector<Vec> volume;
public:
    Source(const Turbulence& noise,int seed):g(66),volume(g.size){
        Random rng(seed+13);
        struct Lobe{Vec center;float radius,heat;};
        std::vector<Lobe> clouds;
        for(int j=0;j<21;++j){
            const float a=j*2.40219f+rng(-.36f,.36f);
            const float z=rng(-.59f,1.f);
            const float r=std::sqrt(1.f-z*z);
            const Vec c=xyz(r*std::cos(a),r*std::sin(a),z)*rng(.329f,.579f);
            clouds.push_back({c,rng(.198f,.357f),rng(-.31f,.29f)});
        }
        clouds.push_back({xyz(-.551f,.031f,-.176f),.269f,-.213f});
        clouds.push_back({xyz(-.389f,-.256f,.264f),.327f,.159f});
        clouds.push_back({xyz(-.362f,-.392f,-.268f),.277f,.138f});
        clouds.push_back({xyz(.578f,-.159f,.099f),.289f,.021f});
        clouds.push_back({xyz(.631f,-.292f,-.217f),.202f,-.249f});
        clouds.push_back({xyz(.348f,-.424f,.227f),.227f,-.326f});
        clouds.push_back({xyz(.137f,-.516f,.281f),.269f,-.259f});
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                Vec p=(g.world(x,y,z)-xyz(0,0,.5f))*2.f;
                const Vec r=noise.spun(p*.792f);
                const Vec t=noise.at(p*.511f+xyz(.3f,.6f,.2f));
                p+=xyz(t)*.052f;
                const float d=len(p);
                float body=.476f-d;
                float temp=.138f;
                for(auto& c:clouds){
                    const float b=c.radius-len(p-c.center);
                    temp=mix(temp,c.heat,sm(-.112f,.112f,b-body));
                    body=softmax(body,b,.117f);
                }
                body+=.051f*r.w;
                const float skin=sm(-.072f,.071f,body);
                const float hot=sm(.63f,.12f,d);
                const float T=.856f+.295f*t.y+.274f*r.z+temp+.149f*hot;
                const float D=.863f+.32f*t.x+.26f*r.w;
                const float F=.714f+.31f*t.z+.29f*r.y+.31f*hot;
                volume[g.at(x,y,z)]=Vec{T*skin,D*skin,F*skin,skin};
            }
        });
    }
    inline Vec at(Vec p)const{
        return g.sample(volume,g.index(p*.5f+xyz(0,0,.5f)));
    }
};

// A trail follows a relatively heavy piece of ejecta. Deposits inherit only a
// fraction of its velocity. The flow then carries and curls each plume.
struct Ejecta{
    Vec origin,velocity;
    float start,drag,gravity,radius,lifetime,density,heat;
    inline Vec center(float t)const{
        const float u=std::max(0.f,t-start);
        return origin+velocity*((1.f-std::exp(-drag*u))/drag)-xyz(0,0,.5f*gravity*u*u);
    }
    inline Vec speed(float t)const{
        const float u=std::max(0.f,t-start);
        return velocity*std::exp(-drag*u)-xyz(0,0,gravity*u);
    }
};
class Plume{
    const Config& cfg;
    const Turbulence& noise;
    Source source;
    int phaseIndex=0;
    float phase=0.f;

    void init(){
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const Vec p=g.world(x,y,z);
                current.rest0[i]=p;
                current.rest1[i]=p+xyz(.71f,.22f,-.37f);
            }
        });
        Random rng(cfg.seed+89u);
        const bool dirt=cfg.event==Event::Dust;
        const int pieces=dirt?18:13;
        for(int j=0;j<pieces;++j){
            const float side=j%2?pi:0.f;
            const float u=float(j)/pieces;
            const float a=side+rng(-.528f,.324f)+.17f*std::sin(j*3.1f);
            const float b=.168f+u*1.218f+rng(-.179f,.073f);
            const Vec dir=xyz(std::cos(a)*std::cos(b),std::sin(a)*std::cos(b),std::sin(b));
            const float drag=dirt?rng(5.9f,10.7f):rng(6.7f,9.93f);
            const float reach=std::min(.449f/std::max(.576f,std::abs(dir.x)),
                                       dirt?rng(.303f,.579f):rng(.438f,.612f));
            const float launch=cfg.event==Event::Dust?.013f:.024f;
            ejecta.push_back({xyz(0,0,launch),dir*(drag*reach),rng(.002f,.048f),drag,
                            rng(.517f,1.16f),rng(.0143f,.0251f),rng(.237f,.427f),rng(.671f,1.263f),
                            cfg.event==Event::Dust?0.f:rng(.0f,.186f)});
        }
    }

    // Midpoint backtracing followed by a limited MacCormack correction.
    // The local departure stencil limits transported scalar extrema.
    void transport(float dt){
        const float cellDt=dt*g.n;
        const State& a=current;
        State& b=temp;
        const float diffusion=cfg.event==Event::Flame?.845f:.887f;
        const float restMix=cfg.event==Event::Flame?.521f:.397f;
        const float fireDecay=std::exp(-dt*(cfg.event==Event::Flame?2.45f:1.14f));
        const float smokeDecay=std::exp(-dt*(cfg.event==Event::Flame?2.19f:.59f));
        const float fuelDecay=std::exp(-dt*(cfg.event==Event::Flame?2.59f:1.49f));
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const Vec p=xyz(x,y,z);
                const Vec v=a.flow[i];
                const Vec mid=g.sample(a.flow,p-v*(cellDt*.5f));
                const Tap t=g.tap(p-mid*cellDt);
                b.flow[i]=g.sample(a.flow,t);
                b.rest0[i]=g.sample(a.rest0,t);
                b.rest1[i]=g.sample(a.rest1,t);
                const Vec th=g.minmax(a.flow,t);
                const Vec sh=g.minmax(a.rest0,t);
                work[i]=Vec{th.x,th.y,sh.x,sh.y};
            }
        });
        const float expand=sm(.105f,.425f,time);
        const float drag=column(cfg.event)?1.52f:cfg.event==Event::Flame?2.18f:mix(8.61f,2.13f,expand);
        const float preserve=std::exp(-dt*drag);
        const float floorHeight=g.dx*.762f;
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const Vec p=xyz(x,y,z);
                const Vec prev=a.flow[i];
                const Tap t=g.tap(p+prev*cellDt);
                Vec v=b.flow[i]+.5f*(prev-g.sample(b.flow,t));
                Vec s=b.rest0[i]+.5f*restMix*(a.rest0[i]-g.sample(b.rest0,t));
                Vec f=b.rest1[i]+.5f*restMix*(a.rest1[i]-g.sample(b.rest1,t));
                Vec bounds=work[i];
                v=mix(b.flow[i],v,.468f);
                const float hv=clamp(b.flow[i].w+.5f*diffusion*(prev.w-g.sample(b.flow,t).w),bounds.x,bounds.y);
                const float ds=clamp(b.rest0[i].w+.5f*diffusion*(a.rest0[i].w-g.sample(b.rest0,t).w),bounds.z,bounds.w);
                v*=preserve;
                const float fuel=clamp(f.w*fuelDecay,0.f,1.63f);
                const float heat=std::max(0.f,hv*fireDecay+dt*(.341f*std::max(0.f,fuel-hv*.35f)-.091f*sm(.421f,.091f,ds)));
                const float smoke=std::max(0.f,ds*smokeDecay+dt*(.126f*fuel-.009f));
                f.w=fuel;s.w=smoke;v.w=heat;
                if(z==0)v.z=std::max(v.z,0.f);
                s.z=std::max(s.z,floorHeight);
                current.flow[i]=v;
                current.rest0[i]=s;
                current.rest1[i]=f;
            }
        });
    }

    void phaseStep(float dt){
        // Alternate resets keep the rest map well conditioned. The refreshed
        // map is invisible at its reset instant.
        const float rate=cfg.event==Event::Flame?6.24f:mix(9.4f,3.54f,sm(.095f,.407f,time));
        phase+=dt*rate;
        const int idx=int(phase);
        if(idx!=phaseIndex){
            phaseIndex=idx;
            const int layer=(idx&1)?0:1;
            const Vec offset=xyz(rand01(5*idx+8),rand01(5*idx+11),rand01(5*idx+12));
            auto& field=layer==0?current.rest0:current.rest1;
            parallel(0,g.h,[&](int z){
                for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                    const int i=g.at(x,y,z);
                    field[i]=setW(g.world(x,y,z)+offset,field[i].w);
                }
            });
        }
        restBlend=.5f-.5f*std::cos(pi*phase);
    }

    void chimney(float dt){
        const bool marker=cfg.event==Event::Signal;
        const float width=marker?.062f:.109f;
        const float lift=marker?1.029f:.881f;
        const float pace=1.f-std::exp(-dt*53.f);
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const Vec p=g.world(x,y,z);
                Vec v=current.flow[i];
                float density=current.rest0[i].w;
                const float activity=sm(.002f,.148f,density);
                const bool emit=p.z<.138f&&len2(p)<.121f;
                pressureGoal[i]=0.f;
                if(!emit&&activity<.0001f)continue;
                const Vec n=noise.at(p*1.617f-xyz(.116f*time,.254f*time,.837f*time));
                const Vec m=noise.spun(p*.63f+xyz(.137f*time,-.07f*time,-.291f*time));
                const float wind=sm(.081f,.42f,p.z);
                const float clock=time-1.446f*p.z;
                const float pulse=std::sin(7.573f*clock)+.471f*std::cos(10.633f*clock+13.41f*p.x);
                const float curl=.106f*std::cos(9.476f*clock+6.97f*p.x);
                v+=dt*activity*(xyz(.069f+.137f*wind+curl,.019f,.199f+.774f*v.w+.561f*density+.143f*pulse)
                              +xyz(n)*.826f+xyz(m)*.243f);
                if(emit){
                    const float radius=std::sqrt(p.x*p.x*1.126f+p.y*p.y)+width*.184f*n.w;
                    const float s=sm(.128f,.021f,p.z)*sm(width,width*.34f,radius);
                    const float packet=clamp(.893f+.236f*n.y+.163f*m.z+.226f*pulse,.357f,1.39f);
                    const Vec flow=xyz(.179f*n.x+.127f*std::sin(clock*6.166f),.133f*n.y,lift*packet+.093f);
                    v+=xyz(flow-v)*(pace*s);
                    v.w+=std::max(0.f,packet*.87f-v.w)*pace*s;
                    density+=std::max(0.f,packet*(marker?1.269f:1.027f)-density)*pace*s;
                    pressureGoal[i]=g.dx*s*packet*(marker?2.16f:1.637f);
                }
                current.flow[i]=v;
                current.rest0[i].w=density;
            }
        });
    }

    void forces(float dt){
        if(column(cfg.event)){chimney(dt);return;}
        const bool fire=cfg.event==Event::Flame;
        const bool earth=cfg.event==Event::Dust;
        const float f=1.f-std::exp(-13.61f*time);
        const float startSpeed=13.61f*(1.f-f);
        const float size=.058f+.243f*f;
        const Vec center=xyz(.023f*f,-.013f*f,.039f+.104f*f);
        const Vec drift=xyz(.023f,-.013f,.104f)*startSpeed;
        const float pulseTime=sm(.259f,.122f,time);
        const float inv=1.f/size;
        const float expansion=.243f*startSpeed*inv;
        const float hot=1.441f-.499f*sm(.015f,.176f,time);
        const float swirl=sm(.021f,.112f,time)*sm(.541f,.223f,time);
        const float inflow=1.f-std::exp(-dt*86.f);
        const float up=fire?3.4f:1.141f;
        const Vec gust=xyz(.042f,.027f,0)*sm(.177f,.618f,time);
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                const Vec p=g.world(x,y,z);
                Vec v=current.flow[i];
                Vec d=current.rest0[i];
                Vec q=current.rest1[i];
                float target=0.f;
                const float active=sm(.002f,.237f,d.w+v.w);
                if(active>.001f){
                    const float rise=up*v.w+(fire?.45f:.196f)*d.w;
                    v+=dt*(xyz(0.f,0.f,rise)+gust*active);
                    const Vec t=noise.at(p*1.86f-xyz(.061f*time,.117f*time,.891f*time));
                    v+=xyz(t)*(active*dt*(fire?1.73f:.632f));
                }
                if(!fire&&!earth&&pulseTime>.0001f){
                    const Vec r=(p-center)*inv*xyz(.806f,.937f,1.221f);
                    if(len2(r)<1.02f){
                        const Vec cloud=source.at(r);
                        const float shell=sm(.989f,.492f,len(r));
                        const float a=cloud.w*pulseTime;
                        const float boost=inflow*pulseTime;
                        const Vec t=noise.spun(r*.747f-xyz(0,0,time*.63f));
                        const Vec goal=drift+(p-center)*expansion+xyz(t)*(.384f+.392f*startSpeed*.1f);
                        v+=xyz(goal-v)*(boost*shell*.831f);
                        v.w+=std::max(0.f,cloud.x*hot-v.w)*boost;
                        d.w+=std::max(0.f,cloud.y-d.w)*boost;
                        q.w+=std::max(0.f,cloud.z-q.w)*boost;
                        target=expansion*(1.71f*shell+.71f*a)*pulseTime;
                    }
                }
                if(!fire&&!earth&&swirl>0.f&&active>.0001f){
                    const Vec r=p-center;
                    const float rad=std::sqrt(r.x*r.x+r.y*r.y+.00001f);
                    const float axis=.193f+.025f*swirl;
                    const float dz=r.z-.027f;
                    const float drive=swirl*active*dt*18.36f*pulse((rad-axis)*7.58f)*pulse(dz*6.79f);
                    v+=xyz(r.x*dz/rad,r.y*dz/rad,axis-rad)*drive;
                }
                if(!fire&&!earth&&time<.417f)secondary(p,dt,v,d,q,target);
                if(fire)flameSource(p,dt,v,d,q,target);
                if(earth)dustSource(p,dt,v,d,q,target);
                current.flow[i]=v;current.rest0[i]=d;current.rest1[i]=q;
                pressureGoal[i]=target*g.dx;
            }
        });
        if(!fire)deposit(dt);
    }

    // Staggered pockets disrupt the leading edge and entrain soot into separate rolls.
    void secondary(Vec p,float dt,Vec& v,Vec& d,Vec& q,float& target)const{
        struct Pocket{
            float start,duration;
            Vec end;
            float radius,temp;
        };
        static const Pocket lobes[]={
            {.033f,.199f,xyz(-.184f,-.103f,.249f),.117f,.871f},
            {.059f,.242f,xyz(.207f,-.098f,.114f),.121f,.72f},
            {.111f,.276f,xyz(.086f,.013f,.322f),.106f,.669f},
            {.151f,.241f,xyz(-.163f,-.154f,.137f),.084f,1.012f}
        };
        if(p.z>.471f||p.y>.22f||p.y<-.31f)return;
        for(int j=0;j<4;++j){
            const auto& l=lobes[j];
            const float u=(time-l.start)/l.duration;
            if(u<=0.f||u>=1.f)continue;
            const Vec begin=xyz(.019f,-.082f,.095f);
            const float f=1.f-sq(1.f-u);
            const Vec center=mix(begin,l.end,f);
            const Vec r=p-center;
            const float radius=l.radius*(.53f+.47f*f);
            if(len2(r)>1.73f*radius*radius)continue;
            const Vec n=noise.at(r*(.517f/radius)+xyz(j*.31f,.218f,time*1.651f));
            const float mask=sm(1.154f,.46f,len(r)/radius+.214f*n.w)*sm(0.f,.261f,u)*sm(1.f,.687f,u);
            const Vec drive=(l.end-begin)*((1.f-u)*1.71f/l.duration)+r*(2.14f*(1.f-u))+xyz(n)*.381f;
            const float a=mask*(1.f-std::exp(-dt*38.1f));
            v+=xyz(drive-v)*a;
            v.w+=a*(l.temp+.253f*n.y-v.w);
            d.w+=a*(1.021f+.211f*n.x-d.w);
            q.w+=a*(.773f+.16f*n.z-q.w);
            target+=mask*3.71f;
        }
    }

    void flameSource(Vec p,float dt,Vec& v,Vec& d,Vec& q,float& target)const{
        if(p.z>.147f||len2(p)>.145f)return;
        // A broad burning pool with independently pulsing regions of hotter gas.
        const Vec n=noise.at(p*2.613f-xyz(time*.073f,time*.187f,time*.62f));
        const Vec w=noise.spun(p*1.117f+xyz(-.31f*time,.24f*time,.382f*time));
        const float h=sm(.118f,.019f,p.z);
        const float ring=len(p*xyz(1.f,1.261f,.731f));
        const float outer=sm(.271f,.118f,ring+.047f*n.y);
        float jet=0.f;
        for(int i=0;i<5;++i){
            const float a=2.364f*i+(7.51f+1.714f*i)*time;
            const float cx=.084f*(i-2)+.016f*std::sin(a);
            const float cy=.067f*std::sin(2.348f*i+1.591f)+.024f*std::cos(.791f*a);
            const float shape=std::exp(-sq((p.x-cx)*13.62f)-sq((p.y-cy)*10.13f));
            const float flow=.781f+.231f*std::sin(a)+.246f*std::cos(.617f*a);
            jet=softmax(jet,shape*flow,.161f);
        }
        const float impulse=clamp(.476f+.396f*jet+.285f*w.z+.231f*n.x,.13f,1.09f);
        const float strength=(1.f-std::exp(-dt*86.f))*h*outer;
        const Vec goal=xyz(.351f*n.x+.097f*w.y,.359f*n.y,.213f+.79f*impulse+.229f*jet);
        v+=xyz(goal-v)*strength;
        v.w+=std::max(0.f,1.347f*impulse-v.w)*strength;
        d.w+=std::max(0.f,impulse-d.w)*strength;
        q.w+=std::max(0.f,impulse-q.w)*strength;
        target=h*outer*impulse*2.67f;
    }

    void dustSource(Vec p,float dt,Vec& v,Vec& d,Vec& q,float& target)const{
        (void)q;
        if(time>.148f||len2(p)>.092f)return;
        const float f=1.f-std::exp(-21.f*time);
        const Vec r=(p-xyz(0,0,.061f*f))*xyz(1.f,1.f,1.3f);
        const Vec n=noise.spun(p*3.4f);
        const float s=.052f+.146f*f;
        const float mask=sm(1.f,.37f,len(r)/s+.17f*n.z)*sm(.148f,.061f,time);
        const float boost=mask*(1.f-std::exp(-dt*131.f));
        const Vec goal=unit(r+xyz(0,0,.079f))*((1.f-f)*2.71f)+xyz(n)*.762f;
        v+=xyz(goal-v)*boost;
        d.w+=std::max(0.f,1.029f+.372f*n.w-d.w)*boost;
        target=mask*(1.f-f)*37.f;
    }

    void deposit(float dt){
        for(const auto& e:ejecta){
            if(time<e.start||time>e.start+e.lifetime)continue;
            const float u=(time-e.start)/e.lifetime;
            const Vec a=e.center(time-dt);
            const Vec b=e.center(time);
            const Vec ab=b-a;
            const float inv=1.f/(len2(ab)+1.e-9f);
            const float radius=std::max(.71f*g.dx,e.radius*(1.f-.53f*u));
            const Vec mn=g.index(vmin(a,b)-splat(1.7f*radius));
            const Vec mx=g.index(vmax(a,b)+splat(1.7f*radius));
            const Vec v=e.speed(time)*.179f;
            for(int z=std::max(0,(int)mn.z);z<=std::min(g.h-1,(int)mx.z+1);++z)
            for(int y=std::max(0,(int)mn.y);y<=std::min(g.n-1,(int)mx.y+1);++y)
            for(int x=std::max(0,(int)mn.x);x<=std::min(g.n-1,(int)mx.x+1);++x){
                const int i=g.at(x,y,z);
                const Vec p=g.world(x,y,z);
                const Vec dr=p-(a+ab*clamp(dot(p-a,ab)*inv));
                const float alpha=sm(1.61f,.07f,len(dr)/radius)*sm(1.f,.43f,u);
                current.flow[i]+=xyz(v-current.flow[i])*(.479f*alpha);
                current.flow[i].w=std::max(current.flow[i].w,e.heat*alpha);
                current.rest0[i].w=std::max(current.rest0[i].w,e.density*alpha);
            }
        }
    }

    void project(float dt){
        auto& v=current.flow;
        const int ny=g.n,nz=g.n2;
        const float vort=dt*(column(cfg.event)?16.13f:cfg.event==Event::Flame?11.2f:15.91f);
        parallel(0,g.h,[&](int z){
            for(int y=0;y<g.n;++y)for(int x=0;x<g.n;++x){
                const int i=g.at(x,y,z);
                if(x==0||x==g.n-1||y==0||y==g.n-1||z==g.h-1){work[i]=Vec{};continue;}
                const Vec a=v[i+1]-v[i-1];
                const Vec b=v[i+ny]-v[i-ny];
                const Vec c=v[i+nz]-v[i-(z?nz:0)];
                const Vec curl=.5f*xyz(b.z-c.y,c.x-a.z,a.y-b.x);
                work[i]=setW(curl,len(curl));
            }
        });
        parallel(0,g.h-1,[&](int z){
            for(int y=1;y<g.n-1;++y)for(int x=1;x<g.n-1;++x){
                const int i=g.at(x,y,z);
                const Vec grad=xyz(work[i+1].w-work[i-1].w,work[i+ny].w-work[i-ny].w,work[i+nz].w-work[i-(z?nz:0)].w);
                v[i]+=cross(unit(grad),work[i])*vort;
            }
        });
        parallel(0,g.h-1,[&](int z){
            for(int y=1;y<g.n-1;++y)for(int x=1;x<g.n-1;++x){
                const int i=g.at(x,y,z);
                const float div=(v[i+1].x-v[i-1].x)+(v[i+ny].y-v[i-ny].y)+(v[i+nz].z-(z?v[i-nz].z:-v[i].z));
                pressureGoal[i]=.5f*div-pressureGoal[i];
                pressureA[i]*=.718f;
            }
        });
        // Reverse the pointer roles instead of moving a whole pressure field.
        float* a=pressureA.data();float* b=pressureB.data();
        const int iterations=cfg.n>104?16:12;
        for(int pass=0;pass<iterations;++pass){
            parallel(0,g.h-1,[&](int z){
                const int zback=z?nz:0;
                for(int y=1;y<g.n-1;++y){
                    const int base=g.at(0,y,z);
                    for(int i=base+1;i<base+g.n-1;++i){
                        b[i]=(a[i-1]+a[i+1]+a[i-ny]+a[i+ny]+a[i-zback]+a[i+nz]-pressureGoal[i])*(1.f/6.f);
                    }
                }
            });
            std::swap(a,b);
        }
        parallel(0,g.h-1,[&](int z){
            for(int y=1;y<g.n-1;++y)for(int x=1;x<g.n-1;++x){
                const int i=g.at(x,y,z);
                v[i]-=.5f*xyz(a[i+1]-a[i-1],a[i+ny]-a[i-ny],a[i+nz]-a[i-(z?nz:0)]);
                if(z==0)v[i].z=std::max(0.f,v[i].z);
                const float speed2=len2(v[i]);
                const float limit=column(cfg.event)?1.147f:cfg.event==Event::Flame?1.69f:(.747f+3.99f*std::exp(-time*9.39f));
                if(speed2>limit*limit)v[i]=setW(v[i]*(limit/std::sqrt(speed2)),v[i].w);
                const int edge=std::min({x,y,g.n-1-x,g.n-1-y,g.h-1-z});
                if(edge<4){
                    const float mask=sm(0.f,4.f,float(edge));
                    v[i]*=mask;
                    current.rest0[i].w*=mask;
                    current.rest1[i].w*=mask;
                }
            }
        });
    }

public:
    Grid g;
    State current,temp;
    std::vector<Vec> work;
    std::vector<float> pressureGoal,pressureA,pressureB;
    std::vector<Ejecta> ejecta;
    float time=0.f;
    float restBlend=0.f;
    Plume(const Config& cfg,const Turbulence& noise):
        cfg(cfg),noise(noise),source(noise,cfg.seed),
        g(cfg.n,int(cfg.n*.914f)),
        current(g.size),temp(g.size),work(g.size),
        pressureGoal(g.size),pressureA(g.size),pressureB(g.size){init();}
    void advance(float dest){
        while(dest-time>1.e-5f){
            const bool fire=cfg.event==Event::Flame;
            float limit=fire?.0215f:mix(.0092f,.028f,sm(.039f,.305f,time));
            const int steps=std::max(1,int(std::ceil((dest-time)/limit)));
            const float dt=(dest-time)/float(steps);
            transport(dt);
            time+=dt;
            phaseStep(dt);
            forces(dt);
            project(dt);
        }
    }
};
