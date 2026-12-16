// Virtual camera bench for the foreground rig. See Tools/Suits/First.md.
#include "Bench.hpp"

FView action(int k,string mode,double a,double width=95.,double aspect=1.6,int level=1,int count=-1,int reserve=120)
{
    FView v;
    v.Gear=k;v.Level=level;v.Aspect=aspect;
    double elapsed=a;
    const int key=std::max(k,0);
    const int c=capacity[key];
    v.Charge=double(count<0?c-(k==0?7:1):count)/c;
    if(mode=="recharge"||mode=="short")
    {
        v.Recharge=a; elapsed=a*duration[key]; v.Charge=double(count<0?1:count)/c;
        if(mode=="short") reserve=std::max(1,c/3);
    }
    v.RechargeTarget=std::min(1.,v.Charge+double(reserve)/c);
    if(mode=="inspect"||mode=="cancel")
    {
        v.Inspect=mode=="cancel"?.464+.058*a:a;
        if(mode=="cancel")v.InspectWeight=1.-a;
        elapsed=v.Inspect*2.45;
    }
    if(mode=="aim") v.Aim=a;
    if(mode=="swap") v.Swap=1.-a;
    if(mode=="slide") v.Slide=.78*(1.-a);
    if(mode=="charging" || mode=="fire" || mode=="burst" || mode=="zoom")
    {
        v.Aim=mode=="zoom"?1.:0.;
        elapsed=a*period[key];
        if(mode=="burst")elapsed*=6.;
        const double age=mode=="burst"?std::fmod(elapsed,period[key]):elapsed;
        if(mode=="burst")v.Charge=double(std::max(0,c-1-int(elapsed/period[key])))/c;
        v.Kick=std::exp(-15.*age);
        if(mode=="charging") v.Recharge=age/duration[key];
        v.ShotAge=age;
    }
    if(mode=="catch") v.ReturnAge=.24*a;
    if(mode=="pulse") v.Pulse=1.-a;
    if(mode=="aid") { v.Aid=a; elapsed=a*2.12; }
    if(mode=="ladder") { v.Climb=a; v.LadderTop=2.4-4.1*a; }
    if(mode=="reach") { v.Interact=a; v.ReachPitch=-12.; v.ReachDistance=1.2; }
    if(mode=="sprint"||mode=="walk"||mode=="swim")
    {
        v.Movement=1.; v.Run=mode=="sprint"; v.Wet=mode=="swim";
        v.Stride=6.28318530718*a; elapsed=a*.55;
    }
    if(mode=="land") { v.Landing=1.-a; v.Movement=.62; }
    if(mode=="float") { v.Air=1.; v.Canopy=a; }
    if(mode=="heave") { v.SwayYaw=7.-14.*a; v.SwayPitch=7.-14.*a; }
    if(mode=="empty") { v.Charge=0.; reserve=0; }
    v.Reserve=reserve;
    v.Health=.84f; v.Shield=.56f;
    v.Time=7.21+elapsed;
    v.Fov=width-(k==2?53.:27.)*v.Aim+v.Run*5.2+v.Kick*.56;
    return v;
}

int number(const Rig& frame,const FView& v,bool secondary)
{
    int place=1,total=0;
    for(const auto& part:frame.parts)
    {
        if(part.name.starts_with("suit_loop_digit"))
        {
            if(!secondary)return part.name.back()-'0';
            continue;
        }
        if(!part.name.starts_with("suit_value"))continue;
        if(v.Gear==2 && std::abs(part.t.x.Size()-.445)<1.e-5)continue;
        if((part.t.x.Size()<.7)!=secondary)continue;
        const int n=part.name=="suit_value_low"?0:part.name.back()-'0';
        assert(n>=0 && n<=9);
        total+=place*n;place*=10;
    }
    return place==1?-1:total;
}

