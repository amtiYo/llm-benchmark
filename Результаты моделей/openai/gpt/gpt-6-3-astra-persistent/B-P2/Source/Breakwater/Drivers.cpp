#include "Raid.h"

using namespace BW;

bool FRaid::SeekVehicle(FTrooper& S)
{
    auto& B=S.Brain;
    const auto& P=S.Feet;
    if(B.Job==EBotOrder::Board && Fleet.Valid(B.Motor))
    {
        const auto& V=Fleet[B.Motor];
        if(Time<B.MoveUntil && V.Vacant() && (!B.Sees || B.Range>1120 || V.Distance(S.Eye())<353))
        {
            B.Travel=true;
            return true;
        }
        B.Motor=-1;
        B.ModeUntil=Time+13;
    }
    if(B.Favorite>0 && Time<B.Arrived+12 && Fleet.Valid(B.Favorite-1))
    {
        const auto& Craft=Fleet[B.Favorite-1];
        B.Favorite=0;
        if(Craft.Vacant() && FVector::Dist2D(Craft.Pos,P)<7350 && (!B.Sees || B.Range>781))
        {
            B.Motor=Craft.Id;
            FVector Dock=Craft.Pos+(P-Craft.Pos).GetSafeNormal2D()*303;
            if(Craft.Wing())
                Dock=Craft.World({197.,((P-Craft.Pos)|Right(Craft.Axis()))>0?184.:-184.,0});
            else Dock.Z=-114;
            Order(S,EBotOrder::Board,Dock,21.f);
            B.GoalRad=41;
            return true;
        }
    }
    if(Time<B.ModeUntil || !S.Handling.Free() || Zone.Radius<7200 || (B.Sees && B.Range<2411)) return false;
    bool NeedRide=FVector::Dist2D(P,Zone.Next)>Zone.NextRadius+4830;
    bool Armed=S.Bag.Slots[0].Valid();
    if(B.Job==EBotOrder::Collect && !Armed && B.Travel && Time<B.MoveUntil) return false;
    B.ModeUntil=Time+Dice.FRandRange(1.38f,3.8f);
    if((S.Id%5==1 || S.Id%7==3) && !NeedRide && !S.Water) return false;
    float Low=MAX_flt;
    int32 Vehicle=-1;
    FVector Entry=P;
    for(const auto& V:Fleet.List)
    {
        if(!V.Vacant() || V.Condition()<.43f || Time-V.LastUsed<8.f) continue;
        float Range=FVector::Dist(V.Pos,P);
        if(Range>8620) continue;
        float Rate=V.Flying()?1.43f:V.Armored()?1.18f:V.Boat()?1.04f:.79f;
        float Reach=NeedRide?5027.f:(Armed?2730.f:1820.f);
        if(B.Sees) Reach=1280.f;
        if(S.Water && V.Boat()) Reach=5190;
        if(V.Quad() && !NeedRide && (!Armed || Range>1620 || B.Sees)) continue;
        if(V.Boat() && !S.Water && (!Armed || Range>2610)) continue;
        if(Range>Reach*Rate) continue;
        if(V.Flying() && Zone.Radius<12580.f) continue;
        if(V.Wing() && (!V.Grounded || V.WingState.HasFlown || Zone.Radius<28300.f)) continue;
        if(!NeedRide && !S.Water && V.Kind()==MotorJeep && (!Armed || Range>1570 || B.Sees)) continue;
        if(Range>1410.f && !Field.Sight(S.Eye(),V.Sight())) continue;
        float Desire=Range/Rate;
        if(V.Flying()) Desire-=1190;
        if(V.Boat() && S.Water) Desire-=1840;
        if(V.Kind()==MotorJeep && NeedRide) Desire-=318;
        if(V.Quad() && NeedRide) Desire-=695;
        if(Desire>Low) continue;
        if(!NeedRide && !S.Water && Dice.FRand()>.15f+B.Nerve*.39f) continue;
        bool Taken=false;
        for(auto& Op:Troops)
        {
            if(Op.Id==S.Id || Op.Dead || Op.Brain.Job!=EBotOrder::Board || Op.Brain.Motor!=V.Id) continue;
            if(FVector::Dist2D(Op.Feet,V.Pos)<Range+400) { Taken=true;break; }
        }
        if(Taken) continue;
        FVector X=V.Axis(),Y=Right(X);
        float Path=MAX_flt;
        FVector Stand=P;
        for(int Side:{1,-1}) for(int H:{0,1,-1})
        {
            auto Approach=V.Pos+Y*(Side*(V.Data().Width+91))+X*(V.Wing()?(197+H*43):(H*153));
            Approach.Z=FMath::Max(-113.,Field.Floor(Approach,28,V.Pos.Z+140));
            float D=FVector::Dist2D(Approach,P);
            if(D>=Path || !Field.Room(Approach+Up(1),32,174)) continue;
            if(!Field.Sight(Approach+Up(Approach.Z<0?133:147),V.Sight())) continue;
            Path=D;
            Stand=Approach;
        }
        if(Path==MAX_flt) continue;
        Vehicle=V.Id;
        Entry=Stand;
        Low=Desire;
    }
    if(Vehicle<0) return false;
    B.Motor=Vehicle;
    Order(S,EBotOrder::Board,Entry,FVector::Dist2D(P,Entry)/403.f+5.23f);
    B.GoalRad=41;
    return true;
}

