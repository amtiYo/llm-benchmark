// Fast offline smoke test for the independent, local vehicle rig. No engine needed.
#include <cassert>
#include <cmath>
#include <cstdio>
#include <set>
#include <string>
#include <fstream>
#include <cstdlib>
#include <cstdint>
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
    FQuat Q;FVector P;
    FTransform()=default;
    FTransform(FQuat q,FVector p):Q(q),P(p){}
};
#include "MotorPose.inl"
#include "Wreckage.inl"
#include "TankPose.inl"
#include "Aviation.inl"
#include "Interceptor.inl"
#include "Frigate.inl"
#include "Shipping.inl"
#include "Tactical.inl"
#include "Airlift.inl"
#include "Civilian.inl"
static void vector_row(const FVector& p){printf("%.12g %.12g %.12g ",p.X,p.Y,p.Z);}
static void matrix_row(const FQuat& q){
    vector_row(q.RotateVector(FVector(1,0,0)));
    vector_row(q.RotateVector(FVector(0,1,0)));
    vector_row(q.RotateVector(FVector(0,0,1)));
}
static void check_tank(std::set<std::string>& meshes){
    using namespace BWMotor;
    const auto& spec=BWTank::Spec();
    assert(spec.NumBoxes==7 && spec.NumBoxes<=MotorBoxes && MotorParts>=19);
    assert(std::abs(spec.WheelRadius-36.)<1.e-10);
    for(int j=0;j<spec.NumBoxes;j++){
        auto b=spec.Box[j];
        assert(b.Extent.X>0 && b.Extent.Y>0 && b.Extent.Z>0);
        assert(b.Center.Z>=b.Extent.Z && b.Center.Z+b.Extent.Z<=spec.Size.Z);
    }
    for(int i=0;i<3200;i++){
        FMotorState s;
        s.Yaw=i*16.87-3812.;
        s.Pitch=35.*std::sin(.141*i);
        s.Course=std::remainder(i*17.54-1076.,360.);
        s.Travel=31752.*std::sin(.134*i);
        s.Speed=3126.*std::sin(.075*i);
        s.Fire=(i%63)/62.;
        s.Inside=i%3==0;s.Low=i%5==1;
        const bool damaged=(i%7)<3;
        const bool low=s.Low && !s.Inside;
        const auto p=BWTank::Pose(s,damaged);
        assert(p.Count==(low?3:s.Inside?15:19) && p.Count<=MotorParts);
        assert(std::abs(p.Aim.Dot(p.Aim)-1.)<1.e-10);
        assert(std::abs(p.Aim.Z-std::sin(Radians*Limit(s.Pitch,spec.MinPitch,spec.MaxPitch)))<1.e-9);
        const auto t=Yaw(s.Yaw);
        const auto axis=FVector(-9,0,160)+t.RotateVector(FVector(142,0,61));
        assert(Length(p.Aux-axis-p.View.RotateVector(FVector(88,31,-6)))<1.e-8);
        assert(Length(p.Muzzle-axis-p.Aim*(545.-32.*s.Fire))<1.e-8);
        assert(Length(p.Eye-FVector(-9,0,160)-t.RotateVector(FVector(115,-62,142)))<1.e-8);
        auto wrap=s;wrap.Course+=360.;
        const auto other=BWTank::Pose(wrap,damaged);
        for(int j=0;j<p.Count;j++){
            auto& m=p.Part[j];
            assert(m.Atlas && m.Name);
            assert(std::string(m.Atlas)==((s.Inside && j>=6 && j<12)?"Arm":"MotTank"));
            const auto& q=m.Pose.Q;
            assert(std::abs(q.V.Dot(q.V)+q.W*q.W-1.)<1.e-10);
            assert(Length(m.Pose.P-other.Part[j].Pose.P)<1.e-8);
            meshes.emplace(m.Name);
        }
        if(low)continue;
        assert(std::string(p.Part[0].Name)==(damaged?"MotTankHit":"MotTank"));
        assert(std::string(p.Part[1].Name)==(damaged?"MotTankHeadHit":"MotTankHead"));
        assert(Length(p.Part[2].Pose.P-axis)<1.e-8);
        assert(Length(p.Part[3].Pose.P+p.Aim*545.-p.Muzzle)<1.e-8);
        if(s.Inside){
            for(int j:{6,9}){
                auto& grip=p.Part[j].Pose;
                auto& cuff=p.Part[j+1].Pose;
                auto& shoulder=p.Part[j+2].Pose;
                auto side=j==6?-1.:1.;
                auto wrist=grip.P+grip.Q.RotateVector(FVector(-6.83,side*3.54,-1.23));
                assert(Length(grip.P-p.Eye-p.View.RotateVector(FVector(26.,side*19.1,-15.86)))<1.e-7);
                assert(Length(wrist-cuff.P)<1.e-7);
                auto elbow=cuff.P-cuff.Q.RotateVector(FVector(30.3,0,0));
                assert(Length(elbow-shoulder.P-shoulder.Q.RotateVector(FVector(33,0,0)))<1.e-6);
            }
            auto az=(s.Course+s.Yaw)*Radians;
            auto up=(p.View*Yaw(31.)*Pitch(16.)).RotateVector(FVector(0,0,1));
            auto indicator=p.Part[12].Pose.Q.RotateVector(FVector(0,std::sin(az),std::cos(az)));
            assert(up.Dot(indicator)>1.-1.e-9);
            auto turret=s.Yaw*Radians;
            auto hull=p.Part[13].Pose.Q.RotateVector(FVector(0,std::sin(turret),std::cos(turret)));
            assert(up.Dot(hull)>1.-1.e-9);
            auto v=Limit(std::abs(s.Speed)*.036,0.,80.);
            auto mark=(-115.+v*230./80.)*Radians;
            auto tick=(p.View*Yaw(-31.)*Pitch(16.)).RotateVector(FVector(0,std::sin(mark),std::cos(mark)));
            assert(tick.Dot(p.Part[14].Pose.Q.RotateVector(FVector(0,0,1)))>1.-1.e-9);
        }else{
            for(int k=-3;k<=3;k++){
                const auto& road=p.Part[7+k].Pose;
                assert(std::abs(road.P.X-k*BWTank::AxleStep)<1.e-10);
                assert(std::abs(road.P.Z-36.-2.*BWTank::Rise)<1.e-10);
            }
            for(int side:{-1,1}){
                auto k=side<0?13:16;
                auto run=p.Part[k].Pose.P;
                auto distance=s.Travel-BWTank::HalfTrack*side*Radians*s.Course;
                assert(std::abs(run.X)<=BWTank::Shoe*.501);
                assert(std::abs(std::remainder(run.X+distance,BWTank::Shoe))<1.e-8);
                for(int l=1;l<3;l++){
                    auto r=p.Part[k+l].Pose.P;
                    assert(std::abs(r.Y-run.Y)<1.e-8);
                    assert(r.Z>=BWTank::Rise && r.Z<35.);
                }
            }
        }
    }
    printf("3,200 tank poses, differential tracks, operator arms, gauges and both muzzle sockets verified.\n");
}
static void check_wing(std::set<std::string>& meshes){
    using namespace BWMotor;
    using namespace BWAviation;
    const auto& spec=Spec();
    assert(spec.NumBoxes==8 && spec.NumBoxes<=MotorBoxes && MotorParts>=20);
    assert(std::abs(spec.WheelRadius-MainRadius)<1.e-10);
    for(int j=0;j<spec.NumBoxes;j++){
        auto b=spec.Box[j];
        assert(b.Extent.X>0 && b.Extent.Y>0 && b.Extent.Z>0);
        assert(b.Center.Z>=b.Extent.Z && b.Center.Z+b.Extent.Z<=spec.Size.Z);
        assert(std::abs(b.Center.Y)+b.Extent.Y<=Span*.5);
    }
    const FVector up(0,0,1),forward(1,0,0),across(0,1,0);
    for(int i=0;i<3200;i++){
        FMotorState s;
        s.Lift=std::sin(.491*i);
        s.Steer=std::sin(.262*i);
        s.Course=std::remainder(i*17.54-1076.,360.);
        s.Travel=31752.*std::sin(.134*i);
        s.Speed=20433.*std::sin(.075*i);
        s.Throttle=(i%63)/62.;
        s.Bank=179.*std::cos(.47*i);
        s.Rotor=32174.*std::cos(.163*i);
        s.Inside=i%3==0;s.Low=i%5==1;
        const bool damaged=(i%7)<3,low=s.Low && !s.Inside;
        const auto gear=Limit(.51+.63*std::sin(i*.18),.0,1.);
        const auto flaps=Limit(.42+.62*std::cos(i*.071),.0,1.);
        const auto power=Limit(.45+.64*std::cos(i*.126),.0,1.);
        const auto rudder=std::sin(i*.181);
        const auto pitch=79.*std::sin(i*.161);
        const auto altitude=i*297.431;
        const auto p=Pose(s,gear,flaps,rudder,damaged,pitch,altitude,power);
        assert(p.Count==(low?5:s.Inside?20:16) && p.Count<=MotorParts);
        assert(Length(p.Aim-forward)<1.e-10);
        assert(Length(p.View.RotateVector(forward)-forward)<1.e-10);
        assert(Length(p.Eye-Eye())<1.e-10 && p.Optic.X>Propeller().X+65.);
        assert(Length(p.Aux-FVector(193,235,111))<1.e-10);
        assert(Length(p.Muzzle-FVector(193,-235,111))<1.e-10);
        for(int j=0;j<2;j++)assert(Length(p.Rockets[j]-FVector(166,349*(2*j-1),103))<1.e-10);
        for(int j=0;j<p.Count;j++){
            auto& m=p.Part[j];
            assert(m.Atlas && m.Name);
            assert(std::string(m.Atlas)==((s.Inside && j>=5 && j<=11)?"Arm":"MotWing"));
            const auto& q=m.Pose.Q;
            assert(std::abs(q.V.Dot(q.V)+q.W*q.W-1.)<1.e-10);
            assert(std::isfinite(m.Pose.P.X+m.Pose.P.Y+m.Pose.P.Z));
            meshes.emplace(m.Name);
        }
        assert(std::string(p.Part[0].Name)==(low?"MotWingLow":damaged?"MotWingHit":"MotWing"));
        assert(std::string(p.Part[1].Name)==(s.Inside?"MotWingSpin":low?
            (power>.12?"MotWingBlurLow":"MotWingPropLow"):(power>.12?"MotWingBlur":"MotWingProp")));
        assert(Turning(s,power)==(s.Inside || power>.12));
        auto prop=p.Part[1].Pose.Q.RotateVector(up);
        assert(std::abs(prop.Y+std::sin(s.Rotor))<1.e-10 && std::abs(prop.Z-std::cos(s.Rotor))<1.e-10);
        if(s.Inside){
            for(int j:{5,8}){
                auto& grip=p.Part[j].Pose;
                auto& lever=p.Part[j==5?3:4].Pose;
                auto& cuff=p.Part[j+1].Pose;
                auto& shoulder=p.Part[j+2].Pose;
                auto side=j==5?1.:-1.;
                auto wrist=grip.P+grip.Q.RotateVector(FVector(-6.83,side*3.54,-1.23));
                assert(Length(grip.P-lever.P-lever.Q.RotateVector(up*(j==5?34.:29.)))<1.e-8);
                assert(Length(wrist-cuff.P)<1.e-7);
                auto elbow=cuff.P-cuff.Q.RotateVector(FVector(30.3,0,0));
                assert(Length(elbow-shoulder.P-shoulder.Q.RotateVector(FVector(33,0,0)))<1.e-6);
            }
            auto horizon=Panel(0).RotateVector(Spin(s.Bank).RotateVector(up));
            auto localHorizon=Pitch(-pitch).RotateVector(up);
            auto globe=p.Part[12].Pose.Q.RotateVector(localHorizon);
            assert(globe.Dot(horizon)>1.-1.e-9);
            auto az=s.Course*Radians;
            auto rose=p.Part[13].Pose.Q.RotateVector(FVector(0,std::sin(az),std::cos(az)));
            assert(Panel(-1).RotateVector(up).Dot(rose)>1.-1.e-9);
            double v=Limit(std::abs(s.Speed)*.036,0.,720.);
            double needles[3]={-138.+v*276./720.,.0036*altitude,.00036*altitude};
            double tape[3]={power,gear,flaps};
            for(int j=0;j<3;j++){
                double a=needles[j]*Radians;
                auto mark=Backup(j?1:-1).RotateVector(FVector(0,std::sin(a),std::cos(a)));
                assert(mark.Dot(p.Part[14+j].Pose.Q.RotateVector(up))>1.-1.e-9);
                auto slide=p.Part[17+j].Pose.P-Screen(1);
                assert(std::abs(slide.Dot(Panel(1).RotateVector(up))-(10.4*tape[j]-5.29))<1.e-8);
                assert(std::abs(slide.Dot(Panel(1).RotateVector(across))-(j-1)*5.48)<1.e-8);
            }
        }else{
            for(int side:{-1,1}){
                const int k=low?(side<0?3:4):(side<0?12:14);
                const auto& strut=p.Part[k].Pose;
                const auto main=strut.P+strut.Q.RotateVector(Main(side)-FVector(-40.,side*179.,129.8));
                if(gear==1.)assert(Length(main-Main(side))<1.e-8);
                if(gear==0.)assert(main.Z>120. && std::abs(main.Y)<90.);
                if(!low){
                    assert(Length(p.Part[k+1].Pose.P-main)<1.e-8);
                    auto chord=p.Part[side<0?4:6].Pose.Q.RotateVector(forward);
                    assert(std::abs(chord.Z-std::sin(38.*flaps*Radians)*std::cos(Dihedral*Radians))<1.e-9);
                    auto roll=p.Part[side<0?5:7].Pose.Q.RotateVector(forward);
                    assert(std::abs(roll.Z+std::sin(side*23.*s.Steer*Radians)*std::cos(Dihedral*Radians))<1.e-9);
                }
            }
            const auto& strut=p.Part[low?2:8].Pose;
            auto front=strut.P+strut.Q.RotateVector(Nose()-strut.P);
            if(gear==1.)assert(std::abs(front.Z-NoseRadius)<1.e-8);
            if(gear==0.)assert(front.Z>130. && front.X<146.);
            if(!low){
                assert(Length(front-p.Part[9].Pose.P)<1.e-8);
                auto rudderX=p.Part[2].Pose.Q.RotateVector(forward);
                auto elevatorX=p.Part[3].Pose.Q.RotateVector(forward);
                assert(std::abs(rudderX.Y+std::sin(24.*rudder*Radians))<1.e-9);
                assert(std::abs(elevatorX.Z+std::sin(25.*s.Lift*Radians))<1.e-9);
            }
        }
    }
    printf("3,200 Skua poses, folded and extended gear, flight controls, pilot arms and cockpit verified.\n");
}
static void check_interceptor(std::set<std::string>& meshes){
    using namespace BWMotor;
    using namespace BWInterceptor;
    assert(Spec().NumBoxes==8 && Spec().NumBoxes<=MotorBoxes && MotorParts>=20);
    for(int t=0;t<4096;++t) {
        FMotorState s;
        s.Yaw=3619.7*std::cos(.138*t);
        s.Pitch=21.+38.*std::sin(.031*t);
        s.Course=std::remainder(3182.84*std::sin(.056*t),360.);
        s.Fire=(t%35)/34.;
        s.Throttle=std::sin(.071*t);
        s.Speed=s.Throttle*3011.;
        s.Steer=std::cos(.113*t);
        s.Rotor=t*.56;
        s.Low=t%7<3;s.Inside=t%3==0;
        bool low=s.Low && !s.Inside,damaged=t%2;
        auto p=Pose(s,damaged);
        assert(p.Count==(low?3:s.Inside?20:11) && p.Count<=MotorParts);
        assert(Length(p.Eye-Eye())<1.e-10);
        const auto y=Limit(std::remainder(s.Yaw,360.),-124.,124.);
        const auto a=Yaw(y)*Pitch(Limit(s.Pitch,-12.,53.));
        auto front=FVector(1,0,0),up=FVector(0,0,1);
        auto sight=a.RotateVector(front);
        auto axis=Turret()+Yaw(y).RotateVector(Trunnion());
        assert(Length(sight-p.Aim)<1.e-10);
        assert(Length(p.Muzzle-axis-sight*(232.-9.*s.Fire))<1.e-8);
        assert(Length(p.Aux-axis-a.RotateVector(FVector(109.,23.,-2.)))<1.e-8);
        assert(Length(p.Optic-axis-a.RotateVector(FVector(67.,-25.,13.)))<1.e-8);
        assert(std::string(p.Part[0].Name)==(low?"MotJetLow":damaged?"MotJetHit":"MotJet"));
        for(int i=0;i<p.Count;i++){
            auto& m=p.Part[i];
            assert(m.Atlas && m.Name);
            assert(std::string(m.Atlas)==((s.Inside && i>=8 && i<=14)?"Arm":"MotJet"));
            const auto& q=m.Pose.Q;
            assert(std::abs(q.V.Dot(q.V)+q.W*q.W-1.)<1.e-10);
            assert(std::isfinite(m.Pose.P.X+m.Pose.P.Y+m.Pose.P.Z));
            meshes.emplace(m.Name);
        }
        if(low)continue;
        assert(Length(p.Part[3].Pose.P+p.Aim*232.-p.Muzzle)<1.e-8);
        if(!s.Inside)for(int side:{-1,1}) {
            const auto& nozzle=p.Part[side<0?4:5].Pose;
            assert(Length(nozzle.P-Jet(side))<1.e-9);
            auto out=nozzle.Q.RotateVector(front);
            assert(std::abs(out.Y+std::sin(20.*Radians*s.Steer))<1.e-9);
            const auto& hood=p.Part[side<0?9:10].Pose;
            assert(Length(hood.P-nozzle.P-nozzle.Q.RotateVector(FVector(-27.,0.,14.)))<1.e-9);
            assert(std::abs(hood.Q.RotateVector(front).Z-std::sin(68.*Radians*Limit(-s.Throttle,0.,1.)))<1.e-9);
        }
        if(!s.Inside){
            assert(Length(p.Part[8].Pose.P-Radar())<1.e-9);
            continue;
        }
        auto line=Panel(1).RotateVector(FVector(0.,std::sin(s.Rotor),std::cos(s.Rotor)));
        assert(Length(p.Part[4].Pose.Q.RotateVector(up)-line)<1.e-8);
        auto mark=FVector(-1.91,16.55,Limit(s.Pitch,-12.,53.)*.26-4.48);
        assert(Length(p.Part[5].Pose.P-Screen(0)-Panel(0).RotateVector(mark))<1.e-8);
        for(int i:{9,12}){
            auto& grip=p.Part[i].Pose;
            auto& control=p.Part[i==9?6:7].Pose;
            auto& cuff=p.Part[i+1].Pose;
            auto& shoulder=p.Part[i+2].Pose;
            const double side=i==9?-1.:1.;
            auto wrist=grip.P+grip.Q.RotateVector(FVector(-6.83,side*3.54,-1.23));
            auto target=i==9?Spin(-34.).RotateVector(FVector(0,-17.42,0)):FVector(0,0,24.);
            assert(Length(grip.P-control.P-control.Q.RotateVector(target))<1.e-7);
            assert(Length(wrist-cuff.P)<1.e-7);
            auto elbow=cuff.P-cuff.Q.RotateVector(FVector(30.3,0,0));
            assert(Length(elbow-shoulder.P-shoulder.Q.RotateVector(FVector(33,0,0)))<1.e-6);
        }
        auto bearing=p.Part[16].Pose.Q.RotateVector(up);
        assert(Length(bearing-Panel(0).RotateVector(Spin(-y).RotateVector(up)))<1.e-9);
        auto heading=s.Course*Radians;
        auto north=p.Part[15].Pose.Q.RotateVector(FVector(0.,std::sin(heading),std::cos(heading)));
        assert(Length(north-Panel(0).RotateVector(up))<1.e-9);
        for(int i=-1;i<=1;++i){
            auto& needle=p.Part[18+i].Pose;
            double q=i?(630.+1650.*std::abs(s.Throttle)+i*s.Steer*84.)/2500.:std::abs(s.Speed)*.0194384449/60.;
            auto d=Spin(134.-268.*q).RotateVector(up);
            assert(Length(needle.P-Dial(i))<1.e-8);
            assert(Length(needle.Q.RotateVector(up)-Panel(-1).RotateVector(d))<1.e-8);
        }
    }
    printf("4,096 Lucerna poses, twin jet steering, reverse gates, gun, controls and grips verified.\n");
}
int main(int argc,char**argv){
    if(argc>1 && std::string(argv[1])=="--jet"){
        assert(argc==13);
        FMotorState s;
        s.Yaw=std::atof(argv[2]);s.Pitch=std::atof(argv[3]);
        s.Fire=std::atof(argv[4]);s.Course=std::atof(argv[5]);s.Speed=std::atof(argv[6]);
        s.Steer=std::atof(argv[7]);s.Throttle=std::atof(argv[8]);s.Rotor=std::atof(argv[9]);
        s.Inside=std::atoi(argv[10]);s.Low=std::atoi(argv[11]);
        auto p=BWInterceptor::Pose(s,std::atoi(argv[12]));
        vector_row(p.Eye);vector_row(p.Optic);vector_row(p.Muzzle);matrix_row(p.View);
        vector_row(p.Aux);printf("%d\n",int(BWInterceptor::UseSight(s)));
        for(int i=0;i<p.Count;i++){
            auto& m=p.Part[i];printf("%s %s ",m.Name,m.Atlas);
            vector_row(m.Pose.P);matrix_row(m.Pose.Q);puts("");
        }
        return 0;
    }
    if(argc>1 && std::string(argv[1])=="--wing"){
        assert(argc==19);
        FMotorState s;
        s.Steer=std::atof(argv[2]);s.Lift=std::atof(argv[3]);
        s.Throttle=std::atof(argv[4]);s.Course=std::atof(argv[5]);s.Bank=std::atof(argv[6]);
        s.Travel=std::atof(argv[7]);s.Speed=std::atof(argv[8]);s.Rotor=std::atof(argv[9]);
        s.Inside=std::atoi(argv[10]);s.Low=std::atoi(argv[11]);
        auto p=BWAviation::Pose(s,std::atof(argv[12]),std::atof(argv[13]),std::atof(argv[14]),
                      std::atoi(argv[15]),std::atof(argv[16]),std::atof(argv[17]),std::atof(argv[18]));
        vector_row(p.Eye);vector_row(p.Optic);vector_row(p.Muzzle);matrix_row(p.View);puts("");
        for(int i=0;i<p.Count;i++){
            auto& m=p.Part[i];printf("%s %s ",m.Name,m.Atlas);
            vector_row(m.Pose.P);matrix_row(m.Pose.Q);puts("");
        }
        return 0;
    }
    if(argc>1 && std::string(argv[1])=="--tank"){
        assert(argc==11);
        FMotorState s;
        s.Yaw=std::atof(argv[2]);s.Pitch=std::atof(argv[3]);
        s.Fire=std::atof(argv[4]);s.Course=std::atof(argv[5]);s.Travel=std::atof(argv[6]);
        s.Speed=std::atof(argv[7]);s.Inside=std::atoi(argv[8]);s.Low=std::atoi(argv[9]);
        auto p=BWTank::Pose(s,std::atoi(argv[10]));
        vector_row(p.Eye);vector_row(p.Optic);vector_row(p.Muzzle);matrix_row(p.View);puts("");
        for(int i=0;i<p.Count;i++){
            auto& m=p.Part[i];
            printf("%s %s ",m.Name,m.Atlas);
            vector_row(m.Pose.P);matrix_row(m.Pose.Q);puts("");
        }
        return 0;
    }
    if(argc>1 && std::string(argv[1])=="--preview"){
        assert(argc==13 || argc==14);
        FMotorState s;
        s.Kind=std::atoi(argv[2]);s.Yaw=std::atof(argv[3]);s.Pitch=std::atof(argv[4]);
        s.Steer=std::atof(argv[5]);s.Fire=std::atof(argv[6]);s.Gunner=std::atoi(argv[7]);
        s.Throttle=std::atof(argv[8]);s.Lift=std::atof(argv[9]);s.Speed=std::atof(argv[10]);
        s.Bank=std::atof(argv[11]);s.Inside=std::atoi(argv[12]);
        if(argc==14)s.Course=std::atof(argv[13]);
        auto p=MotorPose(s);
        vector_row(p.Eye);vector_row(p.Optic);vector_row(p.Muzzle);matrix_row(p.View);puts("");
        for(int i=0;i<p.Count;i++){
            auto& m=p.Part[i];
            printf("%s %s ",m.Name,m.Atlas);
            vector_row(m.Pose.P);matrix_row(m.Pose.Q);puts("");
        }
        return 0;
    }
    for(const auto& site:BWFrigate::Loot){
        assert(BWFrigate::OnDeck(site.X,site.Y,35.));
        for(const auto& b:BWFrigate::Solids)
            assert(std::abs(site.X-b.Center.X)>b.Extent.X+25 || std::abs(site.Y-b.Center.Y)>b.Extent.Y+25
                || site.Z+60. < b.Center.Z-b.Extent.Z);
    }
    for(const auto& site:BWFrigate::Ladders)assert(BWFrigate::OnDeck(site.X,site.Y));
    for(int i=0;i<800;i++){
        auto ship=BWFrigate::Pose(i*1.3,70.*std::sin(i*.1),i*2.7,.58);
        assert(std::abs(ship.Aim.Dot(ship.Aim)-1.)<1e-10);
    }
    printf("Frigate loot sites, boarding ladders and 800 turret poses verified.\n");
    std::set<std::string> meshes;
    double previous=0;
    for(int k=0;k<=7000;k++){
        double t=k*.001;
        auto p=BWAirlift::Pose(t);
        assert(p.Count==8 && p.Green==(t>=5.8));
        assert(p.Open>=previous && p.Open<=1.);
        previous=p.Open;
        if(t<=2.)assert(p.Open==0. && p.Tip.Z>234.);
        if(t>=5.8)assert(p.Open==1. && std::abs(p.Tip.X+1050)<1.e-6 && std::abs(p.Tip.Z+80)<1.e-6);
        auto& deck=p.Part[1].Pose;
        auto joint=deck.P+deck.Q.RotateVector(FVector(-255,0,0));
        auto delta=joint-p.Part[2].Pose.P;
        assert(delta.Dot(delta)<1.e-12);
        for(int i=3;i<7;i+=2){
            auto& barrel=p.Part[i].Pose;
            auto& rod=p.Part[i+1].Pose;
            auto axis=barrel.Q.RotateVector(FVector(-1,0,0));
            auto d=rod.P-barrel.P;
            auto z=d.Cross(axis);
            assert(z.Dot(z)<1.e-12 && d.Dot(axis)>246. && d.Dot(axis)<351.);
            auto pin=deck.P+deck.Q.RotateVector(FVector(-232,i==3?-182:182,13));
            assert((pin-rod.P).Dot(pin-rod.P)<1.e-12);
        }
        for(int i=0;i<p.Count;i++){
            assert(p.Part[i].Name!=nullptr);
            meshes.emplace(p.Part[i].Name);
        }
    }
    printf("7,001 cargo ramp poses, rod engagement, daylight and green light verified.\n");
    for(int k=0;k<=MotorJeep;k++){
        auto& spec=MotorSpec(k);
        assert(spec.NumBoxes<=MotorBoxes && spec.NumBoxes>0);
        for(int i=0;i<3200;i++){
            FMotorState v;
            v.Kind=k;v.Yaw=i*7.19-176.;v.Pitch=100*std::cos(.279*i);
            v.Rotor=i*.047;v.Travel=i*44.6-33500.;v.Fire=(i%63)/62.;
            v.Low=i%3==0;v.Inside=i%7==0;v.Gunner=i%2==0;v.Steer=std::sin(.03*i);
            v.Throttle=std::cos(.117*i);v.Lift=std::sin(.193*i);
            v.Speed=4210.*std::sin(i*.093);v.Bank=61.*std::cos(i*.071);
            v.Course=i*4.52-7200;
            auto p=MotorPose(v);
            assert(p.Count>0 && p.Count<=MotorParts);
            assert(std::abs(p.Aim.Dot(p.Aim)-1.)<1e-10);
            assert(std::isfinite(p.Eye.X+p.Eye.Y+p.Eye.Z));
            assert(std::isfinite(p.Muzzle.X+p.Muzzle.Y+p.Muzzle.Z));
            int arms=0,legs=0,cards=0;
            for(int part=0;part<p.Count;part++){
                auto q=p.Part[part].Pose.Q;
                assert(std::abs(q.V.Dot(q.V)+q.W*q.W-1.)<1e-10);
                assert(p.Part[part].Name!=nullptr);
                assert(p.Part[part].Atlas!=nullptr);
                meshes.emplace(p.Part[part].Name);
                std::string name(p.Part[part].Name);
                if(name.find("Card")!=std::string::npos){
                    // A true bearing on the painted rose must point at the
                    // fixed upper index, including a traversed APC sight.
                    using namespace BWMotor;
                    FQuat face=k==MotorAPC ? p.View*Yaw(-26.)*Pitch(17.) :
                               k==MotorBoat ? Yaw(-9.)*Pitch(-16.) :
                               k==MotorJeep ? Yaw(-12.)*Pitch(-13.) : Pitch(-23.);
                    auto angle=(v.Course+(k==MotorAPC ? v.Yaw : 0.))*Radians;
                    auto bearing=q.RotateVector(FVector(0,std::sin(angle),std::cos(angle)));
                    assert(face.RotateVector(FVector(0,0,1)).Dot(bearing)>1.-1.e-10);
                    cards++;
                }
                if(name=="MotSeated"){
                    assert(std::string(p.Part[part].Atlas)=="Arm");
                    legs++;
                }
                if(name=="MotGripL" || name=="MotGripR"){
                    assert(part+2<p.Count);
                    for(int j=0;j<3;j++)assert(std::string(p.Part[part+j].Atlas)=="Arm");
                    auto& grip=p.Part[part].Pose;
                    auto& cuff=p.Part[part+1].Pose;
                    auto& shoulder=p.Part[part+2].Pose;
                    auto wrist=grip.P+grip.Q.RotateVector(FVector(-6.83,name=="MotGripL"?-3.54:3.54,-1.23));
                    auto elbow=cuff.P-cuff.Q.RotateVector(FVector(30.3,0,0));
                    auto elbow2=shoulder.P+shoulder.Q.RotateVector(FVector(33,0,0));
                    assert(BWMotor::Length(wrist-cuff.P)<1.e-7);
                    assert(BWMotor::Length(elbow-elbow2)<1.e-6);
                    auto bend=grip.Q.RotateVector(FVector(1,0,0)).Dot(cuff.Q.RotateVector(FVector(1,0,0)));
                    assert(bend>.36);
                    arms++;
                }
            }
            assert(arms==(v.Inside?2:0));
            assert(cards==int(v.Inside && !(k==MotorJeep && v.Gunner)));
            assert(legs==int(v.Inside && k!=MotorAPC && !(k==MotorJeep && v.Gunner)));
        }
    }
    printf("12,800 poses verified, %zu distinct meshes.\n",meshes.size());
    check_tank(meshes);
    check_wing(meshes);
    check_interceptor(meshes);
    for(int k=0;k<=MotorJeep+4;++k){
        const auto& w=k>MotorJeep+2?BWInterceptor::Wreck(k==MotorJeep+4):
               k==MotorJeep+2?BWAviation::Wreck():k==MotorJeep+1?BWTank::Wreck():BWWreck::Spec(k);
        for(auto name:{w.Body,w.Low,w.Fragment})meshes.emplace(name);
        assert(w.Half.X>0 && w.Half.Y>0 && w.Half.Z>0);
        if(argc>1){
            std::ifstream f(std::string(argv[1])+"/"+w.Fragment+".bwm",std::ios::binary);
            std::uint32_t h[3]{};
            f.read(reinterpret_cast<char*>(h),sizeof h);
            assert(f && h[1]>0 && h[2]>0);
            for(std::uint32_t i=0;i<h[1];i++){
                float v[13];
                f.read(reinterpret_cast<char*>(v),sizeof v);
                assert(f && std::abs(v[0])<=w.Half.X && std::abs(v[1])<=w.Half.Y && std::abs(v[2])<=w.Half.Z);
            }
        }
    }
    if(argc>1)printf("All detached debris fit their local collision boxes.\n");
    for(const auto& ship:BWShipping::Fleet){
        meshes.emplace(ship.Body);
        assert(ship.Beam>0 && ship.Length>ship.Beam && ship.Height>0);
        assert(ship.Stack.Z>0. && ship.Stack.Z<=ship.Height);
        assert(ship.Stern.X>=-ship.Length*.5 && ship.Stern.X<ship.Stack.X);
        assert(ship.Bow.X<=ship.Length*.5 && ship.Bow.X>0);
        if(argc>1){
            std::ifstream f(std::string(argv[1])+"/"+ship.Body+".bwm",std::ios::binary);
            std::uint32_t h[3]{};
            f.read(reinterpret_cast<char*>(h),sizeof h);
            assert(f && h[1]>0 && h[2]>=6000 && h[2]<=18000);
            bool bow=false,stern=false,top=false;
            for(std::uint32_t i=0;i<h[1];i++){
                float v[13];
                f.read(reinterpret_cast<char*>(v),sizeof v);
                assert(f && std::abs(v[0])<=ship.Length*.5+16 && std::abs(v[1])<=ship.Beam*.5+16);
                assert(v[2]<=ship.Height);
                top|=v[2]>=ship.Height-1.;
                if(v[2]>=0)continue;
                bow|=std::abs(v[0]-ship.Bow.X)<1.;
                stern|=std::abs(v[0]-ship.Stern.X)<1.;
            }
            assert(bow && stern && top);
        }
    }
    if(argc>1)printf("Distant ship geometry and wakes verified for %d silhouettes.\n",BWShipping::Count);
    for(int k=0;k<BWTactical::Count;k++){
        auto& spec=BWTactical::Spec(k);
        assert(spec.NumBoxes>0 && spec.NumBoxes<=12);
        for(int j=0;j<spec.NumBoxes;j++){
            auto a=spec.Box[j].Extent;
            assert(a.X>0 && a.Y>0 && a.Z>0);
        }
        for(const TCHAR* name : {spec.Body,spec.Low,spec.Gear,spec.Prop})
            if(name)meshes.emplace(name);
    }
    std::set<std::string> civil;
    for(int k=0;k<BWCivil::Count;k++){
        for(int variant=0;variant<BWCivil::Variants+(k==BWCivil::Van);variant++){
            bool utility=variant==BWCivil::Variants;
            auto intact=utility?BWCivil::Utility():BWCivil::Spec(k,variant);
            auto burnt=utility?BWCivil::Utility(true):BWCivil::Spec(k,variant,true);
            assert(intact.Size.Z>burnt.Size.Z && burnt.Size.Z>112.);
            assert(intact.Wreck==std::string(burnt.Body) && intact.WreckLow==std::string(burnt.Low));
            for(const auto& row:{intact,burnt}){
                assert(row.NumBoxes==6 && row.Size.Y<row.Size.X);
                for(int j=0;j<row.NumBoxes;j++){
                    const auto& b=row.Box[j];
                    assert(b.Extent.X>0 && b.Extent.Y>0 && b.Extent.Z>0);
                    assert(std::abs(b.Center.X)+b.Extent.X<row.Size.X*.5+4.);
                    assert(std::abs(b.Center.Y)+b.Extent.Y<row.Size.Y*.5+4.);
                    assert(b.Center.Z+b.Extent.Z<=row.Size.Z);
                    if(j>=2)assert(std::abs(b.Center.Z-b.Extent.Z)<.01);
                }
                for(auto name:{row.Body,row.Low}){
                    meshes.emplace(name);
                    if(!civil.emplace(name).second || argc<2)continue;
                    std::ifstream f(std::string(argv[1])+"/"+name+".bwm",std::ios::binary);
                    std::uint32_t h[3]{};
                    f.read(reinterpret_cast<char*>(h),sizeof h);
                    assert(f && h[1]>0 && h[2]>0 && h[2]<(name==row.Low ? 12000u : 96000u));
                    bool grounded[4]{};
                    for(std::uint32_t i=0;i<h[1];i++){
                        float v[13];
                        f.read(reinterpret_cast<char*>(v),sizeof v);
                        assert(f && std::abs(v[0])<row.Size.X*.5+34.);
                        assert(std::abs(v[1])<row.Size.Y*.5+50.);
                        assert(v[2]>=-1.1 && v[2]<row.Size.Z+57.);
                        if(v[2]>1.1)continue;
                        for(int j=0;j<4;j++){
                            const auto& b=row.Box[j+2];
                            if(std::abs(v[0]-b.Center.X)<b.Extent.X &&
                               std::abs(v[1]-b.Center.Y)<b.Extent.Y+5.)
                                grounded[j]=true;
                        }
                    }
                    for(bool ok:grounded)assert(ok);
                }
            }
        }
    }
    assert(civil.size()==50);
    if(argc>1)printf("50 road vehicle meshes, six box placements and four ground contacts each verified.\n");
    for(const TCHAR* name:{"MotPlane","MotPlaneLow","MotHold","MotFrigate","MotFrigateLow",
                           "MotFrigateTurret","MotFrigateGun","MotFrigateRadar"})
        meshes.emplace(name);
    printf("%zu models in the full motor pool.\n",meshes.size());
    if(argc>1){
        for(const auto&m:meshes){
            std::ifstream f(std::string(argv[1])+"/"+m+".bwm",std::ios::binary);
            if(!f){printf("Missing: %s\n",m.c_str());return 2;}
        }
        printf("All referenced meshes present.\n");
    }
}
