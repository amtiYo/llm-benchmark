// Validate seated motion, signalling and the transition to running.
#define main working_pose_entry
#include "pose.cpp"
#undef main
#include <algorithm>
#include <array>
#include <vector>
#include <random>
using namespace BWInfantry;
static V vec(FVector a) { return V(a.X,a.Y,a.Z); }
static V pt(const FTransform& t) { return vec(t.V); }
static Q angle(const FTransform& t) { return Q(t.Q.W,V(t.Q.X,t.Q.Y,t.Q.Z)); }
static double diff(Q a,Q b) { return 2*std::acos(Clamp(std::abs(a.W*b.W+a.U.Dot(b.U)),0.,1.))/Deg; }

struct Record
{
    double degree=0,cm=0,at=0,during=0;
    int limb=0;
    int bad=0;
    void Step(const FManState& s,const FManPose& p,const FManPose& q)
    {
        for(int j=0;j<ManParts;++j)
        {
            double d=(pt(p.Part[j])-pt(q.Part[j])).Len();
            double a=diff(angle(p.Part[j]),angle(q.Part[j]));
            if(!std::isfinite(d) || !std::isfinite(a))std::exit(4);
            if(a>degree) {degree=a;limb=j;at=s.Time;during=s.Rise;}
            cm=std::max(cm,d);
            if(a>32 || d>10)++bad;
        }
    }
};
int main(){
    std::mt19937 gen(9134);
    std::uniform_real_distribution<double> r(0.,1.);
    int errors=0;
    auto step=[](const FManState& s){
        auto p=ManPose(s);
        for(int i=0;i<ManParts;++i){
            const auto& q=p.Part[i].Q;
            double n=q.W*q.W+q.X*q.X+q.Y*q.Y+q.Z*q.Z;
            if(!std::isfinite(n)||std::abs(1-n)>.0001)std::exit(5);
        }
        return p;
    };
    for(int id=0;id<12;++id)
    {
        FManState s;
        s.Seed=id;
        s.Armed=false;
        const bool crew=id>=10;
        s.Mode=crew?EManMode::AtEase:EManMode::Seated;
        Record stand,wait;
        double extentL=0,extentR=0,peakYaw=0,baseYaw=0;
        for(int k=0;k<2;++k){
            FManPose previous;
            s.Night=k?(id%3==0?1.:0.):-1.;
            for(int j=0;j<=5400;++j){
                s.Time=j*.008;
                s.Signal=crew?Smooth((s.Time-3.65)/.83):0.;
                auto p=step(s);
                if(j)wait.Step(s,previous,p);
                previous=p;
                for(int l=ManArmL;l<=ManGloveR;++l){
                    const double y=pt(p.Part[l]).Y;
                    extentL=std::max(-y,extentL);
                    extentR=std::max(y,extentR);
                }
                V face=angle(p.Part[ManHead])*V(1,0,0);
                double yaw=std::atan2(face.Y,face.X)/Deg;
                peakYaw=std::max(peakYaw,yaw);baseYaw=std::min(baseYaw,yaw);
            }
        }
        if(!crew){
            for(int k=0;k<280;++k){
                double start=r(gen)*38.;
                FManPose previous;
                s.Mode=EManMode::Ground;
                for(int i=0;i<=100;++i){
                    s.Time=start+i*.0077;
                    s.Rise=Smooth(i*.01);
                    s.Crouch=1.-s.Rise;
                    s.Forward=404*s.Rise;
                    s.Phase=s.Time*14.1+id;
                    auto p=step(s);
                    if(i)stand.Step(s,previous,p);
                    previous=p;
                }
            }
        }
        auto log=[](const Record& r){
            printf("  %4.1f°/%4.1fcm %s t%5.2f r%4.2f %d bad",r.degree,r.cm,ManMesh(r.limb),r.at,r.during,r.bad);
        };
        printf("%2d bounds %5.1f %5.1f  yaw %5.1f %5.1f  ",id,-extentL,extentR,baseYaw,peakYaw);
        log(wait);if(!crew)log(stand);
        printf("\n");
        errors+=stand.bad+wait.bad;
    }
    return errors>0;
}
