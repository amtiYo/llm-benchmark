#include "Raid.h"

using namespace BW;

void FRaid::Takeoff()
{
    Ship.Course=Dice.FRandRange(-180,180);
    Ship.Heading=East(Ship.Course);
    Ship.Altitude=Dice.FRandRange(48400,54300);
    Ship.Speed=Dice.FRandRange(5790,6480);
    Ship.Origin=Right(Ship.Heading)*Dice.FRandRange(-11200,11200)+Up(Ship.Altitude)
        -Ship.Heading*(89900.f+Ship.Speed*Ship.Clear);
    Ship.Limit=Ship.Clear+179800.f/Ship.Speed;
    Ship.Pose=FTransform(FRotator(2.5,Ship.Course,-1.8),Ship.Origin);
    Ship.Aboard=Living;
    TArray<int32> Counts;
    Counts.Init(0,Island.Sites.Num());
    for(FTrooper& S:Troops)
    {
        S.Feet=Ship.Origin;
        S.Facing=FRotator(-5,Ship.Course+180,0);
        if(!S.Id) { S.DropAt=Ship.Limit; continue; }
        // A handful of early drops contest the approach, other operators
        // choose a destination first and time the jump for the crosswind.
        bool Front=S.Id<=10;
        float DropAt=Ship.Clear+1.64f+(S.Id-1)*1.61f;
        int32 Best=0;
        float Low=MAX_flt;
        for(int32 I=0;I<Island.Sites.Num();++I)
        {
            const FSite& Site=Island.Sites[I];
            float Optimal=FMath::Clamp(float((Site.Center-Ship.Origin)|Ship.Heading)/Ship.Speed,Ship.Clear+1.6f,Ship.Limit);
            float D=FVector::Dist2D(Site.Center,Ship.At(Front?DropAt+.4f:Optimal));
            float Quota=Site.Name.IsEmpty()?1.07f:(Site.Type==EPort::Town?4.6f:3.37f);
            float Score=D*(Front?.87f:.295f)+Counts[I]*58200.f/Quota+Dice.FRandRange(-11200,15700);
            if(Site.Name.IsEmpty()) Score+=18540;
            if(Score<Low) { Low=Score; Best=I; }
        }
        ++Counts[Best];
        const FSite& POI=Island.Sites[Best];
        float U=Dice.FRandRange(-.96f,.71f)*POI.ExtentX;
        float V=Dice.FRandRange(-.93f,.96f)*POI.ExtentY;
        FVector Landing=POI.At(U,V);
        if(Counts[Best]>1 && Dice.FRand()<.68f)
        {
            float Distance=Dice.FRandRange(2210.f,7860.f);
            for(int32 I=0;I<6;++I)
            {
                auto Q=Island.Snap(Landing+East(Dice.FRandRange(-180,180))*Distance);
                if(Q.Z>77 && Island.Normal(Q).Z>.74f)
                {
                    Landing=Q;
                    break;
                }
            }
        }
        // A few contestants plan a water insertion at a naval slip. They
        // still need to reach a vacant boat, board it and acquire targets.
        if(POI.Coastal() && Counts[Best]==1 && (Seed+Best)%4!=1)
        {
            for(const auto& Craft:Fleet.List)
            {
                if(Craft.Site!=Best || !Craft.Boat()) continue;
                Landing=Craft.Pos-POI.X*287+POI.Y*301;
                S.Brain.Favorite=Craft.Id+1;
                break;
            }
        }
        // Pilots still have to survive the descent and walk to an
        // unoccupied cockpit. Keep the second aircraft for opportunists.
        if(POI.Type==EPort::Airfield && Counts[Best]==1 && (Seed%5)!=1)
        {
            for(const auto& Craft:Fleet.List)
            {
                if(Craft.Site!=Best || !Craft.Wing()) continue;
                Landing=Craft.World({573,-377,0});
                S.Brain.Favorite=Craft.Id+1;
                break;
            }
        }
        S.LandingZone=Island.Snap(Landing);
        if(!Front)
        {
            float Projection=float((Landing-Ship.Origin)|Ship.Heading)/Ship.Speed;
            DropAt=FMath::Clamp(Projection+Dice.FRandRange(-3.87f,2.77f),Ship.Clear+.83f,Ship.Limit-.68f);
        }
        S.DropAt=DropAt;
        const double Distance=FVector::Dist2D(S.LandingZone,Ship.At(DropAt+.37f));
        S.OpenAt=FMath::Clamp(float(Distance-19800)*.57f+Dice.FRandRange(6120,11300),6650.f,45300.f);
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Airlift course %.1f altitude %.0f, jump window %.1f-%.1fs, %d aboard"),Ship.Course,Ship.Altitude,Ship.Clear,Ship.Limit,Living);
}

void FRaid::Fly(float Dt)
{
    const float Clock=Time;
    if(Time>Ship.Limit+36) return;
    float Flash=FMath::Square(FMath::Max(0.f,FMath::Sin(Clock*5.7f)));
    float Pitch=2.6f+FMath::Sin(Clock*.56)*.38;
    float Bank=-2.6f+FMath::Sin(Clock*.36)*2.1;
    FVector Pos=Ship.At(Clock)+Up(56*FMath::Sin(Clock*.68));
    FRotator Flight(Pitch,Ship.Course,Bank);
    Ship.Pose=FTransform(Flight,Pos);
    // Two escorts overtake the transport in sequence. Both break away
    // below the cargo deck so their turn can be seen through the ramp.
    if(Clock<22.f)
    {
        FRotator Yaw(0,Ship.Course,0);
        const auto& Fighter=BWTactical::Spec(BWTactical::Fighter);
        for(int I=0;I<2;++I)
        {
            float Side=I?-1:1;
            float T=Clock-Ship.Clear-(I?1.84f:.58f);
            float Roll=Ramp(-1.69f,-.21f,T)-Ramp(1.43f,4.78f,T);
            double K=FMath::Max(0.f,T+1.23f);
            double Arc=K*K/(1.+K*.28);
            FVector Offset(T*10840-Arc*318,Side*(1730+Arc*1710.),-1130-I*970+T*182-Arc*742);
            FRotator Attitude(1.6f-6.4f*Ramp(-.98f,1.81f,T),Ship.Course+Side*20*Ramp(-1.24f,1.43f,T),Side*(Roll*51.f+2));
            FVector Center=Ship.At(Clock)+Yaw.RotateVector(Offset);
            Ship.Escort[I]=FTransform(Attitude,Center-Attitude.RotateVector(Fighter.Center));
            if(T>=-.041f && T-Dt<-.041f)
            {
                Cue(EBeat::Jet,Center,Attitude.Vector(),-1,I);
                if(Player().Drop==EDescent::Cabin)
                {
                    Lens.Shake=.35f;
                    Lens.ShakePower=.54f;
                }
            }
        }
    }
    FTrooper& S=Player();
    if(S.Drop==EDescent::Cabin)
    {
        const FActions& C=S.Input;
        const bool Green=Clock>=Ship.Clear;
        if(Clock>=Ship.Clear-3.8f && Clock-Dt<Ship.Clear-3.8f) Cue(EBeat::Ramp,Pos,Ship.Heading,0);
        if(Green!=Ship.Green)
        {
            Ship.Green=Green;
            Cue(EBeat::Green,Pos,Ship.Heading,0);
            Ship.Strips[0]->SetLightColor(FLinearColor(.07,.88,.36));
            Ship.Strips[2]->SetLightColor(FLinearColor(.08,.98,.44));
        }
        const float Pulse=Green?6.31f:4.7f+Flash*3.59f;
        Ship.Strips[0]->SetIntensity(Sky.Radiance*Pulse);
        Ship.Strips[2]->SetIntensity(Sky.Radiance*(Green?4.7f:Pulse));
        FVector2D Axis=FVector2D(C.Along,C.Across).GetSafeNormal();
        FVector Dir=East(S.Facing.Yaw-Ship.Course);
        float OldStep=S.Step;
        if(Ship.ExitTime<0)
        {
            float Speed=C.Sprint?473:334;
            Ship.CabinPos+=(Dir*Axis.X+Right(Dir)*Axis.Y)*Dt*Speed;
            Ship.CabinPos.X=FMath::Clamp(Ship.CabinPos.X,Green?-924.:-604.,533.);
            Ship.CabinPos.Y=FMath::Clamp(Ship.CabinPos.Y,-85.,85.);
            Ship.CabinPos.Z=164.-66.*Ramp(-675,-977,Ship.CabinPos.X);
            S.Step+=Dt*Axis.Size()*(C.Sprint?13:10.4);
            S.Speed=Approach(S.Speed,Axis.Size(),15,Dt);
            if(Green && (C.Jump || C.Use || Ship.CabinPos.X< -920 || Time>Ship.Limit))
            {
                Ship.ExitTime=Time;
                Ship.ExitLength=.28f+float(Ship.CabinPos.X+917)*.00057f;
                Ship.ExitFrom=Ship.CabinPos;
                Ship.ExitAngle=S.Facing;
            }
        }
        else
        {
            float T=Sat((Time-Ship.ExitTime)/Ship.ExitLength);
            Ship.CabinPos=FMath::Lerp(Ship.ExitFrom,FVector(-1122,0,85),double(FMath::Pow(T,1.29f)));
            S.Facing.Yaw=Ship.ExitAngle.Yaw+Angle(Ship.ExitAngle.Yaw,Ship.Course+180)*Ramp(0,.61f,T);
            S.Facing.Pitch=FMath::Lerp(Ship.ExitAngle.Pitch,-25.,double(Ease(T)));
            S.Speed=1;
            S.Step+=Dt*18;
            if(T>=1) Jump(S);
        }
        if(int(S.Step/UE_PI)!=int(OldStep/UE_PI))
            Cue(EBeat::Step,S.Feet,Ship.Heading,0,2,.81f);
        if(S.Drop==EDescent::Cabin)
            S.Feet=Ship.Pose.TransformPosition(Ship.CabinPos)-Up(164);
    }
    if(!Ship.Aboard) return;
    for(int32 K=1;K<Troops.Num();++K)
    {
        FTrooper& Bot=Troops[K];
        if(Bot.Drop!=EDescent::Cabin) continue;
        Bot.Feet=Pos;
        if(Clock>=Bot.DropAt) Jump(Bot);
    }
}

void FRaid::Jump(FTrooper& Op)
{
    const bool Local=Op.Id==0;
    --Ship.Aboard;
    Op.Feet=Ship.Pose.TransformPosition(FVector(-1135,Local?0.:((Op.Id%2)?72.:-72.),-117));
    Op.Drop=EDescent::Free;
    Op.Motion=Ship.Heading*(Ship.Speed*.68f)-Up(628);
    if(!Local) Op.Facing=(Op.LandingZone-Op.Feet).Rotation();
    Op.AirTime=0;
    if(Local)
    {
        Lens.Shake=.48f;
        Lens.ShakePower=.86f;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Ramp exit %.2f sec at %s"),Time,*Op.Feet.ToCompactString());
    }
}

void FRaid::OpenChute(FTrooper& Op)
{
    Op.Drop=EDescent::Chute;
    Cue(EBeat::Chute,Op.Feet,Op.Facing.Vector(),Op.Id);
    Op.Deployment=0;
    if(!Op.Id)
    {
        Lens.Shake=.4f;
        Lens.ShakePower=.9f;
    }
}

void FRaid::Drop(FTrooper& Op,float Dt)
{
    Op.AirTime+=Dt;
    bool Local=Op.Id==0;
    if(Local && Ship.Orient && Op.AirTime<2.1f)
    {
        if(FMath::Abs(Op.Input.Turn)+FMath::Abs(Op.Input.Tilt)>.08f) Ship.Orient=false;
        if(Ship.Orient && Op.AirTime>.14f && !Testing)
        {
            FRotator Desired=((HasPin?Pin:FVector::ZeroVector)-Op.Feet).Rotation();
            Desired.Pitch=FMath::Clamp(Desired.Pitch,-57.,-21.);
            float Speed=Ramp(.14,.46,Op.AirTime);
            Op.Facing.Yaw=Turn(Op.Facing.Yaw,Desired.Yaw,Dt*Speed*132.f);
            Op.Facing.Pitch=Approach(Op.Facing.Pitch,Desired.Pitch,Speed*3.1f,Dt);
        }
    }
    FVector X=East(Op.Facing.Yaw);
    FVector2D Axis(Op.Input.Along,Op.Input.Across);
    if(Axis.SizeSquared()>1) Axis.Normalize();
    float Ground=Field.Floor(Op.Feet,27,Op.Feet.Z+1);
    float Height=Op.Feet.Z-FMath::Max(0.f,Ground);
    const bool Auto=Height<8350 || (Op.Feet.Z<17940 && Height<10900 && Island.Normal(Op.Feet).Z<.78);
    if(Op.Drop==EDescent::Free && (Auto || (Local?(Op.AirTime>.49f && Op.Input.Jump):Height<Op.OpenAt)))
    {
        Op.AutoRig=Auto;
        OpenChute(Op);
    }
    else if(Op.Drop==EDescent::Chute && Local && Height>11900 && Op.Deployment>1.3f && Op.Input.Cut)
    {
        Op.Drop=EDescent::Free;
        Cue(EBeat::Chute,Op.Feet,Op.Facing.Vector(),Op.Id,1);
    }
    bool Chute=Op.Drop==EDescent::Chute;
    if(Chute) Op.Deployment+=Dt;
    bool Sprint=Op.Input.Sprint;
    if(!Local)
    {
        FVector Delta=Op.LandingZone-Op.Feet;
        const FVector Desired=Delta.GetSafeNormal2D();
        float D=Delta.Size2D();
        if(D>160) Op.Facing.Yaw=Turn(Op.Facing.Yaw,Desired.Rotation().Yaw,Dt*154);
        X=East(Op.Facing.Yaw);
        float Sink=Chute?770:4610;
        float ETA=Height/Sink;
        float Max=Chute?1570:2780;
        Axis.X=FMath::Clamp((D-Op.Motion.Size2D()*.24f)/FMath::Max(ETA*.76f*Max,164.f),-.73f,1.f);
        Op.Facing.Pitch=Approach(Op.Facing.Pitch,Chute?-18.f:-42.f,6,Dt);
        Sprint=D<Height*.46f;
    }
    float Unfurl=Chute?Ramp(0,.49f,Op.Deployment):0;
    float Dive=Ramp(-17,-82,Op.Facing.Pitch);
    float Horizontal=Chute?(Sprint?1260:1638):(Sprint?2090:3030);
    FVector Drift=(X*Axis.X+Right(X)*Axis.Y)*Horizontal;
    if(Chute)
    {
        Drift+=East(Ship.Course+91)*113;
        Drift+=X*(Local?217:49);
    }
    FVector FLateral=Op.Motion;
    FLateral.Z=0;
    FLateral=FMath::Lerp(FLateral,Drift,1.-FMath::Exp(-double(Dt)*(Chute?2.54:1.55)));
    float Sink=Chute?(Sprint?1250.f:689.f):(Sprint?6330.f:3950.f+1550.f*Dive);
    float Velocity=Approach(Op.Motion.Z,-Sink,Chute?2.7f+6.6f*Unfurl:.72f,Dt);
    if(Chute && Height<530) Velocity=FMath::Max(Velocity,-516.f);
    Op.Motion=FLateral+Up(Velocity);
    Op.Feet+=Op.Motion*Dt;
    Op.Feet.X=FMath::Clamp(Op.Feet.X,-113100.,113100.);
    Op.Feet.Y=FMath::Clamp(Op.Feet.Y,-113100.,113100.);
    Op.Landing=Height;
    if(Height<1260 || Op.Feet.Z<17250)
    {
        const double Prior=Op.Feet.Z-Op.Motion.Z*Dt;
        double Surface=FMath::Max(-101.,Field.Floor(Op.Feet,29,Prior+33));
        if(Op.Feet.Z<=Surface)
        {
            Op.Feet.Z=Surface;
            TouchDown(Op);
        }
        else
            Field.Resolve(Op.Feet,30,162,28);
    }
}
void FRaid::TouchDown(FTrooper& Op)
{
    Op.Drop=EDescent::Ground;
    Op.Grounded=true;
    Op.LastGround=Time;
    Op.Motion=Op.Motion.GetSafeNormal2D()*247;
    Op.Recover=.39f;
    Op.Handling.Raise=1;
    Op.Water=Op.Feet.Z< -99.;
    Op.SpawnShield=.69f;
    Op.LastFoot=Time;
    Cue(EBeat::Land,Op.Feet,Up(1),Op.Id,Op.Water?1:0,1.08f,Op.Standing);
    if(Op.Id==0)
    {
        Lens.Landing=1;
        Lens.Shake=.28;
        Lens.ShakePower=1;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Touchdown %.2f sec at %s"),Time,*Op.Feet.ToCompactString());
    }
}
