// Standalone pose, mesh and collision checks for SuitLedge.h.
#define RIPTIDE_POSE_VEHICLES
#include "SuitLedge.h"
#include "Bench.hpp"
#include <sstream>

namespace
{
T observer(const FLedge& e,const string& mode,double yaw,double pitch)
{
    auto path=LedgePath(e);
    if(mode=="fp")return T(FRotator(pitch+path.Pitch*path.Focus,yaw,path.Roll),path.Eye);
    V at=path.Eye;
    const auto motion=Traverse::FMove(e);
    if(mode=="side") at={motion.Hips.X,e.bRight?-3.11:3.11,motion.Hips.Z+.39};
    if(mode=="three")at={motion.Hips.X-1.91,-2.61,motion.Hips.Z+.89};
    if(mode=="front")at={motion.Hips.X+1.79,-2.33,motion.Hips.Z+1.086};
    if(mode=="over") at={-.1,-.06,2.77};
    if(mode=="detail") at={-.868,-1.244,.359};
    auto target=motion.Hips+V(0.,0.,.004);
    if(mode=="detail")target=V(0.,-.17,.057);
    if(mode=="over")target=V(0.,0.,0.);
    return T((target-at).Rotation(),at);
}

T project(const T& eye)
{
    T m;
    m.x={eye.x.X,eye.y.X,eye.z.X};
    m.y={eye.x.Y,eye.y.Y,eye.z.Y};
    m.z={eye.x.Z,eye.y.Z,eye.z.Z};
    m.p=-m.TransformVector(eye.p);
    return m*T(FRotator::ZeroRotator,V::ZeroVector,V(1./.352));
}

Rig actor(const FLedge& e,const T& eye,const FView& view,bool first,int variant=0,double distance=2.)
{
    Rig rig;
    auto emit=[&](const TCHAR* name,const T& t){rig.append(name,t);};
    if(first)
        rig.outlet=LedgeView(e,view,eye,emit);
    else
    {
        FRunner person;person.Variant=variant;person.Time=view.Time;person.Gear=view.Gear;
        person.Distance=distance;person.Speed=3.;
        LedgePilot(e,person,emit);
    }
    return rig;
}

void image(int argc,char** argv)
{
    auto parameter=[&](int i,double def){return argc<=i?def:std::atof(argv[i]);};
    string mode=argv[1];
    FLedge e;
    e.Progress=parameter(2,.25);e.Rise=parameter(3,1.15);e.Depth=parameter(4,.0);e.Drop=parameter(5,.0);
    e.Approach=parameter(6,.56);e.Advance=parameter(7,.64);e.bRight=parameter(8,1.)!=0.;
    const T eye=observer(e,mode,parameter(9,.0),parameter(10,.0));
    const bool first=mode=="fp";
    FView v;v.Time=4.889+LedgeDuration(e)*e.Progress;v.Gear=int(parameter(11,0));v.Level=1;
    v.Reserve=125;v.Charge=.7;v.Shield=.72;v.Health=.8;v.Fov=parameter(12,first?95.:56.);
    v.Aspect=parameter(13,1.6);
    auto rig=actor(e,eye,v,first,int(parameter(15,1)),parameter(16,2.));
    const int width=int(parameter(14,480));
    rig.append("ledge_panel",T(FRotator::ZeroRotator,V::ZeroVector,V(e.Depth>.0?e.Depth:2.5,1.,std::max(e.Rise,e.Drop))));
    rig.append("ledge_landing",T(V(-3.,.0,-e.Rise)));
    if(e.Depth>.0)rig.append("ledge_landing",T(V(e.Depth,.0,-e.Drop)));
    if(width>0)
    {
        const auto projection=project(eye);
        for(auto& part:rig.parts)part.t=part.t*projection;
        proof(rig,v,width);
        return;
    }
    auto pos=[](V p){std::cout<<'['<<p.X<<','<<p.Y<<','<<p.Z<<']';};
    std::cout<<std::setprecision(10)<<"{\"eye\":";pos(eye.p);std::cout<<",\"look\":";pos(eye.p+eye.x);
    std::cout<<",\"fov\":"<<v.Fov<<",\"objects\":";
    rig.json(std::cout);std::cout<<"}\n";
}
struct Issue {double depth=-1.; V at; FLedge e;};

struct Group
{
    std::map<string,Issue> issues;
    int samples=0,contacts=0,boots=0,clear=0,views=0,reads=0;
    double worst=0.,maxFlex=0.,minSight=1.,maxStep=0.;
    void diagnostic(string key,double depth,V at,FLedge e)
    {
        if(depth>issues[key].depth)issues[key]={depth,at,e};
    }

