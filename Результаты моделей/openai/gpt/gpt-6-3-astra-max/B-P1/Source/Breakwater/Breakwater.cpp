#include "Breakwater.h"
IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, Breakwater, "Breakwater");
#include "Kismet/GameplayStatics.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Engine.h"
#include "Engine/LocalPlayer.h"
#include "Materials/MaterialInterface.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#endif
#include "Misc/ConfigCacheIni.h"
#include "Match.h"

ABreakwaterMode::ABreakwaterMode()
{
    DefaultPawnClass=nullptr;
    HUDClass=AOverlayHUD::StaticClass();
}

void ABreakwaterMode::BeginPlay()
{
    Super::BeginPlay();
    APlayerController* Player=GetWorld()->GetFirstPlayerController();
    if(!Player)return;
    auto* Islander=GetWorld()->SpawnActor<AIslander>();
    Player->Possess(Islander);
    Player->SetViewTarget(Islander);
    Islander->Round=MakeShared<FMatch>(Islander);
}

AIslander::AIslander()
{
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Earth")));
    Lens=CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));Lens->SetupAttachment(GetRootComponent());
    Lens->bConstrainAspectRatio=false;
}
void AIslander::Tick(float Dt)
{
    Super::Tick(Dt);
    if(Round)Round->Tick(Dt);
}

bool FMatch::Press(FKey K)const{return PC->WasInputKeyJustPressed(K);}
bool FMatch::Down(FKey K)const{return PC->IsInputKeyDown(K);}
double FMatch::Axis(FKey K,FKey L)const{return (Down(K)?1.:0.)-(Down(L)?1.:0.);}
void FMatch::Toggle(bool UI)
{
    PC->bShowMouseCursor=UI;
    if(UI){
        FInputModeGameAndUI Mode;
        Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock).SetHideCursorDuringCapture(false);
        PC->SetInputMode(Mode);
    }else{
        FInputModeGameOnly Mode;
        Mode.SetConsumeCaptureMouseDown(false);
        PC->SetInputMode(Mode);
    }
}
void FMatch::SaveOptions()
{
    GConfig->SetDouble(TEXT("Pilot"),TEXT("LookSpeed"),Sens,GGameUserSettingsIni);
    GConfig->SetDouble(TEXT("Pilot"),TEXT("Sound"),Volume,GGameUserSettingsIni);
    GConfig->SetInt(TEXT("Pilot"),TEXT("Resolution"),Quality,GGameUserSettingsIni);
    GConfig->SetBool(TEXT("Pilot"),TEXT("InvertY"),InvertY,GGameUserSettingsIni);
    GConfig->Flush(false,GGameUserSettingsIni);
}
void FMatch::Resolution()
{
    Quality=FMath::Clamp(Quality,0,2);
    PC->ConsoleCommand(Quality==1?TEXT("r.ScreenPercentage 85"):Quality==2?TEXT("r.ScreenPercentage 100"):TEXT("r.ScreenPercentage 68"));
}
void FMatch::Replay(){SaveOptions();UGameplayStatics::OpenLevel(Owner,FName(TEXT("/Engine/Maps/Entry")));}

