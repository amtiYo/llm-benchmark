#include "TideWorld.h"
#include "Footprint.h"
#include "Boarding.h"
#include "Tuning.h"

namespace Tide
{
void FMatch::Drop(int32 Who)
{
    auto& A=Agents[Who];
    A.State=EState::Dive;
    A.Launch=Time;
    A.Lane=Roll(-.1,.1);
    if(A.CabinSeat>=0)A.Lane=Boarding::Lane(A.CabinSeat);
    A.Tip=FMath::Clamp(A.Pitch-19.,-77.,32.)-A.Pitch;
    A.P=Plane-FlightDir*1.05;
    if(A.CabinSeat>=0)A.P=Plane-FlightDir*2.39+Side(FlightDir)*A.Lane;
    A.Velocity=FlightDir*22.4;
    A.Standing=false;A.Eye=1.63;A.Join=Time;A.Chute=0.;A.AirTime=0;
    if(Who==0)
    {
        Look.Land=.48;Look.Shake=.21;
        Sound(TEXT("launch"),A.P,1.,1.,true);
    }
}
void FMatch::Glide(int32 Who,const FInput& Cmd)
{
    auto& A=Agents[Who];
    // The shaft holds pilots in a central stream. Once above the crown
    // they can open a canopy or carry their momentum past the station.
    if(SailGale(A,Cmd))return;
    double Lift=Time-A.LiftAt;
    if(Lift<3.36&&A.State==EState::Dive&&A.Join==A.LiftAt&&!(Cmd.Jump&&A.P.Z-SpringPoint.Z>57.))
    {
        double Freed=Step(54.7,63.,A.P.Z-SpringPoint.Z);
        V F=Dir(A.Yaw);
        V JetSteer=(F*Cmd.Forward+Side(F)*Cmd.Right).GetClampedToMaxSize(1.)*19.6;
        V Guide=FMath::Lerp(Flat(SpringPoint-A.P)*1.78,JetSteer,Freed);
        A.Velocity=FMath::Lerp(Flat(A.Velocity),Guide,1.-FMath::Exp(-Dt*6.7));
        A.Velocity.Z=62.1-17.5*Lift;
        A.P+=A.Velocity*Dt;
        A.AirTime=Lift;A.Eye=Damp(A.Eye,.93,6.,Dt);
        return;
    }
    // The corridor, ramp and exterior share a deck origin. Accelerate
    // through the lip before releasing into a fully steerable freefall.
    const double Age=Time-A.Launch;
    constexpr double ExitTime=.34;
    if(Age<.62)
    {
        A.Pitch=FMath::Clamp(A.Pitch+A.Tip*(Step(.064,.56,Age)-Step(.064,.56,Age-Dt)),-86.,80.);
        if(Age<ExitTime)
        {
            double T0=Age/ExitTime;
            double Along=A.CabinSeat<0?T0:Boarding::RampAge(Age)/ExitTime;
            double X=1.05+5.16*Along*(.39+.61*Along);
            double H=1.58*Step(2.34,6.6,X);
            A.P=Plane-FlightDir*X+Side(FlightDir)*(A.Lane*(A.CabinSeat>=0?1.:Smooth(T0)))-Z(H);
            A.Eye=1.63-.162*Step(.0,.47,T0)+.216*FMath::Sin(PI*T0)-.16*Step(.81,1.,T0);
            A.Velocity=FlightDir*(21.45-17.15*T0)+Side(FlightDir)*A.Lane-Z(6.7*Step(.3,.87,T0));
            A.AirTime=Age;
            return;
        }
    }
    double FloorZ=FMath::Max(0.,Floor(A.P,A.P.Z+.25,.32));
    double Alt=A.P.Z-FloorZ;
    // At dive speed a thin roof or turbine nacelle can enter the sweep
    // between ticks. Check the projected descent corridor before deployment.
    if(A.State==EState::Dive&&Alt>=62.)
    {
        V Lead=Flat(A.Velocity)*.17;
        for(int StepId=1;StepId<=4;++StepId)
        {
            V Ahead=A.P+Lead*StepId;
            double SurfaceZ=Floor(Ahead,A.P.Z+.65,1.28);
            Alt=FMath::Min(Alt,A.P.Z-SurfaceZ);
        }
    }
    A.AirTime+=Dt;
    bool Toggle=Cmd.Jump&&Time-A.Join>.62;
    if(A.State==EState::Dive&&(Alt<62.||Toggle))
    {
        A.State=EState::Chute; A.Join=Time;
        if(Who==0) Look.Land=.77;
        Sound(TEXT("canopy"),A.P,.95,Roll(.91,1.08),Who==0);
    }
    else if(A.State==EState::Chute&&Toggle&&Alt>88.)
    {
        A.State=EState::Dive; A.Join=Time;
        Sound(TEXT("launch"),A.P,.53,1.1,Who==0);
    }
    bool Chuting=A.State==EState::Chute;
    A.Chute=Damp(A.Chute,Chuting?1.:0.,9.,Dt);
    A.Eye=Damp(A.Eye,Chuting?1.52:.74,6.,Dt);
    V Forward=Dir(A.Yaw);
    V Wish=Forward*Cmd.Forward+Side(Forward)*Cmd.Right;
    if(Chuting)
    {
        double Push=Cmd.Run?1.18:1.;
        Wish=(Wish.GetClampedToMaxSize(1.)*18.6+Forward*4.4)*Push;
        Wish.Z=Cmd.Crouch?-16.6:Cmd.Run?-9.2:Cmd.Aim?-5.1:-6.92;
    }
    else
    {
        Wish=Wish.GetClampedToMaxSize(1.)*26.8+Forward*6.4;
        double Dive=Step(6,-81,A.Pitch);
        Wish.Z=Cmd.Run?-65.:-(32.+Dive*18.2);
    }
    if(Spout.Active)Wish+=CurrentWind(A.P)*(Chuting?.69:.29);
    A.Velocity=FMath::Lerp(A.Velocity,Wish,1.-FMath::Exp(-Dt*(Chuting?4.7:Age<.8?3.62:2.55)));
    V Old=A.P;
    Sweep(A.P,Flat(A.Velocity)*Dt,.34,1.45,.31);
    A.P.Z+=A.Velocity.Z*Dt;
    FloorZ=FMath::Max(0.,Floor(A.P,Old.Z+.38,.34));
    if(A.P.Z<=FloorZ+.014)
    {
        A.ImpactTime=Time;A.LandingForce=FMath::Clamp(-A.Velocity.Z/12.,.45,1.);
        A.P.Z=FloorZ;A.State=EState::Ground; A.Eye=1.61; A.Standing=true;
        A.Velocity=A.Velocity.GetSafeNormal2D()*FMath::Min(6.,A.Velocity.Size2D());
        A.Join=Time; A.Chute=0.;A.AirTime=0;
        A.Wet=Height(A.P)<-.72&&FloorZ<.16;A.Think=0;A.PathAt=0;A.Route.Reset();
        if(Who==0)
        {
            Look.Land=1.;Look.Shake=.23;
            double Best=1.e7;FString Landmark;
            for(const auto& S:Sites)
            {
                double D=V::Dist2D(A.P,S.Pos);if(D<Best){Landmark=S.Name;Best=D;}
            }
            if(Time-A.GustAt<48.||Time-A.LiftAt<48.)
                Tell(Best<160?Landmark:IslandName,TEXT("Redeployed"),1.86);
            else Tell(Best<160?Landmark:IslandName,TEXT("Find gear  /  Stay inside the eye"),3.45);
        }
        Burst(A.P,A.Wet?RGB(0x9de7ef):RGB(0xc8bc97),1,.71);
        Sound(A.Wet?TEXT("splash"):TEXT("land"),A.P,1.,1.,Who==0);
    }
}

void FMatch::Walk(int32 Who,const FInput& Cmd)
{
    FPilot& A=Agents[Who];
    if(A.Mantle.Active()){TraverseLedge(Who,Cmd);return;}
    V Old=A.P;
    V F=Dir(A.Yaw),S=Side(F);
    V InputDir=(F*Cmd.Forward+S*Cmd.Right).GetClampedToMaxSize(1.);
    const double FloorBefore=Floor(A.P,A.P.Z+.47);
    A.Wet=FloorBefore<-.81&&A.P.Z<=.34;
    if(!A.Wet)
    {
        A.Submerging=false;A.Returning=false;
        A.AirSupply=Sat(A.AirSupply+Dt*.46);
    }
    else if(Who==0&&!Automated&&A.Ladder<0&&Cmd.Crouch&&!A.Returning&&FloorBefore< -1.42&&A.AirSupply>.096)
    {
        if(!A.Submerging)
        {
            A.Submerging=true;A.Velocity.Z=-1.24;
            A.Eye=1.07;A.Slide=A.Med=A.Load=0.;Look.FloorOffset=0.;
            Sound(TEXT("submerge"),A.P,.81,1.,true);
        }
    }
    if(A.Wet&&A.Ladder<0&&!A.Submerging)
    {
        for(int I=0;I<Ladders.Num();++I)
        {
            const auto& L=Ladders[I];
            if(!Parts[L.Part].Active||V::DistSquared2D(L.Water,A.P)>1.3*1.3)continue;
            V Face=(L.Deck-L.Water).GetSafeNormal2D();
            if(Cmd.Jump||Cmd.Action||(InputDir|Face)>.51)
            {
                A.Ladder=I;A.Climb=0.;A.CatchPoint=A.P;
                A.Slide=A.Load=A.Med=0.;A.Sprinting=false;
                A.Velocity=V::ZeroVector;
                Sound(TEXT("splash"),A.P,.91,1.,Who==0);
                break;
            }
        }
    }
    if(A.Ladder>=0)
    {
        const auto& L=Ladders[A.Ladder];
        if(!Parts[L.Part].Active)A.Ladder=-1;
        else
        {
            A.Climb=Sat(A.Climb+Dt/.98);
            double K=A.Climb;
            V Landing=L.Deck;
            A.P=FMath::Lerp(A.CatchPoint,L.Water,Step(0.,.26,K));
            A.P=FMath::Lerp(A.P,Landing,Step(.58,1.,K));
            A.P.Z=Mix(A.CatchPoint.Z,Landing.Z,Smooth(K*1.29))+.106*FMath::Sin(K*UE_DOUBLE_PI);
            A.Eye=Damp(A.Eye,K>.72?1.61:1.28,7.,Dt);
            if(int(K*4.)>int((K-Dt/.98)*4.))
                Sound(TEXT("step_metal"),A.P,.64,Roll(.94,1.09),Who==0);
            if(K>=1.)
            {
                A.Ladder=-1;A.Wet=false;A.Standing=true;A.AirTime=0.;
                A.Velocity=(Landing-L.Water).GetSafeNormal2D()*.88;
                if(Who==0)Look.Land=.47;
            }
            return;
        }
    }
    if((Cmd.Jump||Cmd.JumpHeld)&&StartMantle(Who,Cmd,InputDir))return;
    A.Sprinting=Cmd.Run&&Cmd.Forward>.36&&!Cmd.Aim&&!Cmd.Fire&&!A.Wet&&A.Med<=0;
    if(Cmd.Crouch&&A.Sprinting&&A.Standing&&A.Slide<=0.&&A.Velocity.Size2D()>6.2&&A.Stamina>.24)
    {
        A.Slide=.78;A.Stamina-=.27;A.Velocity=InputDir.GetSafeNormal2D()*13.;
        Sound(TEXT("slide"),A.P,.62,1.,Who==0);
    }
    bool Sliding=A.Slide>0.;
    A.Slide=FMath::Max(0.,A.Slide-Dt);
    A.Stamina=Sat(A.Stamina+Dt*.177);
    const bool Duck=Cmd.Crouch||(!A.Wet&&Overhead(A.P,.342)<A.P.Z+1.785);
    double Desired=A.Wet?(Cmd.Run?5.8:4.):Sliding?.0:Duck?3.14:Cmd.Aim?3.85:A.Sprinting?8.45:5.48;
    if(A.Med>0.)Desired*=.65;
    V Goal=InputDir*Desired;
    if(Sliding)Goal=Flat(A.Velocity)*.93+InputDir*.14;
    double Rate=Sliding?10.:A.Wet?3.4:A.Standing?16.:5.6;
    A.Velocity.X=Damp(A.Velocity.X,Goal.X,Rate,Dt);
    A.Velocity.Y=Damp(A.Velocity.Y,Goal.Y,Rate,Dt);
    double Tall=A.Submerging?1.21:Duck||Sliding?1.21:1.79;
    double Eye=A.Wet?1.07:Sliding?.81:Duck?1.05:1.61;
    A.Eye=Damp(A.Eye,Eye,12.,Dt);
    if(Cmd.Jump&&!A.Submerging&&(A.Standing||A.AirTime<.115||A.Wet))
    {
        A.Velocity.Z=A.Wet?4.5:Sliding?6.95:6.28;
        A.AirTime=.15;A.Standing=false;A.Slide=0.;
        Sound(A.Wet?TEXT("splash"):TEXT("jump"),A.P,.7,Roll(.93,1.05),Who==0);
    }
    Sweep(A.P,Flat(A.Velocity)*Dt,.343,Tall,A.Wet?.67:.44);
    Traffic::Separate(*this,A.P,Old,Tall,A.Wet?.67:.44);
    double Support=Floor(A.P,FMath::Max(Old.Z+.49,FloorBefore+.46),.32);
    // On an uphill step the feet AND head move up. Reject a step before
    // the terrain presses the pilot into the underside of an outcrop.
    const bool Pinch=Support>Old.Z+.0001&&Support+Tall-.01>Overhead(A.P,.342);
    if((Pinch||(Support-Old.Z>.51&&Support-FloorBefore>.46))&&!A.Wet)
    {
        A.P.X=Old.X;A.P.Y=Old.Y;Support=FloorBefore;
    }
    bool Was=A.Standing;
    if(A.Submerging)
    {
        // The suit holds depth in neutral and returns to the surface on low
        // reserve. Vertical movement still respects overhead decks and the bed.
        double SurfaceLevel=Waves(A.P)-.77;
        double Bed=FMath::Max(-20.9,Support+.05);
        if(A.P.Z+1.07<.02)A.AirSupply=Sat(A.AirSupply-Dt/24.);
        if(A.AirSupply<.015)A.Returning=true;
        double Thrust=A.Returning?6.6:Cmd.JumpHeld||Cmd.Jump?5.4:Cmd.Crouch?-4.6:0.;
        A.Velocity.Z=Damp(A.Velocity.Z,Thrust,7.8,Dt);
        double Move=A.Velocity.Z*Dt;
        if(Move>0.)
        {
            V Top=A.P+Z(1.13);
            FTrace Above=Cast(Top,V::UpVector,.073+Move,Who,false);
            if(Above.Hit){Move=FMath::Max(.0,Above.D-.073);A.Velocity.Z=0.;}
        }
        A.P.Z+=Move;
        if(A.P.Z<=Bed){A.P.Z=Bed;A.Velocity.Z=FMath::Max(0.,A.Velocity.Z);}
        if(A.P.Z>=SurfaceLevel-.025&&(Thrust>0.||Bed>=SurfaceLevel-.05||!Cmd.Crouch))
        {
            A.P.Z=FMath::Max(Bed,SurfaceLevel);
            A.Submerging=false;A.Returning=false;A.Velocity.Z=0.;
            Sound(TEXT("resurface"),A.P,.79,1.,Who==0);
            if(Who==0){Look.Land=.38;Look.Spray=1.;}
        }
        A.Standing=true;A.AirTime=0.;
    }
    else if(A.Wet&&A.Velocity.Z<=0.&&A.P.Z<.05)
    {
        if(Support<-.83)Support=Waves(A.P)-.77;
        A.P.Z=Damp(A.P.Z,Support,8.,Dt);
        A.Velocity.Z=0.; A.Standing=true;
        A.AirSupply=Sat(A.AirSupply+Dt*.34);
    }
    else
    {
        A.Velocity.Z-=17.5*Dt;
        if(A.Velocity.Z>0.)
        {
            if(A.P.Z+Tall+.02+A.Velocity.Z*Dt>=Overhead(A.P,.342))A.Velocity.Z=0.;
        }
        if(Support<-.83&&A.P.Z<.2)Support=Waves(A.P)-.77;
        A.P.Z+=A.Velocity.Z*Dt;
        if(A.P.Z<=Support+((A.Standing&&A.Velocity.Z<0)?.27:.001))
        {
            double Speed=-A.Velocity.Z;
            A.P.Z=Support;A.Standing=true;A.Velocity.Z=0.;A.AirTime=0.;
            if(!Was&&Speed>3.1)
            {
                A.ImpactTime=Time;A.LandingForce=Sat(Speed/14.);
                if(Who==0) Look.Land=A.LandingForce;
                Sound(A.Wet?TEXT("splash"):TEXT("land"),A.P,Sat(Speed/9.),Roll(.9,1.07),Who==0);
                if(!A.Wet&&Speed>18.)HitPilot(Who,-1,(Speed-18.)*2.35,A.P);
            }
        }
        else {A.Standing=false;A.AirTime+=Dt;}
    }
    double Walked=V::Dist2D(A.P,Old);
    A.Travel+=Walked;
    A.StridePhase+=Walked*(A.Sprinting?1.74:2.03);
    A.SuitStride+=Walked*UE_DOUBLE_PI/FMath::Clamp(.50+.196*A.Velocity.Size2D(),.53,1.81);
    double Raise=Cmd.Aim||Cmd.Fire||Time-A.LastShot<.75?1.:.0;
    A.SuitReady=Damp(A.SuitReady,Raise,Raise>.5?16.1:5.7,Dt);
    A.Foot+=Walked;
    if(A.Foot>(A.Sprinting?1.89:1.53)&&A.Standing&&!Sliding&&!A.Submerging)
    {
        A.Foot=0.;
        bool Indoors=A.P.Z>Height(A.P)+.12;
        Sound(A.Wet?TEXT("splash"):Indoors?TEXT("step_metal"):TEXT("step_dirt"),A.P,A.Sprinting?.55:Cmd.Crouch?.17:.38,Roll(.85,1.15),Who==0);
    }
    if(A.Wet&&!Was&&Who==0)Sound(TEXT("splash"),A.P,.48,1.,true);
    // Gather consumables underfoot. Blasters and cases always require a choice.
    if(Who==0&&!Automated)
    {
        for(int I=0;I<Items.Num();++I)
        {
            auto& L=Items[I];if(!L.Active||L.Fall>0||V::DistSquared(L.P,A.P)>2.35)continue;
            if(!Clear(A.Eyes(),L.P))continue;
            if((L.Type==ELoot::Power&&A.Energy<295)||(L.Type==ELoot::Armor&&A.Shield<98)||(L.Type==ELoot::Medical&&A.Medkits<5))Take(Who,I);
        }
    }
}
}
