#include "Raid.h"
#include "District.h"
using namespace BW;

// A deterministic driving test. Inputs below go through the normal interact,
// fire-control, suspension, flight, buoyancy and collision code.
void FRaid::MotorTest(bool Setup,float Dt)
{
    const FPlan P(Island.Sites[9]);
    const int K=TestFrame;
    auto& S=Player();
    auto& C=S.Input;
    const auto Find=[&](int Type)->FFieldVehicle&
    {
        for(int I=Fleet.List.Num()-1;I>=0;--I) if(Fleet[I].Kind()==Type) return Fleet[I];
        return Fleet[0];
    };
    auto& Jeep=Find(MotorJeep);
    auto& APC=Find(MotorAPC);
    auto& Boat=Find(MotorBoat);
    auto& Heli=Find(MotorHeli);
    FFieldVehicle* Target=nullptr;
    for(auto& Car:Fleet.List)
        if(Car.Kind()==MotorJeep && Car.Id!=Jeep.Id){Target=&Car;break;}
    auto ApproachCar=[&](FFieldVehicle& V)
    {
        if(Fleet.Valid(S.Vehicle)) Leave(S,true);
        S.Drop=EDescent::Ground;
        S.Feet=V.Pos-Right(V.Axis())*(V.Data().Width+91)-V.Axis()*88;
        S.Feet.Z=V.Boat()?-114:Island.Ground(S.Feet);
        S.Water=V.Boat();
        S.Motion=FVector::ZeroVector;
        S.Grounded=!V.Boat();
        S.Facing=(V.Center()-S.Eye()).Rotation();
    };
    if(Setup)
    {
        Ship.Aboard=0;
        int Num=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=P.At(7112,2014+Num++*64);
        }
        Jeep.Pos=P.At(-8421,9);
        Jeep.Rotation=FRotator(0,P.Angle,0);
        APC.Pos=P.At(1872,-885);
        APC.Rotation=FRotator(0,P.Angle,0);
        if(Target) {Target->Pos=P.At(7122,-885);Target->Rotation=FRotator(0,P.Angle+80,0);}
        Heli.Pos=P.At(-5610,1734);
        Heli.Rotation=FRotator(0,P.Angle,0);
        const auto& Shore=Island.Sites[0];
        Boat.Pos=Shore.At(Shore.ExtentX+6300,2172);
        Boat.Pos.Z=0;
        Boat.Rotation=FRotator(0,Shore.Heading+40,0);
        ApproachCar(Jeep);
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        return;
    }
    C=FActions();
    if(K==330) ApproachCar(APC);
    if(K==666) ApproachCar(Boat);
    if(K==967) ApproachCar(Heli);
    C.Use=K==69 || K==319 || K==383 || K==652 || K==727 || K==962 || K==1033 || K==1504;
    C.Camera=K==149 || K==223 || K==561 || K==822 || K==929 || K==1187 || K==1304;
    C.Along=(K>83 && K<241) || (K>=437 && K<494) || (K>735 && K<893) || (K>=1135 && K<1340);
    C.Across=(K>160 && K<181)?.53f:(K>183 && K<208)?-.51f:((K>736 && K<891)?-.86f:(K>1149 && K<1254)?.42f:0.f);
    C.Brake=K>237 && K<317;
    C.Bash=K==236 || K==584 || K==1360;
    C.Fire=(K>1282 && K<1328) || (K>261 && K<299) || (K>473 && K<523) || (K>563 && K<579) || (K>601 && K<630) || (K>907 && K<951) || (K>1362 && K<1440);
    C.Aim=(K>=468 && K<546) || (K>=898 && K<939) || (K>1333 && K<1410);
    C.Raise=K>=1042 && K<1300;
    if(K>=239 && K<316) S.Facing=FRotator(-2,P.Angle,0);
    if(Target && K>459 && K<630) S.Facing=(Target->Center()-APC.World(FVector(22,42,314))).Rotation();
    if(K>1120 && K<1343) S.Facing.Yaw+=.61f;
    if(K>1318 && K<1470) S.Facing.Pitch=-22;
    if(K%30==0 && Fleet.Valid(S.Vehicle))
    {
        auto& V=Fleet[S.Vehicle];
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Motor frame %d %s AGL %.0f cm speed %.1f angle %s hull %.1f shots %d aim %s"),
            K,V.Data().Name,V.Height,V.Speed,*V.Rotation.ToCompactString(),V.Hull,V.Shots,*V.Forward().ToCompactString());
    }
    if(K==1541)
    {
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Wheel report %d %d %d %d shots %d %d %d %d, target wreck %d pilot HP %.1f chute %d"),
            Fleet.Rides[0],Fleet.Rides[1],Fleet.Rides[2],Fleet.Rides[3],APC.Shots,Boat.Shots,Heli.Shots,Jeep.Shots,Target && Target->Wreck,S.HP,S.Flying());
    }
}

