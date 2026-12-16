#pragma once
#include "TideWorld.h"
#include "Tuning.h"
#include "MenuLayout.h"
#include "Engine/Canvas.h"
#include "CanvasItem.h"
#include "Engine/Texture2D.h"
#include "Glyphs.inl"

namespace Tide
{
namespace Print
{
using Icon=Glyphs::Cell;
inline const C Paper=RGB(0xf7fbf9),Mist=RGB(0xccddde),Cool=RGB(0x78eee1),Gold=RGB(0xffc64b),Hit=RGB(0xff7058);
inline const C Ink=RGB(0x091720),Deep=RGB(0x0d232d),Wave=RGB(0x65b3ff),Silver=RGB(0x8fb0bb);
inline const C Shade=RGB(0x06121d,.77),Zero=C(0,0,0,0);
enum FaceStyle {Cond,Body,Strong};
inline C Op(C Tint,double Opacity){Tint.A*=float(Sat(Opacity));return Tint;}
inline V2 Tilt(V2 A,double Angle)
{
    double Sn=FMath::Sin(Angle*.01745329252),Cs=FMath::Cos(Angle*.01745329252);
    return V2(A.X*Cs-A.Y*Sn,A.X*Sn+A.Y*Cs);
}
inline FString Number(double N){return FString::FromInt(FMath::RoundToInt32(N));}
inline FString Timer(double N){int Value=FMath::CeilToInt32(FMath::Max(0.,N));return FString::Printf(TEXT("%d:%02d"),Value/60,Value%60);}
inline FString Distance(double Value){return Value>=1000.?FString::Printf(TEXT("%.1f KM"),Value*.001):Number(Value)+TEXT(" M");}
inline FString Counters(double Current,double Capacity){return Number(Current)+TEXT(" / ")+Number(Capacity);}
inline const Icon& GearIcon(int Id)
{
    static const Icon* Icons[]={&Glyphs::Gear0,&Glyphs::Gear1,&Glyphs::Gear2,&Glyphs::Gear3,&Glyphs::Gear4};
    return *Icons[FMath::Clamp(Id,0,4)];
}
inline const Icon& UnitIcon(EVehicle Kind){return Kind==EVehicle::Ray?Glyphs::Ray:Kind==EVehicle::Bike?Glyphs::Bike:Kind==EVehicle::Boat?Glyphs::Boat:Kind==EVehicle::Jet?Glyphs::Jet:Glyphs::Car;}
struct FDropPlan
{
    const FSite* Site=nullptr;
    V Pin=V::ZeroVector,Release=V::ZeroVector;
    double Wait=0.,Range=0.,Glide=0.,Height=0.;
    explicit FDropPlan(const FMatch& M,const FPilot& Watch)
    {
        Pin=M.UI.Pinged?M.UI.Marker:V(-M.UI.MapY*SeaExtent,M.UI.MapX*SeaExtent,0.);
        double Best=1.e7;
        for(const auto& S:M.Sites)
        {
            double D=V::DistSquared2D(Pin,S.Pos);
            if(D<Best&&D<FMath::Square(S.Size+53.)){Site=&S;Best=D;}
        }
        if(!M.UI.Pinged)Pin.Z=FMath::Max(.0,M.Height(Pin));
        double Along=FMath::Max(.0,(Pin-M.Plane)|M.FlightDir);
        Wait=FMath::Clamp(Along/27.4,0.,FMath::Max(.0,M.JumpDeadline-M.Time-.55));
        if(Wait<1.6||V::Dist2D(Pin,M.Plane)<135.)Wait=0.;
        Release=M.Plane+M.FlightDir*(Wait*27.4);
        Range=V::Dist2D(Watch.P,Pin);
        Height=FMath::Max(1.,Watch.P.Z-Pin.Z);
        Glide=V::Dist2D(Watch.State==EState::Flight?Release:Watch.P,Pin)/Height;
    }
    const TCHAR* Advice()const
    {
        if(Glide>4.32)return TEXT("LAND SHORT & SWIM");
        if(Glide>3.)return TEXT("FLOAT WITH RMB");
        if(Glide>1.3)return TEXT("OPEN EARLY");
        if(Glide>.65)return TEXT("GLIDE IN");
        return TEXT("DIVE IN");
    }
};
struct FDisplay
{
    FMatch& M;
    FPilot& Player;
    FPilot& Watch;
    FLook& Eye;
    FControls& UI;
    UCanvas* Canvas;
    TArray<FCanvasUVTri> List;
    const V2 White=V2(11.,11.)/double(Glyphs::Side);
    double Scale,W,H,X,Y,Inset,Clock,Sim;
    bool Pilot,Plane,Air,Ride;
    FDisplay(FMatch& Match,UCanvas* Surface):M(Match),Player(M.Player()),Watch(M.Watch()),Eye(M.Look),UI(M.UI),Canvas(Surface)
    {
        Scale=UIScale(Canvas->SizeX,Canvas->SizeY);
        W=Canvas->SizeX/Scale;H=Canvas->SizeY/Scale;
        X=W*.5;Y=H*.5;Inset=36.;
        Pilot=Player.Alive()&&!M.Ended;
        Plane=Watch.State==EState::Flight;
        Air=Watch.State==EState::Chute||Watch.State==EState::Dive;
        Ride=M.Rides.IsValidIndex(Watch.Vehicle);
        Clock=M.Real;Sim=M.Time;
        List.Reserve(1680);
    }
    void Flush(UTexture2D* Target=nullptr)
    {
        if(List.IsEmpty())return;
        if(!Target)Target=M.Atlas;
        if(Target&&Target->GetResource())
        {
            FCanvasTriangleItem Batch(List,Target->GetResource());
            Batch.BlendMode=SE_BLEND_Translucent;
            Canvas->DrawItem(Batch);
        }
        List.Reset();
    }
    void Raw(V2 A,V2 B,V2 D,V2 U,V2 L,V2 G,C ColA,C ColB,C ColD)
    {
        auto& Tri=List.AddDefaulted_GetRef();
        Tri.V0_Pos=A*Scale;Tri.V1_Pos=B*Scale;Tri.V2_Pos=D*Scale;
        Tri.V0_UV=U;Tri.V1_UV=L;Tri.V2_UV=G;
        Tri.V0_Color=ColA;Tri.V1_Color=ColB;Tri.V2_Color=ColD;
    }
    void Tri(V2 A,V2 B,V2 D,C Col){Raw(A,B,D,White,White,White,Col,Col,Col);}
    void Quad(V2 A,V2 B,V2 D,V2 E,C Col){Tri(A,B,D,Col);Tri(A,D,E,Col);}
    void Box(double L,double T0,double Width,double Height0,C Col)
    {
        if(Width<=0.||Height0<=0.||Col.A<.001)return;
        Quad({L,T0},{L+Width,T0},{L+Width,T0+Height0},{L,T0+Height0},Col);
    }
    void Border(double L,double T0,double Width,double Height0,C Col,double Weight=1.)
    {
        Box(L,T0,Width,Weight,Col);Box(L,T0+Height0-Weight,Width,Weight,Col);
        Box(L,T0+Weight,Weight,Height0-2.*Weight,Col);Box(L+Width-Weight,T0+Weight,Weight,Height0-2.*Weight,Col);
    }
    void Ramp(double L,double T0,double Width,double Height0,C A,C B,bool Across=false)
    {
        V2 P(L,T0),Q(L+Width,T0),D(L+Width,T0+Height0),E(L,T0+Height0);
        Raw(P,Q,D,White,White,White,A,Across?B:A,B);
        Raw(P,D,E,White,White,White,A,B,Across?A:B);
    }
    void Blade(double L,double T0,double Width,double Height0,C Col,double Skew=8.)
    {
        Quad({L+Skew,T0},{L+Width+Skew,T0},{L+Width,T0+Height0},{L,T0+Height0},Col);
    }
    void Segment(V2 A,V2 B,C Col,double Width=1.)
    {
        V2 D=B-A;V2 Offset=V2(-D.Y,D.X).GetSafeNormal()*(.5*Width);
        Quad(A-Offset,B-Offset,B+Offset,A+Offset,Col);
    }
    void Ring(V2 P,double Radius0,C Col,double Width=1.,double From=-90.,double Span=360.,int Segments=0)
    {
        if(Span<.01)return;
        int Num=Segments>0?Segments:FMath::Clamp(FMath::CeilToInt32(Span*FMath::Sqrt(Radius0)*.023),4,160);
        V2 Last=Tilt({Radius0,0},From);
        for(int I=1;I<=Num;++I)
        {
            V2 Next=Tilt({Radius0,0},From+(Span*I)/Num);
            Segment(P+Last,P+Next,Col,Width);
            Last=Next;
        }
    }
    void Sprite(const Icon& Cell0,double L,double Top,double Width,double Height0,C Col,double Angle=0.)
    {
        if(Col.A<=.001||Width<=.03||Height0<=.03)return;
        double U=double(Cell0.X)/Glyphs::Side,V0=double(Cell0.Y)/Glyphs::Side;
        double U1=double(Cell0.X+Cell0.W)/Glyphs::Side,V1=double(Cell0.Y+Cell0.H)/Glyphs::Side;
        V2 P(L,Top),Q(L+Width,Top),D(L+Width,Top+Height0),E(L,Top+Height0);
        if(Angle!=0.)
        {
            V2 Pivot=(D+P)*.5;
            P=Pivot+Tilt(P-Pivot,Angle);Q=Pivot+Tilt(Q-Pivot,Angle);
            D=Pivot+Tilt(D-Pivot,Angle);E=Pivot+Tilt(E-Pivot,Angle);
        }
        Raw(P,Q,D,{U,V0},{U1,V0},{U1,V1},Col,Col,Col);
        Raw(P,D,E,{U,V0},{U1,V1},{U,V1},Col,Col,Col);
    }
    void Mark(const Icon& Cell0,double CX,double CY,double Size,C Col=Paper,double Angle=0.)
    {
        double A=Size*Cell0.W/FMath::Max(Cell0.W,Cell0.H),B=Size*Cell0.H/FMath::Max(Cell0.W,Cell0.H);
        Sprite(Cell0,CX-A*.5,CY-B*.5,A,B,Col,Angle);
    }
    void Logo(double L,double Top,double Height0,C Col)
    {
        for(int I=0;I<3;++I)Blade(L+I*.379*Height0,Top,.261*Height0,Height0,Col,.47*Height0);
    }
    const Glyphs::Face& Font(FaceStyle Style,double Height0)const
    {
        double H0=Height0*Scale;
        int Id=Style==Strong?(H0<41.?7:H0<75?8:9):Style==Body?(H0<17?4:H0<27?5:6):(H0<20?0:H0<38?1:H0<64?2:3);
        return Glyphs::Fonts[Id];
    }
    double Measure(const FString& Text,double Size,FaceStyle Style=Cond,double Space=0.)const
    {
        const auto& F=Font(Style,Size);
        double Total=0.;
        for(auto Ch:Text)if(Ch>=32&&Ch<127)Total+=F.Symbols[Ch-32].Advance;
        return Total*Size/F.Cap+FMath::Max(0,Text.Len()-1)*Space;
    }
    void Write(const FString& Text,double L,double Top,double Size,C Col=Paper,FaceStyle Style=Cond,double Align=0.,double Space=0.,bool Shadow=false)
    {
        if(Text.IsEmpty()||Col.A<.001)return;
        const auto& F=Font(Style,Size);
        double K=Size/F.Cap;
        if(Align!=0.)L-=Measure(Text,Size,Style,Space)*Align;
        double Start=FMath::RoundToDouble(L*Scale)/Scale;
        double Baseline=FMath::RoundToDouble(Top*Scale)/Scale;
        for(int Pass=Shadow?1:0;Pass>=0;--Pass)
        {
            double Cursor=Start;
            for(auto Ch:Text)
            {
                if(Ch<32||Ch>=127)continue;
                const auto& Symbol=F.Symbols[Ch-32];
                if(Ch!=' ')
                {
                    double Left=FMath::RoundToDouble(Cursor*Scale)/Scale;
                    Sprite(Symbol,Left+Symbol.Left*K,Baseline+Symbol.Top*K+Pass*1.76,Symbol.W*K,Symbol.H*K,Pass?Op(Shade,Col.A):Col);
                }
                Cursor+=Symbol.Advance*K+Space;
            }
        }
    }
    double Key(const FString& Text,double L,double Top,double Height0=25.,C Col=Paper,C Back=Shade)
    {
        double Size=Height0*.55;
        double Width=FMath::Max(Height0,Measure(Text,Size,Cond,.38)+12.);
        Box(L,Top+1.,Width,Height0,Op(Ink,.61));
        Box(L,Top,Width,Height0,Back);
        Border(L,Top,Width,Height0,Op(Col,.74),1.25);
        Write(Text,L+.5*Width,Top+.22*Height0,Size,Col,Cond,.5,.38);
        return Width;
    }
    double Guide(const FString& Name,const FString& Title,double L,double Top,C Col=Paper)
    {
        double End=Key(Name,L,Top,24.,Col)+L+8.;
        Write(Title,End,Top+5.,13.4,Col,Body,0.,0.,true);
        return End+Measure(Title,13.4,Body)+22.;
    }
    void Meter(double L,double Top,double Width,double Height0,double Amount,C Hue,int Cuts=0)
    {
        Box(L,Top,Width,Height0,RGB(0x030f1c,.76));
        Box(L,Top,Width*Sat(Amount),Height0,Hue);
        Box(L,Top,Width*Sat(Amount),1.2,Op(Paper,.4));
        for(int I=1;I<Cuts;++I)Box(L+Width*I/Cuts-1.,Top,2.,Height0,Op(Ink,.67));
    }
    V2 Project(V P,double& Depth) const
    {
        V Delta=Eye.Angles.UnrotateVector(P-Eye.P);
        Depth=Delta.X;
        const double Factor=X/(FMath::Max(.01,Delta.X)*FMath::Tan(Eye.Fov*.00872664626));
        return V2(X+Delta.Y*Factor,Y-Delta.Z*Factor);
    }
    void Compass();
    void InFlight();
    void Descent();
    void Status();
    void Gear();
    void Vehicle();
    void Crosshair();
    void Reactions();
    void Journal();
    void Chart(bool Full);
    void WorldMarkers();
    void Result();
    void Review();
    void Viewfinder();
    void Medal(bool Victory);
    void Paused();
    void Controls();
    void Paint();
};
}
}
