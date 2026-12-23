#include "Raid.h"
#include "GameFramework/PlayerInput.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "HAL/IConsoleManager.h"
#include "Engine/World.h"
using namespace BW;

void FRaid::Mark(FVector Point)
{
    Pin=Point;
    Pin.Z=FMath::Max(1.,Pin.Z);
    HasPin=true;
    Cue(EBeat::Ping,Player().Eye(),FVector::UpVector,0);
}
void FRaid::SetPanel(EPanel Change)
{
    if(Panel==Change) return;
    UI.Row=0;
    UI.Hover=-1;
    UI.Rows.Reset();
    UI.LastPanel=Age;
    UI.IgnoreClick=true;
    UI.Mouse={UI.Width*.5,UI.Height*.5};
    UI.Previous=UI.Mouse;
    Panel=Change;
    if(Panel==EPanel::Map)
    {
        UI.Mouse=UI.MapMid();
        UI.Zoom=1;
        UI.MapCenter=FVector2D::ZeroVector;
    }
    Lens.ToggledAim=false;
    Player().Input=FActions();
    Cue(EBeat::Select,Player().Eye(),FVector::UpVector,0,int(Change));
}
bool FRaid::Menus(float Delta)
{
    UI.Rate=FMath::Lerp(UI.Rate,1.f/FMath::Max(Delta,.001f),UI.Rate<1?1.f:FMath::Min(1.f,Delta*3.f));
    auto Press=[&](const FKey& Key){return PC->WasInputKeyJustPressed(Key);};
    auto Key=[&](const FKey& K){return PC->IsInputKeyDown(K);};
    bool Back=Press(EKeys::Escape) || Press(EKeys::P);
    if(Press(EKeys::F10))
    {
        Options.ShowFPS=!Options.ShowFPS;
        RefreshSettings(true);
    }
    if(Panel==EPanel::Play && Outcome!=EEnding::Fighting)
    {
        if(Press(EKeys::Enter) && Time-EndTime>.47f)
        {
            Restart=true;
            Respawn=Age+.13f;
            return true;
        }
        if(Outcome==EEnding::Observe && Press(EKeys::SpaceBar)) Spectate();
        else if(Outcome==EEnding::Out && Champion<0 && Time-Player().Died>.47f && Press(EKeys::SpaceBar))
            Spectate(Player().Slayer);
    }
    if(Press(EKeys::F1))
    {
        SetPanel(Panel==EPanel::Guide?EPanel::Play:EPanel::Guide);
        return true;
    }
    if(Press(EKeys::M) && (Panel==EPanel::Play || Panel==EPanel::Map) && Outcome!=EEnding::Win && Outcome!=EEnding::Out)
    {
        SetPanel(Panel==EPanel::Map?EPanel::Play:EPanel::Map);
        return true;
    }
    if(Press(EKeys::Tab) && (Panel==EPanel::Play || Panel==EPanel::Inventory) && Player().Ready() && Champion<0)
    {
        SetPanel(Panel==EPanel::Play?EPanel::Inventory:EPanel::Play);
        return true;
    }
    if(Back)
    {
        EPanel New=Panel==EPanel::Play || Panel==EPanel::Settings || Panel==EPanel::Guide?EPanel::Pause:EPanel::Play;
        SetPanel(New);
        return true;
    }
    if(Panel==EPanel::Play)
    {
        if(Press(EKeys::MiddleMouseButton) && Outcome==EEnding::Fighting)
        {
            const FContact Aim=Trace(Eye,Eye+Look.Vector()*280000,0,0);
            if(Aim.Blocked)
            {
                if(HasPin && FVector::Dist2D(Aim.Pos,Pin)<1500.f) HasPin=false;
                else Mark(Aim.Pos);
            }
        }
        return false;
    }
    UI.Previous=UI.Mouse;
    if(PC->PlayerInput)
    {
        double DX=PC->PlayerInput->GetRawKeyValue(EKeys::MouseX);
        double DY=PC->PlayerInput->GetRawKeyValue(EKeys::MouseY);
        UI.Mouse.X=FMath::Clamp(UI.Mouse.X+DX/UI.Ratio,1.,UI.Width-1.);
        UI.Mouse.Y=FMath::Clamp(UI.Mouse.Y-DY/UI.Ratio,1.,UI.Height-1.);
    }
    UI.JustMoved=!UI.Mouse.Equals(UI.Previous,.01);
    if(Panel==EPanel::Map)
    {
        if(Press(EKeys::MouseScrollUp) || Press(EKeys::MouseScrollDown))
        {
            FVector2D Focus=UI.MapPoint(UI.Mouse);
            UI.Zoom=FMath::Clamp(UI.Zoom*(Press(EKeys::MouseScrollUp)?1.33f:.752f),1.f,8.f);
            UI.MapCenter+=Focus-UI.MapPoint(UI.Mouse);
        }
        FVector2D Pan(float(Key(EKeys::D)||Key(EKeys::Right))-float(Key(EKeys::A)||Key(EKeys::Left)),
            float(Key(EKeys::S)||Key(EKeys::Down))-float(Key(EKeys::W)||Key(EKeys::Up)));
        UI.MapCenter+=Pan.GetSafeNormal()*Frame*144000./UI.Zoom;
        UI.Constrain();
        if(Press(EKeys::LeftMouseButton))
        {
            FVector2D Point=UI.MapPoint(UI.Mouse);
            if((UI.Mouse-UI.MapMid()).GetAbsMax()<UI.MapSpan()*.5)
                Mark(Island.Snap(FVector(-Point.Y,Point.X,0)));
        }
        if(Press(EKeys::RightMouseButton)) HasPin=false;
        if(Press(EKeys::SpaceBar)||Press(EKeys::Enter)) SetPanel(EPanel::Play);
        return Player().Drop==EDescent::Cabin;
    }
    UI.Hover=-1;
    const int32 Count=UI.Rows.Num();
    if(Count>0)
    {
        for(int32 I=0;I<Count;++I)
        {
            const FVector4& B=UI.Rows[I];
            if(UI.Mouse.X>=B.X && UI.Mouse.X<=B.Z && UI.Mouse.Y>=B.Y && UI.Mouse.Y<=B.W)
            {
                UI.Hover=I;
                if(UI.JustMoved) UI.Row=I;
                break;
            }
        }
        const int Move=int(Press(EKeys::Down)||Press(EKeys::S)||Press(EKeys::MouseScrollDown))
            -int(Press(EKeys::Up)||Press(EKeys::W)||Press(EKeys::MouseScrollUp));
        if(Move!=0)
        {
            UI.Row=(UI.Row+Move+Count)%Count;
            Cue(EBeat::Select,Player().Eye(),FVector::UpVector,0,1,.45f);
        }
        const bool Increase=Press(EKeys::Right)||Press(EKeys::D);
        const bool Decrease=Press(EKeys::Left)||Press(EKeys::A);
        if(Press(EKeys::LeftMouseButton) && UI.Hover>=0)
        {
            UI.Row=UI.Hover;
            FVector4 B=UI.Rows[UI.Row];
            MenuKey(UI.Row,UI.Mouse.X<(B.X+B.Z)*.5?-1:1);
        }
        else if(Press(EKeys::Enter) || Press(EKeys::SpaceBar) || (Panel==EPanel::Settings && (Increase || Decrease)))
            MenuKey(UI.Row,Decrease?-1:1);
    }
    if(Panel==EPanel::Inventory)
    {
        if(Press(EKeys::One)) MenuKey(0);
        else if(Press(EKeys::Two)) MenuKey(1);
    }
    return true;
}
void FRaid::MenuKey(int32 Id,int32 Direction)
{
    if(Panel==EPanel::Pause)
    {
        switch(Id)
        {
            case 0:SetPanel(EPanel::Play);break;
            case 1:SetPanel(EPanel::Guide);break;
            case 2:SetPanel(EPanel::Settings);break;
            case 3:Restart=true;Respawn=Age+.14f;break;
            case 4:FPlatformMisc::RequestExit(false);break;
        }
    }
    else if(Panel==EPanel::Guide) SetPanel(EPanel::Pause);
    else if(Panel==EPanel::Inventory)
    {
        auto& Op=Player();
        if(Id<2 && Op.Bag.Slots[Id].Valid()) Equip(Op,Id);
        if(Id>=2 && Id<=4)
        {
            const int Kit=1<<(Id-2);
            if(!StartFit(Op,Op.Bag.Hand().Parts&Kit?-Kit:Kit))
            {
                Cue(EBeat::Select,Op.Eye(),FVector::UpVector,0,1,.41f);
                return;
            }
        }
        SetPanel(EPanel::Play);
    }
    else if(Panel==EPanel::Settings)
    {
        switch(Id)
        {
            case 0:Options.Sensitivity+=Direction*.005f;break;
            case 1:Options.FieldOfView+=Direction*3;break;
            case 2:Options.Volume+=Direction*.05f;break;
            case 3:Options.Quality=(Options.Quality+Direction+3)%3;break;
            case 4:Options.Invert=!Options.Invert;break;
            case 5:Options.ToggleADS=!Options.ToggleADS;break;
            case 6:Options.SprintToggle=!Options.SprintToggle;break;
            case 7:Options.ShowHints=!Options.ShowHints;break;
            case 8:Options.ShowFPS=!Options.ShowFPS;break;
            default:SetPanel(EPanel::Pause);return;
        }
        RefreshSettings(true);
        Cue(EBeat::Select,Player().Eye(),FVector::UpVector,0,2,.56f);
    }
}
void FRaid::RefreshSettings(bool Save)
{
    constexpr auto Section=TEXT("Breakwater.Player");
    if(!Save && !Testing)
    {
        GConfig->GetFloat(Section,TEXT("Sensitivity"),Options.Sensitivity,GGameUserSettingsIni);
        GConfig->GetFloat(Section,TEXT("FOV"),Options.FieldOfView,GGameUserSettingsIni);
        GConfig->GetFloat(Section,TEXT("Volume"),Options.Volume,GGameUserSettingsIni);
        GConfig->GetInt(Section,TEXT("Quality"),Options.Quality,GGameUserSettingsIni);
        GConfig->GetBool(Section,TEXT("InvertY"),Options.Invert,GGameUserSettingsIni);
        GConfig->GetBool(Section,TEXT("ToggleAim"),Options.ToggleADS,GGameUserSettingsIni);
        GConfig->GetBool(Section,TEXT("ToggleSprint"),Options.SprintToggle,GGameUserSettingsIni);
        GConfig->GetBool(Section,TEXT("Hints"),Options.ShowHints,GGameUserSettingsIni);
        GConfig->GetBool(Section,TEXT("ShowFPS"),Options.ShowFPS,GGameUserSettingsIni);
    }
    Options.Sensitivity=FMath::Clamp(Options.Sensitivity,.015f,.37f);
    Options.FieldOfView=FMath::Clamp(Options.FieldOfView,73.f,115.f);
    Options.Volume=Sat(Options.Volume);
    if(!Save) FParse::Value(FCommandLine::Get(),TEXT("BWQuality="),Options.Quality);
    Options.Quality=FMath::Clamp(Options.Quality,0,2);
    FApp::SetVolumeMultiplier(Testing || FParse::Param(FCommandLine::Get(),TEXT("nosound"))?0.f:FMath::Pow(Options.Volume,1.58f));
    auto Cvar=[&](const TCHAR* Name,int Value)
    {
        if(auto* C=IConsoleManager::Get().FindConsoleVariable(Name)) C->Set(Value,ECVF_SetByCode);
    };
    const int Q=Options.Quality;
    Cvar(TEXT("r.ScreenPercentage"),Q==0?72:(Q==1?90:100));
    Cvar(TEXT("r.Shadow.MaxCSMResolution"),Q==0?1024:(Q==1?1536:2048));
    Cvar(TEXT("r.Shadow.CSM.MaxCascades"),Q==0?2:3);
    Cvar(TEXT("r.SSR.Quality"),Q==0?0:(Q==1?1:2));
    Cvar(TEXT("r.AmbientOcclusionLevels"),Q==0?0:1);
    Cvar(TEXT("r.BloomQuality"),Q==0?2:3);
    if(Save && !Testing)
    {
        GConfig->SetFloat(Section,TEXT("Sensitivity"),Options.Sensitivity,GGameUserSettingsIni);
        GConfig->SetFloat(Section,TEXT("FOV"),Options.FieldOfView,GGameUserSettingsIni);
        GConfig->SetFloat(Section,TEXT("Volume"),Options.Volume,GGameUserSettingsIni);
        GConfig->SetInt(Section,TEXT("Quality"),Options.Quality,GGameUserSettingsIni);
        GConfig->SetBool(Section,TEXT("InvertY"),Options.Invert,GGameUserSettingsIni);
        GConfig->SetBool(Section,TEXT("ToggleAim"),Options.ToggleADS,GGameUserSettingsIni);
        GConfig->SetBool(Section,TEXT("ToggleSprint"),Options.SprintToggle,GGameUserSettingsIni);
        GConfig->SetBool(Section,TEXT("Hints"),Options.ShowHints,GGameUserSettingsIni);
        GConfig->SetBool(Section,TEXT("ShowFPS"),Options.ShowFPS,GGameUserSettingsIni);
        GConfig->Flush(false,GGameUserSettingsIni);
    }
}