void FRaid::ArmourTest(bool Setup)
{
    const FPlan P(Island.Sites[9]);
    const int K=TestFrame;
    auto& S=Player();
    auto& C=S.Input;
    int32 Tank=-1,Target=-1;
    for(const auto& Car:Fleet.List)
    {
        if(Car.Tank()) Tank=Car.Id;
        if(Car.Kind()==MotorAPC) Target=Car.Id;
    }
    check(Tank>=0 && Target>=0);
    auto& V=Fleet[Tank];
    auto& Dummy=Fleet[Target];
    if(Setup)
    {
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=P.At(7112,2014+Op.Id*64);
        }
        V.Pos=P.At(-7755,-110);
        V.Rotation=FRotator(0,P.Angle,0);
        V.State.Course=P.Angle;
        Dummy.Pos=P.At(6846,180);
        Dummy.Rotation=FRotator(0,P.Angle+89,0);
        S.Feet=V.Pos-P.Y*648+P.X*683;
        S.Facing=(V.Center()-S.Eye()).Rotation();
        S.Motion=FVector::ZeroVector;
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        return;
    }
    C=FActions();
    if(K==74)
    {
        S.Feet=V.Pos-P.Y*307+P.X*49;
        S.Facing=(V.Center()-S.Eye()).Rotation();
    }
    C.Use=K==105 || K==805;
    C.Camera=K==174 || K==233 || K==403 || K==493 || K==541;
    C.Along=(K>=136 && K<=224) || (K>340 && K<434) || (K>644 && K<703);
    C.Brake=(K>226 && K<303) || (K>702 && K<798);
    C.Across=(K>418 && K<468)?.91f:K>=473 && K<530?-.86f:K>638 && K<712?.79f:0.f;
    C.Aim=K>=245 && K<310;
    C.Bash=K==315 || K==457;
    C.Fire=K==277 || (K>354 && K<389) || K==585;
    if(K>219 && K<353)
    {
        const auto Rig=FleetPose(V.State);
        S.Facing=(Dummy.Center()-V.World(C.Aim?Rig.Optic:Rig.Eye)).Rotation();
    }
    if(K==393) HurtHull(Tank,646,2,V.World(FVector(-88,164,50)),EDeath::Rocket);
    if(K>=512 && K<700) S.Facing=(P.At(8140,-2270,43)-V.Sight()).Rotation();
    if(K==836)
    {
        S.Feet=V.Pos+Right(V.Axis())*1061-V.Axis()*1336;
        S.Feet.Z=Island.Ground(S.Feet);
        S.Facing=(V.Center()-S.Eye()).Rotation();
    }
    if(K==915)
    {
        auto Origin=V.World(FVector(-1825,-212,238));
        auto Expected=Trace(Origin,V.Center(),3.4f,2);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Expected tank %d from launcher. Trace vehicle %d obstacle %d"),Tank,Expected.Vehicle,Expected.Piece);
        Ballistic(2,BWGun::Launcher,Origin,(V.Center()-Origin).GetSafeNormal(),1.f);
    }
    if(K%30==0 || K==1103)
    {
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Armour frame %d rider %d hull %.0f track %.2f bearing %.1f turret %.1f speed %.0f main %d / %d belt %d shots %d target %.0f wreck %d player %.0f"),
          K,V.Driver,V.Hull,V.TrackFault,V.Rotation.Yaw,V.State.Yaw,V.Speed,V.Belts[0].Loaded,V.Belts[0].Spare,V.Belts[1].Loaded,V.Shots,Dummy.Hull,V.Wreck,S.HP);
    }
}

