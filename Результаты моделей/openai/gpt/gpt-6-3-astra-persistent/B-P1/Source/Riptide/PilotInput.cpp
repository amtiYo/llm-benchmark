#include "TideWorld.h"
#include "MenuLayout.h"
#include "UnrealClient.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonReader.h"
#include "Components/DirectionalLightComponent.h"
#include "Kismet/KismetSystemLibrary.h"

namespace Tide
{
namespace
{
FString PrefFile()
{
    FString Root;
    if(FParse::Value(FCommandLine::Get(),TEXT("TideRoot="),Root))Root/=TEXT("Saved");
    else Root=FPaths::ProjectSavedDir();
    FString TestName;
    FParse::Value(FCommandLine::Get(),TEXT("TideCheck="),TestName);
    if(TestName==TEXT("prefs"))return Root/TEXT("Tests/PreferenceProbe.json");
    return Root/TEXT("Riptide.json");
}
}
void FMatch::LoadSettings()
{
    FString Text;
    TSharedPtr<FJsonObject> Root;
    if(!FFileHelper::LoadFileToString(Text,*PrefFile())||!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text),Root)) return;
    auto Read=[&](const TCHAR* Name,double Fallback,double Low,double High)
    {
        double V0=Fallback;Root->TryGetNumberField(Name,V0);return FMath::Clamp(V0,Low,High);
    };
    Options.Sensitivity=Read(TEXT("look"),1.,.2,3.);
    Options.Fov=Read(TEXT("fov"),95.,78.,111.);
    Options.Volume=Read(TEXT("volume"),.8,0.,1.);
    Options.Music=Read(TEXT("music"),.45,0.,1.);
    Options.Scale=Read(TEXT("resolution"),100.,55.,100.);
    Options.Detail=int(Read(TEXT("detail"),2,0,2));
    Options.Difficulty=int(Read(TEXT("bots"),1,0,2));
    Root->TryGetBoolField(TEXT("invert"),Options.Invert);
    Root->TryGetBoolField(TEXT("fps"),Options.ShowFPS);
    CareerMatches=int(Read(TEXT("matches"),0,0,10000000));
    CareerWins=int(Read(TEXT("wins"),0,0,10000000));
    CareerKills=int(Read(TEXT("eliminations"),0,0,100000000));
    CareerBest=int(Read(TEXT("best"),0,0,Pilots));
}
void FMatch::SaveSettings()
{
    if((!Test.IsEmpty()&&Test!=TEXT("prefs"))||Automated)return;
    TSharedRef<FJsonObject> Root=MakeShared<FJsonObject>();
    Root->SetNumberField(TEXT("look"),Options.Sensitivity);
    Root->SetNumberField(TEXT("fov"),Options.Fov);
    Root->SetNumberField(TEXT("volume"),Options.Volume);
    Root->SetNumberField(TEXT("music"),Options.Music);
    Root->SetNumberField(TEXT("resolution"),Options.Scale);
    Root->SetNumberField(TEXT("detail"),Options.Detail);
    Root->SetNumberField(TEXT("bots"),Options.Difficulty);
    Root->SetBoolField(TEXT("invert"),Options.Invert);
    Root->SetBoolField(TEXT("fps"),Options.ShowFPS);
    Root->SetNumberField(TEXT("matches"),CareerMatches);
    Root->SetNumberField(TEXT("wins"),CareerWins);
    Root->SetNumberField(TEXT("eliminations"),CareerKills);
    Root->SetNumberField(TEXT("best"),CareerBest);
    FString Text;
    FJsonSerializer::Serialize(Root,TJsonWriterFactory<>::Create(&Text));
    const FString Dest=PrefFile(),Staged=Dest+TEXT(".partial");
    if(!FFileHelper::SaveStringToFile(Text,*Staged,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)||
        !IFileManager::Get().Move(*Dest,*Staged,true,false,false,true))
    {
        UE_LOG(LogTemp,Warning,TEXT("RIPTIDE unable to save preferences at %s"),*Dest);
        Tell(TEXT("COULD NOT SAVE"),TEXT("Check the Saved directory"),3.2);
    }
}
FInput FMatch::Input()
{
    FInput Cmd;
    if(!PC)return Cmd;
    auto Down=[&](FKey Key){return PC->IsInputKeyDown(Key);};
    auto Press=[&](FKey Key){return PC->WasInputKeyJustPressed(Key);};
    auto Released=[&](FKey Key){return PC->WasInputKeyJustReleased(Key);};
    auto Axis=[&](FKey Key)
    {
        float A=PC->GetInputAnalogKeyState(Key);
        return (A>0?1.:-1.)*Sat((FMath::Abs(A)-.13)/.87);
    };
    double DX=0,DY=0;
    if(PC->PlayerInput)
    {
        DX=PC->PlayerInput->GetRawKeyValue(EKeys::MouseX);
        DY=PC->PlayerInput->GetRawKeyValue(EKeys::MouseY);
    }
    // macOS may report one large displacement when Slate first hides and
    // centres the pointer. Reject the warp without filtering live motion.
    if(auto* Client=Owner->GetWorld()->GetGameViewport())
    {
        auto* Viewport=Client->Viewport;
        bool Captured=Viewport&&Viewport->HasMouseCapture()&&Viewport->HasFocus();
        if(Captured&&!UI.Captured)UI.InputGuard=FMath::Max(UI.InputGuard,2);
        UI.Captured=Captured;
    }
    if(UI.InputGuard>0)
    {
        --UI.InputGuard;
        DX=DY=0.;
    }
    DX=FMath::Clamp(DX,-640.,640.);DY=FMath::Clamp(DY,-640.,640.);
    if(Photo.Open||Press(EKeys::F2))
    {
        if(PhotoInput(DX,DY,false))return Cmd;
    }
    int32 ScreenW=1440,ScreenH=900;
    PC->GetViewportSize(ScreenW,ScreenH);
    double Scale=UIScale(ScreenW,ScreenH);
    FMenuLayout Menu(FMath::Max(640.,ScreenW/Scale),FMath::Max(480.,ScreenH/Scale));
    bool Moved=FMath::Abs(DX)+FMath::Abs(DY)>.01;
    bool Click=Press(EKeys::LeftMouseButton),BackClick=Press(EKeys::RightMouseButton);
    if(!Down(EKeys::LeftMouseButton))UI.SwallowClick=false;
    if((UI.Paused||UI.Map||Ended)&&Click)UI.SwallowClick=true;
    if(UI.Paused||Ended)
    {
        if(Moved)UI.Pointing=true;
        UI.Cursor.X=FMath::Clamp(UI.Cursor.X+DX/Scale,0.,Menu.W-1.);
        UI.Cursor.Y=FMath::Clamp(UI.Cursor.Y-DY/Scale,0.,Menu.H-1.);
    }
    if(Click&&UI.Paused&&UI.Pointing&&Menu.In(UI.Cursor,Menu.W-352.,Menu.H*.5+168.,300.,53.)&&PhotoInput(DX,DY,true))return Cmd;
    auto CloseGuide=[&]()
    {
        UI.Instructions=false;UI.Paused=UI.ReturnMenu;UI.ReturnMenu=false;UI.Pointing=false;
    };
    bool Esc=Press(EKeys::Escape)||Press(EKeys::P)||Press(EKeys::Gamepad_Special_Right);
    bool Enter=Press(EKeys::Enter)||Press(EKeys::Gamepad_FaceButton_Bottom);
    if(Press(EKeys::F10)){UI.NoHUD=!UI.NoHUD;}
    // The engine viewport already handles F11 and Alt+Enter.
    if(Press(EKeys::F3)){Options.ShowFPS=!Options.ShowFPS;SaveSettings();}
    if(Press(EKeys::F1))
    {
        if(UI.Instructions)CloseGuide();
        else
        {
            UI.ReturnMenu=UI.Paused;
            UI.Instructions=UI.Paused=true;UI.Map=UI.MapHeld=UI.NoHUD=false;
        }
        return Cmd;
    }
    if(ReviewInput(Menu.W,Menu.H,Click,Esc,Enter))return Cmd;
    if(Esc)
    {
        if(UI.Map){UI.Map=false;UI.MapHeld=false;}
        else if(UI.Instructions)CloseGuide();
        else if(UI.Submenu!=0){UI.Submenu=0;UI.Pointing=false;}
        else
        {
            UI.Paused=!UI.Paused;UI.Menu=0;UI.Submenu=0;UI.NoHUD=false;
            UI.Pointing=false;UI.Cursor=V2(327.,Menu.Top(0)+10.);
            SaveSettings();
        }
        Sound(TEXT("tick"),Player().P,.4,1.,true);
        return Cmd;
    }
    if(UI.Paused)
    {
        if(UI.Instructions)
        {
            if(Enter||Press(EKeys::SpaceBar)||Click||BackClick)CloseGuide();
            return Cmd;
        }
        if(UI.Submenu!=0)
        {
            int Selection=Menu.Confirm(UI.Cursor);
            if(Enter||(Click&&UI.Pointing&&Selection==1))
            {
                if(UI.Submenu==1)Restart=true;
                else UKismetSystemLibrary::QuitGame(Owner,PC,EQuitPreference::Quit,false);
            }
            else if(Press(EKeys::BackSpace)||BackClick||(Click&&UI.Pointing&&Selection==2))
            {
                UI.Submenu=0;UI.Pointing=false;
            }
            return Cmd;
        }
        int VStep=(Press(EKeys::Down)||Press(EKeys::S)||Press(EKeys::MouseScrollDown)||Press(EKeys::Gamepad_DPad_Down))-
                  (Press(EKeys::Up)||Press(EKeys::W)||Press(EKeys::MouseScrollUp)||Press(EKeys::Gamepad_DPad_Up));
        int HStep=(Press(EKeys::Right)||Press(EKeys::D)||Press(EKeys::Gamepad_DPad_Right))-
                  (Press(EKeys::Left)||Press(EKeys::A)||Press(EKeys::Gamepad_DPad_Left));
        int Hover=Menu.Hover(UI.Cursor);
        if(VStep||HStep||Enter)UI.Pointing=false;
        if(UI.Pointing&&Hover>=0)
        {
            if(UI.Menu!=Hover)Sound(TEXT("tick"),Player().P,.24,1.14,true);
            UI.Menu=Hover;
            if(Click||BackClick)
            {
                bool Toggle=Hover>=2&&Hover<=10;
                if(Toggle)HStep=BackClick||(UI.Cursor.X>337.&&UI.Cursor.X<469.)?-1:1;
                else Enter=Click;
            }
        }
        UI.Menu=(UI.Menu+VStep+13)%13;
        if(!UI.Pointing)UI.Cursor=V2(327.,Menu.Top(UI.Menu)+10.);
        if(Enter&&!HStep)HStep=1;
        if(VStep||HStep)Sound(TEXT("tick"),Player().P,.45,1.12,true);
        if(HStep)
        {
            switch(UI.Menu)
            {
                case 0:if(Enter)UI.Paused=false;break;
                case 1:if(Enter){UI.ReturnMenu=true;UI.Instructions=true;}break;
                case 2:Options.Sensitivity=FMath::Clamp(Options.Sensitivity+HStep*.1,.2,3.);break;
                case 3:Options.Invert=!Options.Invert;break;
                case 4:Options.Fov=FMath::Clamp(Options.Fov+HStep*2.,79.,111.);break;
                case 5:Options.Difficulty=(Options.Difficulty+HStep+3)%3;break;
                case 6:Options.Volume=FMath::Clamp(Options.Volume+HStep*.1,.0,1.);break;
                case 7:Options.Music=FMath::Clamp(Options.Music+HStep*.05,.0,1.);break;
                case 8:
                    Options.Scale=FMath::Clamp(Options.Scale+HStep*5.,55.,100.);
                    if(auto* Cv=IConsoleManager::Get().FindConsoleVariable(TEXT("r.ScreenPercentage")))Cv->Set(float(Options.Scale),ECVF_SetByCode);
                    break;
                case 9:
                    Options.Detail=(Options.Detail+HStep+3)%3;
                    ApplyDetail();
                    break;
                case 10:Options.ShowFPS=!Options.ShowFPS;break;
                case 11:if(Enter)UI.Submenu=1;break;
                case 12:if(Enter)UI.Submenu=2;break;
            }
            SaveSettings();
        }
        return Cmd;
    }
    if(!Player().Alive()||Ended)
    {
        if(Enter||Press(EKeys::R)||(Ended&&Click&&UI.Pointing&&Menu.In(UI.Cursor,78.,Menu.H*.5+241.,284.,65.)))Restart=true;
        if(Ended&&Click&&UI.Pointing&&Menu.In(UI.Cursor,580.,Menu.H*.5+241.,170.,65.))
        {
            UI.Menu=0;UI.Paused=true;UI.Cursor=V2(327.,Menu.Top(0)+10.);
        }
        if(!Ended&&(Press(EKeys::SpaceBar)||Press(EKeys::LeftMouseButton)||Press(EKeys::Gamepad_FaceButton_Right)))
        {
            for(int32 I=1;I<Agents.Num();++I)
            {
                int N=(I+Focus)%Agents.Num();
                if(Agents[N].Alive()){Focus=N;break;}
            }
        }
        if(Press(EKeys::V))UI.FirstDrive=!UI.FirstDrive;
        if(Press(EKeys::M))UI.Map=!UI.Map;
        return Cmd;
    }
    bool WantMap=Press(EKeys::M)||Press(EKeys::Gamepad_Special_Left);
    if(WantMap||Press(EKeys::Tab))
    {
        UI.MapHeld=Press(EKeys::Tab);
        UI.Map=UI.MapHeld||!UI.Map;
        if(UI.Map)
        {
            V Point=UI.Pinged?UI.Marker:Player().P;
            UI.MapX=Point.Y/SeaExtent;UI.MapY=-Point.X/SeaExtent;
        }
        Sound(TEXT("tick"),Player().P,.35,.82,true);
    }
    if(UI.MapHeld&&Released(EKeys::Tab)){UI.Map=false;UI.MapHeld=false;}
    if(UI.Map)
    {
        if(Player().State==EState::Flight)
        {
            if(Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_FaceButton_Bottom))
            {
                UI.Map=UI.MapHeld=false;
                Cmd.Jump=true;return Cmd;
            }
            if(Press(EKeys::W))Cmd.Forward=1.;
        }
        UI.MapX=FMath::Clamp(UI.MapX+DX*.0028+Axis(EKeys::Gamepad_LeftX)*Delta*1.27,-1.,1.);
        UI.MapY=FMath::Clamp(UI.MapY-DY*.0028-Axis(EKeys::Gamepad_LeftY)*Delta*1.27,-1.,1.);
        if(Press(EKeys::LeftMouseButton)||Press(EKeys::MiddleMouseButton)||Enter)
        {
            UI.Marker=Ground(V(-UI.MapY*SeaExtent,UI.MapX*SeaExtent,0));UI.Marker.Z=FMath::Max(.1,UI.Marker.Z);
            if(Helios.Valid())
            {
                V Deck=Helios.OnBoard(UI.Marker);
                // One map pixel spans several metres. Snap to the closest
                // clear drop position instead of a rail or the ocean floor.
                if(FMath::Abs(Deck.X)<62.&&FMath::Abs(Deck.Y)<32.)
                {
                    double Best=1.e7;
                    for(const V& Entry:Helios.Entries)
                    {
                        double D=V::DistSquared2D(Entry,Deck);
                        if(D<Best){Best=D;UI.Marker=Helios.World(Entry);}
                    }
                }
            }
            UI.Pinged=true;
            Sound(TEXT("mark"),UI.Marker,.85,1.,true);
        }
        if(Press(EKeys::RightMouseButton)||Press(EKeys::BackSpace))UI.Pinged=false;
        return Cmd;
    }
    Cmd.Forward=FMath::Clamp((Down(EKeys::W)-Down(EKeys::S))+Axis(EKeys::Gamepad_LeftY),-1.,1.);
    Cmd.Right=FMath::Clamp((Down(EKeys::D)-Down(EKeys::A))+Axis(EKeys::Gamepad_LeftX),-1.,1.);
    double Sens=Options.Sensitivity*(Look.Fov/95.);
    Cmd.MouseX=DX*.124*Sens+Axis(EKeys::Gamepad_RightX)*Delta*154.*Sens;
    Cmd.MouseY=(DY*.124*Sens+Axis(EKeys::Gamepad_RightY)*Delta*126.*Sens)*(Options.Invert?-1.:1.);
    Cmd.Inspect=Press(EKeys::I);
    Cmd.Action=Press(EKeys::E)||Press(EKeys::F)||Press(EKeys::Gamepad_FaceButton_Left);
    Cmd.Jump=Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_FaceButton_Bottom);
    Cmd.JumpHeld=Down(EKeys::SpaceBar)||Down(EKeys::Gamepad_FaceButton_Bottom);
    Cmd.Crouch=Down(EKeys::C)||Down(EKeys::LeftControl)||Down(EKeys::Gamepad_FaceButton_Right);
    Cmd.Rise=Cmd.JumpHeld-Cmd.Crouch;
    Cmd.Fire=(!UI.SwallowClick&&Down(EKeys::LeftMouseButton))||Down(EKeys::Gamepad_RightTrigger);
    Cmd.Fired=(!UI.SwallowClick&&Press(EKeys::LeftMouseButton))||Press(EKeys::Gamepad_RightTrigger);
    Cmd.Aim=Down(EKeys::RightMouseButton)||Down(EKeys::LeftAlt)||Down(EKeys::Gamepad_LeftTrigger);
    Cmd.Run=Down(EKeys::LeftShift)||Down(EKeys::RightShift)||Down(EKeys::Gamepad_LeftThumbstick);
    Cmd.Reload=Press(EKeys::R)||Press(EKeys::Gamepad_RightShoulder);
    Cmd.Heal=Press(EKeys::H)||Press(EKeys::Four)||Press(EKeys::Gamepad_DPad_Up);
    Cmd.Ability=Press(EKeys::Q)||Press(EKeys::ThumbMouseButton)||Press(EKeys::Gamepad_LeftShoulder);
    Cmd.View=Press(EKeys::V)||Press(EKeys::Gamepad_RightThumbstick);
    if(Cmd.View)UI.FirstDrive=!UI.FirstDrive;
    if(Press(EKeys::One))Cmd.Swap=0;
    if(Press(EKeys::Two))Cmd.Swap=1;
    if(Press(EKeys::MouseScrollDown)||Press(EKeys::MouseScrollUp)||Press(EKeys::X)||Press(EKeys::Gamepad_FaceButton_Top))
        Cmd.Swap=1-Player().Slot;
    if(Press(EKeys::MiddleMouseButton)||Press(EKeys::T)||Press(EKeys::Gamepad_DPad_Right))
    {
        auto Ray=Cast(Look.P,Look.Angles.Vector(),1400.,0,false,!Player().Submerging);
        UI.Marker=Ray.Hit?Ray.Point:Ground(Player().P+Dir(Player().Yaw)*325.);
        UI.Pinged=true;
        Sound(TEXT("mark"),UI.Marker,.77,1.,true);
    }
    if(UI.Pinged&&V::Dist(UI.Marker,Player().P)<5.)UI.Pinged=false;
    return Cmd;
}
}
