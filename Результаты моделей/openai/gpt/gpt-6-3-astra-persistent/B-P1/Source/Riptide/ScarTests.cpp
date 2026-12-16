#include "TideWorld.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::TestScars(int& Passed,int& Failed)
{
    auto Verify=[&](bool OK,const TCHAR* Label)
    {
        if(OK){++Passed;return;}
        ++Failed;UE_LOG(LogTemp,Display,TEXT("CHECK FAILED %d %s / pilot %s"),Seed,Label,*Player().P.ToString());
    };
    if(Scars[0].Shell.IsEmpty())
    {
        Verify(false,TEXT("destruction assets present"));return;
    }
    const FSite* Airside=Sites.FindByPredicate([](const FSite& S){return S.Type==5;});
    if(!Airside)return;
    V Axis=Airside->Axis;
    auto Advance=[&](int Frames)
    {
        Dt=1./60.;
        for(int I=0;I<Frames;++I){Time+=Dt;UpdateDebris();}
    };
    for(int K:{0,3,2,4,1})
    {
        // Keep the entire footprint clear of the terminal and earlier blasts.
        Debris.Reset();
        bool Plane0=K==2,Boat=K==1;
        V Contact=Boat?V(1061.,-1058.,.0):Airside->Pos+Axis*(K==0?-35.:K==3?.0:K==4?-17.5:35.);
        V DropP=Contact+Z(Plane0?31.:!Boat&&Contact.Z<3.19?5.76:0.);
        int Index=Rides.AddDefaulted();
        FVehicle& Unit=Rides[Index];
        Unit.P=DropP;Unit.Yaw=Airside->Direction;Unit.Kind=EVehicle(K);Unit.Hull=MaxHull(Unit.Kind);
        auto& A=Player();A=FPilot{};A.State=EState::Ground;A.P=DropP;A.Shield=100.;
        Alive=3;Board(0,Index);
        HitVehicle(Index,-1,919.,Unit.P+Z(.41));
        Verify(A.Vehicle<0&&Unit.Driver<0&&!Unit.Active&&A.Alive()&&A.Shield<100.,TEXT("pilot separates from hull"));
        Verify(!Plane0||A.State==EState::Chute,TEXT("emergency canopy"));
        auto Locate=[&]()
        {
            return Debris.IndexOfByPredicate([&](const FWreckage& W){return W.Body&&W.Kind==K&&V::DistSquared2D(W.P,Contact)<8.*8.;});
        };
        Verify(Locate()>=0,TEXT("vehicle fragments"));
        if(Plane0)
        {
            Advance(65);int Slot=Locate();
            Verify(Slot>=0&&!Debris[Slot].Grounded&&Debris[Slot].P.Z<DropP.Z-3.,TEXT("airframe falls"));
        }
        if(Boat)
        {
            Advance(90);int Slot=Locate();
            Verify(Slot>=0&&Debris[Slot].Splash&&Debris[Slot].P.Z>.0-1.42,TEXT("waterline bob"));
            Advance(450);Slot=Locate();
            Verify(Slot>=0&&Debris[Slot].P.Z< -2.35,TEXT("sinking stern"));
            Advance(780);
            Verify(Locate()<0,TEXT("submerged boat retired"));
            continue;
        }
        A.P=Ground(Contact);A.State=EState::Ground;
        Advance(280);int Slot=Locate();
        bool Down=Slot>=0&&Debris[Slot].Grounded&&Parts.IsValidIndex(Debris[Slot].Support);
        Verify(Down,TEXT("grounded wreck collision"));
        if(!Down)continue;
        int Obstacle=Debris[Slot].Support;
        V CameToRest=Debris[Slot].P;
        Verify(Parts[Obstacle].Active&&!Parts[Obstacle].Shapes.IsEmpty()&&
            Floor(CameToRest,CameToRest.Z+3.,.124)>CameToRest.Z+.11,TEXT("wreck becomes cover"));
        V ClearPoint=A.P;
        Verify(!Sweep(ClearPoint,V::ZeroVector,.343,1.79,.44),TEXT("settled hull clears a pilot beneath it"));
        Crater(CameToRest,7.43);
        Advance(188);
        Slot=Locate();
        if(Slot>=0&&Debris[Slot].Grounded)
        {
            Verify(Debris[Slot].P.Z<CameToRest.Z-.46&&!Parts[Obstacle].Active,TEXT("second breach drops the cover"));
            Obstacle=Debris[Slot].Support;
            HitPart(Obstacle,921.,Debris[Slot].P);
            Advance(3);
            Verify(!Parts[Obstacle].Active&&Locate()<0,TEXT("wreckage can be cleared"));
        }
        else Verify(Slot<0||Debris[Slot].Splash,TEXT("wreck falls into flooded crater"));
    }
}
}