void registers()
{
    int panels=0;
    for(int k=0;k<5;++k)
    {
        const int c=capacity[k];
        for(int count=0;count<=c;++count)
        for(int reserve:{0,1,7,60,225,300})
        {
            auto v=action(k,"idle",0.,95.,1.6,1,count,reserve);
            int before=count;
            for(int j=0;j<=96;++j)
            {
                v.Recharge=j/96.f;
                const Rig rig(v);
                const int shown=number(rig,v,false),spare=number(rig,v,true);
                assert(shown>=before && shown<=std::min(c,count+reserve));
                if(v.Recharge<.3f)assert(shown==count);
                if(v.Recharge>.8f)assert(shown==std::min(c,count+reserve));
                assert(shown+spare==count+reserve);
                if(k<4)
                {
                    if(shown==0)rig.get("suit_cell_empty");
                    else if(k!=2)rig.get("suit_indicator");
                }
                before=shown;
                ++panels;
            }
        }
        const auto v=action(k,"idle",0.,95.,1.6,0,c,-1);
        assert(number(Rig(v),v,true)==-1);
    }
    std::cout<<panels<<" display, partial recharge and reserve checks passed\n";
}

void coincident(V a,V b)
{
    assert((a-b).Size()<1.e-7);
}

void fingers()
{
    int contacts=0,poses=0;
    for(int k=0;k<4;++k)
    {
        const string pod=k==3?"suit_vortex_pod":string(Detail::Instrument(k,1));
        for(int i=0;i<=400;++i)
        {
            FView v=action(k,"inspect",i/400.);
            const Rig pose(v);
            const auto body=pose.get(Detail::Instrument(k,0));
            const auto rear=pose.get("suit_grip_r");
            coincident(rear.p,body.TransformPosition({-.062,.065,-.099}));
            coincident(pose.outlet,body.TransformPosition(Detail::Outlet(k)));
            int contact=0;
            for(const auto& part:pose.parts)
            {
                if(part.name!="suit_probe_l")continue;
                const auto& proximal=pose.get("suit_probe_index");
                const auto& pad=pose.get("suit_probe_tip");
                const V base(.084,.028,.032),joint(.117,.024,.037);
                coincident(part.t.TransformPosition(base),proximal.TransformPosition(base));
                coincident(proximal.TransformPosition(joint),pad.TransformPosition(joint));
                if(Detail::FGesture(v).Check(v,k)>.99999999)
                {
                    const V bead=k%2==0?V(.0083,.021,0.):V(.0093,0.,0.);
                    coincident(pad.TransformPosition({.172,.028,.0465}),pose.get(pod).TransformPosition(bead));
                    ++contact;
                }
            }
            if(Detail::FGesture(v).Check(v,k)>.99999999)assert(contact==1);
            contacts+=contact;
            v=action(k,"recharge",.182+.48*i/400.);
            const Rig service(v);
            const auto& hand=service.get("suit_charge_l");
            const auto& capsule=service.get(pod);
            coincident(hand.TransformPosition({.080,.067,.0}),capsule.p);
            if(v.Recharge>.32 && v.Recharge<.56)
                coincident(capsule.TransformPosition({-.083,.0,.0}),service.get("suit_flux").TransformPosition({.1,.0,.0}));
            ++poses;
        }
    }
    assert(contacts>100);
    std::cout<<poses<<" sets of grip, probe hinge and pod transfers passed, "<<contacts<<" hub contacts\n";
}

void wrist()
{
    int count=0;
    for(int k=-1;k<=4;++k)
    for(float level:{0.f,.19f,.43f,.74f,1.f})
    for(const string mode:{"idle","recharge","reach","inspect","slide","ladder","swim","pulse","float"})
    {
        if(k==-1 && mode=="recharge")continue;
        auto v=action(k,mode,.421);
        v.Health=level;
        v.Shield=1.f-level;
        const Rig rig(v);
        int hp=0,guard=0;
        for(const auto& p:rig.parts)
        {
            const bool isHp=p.name=="suit_watch_hp"||p.name=="suit_watch_low";
            if(!isHp && p.name!="suit_watch_shield")continue;
            const auto& sleeve=rig.get("suit_arm_l");
            const V at=isHp?V(-.07853122,-.01658667,.05736598):V(-.06345817,-.01621043,.05501449);
            coincident(p.t.p,sleeve.TransformPosition(at));
            assert(std::abs(p.t.y.Size()/sleeve.y.Size()-(isHp?v.Health:v.Shield))<.0001);
            if(isHp) { ++hp;assert((p.name=="suit_watch_low")==bool(v.Health<=.25)); }
            else ++guard;
        }
        assert(hp==int(v.Health>.004) && guard==int(v.Shield>.004));
        ++count;
    }
    for(int i=0;i<=36;++i)
    {
        const auto v=action(0,"aid",.345+.021*i/36.);
        const Rig rig(v);
        coincident(rig.get("suit_tap_r").TransformPosition({.172,-.031,.047}),
                   rig.get("suit_aid").TransformPosition({.003,.005,.002}));
        for(const auto& p:rig.parts)assert(!p.name.starts_with("suit_watch_"));
    }
    std::cout<<count<<" wrist computer states and 37 patch contacts passed\n";
}