// A complete crossing through a terminal and a ferry ramp. Walk from the
// stopped car to the forward stair, then check boarding from the sea.
void FRaid::PassageTest(bool Begin)
{
    const FSite& Site=Island.Sites[10];
    const FPlan P(Site);
    const auto Ferry=P.Child(7032,0,-P.O.Z);
    const auto& K=TestFrame;
    auto& S=Player();
    auto& C=S.Input;
    int Car=-1;
    for(auto& Vehicle:Fleet.List)
        if(Vehicle.Kind()==MotorJeep) {Car=Vehicle.Id;break;}
    if(Car<0) return;
    auto& V=Fleet[Car];
    if(Begin)
    {
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=P.At(-6302,629+Op.Id*99);
        }
        V.Pos=P.At(-3214,11);
        V.Rotation=FRotator(0,P.Angle,0);
        V.State.Course=P.Angle;
        S.Feet=V.Pos-P.Y*228-P.X*83;
        S.Facing=(V.Center()-S.Eye()).Rotation();
        S.Motion=FVector::ZeroVector;
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        return;
    }
    const FVector2D CarPos=Site.ToLocal(V.Pos);
    C=FActions();
    C.Use=K==76 || K==401 || K==838;
    C.Camera=K==154 || K==201 || K==230 || K==277;
    C.Along=K>83 && K<368;
    C.Brake=K>86 && K<404 && (CarPos.X+FMath::Square(V.Speed)/2580>=12350 || K>=368);
    if(K>403)
    {
        C.Along=0;
        auto WalkTo=[&](double X,double Y,double Pitch)
        {
            FVector Goal=Ferry.At(X,Y,0)-S.Feet;
            Goal.Z=0;
            if(Goal.Size2D()>8)
            {
                S.Facing=FRotator(Pitch,Goal.Rotation().Yaw,0);
                C.Along=Sat(Goal.Size2D()/49.);
            }
        };
        if(K<598) WalkTo(7567,-297,-7);
        else if(K<648) WalkTo(7567,-681,-4);
        else if(K<769) WalkTo(6361,-681,20);
        else S.Facing.Pitch=-3;
    }
    if(K==791)
    {
        if(Fleet.Valid(S.Vehicle)) Leave(S,true);
        S.Feet=Ferry.At(2765,-1364,-114);
        S.Grounded=false;
        S.Water=true; S.Swimming=1;
        S.Motion=FVector::ZeroVector;
        S.Facing=FRotator(21,P.Angle+90,0);
    }
    if(K>=791 && K<828)
    {
        S.Facing.Pitch=21;
        C.Along=1;
    }
    if(K>=828 && K<1023)
    {
        if(K<=838) S.Facing.Pitch=32;
        else if(S.Climb.Id>=0) S.Facing.Pitch=21;
    }
    if(K>=1023)
    {
        S.Facing=(Ferry.At(3745,-526,989)-S.Eye()).Rotation();
        C.Aim=K>=1050 && K<=1107;
        C.Fire=K>=1070 && K<1082;
    }
    if(K%15==0 || K==838)
    {
        FVector2D Local=Site.ToLocal(S.Feet);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Passage %d Jackal %.1f,%.1f at %.1f speed %.1f HP %.1f occupant %d trooper %.1f,%.1f,%.1f water %d climb %d focus %d"),
            K,CarPos.X,CarPos.Y,V.Pos.Z,V.Speed,V.Hull,V.Driver,Local.X-7032,Local.Y,S.Feet.Z,int(S.Water),S.Climb.Id,AccessFocus);
    }
}