FMatch::FMatch(AIslander* Pawn) : Owner(Pawn),PC(CastChecked<APlayerController>(Pawn->GetController()))
{
    Start=FPlatformTime::Seconds();
    Seed=FMath::RandRange(10000,99999);
    FParse::Value(FCommandLine::Get(),TEXT("Seed="),Seed);
    #if !UE_BUILD_SHIPPING
    FParse::Value(FCommandLine::Get(),TEXT("Survey="),Test);
    if(Test==TEXT("Series")){
        static int SeriesID=0;
        Seed=10000+(Seed-10000+SeriesID*17183)%90000;
        TestStep=++SeriesID;
    }
    #endif
    Rand.Initialize(Seed);
    Toggle(false);
    BuildSky();
    Island();
    View.Init(Owner->Lens,Plane,Instrument);
    Deploy();
    Sound.Init(Pawn);
    Plane->SetWorldRotation(FRotator(-7,0,0));
    Camera=AirPos;Look=FRotator(-24,0,0);
    Owner->Lens->SetFieldOfView(93.f);
    Owner->Lens->SetWorldLocationAndRotation(Camera,Look);
    GConfig->GetDouble(TEXT("Pilot"),TEXT("LookSpeed"),Sens,GGameUserSettingsIni);
    GConfig->GetDouble(TEXT("Pilot"),TEXT("Sound"),Volume,GGameUserSettingsIni);
    GConfig->GetInt(TEXT("Pilot"),TEXT("Resolution"),Quality,GGameUserSettingsIni);
    GConfig->GetBool(TEXT("Pilot"),TEXT("InvertY"),InvertY,GGameUserSettingsIni);
    Resolution();
    UE_LOG(LogTemp,Display,TEXT("BW world ready %.2fs"),FPlatformTime::Seconds()-Start);
}
void FMatch::Tick(double Dt)
{
    if(Loading){
        // Finish on-demand shaders after the first scene submission. No drop
        // timer, AI movement or mouse delta is consumed during material setup.
        ++Preparing;
        if(Preparing==3){
            #if WITH_EDITOR
            Jobs=GShaderCompilingManager?GShaderCompilingManager->GetNumRemainingJobs():0;
            if(Jobs>0){Preparing=2;return;}
            FAssetCompilingManager::Get().FinishAllCompilation();
            for(auto& Asset:Owner->Bank)if(auto* M=Cast<UMaterialInterface>(Asset.Get()))M->EnsureIsComplete();
            if(GShaderCompilingManager)GShaderCompilingManager->FinishAllCompilation();
            #endif
            UE_LOG(LogTemp,Display,TEXT("BW shaders ready %.2fs"),FPlatformTime::Seconds()-Start);
        }
        Loading=Preparing<6;
        return;
    }
    Real+=Dt;Frames++;
    if(Frames>55&&Test.Len()>0)Timings.Add(Dt);
    Dt=FMath::Clamp(Dt,.001,.067);
    float X=0,Y=0;PC->GetInputMouseDelta(X,Y);
    DX=FMath::Clamp(X*Sens*.86*Fov/93.,-49.,49.);
    DY=FMath::Clamp(Y*Sens*.86*Fov/93.,-49.,49.)*(InvertY?-1.:1.);
    if(Frames<7){DX=DY=0.;}
    if(Test==TEXT("Interface"))TestDrive(Dt);
    if(Press(EKeys::Escape)||Press(EKeys::P)){
        if(Map)Map=false;else Pause=!Pause;
        Toggle(Pause);
        if(!Pause)SaveOptions();
    }
    if(Pause){
        if(Test==TEXT("Controls")){TestDrive(Dt);return;}
        if(Press(EKeys::Q)){SaveOptions();FPlatformMisc::RequestExit(false);return;}
        if(Press(EKeys::R)){Replay();return;}
        Volume=FMath::Clamp(Volume+.05*(Press(EKeys::Right)-Press(EKeys::Left)),0.,1.5);
        Sens=FMath::Clamp(Sens+.1*(Press(EKeys::Up)-Press(EKeys::Down)),.25,3.);
        if(Press(EKeys::I))InvertY=!InvertY;
        if(Press(EKeys::F)){
            Quality=(Quality+1)%3;
            Resolution();
        }
        Visuals(0.);return;
    }
    auto& U=Me();
    if((!U.Alive()||Ended)&&Press(EKeys::Enter)){Replay();return;}
    if(!Down(EKeys::LeftMouseButton))SuppressFire=false;
    if(Press(EKeys::F1))Free=!Free;
    if(Press(EKeys::M)&&!Ended&&U.Alive()){Map=!Map;Toggle(Map);Sound.Play(SClick,FVector(0),.46);}
    if(Map){
        DX=DY=0.;
        int W,H; PC->GetViewportSize(W,H);
        if(PC->GetMousePosition(X,Y)){
            double Size=FMath::Min(W*.79,H*.82);
            Cursor=FVector2D((X-W*.5)/Size,(Y-H*.5)/Size);
            if(Press(EKeys::LeftMouseButton)&&FMath::Abs(Cursor.X)<.5&&FMath::Abs(Cursor.Y)<.5){
                Marker=FVector(-Cursor.Y*Half*2,Cursor.X*Half*2,0);
                Marker.Z=FMath::Max(0.,Alt(Marker));Mark=true;
                if(FMath::Abs(Marker.X-Ship.X)<1390&&FMath::Abs(Marker.Y-Ship.Y)<4600)
                    Marker=Ship+FVector(0,0,372);
                Sound.Play(SPing); SuppressFire=true;Map=false;Toggle(false);
            }
            if(Press(EKeys::RightMouseButton))Mark=false;
        }
    }
    if(Test.Len()>0&&Test!=TEXT("Interface"))TestDrive(Dt);
    if(!Ended){
        if(Test==TEXT("Sim")||Test==TEXT("Series")){
            for(int j=0;j<12&&!Ended;j++)Flow(.041667);
        }else Flow(Test==TEXT("Voyage")?.05:Dt);
    }else EndTime+=Dt;
    if(!U.Alive()){
        DeathTime+=Dt;
        if(!Ended&&((Spec<=0||!Units[Spec].Alive())||Press(EKeys::SpaceBar))){
            for(int j=1;j<=Units.Num();j++){
                int Id=(Spec+j)%Units.Num();
                if(Units[Id].Alive()){Spec=Id;break;}
            }
        }
    }
    UpdateCamera(Dt);
    Visuals(Dt);
}

