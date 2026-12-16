#define RIPTIDE_POSE_VEHICLES 1
#include "SuitCockpit.h"
#include <iostream>
#include <cassert>
#include <string>
#include <fstream>
#include <vector>
#include <map>
#include <iomanip>
using namespace SuitPoses;
using Tide::InstrumentPoses::FState;
using Tide::InstrumentPoses::Eye;
using Tide::InstrumentPoses::Pedal;
using Tide::InstrumentPoses::Grip;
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

    Pose(const FState& State)
    {
        Cockpit(State, [this](const char* Name, const FTransform& Transform)
        {
            const double Det = FVector::CrossProduct(Transform.x, Transform.y) | Transform.z;
            assert(Det>.52 && Det<1.6 && Transform.p.Size()<4.1);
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


void preview()
{
   std::cout<<std::setprecision(9)<<R"({"size":[880,550],"samples":4,"frames":[)";
   bool comma=false;
   for(int kind=0;kind<3;++kind)
   for(int view=0;view<4;++view){
      FState state;
      state.Kind=kind;
      if(view==1||view==3){
          state.Steer=1.;state.Pitch=18.;state.Thrust=.7;
          state.Climb=9.;state.Roll=21.;state.Speed=51.;
      }
      const double pitch=view==0?(kind==2?-13.:-7.):view==1?-18.:view==2?-54.:-65.;
      const double yaw=view==2?-14.:view==3?24.:.0;
      const double fov=kind==2?101.:kind==1?99.:94.;
      const auto eye=Eye(kind);
      const auto center=eye+FRotator(pitch,yaw,0.).RotateVector({1.,0.,0.});
      if(comma)std::cout<<',';
      comma=true;
      std::cout << R"({"id":"driver_)"<<kind<<view<<R"(","fov":)"<<fov<<R"(,"eye":)";
      output(eye);
      std::cout << R"(,"look":)";
      output(center);
      std::cout << R"(,"objects":[)";
      bool first=true;
      auto emit=[&](const std::string& n,const FTransform& t){
          if(!first)std::cout<<',';
          first=false;
          std::cout<<R"({"name":")"<<n<<R"(","matrix":)";
          output(t);std::cout<<"}";
      };
      state.Speed=view==0?21.57:37.42;
      state.Charge=.74;
      state.Hull=.92;
      state.Altitude=184.;
      Tide::InstrumentPoses::Draw(state,emit);
      Cockpit(state, emit);
      std::cout<<"]}";
   }
   std::cout<<"]}\n";
}
}
int main(int argc,char**)
{
   if(argc>1){preview();return 0;}

   for(int kind=0;kind<3;++kind) {
      double minEl=1.,maxEl=-2.,maxStretch=0.,minK=1.,maxK=-1.,minGap=2.,minDot=1.,front=.0;
      bool Air=kind==2;
      FState State;
      State.Kind=kind;
      auto eye=Eye(kind);
      double horizontal=kind==2?101.:kind==1?99.:94.;
      double pitch=Air?-13.:-7.;
      double minProjected=1.,maxProjected=0.,minKnee=1.,pair=1.,side=0.;
      for(int st=-4; st<=4; ++st)
      for(int run=0; run<=1; ++run)
      for(int thrust=-1; thrust<=1; ++thrust)
      for(int climb=-1; climb<=1; ++climb)
      for(int roll=-1; roll<=1; ++roll)
      for(int p=-1; p<=1; ++p) {
         State.Steer=st*.25;
         State.Thrust=thrust;
         State.Roll=roll*44.;
         State.Speed=run*67.;
         State.Climb=climb*31.;
         State.Pitch=p*27.;
         const Pose frame(State);
         for(int i=0;i<2;++i){
            const auto upper=frame.Find("suit_runner_upper",i);
            const auto cuff=frame.Find(i?"suit_arm_r":"suit_arm_l");
            const auto glove=frame.Find(Air?(i?"suit_stick_r":"suit_stick_l"):(i?"suit_drive_r":"suit_drive_l"));
            const auto foot=frame.Find(i?"suit_fp_boot_r":"suit_fp_boot_l");
            const auto knee=frame.Find("suit_fp_shin",i);
            auto el=upper.TransformPosition({0,0,-.308});
            auto end=cuff.TransformPosition({-.451,0,0});
            minGap=std::min(minGap,(el-eye).Size());
            auto along=std::clamp(((knee.p-el)|(cuff.p-el))/((cuff.p-el)|(cuff.p-el)),0.,1.);
            minKnee=std::min(minKnee,(knee.p-el-(cuff.p-el)*along).Size());
            side=std::max(side,std::abs(el.Y));
            if(!i) pair=std::min(pair,(knee.p-frame.Find("suit_fp_shin",1).p).Size());
            minK=std::min(minK,knee.p.Z-eye.Z);
            maxK=std::max(maxK,knee.p.Z-eye.Z);
            minEl=std::min(minEl,el.Z-eye.Z);
            maxEl=std::max(maxEl,el.Z-eye.Z);
            maxStretch=std::max({maxStretch,upper.z.Size(),(el-cuff.p).Size()/.358});
            minDot=std::min(minDot,cuff.x.GetSafeNormal()|glove.x);
            same(el,end);same(glove.p,cuff.p);
            same(glove.TransformPosition({.080,(Air?.082:.061)*(i?-1.:1.),0}),Grip(i,State).p);
            same(foot.TransformPosition({.047,0,-.082}),Pedal(i,State).p);
            if(!run&&!climb&&!roll){
                auto cam=FTransform(FRotator(pitch,0,0),eye);
                auto& pts=points(Air?(i?"suit_stick_r":"suit_stick_l"):(i?"suit_drive_r":"suit_drive_l"));
                double visible=0.;
                for(auto& q:pts){
                    auto a=glove.TransformPosition(q)-eye;
                    double w=(a|cam.x)*std::tan(horizontal*.5*FMath::Radian);
                    if(std::abs(a.Y)<w && std::abs(a|cam.z)<w*.625)
                        visible++;
                }
                visible/=pts.size();
                maxProjected=std::max(maxProjected,visible);
                minProjected=std::min(minProjected,visible);
                if(!st&&!p&&!thrust)front=visible;
            }
         }
      }
      assert(minKnee>.16 && pair>.184 && side<.46 && minGap>.38 && minDot>.74 && front>.78 && maxStretch<1.09);
      printf("%.4f knee gap %.4f pair %.4f max span ",minKnee,pair,side);
      printf("%d elbow %.3f…%.3f stretch %.4f gap %.3f knee %.3f…%.3f bend %.2f glove %.1f%%…%.1f%% mid %.1f%%\n",kind,minEl,maxEl,maxStretch,minGap,minK,maxK,std::acos(minDot)/FMath::Radian,100*minProjected,100*maxProjected,100*front);
   }
}
