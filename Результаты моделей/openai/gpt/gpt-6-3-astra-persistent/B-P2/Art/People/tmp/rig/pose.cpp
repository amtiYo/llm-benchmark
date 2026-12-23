// Offline pose/geometry inspector. Compile only outside Unreal.
#include <cstdio>
#include <cstdlib>
#include <cstddef>
#include <cmath>
#include <string>
#define TEXT(x) x
using TCHAR=char;
struct FVector{double X,Y,Z; FVector(double x=0,double y=0,double z=0):X(x),Y(y),Z(z){}};
struct FQuat{double X,Y,Z,W; FQuat(double x=0,double y=0,double z=0,double w=1):X(x),Y(y),Z(z),W(w){}};
struct FTransform{FQuat Q; FVector V,Scale; FTransform(FQuat q={},FVector v={},FVector s={1,1,1}):Q(q),V(v),Scale(s){}};
#include "ManPose.inl"
const char* weaponName(int key){
    static const char* const names[]={"ArmCarbineLow","ArmDMRLow","ArmSMGLow","ArmPistolLow","ArmTubeLow","ArmLMGLow","ArmShotgunLow","ArmBoltLow"};
    return names[key>=0 && key<8 ? key:0];
}
constexpr int PoseArgs=37;
FManState parseState(const double* values,int count){
    FManState s;
    auto arg=[&](int i,double d){return i<=count?values[i-1]:d;};
    s.Mode=EManMode((int)arg(1,0));s.Time=arg(2,0);s.Phase=arg(3,0);s.Seed=arg(4,0);
    s.Forward=arg(5,0);s.Right=arg(6,0);s.Aim=arg(7,1);s.Pitch=arg(8,0);
    s.Crouch=arg(9,0);s.Fire=arg(10,0);s.Reload=arg(11,0);s.Death=arg(12,1);
    s.Armed=arg(13,1)>.5;s.Weapon=(int)arg(14,0);s.Lean=arg(15,0);s.Hit=arg(16,0);
    s.HitYaw=arg(17,0);s.Rise=arg(18,-1);s.Push=arg(19,0);s.Exit=arg(20,1);
    s.Deploy=arg(21,1);s.Vault=arg(22,0);s.Climb=arg(23,0);s.Reach=arg(24,60);
    s.Dismount=arg(25,0);s.Rung=arg(26,30.5);
    s.ClimbTop=arg(27,100000);s.Signal=arg(28,0);
    s.Prone=arg(29,0);s.Crawl=arg(30,0);s.Slide=arg(31,0);
    s.Bash=arg(32,0);s.Wall=arg(33,0);s.bContact=arg(34,0)>.5;
    s.Night=arg(35,-1);s.Throw=arg(36,0);s.ShortThrow=arg(37,0)>.5;
    return s;
}
int main(int argc,char** argv){
    double values[PoseArgs]={};
    for(int i=1;i<argc && i<=PoseArgs;++i)values[i-1]=std::atof(argv[i]);
    auto s=parseState(values,argc-1);
    FManPose p=ManPose(s);
    auto print=[](const char* n,FTransform v){
        std::printf("%s %.7f %.7f %.7f %.9f %.9f %.9f %.9f",n,v.V.X,v.V.Y,v.V.Z,v.Q.X,v.Q.Y,v.Q.Z,v.Q.W);
        if(std::string(n)=="ManChute")std::printf(" %.5f %.5f %.5f",v.Scale.X,v.Scale.Y,v.Scale.Z);
        std::printf("\n");
    };
    for(int i=0;i<ManParts;++i)print(ManMesh(i,false,ManStyle(s)),p.Part[i]);
    if((s.Mode==EManMode::Ground||s.Mode==EManMode::Fallen)&&s.Armed)print(weaponName(s.Weapon),p.Rifle);
    if(p.bGrenade)print("ArmFragLow",p.Grenade);
    if(s.Mode==EManMode::Canopy)print("ManChute",p.Chute);
    print("Eye",FTransform({},p.Eye));print("Muzzle",FTransform({},p.Muzzle));
    if(std::getenv("MAN_LANDMARKS")){
        print("Head",FTransform({},p.Head));print("Chest",FTransform({},p.Chest));print("Hips",FTransform({},p.Hips));
    }
    return 0;
}
