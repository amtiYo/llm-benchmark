#include "Raid.h"
#include "GameFramework/PlayerInput.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"

using namespace BW;

void FActions::Consume()
{
    Jump=Use=Switch=Reload=Toss=Smoke=Charge=Trigger=Cut=Apply=Heal=Inspect=Bash=Auto=Camera=Radio=Fit=Lamp=NV=false;
    Slot=-1; Turn=Tilt=0;
}
FActions FRaid::ReadActions()
{
    FActions C;
    auto Press=[&](const FKey& Key){return PC->WasInputKeyJustPressed(Key);};
    auto Key=[&](const FKey& K){return PC->IsInputKeyDown(K);};
    auto Edge=[&](const FKey& K){return Press(K)||Key(K);};
    C.Along=float(Key(EKeys::W)||Key(EKeys::Up))-float(Key(EKeys::S)||Key(EKeys::Down));
    C.Across=float(Key(EKeys::D)||Key(EKeys::Right))-float(Key(EKeys::A)||Key(EKeys::Left));
    C.Lean=float(Key(EKeys::X))-float(Key(EKeys::Z));
    C.Jump=Press(EKeys::SpaceBar);
    C.Cut=Press(EKeys::C);
    C.Raise=float(Key(EKeys::SpaceBar))-float(Key(EKeys::LeftControl)||Key(EKeys::C));
    C.Use=Press(EKeys::E);
    C.Trigger=Press(EKeys::LeftMouseButton);
    C.Fire=Edge(EKeys::LeftMouseButton);
    C.Alt=Edge(EKeys::RightMouseButton)||Edge(EKeys::LeftAlt);
    C.Brake=Key(EKeys::SpaceBar);
    C.Bash=Press(EKeys::F);
    C.Reload=Press(EKeys::R);
    C.Inspect=Press(EKeys::I);
    C.Heal=Press(EKeys::H);
    C.Apply=Press(EKeys::T);
    C.Toss=Press(EKeys::G);
    C.HoldFrag=Key(EKeys::G);
    C.Smoke=Press(EKeys::Five);
    C.HoldSmoke=Key(EKeys::Five);
    C.Charge=Press(EKeys::Six);
    C.Auto=Press(EKeys::B);
    C.Camera=Press(EKeys::V);
    C.Fit=Press(EKeys::J);
    C.Lamp=Press(EKeys::L);
    C.Radio=Press(EKeys::Q);
    C.Pan=Key(EKeys::Q);
    C.Glasses=Key(EKeys::Four);
    C.NV=Press(EKeys::N);
    C.Switch=Press(EKeys::MouseScrollUp)||Press(EKeys::MouseScrollDown)||Press(EKeys::Three);
    C.Slot=Press(EKeys::One)?0:(Press(EKeys::Two)?1:-1);
    const bool Available=Player().Ready();
    if(Available && C.Cut)
    {
        Lens.ToggledDuck=Lens.ToggledProne || !Lens.ToggledDuck;
        Lens.DuckStart=Lens.ToggledProne?-10.f:Time;
        Lens.ToggledProne=false;
    }
    if(Available && Press(EKeys::Y))
    {
        Lens.ToggledProne=!Lens.ToggledProne;
        Lens.ToggledDuck=false;
        Lens.DuckStart=-10;
    }
    if(Available && Key(EKeys::C) && Lens.DuckStart>=0 && Time-Lens.DuckStart>.298f)
    {
        Lens.ToggledProne=true;
        Lens.ToggledDuck=false;
        Lens.DuckStart=-10;
    }
    if(Press(EKeys::LeftControl)) Lens.ToggledProne=false;
    C.Steady=Key(EKeys::LeftShift) && (C.Alt || Lens.ToggledAim) && Player().Ready() && Player().Bag.Hand().Telescopic();
    if(C.Jump || (Press(EKeys::LeftShift) && !C.Steady) || !Available)
    {
        Lens.ToggledDuck=Lens.ToggledProne=false;
        Lens.DuckStart=-10;
    }
    C.Prone=Lens.ToggledProne;
    C.Crouch=Lens.ToggledDuck || Key(EKeys::LeftControl);
    if(Options.ToggleADS && (Press(EKeys::RightMouseButton)||Press(EKeys::LeftAlt))) Lens.ToggledAim=!Lens.ToggledAim;
    if((Press(EKeys::LeftShift) && !C.Steady) || C.Toss || C.Smoke || C.Charge || C.Reload) Lens.ToggledAim=false;
    C.Aim=Options.ToggleADS?Lens.ToggledAim:C.Alt;
    if(Player().Handling.Action==EManipulation::Throw || Player().Handling.Action==EManipulation::Pack) Lens.ToggledAim=C.Aim=false;
    if(C.Along<=0 || C.Prone || C.Crouch || C.Aim || C.Fire) Lens.ToggledSprint=false;
    if(Press(EKeys::W))
    {
        if(Time-LastW<.27f && LastW>0) Lens.ToggledSprint=true;
        LastW=Time;
    }
    if(!C.Steady && Options.SprintToggle && Press(EKeys::LeftShift)) Lens.ToggledSprint=!Lens.ToggledSprint;
    C.Sprint=!C.Steady && (Lens.ToggledSprint || (!Options.SprintToggle && Key(EKeys::LeftShift)));
    if(PC->PlayerInput)
    {
        const float Zoom=FMath::Tan(FMath::DegreesToRadians(View->FieldOfView*.5f))/FMath::Tan(FMath::DegreesToRadians(Options.FieldOfView*.5f));
        float Scale=Options.Sensitivity*FMath::Clamp(Zoom,.105f,1.f);
        C.Turn=FMath::Clamp(PC->PlayerInput->GetRawKeyValue(EKeys::MouseX)*Scale,-164.f,164.f);
        C.Tilt=FMath::Clamp(PC->PlayerInput->GetRawKeyValue(EKeys::MouseY)*Scale*(Options.Invert?-1.f:1.f),-129.f,129.f);
    }
    return C;
}