// Swim to the after ladder, board and cast off. Check the bridge sight,
// weapon station, turning circle, camera clearance and exit from the water.
void FRaid::JetTest(bool Begin)
{
    const FSite& Site=Island.Sites[10];
    const FPlan P(Site);
    const int K=TestFrame;
    auto& S=Player();
    auto& C=S.Input;
    int Boat=-1;
    for(const auto& Vehicle:Fleet.List)
        if(Vehicle.Jet() && Vehicle.Site==10) {Boat=Vehicle.Id;break;}
    if(Boat<0)
    {
        if(Begin) UE_LOG(LogTemp,Error,TEXT("Breakwater | interceptor absent at ferry terminal"));
        return;
    }
    auto& V=Fleet[Boat];
    if(Begin)
    {
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=P.At(-6302,629+Op.Id*99);
        }
        S.Feet=V.World(BWInterceptor::Boarding(1)+FVector(90.,73.,0));
        S.Feet.Z=-114;
        S.Water=true; S.Swimming=1;
        S.Grounded=false;
        S.Facing=(V.Center()-S.Eye()).Rotation();
        S.Motion=FVector::ZeroVector;
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        return;
    }
    C=FActions();
    C.Use=K==78 || K==602;
    C.Camera=K==170 || K==222 || K==373 || K==477;
    C.Along=K>104 && K<474;
    C.Brake=K>477 && K<590;
    C.Sprint=K>200;
    C.Pan=(K>83 && K<239) || (K>312 && K<512);
    C.Across=K>317 && K<412?1:K>413 && K<448?-1:0;
    C.Aim=(K>=266 && K<298) || (K>=517 && K<567);
    if(K>244 && K<=308) S.Facing=FRotator(-3.2,V.Rotation.Yaw+47,0);
    if(K>511 && K<587) S.Facing=FRotator(-2.2,V.Rotation.Yaw-22,0);
    if(K==486) C.Slot=1;
    C.Fire=(K>=274 && K<286) || (K>=537 && K<556);
    if(K>=605)
    {
        S.Facing=(V.Center()-S.Eye()).Rotation();
        C.Along=-.5;
    }
    if(K==703) HurtHull(Boat,1219,2,V.Center(),EDeath::Rocket);
    if(K%15==0 || K==78)
    {
        FVector2D Local=Site.ToLocal(V.Pos);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Jet %d Lucerna %.0f,%.0f Z%.1f speed %.0f hull %.1f occupant %d HP %.0f water %d focus %d arc %.2f elev %.1f remote %d seat %d shots %d"),
            K,Local.X,Local.Y,V.Pos.Z,V.Speed,V.Hull,V.Driver,S.HP,int(S.Water),Fleet.Focus,V.State.Yaw,V.State.Pitch,int(V.RemoteSight),V.Weapon,V.Shots);
    }
}

