// Standalone quad kinematics, contact and renderer data. No editor needed.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <set>
#include <string>
using TCHAR=char;
#define TEXT(x) x
struct FVector {
    double X=0,Y=0,Z=0;
    FVector()=default;
    FVector(double a,double b,double c):X(a),Y(b),Z(c){}
    FVector operator+(FVector v)const{return {X+v.X,Y+v.Y,Z+v.Z};}
    FVector operator-(FVector v)const{return {X-v.X,Y-v.Y,Z-v.Z};}
    FVector operator*(double k)const{return {X*k,Y*k,Z*k};}
    double Dot(FVector a)const{return X*a.X+Y*a.Y+Z*a.Z;}
    FVector Cross(FVector a)const{return {Y*a.Z-Z*a.Y,Z*a.X-X*a.Z,X*a.Y-Y*a.X};}
};
struct FQuat {
    FVector V;
    double W=1;
    FQuat()=default;
    FQuat(double x,double y,double z,double w):V(x,y,z),W(w){}
    FQuat operator*(FQuat q)const{
        auto a=V*q.W+q.V*W+V.Cross(q.V);
        return {a.X,a.Y,a.Z,W*q.W-V.Dot(q.V)};
    }
    FVector RotateVector(FVector b)const{return b+V.Cross(b*W+V.Cross(b))*2.;}
};
struct FTransform {
    FQuat Q;FVector P,K;
    FTransform()=default;
    FTransform(FQuat q,FVector p,FVector k=FVector(1,1,1)):Q(q),P(p),K(k){}
    FVector point(FVector a)const{return P+Q.RotateVector({a.X*K.X,a.Y*K.Y,a.Z*K.Z});}
};
#include "MotorPose.inl"
#include "Wreckage.inl"
#include "Quad.inl"
#include "../People/ManPose.inl"
#include "QuadRider.inl"