    static double gap(V p,FLedge e)
    {
        const double far=e.Depth>0.?e.Depth:100.;
        return std::max({std::min({p.X,far-p.X,-p.Z}),std::min(-p.X,-p.Z-e.Rise),std::min(p.X-far,-p.Z-e.Drop)});
    }

    static void sweep()
    {
        constexpr int count=420;
        double minHead=10.,fast=0.,tight=10.,shortest=20.,longest=0.;
        int paths=0;
        for(double h:{.6,.9,1.32,1.62,1.85,2.1})for(double a:{.343,.63,.92})
        for(double b:{.44,.64,1.05})for(double d:{.0,.14,.56,1.1})for(double z:{.0,.48,1.,1.35})
        {
            if(d==.0 && z>0.)continue;
            FLedge e{0.,h,a,b,d,z};
            const double length=LedgeDuration(e);
            shortest=std::min(shortest,length);longest=std::max(longest,length);
            auto prev=LedgePath(e);
            const V start(-a,0.,-h),end(d+b,0.,-z),offset(0.,0.,1.61);
            assert((prev.Feet-start).Size()<1.e-7 && (prev.Eye-start-offset).Size()<1.e-7);
            for(int i=1;i<=count;++i)
            {
                e.Progress=double(i)/count;
                auto p=LedgePath(e);
                fast=std::max(fast,(p.Eye-prev.Eye).Size()*(count/length));
                if(p.Feet.Z<.0)assert(p.Feet.X<=-.343 || p.Feet.X>=d+.343);
                minHead=std::min(minHead,p.Eye.Z-p.Feet.Z);
                tight=std::min(tight,std::max(std::max(-p.Eye.X,d>0.?p.Eye.X-d:-1.),p.Eye.Z));
                assert(p.Stow>=0.&&p.Stow<=1.&&p.Focus>=0.&&p.Focus<=1.);
                prev=p;
            }
            assert((prev.Feet-end).Size()<1.e-7 && (prev.Eye-end-offset).Size()<1.e-7);
            ++paths;
        }
        assert(tight>.175 && minHead>.207 && fast<11.);
        std::cout<<paths<<" routes, "<<count*paths<<" steps, minimum eye clearance "<<tight<<" m, peak eye speed "<<fast
                 <<" m/s, duration "<<shortest<<" to "<<longest<<" s\n";
    }

    void mark(const FLedge& e,const Part& part, bool first)
    {
        const auto& [name,m,t]=part;
        const double far=e.Depth>0.?e.Depth:100.;
        const bool right=name.ends_with("_r");
        const bool lead=right==e.bRight;
        const bool hand=name.starts_with("suit_ledge_");
        const bool loaded=hand && e.Progress>=(lead?.17:.225) &&
                     e.Progress<=(lead?(e.Depth>0.?.347:.384):(e.Depth>0.?.414:.473));
        const auto center=t.TransformPosition((m->lower+m->upper)*.5);
        const auto extents=(m->upper-m->lower)*.5;
        auto absolute=[](V a){return V(std::abs(a.X),std::abs(a.Y),std::abs(a.Z));};
        const auto extent=absolute(t.x)*extents.X+absolute(t.y)*extents.Y+absolute(t.z)*extents.Z;
        const auto lower=center-extent,upper=center+extent;
        if(!loaded && (lower.Z>.0 || (lower.X>=far &&lower.Z>-e.Drop) ||
                                     (upper.X<=.0&&lower.Z>-e.Rise)))return;
        double deepest=-10.;
        V collision;
        for(const auto& vert:m->vertices)
        {
            const auto p=t.TransformPosition(vert.point());
            const double overlap=gap(p,e);
            if(overlap>deepest){deepest=overlap;collision=p;}
        }
        if(loaded)
        {
            const V socket=(right?e.Right:e.Left);
            const V touch=t.TransformPosition({.110,.0,-.045});
            assert(std::hypot(touch.X-socket.X,touch.Y-socket.Y)<1.e-6);
            assert(std::abs(touch.Z-socket.Z)<.00051);
            if(deepest<-.0035)diagnostic("raised_"+name,-deepest,t.p,e);
            ++contacts;
        }
        const bool shoe=name.starts_with("suit_fp_boot");
        if(shoe && e.Depth==0. && lead && e.Progress>=.64 && e.Progress<=.756)
        {
            if(std::abs(deepest)>.001)diagnostic("sole_"+name,std::abs(deepest),collision,e);
            ++boots;
        }
        if(deepest>(hand?.003:.004))diagnostic((first?"FP ":"TP ")+name,deepest,collision,e);
        worst=std::max(worst,deepest);
    }