void FRaid::PonteTest(bool Begin)
{
    auto& D=Field.Viaduct;
    const auto& T=Island.Strait;
    const int K=TestFrame;
    auto& S=Player();
    auto& C=S.Input;
    const FPlan Point(T.Landing,T.Heading);
    double L=T.Length();
    int Motor=-1;
    for(auto& Vehicle:Fleet.List)
        if(Vehicle.Kind()==MotorJeep && Vehicle.Site==T.Site) {Motor=Vehicle.Id;break;}
    if(Motor<0) return;
    auto& V=Fleet[Motor];
    const auto H=Point.Child(T.Hinge(),0);
    if(Begin)
    {
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=Point.At(-3487,-527-(Op.Id*102));
        }
        V.Pos=Point.At(-3125,3,-7);
        V.Rotation=FRotator(0,Point.Angle,0);
        V.State.Course=Point.Angle;
        S.Feet=V.Pos-Point.Y*209-Point.X*88;
        S.Facing=(V.Center()-S.Eye()).Rotation();
        S.Motion=FVector::ZeroVector;
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        return;
    }
    auto CheckPath=[&](){
        TArray<FVector> Path;
        bool Found=Trails.Wheels(Point.At(-1073,0,-8),Point.At(L+563,0,-8),Path);
        int Low=0;
        for(const auto& P:Path) Low+=P.Z<0;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Ponte %d AI vehicle path %d points %d wet %d"),K,Found,Path.Num(),Low);
    };
    if(K==69 || K==742 || K==1064 || K==1257) CheckPath();
    C=FActions();
    C.Use=K==77 || K==412 || K==471 || K==797;
    double Station=(V.Pos-Point.O)|Point.X;
    if(K<=421)
    {
        C.Along=K>90 && K<391;
        C.Sprint=true;
        C.Brake=K>90 && (Station+V.Speed*V.Speed/2620>=L+3012 || K>=391);
        C.Camera=K==166 || K==214;
    }
    if(K==429 || K==768)
    {
        if(Fleet.Valid(S.Vehicle)) Leave(S,true);
        S.Feet=H.At(-631,221,2);
        S.Grounded=true;
        S.Motion=FVector::ZeroVector;
        S.Water=false;
        S.Swimming=0;
        S.Facing=(D.Handle[0]-S.Eye()).Rotation();
        if(K==429)
        {
            auto& Other=Troops[1];
            Other.Feet=H.At(755,61,1);
            Other.Motion=FVector::ZeroVector;
            Other.Facing=FRotator(0,Point.Angle+160,0);
        }
    }
    if(K==473 || K==803) S.Facing=FRotator(6,T.Heading-9,0);
    if(K>=475 && K<503) C.Along=-.72f;
    if(K>=542 && K<709)
    {
        S.Facing=(H.At(610-310*D.Open,0,180+D.Open*784)-S.Eye()).Rotation();
    }
    if(K>803 && K<=1059)
    {
        S.Facing=(H.At(510-381*D.Open,111,120+D.Open*831)-S.Eye()).Rotation();
    }
    if(K==1064) S.Facing=FRotator(-3,T.Heading,0);
    if(K>=1075 && K<1121)
    {
        C.Along=1;
        C.Across=-.31f;
    }
    auto Blast=H.At(-1500,-103,1);
    if(K>=1119 && K<=1276) S.Facing=(Blast-S.Eye()).Rotation();
    if(K==1159) Detonate({Blast,Up(1),645,1550,144,190,0,EDeath::Rocket});
    if(K==1282)
    {
        S.Feet=H.At(-714,11,2);
        S.Motion=FVector::ZeroVector;
        S.Facing=FRotator(-31,T.Heading+180,0);
    }
    if(K>=1307) C.Along=.77f;
    if(K%15==0 || K==471 || K==797)
    {
        const auto Other=D.Span.InverseTransformPosition(Troops[1].Feet);
        const auto Us=D.Span.InverseTransformPosition(S.Feet);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Ponte %d car %.0f of %.0f z %.1f speed %.0f hull %.0f driver %d focus %d gate %.2f lift %.2f standing %.0f %.0f us %.0f %.0f %.0f water %d"),
            K,Station,L,V.Pos.Z-T.Landing.Z,V.Speed,V.Hull,V.Driver,D.Focus,D.Gate,D.Open,Other.X,Other.Z,Us.X,Us.Y,Us.Z,int(S.Water));
    }
}

