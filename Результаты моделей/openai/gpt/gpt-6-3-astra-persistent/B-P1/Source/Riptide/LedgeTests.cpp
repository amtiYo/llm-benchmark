#include "Traversal.h"

namespace Tide
{
void FMatch::TestLedge(int& Passed,int& Failed)
{
    auto& A=Player();
    V Base(-988.,-942.,36.);
    V Axis=Dir(Hash(uint32(Seed)+48)*360.);
    auto At=[&](V Offset){return Base+Rot(Offset,Axis);};
    auto Expect=[&](bool OK,const TCHAR* Caption)
    {
        if(OK){++Passed;return;}
        ++Failed;
        UE_LOG(LogTemp,Display,TEXT("CHECK FAILED ledge %d / %s / @%s grip %.3f rise %.3f depth %.3f drop %.3f dt %.4f"),
            Seed,Caption,*Local(A.P-Base,Axis).ToString(),A.Mantle.Approach,A.Mantle.Rise,A.Mantle.Depth,A.Mantle.Drop,Dt);
    };
    auto Block=[&](V P,V Size)
    {
        int Part=Parts.AddDefaulted();
        Parts[Part].Pos=At(P);Parts[Part].Kind=EPart::Prop;
        AddShape({At(P),Size*.5,Axis,Part},Part);
        return Part;
    };
    auto Set=[&](double StartX,double StartY,double Rise)
    {
        Time+=.1;
        A=FPilot{};A.State=EState::Ground;A.Standing=true;A.P=At(V(StartX,StartY,.0));
        A.Yaw=AngleTo(Axis);A.Eye=1.61;A.Velocity=Axis*6.86;A.Gear[0]={0,1,25};
        A.Pitch=Rise>1.55?11.:-12.;
    };
    auto Key=[&](bool Jump=true)
    {
        FInput Cmd;Cmd.Forward=1.;Cmd.Jump=Jump;Cmd.JumpHeld=true;Cmd.Run=true;
        Time+=Dt;Real+=Dt;Walk(0,Cmd);
    };
    int Platform=Block(V(.0,.0,-.565),V(14.,9.,1.13));
    for(double Rate:{30.,60.,120.})
    {
        Dt=1./Rate;
        for(double Approach:{.344,.562,.907})
        {
            for(int I=0;I<7;++I)
            {
                bool Vault=I>=4;
                double Top[]={.612,1.22,1.69,2.098,.74,1.13,1.348};
                double Rise=Top[I],Depth=Vault?(I==4?.144:I==5?.61:1.094):2.73;
                int Shape=Block(V(Depth*.5,.0,Rise*.5),V(Depth,4.,Rise));
                Set(-Approach,.0,Rise);
                Key();
                const auto Grip=A.Mantle;
                Expect(Grip.Active()&&(Grip.Depth>0.)==Vault,Vault?TEXT("select vault"):TEXT("select pull up"));
                if(Grip.Active())
                {
                    bool Full=true;
                    int N=0;
                    while(A.Mantle.Active()&&N++<int(Rate*2.1))
                    {
                        V Old=A.P;
                        Key(false);
                        V Feet=A.P;
                        Full&=!Sweep(Feet,V::ZeroVector,.341,FMath::Clamp(A.Eye+.18,1.,1.78),.037);
                        Full&=V::Distance(Old,A.P)<.46;
                        Full&=!A.P.ContainsNaN()&&A.Eye>.36;
                    }
                    Expect(Full,TEXT("swept clearance and stable continuous motion"));
                    double EndZ=Vault?.0:Rise;
                    V TargetP=At(V(Grip.Depth+Grip.Advance,.0,EndZ));
                    Expect(!A.Mantle.Active()&&A.Standing&&V::Dist(TargetP,A.P)<.028&&
                           (Axis|A.Velocity)>.31&&FMath::Abs(A.Eye-1.61)<.003,TEXT("stand on intended exit with momentum"));
                }
                Parts[Shape].Active=false;
            }
        }
        int Wall=Block(V(1.,.0,.73),V(2.,4.,1.46));
        int Lintel=Block(V(.47,.0,2.48),V(1.43,4.,.23));
        Set(-.57,.0,1.46);Key();
        Expect(!A.Mantle.Active(),TEXT("overhead beam blocks finish"));
        Parts[Lintel].Active=false;
        Set(-.57,1.83,1.46);Key();
        Expect(!A.Mantle.Active(),TEXT("both hands need support"));
        Set(-.57,.0,1.46);Key();
        for(int I=0;I<int(Rate*.3);++I)Key(false);
        bool Caught=A.Mantle.Active();
        Parts[Wall].Active=false;
        Key(false);
        Expect(Caught&&!A.Mantle.Active()&&!A.Standing&&A.Velocity.Size()<=4.81,TEXT("release destroyed support"));
        int Cargo=Block(V(1.,.0,1.295),V(2.,4.,2.59));
        Set(-.528,.0,2.59);
        Key();
        bool Jumped=!A.Mantle.Active()&&!A.Standing;
        for(int I=0;I<int(Rate*.57)&&!A.Mantle.Active();++I)Key(false);
        Expect(Jumped&&A.Mantle.Active()&&A.Mantle.Rise<2.1,TEXT("jump and reach a higher face"));
        for(int I=0;I<int(Rate*2.)&&A.Mantle.Active();++I)Key(false);
        Expect(!A.Mantle.Active()&&A.Standing&&FMath::Abs(A.P.Z-Base.Z-2.59)<.009,TEXT("jump onto container"));
        Parts[Cargo].Active=false;
    }
    Parts[Platform].Active=false;
}
}