    void test(const FLedge& e,bool first,int variant,double distance,int gear=0,double width=95,double aspect=1.6,
             double yaw=.0,double pitch=.0,bool measure=true)
    {
        FView view;view.Gear=gear;view.Level=1;view.Time=1.278+e.Progress*LedgeDuration(e);view.Fov=width;view.Aspect=aspect;
        const T eye=observer(e,"fp",yaw,pitch);
        Rig pose=actor(e,eye,view,first,variant,distance);
        const auto projection=project(eye);
        const double fov=std::tan(width*FMath::Radian*.5);
        ++samples;
        if(first)++views;
        for(const auto& part:pose.parts)
        {
            const auto& [name,m,t]=part;
            const auto nearModel=t*projection;
            if(first)
            {
                if(crosses({name,m,nearModel},Near*fov,view.Aspect))diagnostic("near_"+name,.1,t.p,e);
                if(name=="suit_arm_l"||name=="suit_arm_r")maxFlex=std::max(maxFlex,t.x.Size());
                if(e.Progress==.25 && yaw==.0 && pitch==.0 && name.starts_with("suit_ledge_"))
                {
                    int on=0;
                    for(const auto& v:m->vertices)
                    {
                        const V p=nearModel.TransformPosition(v.point());
                        on+=p.X>Near&&std::max(std::abs(p.Y),aspect*std::abs(p.Z))<fov*p.X;
                    }
                    const double ratio=double(on)/m->vertices.size();
                    if(ratio<.03)diagnostic("unseen_"+name,1.-ratio,t.p,e);
                    minSight=std::min(minSight,ratio);
                    ++reads;
                }
            }
            if(measure)mark(e,part,first);
        }
    }

    void continuity(const FLedge& edge,int variant,bool first)
    {
        Rig previous;
        for(int i=0;i<=420;++i)
        {
            auto e=edge;e.Progress=double(i)/420.;e.bRight=!variant;
            if(first && (e.Progress<.085||e.Progress>.82))continue;
            FView v;v.Time=e.Progress;
            const T eye=observer(e,"fp",0.,0.);
            auto pose=actor(e,eye,v,first,variant);
            if(previous.parts.size()==pose.parts.size())
            for(size_t j=0;j<pose.parts.size();++j)
            {
                if(previous.parts[j].name!=pose.parts[j].name)continue;
                const T a=previous.parts[j].t,b=pose.parts[j].t;
                const double trace=(a.x.GetSafeNormal()|b.x.GetSafeNormal())+(a.y.GetSafeNormal()|b.y.GetSafeNormal())
                                  +(a.z.GetSafeNormal()|b.z.GetSafeNormal());
                const double angle=std::acos(std::clamp(.5*(trace-1.),-1.,1.))*57.29577951308232;
                if(angle>12.)diagnostic("turn_"+pose.parts[j].name,angle,b.p,e);
                maxStep=std::max(maxStep,angle);
                ++clear;
            }
            previous=std::move(pose);
        }
    }

