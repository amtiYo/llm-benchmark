// Release continuity over all eight weapon grips and low transitions.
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

int main(int argc,char** argv){
    std::mt19937 gen(9134);
    std::uniform_real_distribution<double> r(0.,1.);
    const int count=argc>1?std::atoi(argv[1]):100000;
    int errors=0;
    for(int k=0;k<4;++k)
    {
        double largest=0,travel=0,marker=0,bearing=0,second=0,sum=0;
        int how=0,which=0;
        FManState cause;
        double when=0;
        for(int i=0;i<count;++i)
        {
            FManState s;
            s.Weapon=i%8;
            s.Seed=std::floor(60*r(gen));
            s.Aim=i%3?r(gen):0.;
            s.Pitch=164*r(gen)-82;
            s.Crouch=r(gen);
            s.Phase=Circle*r(gen);
            s.Lean=r(gen)*2.-1;
            s.Forward=r(gen)*483-100;
            s.Right=r(gen)*229-109;
            s.Time=r(gen)*333;
            s.Prone=(k>=2)?(i%3?r(gen):1.):0.;
            s.Crawl=r(gen);
            s.Night=i%5?-.1:r(gen);
            s.Throw=.994*r(gen);
            s.ShortThrow=k%2==1;
            s.Wall=r(gen);
            s.Hit=std::pow(r(gen),3.7);
            s.HitYaw=r(gen)*360;
            auto p=ManPose(s);
            auto T=s.Throw;
            if(p.bGrenade!=(T>=.104 && T<.62))return 2;
            if(T<=.34){
                s.ShortThrow=!s.ShortThrow;
                auto same=ManPose(s);
                s.ShortThrow=!s.ShortThrow;
                if((pt(same.Grenade)-pt(p.Grenade)).Len()>.00001)return 3;
            }
            s.Throw+=.005;
            auto q=ManPose(s);
            const auto& m=Mounts(s.Weapon);
            GroundMotion act(s,true,0);
            V grip=act.Support(s.Weapon,m.Support);
            marker=std::max(marker,(pt(p.Part[ManGloveL])-pt(p.Rifle)-angle(p.Rifle)*grip).Len());
            marker=std::max(marker,(pt(p.Part[ManGloveR])-pt(p.Grenade)-angle(p.Grenade)*V(-6.83,3.54,-1.23)).Len());
            V link=(pt(p.Part[ManGloveR])-pt(p.Part[ManSleeveR])).Unit();
            double a=std::acos(Clamp(link.Dot(angle(p.Part[ManGloveR])*V(1,0,0)),-1.,1.))/Deg;
            if(T>.14 && T<.84){bearing=std::max(bearing,a);second+=a*a;sum+=1;}
            bool bad=false;
            for(int j=0;j<ManParts;++j){
                double d=(pt(p.Part[j])-pt(q.Part[j])).Len();
                double da=diff(angle(p.Part[j]),angle(q.Part[j]));
                if(!std::isfinite(d) || !std::isfinite(da))return 4;
                if(da>largest){largest=da;which=j;cause=s;when=T;}
                travel=std::max(travel,d);
                if(da>30 || d>10){
                    bad=true;
                    if(how<3)printf("   %s travel %.3f angle %.3f at %.5f, w%d Aim %.3f Pitch %.3f Phase %.3f Time %.3f Seed %.0f Crouch %.3f F %.1f R %.1f Hit %.3f Yaw %.2f Lean %.2f Crawl %.2f Low %.2f Wall %.2f Night %.2f\n",
                  ManMesh(j),d,da,T,s.Weapon,s.Aim,s.Pitch,s.Phase,s.Time,s.Seed,s.Crouch,s.Forward,s.Right,s.Hit,s.HitYaw,s.Lean,s.Crawl,s.Prone,s.Wall,s.Night);
                }
            }
            if(bad)++how;
        }
        printf("%d: %d bad temporal pairs, peak %.2f° %s at %.5f, travel %.2f cm, grip error %.3f, peak wrist %.1f rms %.1f\n",k,how,largest,ManMesh(which),when,travel,marker,bearing,std::sqrt(second/sum));
        if(how)
            printf("   w%d Aim %.3f Pitch %.3f Phase %.3f Time %.3f Seed %.0f Crouch %.3f F %.1f R %.1f Hit %.3f Yaw %.2f Lean %.2f Crawl %.2f Low %.2f Wall %.2f Night %.2f\n",
                  cause.Weapon,cause.Aim,cause.Pitch,cause.Phase,cause.Time,cause.Seed,cause.Crouch,cause.Forward,cause.Right,cause.Hit,cause.HitYaw,cause.Lean,cause.Crawl,cause.Prone,cause.Wall,cause.Night);
        errors+=how+(marker>.15);
    }
    return errors>0;
}