void FRaid::SupportTest(int32 K)
{
    auto& S=Player();
    auto& A=S.Input;
    const auto T=FPlan(Island.Sites[6]);
    auto& Other=Troops[1];
    if(K==0)
    {
        S.Feet=T.At(-3861,-29);
        Other.Feet=T.At(-1350,20);
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        S.Bag.Charges=3;
        S.Bag.Smokes=2;
    }
    A.Smoke=K==76;
    A.HoldSmoke=K>=76 && K<115;
    A.Alt=A.HoldSmoke || (K>=115 && K<124);
    if(K<745)
    {
        S.Facing=(Other.Center()-S.Eye()).Rotation();
        if(K<127) S.Facing.Pitch=-23;
        if(K==111)
        {
            auto Landed=FragPath(S.Eye(),FragPhysics::Velocity(S.Facing.Vector(),S.Motion,true),nullptr,nullptr,true);
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Lark prediction %.2fm at %s"),
                FVector::Dist2D(S.Feet,Landed)*.01,*Landed.ToCompactString());
        }
        if(K==214) A.Trigger=A.Fire=true;
        if(K==68 || K==211 || K==744)
        {
            Sense(Other);
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Lark field perception at %d sees operator %d enemy %d"),
                K,Other.Brain.Sees,Other.Brain.Enemy);
        }
        if(K>236 && K<317) A.Along=.77f;
        if(K>=317 && K<400) A.Along=-.89f;
    }
    else if(K<967)
    {
        const auto Ref=T.At(-3860,-1310,120);
        const FStructure* Home=nullptr;
        for(auto& House:Field.Buildings)
            if(!Home || FVector::DistSquared(House.Center,Ref)<FVector::DistSquared(Home->Center,Ref))
                Home=&House;
        if(!Home) return;
        auto Base=Home->Center-Up(Home->Half.Z);
        auto Front=Base+T.Y*Home->Half.X-T.X*(Home->Half.Y-170.);
        if(K==745)
        {
            S.Feet=Front+T.Y*97;
            S.Feet.Z=Field.Floor(S.Feet,27,Base.Z+40);
            S.Motion=FVector::ZeroVector;
        }
        S.Facing=(Front+Up(93)-S.Eye()).Rotation();
        if(K>800 && K<871) A.Along=-1;
        A.Charge=K==763 || K==878;
        if(K==905) UE_LOG(LogTemp,Display,TEXT("Breakwater | Carrick shelter damage %d / %d"),Home->Lost,Home->Supports);
    }
    else if(K<1125)
    {
        const FPlan P(Island.Sites[9]);
        auto* Car=Fleet.List.FindByPredicate([](const FFieldVehicle& V){return V.Kind()==MotorJeep;});
        if(!Car) return;
        if(K==967)
        {
            Car->Pos=P.At(-5674,217);
            Car->Rotation=FRotator(0,P.Angle+90,0);
            Car->State.Course=P.Angle+90;
            S.Feet=P.At(-6740,217);
            S.Motion=FVector::ZeroVector;
        }
        if(K>1024 && K<1065) Car->Pos+=P.Y*19.1;
        S.Facing=(Car->Center()-Up(52)-S.Eye()).Rotation();
        if(K<1001) S.Facing.Pitch=7;
        A.Charge=K==977 || K==1060;
        if(K==1090) UE_LOG(LogTemp,Display,TEXT("Breakwater | Carrick vehicle hull %.0f wreck %d"),Car->Hull,Car->Wreck);
    }
    else
    {
        auto& D=Field.Viaduct;
        if(!D.Ready()) return;
        auto At=[&](double X,double Y,double Z){return D.Span.TransformPosition({X,Y,Z});};
        if(K==1125)
        {
            S.Feet=At(-83,0,1);
            S.Motion=FVector::ZeroVector;
        }
        if(K==1184) D.Switch(*this,0);
        if(K>1168 && K<1257) A.Along=-1;
        const auto* Pack=PackOf(0);
        if(!Pack) S.Facing=(At(591,-46,3)-S.Eye()).Rotation();
        else S.Facing=(Pack->Pose.GetTranslation()-S.Eye()).Rotation();
        A.Charge=K==1141 || K==1361;
        if(K==1401) UE_LOG(LogTemp,Display,TEXT("Breakwater | Carrick bridge leaf intact %d lift %.2f breaches %d left %d"),
            Field.Sound(D.Part[0]),D.Open,Combat.Breaches,S.Bag.Charges);
    }
    if(K%30==0 || K==216)
    {
        const auto* P=PackOf(S.Id);
        float Dst=P?FVector::Distance(S.Eye(),P->Pose.GetTranslation()):0.f;
        const bool Occluded=Obscured(S.Eye(),Other.Center());
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Support %04d S hp %.0f other %.0f distance %.1f blocked %d clouds %d shots %d hits %d pack %.1f actor %d phase %.2f"),
            K,S.HP,Other.HP,FVector::Dist2D(S.Feet,Other.Feet),int(Occluded),Combat.Curtains.Num(),S.Shots,S.Hits,Dst,int(S.Handling.Action),S.Handling.Phase());
    }
}


