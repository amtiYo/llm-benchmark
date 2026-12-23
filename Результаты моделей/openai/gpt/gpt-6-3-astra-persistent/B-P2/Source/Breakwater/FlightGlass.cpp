#include "Display.h"
using namespace Instrument;
using namespace BW;

// A collimated gunsight. Use the actual combiner for the scale and the
// aircraft axis at infinity for the boresight. Head motion changes their
// relative positions. Horizon and path vector are in the inertial frame.
void FOverlay::FlightGlass(const FFieldVehicle& V)
{
    const auto& A=V.WingState;
    const auto Mount=BWAviation::Hud();
    const float Fade=(1-Ramp(12,34,FMath::Abs(A.ScanYaw)))*(1-Ramp(9,24,FMath::Abs(A.ScanPitch)));
    V2 Center,Border,Origin;
    if(Fade<.005f || !Project(V.World(Mount),Center) ||
       !Project(V.World(Mount+FVector(0,12,0)),Border) ||
       !Project(R.Eye+V.Forward()*40000,Origin)) return;
    float Scale=FMath::Clamp(float(Border.X-Center.X)/112.f,.681f,1.67f);
    const float Contrast=R.Sky.SkyIndex==1?.88f:1.f;
    float Opacity=.96f*Fade*Contrast;
    Ink Green(.147f,1.f,.48f,Opacity);
    Ink Dark(.008f,.062f,.031f,Opacity*.67f);
    Ink Amber=Tone(Gold,Opacity);
    auto Point=[&](float U,float Ht) {return Center+V2(U,Ht)*Scale;};
    auto Stroke=[&](V2 P,V2 Q,Ink Color,float Width=1.28f)
    {
        Line(P+V2(0,1.14),Q+V2(0,1.14),Width+1.23f,Dark);
        Line(P,Q,Width,Color);
    };
    float FontScale=FMath::Clamp(Scale,.9f,1.31f);
    auto Read=[&](FString LabelText,float U,float Ht,int Size,Ink Color)
    {
        auto P=Point(U,Ht);
        Text(LabelText,P.X,P.Y,Size*FontScale,Color,Mono,.5f,true);
    };
    auto Box=[&](int Sign,float Value,Ink Hue)
    {
        V2 Lo=Point(95*Sign-20,-35);
        Rect(Lo.X,Lo.Y,40*Scale,19*Scale,Tone(Dark,.46f));
        Frame(Lo.X,Lo.Y,40*Scale,19*Scale,Tone(Hue,.88f),1);
        Read(FString::Printf(TEXT("%03d"),FMath::RoundToInt(Value)),Sign*95,-26,14,Hue);
    };
    // Top bug points along the next course, either the player waypoint or
    // the centre of the following artillery circle.
    auto Aim=R.HasPin?R.Pin:R.Zone.Next;
    float Course=FMath::Fmod(V.Rotation.Yaw+360.,360.);
    float Azimuth=Angle(Course,(Aim-V.Pos).Rotation().Yaw);
    Read(FString::Printf(TEXT("%03d"),FMath::RoundToInt(Course)%360),0,-108,13,Green);
    for(int I=-8;I<=8;++I)
    {
        float Delta=(FMath::Floor(Course*.2f)+I)*5-Course;
        float Along=Delta*2.42f;
        if(FMath::Abs(Along)>84.f) continue;
        int Tick=(FMath::RoundToInt(Course+Delta)+360)%360;
        Stroke(Point(Along,-97),Point(Along,-(Tick%15?93:90)),Green,1.04f);
    }
    const float Mark=FMath::Clamp(Azimuth*2.42f,-85.f,85.f);
    for(int I:{-1,1}) Stroke(Point(Mark+I*3,-84),Point(Mark,-89),Amber,1.63f);
    Read(TEXT("KM/H"),-95,-48,11,Green);
    Read(TEXT("AGL"),95,-48,11,Green);
    Box(-1,V.Speed*.036f,A.Stall>.12f?Amber:Green);
    Box(1,V.Height*.01f,A.PullUp>T && !V.Grounded?Amber:Green);
    Read(FString::Printf(TEXT("%d%%"),FMath::RoundToInt(V.Throttle*100)),-95,-3,13,Green);
    for(int I=0;I<10;++I)
    {
        float Bar=-112+I*3.63f;
        Stroke(Point(Bar,9),Point(Bar,13),Tone(Green,V.Throttle>=I*.1f+.027f?1.f:.34f),2.f*Scale);
    }
    float Climb=V.Vertical*.01f;
    if(FMath::Abs(Climb)<.049f) Climb=0;
    Read(FString::Printf(TEXT("%+.0f"),Climb),95,-3,13,Green);
    Read(TEXT("M/S"),95,11,11,Green);
    if(A.Gear>.02f || A.SetDown)
        Read(A.Gear>.98f?TEXT("DN"):A.SetDown?TEXT("EXT"):TEXT("RET"),-95,30,12,A.Gear>.98f?Green:Amber);
    else Read(FString::Printf(TEXT("%.1fG"),A.GForce),-95,30,12,Green);
    Read(V.Weapon?TEXT("RKT"):TEXT("GUN"),95,30,12,V.Wait>.18f||V.Belt().Refit>0?Amber:Green);
    // Rotate the ladder opposite to the bank. Aircraft pitch determines
    // which rungs lie in the small clear region of the combiner.
    float Roll=-V.Rotation.Roll;
    auto Side=Instrument::Forward(Roll+90.f);
    auto Down=Instrument::Forward(Roll+180.f);
    for(int I=-14;I<=14;++I)
    {
        float Pitch=I*5.f;
        float Separation=V.Rotation.Pitch-Pitch;
        if(FMath::Abs(Separation)>9.f) continue;
        float Shift=FMath::Tan(FMath::DegreesToRadians(Separation))*76.f/12.f*112.f;
        V2 Mid=Origin+Down*(Shift*Scale);
        auto Inside=[&](V2 P)
        {
            P=(P-Center)/Scale;
            return P.Y<39 && P.Y>-76 && FMath::Abs(P.X)<65;
        };
        for(int Sign:{-1,1})
        {
            V2 U=Mid+Side*(Sign*(I?28:25)*Scale);
            V2 End=Mid+Side*(Sign*(I?48:61)*Scale);
            if(!Inside(U)||!Inside(End)) continue;
            Ink Hue=Tone(Green,I?.78f:.95f);
            if(I<0)
            {
                Stroke(U,U+(End-U)*.35,Hue);
                Stroke(U+(End-U)*.62,End,Hue);
            }
            else Stroke(U,End,Hue);
            Stroke(End,End+Down*(I<0?-4.f:4.f)*Scale,Hue);
            if(I && Sign==1)
            {
                V2 LabelPos=End+Side*(12*Scale);
                if(Inside(LabelPos))
                    Text(Digits(FMath::Abs(I)*5),LabelPos.X,LabelPos.Y,11*FontScale,Hue,Mono,.5f,true);
            }
        }
    }
    // The projected velocity marker shows where the aircraft is travelling,
    // including the lag between the pitch command and the flight path.
    if(!V.Grounded && V.Speed>1650)
    {
        V2 Vector;
        if(Project(R.Eye+V.Velocity*4,Vector))
        {
            auto Delta=(Vector-Center)/Scale;
            float Extent=FMath::Max(FMath::Abs(Delta.X/57.),Delta.Y>0?Delta.Y/37.:-Delta.Y/67.);
            if(Extent>1.f) Vector=Center+(Vector-Center)/Extent;
            if((Origin-Vector).Size()>10*Scale)
            {
                Ink Hue=Extent>1.f?Amber:Green;
                Arc(Vector.X,Vector.Y,5.1f*Scale,0,360,1.21f,Hue);
                for(auto Dir:{V2(-1,0),V2(1,0),V2(0,-1)})
                    Stroke(Vector+Dir*(6*Scale),Vector+Dir*(11*Scale),Hue,1.19f);
            }
        }
    }
    const float Radius=(V.Weapon?14.f:10.1f)*Scale;
    for(int I=0;I<4;++I)
        Arc(Origin.X,Origin.Y,Radius,12+I*90,66,1.37f,Green);
    Icon(0,Origin.X,Origin.Y,5.f,Tone(Dark,.84f));
    Icon(0,Origin.X,Origin.Y,2.44f,Green);
    for(int Sign:{-1,1})
        Stroke(Origin+V2(Sign*(Radius-2),0),Origin+V2(Sign*(Radius+6),0),Green);
}