void FRaid::Preload()
{
    PreloadAir();
    Model(TEXT("VaporHull"));
    Surface(TEXT("Wisp"),TEXT("0"));
    for(BWSupport::EAction Action:{BWSupport::EAction::Smoke,BWSupport::EAction::Plant,
        BWSupport::EAction::Toss,BWSupport::EAction::Remote})
    {
        FGearState Gear;
        Gear.Phase=.42f;
        Gear.Blend=1;
        const auto Support=BWSupport::Pose(Action,Gear);
        for(const TCHAR* Mesh:Support.Mesh) if(Mesh) Model(Mesh);
        if(const TCHAR* WorldKit=BWSupport::World(Action)) Model(WorldKit);
    }
    Model(TEXT("MotDroneLow"));
    for(int32 I=0;I<BWGun::HandheldCount;++I)
    {
        const FString Key=FString(TEXT("Arm"))+ArmSpec(I).Key;
        for(const TCHAR* T:{TEXT(""),TEXT("L"),TEXT("R"),TEXT("Mag"),TEXT("Bolt"),TEXT("Low")}) Model(Key+T);
    }
    for(int32 J=0;J<ManParts;++J) Model(ManMesh(J,true));
    for(const TCHAR* Part:{TEXT("ArmClimbL"),TEXT("ArmClimbR"),TEXT("ArmClimbUpperL"),TEXT("ArmClimbUpperR"),
        TEXT("ArmClimbRailL"),TEXT("ArmClimbRailR"),TEXT("ArmClimbChest")}) Model(Part);
    for(int K=0;K<ManFarCount;++K) Model(ManFarMesh(K));
    for(const TCHAR* K:{TEXT("ManChute"),TEXT("ManChuteLow"),TEXT("MotPlaneLow")}) Model(K);
    for(int K=0;K<=int(EGearPose::Glasses);++K)
        for(int J=0;J<5;++J) if(const TCHAR* Key=GearModel(EGearPose(K),J)) Model(Key);
    for(int K=0;K<BWGun::HandheldCount;++K)
    {
        const int Flags=BWFit::Compatible(K);
        if(!Flags) continue;
        auto Scheme=BWFit::Pose(K,Flags,0,true);
        for(auto* Mesh:Scheme.Mesh) if(Mesh) Model(Mesh);
        Model(BWFit::LowCan(K));
        for(int Kit:{1,2,4})
        {
            auto* Gloved=BWFit::Pose(K,Flags,0,false,Kit,.51f).Hand;
            if(Gloved) Model(Gloved);
        }
    }
    for(auto Mount:{BWNight::Helmet(0),BWNight::Helmet(0,true),BWNight::Pose(.5f)})
        for(auto* Face:Mount.Mesh) if(Face) Model(Face);
    PreloadSupplies();
    PreloadFleet();
}

