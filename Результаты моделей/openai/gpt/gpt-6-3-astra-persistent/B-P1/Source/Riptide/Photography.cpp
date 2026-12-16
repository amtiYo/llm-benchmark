#include "TideWorld.h"
#include "Display.h"
#include "UnrealClient.h"
#include "HAL/IConsoleManager.h"
#include "Misc/DateTime.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "GameFramework/PlayerController.h"

namespace Tide
{
bool FMatch::PhotoInput(double DX,double DY,bool FromMenu)
{
    auto Press=[&](FKey Key){return PC->WasInputKeyJustPressed(Key);};
    auto Hold=[&](FKey Key){return PC->IsInputKeyDown(Key);};
    auto SetQuality=[&]()
    {
        auto Set=[](const TCHAR* Name,float Value)
        {
            if(auto* Cvar=IConsoleManager::Get().FindConsoleVariable(Name))Cvar->Set(Value,ECVF_SetByCode);
        };
        Set(TEXT("r.DepthOfFieldQuality"),Photo.Open&&Photo.Focused?2.f:0.f);
        Set(TEXT("r.ScreenPercentage"),Photo.Open?100.f:float(Options.Scale));
    };
    auto& Lens=Photo;
    if(!Photo.Open)
    {
        if(!(Press(EKeys::F2)||FromMenu)||UI.Submenu!=0||UI.Instructions||History.Open)return false;
        Lens={};
        Lens.Open=true;Lens.ReturnUI=UI;Lens.Home=Look;
        UI.Map=UI.Pointing=UI.NoHUD=false;UI.Paused=true;
        SetQuality();
        return true;
    }
    Lens.Timer+=Delta;
    if(Lens.Countdown>0)
    {
        --Lens.Countdown;
        if(!Lens.Countdown)
        {
            FString Root;
            if(FParse::Value(FCommandLine::Get(),TEXT("TideRoot="),Root))Root/=TEXT("Saved");
            else Root=FPaths::ProjectSavedDir();
            FString Base=Root/(Test.IsEmpty()?TEXT("Photos"):TEXT("Tests/Photos"));
            IFileManager::Get().MakeDirectory(*Base,true);
            FString Name=FString::Printf(TEXT("Riptide_%s_%d_%05d.png"),*FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S")),Seed,Frame);
            Lens.Filename=FPaths::ConvertRelativePathToFull(Base/Name);
            FScreenshotRequest::RequestScreenshot(Lens.Filename,false,false);
            Lens.Pending=true;
        }
        return true;
    }
    if(Lens.Pending)
    {
        if(FScreenshotRequest::IsScreenshotRequested())return true;
        Lens.Pending=false;
        Lens.Written=IFileManager::Get().FileSize(*Lens.Filename)>1024;
        Lens.Flash=Lens.Timer;
        UE_LOG(LogTemp,Display,TEXT("PHOTO %s %s"),Lens.Written?TEXT("SAVED"):TEXT("FAILED"),*Lens.Filename);
        Sound(TEXT("tick"),Look.P,.59,1.34,true);
    }
    if(Press(EKeys::F2)||Press(EKeys::Escape)||Press(EKeys::P)||Press(EKeys::Gamepad_Special_Right))
    {
        Lens.Open=Lens.Free=false;
        UI=Lens.ReturnUI;Look=Lens.Home;
        UI.InputGuard=2;UI.SwallowClick=true;
        SetQuality();
        return true;
    }
    if(Press(EKeys::F10)||Press(EKeys::H))Lens.Clean=!Lens.Clean;
    if(Press(EKeys::G))Lens.Grid=!Lens.Grid;
    if(Press(EKeys::T))Lens.Filter=(Lens.Filter+1)%5;
    if(Press(EKeys::R))
    {
        Lens.Free=Lens.Focused=false;
        UI.FirstDrive=Lens.ReturnUI.FirstDrive;
        Lens.Exposure=.0;Lens.Filter=0;Lens.Velocity=V::ZeroVector;Look=Lens.Home;
        SetQuality();
    }
    auto& A=Watch();
    auto FreePose=[&](bool Behind)
    {
        Lens.Free=true;
        UI.FirstDrive=false;
        V Pivot=A.P+Z(A.Eye*.67);
        bool Cabin=A.State==EState::Flight||Time-A.Launch<.48;
        bool Ride=A.Vehicle>=0;
        if(Cabin)Pivot=Plane+Z(.96);
        else if(Ride)Pivot=Rides[A.Vehicle].P+Z(1.14);
        if(Behind||Cabin||Ride)
        {
            V Back=Dir(Cabin?PlaneYaw:Ride?Rides[A.Vehicle].Yaw:A.Yaw);
            V Out=Pivot-(Back-Side(Back)*.51)*(Cabin?37.:Ride?8.37:3.64)+Z(Cabin?10.3:Ride?2.45:.73);
            FTrace Limit=Cast(Pivot,Out-Pivot,V::Dist(Out,Pivot),Focus,false);
            Look.P=Limit.Hit?Limit.Point+Limit.Normal*.16:Out;
            Look.Angles=(Pivot-Look.P).Rotation();
            Look.Fov=Cabin?62.:66.;
        }
    };
    if(Press(EKeys::V))
    {
        if(!Lens.Free)FreePose(true);
        else{Look=Lens.Home;Lens.Free=false;UI.FirstDrive=Lens.ReturnUI.FirstDrive;}
        Lens.Velocity=V::ZeroVector;
    }
    if(Press(EKeys::MouseScrollUp)||Press(EKeys::Equals))Look.Fov=FMath::Max(14.,Look.Fov*.902);
    if(Press(EKeys::MouseScrollDown)||Press(EKeys::Hyphen))Look.Fov=FMath::Min(115.,Look.Fov/.902);
    if(Press(EKeys::Up))Lens.Exposure=FMath::Min(2.,Lens.Exposure+.2);
    if(Press(EKeys::Down))Lens.Exposure=FMath::Max(-2.,Lens.Exposure-.2);
    Look.Angles.Roll=FMath::Clamp(Look.Angles.Roll+(Hold(EKeys::E)-Hold(EKeys::Q))*Delta*37.,-72.,72.);
    V Move(Hold(EKeys::W)-Hold(EKeys::S),Hold(EKeys::D)-Hold(EKeys::A),
        Hold(EKeys::SpaceBar)-Hold(EKeys::C));
    if(!Lens.Free&&!Move.IsNearlyZero())FreePose(false);
    if(Lens.Free)
    {
        double Ease=Options.Sensitivity*.105*Look.Fov/90.;
        Look.Angles.Yaw=R::NormalizeAxis(Look.Angles.Yaw+DX*Ease);
        Look.Angles.Pitch=FMath::Clamp(Look.Angles.Pitch+DY*Ease*(Options.Invert?-1.:1.),-89.5,89.5);
        V Axis=Look.Angles.Vector(),Right=Side(Dir(Look.Angles.Yaw));
        V Want=(Axis*Move.X+Right*Move.Y+Z(Move.Z)).GetClampedToMaxSize(1.);
        double Speed=Hold(EKeys::LeftShift)?25.:Hold(EKeys::LeftControl)?1.:6.9;
        Lens.Velocity=FMath::Lerp(Lens.Velocity,Want*Speed,1.-FMath::Exp(-11.*Delta));
        V Change=Lens.Velocity*Delta;
        if(Change.SizeSquared()>1.e-9)
        {
            FTrace Limit=Cast(Look.P,Change,Change.Size()+.11,Focus,false);
            if(Limit.Hit)Change=Change.GetSafeNormal()*FMath::Max(.0,Limit.D-.11);
            double Range=Ended?1900.:A.State==EState::Flight?105.:48.;
            V Next=Lens.Home.P+(Look.P+Change-Lens.Home.P).GetClampedToMaxSize(Range);
            Next.X=FMath::Clamp(Next.X,-SeaExtent+.5,SeaExtent-.5);
            Next.Y=FMath::Clamp(Next.Y,-SeaExtent+.5,SeaExtent-.5);
            Next.Z=FMath::Clamp(Next.Z,Height(Next)+.14,472.);
            Look.P=Next;
        }
    }
    if(Press(EKeys::F)||Press(EKeys::RightMouseButton))
    {
        Lens.Focused=Press(EKeys::RightMouseButton)||!Lens.Focused;
        auto Mark=Cast(Look.P,Look.Angles.Vector(),980.,-1,true,Look.P.Z>.0);
        Lens.Distance=FMath::Max(.21,Mark.D);
        SetQuality();
    }
    if(Press(EKeys::Enter)||Press(EKeys::LeftMouseButton)||Press(EKeys::Gamepad_FaceButton_Bottom))
    {
        Lens.Countdown=3;
        Lens.Clean=false;
    }
    return true;
}
}

namespace Tide::Print
{
void FDisplay::Viewfinder()
{
    const auto& Photo=M.Photo;
    if(Photo.Pending||Photo.Countdown>0)return;
    const double Age=Photo.Timer-Photo.Flash;
    if(Age<.18)Box(0,0,W,H,Op(Paper,.4*Step(.18,.0,Age)));
    if(Photo.Clean)return;
    if(Photo.Grid)
    {
        for(int I=1;I<=2;++I)
        {
            Box(W*I/3.,0.,1.25,H,Op(Paper,.49));
            Box(.0,H*I/3.,W,1.25,Op(Paper,.49));
        }
    }
    for(int A:{-1,1})for(int B:{-1,1})
    {
        V2 P(X+13.*A,Y+13.*B);
        Segment(P,P-V2(6.*A,.0),Op(Paper,.64),1.2);
        Segment(P,P-V2(.0,6.*B),Op(Paper,.64),1.2);
    }
    const TCHAR* Grade[]={TEXT("Natural"),TEXT("Lagoon"),TEXT("Amber"),TEXT("Silver"),TEXT("Afterglow")};
    const double Top=Inset-6.;
    Ramp(0.,0.,W,143.,Op(Ink,.71),Zero);
    Ramp(0.,H-184.,W,184.,Zero,Op(Ink,.83));
    Logo(Inset,Top+2.,27.,Cool);
    Write(TEXT("PHOTO MODE"),Inset+54.,Top+1.,28.,Paper,Strong,0.,.16,true);
    Write(Photo.Free?TEXT("FREE CAMERA"):TEXT("PILOT VIEW"),Inset+55.,Top+40.,13.,Mist,Cond,0.,1.78,true);
    Write(M.IslandName,W-Inset,Top+1.,21.,Paper,Strong,1.,.04,true);
    Write(TEXT("ISLAND   ")+Number(M.Seed)+TEXT("      /      ")+Timer(M.Time),W-Inset,Top+37.,13.,Cool,Cond,1.,1.42,true);
    double L=X-280.;
    const TCHAR* Names[]={TEXT("LENS"),TEXT("EXPOSURE"),TEXT("FOCUS"),TEXT("FILTER")};
    int Focal=FMath::RoundToInt32(18./FMath::Tan(Eye.Fov*PI/360.));
    const FString Value[]={Number(Focal)+TEXT(" mm"),FString::Printf(TEXT("%+.1f EV"),Photo.Exposure),
        Photo.Focused?FString::Printf(TEXT("%.1f m"),Photo.Distance):TEXT("Deep"),Grade[Photo.Filter]};
    for(int I=0;I<4;++I)
    {
        if(I)Box(L+I*140.,Top+1.,1.2,46.,Op(Silver,.5));
        double Half=L+I*140.+70.;
        Write(Names[I],Half,Top,12.,Mist,Cond,.5,1.7,true);
        Write(Value[I],Half,Top+24.,17.,Paper,Body,.5,.0,true);
    }
    if(Age<2.87)
    {
        double Ease=Step(2.87,2.52,Age);
        Blade(X-181.,H-191.,353.,44.,Op(Ink,Ease*.91),8.);
        Write(Photo.Written?TEXT("PHOTO SAVED     /     Saved/Photos"):TEXT("COULD NOT SAVE IMAGE"),X,H-177.,16.,
            Op(Photo.Written?Cool:Hit,Ease),Cond,.5,1.24);
    }
    Blade(X-116.,H-113.,221.,50.,Gold,11.);
    Key(TEXT("ENTER"),X-91.,H-102.,28.,Paper,Ink);
    Write(TEXT("Take photo"),X-9.,H-96.,16.,Ink,Body);
    double Left=Inset,Right=W-Inset-501.;
    double Y1=H-122.,Y2=H-79.,Y3=H-36.;
    Guide(TEXT("WASD"),TEXT("Move"),Left,Y1);
    Guide(TEXT("SPACE / C"),TEXT("Up / down"),Left+180.,Y1);
    Guide(TEXT("SHIFT"),TEXT("Fast"),Left,Y2);
    Guide(TEXT("Q / E"),TEXT("Roll"),Left+180.,Y2);
    Guide(TEXT("V"),Photo.Free?TEXT("Pilot view"):TEXT("Free camera"),Left,Y3);
    Guide(TEXT("WHEEL"),TEXT("Lens"),Left+180.,Y3);
    Guide(TEXT("UP / DOWN"),TEXT("Exposure"),Right,Y1);
    Guide(TEXT("T"),TEXT("Filter"),Right+252.,Y1);
    Guide(TEXT("R"),TEXT("Reset"),Right+392.,Y1);
    Guide(TEXT("RMB"),TEXT("Focus here"),Right,Y2);
    Guide(TEXT("F"),TEXT("Focus lock"),Right+252.,Y2);
    Guide(TEXT("G"),TEXT("Grid"),Right+392.,Y2);
    Guide(TEXT("H"),TEXT("Hide controls"),Right,Y3);
    Guide(TEXT("F2 / ESC"),TEXT("Close"),Right+252.,Y3);
}
}
