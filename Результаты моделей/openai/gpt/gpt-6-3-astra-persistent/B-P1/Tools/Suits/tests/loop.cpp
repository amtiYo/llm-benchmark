// Validate the public camera and competitor callbacks against the meshes
// used by the game. Run with bash Tools/Suits/test_loop.sh.
#include "SuitPoses.h"
#include <cassert>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <vector>

using namespace SuitPoses;
using std::string;

struct Part
{
    string name;
    FTransform transform;
};

struct Pose
{
    std::vector<Part> parts;
    FVector outlet;

    void operator()(const TCHAR* name, FTransform transform)
    {
        const double determinant=FVector::DotProduct(transform.x,
            FVector::CrossProduct(transform.y,transform.z));
        assert(determinant>1.e-5 && std::isfinite(transform.p.Size()));
        parts.push_back({name,transform});
    }
    explicit Pose(FView v) { outlet=FirstPerson(v,*this); }
    explicit Pose(FRunner r) { Competitor(r,*this); outlet=RunnerOutlet(r); }
    const FTransform& mesh(const string& name) const
    {
        for(const auto& part:parts) if(part.name==name) return part.transform;
        std::cerr << "Missing posed mesh " << name << '\n';
        std::abort();
    }
    int petals() const
    {
        int count=0;
        for(const auto& part:parts) count+=part.name=="suit_loop_seed";
        return count;
    }
    int gauge() const
    {
        int value=-1;
        for(const auto& part:parts)
        {
            if(!part.name.starts_with("suit_loop_digit")) continue;
            assert(value<0);
            value=part.name.back()-'0';
        }
        assert(value>=0 && value<=9);
        return value;
    }
};

void same(FVector a,FVector b) { assert((a-b).Size()<1.e-7); }

void feedback()
{
    int samples=0;
    for(int tier=0;tier<=2;++tier)
    for(int before=0;before<=9;++before)
    {
        FView v;
        v.Gear=4;
        v.Level=tier;
        v.Charge=before/9.f;
        const Pose rest(v);
        assert(rest.gauge()==before && rest.petals()==3*(before!=0));
        if(tier) same(rest.mesh(tier==1?"suit_loop_ion":"suit_loop_solar").p,rest.mesh("suit_loop").p);
        v.Kick=1.f;
        assert(Pose(v).petals()==0);
        v.Kick=0.f;
        v.ReturnAge=.072f;
        assert(Pose(v).petals()==3);
        v.ReturnAge=.24f;
        same(rest.outlet,Pose(v).outlet);
        v.ReturnAge=-1.f;
        for(int after=before;after<=9;++after)
        {
            v.RechargeTarget=after/9.f;
            int previous=before;
            for(int i=0;i<=200;++i)
            {
                v.Recharge=i/200.f;
                const Pose current(v);
                const int next=current.gauge();
                assert(next>=previous && next<=previous+1 && next<=after);
                if(v.Recharge<.323f) assert(next==before);
                if(v.Recharge>.68f) assert(next==after);
                if(v.Recharge>.24f) assert(current.petals()==3*(after!=0));
                if(v.Recharge==1.f) same(current.outlet,rest.outlet);
                previous=next;
                ++samples;
            }
        }
    }
    std::cout << samples << " charge and tier samples passed\n";
}

void contact()
{
    const FVector fingertip(.172,.028,.0465);
    for(int i=0;i<1200;++i)
    {
        const float u=i/1200.f;
        FView v;
        v.Gear=4;
        v.Time=30.f*u;
        v.Aspect=1.6f+.8f*u;
        v.Fov=78.f+33.f*u;
        v.Inspect=.247f+.044f*u;
        const Pose tap(v);
        same(tap.mesh("suit_loop_touch_l").TransformPosition(fingertip),
             tap.mesh("suit_loop").TransformPosition({-.143,-.100,-.088}));
        v.Inspect=.432f+.133f*u;
        const Pose flick(v);
        same(flick.mesh("suit_loop_touch_l").TransformPosition(fingertip),
             flick.mesh("suit_loop_orbit").TransformPosition({-.014,-.03982,-.08238}));
        v.Inspect=0.f;
        v.Charge=1.f/9.f;
        v.Recharge=.315f+.215f*u;
        const Pose service(v);
        assert(service.petals()==3);
        FVector center;
        for(const auto& part:service.parts)
            if(part.name=="suit_loop_seed") center+=part.transform.p/3.;
        same(center,service.mesh("suit_fall_l").TransformPosition({.102,.004,-.086}));
        same(center,service.mesh("suit_flux").TransformPosition({.1,.0,.0}));

        FRunner actor;
        actor.Gear=4;
        actor.Time=v.Time;
        actor.Movement=.83f;
        actor.Stride=11.f*v.Time;
        actor.AimPitch=172.f*u-86.f;
        actor.Kick=u;
        actor.Recharge=u;
        actor.Distance=50.f*u;
        const Pose body(actor);
        const auto& cuff=body.mesh("suit_loop_world");
        const auto& arm=body.parts.back().transform;
        same(body.outlet,cuff.TransformPosition({.143,0.,0.}));
        same(arm.TransformPosition({0.,0.,-.343}),cuff.TransformPosition({-.078,.011,-.130}));
        assert((arm.TransformPosition({0.,0.,-.251})-cuff.TransformPosition({-.168,.011,-.149})).Size()<.0001);
    }
    std::cout << "1200 sets of screen, bead, palm and competitor contacts passed\n";
}

