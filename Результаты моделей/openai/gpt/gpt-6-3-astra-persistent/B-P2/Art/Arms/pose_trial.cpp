// Tiny offline math stand-in for validating first-person camera poses without running an editor.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstddef>
#include <iostream>
using int32=int;
using uint8=uint8_t;
using TCHAR=char;
#define TEXT(x) x
namespace FMath{
    template<class T> T Clamp(T x,T a,T b){return std::clamp(x,a,b);}
    template<class T> T Sin(T x){return std::sin(x);}
    template<class T> T Cos(T x){return std::cos(x);}
    template<class T> T Exp(T x){return std::exp(x);}
    template<class T,class U> T Lerp(T a,T b,U t){return a+(b-a)*t;}
    template<class T> T Abs(T x){return std::abs(x);}
    template<class T> T Max(T x,T y){return std::max(x,y);}
    template<class T> T Min(T x,T y){return std::min(x,y);}
}
struct FVector{
    double X=0,Y=0,Z=0;
    FVector()=default;
    FVector(double x,double y,double z):X(x),Y(y),Z(z){}
    FVector operator+(FVector v)const{return {X+v.X,Y+v.Y,Z+v.Z};}
    FVector operator-(FVector v)const{return {X-v.X,Y-v.Y,Z-v.Z};}
    FVector operator*(double s)const{return {X*s,Y*s,Z*s};}
    FVector& operator+=(FVector v){return *this=*this+v;}
    FVector& operator-=(FVector v){return *this=*this-v;}
    static const FVector ZeroVector;
};
const FVector FVector::ZeroVector{};
struct FRotator{
    double Pitch=0,Yaw=0,Roll=0;
    FRotator()=default;
    FRotator(double p,double y,double r):Pitch(p),Yaw(y),Roll(r){}
    FRotator operator+(FRotator q)const{return {Pitch+q.Pitch,Yaw+q.Yaw,Roll+q.Roll};}
    FRotator operator-(FRotator q)const{return {Pitch-q.Pitch,Yaw-q.Yaw,Roll-q.Roll};}
    FRotator operator*(double s)const{return {Pitch*s,Yaw*s,Roll*s};}
    FRotator& operator+=(FRotator q){return *this=*this+q;}
    FVector RotateVector(FVector v)const{
        double p=Pitch*M_PI/180,y=Yaw*M_PI/180,r=Roll*M_PI/180;
        double sp=std::sin(p),cp=std::cos(p),sy=std::sin(y),cy=std::cos(y),sr=std::sin(r),cr=std::cos(r);
        FVector a{cp*cy,cp*sy,sp},b{sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,-sr*cp},c{-cr*sp*cy-sr*sy,-cr*sp*sy+sr*cy,cr*cp};
        return a*v.X+b*v.Y+c*v.Z;
    }
    static const FRotator ZeroRotator;
};
const FRotator FRotator::ZeroRotator{};
struct FTransform{
    FVector P{0,0,0},X{1,0,0},Y{0,1,0},Z{0,0,1};
    FTransform()=default;
    FTransform(FRotator r,FVector p):P(p),X(r.RotateVector({1,0,0})),Y(r.RotateVector({0,1,0})),Z(r.RotateVector({0,0,1})){}
    FVector TransformVector(FVector v)const{return X*v.X+Y*v.Y+Z*v.Z;}
    FVector TransformVectorNoScale(FVector v)const{return TransformVector(v);}
    FVector TransformPosition(FVector v)const{return TransformVector(v)+P;}
    FTransform operator*(const FTransform& t)const{
        FTransform out;out.P=t.TransformPosition(P);
        out.X=t.TransformVector(X);out.Y=t.TransformVector(Y);out.Z=t.TransformVector(Z);return out;
    }
    static const FTransform Identity;
};
const FTransform FTransform::Identity{};
#include "ArmDial.inl"
#include "ArmEject.inl"
extern "C" void sample_pose(float* v,double* out){
    FArmState s;
    s.Weapon=int(v[0]);s.Time=v[1];s.Aim=v[2];s.Sprint=v[3];s.Lower=v[4];s.Reload=v[5];s.Shot=v[6];s.Kick=v[7];s.Walk=v[8];s.Step=v[9];s.Side=v[10];s.LookX=v[11];s.LookY=v[12];s.Impact=v[13];s.Air=v[14];s.Inspect=v[15];s.bEmpty=v[16]>.5f;
    FArmPose pose=ArmPose(s);
    for(const auto& t:{pose.Body,pose.Mag,pose.Bolt,pose.Left,pose.Right})
    for(auto p:{t.P,t.X,t.Y,t.Z}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
    for(auto p:{pose.Muzzle,pose.Sight,pose.Eject}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
}
extern "C" void sample_gear(float* v,double* out){
    FGearState s;
    s.Mode=EGearPose(int(v[0]));s.Time=v[1];s.Phase=v[2];s.Blend=v[3];s.Forward=v[4];s.Side=v[5];s.LookX=v[6];s.LookY=v[7];s.Step=v[8];
    s.ThrowHold=v[9];s.ShortThrow=v[10]>.5f;
    FArmPose pose=GearPose(s);
    for(const auto& t:{pose.Body,pose.Mag,pose.Bolt,pose.Left,pose.Right})
    for(auto p:{t.P,t.X,t.Y,t.Z}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
    for(auto p:{pose.Muzzle,pose.Sight,pose.Eject}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
}
extern "C" const char* gear_model(int mode,int part){
    return GearModel(EGearPose(mode),part);
}

extern "C" const char* sample_eject(int weapon,float spread,double* out){
    FArmState state; state.Weapon=weapon;
    const auto pose=ArmPose(state);
    const auto e=ArmEject(weapon,pose.Body,spread);
    const auto w=ArmDial(pose,weapon);
    for(auto p:{e.Start.P,e.Start.X,e.Start.Y,e.Start.Z,e.Out,w.Center,w.Normal,w.Up}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
    *out++=e.Delay;
    return e.Key;
}
extern "C" const char* round_model(int kind){return ArmRoundModel(kind);}

#include "ArmClimb.inl"
extern "C" const char* climb_model(int k){
    return k<2 ? ClimbMesh(k==0) : k<4 ? ClimbUpperMesh(k==2) : ClimbChestMesh();
}
static FClimbState trial_climb(const float* v){
    FClimbState state;
    state.Time=v[0];state.Height=v[1];state.Reach=v[2];state.Rung=v[3];
    state.Total=v[4];state.Mount=v[5];state.Dismount=v[6];state.Speed=v[7];state.Boarding=v[8]>.5f;
    return state;
}
extern "C" const char* climb_hand(int left,float* v){
    FClimbState state=trial_climb(v);
    return ClimbMesh(left!=0,state);
}
extern "C" void sample_climb(float* v,double* out){
    FClimbState state=trial_climb(v);
    const auto pose=ClimbPose(state);
    for(const auto& t:{pose.Left,pose.Right,pose.UpperLeft,pose.UpperRight,pose.Chest})
    for(auto p:{t.P,t.X,t.Y,t.Z}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
}

#include "Fittings.inl"
#include "ArmMotion.inl"
extern "C" const char* fit_model(int w,int kit,int slot){
    if(slot==-1)return BWFit::LowCan(w);
    if(slot==-2)return BWFit::Pickup(kit);
    const auto f=BWFit::Pose(w,7,0,true,kit,.5f);
    return slot==5 ? f.Hand : f.Mesh[slot];
}
extern "C" void sample_fit(float* v,double* out,const char** names){
    FArmState s;
    s.Weapon=int(v[0]);s.Time=v[1];s.Aim=v[2];s.Sprint=v[3];s.Lower=v[4];s.Reload=v[5];s.Shot=v[6];s.Kick=v[7];s.Walk=v[8];s.Step=v[9];s.Side=v[10];s.LookX=v[11];s.LookY=v[12];s.Impact=v[13];s.Air=v[14];s.Inspect=v[15];s.bEmpty=v[16]>.5f;
    FArmPose pose=ArmPose(s);
    const auto f=BWFit::Pose(s.Weapon,int(v[17]),v[18],v[19]>.5,int(v[20]),v[21]);
    BWMotion::FState motion;
    motion.Bash=v[22];motion.Wall=v[23];motion.Slide=v[24];motion.Prone=v[25];
    motion.Crawl=v[26];motion.Stride=v[27];motion.Lean=v[28];motion.bContact=v[29]>.5f;
    BWMotion::Animate(s,pose,motion);
    BWFit::Animate(s,pose,f);
    for(const auto& t:{pose.Body,pose.Mag,pose.Bolt,pose.Left,pose.Right})
    for(auto p:{t.P,t.X,t.Y,t.Z}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
    for(int k=0;k<5;k++) {
        const auto t=f.Local[k]*pose.Body;
        for(auto p:{t.P,t.X,t.Y,t.Z}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
        names[k]=f.Mesh[k];
    }
    names[5]=f.Hand;
    for(auto p:{pose.Muzzle,pose.Sight,pose.Eject,pose.Body.TransformPosition(f.Light)}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
    *out++=f.Fov;
    *out++=f.Radius;
}
extern "C" void sample_strike(int weapon,double* out){
    const auto& hit=BWMotion::Strike(weapon);
    for(auto p:{hit.Point,hit.Location}){*out++=p.X;*out++=p.Y;*out++=p.Z;}
}

#include "ArmNight.inl"
extern "C" const char* night_pickup(){return BWNight::Pickup();}
extern "C" void sample_night(int mode,float blend,double* out,const char** names){
    const auto p=mode?BWNight::Helmet(blend,mode==2):BWNight::Pose(blend);
    for(const auto& t:p.Local)for(auto v:{t.P,t.X,t.Y,t.Z}){
        *out++=v.X;*out++=v.Y;*out++=v.Z;
    }
    for(int k=0;k<BWNight::Count;k++)names[k]=p.Mesh[k];
    *out++=p.Sight.X;*out++=p.Sight.Y;*out++=p.Sight.Z;
    *out++=p.Radius;*out++=p.Lens;*out++=p.Fov;
}

#include "FireSupport.inl"
extern "C" void sample_support(int action,const float* v,double* out,const char** names){
    FGearState state;
    state.Time=v[0];state.Phase=v[1];state.Blend=v[2];state.LookX=v[3];state.LookY=v[4];
    state.Forward=v[5];state.Side=v[6];state.ThrowHold=v[7];state.ShortThrow=v[8]>.5f;
    const auto kind=static_cast<BWSupport::EAction>(action);
    const auto p=BWSupport::Pose(kind,state);
    for(const auto& t:p.Local)for(auto w:{t.P,t.X,t.Y,t.Z}){
        *out++=w.X;*out++=w.Y;*out++=w.Z;
    }
    for(int k=0;k<BWSupport::Count;k++)names[k]=p.Mesh[k];
    names[5]=BWSupport::Pickup(kind);names[6]=BWSupport::World(kind);
    *out++=p.Release.X;*out++=p.Release.Y;*out++=p.Release.Z;*out++=p.Press;
    *out++=BWSupport::Duration(kind);*out++=BWSupport::Trigger(kind);
    *out++=BWSupport::Floor(kind);*out++=BWSupport::Seat;
}