void FRaid::InitRound()
{
    static const TCHAR* Calls[]={
        TEXT("Mako"),TEXT("Holt"),TEXT("Sirocco"),TEXT("Kestrel"),TEXT("Delos"),TEXT("Crux"),TEXT("Hawser"),TEXT("Cairn"),
        TEXT("Rye"),TEXT("Latch"),TEXT("Sailor"),TEXT("Trident"),TEXT("Strix"),TEXT("Wolfe"),TEXT("Tabard"),TEXT("Osprey"),
        TEXT("Mistral"),TEXT("Bravo"),TEXT("Warden"),TEXT("Nomad"),TEXT("Anvil"),TEXT("Kite"),TEXT("Tern"),TEXT("Torque"),
        TEXT("Carver"),TEXT("Alder"),TEXT("Static"),TEXT("Tracer"),TEXT("Blackfin"),TEXT("Salvo"),TEXT("Marlin"),TEXT("Crow"),
        TEXT("Vesper"),TEXT("Trench"),TEXT("Bishop"),TEXT("Beryl"),TEXT("Haze"),TEXT("Reed"),TEXT("Anchor"),TEXT("Sundown"),
        TEXT("Vector"),TEXT("Frost"),TEXT("Sandpiper"),TEXT("Vega"),TEXT("Lynx"),TEXT("Drift"),TEXT("Breach"),TEXT("Talon"),
        TEXT("Magpie"),TEXT("Irons"),TEXT("Rook"),TEXT("Beacon"),TEXT("Mallet"),TEXT("Moss"),TEXT("Gale"),TEXT("Cutter")
    };
    Living=48;
    if(Testing) FParse::Value(FCommandLine::Get(),TEXT("BWPlayers="),Living);
    Living=FMath::Clamp(Living,2,56);
    int32 Start=Dice.RandRange(0,55);
    Troops.SetNum(Living);
    for(int32 K=0;K<Living;++K)
    {
        FTrooper& S=Troops[K];
        S.Id=K;
        if(Sky.Night())
        {
            S.Bag.Tern=true;
            S.Vision=(K%4)!=0;
            S.Visor=S.Vision?1.f:0.f;
        }
        S.Tag=K==0?TEXT("Ranger"):Calls[(Start+K*17)%56];
        S.Skin=Dice.RandRange(0,2);
        if(!S.Id) S.Skin=1;
        S.Brain.Nerve=Dice.FRandRange(.04f,1.f);
        S.Brain.Skill=Dice.FRandRange(.25f,.94f);
        S.Brain.Side=Dice.FRand()<.5f?-1.f:1.f;
    }
    StaticRange=Testing && ((Test==TEXT("Combat") || Test==TEXT("Volley") || Test==TEXT("Breach") || Test==TEXT("Armory") || Test==TEXT("Roost") || Test==TEXT("Signals") || Test==TEXT("Kits") || Test==TEXT("Tern") || Test==TEXT("Support") || Test==TEXT("Stance") || Test==TEXT("Pins") || Test==TEXT("Monsoon")) || Test==TEXT("Panels") || Test==TEXT("Route"));
    League=Testing && (Test==TEXT("League") || Test==TEXT("Convoy") || Test==TEXT("Sortie"));
    double StartTime=FPlatformTime::Seconds();
    Trails.Bake(*this);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Footpaths ready in %.1f ms"),(FPlatformTime::Seconds()-StartTime)*1000);
    IssueLoot();
    MakeFleet();
    if(Test==TEXT("Route")) CheckRoutes();
    Takeoff();
    Phase(true);
    Air.Weather.Initialize(Seed^0x7d2469);
    if(Test==TEXT("Broadside")) FireTest(true);
    if(Test==TEXT("Traffic")) { StaticRange=true;SetupRange(); }
    if(Test==TEXT("Recon")) AirTest(true);
    if(Test==TEXT("Freight")) CargoTest(true);
    if(Test==TEXT("Boots"))
    {
        StaticRange=true;
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=Island.Sites[9].At(-1700+Op.Id*2200,Op.Id*510);
            Op.Facing=FRotator(-20,Sky.Sun.Rotation().Yaw+180,0);
            Op.Bag.Slots[0].Issue(0);
            Op.Bag.Current=0;
        }
    }
    if(Test==TEXT("Ponte")) {StaticRange=true;PonteTest(true);}
    if(Test==TEXT("Quad")) {StaticRange=true;QuadTest(true);}
    if(Test==TEXT("Lift")) {StaticRange=true;ResortTest(true);}
    if(Test==TEXT("Jet")) {StaticRange=true;JetTest(true);}
    if(Test==TEXT("Passage")) {StaticRange=true;PassageTest(true);}
    if(Test==TEXT("Wing")) {StaticRange=true;WingTest(true);}
    if(Test==TEXT("Armour")) {StaticRange=true;ArmourTest(true);}
    if(Test==TEXT("Motors")) {StaticRange=true;MotorTest(true);}
    if(Test==TEXT("Ascent"))
    {
        StaticRange=true;
        SetupRange();
        for(const auto& L:Field.Ladders) if(L.Site==9)
        {
            auto& S=Player();
            S.Feet=L.Start-76*L.Face;
            S.Facing=L.Face.Rotation();
            S.Bag.Slots[1].Issue(0);
        }
    }
    if(Testing && ((Test==TEXT("Combat") || Test==TEXT("Volley") || Test==TEXT("Breach") || Test==TEXT("Armory") || Test==TEXT("Roost") || Test==TEXT("Signals") || Test==TEXT("Kits") || Test==TEXT("Tern") || Test==TEXT("Support") || Test==TEXT("Stance") || Test==TEXT("Pins") || Test==TEXT("Monsoon")) || Test==TEXT("Panels"))) SetupRange();
}