namespace Convoy
{
    // Test graduated arcs out to the stopping distance. Favor the road
    // but accept brush and the occasional breakable obstacle in heavy armor.
    static void Steer(FRaid& R,FFieldVehicle& V,FVector Destination)
    {
        auto& Nav=V.Pilot;
        const double Current=V.Rotation.Yaw;
        const auto& Hull=V.Data();
        auto Delta=Destination-V.Pos;
        const double Wanted=Delta.GetSafeNormal2D().Rotation().Yaw;
        float Best=-MAX_flt;
        float Course=Current,Allowance=0,Surface=0;
        bool Boat=V.Boat();
        float Horizon=FMath::Clamp(FMath::Abs(V.Speed)*1.76f+1710,2010,4950);
        const float Corrections[]={0,17,-17,33,-33,54,-54,79,-79,107,-107};
        for(float AngleDelta:Corrections)
        {
            float Heading=Current+AngleDelta;
            FVector Dir=East(Heading);
            float Road=0;
            float Free=0;
            double Last=V.Pos.Z;
            for(float Check=Hull.Length+81;Check<=Horizon;Check+=289)
            {
                auto Q=V.Pos+Dir*Check;
                float H=R.Island.Ground(Q);
                Q.Z=Boat?3:H;
                if(Boat)
                {
                    if(H>-68) break;
                }
                else
                {
                    if(H<-53 || FMath::Abs(H-Last)>(Free>0?147:268)) break;
                    if(R.Island.Normal(Q).Z<.78) break;
                    if(R.Island.Sample(Q).Road<321) Road+=1;
                }
                Last=H;
                if(!R.Field.Room(Q+Up(44),Hull.Width+25,Boat?98:142))
                {
                    if(!V.Armored() || Check>1820) break;
                    Road-=.87f;
                }
                Free=Check;
            }
            float Score=Free*.78f-FMath::Abs(Angle(Heading,Wanted))*14.5f-FMath::Abs(AngleDelta)*6.85f;
            Score-=FMath::Abs(Angle(Heading,Nav.Heading))*3.34f;
            Score+=Road*84.f;
            if(Score>Best)
            {
                Best=Score;
                Course=Heading;
                Allowance=Free;
                Surface=Road;
            }
        }
        Nav.Clearance=Allowance;
        float Cap=(Boat?.84f:.67f)+.19f*Ramp(1,9,Surface);
        Nav.TargetSpeed=Cap*Hull.Max*FMath::Lerp(.21f,1.f,Ramp(479,Horizon,Allowance));
        Nav.Heading=Course;
        if(Allowance<394 && R.Time>Nav.Reverse+.94f)
        {
            Nav.Reverse=R.Time+1.25f;
            Nav.ReverseTurn=Angle(Current,Wanted)>0?-1:1;
        }
    }

