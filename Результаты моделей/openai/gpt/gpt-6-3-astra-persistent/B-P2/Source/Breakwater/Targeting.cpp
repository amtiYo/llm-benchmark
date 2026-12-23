#include "Display.h"
using namespace Instrument;
using namespace BW;

void FOverlay::DriverDisplay()
{
    const auto& V=R.Fleet[S.Vehicle];
    const auto& Specs=V.Data();
    const auto& Belt=V.Belt();
    float RightEdge=W-37.f;
    float Bottom=H-62.f;
    float Speed=V.Velocity.Size2D();
    const bool Zoom=V.Zoom>.47f && V.CanFire();
    const float Visibility=Zoom?.71f:1.f;
    const Ink Condition=V.Condition()<.28f?Orange:V.Condition()<.54f?Gold:Sea;
    Grad(RightEdge-431,Bottom-79,436,118,Tone(Coal,.84f*Visibility),true);
    if(V.CanFire())
    {
        float Alpha=Belt.Refit>0?.51f:1;
        Ink Ammo=Belt.Loaded<3?Gold:White;
        Text(Pair(Belt.Loaded),RightEdge-71,Bottom-5,52,Tone(Ammo,Alpha),Heavy,1);
        Rect(RightEdge-59,Bottom-17,1,29,Tone(Mist,.62f));
        Text(Digits(Belt.Spare),RightEdge,Bottom-4,26,Tone(Frost,.94f),Title,1);
        Text(RoundsFor(Belt.Kind).Category,RightEdge,Bottom+26,14,Frost,Label,1,true,.64f);
        if(Belt.Refit>0)
        {
            Text(TEXT("RELOADING"),RightEdge,Bottom-48,14,Gold,Label,1);
            Rect(RightEdge-109,Bottom-33,109,3,Tone(White,.19f));
            Rect(RightEdge-109,Bottom-33,109*(1.f-Belt.Refit/Belt.Duration),3,Gold);
        }
        else if(V.Data().Second>=0)
        {
            int32 Next=V.Belts[1-V.Weapon].Kind;
            Text(RoundsFor(Next).Category,RightEdge,Bottom-54,13,Tone(Mist,.86f),Label,1);
        }
    }
    else if(V.Quad())
    {
        float Revs=BWQuad::RPM(V.State);
        Text(Digits(FMath::RoundToInt(Revs)),RightEdge,Bottom-26,32,Frost,Heavy,1);
        Text(TEXT("RPM"),RightEdge,Bottom-54,13,Teal,Mono,1);
        for(int K=0;K<14;++K)
            Rect(RightEdge-112+K*8,Bottom+2,5,10,K*500<Revs?(K>=12?Gold:Sea):Tone(Mist,.31f));
        Text(!V.Grounded?TEXT("AIRBORNE"):V.Slip>.69f?TEXT("SKID"):V.Ride.Stand>.48?TEXT("ON PEGS"):TEXT("4 × 4"),RightEdge,Bottom+26,13,Frost,Label,1);
    }
    else
    {
        Keycap(TEXT("F"),RightEdge-105,Bottom-7,24,24,Gold,true);
        Text(TEXT("ROOF GUN"),RightEdge,Bottom-7,21,Frost,Heavy,1);
    }
    float Origin=RightEdge-167;
    Rect(Origin+19,Bottom-52,1,83,Tone(Mist,.42f));
    Text(Specs.Name,Origin,Bottom-52,18,Tone(White,Visibility),Heavy,1,true,.51f);
    Icon(32+V.Kind(),Origin-139,Bottom-53,34,Tone(Frost,Visibility),0,true);
    int32 Number=FMath::RoundToInt(Speed*(V.Boat()?.0194384:.036));
    Text(Digits(Number),Origin-51,Bottom-11,39,Tone(Frost,Visibility),Heavy,1);
    Text(V.Boat()?TEXT("KTS"):TEXT("KM/H"),Origin,Bottom-6,13,Tone(Mist,Visibility),Label,1);
    if(V.Speed<-34 && !V.Flying()) Text(TEXT("R"),Origin-114,Bottom-8,20,Gold,Heavy);
    Rect(Origin-146,Bottom+22,110,5,Tone(Mist,.32f));
    Rect(Origin-146,Bottom+22,V.Condition()*110,5,Condition);
    Text(Digits(FMath::CeilToInt(V.Condition()*100)),Origin,Bottom+23,15,Condition,Mono,1);
    if(V.Condition()<.26f)
    {
        Text(TEXT("CRITICAL DAMAGE"),X,H-128,19,Tone(Orange,.83f+.17f*FMath::Sin(T*6)),Heavy,.5f,true,.69f);
    }
    if(V.TrackFault>.12f)
        Text(V.FaultSide>0?TEXT("RIGHT TRACK DAMAGED"):TEXT("LEFT TRACK DAMAGED"),X,H-157,16,Gold,Heavy,.5f,true,.62f);
    if(V.Tank())
    {
        // Turret azimuth relative to the hull. The loader cycles even when
        // the coaxial gun is selected.
        const V2 Pivot(Origin-187,Bottom-13);
        Arc(Pivot.X,Pivot.Y,23,0,360,1.2f,Tone(Frost,.53f));
        Icon(36,Pivot.X,Pivot.Y,22,White,-90,true);
        const float A=FMath::DegreesToRadians(float(V.State.Yaw)-90);
        const V2 Direction(FMath::Cos(A),FMath::Sin(A));
        Line(Pivot+Direction*5,Pivot+Direction*24,3.f,Gold);
        if(V.Weapon && V.Belts[0].Refit>0)
            Rect(RightEdge-109,Bottom-39,109*(1-V.Belts[0].Refit/V.Belts[0].Duration),2,Gold);
    }
    if(R.Fleet.Blocked>T-1.6f)
        Text(TEXT("EXIT BLOCKED"),X,Y+102,18,Gold,Heavy,.5f);

    if(!S.Id && R.Options.ShowHints && !Zoom)
    {
        float Fade=1-Ramp(6.7f,10.3f,T-V.LastUsed);
        float U=X-115;
        auto Hint=[&](const TCHAR* Key,const TCHAR* Caption)
        {
            float Size=FString(Key).Len()*8+13;
            Keycap(Key,U,H-52,Size,20,Tone(White,Fade));
            U+=Size*.5f+7;
            U+=Text(Caption,U,H-52,14,Tone(White,Fade),Label)+38;
        };
        if(Fade>.004f)
        {
            if(V.Wing())
                Text(TEXT("W S    POWER        MOUSE    STEER        A D    BANK        G    GEAR"),X,H-83,14,Tone(White,Fade),Label,.5f);
            else if(V.Flying())
                Text(TEXT("SPACE    CLIMB             CTRL    DESCEND"),X,H-83,14,Tone(White,Fade),Label,.5f);
            else if(!V.State.Gunner)
                Text(V.Boat()?TEXT("WASD    PILOT          SHIFT    FULL POWER          Q    LOOK AHEAD"):TEXT("WASD    DRIVE             SPACE    BRAKE"),X,H-83,14,Tone(White,Fade),Label,.5f);
            Hint(TEXT("E"),V.Flying() && V.Height>=689?TEXT("BAIL OUT"):TEXT("EXIT"));
            Hint(TEXT("V"),TEXT("VIEW"));
            if(V.Kind()==MotorJeep) Hint(TEXT("F"),V.State.Gunner?TEXT("DRIVE"):TEXT("GUNNER"));
            else if(V.Quad()) Hint(TEXT("SHIFT"),TEXT("FULL POWER"));
            else if(Specs.Second>=0) Hint(TEXT("F"),TEXT("SWITCH GUN"));
            else Hint(TEXT("RMB"),TEXT("OPTIC"));
        }
    }

    if(V.Wing())
    {
        const auto& A=V.WingState;
        const bool Seat=!V.Chase && !Zoom;
        if(!Seat)
        {
            const float LX=X-FMath::Min(310.f,X*.44f);
            const Ink Mark=A.Stall>.12f?Orange:Teal;
            Rect(LX-68,Y-13,72,26,Tone(Coal,.69f));
            Text(FString::Printf(TEXT("%03d"),FMath::RoundToInt(V.Speed*.036f)),LX-32,Y,17,Mark,Mono,.5f);
            Text(TEXT("KM/H"),LX-34,Y-31,13,Teal,Mono,.5f);
            Text(FString::Printf(TEXT("PWR %03d"),FMath::RoundToInt(V.Throttle*100.f)),LX-32,Y+38,14,White,Mono,.5f);
            Rect(LX-63,Y+52,62,3,Tone(White,.29f));
            Rect(LX-63,Y+52,62*V.Throttle,3,Teal);
            if(A.Gear>.02f || A.SetDown)
            {
                Text(A.Gear>.98f?TEXT("GEAR DN"):A.SetDown?TEXT("EXTEND"):TEXT("RETRACT"),LX-32,Y+79,14,A.Gear>.98f?Teal:Gold,Mono,.5f);
            }
            else Text(FString::Printf(TEXT("%.1f G"),A.GForce),LX-32,Y+79,14,Mist,Mono,.5f);
        }
        FString Alarm;
        if(A.Return) Alarm=TEXT("RETURN TO SECTOR");
        else if(A.Stall>.274f && !V.Grounded) Alarm=TEXT("STALL    /    POWER UP");
        else if(!V.Grounded && (T<A.PullUp || (V.Vertical< -567 && V.Height< -V.Vertical*2.35f))) Alarm=TEXT("PULL UP");
        else if(A.Drag>.71f) Alarm=V.Grounded?TEXT("BRAKES"):TEXT("SPEED BRAKE");
        else if(V.Grounded && V.Speed<127 && R.Options.ShowHints) Alarm=TEXT("HOLD  W  TO LAUNCH");
        if(!Alarm.IsEmpty())
        {
            Rect(X-104,Y+115,208,27,Tone(Coal,.54f));
            Text(Alarm,X,Y+128,17,Gold,Heavy,.5f,true,.72f);
        }
        if(Seat)
        {
            if(FMath::Abs(A.ScanYaw)<38 && FMath::Abs(A.ScanPitch)<27) FlightGlass(V);
            return;
        }
    }
    if(!V.CanFire()) return;
    V2 Center(X,Y);
    if(!Project(R.Fleet.Cursor,Center,16)) return;
    float U=Center.X,Horizon=Center.Y;
    Ink Hue=V.Wait>.18f || Belt.Refit>0?Gold:White;
    auto Mark=[&](float A,float B,float E,float F,float Thick=1.38f)
    {
        Line({U+A,Horizon+B+1},{U+E,Horizon+F+1},Thick+1,Tone(Coal,.79f));
        Line({U+A,Horizon+B},{U+E,Horizon+F},Thick,Hue);
    };
    float Gap=7+V.State.Fire*6;
    float Outer=Zoom?44.f:23.f;
    Mark(-Outer,0,-Gap,0);
    Mark(Gap,0,Outer,0);
    Mark(0,Gap,0,Outer*.65f);
    Icon(0,U,Horizon,4,Coal);
    Icon(0,U,Horizon,2.4f,Gold);
    if(Zoom)
    {
        float Range=FVector::Dist(R.Fleet.Cursor,R.Eye)*.01f;
        for(int I=1;I<=4;++I)
        {
            Mark(-6,18*I,6,18*I);
            for(int Side:{-1,1}) Mark(17*I*Side,-2,17*I*Side,3);
        }
        Text(Range>958?TEXT("---- M"):FString::Printf(TEXT("%04d M"),FMath::RoundToInt(Range)),U+96,Horizon+25,14,White,Mono,.5f);
        Text(TEXT("FCS"),U-88,Horizon+25,12,Teal,Mono,.5f);
        for(int A:{-1,1}) for(int B:{-1,1})
        {
            float Width=FMath::Min(348.f,X*.56f);
            float Height=FMath::Min(193.f,Y*.57f);
            Mark(A*Width,B*Height,A*(Width-21),B*Height);
            Mark(A*Width,B*Height,A*Width,B*(Height-21));
        }
    }
    if(V.Flying())
    {
        float RightTape=X+FMath::Min(310.f,X*.44f);
        const float Height=V.Height*.01f;
        float Fraction=Height*.2f-FMath::Floor(Height*.2f);
        for(int I=-7;I<=7;++I)
        {
            int Level=(FMath::FloorToInt(Height*.2f)+I)*5;
            if(Level<0) continue;
            float Row=Y+(Fraction-I)*17;
            if(FMath::Abs(Row-Y)<15) continue;
            float Extent=Level%20?7:13;
            Rect(RightTape,Row,Extent,1,Tone(White,.77f));
            if(Extent>10) Text(Digits(Level),RightTape+22,Row,12,Mist,Mono);
        }
        Rect(RightTape-9,Y-13,72,26,Tone(Coal,.63f));
        Text(FString::Printf(TEXT("%03d M"),FMath::RoundToInt(Height)),RightTape+26,Y,17,Height>12?Frost:Gold,Mono,.5f);
        Text(TEXT("AGL"),RightTape+3,Y-143,13,Teal,Mono);
        float Angle=-R.Look.Roll;
        for(int Side:{-1,1})
        {
            auto L=Forward(Angle+90*Side);
            V2 Middle(X,Y+FMath::Clamp(float(R.Look.Pitch*3.1),-67.f,67.f));
            Line(Middle+L*139,Middle+L*190,1.3f,Tone(White,.76f));
            Line(Middle+L*139,Middle+L*139-Forward(Angle)*7,1.3f,Tone(White,.76f));
        }
    }
}