using namespace BWQuad;
FVector x(1.,0.,0.),y(0.,1.,0.),z(0.,0.,1.);
std::ostream& operator<<(std::ostream& stream,const FVector& a){
    return stream<<a.X<<' '<<a.Y<<' '<<a.Z;
}
void axes(FQuat q){
    std::cout<<q.RotateVector(x)<<' '<<q.RotateVector(y)<<' '<<q.RotateVector(z);
}
void part(const char* name,const char* atlas,const FTransform& t){
    std::cout<<name<<' '<<atlas<<' '<<t.P<<' ';axes(t.Q);std::cout<<' '<<t.K<<'\n';
}
void emit(int argc,char** argv){
    assert(argc==21);
    auto n=[&](int i){return std::stod(argv[i+2]);};
    FMotorState s;
    s.Steer=n(0);s.Travel=n(1);s.Throttle=n(2);s.Speed=n(3);s.Course=n(4);s.Yaw=n(5);s.Pitch=n(6);
    s.Inside=n(7)>.5;s.Low=n(8)>.5;
    FRide r;
    for(int k=0;k<4;k++)r.WheelZ[k]=n(k+9);
    r.Stand=n(13);r.Landing=n(14);
    const auto p=Pose(s,r,n(15)>.5);
    const auto man=Rider(s,r);
    std::cout<<std::setprecision(14)<<p.Eye<<' ';axes(p.View);
    std::cout<<' '<<man.Hips<<' '<<man.Chest<<' '<<man.Head<<' '<<man.Eye<<'\n';
    for(int i=0;i<p.Count;i++)part(p.Part[i].Name,p.Part[i].Atlas,p.Part[i].Pose);
    if(n(16)>.5)for(int j=0;j<ManParts;j++)part(ManMesh(j,n(17)>.5,6+int(n(18))%3),"Man",man.Part[j]);
}
std::set<std::string> meshes;
int errors=0;
double worst=0.;
void near(FVector a,FVector b,const char* what,int i){
    double e=BWMotor::Length(a-b);worst=std::max(worst,e);
    if(e>1.e-6){
        if(errors<5)std::cerr<<i<<' '<<what<<" error "<<e<<" "<<a<<" vs "<<b<<'\n';
        ++errors;
    }
}
void unit(const FTransform& t){
    assert(std::abs(t.Q.W*t.Q.W+t.Q.V.Dot(t.Q.V)-1.)<1.e-7);
    assert(std::isfinite(t.P.X+t.P.Y+t.P.Z+t.K.X));
    assert(t.K.X>.69 && t.K.X<1.38 && t.K.Y==1. && t.K.Z==1.);
}
void test(int i){
    FMotorState s;FRide r;
    s.Steer=1.27*std::sin(.037*i);
    s.Travel=3419.*i;
    s.Speed=3900.*std::sin(.053*i);
    s.Throttle=1.14*std::cos(.016*i);
    s.Yaw=245.*std::sin(.012*i);
    s.Pitch=83.*std::cos(.024*i);
    s.Course=std::remainder(i*17.84,360.);
    s.Low=i%5==1;s.Inside=i%3==0;
    for(int j=0;j<4;j++)r.WheelZ[j]=17.*std::cos(i*.051+j*2.7);
    r.Stand=(.5+.64*std::sin(.0151*i));
    r.Landing=(.5+.61*std::cos(.0711*i));
    bool low=s.Low && !s.Inside;
    auto p=Pose(s,r,i%7<3);
    auto m=Rider(s,r);
    auto rf=Seat(s,r);
    assert(p.Count==(low?6:20) && p.Count<=MotorParts);
    near(p.Eye,rf.Camera,"camera",i);
    near(m.Eye,rf.Eye,"rider",i);
    for(int j=0;j<p.Count;j++){
        unit(p.Part[j].Pose);
        auto& piece=p.Part[j];
        meshes.emplace(piece.Name);
        assert(std::string(piece.Atlas)==(s.Inside && j>=8?"Arm":"MotQuad"));
    }
    for(int j=0;j<ManParts;j++){
        unit(m.Part[j]);
        meshes.emplace(ManMesh(j,low,6+i%3));
    }
    for(int j=0;j<4;j++){
        auto hub=Hub(j,r);
        auto tr=BWMotor::Limit(r.WheelZ[j],-TravelDown,TravelUp);
        assert(std::abs(hub.Z-34.-tr)<1.e-8);
        if(!s.Inside)near(p.Part[2+j].Pose.P,hub,"wheel hub",i);
        if(!low && !s.Inside){
            auto& arm=p.Part[6+2*j].Pose;
            auto& strut=p.Part[7+2*j].Pose;
            near(hub,arm.point({0.,36.,0.}),"axle",i);
            near(strut.P,arm.point(LinkPin()),"lower pin",i);
            near(strut.point({48.,0.,0.}),UpperPin(j),"upper pin",i);
        }
    }
    const auto col=p.Part[1].Pose;
    for(int j:{-1,1}){
        auto grasp=col.point(Grip(j));
        auto upper=j<0?ManArmL:ManArmR;
        auto leg=j<0?ManThighL:ManThighR;
        near(grasp,m.Part[upper+2].point({8.7,0.,-4.13}),"rider palm",i);
        near(m.Part[upper].point({0.,0.,-32.2}),m.Part[upper+1].P,"rider elbow",i);
        near(m.Part[upper+1].point({0.,0.,-27.8}),m.Part[upper+2].P,"rider wrist",i);
        near(m.Part[leg].point({0.,0.,-42.}),m.Part[leg+1].P,"rider knee",i);
        near(m.Part[leg+1].point({0.,0.,-42.}),m.Part[leg+2].P,"rider ankle",i);
        near(m.Part[leg+2].point({0.,0.,-10.}),Peg(j),"footboard",i);
        if(!s.Inside)continue;
        int a=j<0?10:13,b=j<0?16:18;
        auto& hand=p.Part[a].Pose;
        auto& fore=p.Part[a+1].Pose;
        auto& arm=p.Part[a+2].Pose;
        near(hand.P,grasp,"glove",i);
        near(hand.point({-6.83,j*3.54,-1.23}),fore.P,"cuff",i);
        near(fore.point({-30.3,0.,0.}),arm.point({33.,0.,0.}),"elbow",i);
        near(p.Part[b].Pose.point({42.,0.,0.}),p.Part[b+1].Pose.point({42.,0.,0.}),"knee",i);
    }
    if(!low){
        const int base=s.Inside?2:14;
        int speed=int(std::abs(s.Speed)*.036+.5);
        for(int k=0;k<3;k++){
            const double n=(speed%10)*36.;
            speed/=10;
            const auto& d=p.Part[base+k].Pose;
            const auto v=BWMotor::Pitch(-n).RotateVector(x);
            near(d.Q.RotateVector(v),Panel().RotateVector(x),"kilometres",i);
        }
        auto pointer=p.Part[base+4].Pose.Q;
        near(pointer.RotateVector(BWMotor::Spin(-s.Course).RotateVector(z)),Panel().RotateVector(z),"bearing",i);
    }
}
int main(int argc,char** argv){
    if(argc>1 && std::string(argv[1])=="--pose"){emit(argc,argv);return 0;}
    for(int i=0;i<8192;i++)test(i);
    meshes.emplace(Wreck().Body);meshes.emplace(Wreck().Low);meshes.emplace(Wreck().Fragment);
    std::cout<<8192<<" poses and "<<meshes.size()<<" references. Worst contact error "<<worst<<" cm, "<<errors<<" errors.\n";
    if(argc>1)for(const auto& tag:meshes){
        auto path=std::string(argv[1])+"/"+tag+".bwm";
        if(!std::ifstream(path,std::ios::binary)){
            std::cerr<<"Missing model "<<path<<'\n';++errors;
        }
    }
    return errors?1:0;
}

