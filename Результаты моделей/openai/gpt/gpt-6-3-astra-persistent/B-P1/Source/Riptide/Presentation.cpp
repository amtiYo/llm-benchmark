#include "TideWorld.h"
#include "Boarding.h"
#include "Tuning.h"
#include "SuitPoses.h"
#include "SuitLegs.h"
#include "Traversal.h"
#include "SkylinePoses.h"
#include "Dart.h"
#include "Ray.h"

namespace Tide
{
namespace
{
bool Falling(const FPilot& A){return A.State==EState::Dive||A.State==EState::Chute;}
double RechargePose(const FPilot& A){return A.Load>.0&&A.Recharge>.0?Sat(1.-A.Load/A.Recharge):0.;}

void WriteSupport(FMesh& Mesh,V Eye,V A,V B,double Width,C Tint)
{
    V D=B-A;
    V Sideways=(D^(Eye-A)).GetSafeNormal(1.e-11,V::RightVector)*Width;
    V N=(Eye-A).GetSafeNormal();
    int I=Mesh.Add(A-Sideways,N,V2(0,0),Tint);
    Mesh.Add(A+Sideways,N,V2(1,0),Tint);
    Mesh.Add(B+Sideways,N,V2(1,1),Tint);
    Mesh.Add(B-Sideways,N,V2(0,1),Tint);
    Mesh.Quad(I,I+1,I+2,I+3);
}
void Rig(FMesh& Mesh,const V& Eye,const T& Wing,int Sign,V Toggle,bool Near)
{
    const V Anchors[]={V(-1.,.90,-.223),V(.986,.90,-.223),V(-1.004,2.7,-.589),
        V(.874,2.7,-.589),V(-1.01,4.5,-1.43),V(.65,4.5,-1.43)};
    V Riser=Toggle+(Wing.TransformPosition(V(.1,Sign*1.54,-.54))-Toggle)*.119;
    WriteSupport(Mesh,Eye,Toggle,Riser,Near?.0025:.018,RGB(0x2d3539));
    for(auto Local:Anchors)
    {
        Local.Y*=Sign;
        WriteSupport(Mesh,Eye,Riser,Wing.TransformPosition(Local),Near?.0025:.0075,RGB(0x535655));
    }
}
}
void FMatch::View(double Seconds)
{
    auto& A=Watch();
    auto& L=Look;
    bool Air=Falling(A),Ride=Rides.IsValidIndex(A.Vehicle);
    bool Cabin=A.State==EState::Flight;
    bool Grounded=A.State==EState::Ground;
    const bool Changed=Focus!=L.LastEye;
    L.LastEye=Focus;
    bool Scoped=!A.Submerging&&!A.Mantle.Active()&&A.Wish.X>.5&&((Grounded&&A.Load<=0.&&A.SwapTimer<.2&&A.Med<=0.&&A.Held().Id!=-1&&A.Boost<13.63)||Ride);
    L.Aim=Damp(L.Aim,Scoped?1.:0.,Scoped?16.8:21.,Seconds);
    if(L.Aim<.002)L.Aim=0.;
    const double Speed=A.Velocity.Size2D();
    L.Run=Damp(L.Run,Grounded&&A.Sprinting&&A.Standing?Sat(Speed/8.25):0.,10.,Seconds);
    L.Travel=Damp(L.Travel,Grounded&&A.Tram<0&&A.Standing&&A.Slide<=0.?Sat(Speed/5.6):0.,11.,Seconds);
    L.Spray=Damp(L.Spray,0.,1.24,Seconds);
    L.Land=Damp(L.Land,0.,7.6,Seconds);
    L.Shake=Damp(L.Shake,0.,9.2,Seconds);
    if(Spout.Active&&!Cabin&&!A.Submerging)
    {
        double NearGale=Spout.Strength*Step(69.,9.,V::Dist2D(A.P,Spout.At));
        if(NearGale>.001&&Overhead(A.P,.25)>A.P.Z+23.)
        {
            L.Shake=FMath::Max(L.Shake,NearGale*.24*(1.-L.Aim*.87));
            if(A.P.Z<6.&&Spout.At.Z<.1)L.Spray=FMath::Max(L.Spray,NearGale*.31);
        }
    }
    L.Hurt=Damp(L.Hurt,0.,3.45,Seconds);
    L.Hit=Damp(L.Hit,0.,5.18,Seconds);
    L.Kill=Damp(L.Kill,0.,2.85,Seconds);
    L.Break=Damp(L.Break,0.,4.7,Seconds);
    L.Heal=Damp(L.Heal,0.,3.32,Seconds);
    L.Kick=Damp(L.Kick,0.,17.8,Seconds);
    L.Bloom=Damp(L.Bloom,0.,13.,Seconds);
    L.Swap=Damp(L.Swap,0.,8.,Seconds);
    if(Changed)
    {
        L.PrevYaw=A.Yaw;L.PrevPitch=A.Pitch;
        L.PrevHeight=A.P.Z; L.FloorOffset=0.;
        L.SwayX=L.SwayY=L.Aim=L.Roll=0.;
    }
    const double YawChange=R::NormalizeAxis(A.Yaw-L.PrevYaw),PitchChange=A.Pitch-L.PrevPitch;
    L.SwayX=Damp(L.SwayX,FMath::Clamp(-YawChange*.025/Seconds,-7.,7.),15.,Seconds);
    L.SwayY=Damp(L.SwayY,FMath::Clamp(-PitchChange*.026/Seconds,-7.,7.),15.,Seconds);
    L.PrevYaw=A.Yaw;L.PrevPitch=A.Pitch;
    double Face=A.Yaw,Elevation=A.Pitch;
    double Bank=0.;
    double Fov=Options.Fov;
    const double SwayTime=Intro*1.65;
    if(Cabin)
    {
        T FramePose(R(0,PlaneYaw,0),Plane);
        L.P=FramePose.TransformPosition(V(-1.05+.021*FMath::Sin(SwayTime),.026*FMath::Cos(SwayTime*.58),1.63+.021*FMath::Sin(SwayTime*1.07)));
        Elevation+=.31*FMath::Sin(SwayTime*.51)+.079*FMath::Sin(SwayTime*10.4);
        Bank=.72*FMath::Sin(SwayTime*.61);
        Fov=Options.Fov+6.;
    }
    else if(Ride)
    {
        const auto& Unit=Rides[A.Vehicle];
        bool Jet=Unit.Kind==EVehicle::Jet;
        bool Boat=Unit.Kind==EVehicle::Boat;
        bool Bike=Unit.Kind==EVehicle::Bike;
        bool Skimmer=Unit.Kind==EVehicle::Ray;
        Fov=Options.Fov+(Jet?6.:Skimmer?6.:Boat?4.:Bike?4.:-1.)+4.*Sat(Speed/33.)-21.*L.Aim+(Unit.Boosting?7.:0.);
        if(UI.FirstDrive)
        {
            if(Skimmer)
            {
                double Width=2.*FMath::RadiansToDegrees(FMath::Atan(FMath::Max(1.15,.68*L.Aspect)));
                Fov+=Width-101.;
            }
            V Eye=Skimmer?RayPoses::Eye():Bike?DartPoses::Eye():Jet?V(2.234,0,2.021):Boat?V(-.864,0,1.751):V(-.165,0,1.603);
            T Mount(R(Unit.Pitch,Unit.Yaw,Unit.Roll),Unit.P);
            if(Bike)Mount=DartPoses::Mount(BikeFrame(Unit,true),Mount);
            if(Skimmer)Mount=RayPoses::Mount(RayFrame(Unit,true),Mount);
            L.P=Mount.TransformPosition(Eye);
            double Y=R::NormalizeAxis(A.Yaw-Unit.Yaw);
            R Rider=(Mount.GetRotation()*R(A.Pitch,Y,0).Quaternion()).Rotator();
            Elevation=Rider.Pitch;Face=Rider.Yaw;
            Bank=Rider.Roll*(Bike?.52:Skimmer?.72:1.);
        }
        else
        {
            const V Pivot=Unit.P+Z(Jet?2.45:Skimmer?2.75:Boat?2.47:Bike?1.67:2.16);
            double Zoom=Jet?12.85:Skimmer?9.27:Boat?10.44:Bike?5.86:8.61;
            V Back=R(Elevation,Face,0).RotateVector(V(-Zoom+1.9*L.Aim,.23,Jet?1.59:Bike?.81:1.14));
            auto Trace=Cast(Pivot,Back,Back.Size()+.3,-1,false,false);
            if(Trace.Hit)Back=Back.GetSafeNormal()*FMath::Max(.16,Trace.D-.35);
            L.P=Pivot+Back;
            L.P.Z=FMath::Max(FMath::Max(.31,Height(L.P)+.36),L.P.Z);
            Bank=.28*Unit.Roll;
        }
    }
    else if(A.Tram>=0)
    {
        const auto& Pod=Cables[A.Tram/2].Car[A.Tram%2];
        L.P=Pod.Body.TransformPosition(SkylinePoses::Eye());
        L.FloorOffset=0.;
        double Offset=R::NormalizeAxis(Face-Pod.Body.Rotator().Yaw);
        R Body=(Pod.Body.GetRotation()*R(Elevation,Offset,0.).Quaternion()).Rotator();
        Elevation=Body.Pitch+A.Recoil;
        Face=Body.Yaw+A.YawSpring;
        Bank=Body.Roll*.69;
        Fov+=Sat(Speed/34.)*3.-L.Aim*(A.Held().Id==2?53.:27.);
    }
    else if(Air)
    {
        double Rush=Sat(-A.Velocity.Z/54.);
        double Pull=1.-A.Chute;
        L.P=A.Eyes()+Z(.028*FMath::Cos(Real*6.4));
        double Leap=Time-A.Launch;
        double Push=Step(.0,.29,Leap)*Step(.74,.37,Leap);
        Elevation+=.26*FMath::Sin(Real*6.3)-L.Land*2.-2.4*Push;
        Bank=-3.6*A.Wish.Y+L.SwayX*.68+.87*FMath::Sin(Real*2.7);
        Bank+=3.63*Push;
        Fov+=3.+.84*L.Land+(6.5+3.*Rush)*Pull+6.6*Push;
    }
    else if(A.Mantle.Active())
    {
        const auto& Grip=A.Mantle;
        auto Edge=Climbing::Pose(Grip,Time);
        auto Path=SuitPoses::LedgePath(Edge);
        double Align=Path.Focus;
        L.P=Climbing::World(Grip,Path.Eye);
        L.FloorOffset=.0;L.Aim=.0;
        Face+=R::NormalizeAxis(AngleTo(Grip.Axis)-Face)*Align*.84;
        Elevation=Mix(Elevation,Path.Pitch,Align);
        Bank=Path.Roll;
        Fov+=Step(.0,.42,Edge.Progress)*Step(.97,.6,Edge.Progress)*(Grip.Depth>.0?5.3:2.41);
    }
    else
    {
        double SmoothZ=A.P.Z-L.PrevHeight;
        if(A.Standing&&!A.Wet&&FMath::Abs(SmoothZ)<.52)
            L.FloorOffset=FMath::Clamp(L.FloorOffset-SmoothZ,-.265,.23);
        L.FloorOffset=Damp(L.FloorOffset,0.,A.Standing?16.:25.,Seconds);
        double Gain=L.Travel*(1.-.86*L.Aim);
        double Bob=FMath::Sin(A.StridePhase);
        double StepZ=FMath::Cos(2*A.StridePhase+.68)*(.018+.014*L.Run)*Gain;
        V Offset=Side(Dir(A.Yaw))*(Bob*Gain*.023);
        L.P=A.Eyes()+Offset+Z(L.FloorOffset+StepZ-.125*L.Land+.0038*FMath::Sin(Real*2.5));
        if(A.Wet&&!A.Submerging)L.P.Z=FMath::Max(L.P.Z,Waves(A.P)+.20);
        if(A.Submerging)
        {
            L.P.Z=A.Eyes().Z+.019*FMath::Sin(Real*2.7);
            Fov-=6.*Step(.0,.56,-L.P.Z);
        }
        Bank=-1.38*A.Wish.Y*Gain+.41*Bob*Gain-3.85*Step(0,.27,A.Slide);
        if(A.Submerging)Bank+=1.13*FMath::Sin(Real*3.1)*Gain;
        Elevation+=A.Recoil-L.Land*.94+.115*Gain*FMath::Cos(A.StridePhase*2.);
        Face+=A.YawSpring;
        Fov-=L.Aim*(A.Held().Id==2?53.:27.);
        Fov+=L.Run*5.2+L.Kick*.56+Step(.02,.38,A.Slide)*6.;
    }
    L.PrevHeight=A.P.Z;
    L.Roll=A.Mantle.Active()?Bank:Damp(L.Roll,Bank,Ride&&UI.FirstDrive?28.:7.2,Seconds);
    double Shock=L.Shake*(1.-.47*L.Aim);
    L.Yaw=R::NormalizeAxis(Face+Shock*.95*FMath::Sin(112.*Real));
    L.Pitch=FMath::Clamp(Elevation+Shock*1.4*FMath::Sin(88.*Real),-89.4,89.4);
    L.Angles=R(L.Pitch,L.Yaw,L.Roll+Shock*1.57*FMath::Sin(71.*Real));
    L.Fov=Changed?Fov:Damp(L.Fov,Fov,Grounded?37.:11.,Seconds);
    L.Fov=FMath::Clamp(L.Fov,26.,128.);
    L.Muzzle=L.P+L.Angles.Vector()*.3;
}
void FMatch::DrawPeople()
{
    bool Survey=Test==TEXT("survey")||Test==TEXT("hold")||Test==TEXT("voyage")||Test==TEXT("meadow")||Test==TEXT("miraluz")||Test==TEXT("breach");
    if(Survey)return;
    FMesh Lines;
    const double Leap=Time-Watch().Launch;
    const bool InHold=!Photo.Free&&(Watch().State==EState::Flight||Leap<.48);
    auto GroundMotion=[&](const FPilot& Agent,SuitPoses::FRunner& Body)
    {
        Body.Speed=Agent.Tram<0?Agent.Velocity.Size2D():0.;
        Body.Rise=Agent.Tram<0?Agent.Velocity.Z:0.;
        Body.Ready=Agent.SuitReady;
        Body.Slide=Agent.Slide;Body.Land=Time-Agent.ImpactTime;
        Body.LandForce=Agent.LandingForce;Body.Flinch=Time-Agent.LastHit;
        if(!Agent.Standing&&Agent.Tram<0&&Agent.Ladder<0)Body.AirTime=Agent.AirTime;
    };
    for(int Index=0;Index<Agents.Num();++Index)
    {
        auto& A=Agents[Index];
        const bool Mine=Index==Focus&&!Photo.Free,Air=Falling(A),Flying=A.State==EState::Flight;
        double SinceOut=Time-A.Down+(Ended&&History.LastFrame>0.?FMath::Max(.0,Real-History.LastFrame):.0);
        if(A.Vehicle!=-1||(!A.Alive()&&SinceOut>1.18))continue;
        if(Flying&&(Mine||!InHold||A.CabinSeat<0))continue;
        double Distance=V::Distance(A.P,Look.P);
        if(!Flying&&Distance>(Air?979.:615.))continue;
        if(Photo.Free&&Index==Focus&&Distance<2.8&&V::DistSquared(A.Eyes(),Look.P)<.58*.58)continue;
        T Feet(R(0,A.Yaw,0),A.P);
        auto FootLevel=[&](const V& Point)
        {
            if(A.Tram>=0||A.Ladder>=0||A.State!=EState::Ground||A.Wet)return .0;
            return Floor(Feet.TransformPosition(Point),A.P.Z+.43,.036)-A.P.Z;
        };
        T Wing(R(2.4,A.Yaw,3.8*FMath::Cos(Real*2.1+Index)),A.P+Z(1.7+4.41*A.Chute),V(.31+.69*A.Chute));
        if(A.Chute>.24) Show(TEXT("suit_canopy"),Wing);
        if(Mine)
        {
            SuitPoses::FView ViewPose;
            ViewPose.Gear=A.Submerging?-1:A.Held().Id; ViewPose.Level=A.Held().Level; ViewPose.Time=Real;
            ViewPose.Movement=Look.Travel; ViewPose.Run=Look.Run;
            ViewPose.Aim=Look.Aim;ViewPose.Kick=A.Kick;
            ViewPose.Recharge=RechargePose(A);
            ViewPose.RechargeTarget=Sat(double(A.Held().Charges+A.Energy)/Kit(A.Held().Id).Capacity);
            ViewPose.Swap=Sat(A.SwapTimer/.37);
            ViewPose.Air=Air?1.f:0.f;
            ViewPose.SwayYaw=Look.SwayX;ViewPose.SwayPitch=Look.SwayY;
            ViewPose.Fov=Look.Fov;ViewPose.Aspect=Look.Aspect;
            ViewPose.Canopy=A.Chute;
            ViewPose.ReturnAge=Time-A.ReturnAt<.29?float(Time-A.ReturnAt):-1.f;
            ViewPose.Charge=double(A.Held().Charges)/Kit(A.Held().Id).Capacity;
            ViewPose.Reserve=A.Energy;ViewPose.ShotAge=Time-A.LastShot;
            ViewPose.Health=A.HP/100.f;ViewPose.Shield=A.Shield/100.f;
            ViewPose.Stride=A.StridePhase;ViewPose.Wet=A.Wet?1.f:0.f;
            ViewPose.Aid=A.Med>0.?Sat(1.-A.Med/2.12):0.;
            ViewPose.Landing=Look.Land;
            ViewPose.Pulse=Sat((A.Boost-13.54)/.46);
            ViewPose.Slide=A.Slide;ViewPose.ViewPitch=Look.Pitch;
            if(!Flying&&!Air&&!A.Wet&&Time-A.InspectStart<2.45)
            {
                ViewPose.Inspect=Sat((Time-A.InspectStart)/2.45);
                if(A.InspectCancel>=A.InspectStart)
                    ViewPose.InspectWeight=Step(.14,.0,Time-A.InspectCancel);
            }
            if(Time-A.InteractAt<.54&&!Air&&A.Ladder<0)
            {
                V Where=Look.Angles.UnrotateVector(A.ReachItem-Look.P);
                R TargetAngle=Where.Rotation();
                ViewPose.Interact=Sat((Time-A.InteractAt)/.54);
                ViewPose.ReachYaw=TargetAngle.Yaw;ViewPose.ReachPitch=TargetAngle.Pitch;ViewPose.ReachDistance=Where.Size();
            }
            if(Ladders.IsValidIndex(A.Ladder))
            {
                const auto& Ladder=Ladders[A.Ladder];
                V In=(Ladder.Deck-Ladder.Water).GetSafeNormal2D();
                V L0=Local(Ladder.Water-Look.P,In);
                ViewPose.Climb=A.Climb;
                ViewPose.LadderYaw=R::NormalizeAxis(AngleTo(In)-Look.Yaw);
                ViewPose.LadderTop=Ladder.Deck.Z-Look.P.Z;
                ViewPose.LadderForward=.562+L0.X;ViewPose.LadderSide=L0.Y;
            }
            if(A.Mantle.Active())
            {
                const T Lip=Climbing::Frame(A.Mantle);
                auto Edge=Climbing::Pose(A.Mantle,Time);
                const T EyeLocal=T(Look.Angles,Look.P).GetRelativeTransform(Lip);
                V Tip=SuitPoses::LedgeView(Edge,ViewPose,EyeLocal,[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Lip);});
                Look.Muzzle=Lip.TransformPosition(Tip);
                SuitPoses::FRunner Shadow;
                Shadow.Gear=A.Held().Id;Shadow.Variant=Index;Shadow.Time=Real;Shadow.Distance=32.;
                Shadow.AimPitch=Look.Pitch;
                SuitPoses::LedgePilot(Edge,Shadow,[&](const TCHAR* Name,const T& Pose)
                {
                    Show(FName(*(FString(TEXT("shade_"))+Name)),Pose*Lip);
                });
                continue;
            }
            double Rise=Air?.29*Step(.39,.052,Leap):0.;
            T Eye(Look.Angles,Look.P-Look.Angles.RotateVector(Z(Rise)),V(.352));
            V End=SuitPoses::FirstPerson(ViewPose,[&](const TCHAR* Name,const T& LocalPose){Show(Name,LocalPose*Eye);});
            Look.Muzzle=Eye.TransformPosition(End);
            if(A.State==EState::Ground&&!A.Wet)
            {
                SuitPoses::FRunner Shadow;
                Shadow.Gear=A.Held().Id;Shadow.Variant=Index;Shadow.Time=Real;
                Shadow.Movement=Look.Travel;Shadow.Stride=A.SuitStride;
                Shadow.TravelYaw=R::NormalizeAxis(AngleTo(A.Velocity)-A.Yaw);
                Shadow.AimPitch=A.Pitch;Shadow.Kick=A.Kick;
                Shadow.Crouch=Step(1.56,1.02,A.Eye);Shadow.Distance=32.;
                Shadow.Recharge=RechargePose(A);GroundMotion(A,Shadow);
                SuitPoses::Competitor(Shadow,FootLevel,[&](const TCHAR* Name,const T& Pose)
                {
                    Show(FName(*(FString(TEXT("shade_"))+Name)),Pose*Feet);
                });
            }
            if(Leap>.38&&A.Alive())
            {
                SuitPoses::FLegs BodyPose;
                BodyPose.Eye=A.Eye;BodyPose.Velocity=A.Tram<0?Local(A.Velocity,Dir(A.Yaw)):V::ZeroVector;
                BodyPose.Slide=A.Slide;BodyPose.AirTime=A.Standing?0.:A.AirTime;
                BodyPose.Pitch=Look.Pitch;
                if(Ladders.IsValidIndex(A.Ladder))
                {
                    const auto& Ladder=Ladders[A.Ladder];
                    BodyPose.Climb=A.Climb;
                    BodyPose.LadderYaw=R::NormalizeAxis(AngleTo(Ladder.Deck-Ladder.Water)-A.Yaw);
                }
                SuitPoses::Legs(ViewPose,BodyPose,[&](const V& Point)
                {
                    return A.Tram>=0?0.:Floor(Feet.TransformPosition(Point),A.P.Z+.43,.036)-A.P.Z;
                },[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Feet);});
            }
            if(A.Chute>.42)
                for(int S:{-1,1})Rig(Lines,Look.P,Wing,S,Eye.TransformPosition(SuitPoses::CanopyLine(ViewPose,S<0)),true);
            continue;
        }
        SuitPoses::FRunner Body;
        Body.Gear=Flying?-1:A.Held().Id;
        Body.Variant=Index;Body.Time=Real;
        Body.Movement=Flying||A.Tram>=0?0.:Sat(A.Velocity.Size2D()/6.85);
        Body.Stride=A.SuitStride;
        Body.TravelYaw=R::NormalizeAxis(AngleTo(A.Velocity)-A.Yaw);
        Body.AimPitch=Flying?0.:A.Pitch;Body.Kick=A.Kick;Body.Air=Air?1.f:0.f;
        Body.Canopy=A.Chute;
        Body.Crouch=Air||Flying||A.Wet?0.:Step(1.56,1.02,A.Eye);
        Body.Eliminated=A.Alive()?0.:Smooth(SinceOut/.89);
        Body.Distance=Distance*FMath::Clamp(FMath::Tan(Look.Fov*.00872664626)/1.0913085,.34,1.);
        Body.Seat=Flying?1.f:0.f;Body.Wet=A.Wet?1.f:0.f;Body.Recharge=RechargePose(A);
        if(A.Mantle.Active())
        {
            const T Lip=Climbing::Frame(A.Mantle);
            auto Edge=Climbing::Pose(A.Mantle,Time);
            SuitPoses::LedgePilot(Edge,Body,[&](const TCHAR* Name,const T& Pose){Show(Name,Pose*Lip);});
            continue;
        }
        if(!Flying&&!Air)GroundMotion(A,Body);
        if(Flying||(Air&&A.CabinSeat>=0&&Time-A.Launch<.62&&A.Chute<=.0))
        {
            const int N=A.CabinSeat;
            Boarding::FRoute Path(N,Flying?A.JumpAt-Time:0.);
            if(!Path.Visible)continue;
            Body.Cabin=1.f;Body.RampSide=-Boarding::Bench(N);Body.Seat=Path.Seat;
            Body.Movement=Path.Pace;Body.Crouch=Path.Pace*.42;
            Body.Gear=-1;Body.Stride=3.48*Path.Progress;
            Body.TravelYaw=0.;
            if(Flying)
            {
                if(N<6)Path.P.Y+=Boarding::Bench(N)*(.408-SuitPoses::SeatTravel(Body.Seat));
                Feet=T(R(0,Path.Face,0.),Path.P)*T(R(0,PlaneYaw,0),Plane);
            }
            else
            {
                const double Age=Time-A.Launch;
                double Yaw=PlaneYaw+180.;
                Yaw+=R::NormalizeAxis(A.Yaw-Yaw)*Step(.34,.62,Age);
                Feet=T(R(0,Yaw,0),A.P);
                Body.Stride+=17.4*Age;Body.ExitAge=Boarding::RampAge(Age);
                Body.Crouch*=Step(.36,.17,Age);
            }
            Distance=V::Dist(Feet.GetTranslation(),Look.P);
            if(Distance<.42)continue;
            Body.Distance=Distance;
        }
        SuitPoses::Competitor(Body,FootLevel,[&](const TCHAR* Name,const T& LocalPose){Show(Name,LocalPose*Feet);});
        if(A.Chute>.42&&Distance<145.)
            for(int S:{-1,1})Rig(Lines,Look.P,Wing,S,Feet.TransformPosition(SuitPoses::RunnerLine(Body,S<0)),false);
    }
    for(int I=0;I<Items.Num();++I)
    {
        const auto& It=Items[I];
        if(!It.Active||It.Type!=ELoot::Supply||It.Fall<=0.)continue;
        double Open=It.Release<0.?1.:Step(1.33,1.98,Time-It.Release);
        if(Open<=.012)continue;
        double Heading=It.Release<0.?I*77.:It.Yaw;
        T Wing(R(1.,Heading,4.*FMath::Cos(Real*2.)),It.P+Z(1.5+4.78*Open),V(Open,Open,.34+.66*Open));
        Show(TEXT("suit_supplychute"),Wing);
        if(V::DistSquared(It.P,Look.P)<250.*250.)
            for(int S:{-1,1})Rig(Lines,Look.P,Wing,S,It.P+Z(.41)+Side(Dir(Heading))*.44*S,false);
    }
    Lines.Submit(Scene.Lines);
}
void FMatch::DrawPickups()
{
    for(int I=0;I<Items.Num();++I)
    {
        auto& It=Items[I];
        if(!It.Active||It.Type==ELoot::Case)continue;
        if(It.Type==ELoot::Supply)
        {
            Show(TEXT("town_chest"),T(R(0,It.Release<0.?I*77.:It.Yaw,It.Fall>0.?3.*FMath::Sin(Real*1.786)*Step(1.5,2.4,Time-It.Release):0.),It.P-Z(.32),V(1.44)));
            continue;
        }
        if(V::DistSquared(It.P,Look.P)>115.*115.)continue;
        const TCHAR* Name=It.Type==ELoot::Armor?TEXT("suit_armor"):It.Type==ELoot::Medical?TEXT("suit_medical"):It.Type==ELoot::Power?TEXT("suit_power"):SuitPoses::GearMesh(It.Gear);
        bool Blaster=It.Type==ELoot::Blaster;
        double Turn=FMath::Fmod(I*73.42+Time*(Blaster?19.:32.),360.);
        double Hover=.06+.031*FMath::Sin(Time*2.5+I*3.);
        if(Blaster&&It.Gear==4)Hover+=.131;
        T Pose(R(Blaster?8.:0.,Turn,Blaster?-13.:0.),It.P+Z(Hover),V(Blaster?1.12:1.));
        if(Blaster)Pose.AddToTranslation(-Dir(Turn)*.145);
        Show(Name,Pose);
        if(Blaster&&It.Gear!=4&&V::DistSquared(It.P,Look.P)<25.)if(const TCHAR* Trim=SuitPoses::TrimMesh(It.Quality))Show(Trim,Pose);
    }
}
}