struct Audit
{
    int samples=0;
    double open=1.;
    std::map<string,int> failures;
    void inspect(const FView& v, const string& mode)
    {
        Rig pose(v);
        ++samples;
        const double span=std::tan(v.Fov*FMath::Radian*.5);
        for(const auto& piece:pose.parts)
        {
            const auto& [name,m,t]=piece;
            if(crosses(piece,span*Near,v.Aspect))++failures["near-face-"+name];
            const bool sleeve=name.starts_with("suit_arm");
            const bool readout=(name.starts_with("suit_value")||name.starts_with("suit_loop_digit"))
                              && (mode=="aim" || mode=="fire" || mode=="zoom")
                              && (v.Gear!=2 || (v.Aim>.3f ? std::abs(t.x.Size()-.445)<1.e-5 : true));
            bool near=false,tail=false,crop=false;
            for(const auto& vertex:m->vertices)
            {
                const V local=vertex.point();
                const V p=t.TransformPosition(local);
                if(p.X<0.)continue;
                const double x=std::max(std::abs(p.Y),v.Aspect*std::abs(p.Z));
                if(p.X<Near && x<span*Near) near=true;
                if(readout && x>span*p.X) crop=true;
                if(sleeve&&local.X<-.474 && x<span*p.X)tail=true;
                if(v.Aim==1.f && v.Kick==0.)open=std::min(open,std::hypot(p.Y,p.Z)/(span*p.X));
            }
            if(near)++failures["clip-"+name];
            if(crop)++failures["digit-gear-"+std::to_string(v.Gear)];
            if(tail)++failures["tail-"+name];
        }
    }
};

int main(int argc,char** argv)
{
    if(argc>1)
    {
        if(argc<4 || std::atoi(argv[1]) < -1 || std::atoi(argv[1]) > 4)
        {
            std::cerr << "Provide gear (-1 to 4), action and phase\n";
            return 2;
        }
        const auto v=action(std::atoi(argv[1]),argv[2],std::atof(argv[3]),argc>4?std::atof(argv[4]):95.,
                    argc>5?std::atof(argv[5]):1.6,argc>6?std::atoi(argv[6]):1,argc>7?std::atoi(argv[7]):-1,argc>8?std::atoi(argv[8]):120);
        const Rig rig(v);
        if(argc>9&&std::atoi(argv[9])>0)proof(rig,v,std::atoi(argv[9]));
        else
        {
            std::cout<<"{\"eye\":[0,0,0],\"look\":[1,0,0],\"fov\":"<<v.Fov<<",\"objects\":";
            rig.json(std::cout); std::cout<<"}\n";
        }
        return 0;
    }
    registers();
    fingers();
    wrist();
    int total=0,issues=0;
    for(const string mode:{"aim","swap","inspect","cancel","recharge","short","fire","zoom","charging","pulse","reach",
                           "slide","sprint","walk","aid","ladder","land","heave","float","swim","catch"})
    {
        Audit audit;
        for(int k=0;k<5;++k)
        {
            if(mode=="catch" && k!=4) continue;
            if((mode=="ladder"||mode=="aid"||mode=="swim"||mode=="float") && k>0)continue;
            for(double fov:{78.,95.,111.})
            for(double aspect:{1.6,16./9.,21./9.})
            for(int i=0;i<=30;++i)
            {
                const auto v=action(mode=="swim"?-1:k,mode,i/30.,fov,aspect,2);
                audit.inspect(v,mode);
            }
        }
        total+=audit.samples;
        std::cout<<mode<<" "<<audit.samples;
        if(audit.open<1.)std::cout<<" clear sight radius "<<50.*audit.open<<"%";
        for(const auto& [key,count]:audit.failures) { std::cout<<" "<<key<<"="<<count;issues+=count; }
        std::cout<<'\n'<<std::flush;
    }
    std::cout<<total<<" poses, "<<issues<<" concerns\n";
    return issues?1:0;
}
