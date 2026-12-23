// Track temporal continuity of the lower stances at a fixed sample rate.
#define main working_pose_entry
#include "pose.cpp"
#undef main
#include <algorithm>
#include <array>
#include <vector>
#include <limits>
#include <random>
using namespace BWInfantry;
static V vec(FVector a) { return V(a.X,a.Y,a.Z); }
static V pt(const FTransform& t) { return vec(t.V); }
static Q angle(const FTransform& t) { return Q(t.Q.W,V(t.Q.X,t.Q.Y,t.Q.Z)); }
static double difference(Q a,Q b) { return 2*std::acos(Clamp(std::abs(a.W*b.W+a.U.Dot(b.U)),0.,1.))/Deg; }

FManState frame(int group,int j,double x)
{
    FManState s;
    s.Time=x;
    s.Seed=j;
    s.Weapon=j%8;
    s.Aim=(j/8)%2;
    double phase=((j/16)%6)*Circle/6;
    s.Phase=x*Circle+phase;
    s.Crouch=(j/96)%2;
    s.Pitch=0;
    switch(group)
    {
        case 0:s.Prone=x;break;
        case 1:s.Prone=1;s.Crawl=1;s.Forward=93;break;
        case 2:s.Slide=x;s.Forward=630.-478*x;break;
        case 3:s.Bash=x;s.bContact=j%2;break;
        case 4:s.Wall=x;break;
        case 5:s.Prone=1;s.Reload=x;break;
        case 6:s.Prone=1;s.Pitch=x*114-52;break;
        case 7:s.Prone=1;s.Crawl=1;s.Forward=93;s.Mode=EManMode::Fallen;s.Death=x;break;
        case 8:s.Prone=1;s.Bash=x;s.bContact=j%2;break;
        case 9:s.Prone=1;s.Wall=x;break;
    }
    return s;
}
int main(int argc,char** argv){
    constexpr int frames=160;
    const char* const names[]={"down","crawl","skid","shove","wall","reload","look","fall","lowshove","lowwall"};
    for (int k=0;k<10;++k)
    {
        int maxJ=192;
        if(argc>1 && std::atoi(argv[1])!=k)continue;
        std::array<double,ManParts> peak{},speed{};
        std::array<int,ManParts> worst{},tick{};
        double minEL=1000,minER=1000,maxEL=-1000,maxER=-1000;
        for(int j=0;j<maxJ;++j)
        {
            if(argc>2 && std::atoi(argv[2])!=j)continue;
            FManPose prev;
            for (int t=0;t<=frames;++t)
            {
                auto s=frame(k,j,double(t)/frames);
                auto m=ManPose(s);
                minEL=std::min(minEL,pt(m.Part[ManSleeveL]).Z);
                minER=std::min(minER,pt(m.Part[ManSleeveR]).Z);
                maxEL=std::max(maxEL,pt(m.Part[ManSleeveL]).Z);
                maxER=std::max(maxER,pt(m.Part[ManSleeveR]).Z);
                if (t>0)
                for(int p=0;p<ManParts;++p)
                {
                    double a=difference(angle(prev.Part[p]),angle(m.Part[p]));
                    double d=(pt(prev.Part[p])-pt(m.Part[p])).Len();
                    if(argc>3 && std::atoi(argv[3])==p && (a>5 || d>3)){
                        V pos=pt(m.Part[p]);Q rot=angle(m.Part[p]);
                        printf("%03d %s %5.2f deg %5.2f cm pos %5.1f %5.1f %5.1f  q %.4f  %.4f %.4f %.4f\n",t,ManMesh(p),a,d,pos.X,pos.Y,pos.Z,rot.W,rot.U.X,rot.U.Y,rot.U.Z);
                    }
                    if(a>peak[p]){peak[p]=a;worst[p]=j;tick[p]=t;}
                    speed[p]=std::max(speed[p],d);
                }
                prev=m;
            }
        }
        printf("%d %-10s elbow L %4.1f..%4.1f R %4.1f..%4.1f   ",k,names[k],minEL,maxEL,minER,maxER);
        for(int p=0;p<ManParts;++p)
            if(peak[p]>15 || speed[p]>5 || argc>1)
                printf("%2d (%5.1f° %4.1fcm j%d,t%d)  ",p,peak[p],speed[p],worst[p],tick[p]);
        printf("\n");
    }
    double miss=0,miss2=0;
    for(int j=0;j<16;++j)
    {
        auto s=frame(3,j,.34);
        auto m=ManPose(s);
        const auto& g=GripStrike(s.Weapon);
        V strike=pt(m.Rifle)+angle(m.Rifle)*g.At;
        auto err=(strike-vec(m.Eye)-g.End).Len();
        if(j<8)miss=std::max(miss,err);
        else miss2=std::max(miss2,err);
    }
    printf("Stock shove world attachment vs camera event delta %.2f (ready), %.2f (aim) cm\n",miss,miss2);
    if(argc>1)return 0;
    std::mt19937 gen(428);
    std::uniform_real_distribution<double> rnd(0.,1.);
    const char* const cases[]={"prone","crawl","skid","shove","wall","reload","look","fall"};
    int jumps=0;
    for (int k=0;k<8;++k)
    {
        double maxAngle=0,maxTravel=0;
        int nBad=0,who=0;
        FManState record;
        double when=0;
        for(int i=0;i<20000;++i)
        {
            FManState s;
            s.Weapon=i%8;
            s.Night=(i/8)%2?1.:-1.;
            s.Aim=rnd(gen)>.3?rnd(gen):1;
            s.Pitch=82*(2*rnd(gen)-1);
            s.Phase=Circle*rnd(gen);
            s.Time=rnd(gen)*300;
            s.Seed=std::floor(rnd(gen)*64.);
            s.Crouch=rnd(gen);
            s.Forward=153*(2*rnd(gen)-1);
            s.Right=122*(2*rnd(gen)-1);
            s.Hit=std::pow(rnd(gen),4);
            s.HitYaw=360*rnd(gen);
            s.Lean=k==0||k==5||k==6?rnd(gen)*2.-1:0;
            s.Crawl=rnd(gen);
            s.Prone=(k==2 || k==3 || k==4)?0:1;
            if(k==2) s.Forward=310+360*rnd(gen);
            auto anim=[&](double u)
            {
                auto p=s;
                if(k==0)p.Prone=u;
                if(k==1)p.Phase+=u*Circle;
                if(k==2)p.Slide=u;
                if(k==3)p.Bash=u;
                if(k==4)p.Wall=u;
                if(k==5)p.Reload=u;
                if(k==6)p.Pitch=132*u-57.;
                if(k==7){p.Mode=EManMode::Fallen;p.Death=u;}
                return ManPose(p);
            };
            const double x=rnd(gen)*.995;
            auto prev=anim(x),next=anim(x+.005);
            bool bad=false;
            for(int p=0;p<ManParts;++p)
            {
                double d=(pt(prev.Part[p])-pt(next.Part[p])).Len();
                double a=difference(angle(prev.Part[p]),angle(next.Part[p]));
                if(a>maxAngle){maxAngle=a;when=x;record=s;who=p;}
                maxTravel=std::max(maxTravel,d);
                if(a>30 || d>10)bad=true;
            }
            if (bad)++nBad;
        }
        printf("%d %-10s %3d bad, largest %.2f deg and %.2fcm at %s t=%.5f\n",k,cases[k],nBad,maxAngle,maxTravel,ManMesh(who),when);
        jumps+=nBad;
        if(nBad)
            printf("   w%d Aim %.3f Pitch %.3f Phase %.3f Time %.3f Seed %.0f Crouch %.3f F %.1f R %.1f Hit %.3f Yaw %.2f Lean %.2f Crawl %.2f\n",
                  record.Weapon,record.Aim,record.Pitch,record.Phase,record.Time,record.Seed,record.Crouch,record.Forward,record.Right,record.Hit,record.HitYaw,record.Lean,record.Crawl);
    }
    return jumps>0 || miss>.02 || miss2>.5;
}