void FRaid::Play(float Delta)
{
    Age+=FMath::Min(Delta,.1f);
    Frame=FMath::Min(Delta,.084f);
    if(Testing && (Test==TEXT("Flight") || Test==TEXT("Recon") || Test==TEXT("Freight"))) Frame=1.f/30.f;
    if(Testing && (Test==TEXT("Broadside") || Test==TEXT("Traffic"))) Frame=1.f/60.f;
    if(Testing && Test==TEXT("Embark")) Frame=1.f/60.f;
    Cues.Reset();
    if(Restart)
    {
        if(Age>Respawn) RestartMatch();
        return;
    }
    if(Test==TEXT("Sortie")) {CheckSorties();return;}
    if(Test==TEXT("Convoy"))
    {
        CheckDrivers();
        return;
    }
    if(League)
    {
        constexpr float Step=1.f/60.f;
        Frame=Step;
        for(int I=0;I<90 && Champion<0 && Time<928;++I)
        {
            if(Player().Drop!=EDescent::Ground) TestInput(Step);
            Simulate(Step);
            if(Time>=RunClock)
            {
                LeagueReport();
                RunClock+=30;
            }
        }
        if(Watching==0 && Player().Dead && Champion<0) Spectate(Player().Slayer);
        if(Outcome==EEnding::Observe && Subject().Dead && Champion<0) Spectate();
        if(Champion>=0 || Time>=928) LeagueReport(true);
        if(Troops.Num() && Champion<0) FirstPerson();
        DisplayTransport();
        DisplayUnits();
        DisplaySupplies();
        return;
    }
    if(Menus(Delta)) return;
    if(Paused) return;
    if(Testing && (Test==TEXT("Ascent") || (Test==TEXT("Combat") || Test==TEXT("Volley") || Test==TEXT("Breach") || Test==TEXT("Armory") || Test==TEXT("Roost") || Test==TEXT("Signals") || Test==TEXT("Kits") || Test==TEXT("Tern") || Test==TEXT("Support") || Test==TEXT("Stance") || Test==TEXT("Pins") || Test==TEXT("Monsoon")) || Test==TEXT("Boots") || Test==TEXT("Armour") || Test==TEXT("Motors"))) Frame=1.f/60.f;
    if(Testing && Test==TEXT("Panels")) Frame=1.f/22.f;
    if(Testing && (Test==TEXT("Ponte") || Test==TEXT("Quad") || Test==TEXT("Lift") || Test==TEXT("Jet") || Test==TEXT("Passage") || Test==TEXT("Wing") || Test==TEXT("Monsoon") || Test==TEXT("Kits") || Test==TEXT("Tern") || Test==TEXT("Support") || Test==TEXT("Stance"))) Frame=1.f/30.f;
    ShootCamera(Frame);
    Player().Input=Panel==EPanel::Play && !Player().Dead && Champion<0?ReadActions():FActions();
    if(UI.IgnoreClick)
    {
        if(!Player().Input.Fire) UI.IgnoreClick=false;
        Player().Input.Fire=Player().Input.Trigger=false;
    }
    if(Testing) TestInput(Frame);
    NightInput(Frame);
    const bool Zoom=Player().Ready() && Player().Bag.Glasses && Player().Input.Glasses && Player().Handling.Free();
    if(Player().Ready() && !Player().Bag.Glasses && Player().Input.Glasses && Stock.Flash<=0)
    {
        Stock.Picked=TEXT("BINOCULARS REQUIRED");
        Stock.Flash=1.1f;
    }
    const float PreviousGlass=Lens.Glass;
    Lens.Glass=Player().Ready()?FMath::Clamp(Lens.Glass+(Zoom?Frame:-Frame)/.28f,0.f,1.f):0.f;
    if((PreviousGlass==0 && Zoom) || (PreviousGlass>=.83f && Lens.Glass<.83f))
        Cue(EBeat::Focus,Player().Eye(),Up(1),0,Zoom?4:5);
    if(PreviousGlass>0 && Lens.Glass<=0) Player().Handling.Raise=.91f;
    if(Zoom || Lens.Glass>0)
    {
        auto& In=Player().Input;
        if(Zoom && In.Trigger && Lens.Glass>.71f)
        {
            FContact Aim=Trace(Eye,Eye+Look.Vector()*238000,0,0);
            if(Aim.Blocked) Mark(Aim.Pos);
        }
        In.Aim=In.Fire=In.Trigger=In.Reload=In.Sprint=In.Switch=In.Use=In.Inspect=In.Auto=false;
        In.Lamp=In.Fit=In.Camera=In.Bash=In.Radio=In.Heal=In.Apply=In.Toss=In.Smoke=In.Charge=false;
        In.Slot=-1;
        Lens.ToggledAim=false;
        Player().Handling.Buffered=0;
    }
    Steady(Frame);
    ViewAngles(Frame);
    const int32 Steps=FMath::Clamp(FMath::CeilToInt(Frame*72.f),1,8);
    for(int32 K=0;K<Steps;++K)
    {
        Simulate(Frame/Steps);
        Player().Input.Consume();
    }
    if(Outcome==EEnding::Observe && Subject().Dead && Champion<0) Spectate();
    if(Outcome==EEnding::Out || Outcome==EEnding::Win || Champion>=0) ResultsCamera();
    else FirstPerson();
    if(Testing) TestCamera();
    DisplayTransport();
    DisplayFleet();
    ClimbingHands();
    DisplayUnits();
    LightsOnWeapons();
    DisplaySupplies();
}
void FRaid::Simulate(float Dt)
{
    Time+=Dt;
    if(Champion>=0) return;
    Fly(Dt);
    Trails.Budget=2;
    Field.Viaduct.Step(*this,Dt);
    for(FTrooper& Op:Troops)
    {
        if(Op.Dead) continue;
        if(Op.Drop==EDescent::Cabin) continue;
        if(Op.Flying()) Drop(Op,Dt);
        else if(Op.Vehicle<0)
        {
            if((Op.Id>0 || League) && !StaticRange) Tactics(Op,Dt);
            else if(Op.Id>0 && Test!=TEXT("Stance") && Test!=TEXT("Lift")) Op.Input=FActions();
            Foot(Op,Dt);
            if(Op.Input.Use) Use(Op);
            Trigger(Op,Dt);
            if(Op.Downed && Time>Op.UntilRevive)
            {
                Op.Downed=false; Op.HP=54; Op.SpawnShield=.58f;
            }
        }
    }
    FleetStep(Dt);
    AirWatch(Dt);
    if(!StaticRange || Test==TEXT("Freight")) CargoFlights(Dt);
    StepUtilities(Dt);
    CombatStep(Dt);
    Strike(Dt);
    TrackStores(Dt);
}