// Follow one operative to an upper storey resupply, then board a rooftop
// helicopter. A second takes the opposite tower and returns to the street.
void FRaid::ResortTest(bool Begin)
{
    const FPlan P(Island.Sites[12]);
    const int K=TestFrame;
    int Bird=-1;
    for(const auto& V:Fleet.List)
        if(V.Site==12 && V.Kind()==MotorHeli) Bird=V.Id;
    if(Bird<0) return;
    auto& Heli=Fleet[Bird];
    if(Begin)
    {
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=P.At(-4090,-3110-Op.Id*99);
            Op.Facing=FRotator(-5,P.Angle+180,0);
        }
        auto& Main=Player();
        Main.Feet=P.At(1760,0);
        Main.Bag.Slots[0].Issue(0);
        Main.Bag.Current=0;
        for(int I=0;I<Stock.Items.Num();++I)
        {
            const FVector Cache=Stock.Items[I].Point;
            auto L=Island.Sites[12].ToLocal(Cache);
            if(FMath::Abs(L.X)>1270 || L.Y<366 || L.Y>1800 || Cache.Z<P.O.Z+405 || Cache.Z>P.O.Z+1600) continue;
            if(Main.Brain.Supply>=0 && Stock.Items[Main.Brain.Supply].Point.Z>=Cache.Z) continue;
            Main.Brain.Supply=I;
        }
        if(Troops.Num()>1) Troops[1].Feet=P.At(-594,-2883);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Lift crate %d helicopter / grade %.1f"),Main.Brain.Supply,Heli.Pos.Z-P.O.Z);
        return;
    }
    const auto& Site=Island.Sites[12];
    Trails.Budget=2;
    for(auto& Op:Troops)
    {
        auto& B=Op.Brain;
        auto& A=Op.Input;
        A=FActions();
        if(Op.Id>1 || K<=43) continue;
        if(!Fleet.Valid(Op.Vehicle))
        {
            if(Op.Id==1)
            {
                if(B.Job==EBotOrder::Insert)
                    Order(Op,EBotOrder::Move,P.At(241,-1530,1902),55);
                else if(!B.Travel && Op.Feet.Z-P.O.Z>1621)
                    Order(Op,EBotOrder::Move,P.At(-594,-3033),55);
            }
            else if(B.Supply>=0)
            {
                auto Q=Stock.Items[B.Supply].Point;
                if(!B.Travel) Order(Op,EBotOrder::Collect,Q,55);
                if(ChooseStore(Op,true)==B.Supply && FVector::Dist(Op.Feet,Q)<149)
                {
                    A.Use=true;
                    B.Supply=-1;
                    B.Travel=false;
                    UE_LOG(LogTemp,Display,TEXT("Breakwater | Lift %d recover at %.0f"),K,Op.Feet.Z-P.O.Z);
                }
            }
            else
            {
                if(!B.Travel) Order(Op,EBotOrder::Board,Heli.Pos,55);
                if(ChooseMotor(Op)==Bird && !Op.Dead) {A.Use=true;B.Hold=Time;}
            }
            Navigate(Op,1.f/30);
            if(!B.Walk.IsNearlyZero())
            {
                const double Face=B.Walk.Rotation().Yaw;
                Op.Facing.Yaw=BW::Turn(Op.Facing.Yaw,Face,10.6f);
                const FVector Axis=East(Op.Facing.Yaw);
                A.Along=Axis|B.Walk;
                A.Across=Right(Axis)|B.Walk;
                if(A.Along<.58f) A.Sprint=false;
                double Pitch=-5;
                if(B.Path.IsValidIndex(B.Node))
                    Pitch+=FMath::Clamp((B.Path[B.Node].Z-Op.Feet.Z)*.067,-18.,19.);
                Op.Facing.Pitch=FMath::Lerp(Op.Facing.Pitch,Pitch,.2);
            }
        }
        else
        {
            const float Span=Time-B.Hold;
            A.Raise=Span<7.8f?1.f:0.f;
            A.Along=Span>4.5f && Span<13.f;
            A.Camera=Span>6.f && Span<=6.0334f;
        }
        if(K%30==0)
        {
            auto L=Site.ToLocal(Op.Feet);
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Lift %04d S%d local %.0f %.0f Z%.1f goal %d route %d/%d stuck %d plans %d board %d height %.0f hull %.0f"),
                K,Op.Id,L.X,L.Y,Op.Feet.Z-P.O.Z,int(B.Job),B.Node,B.Path.Num(),B.Stalls,B.Plans,Op.Vehicle,Heli.Height,Heli.Hull);
        }
    }
}