void FRaid::RestartMatch()
{
    Respawn=Age+30;
    UGameplayStatics::OpenLevel(Pawn,FName(TEXT("/Engine/Maps/Entry")),true);
}

void FRaid::Spectate(int32 Preferred)
{
    if(!Player().Dead || Champion>=0) return;
    for(int I=1;I<=Troops.Num();++I)
    {
        int32 Index=I==1 && Preferred>0?Preferred:((Watching+I)%Troops.Num());
        if(!Troops.IsValidIndex(Index) || Troops[Index].Dead || Troops[Index].Drop==EDescent::Cabin) continue;
        Watching=Index;
        Outcome=EEnding::Observe;
        Lens=FPlayerView();
        Hands=FArmState();
        Panel=EPanel::Play;
        return;
    }
}

void FRaid::ResultsCamera()
{
    ShowHands(-1);
    const auto& S=Subject();
    FVector Target=S.Feet+Up(S.Dead?68:145);
    float TimeSince=Time-EndTime;
    float EaseIn=Ramp(0,1.41f,TimeSince);
    FRotator Rotation(S.Dead?-19:-6,S.Facing.Yaw+4+TimeSince*3.1,0);
    FVector Start=S.Eye()+Up(19);
    FVector Offset=Target-Rotation.Vector()*(S.Dead?318:416)+Right(East(Rotation.Yaw))*43;
    FSurfaceHit Barrier;
    if(Field.Sweep(Target,Offset,Barrier,12)) Offset=Barrier.Point+Barrier.Normal*15;
    Offset.Z=FMath::Max(Offset.Z,double(Island.Ground(Offset)+32.f));
    FVector P=FMath::Lerp(Start,Offset,double(EaseIn));
    FRotator A=FMath::Lerp(S.Facing,Rotation,EaseIn);
    A.Yaw+=EaseIn*11.f;
    SetCamera(P,A,FMath::Lerp(Options.FieldOfView,71.f,EaseIn));
}