    // Plan a command in steering space. Candidate arcs account for axle
    // spacing, the yaw limit at speed, steering lag and the leading end
    // of the hull. A line from the center to the waypoint would clear
    // corners the vehicle cannot turn around.
    static void Wheels(FRaid& R,FFieldVehicle& V,FVector Destination)
    {
        auto& N=V.Pilot;
        const auto& Profile=V.Data();
        const auto& Land=R.Island;
        const bool Heavy=V.Armored(),Tank=V.Tank();
        const float Speed=FMath::Max(0.f,V.Speed);
        const float SpeedRatio=Speed/Profile.Max;
        const bool Street=Land.Sample(V.Pos).Road<339;
        const float Grip=Street?.974f:Heavy?.86f:.79f;
        const float Distance=FMath::Max(614.f,float(FVector::Dist2D(Destination,V.Pos)));
        const float Braking=Speed*Speed/(2.f*Profile.Brakes*Grip);
        const float LookAhead=FMath::Clamp(Braking+Speed*.66f+880,1680,3910);
        const float MaxYaw=Tank?42.f:Heavy?56.f:72.f;
        const float Omega=FMath::DegreesToRadians(MaxYaw*(1.f-SpeedRatio*.38f))*Grip;
        const float Limit=FMath::Min(Grip/(Tank?460.f:Heavy?988.f:484.f),Omega/FMath::Max(305.f,Speed));
        const auto Forward=V.Axis();
        const auto Side=Right(Forward);
        const float Yaw=V.Rotation.Yaw;
        const float Error=Angle(Yaw,(Destination-V.Pos).Rotation().Yaw);
        const float Turn=FMath::DegreesToRadians(FMath::Clamp(Error,-90.f,90.f));
        const float Drift=Speed*(Heavy?.239f:.205f);
        const float Needed=2.f*FMath::Sin(Turn)/FMath::Max(470.f,Distance-Drift*.55f);
        const float Wanted=FMath::Clamp(Needed/Limit,-1.f,1.f);
        const float Shaft=Profile.Length-Profile.Width;
        TArray<const FFieldVehicle*,TInlineAllocator<5>> Others;
        for(const auto& Other:R.Fleet.List)
        {
            if(Other.Id==V.Id || FVector::DistSquared2D(Other.Pos,V.Pos)>FMath::Square(LookAhead+1680)) continue;
            Others.Add(&Other);
        }
        auto Free=[&](FVector Point,float Height,float Clearance,float After)
        {
            if(!R.Field.Room(Point+Up(Heavy?54:41),Profile.Width+Clearance,Height)) return false;
            for(const auto* Other:Others)
            {
                auto Q=Point-(Other->Pos+Other->Velocity*(Other->Active()?FMath::Min(.49f,After):.0f));
                if(FMath::Abs(Q.Z)>215) continue;
                float W=Other->Data().Width;
                float Span=Other->Data().Length-W;
                const auto X=Other->Axis();
                Q-=X*FMath::Clamp(float(Q|X),-Span,Span);
                if(Q.SizeSquared2D()<FMath::Square(W+Profile.Width+Clearance)) return false;
            }
            return true;
        };
        float Steering=0,Allowance=0,Best=-MAX_flt,Paved=0;
        // Score the displacement of the arc, clearance beyond it and
        // road alignment independently. The nose leads the chassis.
        auto Arc=[&](float Control)
        {
            float Curve=Limit*Control;
            float Traveled=0,Asphalt=0,Steps=0,Previous=V.Pos.Z;
            FVector End=V.Pos,Axis=Forward;
            const float Interval=Heavy?199.f:164.f;
            const float Extend=FMath::Max(760.f,FMath::Min(LookAhead,Distance));
            const float IntervalStart=FMath::Lerp(107.f,Interval,Ramp(100,820,Speed));
            const float Decay=FMath::DegreesToRadians(V.YawRate)*FMath::Min(Speed*.00021f,.206f);
            float Heading=0;
            for(float Span=IntervalStart;Span<LookAhead+1.f;Span+=Interval)
            {
                float Margins=Span<376?4.f:13.f;
                const float Run=FMath::Clamp(Span-Drift,0.f,Extend);
                const float Delta=FMath::Clamp(Run*Curve+Decay*FMath::Min(1.f,Span/(Drift+3.f)),-1.88f,1.88f);
                float Sine,Cosine;
                FMath::SinCos(&Sine,&Cosine,Delta);
                const auto Dir=Forward*Cosine+Side*Sine;
                auto Target=End+(Axis+Dir)*(.5f*(Span-Traveled));
                FVector Probe=Target+Dir*Shaft;
                Probe.Z=Land.Ground(Probe);
                const float Rise=FMath::Abs(Probe.Z-Previous);
                if(Probe.Z< -37 || Rise>(Span-Traveled+(Traveled>0?0:Shaft))*(Heavy?.69f:.58f)+11) break;
                if(!Free(Probe,Heavy?186:137,Margins,Span/FMath::Max(Speed,692.f))) break;
                uint16 Rate=Land.Sample(Probe).Road;
                Asphalt+=1.f-Ramp(55,492,Rate);
                ++Steps;
                Heading=Delta;
                Axis=Dir;
                Previous=Probe.Z;
                End=Target;
                Traveled=Span;
            }
            float AngleLeft=FMath::Abs(Angle(Yaw+FMath::RadiansToDegrees(Heading),Yaw+Error));
            // Look past a corner even when the street beyond is obstructed.
            float Safety=FMath::Min(Traveled,Braking+.49f*Speed+502);
            float Score=Safety*1.94f+Traveled*.31f-AngleLeft*5.13f;
            Score-=FMath::Abs(Wanted-Control)*FMath::Lerp(360.f,493.f,Ramp(280,1860,Speed));
            Score-=FMath::Abs(Control-N.Wheel)*61.f;
            Score+=Asphalt*(Street?54.f:43.f);
            if(FMath::Abs(Error)>103 && FMath::Sign(Control)==FMath::Sign(Error)) Score+=213;
            if(Score<=Best) return;
            Best=Score;
            Steering=Control;
            Allowance=Traveled;
            Paved=Asphalt/FMath::Max(1.f,Steps);
        };
        Arc(Wanted);
        for(float Control:{0.f,.14f,-.14f,.38f,-.38f,.71f,-.71f,1.f,-1.f})
            if(FMath::Abs(Control-Wanted)>.073f) Arc(Control);
        const float Absolute=FMath::Abs(Error);
        bool Pivot=Heavy && Absolute>51 && Speed<388 && R.Time>N.LastPivot;
        float SafetySpeed=FMath::Sqrt(2.f*Profile.Brakes*Grip*FMath::Max(51.f,Allowance-127));
        SafetySpeed-=.29f*Profile.Brakes*Grip;
        float Cruise=Profile.Max*FMath::Lerp(.664f,.861f,Paved);
        const float CurveSpeed=FMath::Lerp(Cruise,Heavy?540.f:643.f,Ramp(4,64,Absolute));
        const float CornerSpeed=FMath::Lerp(Cruise,Heavy?648.f:767.f,Ramp(.22f,.95f,FMath::Abs(Steering)));
        N.TargetSpeed=FMath::Max(224.f,FMath::Min3(CurveSpeed,CornerSpeed,SafetySpeed));
        N.Clearance=Allowance;
        N.Heading=Yaw+FMath::Clamp(Error,-83.f,83.f);
        N.Wheel=Steering;
        if(Pivot && N.Reverse<R.Time)
        {
            N.TargetSpeed=0;
            N.Wheel=FMath::Sign(Error);
            return;
        }
        // Check the reverse arc separately so a parked truck or quay
        // behind this car doesn't become the second half of a deadlock.
        bool Reconsider=Allowance<202 && Speed<428 && R.Time>N.Reverse+.59f;
        if(!Reconsider && N.Recovery<R.Time) return;
        if(V.Speed>488 || N.Reverse>R.Time) return;
        float Room=0,Quality=-MAX_flt;
        float BestTurn=-FMath::Sign(Error);
        for(float K:{-1.f,-.62f,0.f,.62f,1.f})
        {
            float Available=0;
            FVector P=V.Pos;
            for(float L=89;L<=973;L+=125)
            {
                FVector X=East(Yaw-FMath::RadiansToDegrees(K*Limit*L));
                P-=X*(L-Available);
                FVector Q=P-X*Shaft;
                Q.Z=Land.Ground(Q);
                if(Q.Z< -32 || !Free(Q,Heavy?172:141,4,.9f)) break;
                Available=L;
            }
            float Alignment=FMath::Abs(Angle(Yaw-FMath::RadiansToDegrees(K*Limit*Available),Yaw+Error));
            float Score=Available-Alignment*5.4f+FMath::Abs(K)*107;
            if(FMath::Abs(Error)<14) Score+=K*N.Direction*130;
            if(Score<=Quality) continue;
            Quality=Score;
            BestTurn=K;
            Room=Available;
        }
        N.Recovery=0;
        if(Room<140 && N.Blocked==0)
        {
            if(Heavy) {N.TargetSpeed=1170;N.Wheel=0;}
            return;
        }
        N.Direction=BestTurn>0?1:-1;
        N.ReverseTurn=BestTurn;
        N.Reverse=R.Time+FMath::Clamp(.449f+Room/(Heavy?678.f:783.f),.63f,1.73f);
    }