const std::vector<FVector>& points(const string& mesh)
{
    static std::map<string,std::vector<FVector>> cached;
    auto& vertices=cached[mesh];
    if(vertices.empty())
    {
        std::ifstream file;
        if(const auto d=std::getenv("RIPTIDE_SUIT_MESHES")) file.open(string(d)+"/"+mesh+".rip",std::ios::binary);
        if(!file.is_open()) file.open("Content/Forge/"+mesh+".rip",std::ios::binary);
        char magic[4];
        int32 count,triangles;
        file.read(magic,4);
        file.read(reinterpret_cast<char*>(&count),4);
        file.read(reinterpret_cast<char*>(&triangles),4);
        assert(file.good() && string(magic,4)=="RIP1" && count>0 && triangles>0);
        for(int32 i=0;i<count;++i)
        {
            float vertex[13];
            file.read(reinterpret_cast<char*>(vertex),52);
            assert(file.good());
            vertices.emplace_back(vertex[0],vertex[1],vertex[2]);
        }
    }
    return vertices;
}

void framing()
{
    int samples=0;
    double aperture=1., returning=1.;
    for(float width:{78.f,95.f,111.f})
    for(float aspect:{1.6f,16.f/9.f,21.f/9.f,2.4f})
    for(int path=0;path<6;++path)
    for(int i=0;i<=28;++i)
    {
        FView v;
        const float u=i/28.f;
        v.Gear=4;
        v.Level=2;
        v.Time=4.2f+u*2.45f;
        v.Aspect=aspect;
        switch(path)
        {
            case 0: v.Aim=u; break;
            case 1: v.Inspect=u; break;
            case 2: v.Charge=1.f/9.f; v.Recharge=u; break;
            case 3: v.Kick=u; break;
            case 4: v.ReturnAge=.24f*u; break;
            case 5: v.Aim=1.f; v.ReturnAge=.24f*u; break;
        }
        v.Fov=width-27.f*v.Aim;
        const double span=std::tan(FMath::DegreesToRadians(v.Fov*.5));
        const Pose frame(v);
        const auto root=frame.mesh("suit_loop");
        const auto orbit=frame.mesh("suit_loop_orbit");
        same(orbit.p,frame.mesh("suit_loop_orbit_in").p);
        same(frame.outlet,root.TransformPosition({.143,0.,0.}));
        for(double side:{-1.,1.})
        {
            const FVector pin(0.,.098*side,-.092);
            const auto hinge=frame.mesh(side<0.?"suit_loop_gate_l":"suit_loop_gate_r");
            same(hinge.TransformPosition(pin),root.TransformPosition(pin));
        }
        if(v.Aim==1.f) assert(std::hypot(frame.outlet.Y,frame.outlet.Z)<1.e-7);
        for(const auto& part:frame.parts)
        {
            const bool panel=part.name.starts_with("suit_loop_digit");
            const bool sleeve=part.name.starts_with("suit_arm_");
            for(auto local:points(part.name))
            {
                const auto p=part.transform.TransformPosition(local);
                const double y=std::abs(p.Y)/span;
                const double z=std::abs(p.Z)*aspect/span;
                // The runtime camera mesh scale is .352 and its near plane is 2 cm.
                if(p.X>0. && p.X<.02/.352) assert(std::max(y,z)>.02/.352);
                if(p.X<=0.) continue;
                if(sleeve && local.X<-.474) assert(std::max(y,z)>p.X);
                if(panel) assert(std::max(y,z)<.97*p.X);
                if(v.Aim==1.f)
                {
                    double& smallest=path==5?returning:aperture;
                    smallest=std::min(smallest,std::hypot(p.Y,p.Z)/(span*p.X));
                }
                if(v.Aim==0.f && !v.Recharge && !v.Inspect)
                    assert(std::hypot(p.Y,p.Z)>.035*span*p.X);
            }
        }
        ++samples;
    }
    assert(aperture>.06 && returning>.04);
    std::cout << samples << " camera samples passed, minimum clear sight radius "
              << 50.*aperture << "% of frame width, " << 50.*returning << "% while catching\n";
}

int main()
{
    feedback();
    contact();
    framing();
}