void FRaid::ViewAngles(float Dt)
{
    FTrooper& S=Player();
    const auto& C=S.Input;
    if(S.Dead) return;
    float Fraction=1.f/FMath::Max(.007f,Dt);
    Lens.Turn=Approach(Lens.Turn,FMath::Clamp(C.Turn*Fraction/125.f,-1.f,1.f),15,Dt);
    Lens.Tilt=Approach(Lens.Tilt,FMath::Clamp(C.Tilt*Fraction/125.f,-1.f,1.f),15,Dt);
    S.Facing.Yaw=FRotator::NormalizeAxis(S.Facing.Yaw+C.Turn);
    S.Facing.Pitch=FMath::Clamp(S.Facing.Pitch+C.Tilt,-86.,86.);
    S.Facing.Roll=0;
}

void FRaid::TestInput(float Dt)
{
    if(Test==TEXT("Broadside")) {FireTest(false);return;}
    if(Test==TEXT("Traffic")) {TrafficTest();return;}
    if(Test==TEXT("Recon")) {AirTest(false);return;}
    if(Test==TEXT("Freight")) {CargoTest(false);return;}
    if((Test==TEXT("Combat") || Test==TEXT("Volley") || Test==TEXT("Breach") || Test==TEXT("Armory") || Test==TEXT("Roost") || Test==TEXT("Signals") || Test==TEXT("Kits") || Test==TEXT("Tern") || Test==TEXT("Support") || Test==TEXT("Stance") || Test==TEXT("Pins") || Test==TEXT("Monsoon"))) RangeInput(Dt);
    if(Test==TEXT("Ascent"))
    {
        auto& Op=Player();
        auto& C=Op.Input;
        C=FActions();
        C.Use=TestFrame==81 || TestFrame==625;
        if(TestFrame>451 && TestFrame<531) C.Turn=180.f/79;
        if(TestFrame>533 && TestFrame<615) C.Turn=-180.f/81;
        if(TestFrame>579 && TestFrame<618) C.Tilt=-1.05f;
    }
    if(Test==TEXT("Ponte")) PonteTest(false);
    if(Test==TEXT("Quad")) QuadTest(false);
    if(Test==TEXT("Lift")) ResortTest(false);
    if(Test==TEXT("Jet")) JetTest(false);
    if(Test==TEXT("Passage")) PassageTest(false);
    if(Test==TEXT("Wing")) WingTest(false);
    if(Test==TEXT("Armour")) ArmourTest(false);
    if(Test==TEXT("Boots"))
    {
        auto& S=Player();
        auto& C=S.Input;
        const int K=FMath::Clamp((TestFrame-ShotFrame+27)/37,0,14);
        C=FActions();
        C.Along=(K>=3 && K<=5);
        C.Crouch=K==6 || K==7;
        C.Aim=K==8;
        C.Lean=K==7?1:0;
        S.Facing.Pitch=K==0?-23:(K==1?-52:K==8?0:-85);
        if(K==9 && S.Drop==EDescent::Ground)
        {
            S.Drop=EDescent::Free;
            S.Feet.Z+=24930;
            S.Motion=Up(-1654);
            S.Grounded=false;
            S.AirTime=1.5;
            S.LandingZone=Island.Sites[9].Center;
        }
        if(K==10 && S.Drop==EDescent::Free) C.Jump=true;
        if(K==11) S.Facing.Pitch=74;
        if(K==13) S.Facing.Pitch=-49;
        if(K==14) S.Facing.Pitch=-13;
    }
    if(Test==TEXT("Motors")) MotorTest(false,Dt);
    if(Test==TEXT("Panels"))
    {
        int32 Index=FMath::Max(0,(TestFrame-ShotFrame+27)/90);
        auto& Op=Player();
        if(Index==5 || Index==6)
        {
            Op.Input.Aim=true;
            Op.Facing=(Troops[1].Eye()-Op.Eye()).Rotation();
            Op.Bag.Slots[1].Issue(Index==5?1:4);
        }
    }
    if(Test==TEXT("Flight") || Test==TEXT("Embark") || League)
    {
        auto& Op=Player();
        auto& C=Op.Input;
        C=FActions();
        if(Time>3.1 && Time<5.4) C.Along=1;
        if(Time>=10.3 && Op.Drop==EDescent::Cabin) C.Jump=true;
        if(Op.Flying())
        {
            C.Along=1;
            const auto& Pick=Island.Sites[4];
            FVector D=Pick.Center-Op.Feet;
            FRotator Desired=D.Rotation();
            Op.Facing.Yaw=Turn(Op.Facing.Yaw,Desired.Yaw,103.f*Dt);
            Op.Facing.Pitch=Approach(Op.Facing.Pitch,Desired.Pitch,3,Dt);
            if(Op.AirTime>6 && Op.Drop==EDescent::Free) C.Jump=true;
        }
    }
}
void FRaid::TestCamera()
{
    if(Test==TEXT("Support") && TestFrame>=451 && TestFrame<537 && Combat.Curtains.Num())
    {
        const auto& T=Island.Sites[6];
        auto Focus=Combat.Curtains[0].Center;
        auto P=TestFrame<492?Focus+T.X*2911+T.Y*284+Up(219):
            Focus-T.X*1282-T.Y*357+Up(1379);
        SetCamera(P,(Focus-P).Rotation(),78);
        ShowHands(-1);
        return;
    }
    if(Test==TEXT("Jet") && TestFrame>=416 && TestFrame<441 && Fleet.Valid(Player().Vehicle))
    {
        const auto& V=Fleet[Player().Vehicle];
        FVector P=V.Pos-V.Axis()*3306+Right(V.Axis())*2640+Up(4660);
        SetCamera(P,(V.Pos-V.Axis()*2840-P).Rotation(),89);
        return;
    }
    if(Test!=TEXT("Monsoon")) return;
    if(TestFrame>=395 && TestFrame<505)
    {
        const auto& Site=Island.Sites[0];
        auto P=Site.At(-7250,-2140,TestFrame<461?2120:14960);
        SetCamera(P,FRotator(TestFrame<461?7.:-33.,Site.Heading+12.,0),88);
        ShowHands(-1);
    }
    if(TestFrame%40==0)
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Storm f%d cloud %.2f rain %.2f wet %.2f gust %.2f open %.2f flash %.2f"),
            TestFrame,Squall.Cloud,Squall.Downpour,Squall.Wet,Squall.Strength,Squall.Open,Squall.Light);
}
