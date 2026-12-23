// Offline production-pose invariants. Checks extreme input blends, returns
// failure on non-finite transforms, non-unit quaternions or broken joints.
#define main offline_pose_main
#include "pose.cpp"
#undef main
#include <random>
#include <algorithm>
#include <array>
using namespace BWInfantry;
V point(const FVector& p){return V(p.X,p.Y,p.Z);}
V point(const FTransform& p){return point(p.V);}
Q rot(const FTransform& p){return Q(p.Q.W,V(p.Q.X,p.Q.Y,p.Q.Z));}
double deltaAngle(Q a,Q b){
    return 2*std::acos(Clamp(std::abs(a.W*b.W+a.U.Dot(b.U)),0.,1.))/Deg;
}
double distance(const FManPose& a,const FManPose& b){
    double d=0;
    for(int i=0;i<ManParts;++i){
        double angle=deltaAngle(rot(a.Part[i]),rot(b.Part[i]));
        double gap=(point(a.Part[i])-point(b.Part[i])).Len();
        d=std::max(d,std::max(angle,gap));
    }
    return d;
}
int main(){
    std::mt19937 gen(428);
    std::uniform_real_distribution<double> r(0,1);
    for(int k=0;k<9;++k){
        double worstGap=0,armError=0,legError=0,maxQuatError=0,maxGrip=0;
        for(int i=0;i<(k==0 || k==5?125000:25000);++i){
            FManState s;
            s.Mode=EManMode(k);s.Seed=std::floor(r(gen)*150);s.Aim=r(gen);s.Pitch=r(gen)*160-80;
            s.Crouch=r(gen);s.Armed=r(gen)>.2;s.Forward=r(gen)*1200-600;s.Right=r(gen)*1200-600;
            if(k==3)s.Forward=r(gen)*2800;
            s.Time=r(gen)*300;s.Phase=r(gen)*100;s.Death=r(gen);s.Fire=std::pow(r(gen),6);
            s.Reload=r(gen)>.8?r(gen):0;s.Weapon=int(r(gen)*8);
            s.Lean=2*r(gen)-1;s.Hit=std::pow(r(gen),3);s.HitYaw=360*r(gen)-180;
            if(!s.Armed){s.Rise=r(gen);s.Push=r(gen);}
            s.Exit=r(gen);s.Deploy=r(gen);s.Vault=r(gen)>.9?r(gen):0;
            s.ClimbTop=200+2500*r(gen);s.Climb=s.ClimbTop*r(gen);s.Reach=38+45*r(gen);
            s.Rung=22+17*r(gen);s.Dismount=r(gen)>.88?r(gen):0;
            if (i>=25000)
            {
                s.Prone=r(gen)>.54?1.:r(gen);
                s.Crawl=r(gen);
                if (r(gen)<.31) {s.Prone=0;s.Slide=r(gen);}
                s.Bash=r(gen)>.62?r(gen):0.;
                s.bContact=r(gen)>.5;
                s.Wall=r(gen);
                s.Night=r(gen)>.38?r(gen):-1;
            }
            FManPose pose=ManPose(s);
            const int key=ManFarKey(s);
            if(key<0 || key>=ManFarCount)return 5;
            if(k==0 && s.Armed && s.Weapon>=6){
                std::string name=ManFarMesh(key);
                if(name.find(s.Weapon==6?"Shotgun":"Bolt")==std::string::npos)return 5;
            }
            if(k==0 && s.Armed){
                const V muzzle=point(pose.Rifle)+rot(pose.Rifle)*V(Mounts(s.Weapon).Length,0,0);
                if((point(pose.Muzzle)-muzzle).Len()>.0001)return 6;
            }
            if(!std::isfinite(point(pose.Eye).Len()) || !std::isfinite(point(pose.Muzzle).Len()))return 1;
            for(int j=0;j<ManParts+2;++j){
                const auto& part=j<ManParts?pose.Part[j]:(j==ManParts?pose.Rifle:pose.Chute);
                double d=point(part).Len();
                const auto& q=part.Q;
                double n=q.W*q.W+q.X*q.X+q.Y*q.Y+q.Z*q.Z;
                if(!std::isfinite(n)||!std::isfinite(d)||d>250||std::abs(1-n)>.0001)return 1;
                if(!(part.Scale.X>.1 && part.Scale.Y>.1 && part.Scale.Z>.1))return 1;
                maxQuatError=std::max(maxQuatError,std::abs(1-n));
            }
            for(int j:{int(ManArmL),int(ManArmR),int(ManThighL),int(ManThighR)}){
                bool arm=j<int(ManThighL);
                double l1=(point(pose.Part[j+1])-point(pose.Part[j])).Len();
                double l2=(point(pose.Part[j+2])-point(pose.Part[j+1])).Len();
                if(arm)armError=std::max(armError,std::abs(l1-32.2));
                else legError=std::max(legError,std::abs(l1-42));
                worstGap=std::max(worstGap,std::abs(l2-(arm?27.8:42)));
            }
            if(k==0 && s.Armed && s.Reload==0 && s.Vault==0){
                auto m=Mounts(s.Weapon);
                for(int j=0;j<2;++j){
                    GroundMotion motion(s,true,0);
                    V g=point(pose.Rifle)+rot(pose.Rifle)*(j?m.Trigger:motion.Support(s.Weapon,m.Support));
                    maxGrip=std::max(maxGrip,(point(pose.Part[j?ManGloveR:ManGloveL])-g).Len());
                }
            }
        }
        printf("Mode %d    rotation %.3g   arm %.3g    thigh %.3g    end %.3g cm    grip %.3g cm\n",
               k,maxQuatError,armError,legError,worstGap,maxGrip);
        if(armError>.02||legError>.02||worstGap>.02||maxGrip>.15)return 2;
    }
    std::array<double,4> joins={};
    for(int j=0;j<32;++j){
        FManState s;
        s.Armed=false;s.Seed=j;s.Time=.37*j;
        s.Mode=EManMode::Seated;
        auto sitting=ManPose(s);
        s.Mode=EManMode::Ground;s.Rise=0;s.Crouch=1;
        joins[0]=std::max(joins[0],distance(sitting,ManPose(s)));
        s.Rise=1;s.Crouch=0;s.Forward=404;s.Push=1;
        auto jump=ManPose(s);
        s.Mode=EManMode::Freefall;s.Exit=0;
        joins[1]=std::max(joins[1],distance(jump,ManPose(s)));
        s.Exit=1;s.Forward=1340;
        auto free=ManPose(s);
        s.Mode=EManMode::Canopy;s.Deploy=0;
        joins[2]=std::max(joins[2],distance(free,ManPose(s)));
        s.Mode=EManMode::Fallen;s.Death=1;s.Armed=true;
        auto down=ManPose(s);
        s.Time+=29;
        joins[3]=std::max(joins[3],distance(down,ManPose(s)));
    }
    printf("Largest cm / deg residual at seat %.4g, jump %.4g, deploy %.4g, corpse %.4g\n",joins[0],joins[1],joins[2],joins[3]);
    for(double d:joins)if(d>.01)return 3;
    // Inspect per-frame extrema for the common continuous motions.
    for(int group=0;group<9;++group){
        double worstAngle=0,worstShift=0;
        int rotated=0,translated=0,frame=0,seed=0;
        for(int j=0;j<10;++j){
            FManPose prev;
            for(int i=0;i<=120;++i){
                FManState s;
                s.Armed=false;s.Seed=j;
                double f=i/120.;
                s.Time=f;
                switch(group){
                    case 0:s.Mode=EManMode::Seated;s.Time=f*3.1;break;
                    case 1:s.Mode=EManMode::Ground;s.Rise=f;s.Crouch=1-f;s.Forward=404*f;s.Phase=f*11.1+j;break;
                    case 2:s.Mode=EManMode::Ground;s.Armed=true;s.Forward=580;s.Phase=Circle*f;break;
                    case 3:s.Mode=EManMode::Freefall;s.Forward=1170*f;s.Exit=f;break;
                    case 4:s.Mode=EManMode::Canopy;s.Forward=835;s.Deploy=f;break;
                    case 5:s.Mode=EManMode::Fallen;s.Armed=true;s.Death=f;break;
                    case 6:s.Mode=EManMode::Swim;s.Phase=Circle*f;break;
                    case 7:s.Mode=EManMode::Ladder;s.Climb=f*61;s.Reach=62;break;
                    case 8:s.Mode=EManMode::Ground;s.Armed=true;s.Weapon=j%8;s.Aim=1;s.Pitch=f*111-53;break;
                }
                auto current=ManPose(s);
                if(i>0)for(int p=0;p<ManParts;++p){
                    double angle=deltaAngle(rot(prev.Part[p]),rot(current.Part[p]));
                    double delta=(point(prev.Part[p])-point(current.Part[p])).Len();
                    if(angle>worstAngle){worstAngle=angle;rotated=p;frame=i;seed=j;}
                    if(delta>worstShift){worstShift=delta;translated=p;}
                }
                prev=current;
            }
        }
        printf("Track %d    peak angular step %6.2f deg (%s, t=%d/120, seed=%d), travel %5.2f cm (%s)\n",
            group,worstAngle,ManMesh(rotated),frame,seed,worstShift,ManMesh(translated));
    }
}