void FMatch::Flow(double Dt)
{
    auto& U=Me();
    // Hold on the open ramp until the player has control of the window.
    bool Ready=FirstInput||Test.Len()>0||Press(EKeys::SpaceBar)||Press(EKeys::M)||Down(EKeys::LeftMouseButton)||FMath::Abs(DX)+FMath::Abs(DY)>.09;
    Intro+=Dt;FirstInput=Ready;
    if(Ready||Intro>8.)Clock+=Dt;
    Flight=Clock;
    if(Clock<61.){
        AirPos=Takeoff+FVector(-1080.*Flight,213.*Flight,43.*FMath::Sin(Flight*.81));
        Plane->SetWorldLocation(AirPos);
        AirPos+=Zed(2.*FMath::Sin(Clock*5.1));
    }else Airlift(Dt);
    for(auto& Bot:Units){
        if(Bot.Phase==Cabin)Bot.P=AirPos;
        if(!Bot.Alive())continue;
        Bot.Cool-=Dt; Bot.SinceShot+=Dt; Bot.SinceHit+=Dt;
        if(Bot.Load>0){
            Bot.Load=FMath::Max(0.,Bot.Load-Dt);
            if(Bot.Load<=0){
                int Slot=Bot.Slot;
                int Count=FMath::Min(Gear[Slot].Clip-Bot.Clips[Slot],Bot.Ammo[Slot]);
                Bot.Clips[Slot]+=Count;Bot.Ammo[Slot]-=Count;
            }
        }
        if(Bot.Heal>0){
            Bot.Heal=FMath::Max(0.,Bot.Heal-Dt);
            if(Bot.Heal<=0){
                Bot.Kits--;Bot.Hp=FMath::Min(100.,Bot.Hp+68);
                if(&Bot==&U){Add(TEXT("HEALED   +68"));Sound.Play(SNotice);}
            }
        }
    }
    if(U.Alive()) Player(Dt);
    for(int i=1;i<Units.Num();i++)Think(i,Dt);
    if(Stage+1<Zones.Num()){
        const FZone& A=Zones[Stage]; const FZone& B=Zones[Stage+1];
        double Length=B.Until-A.Until;
        double T=Cut((Clock-A.Until-Length*.34)/(Length*.66));
        Zone=FMath::Lerp(A.P,B.P,T);Radius=FMath::Lerp(A.Size,B.Size,T);
        if(Clock>B.Until){
            ++Stage;Sound.Play(SNotice,FVector(0),.65,.83);
            if(Stage+1<Zones.Num())Add(Stage>=4?TEXT("FINAL SURGE"):TEXT("NEW SAFE ZONE"),true);
        }
    }
    for(int i=0;i<Units.Num()&&Alive>1;i++){
        auto& Bot=Units[i];
        if(!Bot.Alive()||Bot.Phase==Cabin)continue;
        if(Range(Bot.P,Zone)>Radius){
            Wound(i,Dt*(Stage>=6?32.:3.+Stage*1.9),-1);
        }
    }
    Effects(Dt);
    for(int i=Notices.Num()-1;i>=0;i--)if((Notices[i].Time-=Dt)<0)Notices.RemoveAt(i);
    for(int i=Reports.Num()-1;i>=0;i--)if((Reports[i].Time-=Dt)<0)Reports.RemoveAt(i);
    if(Alive<=1){
        Ended=true;RoundEnd=Clock;
        for(int j=0;j<Units.Num();j++)if(Units[j].Alive())Winner=j;
        if(U.Alive()){Place=1;Sound.Play(SWin);}
        Map=false; Toggle(false);
        UE_LOG(LogTemp,Display,TEXT("BW final: seed %d survivor %d alive %d t %.2f player rank %d kills %d"),Seed,Winner,Alive,Clock,Place,U.Kills);
    }
}
void FMatch::Player(double Dt)
{
    auto& U=Me();
    U.Yaw=FMath::UnwindDegrees(U.Yaw+DX);
    U.Pitch=FMath::Clamp(U.Pitch+DY,-86.,85.);
    bool Jump=!Map&&Press(EKeys::SpaceBar);
    bool Fast=!Map&&Down(EKeys::LeftShift);
    bool ShootHeld=!Map&&!SuppressFire&&Down(EKeys::LeftMouseButton);
    if(!Map&&U.Phase==Foot&&Press(EKeys::V))ToggleZoom=!ToggleZoom;
    if(Press(EKeys::RightMouseButton))ToggleZoom=false;
    bool ZoomHeld=!Map&&(ToggleZoom||Down(EKeys::RightMouseButton)||Down(EKeys::LeftAlt));
    if(U.Phase==Cabin){
        U.Yaw=FMath::Clamp(U.Yaw,-73.,73.);U.Pitch=FMath::Clamp(U.Pitch,-57.,21.);
        if(Jump||Clock>U.Drop)Drop(0);
        return;
    }
    if(U.Phase==Foot)U.Timer+=Dt;
    double Ahead=Map?0.:Axis(EKeys::W,EKeys::S),Side=Map?0.:Axis(EKeys::D,EKeys::A);
    FVector Wish=(Head(U.Yaw)*Ahead+Head(U.Yaw+90)*Side).GetClampedToMaxSize(1.);
    Nearby=Mount=-1;
    if(!Map&&Press(EKeys::MiddleMouseButton)){
        auto H=Trace(Camera,Look.Vector(),88000,-1,false);Marker=H.P;Mark=true;Sound.Play(SPing);
    }
    if(U.Phase!=Foot){
        if(Wish.IsNearlyZero()){
            Wish=Mark?(Marker-U.P).GetSafeNormal2D()*Cut(Range(U.P,Marker)/1240.):Head(U.Yaw)*(U.Phase==Fall?.58:.43);
        }
        Roll=FMath::FInterpTo(Roll,Side*7.5,Dt,4.);
        Move(0,Dt,Wish,Fast,Jump);return;
    }
    Roll=FMath::FInterpTo(Roll,0.,Dt,8.);
    if(U.Ride<0){
        double BestItem=292.,BestRig=452.;
        for(int j=0;j<Items.Num();j++){
            auto& Box=Items[j]; if(!Box.Mesh)continue;
            double L=Range(Box.P,U.P);
            double Rate=L*(1.-.45*Cut((Box.P-U.P).GetSafeNormal2D()|Head(U.Yaw)));
            if(L<292.&&Rate<BestItem&&FMath::Abs(Box.P.Z-U.P.Z)<156&&Sight(U.Eye(),Box.P+Zed(26.))){BestItem=Rate;Nearby=j;}
        }
        for(int j=0;j<Rigs.Num();j++){
            auto& V=Rigs[j]; if(!V.Alive()||V.Driver>=0)continue;
            double L=Range(V.P,U.P);
            if(L<BestRig&&FMath::Abs(V.P.Z-U.P.Z)<283&&Sight(U.Eye(),V.P+Zed(164))){BestRig=L;Mount=j;}
        }
        if(Mount>=0&&Nearby>=0){
            if(BestItem<BestRig*.67)Mount=-1;else Nearby=-1;
        }
    }
    if(!Map&&!Climb&&Press(EKeys::E)){
        if(U.Ride>=0){Leave(0);return;}
        if(Mount>=0){Board(0,Mount);return;}
        if(Nearby>=0){Interact(0,Nearby);Nearby=-1;}
    }
    if(U.Ride>=0){
        auto& V=Rigs[U.Ride];
        double Vertical=Map?0.:Axis(EKeys::SpaceBar,EKeys::LeftControl)-(Down(EKeys::C)?1:0);
        Motor(0,Dt,Ahead,Side,FMath::Clamp(Vertical,-1.,1.));
        U.Yaw=V.Yaw+FMath::Clamp(FMath::UnwindDegrees(U.Yaw-V.Yaw),-108.,108.);
        U.Pitch=FMath::Clamp(U.Pitch,-82.,59.);
        Ads=FMath::FInterpTo(Ads,ZoomHeld?1.:0.,Dt,16.);
        if(ShootHeld)Shoot(0,Look.Vector());
        return;
    }
    if(!Map){
        FKey Slots[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};
        for(int i=0;i<4;i++)if(Press(Slots[i]))Equip(i);
        int Inc=Press(EKeys::MouseScrollUp)?1:Press(EKeys::MouseScrollDown)?-1:0;
        if(Inc)for(int j=1;j<4;j++){int Index=(U.Slot+j*Inc+4)%4;if(U.Armed[Index]){Equip(Index);break;}}
        if(Press(EKeys::R))Reload(0);
        if((Press(EKeys::H)||Press(EKeys::Q))&&U.Hp<100&&U.Kits>0&&U.Heal<=0){U.Load=0;U.Heal=2.25;Sound.Play(SMove);}
        if(Press(EKeys::G)&&U.Cool<=0&&U.Bombs>0){
            U.Bombs--; U.Load=0;Launch(0,Look.Vector(),0);
        }
    }
    U.Ducked=Down(EKeys::LeftControl)||Down(EKeys::C)||Blocked(U.P,31,174);
    bool Run=Fast&&Ahead>0&&!ShootHeld&&!ZoomHeld&&!U.Ducked&&U.Heal<=0;
    Sprint=FMath::FInterpTo(Sprint,Run?1.:0.,Dt,10.);
    Ads=FMath::FInterpTo(Ads,ZoomHeld&&U.Load<=0&&U.Heal<=0?1.:0.,Dt,18.);
    Move(0,Dt,Wish,Run,Jump);
    if(ShootHeld&&U.Alive())Shoot(0,FRotator(U.Pitch+Kick,U.Yaw,0).Vector());
    if(!U.Clips[U.Slot]&&U.SinceShot>.23)Reload(0);
}