    static FVector Landing(FRaid& R,FFieldVehicle& V)
    {
        auto& Zone=R.Zone;
        float Best=MAX_flt;
        FVector Goal=Zone.Next;
        FVector Center=V.Pos;
        for(auto& Point:R.Trails.Beaches)
        {
            float Sail=FVector::Dist2D(Center,Point);
            if(Sail>33700 || Sail<3370) continue;
            float Score=FVector::Dist2D(Point,Zone.Next)+.28f*Sail;
            if(Score>=Best) continue;
            bool Clear=true;
            FVector Axis=(Point-V.Pos).GetSafeNormal2D();
            for(float T=420;T<Sail-310;T+=540)
            {
                if(R.Island.Ground(Center+Axis*T)>-71){ Clear=false; break; }
            }
            if(Clear){Goal=Point;Best=Score;}
        }
        return Goal;
    }
}

void FRaid::Pilot(FTrooper& S,FFieldVehicle& V,float Dt)
{
    auto& B=S.Brain;
    auto& Nav=V.Pilot;
    auto& C=S.Input;
    C=FActions();
    if(Time>B.Perception)
    {
        Sense(S);
        B.Perception=Time+Dice.FRandRange(.112f,.234f);
    }
    if(V.Wing())
    {
        Sortie(S,V,Dt);
        return;
    }
    const bool Aerial=V.Flying(),Boat=V.Boat();
    bool Jeep=V.Kind()==MotorJeep;
    const bool Seen=B.Enemy>=0 && B.Sees;
    bool Recent=B.Enemy>=0 && Time-B.LastContact<4.2;
    bool InEarshot=Time-B.LastNoise<4.1 && B.Source>=0;
    float AgeHere=Time-V.LastUsed;
    float ToZone=FVector::Dist2D(V.Pos,Zone.Next)-Zone.NextRadius;
    bool Far=ToZone>0 && (Zone.Closing || Zone.End-Time<ToZone/710.f+15.f);
    bool AtRisk=FVector::Dist2D(V.Pos,Zone.Center)>Zone.Radius-1870.f;
    float Distance=FVector::Dist2D(V.Pos,Nav.Goal);
    bool NewGoal=Time>B.MoveUntil || Distance<(Aerial?2750:1010);
    bool Patrol=Boat && AgeHere<20 && !AtRisk && !Far && Island.Sites.IsValidIndex(V.Site);
    if(Boat && !Patrol && AgeHere>4 && Distance<1310) Nav.Halt=true;
    if(V.Condition()<.15f || AgeHere>Nav.Duration || Zone.Radius<(Aerial?5640:2910) ||
         (!V.Quad() && V.Belt().Loaded==0 && V.Belt().Spare==0 && !V.Belts[1-V.Weapon].Spare && !V.Belts[1-V.Weapon].Loaded))
        Nav.Halt=true;
    if(V.Quad() && AgeHere>3 && !Far && !AtRisk && (Seen || AgeHere>31 || (AgeHere>12 && Distance<1340)))
        Nav.Halt=true;
    if(Boat && Far && AgeHere>16) Nav.Halt=true;
    if(Nav.Halt)
    {
        C.Brake=true;
        C.Raise=Aerial?-1:0;
        if(Aerial || V.Velocity.Size2D()<856) C.Use=true;
        return;
    }
    if(Time>B.Decision || NewGoal)
    {
        B.Decision=Time+Dice.FRandRange(.37f,.71f);
        if(Patrol)
        {
            const auto& Port=Island.Sites[V.Site];
            auto Local=Port.ToLocal(V.Pos);
            float Side=Local.Y>0?1.f:-1.f;
            if(AgeHere<2.66f && Local.X<Port.ExtentX+2560)
            {
                Nav.Goal=Port.At(Port.ExtentX+4510,Side*1270);
                B.MoveUntil=Time+.5f;
            }
            else if(AgeHere<6.2f)
            {
                Nav.Goal=Port.At(Port.ExtentX+4960,B.Side*5740);
                B.MoveUntil=Time+1.f;
            }
            else
            {
                if(Distance<1360 || AgeHere<7.1) B.Side=Side;
                Nav.Goal=Port.At(Port.ExtentX+3040,-B.Side*4710.f);
                B.MoveUntil=Time+1.f;
            }
        }
        else if(Boat && NewGoal)
        {
            Nav.Goal=Convoy::Landing(*this,V);
            B.MoveUntil=Time+43.f;
        }
        else if(!Boat && ((Far || AtRisk) && FVector::Dist2D(Nav.Goal,Zone.Next)>.83f*Zone.NextRadius))
        {
            auto Delta=(V.Pos-Zone.Next).GetSafeNormal2D();
            Nav.Goal=Zone.Next+Delta*FMath::Max(0.f,Zone.NextRadius-17800.f);
            B.MoveUntil=Time+38.f;
            B.RepathAt=0;
        }
        else if(!Boat && (NewGoal || (InEarshot && !Recent && Time-B.LastChange>.62)))
        {
            if(InEarshot && !Recent)
            {
                Nav.Goal=B.Noise;
                B.LastChange=Time;
            }
            else
            {
                float Best=MAX_flt;
                FVector Goal=Zone.Next;
                for(auto& Area:Island.Sites)
                {
                    float Dist=FVector::Dist2D(V.Pos,Area.Center);
                    if(Dist<(Aerial?13200:7300) || FVector::Dist2D(Area.Center,Zone.Next)>Zone.NextRadius) continue;
                    float Score=Dist+Dice.FRandRange(0,Aerial?39700.f:21100.f);
                    if(!Area.Name.IsEmpty()) Score-=7000;
                    if(Score<Best){ Best=Score; Goal=Area.Center; }
                }
                Nav.Goal=Island.Snap(Goal+East(Dice.FRandRange(-174,180))*Dice.FRandRange(1530,4570));
            }
            B.RepathAt=0;
            B.MoveUntil=Time+Dice.FRandRange(19.f,38.f);
        }
    }

    FVector Destination=Nav.Goal;
    if(!AtRisk && Recent && !Boat)
    {
        float Offset=Aerial?10730.f:V.Armored()?2750.f:1760.f;
        FVector Target=B.LastKnown;
        FVector Away=(V.Pos-Target).GetSafeNormal2D();
        Destination=Target+Away*Offset+Right(Away)*(Aerial?4800.f:1270.f)*B.Side;
    }
    float Want=(Destination-V.Pos).GetSafeNormal2D().Rotation().Yaw;
    if(Aerial)
    {
        if(Time>Nav.NextSteer)
        {
            Nav.NextSteer=Time+.17f;
            float Level=V.Ground;
            FVector Axis=V.Velocity.GetSafeNormal2D();
            if(Axis.IsNearlyZero()) Axis=V.Axis();
            for(float Span:{0.f,1130.f,2820.f,4560.f,7020.f})
            {
                FVector Ahead=V.Pos+Axis*Span;
                Level=FMath::Max(Level,Island.Ground(Ahead));
                Level=FMath::Max(Level,float(Field.Floor(Ahead,410,Level+3890)));
            }
            Nav.Clearance=FMath::Min(24600.f,Nav.Height+Level);
        }
        C.Raise=FMath::Clamp((Nav.Clearance-float(V.Pos.Z)-V.Vertical*.36f)/1260.f,-.87f,1.f);
        if(V.Height>1450.f)
        {
            FVector Heading=(Destination-V.Pos).GetSafeNormal2D();
            float ApproachSpeed=FMath::Clamp(float(FVector::Dist2D(V.Pos,Destination))*.000129f,.21f,.88f);
            float Lateral=Heading|Right(V.Axis());
            C.Along=(Heading|V.Axis())*ApproachSpeed;
            C.Across=Lateral*ApproachSpeed;
            if(Recent && !AtRisk)
            {
                C.Along=FMath::Clamp((B.Range-11600.f)*.000158f-V.Speed*.00016f,-.89f,.86f);
                C.Across=B.Side*.68f;
            }
        }
    }
    else
    {
        // Stops for fire control and waiting in ambush are deliberate.
        // Once the target is gone, leave the gunner station without
        // counting the time on the gun as a failed recovery.
        const bool Mount=Jeep && Recent && !AtRisk && (Seen || Time-B.LastContact<1.38f) &&
                         (V.Condition()>.28f || B.Range<2900);
        const bool Busy=Mount || V.State.Gunner || (Seen && !AtRisk && !Boat && !V.Quad() && B.Range<9300);
        if(Busy)
        {
            Nav.Check=Time+2.21f;
            Nav.Previous=V.Pos;
            Nav.Blocked=0;
            if(Jeep && V.State.Gunner)
            {
                Nav.Reverse=0;
                Nav.Recovery=0;
                Nav.NextSteer=Time+.063f;
                B.RepathAt=0;
            }
        }
        if(Time>Nav.Check)
        {
            Nav.Check=Time+2.39f;
            float Movement=FVector::Dist2D(V.Pos,Nav.Previous);
            Nav.Previous=V.Pos;
            if(!Seen && Movement<345)
            {
                ++Nav.Blocked; ++Nav.BlockTries;
                if(Boat)
                {
                    Nav.ReverseTurn=Dice.FRand()<.5f?1.f:-1.f;
                    Nav.Reverse=Time+Dice.FRandRange(1.48f,1.98f);
                }
                else
                {
                    Nav.Recovery=Time+.41f;
                    Nav.LastPivot=Time+1.93f;
                    Nav.Direction=Nav.Direction>0?-1:1;
                }
                B.RepathAt=0;
                if(Nav.Blocked>=3) Nav.Halt=true;
            }
            else Nav.Blocked=FMath::Max(0,Nav.Blocked-1);
        }
        if(Time>Nav.NextSteer)
        {
            if(Boat && Recent && !AtRisk)
            {
                auto Line=(B.Target-V.Pos).GetSafeNormal2D();
                Destination=V.Pos+Line*4140;
            }
            Nav.NextSteer=Time+(Boat?Dice.FRandRange(.146f,.219f):Dice.FRandRange(.096f,.137f));
            if((!Recent || AtRisk) && !Boat && Distance>2150)
            {
                if(B.RepathAt<Time)
                {
                    Trails.Wheels(V.Pos,Nav.Goal,B.Route);
                    B.RepathAt=Time+(B.Route.Num()<6?1.44f:Dice.FRandRange(8.7f,12.4f));
                    B.RouteNode=0;
                }
                // Follow the path from the closest forward station and aim
                // far enough through each bend to avoid corner oscillation.
                int First=B.RouteNode;
                float Nearest=MAX_flt;
                for(int I=First;I<FMath::Min(First+38,B.Route.Num());++I)
                {
                    float Gap=FVector::DistSquared2D(V.Pos,B.Route[I]);
                    if(Gap<Nearest){Nearest=Gap; B.RouteNode=I;}
                }
                float Range=FMath::Clamp(868.f+V.Speed*.67f,812.f,2370.f);
                if(V.Armored()) Range+=251;
                for(int I=B.RouteNode;I<B.Route.Num();++I)
                {
                    Destination=B.Route[I];
                    float Gap=FVector::Dist2D(V.Pos,Destination);
                    if(Gap>Range) break;
                }
                if(Time>Nav.Reconsider &&
                   (Nearest>2040*2040 || B.RouteNode+9>=B.Route.Num()))
                {
                    Nav.Reconsider=Time+1.86f;
                    B.RepathAt=FMath::Min(B.RepathAt,Time+.137f);
                }
            }
            if(Boat) Convoy::Steer(*this,V,Destination);
            else Convoy::Wheels(*this,V,Destination);
        }
        float TurnError=Angle(V.Rotation.Yaw,Nav.Heading);
        C.Across=Boat?FMath::Clamp(TurnError*.048f,-1.f,1.f):Nav.Wheel;
        float Desired=Boat?Nav.TargetSpeed*(1.f-.61f*Ramp(16,87,FMath::Abs(TurnError))):Nav.TargetSpeed;
        if(Seen && !AtRisk && B.Range<9100)
            Desired*=V.Armored() || Boat?.34f:.04f;
        C.Along=FMath::Clamp(Desired/V.Data().Max+FMath::Clamp((Desired-V.Speed)/861.f,-.39f,.64f),0.f,1.f);
        C.Brake=V.Speed>Desired+324;
        if(Desired<1 && !Boat) C.Along=0;
        if(Mount)
        {
            C.Along=0;
            C.Brake=true;
            if(!V.State.Gunner && FMath::Abs(V.Speed)<534 && V.Wait<=0) C.Slot=1;
        }
        else if(Jeep && V.State.Gunner) C.Slot=0;
        if(Nav.Reverse>Time && (!Recent || AtRisk) && !Mount)
        {
            C.Across=Nav.ReverseTurn;
            C.Brake=false;
            C.Along=-.93f;
        }
        Want=Nav.Heading;
    }

    const float Skill=B.Skill;
    if(V.Quad())
    {
        C.Sprint=Far && FMath::Abs(C.Across)<.4f;
        S.Facing.Yaw=Turn(S.Facing.Yaw,Want,Dt*167);
        S.Facing.Pitch=Approach(S.Facing.Pitch,V.Rotation.Pitch-5.f,4,Dt);
        S.Facing.Normalize();
        return;
    }
    if(Seen)
    {
        bool Armor=Troops[B.Enemy].Vehicle>=0;
        float Range=B.Range;
        if(V.Data().Second>=0)
        {
            int32 Slot=(V.Armored() || V.Jet())?int32(Range<2240 || (!Armor && Range<6400)):int32(Armor || (Range>7480 && Range<21500));
            if(V.Tank() && !Armor && Range<8920) Slot=1;
            if(!V.Belts[Slot].Loaded || V.Belts[Slot].Refit>0) Slot=1-Slot;
            if(Slot!=V.Weapon && V.Belts[Slot].Loaded && V.Wait<.016f) C.Slot=Slot;
        }
        const int Gun=V.Belt().Kind;
        const bool Heavy=BWGun::Heavy(Gun);
        const auto& Data=RoundsFor(Gun);
        const auto Socket=FleetPose(V.State);
        FVector EyePoint=V.World(V.RemoteSight?Socket.Optic:Socket.Eye);
        const float Duration=Range/(Data.Velocity*.96f);
        FVector Estimate=B.Target+B.SeenVelocity*FMath::Min(.49f,Duration*(.51f+.48f*Skill)+.65f*(Time-B.LastContact));
        Estimate+=Up(.5f*Data.Drop*Duration*Duration);
        if(Heavy && !Armor) Estimate.Z-=76;
        if(Time>B.Focus)
        {
            B.Focus=Time+Dice.FRandRange(.22f,.48f);
            B.BiasYaw=Dice.FRandRange(-1,1);
            B.BiasPitch=Dice.FRandRange(-.91f,.86f);
        }
        float Error=(Armor?.78f:1.04f)*FMath::Lerp(1.57f,.54f,Skill);
        Error*=1.f+.29f*V.Slip+.25f*Ramp(333,2450,FMath::Abs(V.Speed));
        FRotator Aim=(Estimate-EyePoint).Rotation();
        Aim.Yaw+=Error*(B.BiasYaw+FMath::Sin(Time*2.7+S.Id)*.51);
        Aim.Pitch+=Error*(B.BiasPitch+FMath::Sin(Time*3.4)*.68);
        S.Facing.Yaw=Turn(S.Facing.Yaw,Aim.Yaw,Dt*(97+71*Skill));
        S.Facing.Pitch=Turn(S.Facing.Pitch,Aim.Pitch,Dt*87);
        double Gap=V.Forward()|Aim.Vector();
        bool FarEnough=!Heavy || Range>1210.f;
        if(V.CanFire() && FarEnough && Time>=B.React && Gap>(Heavy?.9994:.9985))
        {
            if(B.Rest<=Time && Time>=B.Burst)
            {
                B.Burst=Time+Data.Cadence*(Heavy?1.32f:Dice.FRandRange(3.21f,7.19f));
                B.Rest=B.Burst+Dice.FRandRange(.43f,1.07f);
            }
            if(Time<B.Burst) C.Fire=true;
        }
    }
    else
    {
        if(!Aerial && (InEarshot || Recent)) Want=((Recent?B.LastKnown:B.Noise)-V.Pos).Rotation().Yaw;
        else if(Patrol)
        {
            auto Scan=(Island.Sites[V.Site].Center-V.Pos).Rotation();
            Want=V.Rotation.Yaw+FMath::Clamp(Angle(V.Rotation.Yaw,Scan.Yaw),-71.f,71.f);
        }
        else if(!Aerial && V.Armored()) Want+=54*FMath::Sin(1.23f*Time+S.Id);
        S.Facing.Yaw=Turn(S.Facing.Yaw,Want,Dt*132);
        S.Facing.Pitch=Approach(S.Facing.Pitch,Aerial?-16.f:-3.f,1.8f,Dt);
        if(V.Belt().Loaded<V.Belt().Capacity*.31f && !Recent) C.Reload=true;
    }
    S.Facing.Normalize();
}
