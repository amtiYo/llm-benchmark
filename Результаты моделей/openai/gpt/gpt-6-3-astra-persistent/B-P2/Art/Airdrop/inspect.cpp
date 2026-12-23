// Small, engine-independent verifier and art review driver for Relief.inl.
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <algorithm>
using TCHAR=char;
#define TEXT(x) x
struct FVector
{
    double X,Y,Z;
    FVector(double x=0,double y=0,double z=0):X(x),Y(y),Z(z){}
    FVector operator+(FVector b) const {return {X+b.X,Y+b.Y,Z+b.Z};}
    FVector operator-(FVector b) const {return {X-b.X,Y-b.Y,Z-b.Z};}
    FVector operator*(double k) const {return {X*k,Y*k,Z*k};}
    FVector Cross(FVector b) const {return {Y*b.Z-Z*b.Y,Z*b.X-X*b.Z,X*b.Y-Y*b.X};}
    double Length() const {return std::sqrt(X*X+Y*Y+Z*Z);}
};
struct FQuat
{
    double X,Y,Z,W;
    FQuat(double x=0,double y=0,double z=0,double w=1):X(x),Y(y),Z(z),W(w){}
    FVector RotateVector(FVector p) const
    {
        const FVector q(X,Y,Z),t=q.Cross(p)*2.;
        return p+t*W+q.Cross(t);
    }
};
struct FTransform
{
    FQuat Q;
    FVector P,S;
    FTransform(FQuat q={},FVector p={},FVector s={1,1,1}):Q(q),P(p),S(s){}
    FVector TransformPosition(FVector x) const {return P+Q.RotateVector({x.X*S.X,x.Y*S.Y,x.Z*S.Z});}
};
#include "Relief.inl"
int main(int argc,char** argv)
{
    using namespace BWAirdrop;
    if(argc==6)
    {
        auto anim=Pose(std::atof(argv[1]),std::atof(argv[2]),std::atoi(argv[3]),std::atoi(argv[4]),std::atof(argv[5]));
        for(int i=0;i<anim.Num;++i)
        {
            auto& m=anim.Part[i];
            auto& t=m.Pose;
            std::printf("%s %.7f %.7f %.7f %.9f %.9f %.9f %.9f %.7f %.7f %.7f\n",
                        m.Name,t.P.X,t.P.Y,t.P.Z,t.Q.X,t.Q.Y,t.Q.Z,t.Q.W,t.S.X,t.S.Y,t.S.Z);
        }
        return 0;
    }
    int checks=0;double worst=0,maxTravel=0,lowest=1e7;
    for(int low:{0,1})for(int seed=0;seed<33;++seed)
    {
        FDropPose prev;
        for(int frame=0;frame<1720;++frame)
        {
            double a=frame/120.;
            double g=a-11.;
            auto anim=Pose(a,g,frame>1600,low,seed);
            assert(anim.Num>0 && anim.Num<=8);
            if(g>2.06)assert(anim.Num==2);
            int k=0;
            for(int i=0;i<anim.Num;++i)
            {
                auto& m=anim.Part[i];auto& t=m.Pose;
                auto q=t.Q;
                assert(m.Name && std::strncmp(m.Name,"Relief",6)==0);
                assert(std::abs(q.X*q.X+q.Y*q.Y+q.Z*q.Z+q.W*q.W-1)<1e-8);
                assert(std::isfinite(t.P.Length()) && t.S.Length()<5);
                assert(t.S.X>0 && t.S.Y>0 && t.S.Z>0);
                if(std::strcmp(m.Name,Mesh(Bridle,low))==0)
                {
                    if(std::strcmp(anim.Part[1].Name,Mesh(g>1.09?Spill:Main,low))!=0)return 5;
                    const double x=k&1?1.:-1.,y=k&2?1.:-1.;
                    auto src=anim.Part[0].Pose.TransformPosition({64*x,53*y,121});
                    auto end=anim.Part[1].Pose.TransformPosition({6.5*x,6.5*y,2});
                    if(g<=.57)worst=std::max(worst,(t.TransformPosition({0,0,0})-src).Length());
                    worst=std::max(worst,(t.TransformPosition({0,0,100})-end).Length());
                    ++k;
                }
                if(std::strcmp(m.Name,Mesh(Main,low))==0 || std::strcmp(m.Name,Mesh(Spill,low))==0)
                {
                    for(int j=0;j<16;++j)
                    {
                        const double b=j*.392699081698724;
                        auto p=t.TransformPosition({535*std::cos(b),535*std::sin(b),530});
                        lowest=std::min(lowest,p.Z);
                    }
                }
            }
            if(frame)maxTravel=std::max(maxTravel,(anim.Part[0].Pose.P-prev.Part[0].Pose.P).Length());
            prev=anim;
            ++checks;
        }
    }
    std::printf("%d cases, maximal sling contact error %.3g cm, pallet movement at 120 Hz %.3f cm, lowest airborne hem %.2f cm\n",
                checks,worst,maxTravel,lowest);
    assert(worst<.00001 && maxTravel<1.6 && lowest>0.);
}
