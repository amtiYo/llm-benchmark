// Offline scene inspection and contact checks for the coastal gull rig.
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
#include "Gull.inl"
using namespace BWGull;
static void print(const char* name,FTransform t)
{
    std::printf("%s %.7f %.7f %.7f %.9f %.9f %.9f %.9f %.7f %.7f %.7f\n",
                name,t.P.X,t.P.Y,t.P.Z,t.Q.X,t.Q.Y,t.Q.Z,t.Q.W,t.S.X,t.S.Y,t.S.Z);
}
int main(int argc,char** argv)
{
    if(argc==3 && !std::strcmp(argv[1],"frame"))
    {
        const int I=PerchLow+std::atoi(argv[2]);
        if(I>=Models)return 0;
        auto rig=Detail::Reference(I);
        print(Mesh(I),{});
        for(int i=0;i<rig.Num;++i)print(rig.Part[i].Name,rig.Part[i].Pose);
        return 0;
    }
    if(argc>=5)
    {
        double t=std::atof(argv[1]),a=std::atof(argv[2]),s=std::atof(argv[3]);
        auto rig=Pose(t,a,s,std::atoi(argv[4])!=0,argc>5?std::atof(argv[5]):0.);
        print("Root",Flock(t,a,s));
        for(int i=0;i<rig.Num;++i)print(rig.Part[i].Name,rig.Part[i].Pose);
        return 0;
    }
    int samples=0;double worst=0,lowest=1e9,maxSpeed=0,maxTurn=0;
    for(int k=0;k<44;++k)for(int low=0;low<2;++low)
    {
        FTransform prev;
        for(int f=-120;f<4500;++f)
        {
            double a=f/120.;
            double t=a+53.174*k;
            double seed=k*.7319;
            auto p=Flock(t,a,seed);
            if(a<=.166)assert(p.P.Length()==0.);
            if(f>-120)
            {
                maxSpeed=std::max(maxSpeed,(p.P-prev.P).Length()*120.);
                auto Q=p.Q,R=prev.Q;
                maxTurn=std::max(maxTurn,2*std::acos(std::min(1.,std::abs(Q.X*R.X+Q.Y*R.Y+Q.Z*R.Z+Q.W*R.W))));
            }
            prev=p;
            auto rig=Pose(t,a,seed,low);
            assert(rig.Num==(low?1:a<.122?4:7));
            for(int i=0;i<rig.Num;++i)
            {
                auto& m=rig.Part[i];
                auto x=m.Pose;
                auto q=x.Q;
                assert(m.Name && std::strncmp(m.Name,"Gull",4)==0);
                assert(std::abs(q.X*q.X+q.Y*q.Y+q.Z*q.Z+q.W*q.W-1.)<1e-8);
                assert(std::isfinite(x.P.Length()));
                assert(x.S.X>.1 && x.S.Y>.1 && x.S.Z>.1);
            }
            if(!low)
            {
                auto b=rig.Part[0].Pose;
                auto leg=rig.Part[2].Pose;
                worst=std::max(worst,(leg.P-b.TransformPosition({-1.5,0,-4.32})).Length());
                for(double s:{-1.,1.})
                {
                    lowest=std::min(lowest,p.TransformPosition(leg.TransformPosition({6.,4.*s,-14.})).Z);
                    if(rig.Num==7)
                    {
                        FTransform arm=rig.Part[s>0?5:3].Pose,tip=rig.Part[s>0?6:4].Pose;
                        worst=std::max(worst,(arm.P-b.TransformPosition({5.7,4.7*s,3.8})).Length());
                        worst=std::max(worst,(tip.P-arm.TransformPosition({1.7,28.3*s,-1.})).Length());
                        lowest=std::min(lowest,p.TransformPosition(tip.TransformPosition({-13.24,39.9*s,-2.62})).Z);
                    }
                }
            }
            ++samples;
        }
    }
    std::printf("%d cases, greatest contact error %.7g cm, min clearance %.3f cm, peak speed %.2f m/s, maximum angular change at 120 Hz %.2f degrees\n",
                  samples,worst,lowest,.01*maxSpeed,maxTurn*360./Detail::Tau);
    assert(maxSpeed<1740 && maxTurn<.12 && lowest>-.3 && worst<1e-6);
}
