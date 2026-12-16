#include "SuitPoses.h"
#include <iostream>
#include <cassert>
#include <iomanip>
#include <string>
#include <vector>
#include <fstream>
#include <map>
#include <cstdlib>
using namespace SuitPoses;
namespace
{
struct Instance
{
    std::string Name;
    FTransform Pose;
};

const std::vector<FVector>& points(const std::string& Name)
{
    static std::map<std::string,std::vector<FVector>> Cache;
    auto& Data = Cache[Name];
    if (!Data.empty()) return Data;
    std::ifstream File("Content/Forge/"+Name+".rip",std::ios::binary);
    if (!File.good()) std::cerr << "Missing model " << Name << '\n';
    assert(File.good());
    unsigned Header[3]{};
    File.read(reinterpret_cast<char*>(Header),sizeof(Header));
    assert(Header[0]==0x31504952u && Header[1]>0);
    Data.reserve(Header[1]);
    for (unsigned I=0; I<Header[1]; ++I)
    {
        float Raw[13]{};
        File.read(reinterpret_cast<char*>(Raw),sizeof(Raw));
        Data.emplace_back(Raw[0],Raw[1],Raw[2]);
    }
    assert(File.good());
    return Data;
}

void same(FVector A, FVector B)
{
    if ((A-B).Size()>1.e-7)
    {
        std::cerr << "Disconnected joint by " << (A-B).Size() << " m\n";
        std::abort();
    }
}

void output(FVector at)
{
    std::cout << '[' << at.X << ',' << at.Y << ',' << at.Z << ']';
}

void output(const FTransform& t)
{
    std::cout << '[' << t.x.X << ',' << t.y.X << ',' << t.z.X << ',' << t.p.X << ','
              << t.x.Y << ',' << t.y.Y << ',' << t.z.Y << ',' << t.p.Y << ','
              << t.x.Z << ',' << t.y.Z << ',' << t.z.Z << ',' << t.p.Z << ",0,0,0,1]";
}

struct Pose
{
   std::vector<Instance> items;
   int count = 0;
   Pose(const FRunner& actor,FVector slope={})
   {
       Competitor(actor, [&](const FVector& p) { ++count; return p.X*slope.X+p.Y*slope.Y+slope.Z; },
                  [&](const char* n,const FTransform& t) { items.push_back({n,t}); });
   }
   const FTransform& get(const std::string& n,int i=0) const {
       for(auto& o:items)if(o.Name==n && !i--)return o.Pose;
       std::cerr<<"missing "<<n<<"\n";
       std::abort();
   }
};
void contacts()
{
    constexpr double cycle=6.283185307179586;
    int steps=0, supported=0;
    double slip=0., low=1., high=-1., compression=0., maxStretch=0., kneeGap=1., footGap=1.;
    const auto& boot=points("suit_runner_boot");
    for(double speed: {0.,.89,1.41,3.14,5.48,8.45})
    for(int bearing=-12;bearing<12;++bearing)
    for(double slope:{-.48,-.22,.0,.22,.48})
    for(double duck:{0.,1.})
    for(int id:{0,1})
    {
        FVector plane(slope,.118,0.);
        auto ground=[&](FVector q){return q.X*plane.X+q.Y*plane.Y;};
        FVector previous[2];
        bool planted[2]{};
        for(int step=0;step<80;++step)
        {
            FRunner a;
            a.Variant=id;
            a.Stride=(step/80.)*cycle;
            a.Time=step*.019;
            a.TravelYaw=bearing*15.;
            a.Speed=speed;
            a.Movement=std::min(speed/6.85,1.);
            a.Crouch=duck;
            Pose frame(a,plane);
            Detail::FBody body(a);
            Detail::FField field;
            const double initial=body.Hips.Z;
            field.Pose(a,body,false,ground);
            compression=std::max(compression,initial-body.Hips.Z);
            auto first=frame.get("suit_runner_boot",0),second=frame.get("suit_runner_boot",1);
            auto left=frame.get(Detail::RunnerPart(3,false,a.Variant),0),right=frame.get(Detail::RunnerPart(3,false,a.Variant),1);
            kneeGap=std::min(kneeGap,(left.p-right.p).Size());
            for(double x:{-.055,.002,.081,.144})
            for(double y:{-.055,.002,.081,.144})
                footGap=std::min(footGap,(first.TransformPosition({x,0.,-.032})
                                        -second.TransformPosition({y,0.,-.032})).Size());
            assert(frame.count==6);
            ++steps;
            for(int i=0;i<2;++i)
            {
                auto upper=frame.get(Detail::RunnerPart(2,false,a.Variant),i),calf=frame.get(Detail::RunnerPart(3,false,a.Variant),i);
                auto shoe=frame.get("suit_runner_boot",i);
                same(calf.TransformPosition({0,0,-.414}),shoe.p);
                same(upper.TransformPosition({0,0,-.44}),calf.p);
                maxStretch=std::max({maxStretch,upper.z.Size(),calf.z.Size()});
                auto arm=frame.get(Detail::RunnerPart(1,false,a.Variant),i);
                same(arm.TransformPosition({0,0,-.343}),body.Hand(a,i?1.:-1.));
                bool stance=true;
                for(double x:{-.081,.182})
                for(double y:{-.0515,.0515})
                {
                    auto p=shoe.TransformPosition(FVector(x,y,-.082));
                    if(std::abs(p.Z-ground(p))>.00001)stance=false;
                }
                if(steps%41==0)
                {
                    // Check the actual pad and tread vertices as well as the
                    // analytical sole. A supported plane must touch the mesh.
                    double gap=2.;
                    for(auto q:boot)
                    {
                        auto p=shoe.TransformPosition(q);
                        gap=std::min(gap,p.Z-ground(p));
                    }
                    low=std::min(low,gap);
                    if(stance)high=std::max(high,gap);
                }
                if(stance&&planted[i]&&speed>0.)
                {
                    auto& m=body.Motion;
                    FVector advance=FVector(m.Forward,m.Across,.0)*(2.*m.Length/80.);
                    advance.Z=ground(advance);
                    slip=std::max(slip,(shoe.p-previous[i]+advance).Size());
                    ++supported;
                }
                planted[i]=stance;
                previous[i]=shoe.p;
            }
        }
    }
    printf("Ground %d poses, %d planted intervals. Max drift %.4f mm, tread %.4f to %.4f mm.\n",
           steps,supported,1000.*slip,1000.*low,1000.*high);
    printf("Pelvis offset %.4f m, peak extension %.4f, knee gap %.4f m, boot centerline gap %.4f m.\n",
           compression,maxStretch,kneeGap,footGap);
    assert(supported>40000 && compression<.145 && maxStretch<1.135);
    assert(kneeGap>.17 && footGap>.128 && slip<.000005 && low>-.002 && high<.002);
}
void ready()
{
    for(int gear=-1;gear<5;++gear)
    {
        double maxReach=0.,maxShear=0.,maxStretch=0.;
        int count=0;
        for(double speed:{0.,4.,8.45})
        for(double aim:{0.,.5,1.})
        for(double pitch:{-66.,-28.,0.,28.,71.})
        for(double kick:{0.,.5,1.})
        for(double load:{0.,.34,.56,.84})
        for(int step=0;step<24;++step)
        {
            FRunner a;
            a.Gear=gear; a.Speed=speed; a.AimPitch=pitch; a.Ready=aim;a.Kick=kick;
            a.Stride=(step/24.)*6.28318530718;
            a.Recharge=load;
            Pose frame(a);
            Detail::FBody body(a);
            Detail::FField land;
            auto even=[](FVector){return 0.;};
            land.Pose(a,body,false,even);
            if(gear>=0)
            {
                auto nozzle=frame.get(GearMesh(gear)).TransformPosition(Detail::Outlet(gear));
                same(nozzle,RunnerOutlet(a));
            }
            ++count;
            for(int i=0;i<2;++i)
            {
                auto upper=frame.get(Detail::RunnerPart(0,false,a.Variant),i),fore=frame.get(Detail::RunnerPart(1,false,a.Variant),i);
                double shear=(upper.TransformPosition({0,0,-.308})-fore.p).Size();
                double reach=(fore.TransformPosition({0,0,-.343})-body.Hand(a,i?1.:-1.)).Size();
                maxReach=std::max(maxReach,reach);
                maxShear=std::max(maxShear,shear);
                maxStretch=std::max({maxStretch,upper.z.Size(),fore.z.Size()});
            }
        }
        printf("Kit %d, %d states. Elbow %.4f mm, glove %.4f mm, maximum extension %.4f.\n",
               gear,count,maxShear*1000.,maxReach*1000.,maxStretch);
        assert(maxReach<.00001 && maxShear<.00001 && maxStretch<1.146);
    }
}
void transitions()
{
    int count=0;
    for(int i=0;i<12;++i)
    for(float distance:{1.f,32.f,80.f})
    for(int step=0;step<80;++step)
    for(int action=0;action<6;++action)
    {
        double t=step*.01;
        FRunner a;
        a.Gear=(i%6)-1;
        a.Distance=distance;
        a.Variant=i;
        a.Speed=6.4f;a.Movement=1.f;a.Time=t;a.Stride=11.*t;
        a.Ready=(1.+std::sin(7.*t))*.5;
        if(action==0){a.AirTime=t;a.Rise=5.8-16.*t;}
        if(action==1){a.Land=t;a.LandForce=.9f;}
        if(action==2){a.Slide=.78-t;a.Crouch=1.f;}
        if(action==3){a.Flinch=t;}
        if(action==4){a.Cabin=1.f;a.Gear=-1;a.Seat=1.-std::min(1.,t/.75);}
        if(action==5){a.Air=1.f;a.Canopy=t/.8;a.Gear=-1;}
        FVector slope(.227,-.118,0.);
        Pose frame(a,slope);
        assert(frame.count<=(distance<25.f?6:distance<76.f?2:0));
        if(action>=4)assert(frame.count==0);
        if(action<4&&a.Gear>=0)
        {
            auto nozzle=frame.get(GearMesh(a.Gear)).TransformPosition(Detail::Outlet(a.Gear));
            same(nozzle,RunnerOutlet(a,[&](FVector p){return p|slope;}));
        }
        for(auto& o:frame.items)
        {
            auto p=o.Pose;
            double d=FVector::CrossProduct(p.x,p.y)|p.z;
            assert(p.p.Size()<3.2 && d>.62 && d<1.51);
        }
        ++count;
    }
    printf("Air, ledge, landing, slide, recovery and cabin checks, %d poses.\n",count);
}
void roster()
{
    std::map<std::string,int> seen;
    int near=0,mid=0,split=0;
    for(int id=0;id<64;++id)
    {
        FRunner a;
        a.Variant=id;a.Speed=6.4f;a.Movement=1.;a.Gear=0;a.Stride=.756;
        std::string kit=Detail::RunnerPart(5,false,id);
        std::string helmet=Detail::RunnerPart(9,false,id);
        ++seen[kit+"/"+helmet];
        Pose previous(a);
        for(float distance:{1.f,24.f,26.f,75.f,79.f,104.f,106.f,150.f,180.f,183.f})
        {
            a.Distance=distance;
            Pose frame(a);
            if(distance<=105.f)
            {
                const bool compact=distance>25.f;
                const int count=compact?13:17;
                assert(int(frame.items.size())==count);
                assert(frame.count==(compact?(distance<76.f?2:0):6));
                for(int part:{0,1,2,3,4,5,9})
                    frame.get(Detail::RunnerPart(part,compact,id));
                if(compact)++mid;
                else ++near;
            }
            else if(distance<=180.f)
            {
                assert(frame.items.size()==3 && frame.count==0);
                assert(frame.items[0].Name=="suit_far_travel"+std::to_string(id&3));
                for(int i=0;i<2;++i)
                {
                    auto leg=frame.get("suit_far_stride",i);
                    if(distance==106.f)
                    {
                        same(leg.p,previous.get(Detail::RunnerPart(2,true,id),i).p);
                        same(leg.TransformPosition({0,0,-.824}),previous.get("suit_runner_boot_mid",i).p);
                    }
                }
                ++split;
            }
            else assert(frame.items.size()==1 && frame.count==0);
            previous=frame;
        }
    }
    for(auto& entry:seen)assert(entry.second==1);
    assert(seen.size()==64);
    printf("Roster %zu distinct kits, %d close, %d mid and %d distant poses.\n",
           seen.size(),near,mid,split);
}

void study(int argc,char** argv){
    std::cout<<std::setprecision(9)<<"{\"size\":[784,588],\"samples\":4,\"frames\":[";
    bool first=true;
    FRunner a;
    a.Speed=0.; a.Time=.43; a.Variant=1;
    auto frame=[&](std::string id,FVector eye,FVector center,double fov=38.,int count=1,double pitch=0.){
        if(argc>2&&std::find(argv+2,argv+argc,id)==argv+argc)return;
        if(!first)std::cout<<',';
        first=false;
        std::cout << "{\"id\":\"field_"<<id<<"\",\"fov\":"<<fov<<",\"eye\":";
        output(eye);
        std::cout << ",\"look\":";
        output(center);
        std::cout << ",\"objects\":[";
        bool comma=false;
        auto emit=[&](const std::string& n,const FTransform& t){
            if(comma)std::cout<<',';
            comma=true;
            std::cout<<"{\"name\":\""<<n<<"\",\"matrix\":";
            output(t);
            std::cout<<"}";
        };
        emit("grid",FTransform(FRotator(pitch,0.,0.),FVector::ZeroVector));
        for(int i=0;i<count;++i){
            FRunner f=a;
            f.Variant+=i;
            FTransform base(FVector(0.,(i-.5*(count-1.))*.862,0.));
            if(count>1) f.Stride+=i*.996;
            if(f.Cabin>0.f && count>1) f.Time+=i*1.72;
            Pose pose(f,{std::tan(pitch*FMath::Radian),.0,.0});
            for(auto& p:pose.items)emit(p.Name,p.Pose*base);
        }
        std::cout<<"]}";
    };
    FVector front(4.69,.67,1.11),side(.57,-4.68,1.31),quarter(3.21,-3.69,1.72),base(.0,0.,.948);
    frame("idle",quarter,base);
    a.Gear=0;
    for(double ready:{1.,0.}){
      a.Ready=ready;
      frame(ready?"aim":"carry",quarter,base);
      frame(ready?"aimside":"carryside",side,base);
    }
    a.Ready=1.;
    for(int i=0;i<5;++i){
        a.Gear=i; a.AimPitch=0.;
        frame("side"+std::to_string(i),side,base);
        frame("front"+std::to_string(i),front,base);
        a.AimPitch=56.;
        frame("sky"+std::to_string(i),side,base);
        a.AimPitch=-55.;
        frame("down"+std::to_string(i),side,base);
    }
    a.Gear=3;a.AimPitch=-23.;a.Ready=0.;
    frame("heavy",front,base);
    a.Gear=4;
    frame("loopcarry",quarter,base);
    a.Gear=1;a.AimPitch=0.;a.Crouch=1.;
    frame("crouch",quarter,{.0,.0,.66},29.);
    a.Crouch=0.;a.Speed=8.45;a.Movement=1.;
    for(int i=0;i<8;++i){
        a.Stride=i*.392699;
        frame("run"+std::to_string(i),side,base);
    }
    a.Speed=5.48;a.TravelYaw=90.;a.Ready=1.;
    for(int i=0;i<4;++i){
        a.Stride=i*.785398;
        frame("strafe"+std::to_string(i),front,base);
    }
    a.TravelYaw=0.;
    a.Stride=1.42;
    frame("hill",side,base,38.,1,21.);
    a.AirTime=.459;a.Rise=.11;
    frame("jump",quarter,base);
    a.Rise=-5.4;
    frame("drop",quarter,base);
    a.AirTime=0.;a.Land=.119;a.LandForce=.95;
    frame("land",quarter,base);
    a.Land=-1.;a.Slide=.42;
    frame("slide",side,{0.,0.,.534});
    a=FRunner();a.Variant=0;a.Speed=0.;
    for(int k=0;k<8;k+=4){
       a.Variant=k;
       frame("line"+std::to_string(k),{5.379,.31,1.36},base,43.,4);
       frame("rears"+std::to_string(k),{-5.379,-.31,1.36},base,43.,4);
       frame("check"+std::to_string(k),{2.861,.0,1.564},{0.,.0,1.506},67.,4);
       a.Distance=29.;
       frame("mid"+std::to_string(k),{5.379,.31,1.36},base,43.,4);
       a.Distance=1.;
       a.Cabin=1.f;a.Seat=1.f;a.Time=.67;
       frame("crew"+std::to_string(k),{3.515,.16,1.267},{0.,0.,.973},55.,4);
       a.Cabin=0.;a.Seat=0.;
       for(int i=0;i<4;i+=2){
           a.Variant=k+i;
           frame("detail"+std::to_string(k+i),{2.504,.088,1.548},{0.,0.,1.363},41.,2);
           frame("back"+std::to_string(k+i),{-2.631,-.287,1.487},{0.,0.,1.408},41.,2);
       }
    }
    a=FRunner();a.Variant=0;a.Gear=0;a.Speed=6.9;a.Movement=1.;
    for(float range:{64.f,120.f,202.f}){
        a.Distance=range;
        frame("travel"+std::to_string(int(range)),{5.379,.31,1.36},base,43.,4);
    }
    a.Distance=136.f;a.Variant=3;
    frame("trails",side,base);
    a.Crouch=1.f;
    frame("low",quarter,{.0,.0,.76},34.);
    a.Slide=.4;
    frame("sliding",side,{.0,.0,.48},31.);
    std::cout<<"]}\n";
}
} // namespace
int main(int argc,char**argv){
 std::cout << std::unitbuf;
 std::setvbuf(stdout,nullptr,_IONBF,0);
 if(argc>1)study(argc,argv);
 else { contacts(); ready(); transitions(); roster(); }
 return 0;
}
