#include "Raid.h"

using namespace BW;

void FRaid::WingTest(bool Begin)
{
    auto& S=Player();
    const auto& Airstrip=Island.Sites[9];
    const int K=TestFrame;
    auto& C=S.Input;
    FFieldVehicle* Wing=nullptr;
    for(auto& Vehicle:Fleet.List)
        if(Vehicle.Wing()) { Wing=&Vehicle;break; }
    if(!Wing) return;
    auto& V=*Wing;
    auto& A=V.WingState;
    auto Stand=[&](FVector Q)
    {
        S.Feet=Island.Snap(Q);
        S.Facing=(V.Center()-S.Eye()).Rotation();
        S.Motion=FVector::ZeroVector;
        S.Drop=EDescent::Ground;
        S.Water=false;
        S.Grounded=true;
    };
    if(Begin)
    {
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=Airstrip.At(7155,1907+Op.Id*94);
        }
        Stand(V.World({1064,-799,8}));
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        return;
    }
    C=FActions();
    const bool Landing=FParse::Param(FCommandLine::Get(),TEXT("BWLanding"));
    if(K==74) Stand(V.World({184,-179,1}));
    C.Use=K==92 || K==985;
    if(K>=105 && K<180) C.Along=1;
    if(K>=401 && K<=482)
    {
        C.Pan=true;
        C.Turn=K<437?-2.f:0;
        C.Tilt=K<423?-.91f:0;
    }
    if(K>=554 && K<665) C.Across=1;
    if(K>=732 && K<821) C.Across=-1;
    C.Camera=K==194 || K==349 || K==501 || K==597 || K==711 || K==838;
    C.Toss=K==506 || K==642;
    C.Aim=K>=666 && K<707;
    C.Bash=K==704;
    C.Fire=(K>=642 && K<=698) || (K>=724 && K<741);
    C.Trigger=K==642 || K==724;
    if(K==519) C.Tilt=FParse::Param(FCommandLine::Get(),TEXT("BWLowPass"))?-20.f:-3.f;
    if(K==674) C.Tilt=-11;
    if(K==779) C.Tilt=11;
    if(K==883) C.Tilt=13;
    if(K==796) HurtHull(V.Id,278.f,1,V.Pos,EDeath::Round,BWGun::MG);
    if(Landing && K>=104)
    {
        C=FActions();
        if(K==104)
        {
            V.Pos=Airstrip.At(-12300,6,1071);
            V.Height=1071;
            V.Engine=1;
            V.Throttle=.36f;
            A.Output=.36f;
            A.Gear=1;
            A.SetDown=true;
            A.AutoGear=false;
            A.Path=-5.7f;
            A.Incidence=1.92f;
            A.HasFlown=true;
            A.SinceLift=Time-4.f;
            A.Nose=V.Rotation.Pitch=-3.76f;
            V.Grounded=false;
            V.Speed=3890;
            V.Velocity=FRotator(A.Path,V.Rotation.Yaw,0).Vector()*V.Speed;
        }
        C.Camera=(K==176 || K==273);
        if(K>=167 && K<184) C.Tilt=.19f;
        if(K>=191) C.Along=-1;
        C.Use=K==419;
    }
    if(K%30==0 || K==93 || K==986)
    {
        auto Loc=Airstrip.ToLocal(V.Pos);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Wing %d %.1f,%+.1f h %.1fm, v %.2f vz %+.1f ms hdg %+.1f pitch %+.1f path %+.1f bank %+.1f rpm %.2f gear %.1f stall %.2f hull %.1f guns %d occupant %d"),
            K,Loc.X*.01,Loc.Y*.01,V.Height*.01f,V.Speed*.01f,V.Vertical*.01f,Angle(Airstrip.Heading,V.Rotation.Yaw),
            V.Rotation.Pitch,A.Path,V.Rotation.Roll,A.Output,A.Gear,A.Stall,V.Hull,V.Shots,V.Driver);
    }
}

// Take off from both operational spots and fly past stationary contacts
// using the same senses, aircraft and damage model as an actual match.
void FRaid::CheckSorties()
{
    if(Restart) return;
    if(Time==0)
    {
        Time=1;
        StaticRange=true;
        Zone.Radius=Zone.NextRadius=125000;
        Zone.Center=Zone.Next=FVector::ZeroVector;
        int Op=0;
        for(auto& V:Fleet.List)
        {
            if(!V.Wing()) continue;
            auto& S=Troops[Op++];
            S.Drop=EDescent::Ground;
            S.Feet=V.Pos;
            Board(S,V.Id);
            V.Pilot.Duration=120;
        }
        auto& Port=Island.Sites[9];
        for(auto& S:Troops)
        {
            if(S.Vehicle>=0) continue;
            S.Drop=EDescent::Ground;
            S.Feet=Island.Snap(Port.At(Dice.FRandRange(-14600.f,58600.f),Dice.FRandRange(-28100.f,25400.f)));
            S.Grounded=true;
            S.Speed=1;
            S.SpawnShield=0;
        }
    }
    constexpr float Step=1.f/60.f;
    for(int K=0;K<120 && Time<61.f;++K)
    {
        Time+=Step;
        FleetStep(Step);
        CombatStep(Step);
        if(Trial==0 && K==73)
        {
            for(const auto& V:Fleet.List) if(V.Wing())
            {
                auto Q=Island.Sites[9].ToLocal(V.Pos);
                const auto& A=V.WingState;
                UE_LOG(LogTemp,Display,TEXT("Breakwater | Mission t%.1f %d pilot %d xy %.0f %.0f agl %.1f ASL %.1f speed %.1f pitch %.1f heading %.1f roll %.1f course %.1f stall %.2f safe %.1f mark %d shots %d"),
                    Time,V.Id,V.Driver,Q.X*.01f,Q.Y*.01f,V.Height*.01f,V.Pos.Z*.01,V.Speed*.01f,
                    V.Rotation.Pitch,V.Rotation.Yaw,V.Rotation.Roll,A.Course,A.Stall,V.Pilot.Clearance,A.Mark,V.Shots);
            }
        }
        if(K%5==1) Cues.Reset();
    }
    if(Time<61) return;
    for(const auto& V:Fleet.List)
    {
        if(!V.Wing()) continue;
        const auto& A=V.WingState;
        const auto& S=Troops[V.LastDriver];
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Sortie %d id %d roll %.1f rise %d travel %.1f agl %.1f passes %d shots %d hits %d kills %d wreck %d flying %d bail %d lost %d"),
             Seed,V.Id,A.SinceLift-1.f,A.HasFlown,V.Pilot.Odometer*.01f,V.Height*.01f,A.Sorties,V.Shots,S.Hits,S.KillCount,V.Wreck,V.Active()&&!V.Grounded,S.Flying(),S.Dead);
    }
    ++Trial;
    if(Trial>=Trials) FPlatformMisc::RequestExit(false);
    else {Restart=true; RestartMatch();}
}
