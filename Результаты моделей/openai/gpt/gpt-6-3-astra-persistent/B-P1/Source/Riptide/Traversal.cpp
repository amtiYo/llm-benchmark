#include "Traversal.h"
#include "Footprint.h"

namespace Tide
{
namespace Climbing
{
// Ensure the whole moving body can fit. Height follows the crouch at
// the apex. A second test guards the head as the torso leans forward.
static bool Fits(const FMatch& M,const FMantle& Grip,const SuitPoses::FLedgePath& Path)
{
    V Feet=World(Grip,Path.Feet);
    double Height0=FMath::Clamp(Path.Eye.Z-Path.Feet.Z+.178,1.04,1.79);
    if(M.Height(Feet)>Feet.Z+.068||M.Sweep(Feet,V::ZeroVector,.342,Height0,.038)||
       Traffic::Occupied(M.Rides,Feet,Height0))return false;
    V Head=World(Grip,Path.Eye)-Z(.123);
    return !M.Sweep(Head,V::ZeroVector,.142,.294,.014);
}
static bool Test(const FMatch& M,FMantle& Grip)
{
    SuitPoses::FLedge Edge=Pose(Grip,Grip.Start);
    for(const V Palm:{Edge.Left,Edge.Right})
    {
        V At=World(Grip,Palm);
        double Gap=FMath::Abs(M.Floor(At,At.Z+.05,.012)-At.Z);
        if(Gap>.042||M.Sweep(At,V::ZeroVector,.066,.24,.051))return false;
    }
    // Both feet must have somewhere to land. Test heel and toe support
    // separately so a thin window sill is not a standing destination.
    for(double X:{-.173,.192})
    {
        V Pad=World(Grip,V(Grip.Advance+Grip.Depth+X,.0,-Grip.Drop));
        if(FMath::Abs(M.Floor(Pad,Pad.Z+.19,.064)-Pad.Z)>.227)return false;
    }
    for(int I=0;I<=32;++I)
    {
        Edge.Progress=double(I)/32.;
        if(!Fits(M,Grip,SuitPoses::LedgePath(Edge)))return false;
    }
    Grip.Duration=SuitPoses::LedgeDuration(Edge);
    return true;
}
}

bool FMatch::StartMantle(int32 Who,const FInput& Command,V InputDir)
{
    auto& A=Agents[Who];
    auto& M=A.Mantle;
    if(A.State!=EState::Ground||A.Vehicle>=0||A.Tram>=0||A.Ladder>=0||A.Rail>=0||
       A.Submerging||A.Returning||A.Slide>.0||A.Med>.0||M.Active()||M.RetryAt>Time||
       Command.Crouch||A.Pitch<-72.||A.AirTime>1.17||A.Velocity.Z<-7.5)return false;
    bool Human=Who==0&&!Automated;
    if(!Human&&A.OnStair)return false;
    if(!Command.JumpHeld&&!Command.Jump)return false;
    V Forward=Dir(A.Yaw);
    if(InputDir.SizeSquared2D()<.09)
    {
        if(!Human||!Command.Jump)return false;
        InputDir=Forward;
    }
    InputDir=InputDir.GetSafeNormal2D();
    // A held jump is also a mid-air grab. Rate limit failed probes, but
    // give a fresh press priority over the retry interval.
    if(!Command.Jump&&Time-M.Start<.056)return false;
    M.Start=Time;
    TArray<int32> Close;
    Collect(A.P,.964,Close);
    double Best=-1.e6;
    FMantle Choice;
    for(int Shape:Close)
    {
        const auto& Box=Boxes[Shape];
        const auto& Chunk=Parts[Box.Part];
        if(Chunk.Kind==EPart::Tree||Chunk.Kind==EPart::Cache)continue;
        double Top=Box.Center.Z+Box.Ext.Z;
        double Rise=Top-A.P.Z;
        if(Rise<.60||Rise>2.10)continue;
        V Offset=Box.Center-A.P;
        for(int AxisId=0;AxisId<2;++AxisId)
        {
            V In=AxisId==0?Box.Axis:Side(Box.Axis);
            if((Offset|In)<.0)In=-In;
            double Approach=(Offset|In)-Box.Ext[AxisId];
            if(Approach<.337||Approach>.92)continue;
            double Toward=InputDir|In;
            if(Toward<.59||(Human&&(Forward|In)<.49))continue;
            double Across=Offset|Side(In);
            double Span=Box.Ext[1-AxisId];
            if(Span-FMath::Abs(Across)<.314)continue;
            double Depth=Box.Ext[AxisId]*2.;
            if(Depth<.139)continue;
            double Score=Toward+.46*(In|Forward)-Approach*.49-Rise*.06;
            if(Score<Best)continue;
            FMantle Grip;
            Grip.Start=Time;Grip.Shape=Shape;Grip.Axis=In;Grip.Approach=FMath::Max(.343,Approach);
            Grip.Lip=A.P+In*Approach+Z(Rise);Grip.Rise=Rise;
            Grip.RightKnee=FMath::Sin(A.SuitStride)<.0;
            Grip.EntrySpeed=FMath::Max(.0,A.Velocity|In);
            Grip.Left.Y=-FMath::Clamp(Span-Across-.047,.259,.312);
            Grip.Right.Y=FMath::Clamp(Span+Across-.047,.259,.316);
            bool Vault=Depth<=1.10&&(Command.Run||!Human||Depth<.88);
            bool Found=false;
            if(Vault)
            {
                Grip.Depth=Depth;
                for(double Reach:{Command.Run?.93:.79,.61,.475})
                {
                    Grip.Advance=Reach;
                    V Beyond=Grip.Lip+In*(Depth+Reach);
                    Grip.Drop=Top-Floor(Beyond,Top+.22,.319);
                    if(Grip.Drop<.19||Grip.Drop>1.35)continue;
                    if(Climbing::Test(*this,Grip)){Found=true;break;}
                }
            }
            if(!Found)
            {
                Grip.Depth=Grip.Drop=.0;
                for(double Advance:{.672,.51,.884})
                {
                    Grip.Advance=Advance;
                    V Onto=Grip.Lip+In*Advance;
                    if(FMath::Abs(Floor(Onto,Top+.167,.176)-Top)>.094)continue;
                    if(Climbing::Test(*this,Grip)){Found=true;break;}
                }
            }
            if(!Found)continue;
            Choice=Grip;Best=Score;
        }
    }
    if(!Choice.Active())return false;
    M=Choice;
    A.Standing=false;A.Sprinting=false;A.Wet=false;A.Slide=A.Load=A.AirTime=.0;
    A.InteractAt=A.ReturnAt=-100.;A.InspectCancel=Time;A.Wish=V::ZeroVector;
    A.Stuck=.0;A.ProgressAt=Time;A.Velocity=V::ZeroVector;
    if(Human){Look.Aim=.0;Prompt.Reset();SubPrompt.Reset();}
    Sound(TEXT("jump"),A.P,.49,M.Depth>0.?1.12:.94,Human);
    return true;
}

void FMatch::TraverseLedge(int32 Who,const FInput& Command)
{
    auto& A=Agents[Who];auto& M=A.Mantle;
    const bool LocalPilot=Who==0&&!Automated;
    auto Edge=Climbing::Pose(M,Time);
    auto Path=SuitPoses::LedgePath(Edge);
    double T0=Edge.Progress;
    const bool Support=Boxes.IsValidIndex(M.Shape)&&Parts[Boxes[M.Shape].Part].Active;
    if(!Support||!Climbing::Fits(*this,M,Path)||(LocalPilot&&Command.Crouch&&T0<.41))
    {
        // Release immediately when the supporting panel is destroyed. Keep
        // the velocity already earned through the centre of the climb.
        M.Shape=-1;M.RetryAt=Time+.29;
        A.Velocity=A.Velocity.GetClampedToMaxSize(4.8);
        if(Command.Crouch)A.Velocity=-M.Axis*1.95;
        A.Eye=1.61;A.Standing=false;A.AirTime=.135;
        Sound(TEXT("equip"),A.P,.27,1.08,LocalPilot);
        return;
    }
    V Next=Climbing::World(M,Path.Feet);
    double Move=V::Dist(A.P,Next);
    A.Velocity=(Next-A.P)/FMath::Max(.0001,Dt);
    A.P=Next;A.Travel+=Move;A.Wish=V::ZeroVector;
    A.Eye=Path.Eye.Z-Path.Feet.Z;
    A.Progress=A.P;A.ProgressAt=Time;A.Stuck=A.Slide=.0;
    if(Boxes[M.Shape].Part==Helios.Body)A.DeckUntil=Time+.32;
    auto At=[&](double Phase0){return T0>=Phase0&&T0-Dt/M.Duration<Phase0;};
    bool Vault=M.Depth>0.;
    if(At(.17))Sound(TEXT("grip"),Climbing::World(M,M.RightKnee?M.Right:M.Left),.68,.92,LocalPilot);
    if(At(.225))Sound(TEXT("grip"),Climbing::World(M,M.RightKnee?M.Left:M.Right),.54,1.14,LocalPilot);
    if(At(.244))Sound(TEXT("pull"),A.P,.63,Vault?1.14:.96,LocalPilot);
    if(At(Vault?.898:.636))Sound(TEXT("land"),A.P,Vault?.54:.38,Vault?.93:1.04,LocalPilot);
    if(At(Vault?.962:.868))Sound(TEXT("step_metal"),A.P,.32,.94,LocalPilot);
    if(T0<1.)return;
    M.Shape=-1;M.RetryAt=Time+.14;
    A.P.Z=Floor(A.P,A.P.Z+.19,.32);
    A.Eye=1.61;A.Standing=true;A.AirTime=.0;A.PathAt=.0;A.Route.Reset();
    double Push=FMath::Clamp(M.EntrySpeed*(Vault?.83:.44),Vault?2.45:.73,Vault?7.46:4.39);
    A.Velocity=M.Axis*(Push*(Command.Forward<.1?.24:1.));
    if(LocalPilot){Look.FloorOffset=.0;Look.Land=Vault?.48:.23;Look.PrevHeight=A.P.Z;}
}
}
