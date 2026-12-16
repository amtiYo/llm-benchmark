#define RIPTIDE_POSE_VEHICLES 1
#include "SuitRay.h"
#include <cassert>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>

using namespace SuitPoses;
using Tide::RayPoses::FState;
using Tide::RayPoses::Grip;
using Tide::RayPoses::Pedal;
using Tide::RayPoses::Eye;

namespace
{
struct Instance
{
    std::string Name;
    FTransform Pose;
};

struct Pose
{
    std::vector<Instance> Items;

    Pose(const FState& State, const FRider& Pilot)
    {
        RayDriver(State, Pilot, [this](const char* Name, const FTransform& Transform)
        {
            const double Det = FVector::CrossProduct(Transform.x, Transform.y) | Transform.z;
            assert(Det>.52 && Det<1.6 && Transform.p.Size()<2.3);
            Items.push_back({Name, Transform});
        });
    }

    const FTransform& Find(const std::string& Name, int I=0) const
    {
        for (auto& Item : Items)
        {
            if (Item.Name==Name && !I--) return Item.Pose;
        }
        std::cerr << "Missing rig component " << Name << '\n';
        std::abort();
    }
};

const std::vector<FVector>& points(const std::string& Name)
{
    static std::map<std::string,std::vector<FVector>> Cache;
    auto& Data = Cache[Name];
    if (!Data.empty()) return Data;
    std::ifstream File("Content/Forge/"+Name+".rip",std::ios::binary);
    if (!File.good()) std::cerr << "Missing model " << Name << '\n';
    assert(File.good());
    unsigned Header[3]{};
    File.read(reinterpret_cast<char*>(Header),sizeof(Header));
    assert(Header[0]==0x31504952u && Header[1]>0);
    Data.reserve(Header[1]);
    for (unsigned I=0; I<Header[1]; ++I)
    {
        float Raw[13]{};
        File.read(reinterpret_cast<char*>(Raw),sizeof(Raw));
        Data.emplace_back(Raw[0],Raw[1],Raw[2]);
    }
    assert(File.good());
    return Data;
}

void same(FVector A, FVector B)
{
    if ((A-B).Size()>1.e-7)
    {
        std::cerr << "Disconnected joint by " << (A-B).Size() << " m\n";
        std::abort();
    }
}

void sweep()
{
    int Cases = 0;
    double Upper = 0., Lower = 0., Smallest = 2.;
    double MostBend = 1.;
    std::set<std::string> Names;
    for (double Range : {-1., 5., 35., 125., 180.})
    for (int Wheel=-5; Wheel<=5; ++Wheel)
    for (int Lever=-2; Lever<=2; ++Lever)
    for (int Cushion=-2; Cushion<=2; ++Cushion)
    for (int Phase=0; Phase<4; ++Phase)
    for (double Look : {-93.,0.,93.})
    for (double LookUp : {-77.,0.,45.})
    for (double Pace : {0.,48.})
    {
        FState S;
        S.Steer=Wheel*.2;
        S.Thrust=Lever*.5;
        S.Speed=Pace;
        S.Lift=Cushion*.5;
        S.Cockpit=Range<0.;
        S.Boosting=Pace>40. && Lever>0;
        FRider R;
        R.Variant=Phase;
        R.Distance=std::max(0.,Range);
        R.Time=Phase*2.365+.41;
        R.LookYaw=Look;
        R.LookPitch=LookUp;
        R.Brake=Phase&1 ? 1. : 0.;
        const Pose Model(S,R);
        ++Cases;
        const bool Mid=Range>25.;
        const bool Far=Range>96.;
        const int Count = Range>156. ? 2 : Far ? 6 : Mid ? 14 : S.Cockpit ? 13 : 18;
        assert(int(Model.Items.size())==Count);
        if (Wheel==0 && Lever==0 && Cushion==0)
        {
            for (auto& P : Model.Items) Names.insert(P.Name);
        }
        auto Crew = [&](int Number, int I=0)->const FTransform&
        {
            return Model.Find(Detail::RunnerPart(Number,Mid,Phase),I);
        };
        if (!S.Cockpit)
        {
            same(Crew(9).p, Crew(5).TransformPosition(FVector(.012,0.,.595)));
            if (Range>156.) continue;
        }
        const RayRiding::FSeated Body(S,R);
        for (int I=0; I<2; ++I)
        {
            const bool Right = I!=0;
            const double Side = Right ? 1. : -1.;
            const auto Handle = Grip(Right,S);
            const auto Control = Pedal(Right);
            const FVector Wrist = Handle.TransformPosition(FVector(-.080,.061*Side,0.));
            const auto& Arm = Crew(0,I);
            same(Arm.p,Body.Shoulder(Side,S.Cockpit));
            const FVector Elbow = Arm.TransformPosition(FVector(0.,0.,-.308));
            const FVector Out = (Wrist-Elbow).GetSafeNormal();
            Upper = std::max(Upper,(Arm.p-Elbow).Size()/.308);
            Lower = std::max(Lower,(Wrist-Elbow).Size()/(S.Cockpit ? .354 : .292));
            Smallest = std::min(Smallest,Elbow.Z);
            MostBend = std::min(MostBend,Out|Handle.x);
            if (Far)
            {
                same(Elbow,Crew(1,I).p);
                same(Wrist,Crew(1,I).TransformPosition(FVector(0.,0.,-.292)));
                continue;
            }
            const std::string HandName = S.Cockpit
                ? (Right ? "suit_drive_r" : "suit_drive_l")
                : std::string("suit_runner_palm_")+(Right ? "r" : "l")+(Mid ? "_mid" : "");
            const auto& Hand = Model.Find(HandName);
            same(Wrist,Hand.p);
            same(Handle.p,Hand.TransformPosition(FVector(.080,-.061*Side,0.)));
            same(Handle.z,Hand.z);
            if (S.Cockpit)
            {
                const auto& Sleeve = Model.Find(Right ? "suit_arm_r" : "suit_arm_l");
                same(Wrist,Sleeve.p);
                same(Elbow,Sleeve.TransformPosition(FVector(-.451,0.,0.)));
            }
            else
            {
                const auto& Sleeve = Model.Find(Mid ? "suit_runner_wrist_mid" : "suit_runner_wrist", I);
                same(Elbow,Sleeve.p);
                same(Wrist,Sleeve.TransformPosition(FVector(0.,0.,-.292)));
            }
            const auto& Leg = S.Cockpit ? Model.Find(Lower::Thigh(Right)) : Crew(2,I);
            const auto& Shin = S.Cockpit ? Model.Find("suit_fp_shin",I) : Crew(3,I);
            const auto& Foot = S.Cockpit ? Model.Find(Lower::Boot(Right)) : Crew(4,I);
            same(Shin.p,Leg.TransformPosition(FVector(0.,0.,-.440)));
            same(Foot.p,Shin.TransformPosition(FVector(0.,0.,-.414)));
            same(Control.p,Foot.TransformPosition(FVector(.047,0.,Mid ? -.080 : -.082)));
            same(Control.z,Foot.z);
        }
    }
    for (auto& Name : Names) assert(!points(Name).empty());
    std::cout << Cases << " sweeps, " << Names.size() << " mesh references, stretch factors "
              << Upper << " / " << Lower << ", minimum elbow height " << Smallest
              << " m, forearm to palm maximum bend " << std::acos(MostBend)/FMath::Radian << " degrees\n";
    assert(Upper<1.12 && Lower<1.12 && Smallest>1.09);
    assert(MostBend>std::cos(34.*FMath::Radian));
}

void geometry()
{
    double Clearance=2., Knee=2., Deck=2., Floor=2., Screen=2., TreadError=0.;
    double VisibleFraction[4]{1.,1.,1.,1.};
    int Samples=0;
    for (int Wheel=-2; Wheel<=2; ++Wheel)
    for (int Lever=-1; Lever<=1; ++Lever)
    for (int Cushion=-1; Cushion<=1; ++Cushion)
    for (int Mode=0; Mode<3; ++Mode)
    for (int Run=0; Run<2; ++Run)
    {
        FState S;
        S.Steer=Wheel*.5;
        S.Thrust=Lever;
        S.Lift=Cushion;
        S.Speed=Run*47.;
        S.Cockpit=Mode==0;
        FRider Pilot;
        Pilot.Variant=(Wheel+3)%4;
        Pilot.Time=.65+Wheel*1.381;
        Pilot.LookYaw=Wheel*46.;
        Pilot.LookPitch=Lever*37.;
        Pilot.Distance=Mode==2 ? 35. : 1.;
        Pilot.Brake=Run ? 1. : .0;
        Pose Model(S,Pilot);
        ++Samples;
        for (auto& Part : Model.Items)
        {
            const bool Hand = Part.Name.starts_with("suit_drive");
            const bool Thigh = Part.Name.find("thigh")!=std::string::npos;
            const bool Boot = Part.Name.find("boot")!=std::string::npos;
            const bool Arm = Part.Name.find("arm_")!=std::string::npos ||
                             Part.Name.find("wrist")!=std::string::npos;
            if (!S.Cockpit && !Arm && !Boot && !Thigh) continue;
            int Seen[4]{};
            double Heel=2., Toe=2.;
            const auto Foot = Pedal(Part.Pose.p.Y>0.);
            const auto Frame = FTransform(FRotator(-12.,0.,0.),Eye());
            for (const auto& Vertex : points(Part.Name))
            {
                const auto P = Part.Pose.TransformPosition(Vertex);
                const double Width = std::abs(P.Y);
                if (S.Cockpit)
                {
                    const auto Delta = P-Eye();
                    Clearance=std::min(Clearance,Delta.Size());
                    const double Fwd = Delta|Frame.x;
                    if (Hand && Fwd>.02)
                    {
                        const double Vert = std::abs((Delta|Frame.z)/Fwd);
                        const double Horiz = Width/Fwd;
                        for (int A=0; A<4; ++A)
                        {
                            const double AR = A==0 ? 1.6 : A==1 ? 16./9. : A==2 ? 21./9. : 2.4;
                            const double Lens = std::max(1.15,.68*AR);
                            if (Horiz<Lens && Vert<Lens/AR) ++Seen[A];
                        }
                    }
                    if (Delta.X>.02 && Delta.Z/Delta.X>-.69 && Delta.Z/Delta.X<-.36)
                        Screen=std::min(Screen,Width/Delta.X);
                }
                if (Thigh && P.X>.209 && P.X<.526 && P.Z>.907)
                    Knee=std::min(Knee,.234-Width);
                if (Arm && P.X>-.22 && P.X<.16 && Width>.306 && Width<.454)
                    Deck=std::min(Deck,P.Z-.99);
                if (Boot)
                {
                    const auto Off = P-Foot.p;
                    const double Contact = Off|Foot.z;
                    if (std::abs(Off|Foot.y)<.064 && std::abs(Off|Foot.x)<.102)
                    {
                        if ((Off|Foot.x)<0.) Heel=std::min(Heel,Contact);
                        else Toe=std::min(Toe,Contact);
                    }
                    Floor=std::min(Floor,P.Z);
                }
            }
            if (Boot)
                TreadError=std::max({TreadError,std::abs(Heel),std::abs(Toe)});
            if (Hand)
                for (int A=0; A<4; ++A)
                    VisibleFraction[A]=std::min(VisibleFraction[A],double(Seen[A])/points(Part.Name).size());
        }
    }
    std::cout << Samples << " posed meshes. Minimum cockpit eye distance " << Clearance
              << " m, central gauge clearance " << Screen << ", knee tolerance " << Knee
              << " m, cuff clearance above armrest " << Deck << " m, sole height " << Floor
              << " m, maximum pedal tread error " << TreadError << " m\n";
    assert(Clearance>.22 && Knee>.0 && Deck>.032 && Floor>.55 && Screen>.51 && TreadError<.00001);
    std::cout << "Smallest projected fraction per hand at 16:10, 16:9, 21:9 and 2.4:1";
    for (double F : VisibleFraction)
    {
        std::cout << "  " << 100.*F << "%";
        assert(F>.09);
    }
    std::cout << '\n';
}

void output(FVector at)
{
    std::cout << '[' << at.X << ',' << at.Y << ',' << at.Z << ']';
}

void output(const FTransform& t)
{
    std::cout << '[' << t.x.X << ',' << t.y.X << ',' << t.z.X << ',' << t.p.X << ','
              << t.x.Y << ',' << t.y.Y << ',' << t.z.Y << ',' << t.p.Y << ','
              << t.x.Z << ',' << t.y.Z << ',' << t.z.Z << ',' << t.p.Z << ",0,0,0,1]";
}

void study(int argc, char** argv)
{
    bool First = true;
    FState State;
    FRider Pilot;
    State.Charge = .69;
    State.Spin = 17.;
    Pilot.Variant = 2;
    const bool Wide = std::string(argv[1])=="wide";
    const int Width = Wide ? 1120 : 960;
    const int Height = Wide ? 480 : 600;
    const double DefaultLens = 2.*std::atan(std::max(1.15,.68*Width/Height))/FMath::Radian;
    std::cout << std::setprecision(10) << "{\"size\":[" << Width << ',' << Height
              << "],\"samples\":5,\"frames\":[";
    auto Frame = [&](std::string Name, FVector At, FVector Target, double Fov)
    {
        if (argc > 2 && std::find(argv+2,argv+argc,Name) == argv+argc) return;
        const FTransform Mount = Tide::RayPoses::Mount(State, FTransform::Identity);
        if (!First) std::cout << ',';
        First = false;
        std::cout << "{\"id\":\"ray_" << (Wide ? "wide_" : "") << Name << "\",\"fov\":" << Fov << ",\"eye\":";
        output(Mount.TransformPosition(At));
        std::cout << ",\"look\":";
        output(Mount.TransformPosition(Target));
        std::cout << ",\"objects\":[";
        bool Comma = false;
        bool Cabin = false;
        auto Emit = [&](const char* Key, const FTransform& Pose)
        {
            if (Comma) std::cout << ',';
            if (std::string(Key)=="fleet_ray_cabin") Cabin = true;
            Comma = true;
            std::cout << "{\"name\":\"" << Key << "\",\"matrix\":";
            output(Pose * Mount);
            std::cout << '}';
        };
        Tide::RayPoses::Draw(State, Emit);
        assert(Cabin == State.Cockpit);
        RayDriver(State, Pilot, Emit);
        std::cout << "]}";
    };
    auto Cockpit = [&](std::string Name, double Pitch=-12., double Yaw=0.)
    {
        State.Cockpit = true;
        Pilot.LookPitch = Pitch;
        Pilot.LookYaw = Yaw;
        Frame(Name, Eye(), Eye()+FRotator(Pitch, Yaw, 0.).RotateVector(FVector::ForwardVector), DefaultLens);
        State.Cockpit = false;
        Pilot.LookPitch = Pilot.LookYaw = 0.;
    };
    Pilot.Time = .36;
    Cockpit("view");
    Cockpit("pilot", -31.);
    Cockpit("lap", -74.);
    Cockpit("arm", -46., -58.);
    Cockpit("back", -26., 109.);
    Frame("side",{.03,-3.84,1.66},{0.,0.,1.271},42.);
    Frame("visor",{1.21,-1.21,1.88},{-.084,0.,1.52},54.);
    Frame("body",{3.89,-4.23,2.77},{-.01,0.,.952},52.);
    Frame("above",{.53,-.42,3.37},{-.03,0.,1.17},56.);
    Frame("palm",{.23,-.83,1.46},{.30,-.374,1.31},47.);
    Frame("knees",{.04,-.048,1.44},{.303,-.01,1.00},63.);
    State.Steer = 1.;
    State.Thrust = 1.;
    State.Speed = 45.;
    State.Boosting = true;
    State.Lift = .12;
    Pilot.Time = 5.;
    Cockpit("turn");
    Cockpit("turnlap",-49.);
    Cockpit("turnarm", -44., -48.);
    Pilot.LookYaw = 61.;
    Pilot.LookPitch = -8.;
    Frame("bank",{1.17,1.32,1.83},{.0,0.,1.449},54.);
    Frame("bankwide",{3.28,-2.62,2.095},{-.04,0.,1.21},46.);
    State.Lift = 1.;
    Frame("hop",{.216,3.28,1.92},{-.1,.0,1.35},43.);
    State.Thrust = -1.;
    State.Steer = -1.;
    State.Lift = -1.;
    State.Boosting = false;
    Pilot.Brake = 1.;
    Pilot.Time = 5.64;
    Cockpit("impact");
    Cockpit("brace",-67.);
    Cockpit("close",-33.,39.);
    Pilot.LookYaw = -78.;
    Pilot.LookPitch = -36.;
    Frame("landing",{.216,3.28,1.92},{-.1,.0,1.35},43.);
    Frame("compress",{1.57,-1.18,1.82},{-.063,.0,1.35},51.);
    Pilot.Distance = 32.;
    Frame("mid",{.216,3.28,1.92},{-.1,.0,1.35},43.);
    Pilot.Distance = 112.;
    Frame("far",{.216,6.32,1.92},{-.1,.0,1.07},54.);
    std::cout << "]}\n";
}
} // namespace

int main(int argc, char** argv)
{
    if (argc>1 && (std::string(argv[1])=="study" || std::string(argv[1])=="wide"))
        study(argc,argv);
    else
    {
        sweep();
        geometry();
    }
}