void FMatch::UpdateCamera(double Dt)
{
    auto& U=Me();
    Kick*=FMath::Exp(-11.4*Dt);Shake*=FMath::Exp(-7.3*Dt);
    Hit=FMath::Max(0.,Hit-Dt);Hurt=FMath::Max(0.,Hurt-Dt*1.34);Kill=FMath::Max(0.,Kill-Dt);
    Speed=U.V.Size2D();
    double Run=Cut(Speed/840.);
    FViewPose P;
    P.Slot=U.Slot;P.Ads=Ads;P.SinceShot=U.SinceShot;P.DeltaYaw=DX;P.DeltaPitch=DY;
    P.Reload=U.Load>0?1.-U.Load/Gear[U.Slot].Reload:0.; P.Movement=Run; P.Sprint=Sprint;P.Strafe=Axis(EKeys::D,EKeys::A);P.Vertical=U.V.Z;
    double Target=93.;
    Look=FRotator(U.Pitch+Kick+Shake*R(-1,1),U.Yaw+Shake*R(-.68,.68),Roll+Shake*R(-1,1));
    Camera=U.P;
    if(!U.Alive()){
        P.Pose=EViewPose::Hidden;
        if(Spec>0){
            auto& Bot=Units[Spec];
            FVector Center=Bot.P+Zed(143);
            auto Fwd=FRotator(-15,Bot.Yaw,0).Vector();
            auto H=Trace(Center,-Fwd,503,-1,false);
            Camera=Center-Fwd*FMath::Max(0.,H.Dist-23);
            Look=FRotator(-12,Bot.Yaw,0);
        }else {Camera+=Zed(200+150*DeathTime);Look.Pitch=-58;}
    }else if(U.Phase==Cabin){
        P.Pose=EViewPose::Cabin;
        Look.Roll=FMath::Sin(Real*.71)*.39;Look.Pitch+=.23*FMath::Sin(Real*1.3);
        Camera.Y+=1.34*FMath::Sin(Real*.77);
    }else if(U.Phase!=Foot){
        bool Chute=U.Phase==Glide; P.Pose=Chute?EViewPose::Chute:EViewPose::Dive;
        Target=Chute?96.:111.;Camera+=Zed(145);
        Look.Roll+=FMath::Sin(Real*2.7)*(Chute?1.64:.73);
        Altitude=FMath::Max(0.,(U.P.Z-Base(U.P))/100.);
    }else if(U.Ride>=0){
        auto& V=Rigs[U.Ride];P.Pose=EViewPose::Vehicle;
        FVector Eye=CastArt::Eye(V.Type);
        if(Ads>.54)Eye=V.Type==2?FVector(390,0,100):FVector(62,0,281);
        Camera=V.P+V.Rotation.RotateVector(Eye);
        Look.Roll=V.Rotation.Roll*.72*(1.-Ads);
        Look.Pitch+=V.Rotation.Pitch*(1.-Ads)*.7;
        Target=99.-47.*Ads;
    }else{
        P.Pose=EViewPose::Ground;
        Stance=FMath::FInterpTo(Stance,U.Ducked?1.:0.,Dt,17.);
        Lift=FMath::FInterpTo(Lift,0.,Dt,10.);
        Bob+=Dt*FMath::Max(4.5,Speed*.018);
        double Sway=Run*(1.-Ads*.95);
        Camera+=Zed(166-59*Stance+Lift+Sway*FMath::Sin(Bob*2.)*2.5);
        Look.Roll+=1.06*Sway*FMath::Sin(Bob);
        Target=FMath::Lerp(93.+Sprint*6.,Gear[U.Slot].Zoom,Ads);
    }
    Fov=FMath::FInterpTo(Fov,Target,Dt,29.);
    Owner->Lens->SetFieldOfView(Fov);
    Owner->Lens->SetWorldLocationAndRotation(Camera,Look);
    View.Tick(Dt,P);
}