    int run()
    {
        sweep();
        int n=0;
        for(const FLedge& base:{FLedge{0.,.6,.343,.44},FLedge{0.,.82,.56,.64},FLedge{0.,1.24,.56,.65},
                     FLedge{0.,1.6,.92,1.05},FLedge{0.,1.79,.343,.44},FLedge{0.,2.1,.343,.44},
                     FLedge{0.,2.1,.92,1.05},FLedge{0.,2.1,.56,.64},
                     FLedge{0.,.64,.343,.44,.14,1.35},FLedge{0.,1.1,.56,.64,.59,1.04},
                     FLedge{0.,.6,.47,.68,.65,.6},FLedge{0.,1.46,.425,.56,1.1,.77},
                     FLedge{0.,2.1,.343,.44,1.1,1.35},FLedge{0.,2.1,.92,1.05,.14,.0}})
        for(int variant:{0,1})
        {
            ++n;
            auto edge=base;edge.bRight=!variant;
            if(variant){edge.Left={.052,-.267,.0};edge.Right={.094,.343,.0};}
            continuity(edge,variant,true);
            continuity(edge,variant,false);
            for(int i=0;i<=80;++i)
            {
                auto e=edge;e.Progress=i/80.;
                test(e,true,variant,2.,2,111.,1.6);
                for(int gear=0;gear<5;++gear)test(e,false,variant,2.,gear);
                if(i%4==0)
                {
                    test(e,false,6,36.,0);
                    for(double aspect:{1.6,16./9.,21./9.})
                    {
                        test(e,true,variant,2.,n%5,78.,aspect,.0,.0,false);
                        test(e,true,variant,2.,n%5,95.,aspect,24.,-17.,false);
                        test(e,true,variant,2.,n%5,111.,aspect,-39.,22.,false);
                    }
                }
            }
        }
        // Deterministic subframe coverage between the explicit contact keys.
        unsigned int seed=197311u;
        auto sample=[&](double lo,double hi)
        {
            seed=1664525u*seed+1013904223u;
            return lo+(hi-lo)*(seed/4294967296.);
        };
        for(int i=0;i<5600;++i)
        {
            const bool vault=i%2==0;
            FLedge e{sample(0.,1.),sample(.6,2.1),sample(.343,.92),sample(.44,1.05),
                     vault?sample(.14,1.1):0.,vault?sample(.0,1.35):.0};
            e.Left={sample(.05,.101),-sample(.259,.348),.0};
            e.Right={sample(.05,.101),sample(.259,.348),.0};
            e.bRight=(i&2)!=0;
            const double yaw=sample(-42.,42.);
            const double pitch=sample(-32.,26.);
            test(e,true,i%8,2.,i%5,sample(78.,111.),sample(1.6,2.34),yaw,pitch);
            test(e,false,i%8,(i%3==0)?32.:2.,i%5);
        }
        assert(maxFlex<1.05 && contacts>0 && boots>0 && reads>0);
        std::cout<<samples<<" rigs, "<<views<<" camera passes, "<<contacts<<" planted palms, "<<boots
                 <<" boot holds, deepest lip contact "<<worst*1000.<<" mm\n"
                 <<reads<<" glove visibility samples, minimum visible vertex fraction "<<100.*minSight<<"%, maximum sleeve scale "<<maxFlex<<"\n"
                 <<clear<<" joint intervals, maximum angle "<<maxStep<<" degrees per 1/420 cycle\n";
        for(const auto& [key,err]:issues)
        {
            auto [value,q,e]=err;
            std::cout<<std::fixed<<std::setprecision(4)<<key<<" "<<value<<" at "<<e.Progress<<(e.bRight?" R ":" L ")
                     <<e.Rise<<" "<<e.Approach<<" "<<e.Advance<<" "<<e.Depth<<" "<<e.Drop<<" ("
                     <<q.X<<" "<<q.Y<<" "<<q.Z<<")\n";
        }
        return issues.empty()?0:1;
    }
};
} // namespace

int main(int argc,char** argv)
{
    if(argc>1)image(argc,argv);
    else return Group{}.run();
    return 0;
}