// Slalom over two shell holes. Verify both directions of the gearbox, all
// view transitions and the exposed rider as the suspension unloads.
void FRaid::QuadTest(bool Begin)
{
    const FSite& Site=Island.Sites[9];
    const int K=TestFrame;
    auto& S=Player();
    auto& C=S.Input;
    FFieldVehicle* Found=Fleet.List.FindByPredicate([](const FFieldVehicle& V){return V.Site==9 && V.Quad();});
    if(!Found) {if(Begin) UE_LOG(LogTemp,Error,TEXT("Breakwater | Q7 missing at airbase"));return;}
    auto& V=*Found;
    if(Begin)
    {
        Ship.Aboard=0;
        for(auto& Op:Troops)
        {
            Op.Drop=EDescent::Ground;
            Op.Grounded=true;
            Op.Feet=Site.At(-6782-Op.Id*302,2690);
        }
        V.Pos=Site.At(-9640,-100,1);
        V.Rotation=FRotator(0,Site.Heading,0);
        V.State.Course=V.Rotation.Yaw;
        V.Ground=V.Pos.Z;
        S.Feet=V.World({75,351,0});
        S.Facing=(V.Center()-S.Eye()).Rotation();
        S.Motion=FVector::ZeroVector;
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        Island.Carve(Site.At(-3930,-153),531,126);
        Island.Carve(Site.At(360,64),581,166);
        return;
    }
    C=FActions();
    if(K>60 && K<79) C.Along=.77f;
    if(K<80) S.Facing=(V.Center()-S.Eye()).Rotation();
    C.Use=K==80 || K==483;
    C.Camera=K==181 || K==258 || K==304 || K==414;
    C.Along=K>=112 && K<324?1.f:K>383 && K<423?-1.f:C.Along;
    C.Brake=(K>=324 && K<383) || (K>=423 && K<481);
    C.Sprint=K>=174 && K<=319;
    C.Across=K>250 && K<264?.38f:K>264 && K<289?-.37f:K>=289 && K<=302?.52f:
        K>327 && K<344?.61f:K>397 && K<421?.49f:0;
    if(K>90 && K<=131) S.Facing=FRotator(-31,V.Rotation.Yaw,0);
    if(K>145 && K<174) S.Facing=FRotator(-11,V.Rotation.Yaw,0);
    if(K>186 && K<206) S.Facing=FRotator(-6,V.Rotation.Yaw+47,0);
    if(K>=309 && K<410) S.Facing=FRotator(-7,V.Rotation.Yaw+106,0);
    if(K>=485)
    {
        S.Facing=(V.Center()-S.Eye()).Rotation();
        C.Along=K<544?-.71f:0;
    }
    if(K==520) HurtHull(V.Id,146,2,V.Center(),EDeath::Round);
    if(K==587) HurtHull(V.Id,688,2,V.Center(),EDeath::Rocket);
    if(K%10==0 || V.Height>14)
    {
        const auto L=Site.ToLocal(V.Pos);
        int HeadHit=-1,BodyHit=-1;
        if(V.Active())
        {
            const auto PilotPose=BWQuad::Rider(V.State,V.Ride);
            auto TestShot=[&](FVector Point)
            {
                auto Mark=V.World(Point);
                return Trace(Mark+Right(V.Axis())*398,Mark,0,-1).Trooper;
            };
            HeadHit=TestShot(PilotPose.Head);
            BodyHit=TestShot(PilotPose.Chest);
        }
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Q7 %04d XY %5.0f %5.0f pct %.0f kmh %.1f hub %.1f %.1f rise %.1f pitch %.1f roll %.1f stand %.1f rider %d trace %d %d hull %.0f hp %.0f"),
          K,L.X,L.Y,V.Throttle*100,V.Speed*.036,V.Ride.WheelZ[0],V.Ride.WheelZ[1],V.Height,V.Rotation.Pitch,V.Rotation.Roll,V.Ride.Stand,V.Driver,HeadHit,BodyHit,V.Hull,S.HP);
    }
}
