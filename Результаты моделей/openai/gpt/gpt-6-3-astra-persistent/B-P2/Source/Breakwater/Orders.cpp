#include "Raid.h"
using namespace BW;

void FRaid::Order(FTrooper& S,EBotOrder Job,FVector Point,float Duration)
{
    auto& B=S.Brain;
    Point.X=FMath::Clamp(Point.X,-111500.,111500.);
    Point.Y=FMath::Clamp(Point.Y,-111500.,111500.);
    if(FVector::DistSquared(B.Goal,Point)>FMath::Square(Job==B.Job?275.:93.))
    {
        B.Route.Reset();
        B.Path.Reset();
        B.RouteNode=B.Node=0;
        B.RepathAt=B.Replan=0;
        B.Retries=0;
    }
    B.Goal=Point;
    B.Job=Job;
    B.MoveUntil=Time+Duration;
    B.GoalRad=Job==EBotOrder::Collect?99:(Job==EBotOrder::Shelter?47:(Job==EBotOrder::Engage?55:114));
    B.Sprint=Job==EBotOrder::Move || Job==EBotOrder::Evade || Job==EBotOrder::Collect || Job==EBotOrder::Board || Job==EBotOrder::Hunt;
    B.Travel=true;
    B.TakingCover=Job==EBotOrder::Shelter;
}

bool FRaid::Shelter(FTrooper& S,FVector Threat,bool Retreat)
{
    FBrain& B=S.Brain;
    double Low=MAX_dbl;
    FVector Best=FVector::ZeroVector;
    const FVector P=S.Feet;
    TArray<int32> Nearby;
    Field.Gather(P+Up(93),Retreat?1260.f:945.f,Nearby);
    int Considered=0;
    for(int Id:Nearby)
    {
        const auto& Feature=Field.Pieces[Id];
        if(!Feature.Count || Feature.Type==EStuff::Shrub || Feature.Type==EStuff::Fuel || Feature.Type==EStuff::Glass) continue;
        for(int J=0;J<Feature.Count;++J)
        {
            const auto& Shape=Field.Barriers[Feature.First+J];
            if(Shape.Center.Z+Shape.Half.Z<P.Z+78 || Shape.Center.Z-Shape.Half.Z>P.Z+97 ||
                Shape.Half.Size2D()>539 || Shape.Half.Size2D()<21) continue;
            FVector Away=(Shape.Center-Threat).GetSafeNormal2D();
            FVector Shoulder=Right(Away);
            auto Local=Shape.Unrotate(Away);
            double Depth=FMath::Abs(Local.X)*Shape.Half.X+FMath::Abs(Local.Y)*Shape.Half.Y;
            double Span=FMath::Abs(Local.X)*Shape.Half.Y+FMath::Abs(Local.Y)*Shape.Half.X;
            if(Depth>359) continue;
            FVector Point=Shape.Center+Away*(Depth+59)+Shoulder*FMath::Clamp((P-Shape.Center)|Shoulder,-Span*.8,Span*.8);
            float Range=FVector::Dist2D(P,Point);
            if(Range>1510 || Range>Low*1.72+300) continue;
            Point.Z=Field.Floor(Point,32,P.Z+137);
            if(FMath::Abs(Point.Z-P.Z)>138 || !Field.Room(Point+Up(1),32,174)) continue;
            FVector EyePoint=Point+Up(117);
            if(!Obscured(Threat,EyePoint) && Field.Sight(Threat,EyePoint)) continue;
            bool FullCover=!Field.Sight(Threat,Point+Up(159));
            float AngleFit=Away|(Point-P).GetSafeNormal2D();
            float Score=Range-(Retreat?AngleFit*308.f:0);
            if(FullCover!=Retreat) Score+=217.f;
            if(!Field.Sight(S.Eye(),Point+Up(107))) Score+=381.f;
            if(Score<Low)
            {
                Low=Score;
                Best=Point;
            }
            if(++Considered>=10) break;
        }
        if(Considered>=10) break;
    }
    B.NextStep=Time+Dice.FRandRange(1.17f,2.4f);
    if(Low==MAX_dbl) return false;
    B.Cover=Best;
    Order(S,EBotOrder::Shelter,Best,Retreat?Dice.FRandRange(3.2f,4.6f):Dice.FRandRange(1.36f,2.09f));
    ++B.Escapes;
    return true;
}

void FRaid::Decide(FTrooper& S)
{
    auto& B=S.Brain;
    const auto& Pack=S.Bag;
    const auto& Mag=Pack.Hand();
    const auto& Gun=S.Handling;
    const FVector P=S.Feet;
    B.Decision=Time+Dice.FRandRange(.185f,.366f);
    if(S.Downed)
    {
        B.Job=EBotOrder::Down;
        B.Travel=false;
        return;
    }
    // A thrown grenade interrupts every other decision.
    for(const auto& Shot:Combat.Shots)
    {
        if(Shot.Kind!=BWGun::Frag || Shot.Smoke || Shot.Life<.41f || Time<B.EvadeUntil) continue;
        const FVector Future=Shot.Bounces<6?Shot.Pos+Shot.Velocity*.19:Shot.Pos;
        if(FVector::DistSquared(Future,P)>721*721) continue;
        // A sharp first bounce can be heard behind the operator. An
        // airborne grenade must be in view, with reaction time for surprise.
        if(!Shot.Bounces && (East(S.Facing.Yaw)|(Shot.Pos-P).GetSafeNormal2D())<.24) continue;
        if(Shot.Life<.57f+(.93f-B.Skill)*.81f) continue;
        if(Obscured(S.Eye(),Shot.Pos+Up(14)) || !Field.Sight(S.Eye(),Shot.Pos+Up(14))) continue;
        ++Combat.FragEvaded;
        FVector Escape=Island.Snap(P+(P-Future).GetSafeNormal2D()*917);
        Order(S,EBotOrder::Evade,Escape,1.32f);
        B.EvadeUntil=Time+.73f;
        return;
    }
    if(Time<B.EvadeUntil) return;
    if(SeekVehicle(S)) return;
    bool HasRifle=Pack.Slots[0].Valid();
    bool Full=HasRifle && Pack.Slots[1].Key!=3;
    int32 Available=Mag.Rounds+Pack.Ammo[RoundsFor(Mag.Key).Supply];
    bool Bare=!HasRifle || Available<4;
    bool Armed=HasRifle && Mag.Key!=3 && Available>0;
    bool Expired=Time>B.MoveUntil || (!B.Travel && Time>B.Hold);
    bool Emergency=FVector::Dist2D(P,Zone.Center)+346>Zone.Radius;
    float ToSafety=FVector::Dist2D(P,Zone.Next)-Zone.NextRadius;
    float TravelTime=(ToSafety+2140)/425.f;
    float Slack=Zone.End-Time-TravelTime;
    bool Shift=ToSafety> -1271.f && (Slack<16+25*(1.f-B.Nerve) || (Zone.Closing && ToSafety>0));
    bool Under=Time-S.LastWound<1.53f || S.Suppress>.37f;
    const bool Recent=B.Enemy>=0 && Time-B.LastContact<4.2f;
    const bool Seen=B.Sees && B.Enemy>=0;
    const bool Danger=Recent || Under || (Time-B.LastNoise<2.f && FVector::Dist2D(P,B.Noise)<3160);
    const bool Immediate=Seen && B.Range<1430 && !S.Water;
    if(S.Ready() && Pack.Radio>0 && S.Brain.Mature && Time>Air.NextBot &&
        !Danger && !Bare && !Emergency && !Shift && Gun.Free() && Time-S.LastRecon>43.f &&
        Time>B.Arrived+9.5f && Time-S.LastWound>5.5f && Zone.Radius>5500)
    {
        S.Input.Radio=true;
        Air.NextBot=Time+Air.Weather.FRandRange(28,48);
        return;
    }
    if(!S.Water && (Emergency || (Shift && !Immediate && (!Seen || Slack<7))) && (!Immediate || S.HP<41 || B.Range>690))
    {
        if(B.Job==EBotOrder::Move && FVector::Dist2D(B.Goal,Zone.Next)<Zone.NextRadius*.97f && !Expired) return;
        FVector Delta=(P-Zone.Next).GetSafeNormal2D();
        float R=FMath::Min(Zone.NextRadius*.75f,FMath::Max(0.f,Zone.NextRadius-4431.f));
        FVector Target=Zone.Next+Delta*R;
        float Scatter=FMath::Min(5475.f,Zone.NextRadius*.24f);
        Target+=Right(Delta)*Dice.FRandRange(-1,1)*Scatter;
        if(Island.Ground(Target)<100) Target=Zone.Next;
        Order(S,EBotOrder::Move,Island.Snap(Target),24.f);
        return;
    }
    if(S.Water)
    {
        if(B.Job==EBotOrder::Move && Time<B.LastSwim+24 && !Expired && B.Beach==B.Goal) return;
        float Best=MAX_flt;
        FVector Goal=Island.Snap(Zone.Next);
        for(const auto& Q:Trails.Beaches)
        {
            float Distance=FVector::Dist2D(P,Q);
            if(Distance>Best+7000) continue;
            float Score=Distance+FVector::Dist2D(Q,Zone.Next)*.31f;
            if(FVector::DistSquared2D(Q,B.Stranded)<1600*1600) Score+=7300;
            if(Score>=Best) continue;
            // Do not prefer a landing approached from behind a headland.
            auto Direction=(P-Q).GetSafeNormal2D();
            for(float D=300;D<FMath::Min(5700.f,Distance);D+=419)
            {
                if(Island.Ground(Q+Direction*D)>40) {Score+=2150;break;}
            }
            if(Score<Best){ Best=Score; Goal=Q; }
        }
        B.LastSwim=Time;
        B.Beach=Goal;
        Order(S,EBotOrder::Move,Goal,24);
        return;
    }
    // At arm's reach, acquire stores while moving. Never chase discarded
    // sidearms in a cycle after looting the stronger weapon.
    if(!Immediate && Gun.Free() && (Time>B.WantLoot || Bare))
    {
        int32 Store=ChooseStore(S);
        if(Store>=0)
        {
            const auto& Item=Stock.Items[Store];
            bool Take=!Full || Bare || !Item.Display.Valid() || Pack.Key()==Item.Display.Key || Stock.Items[Store].Type==EItem::Rucksack;
            if(Item.Shipment>=0 && !Item.Open) Take=true;
            Take|=Pack.Slots[1].Key==Item.Display.Key || (Pack.Key()==3 && Item.Display.Key!=3);
            if(Take)
            {
                Salvage(S,Store);
                ++B.Used;
                B.WantLoot=Time+1.52f;
                B.Supply=-1;
                B.MoveUntil=0;
                B.Decision=Time+.26f;
                B.Travel=false;
                return;
            }
        }
    }
    if(B.Job==EBotOrder::Shelter && Time<B.MoveUntil && (!Seen || B.Range>961))
    {
        if(FVector::Dist2D(B.Goal,P)<72) B.Travel=false;
        if(!Seen || Time<B.MoveUntil-.74f) return;
    }
    if(Seen || (Recent && Time-B.LastContact<.49f))
    {
        bool Hurt=S.HP<43 || (!Mag.Rounds && Gun.Action==EManipulation::Reload);
        if((Hurt || Under || (B.Nerve<.44f && B.Range>3100)) && Time>B.NextStep && B.Range>995)
        {
            if(Shelter(S,B.Target,Hurt || Under)) return;
        }
        if(B.Job==EBotOrder::Engage && !Expired && Time<B.NextSlide) return;
        if(B.Job==EBotOrder::Flank && Time<B.MoveUntil && B.Range>2050 && B.Travel) return;
        if(B.Range>6550 && (!Armed || B.Nerve>.57f))
        {
            FVector Delta=(B.LastKnown-P).GetSafeNormal2D();
            FVector Q=P+Delta*FMath::Min(3970.f,B.Range*.51f)+Right(Delta)*(B.Side*1760);
            Order(S,EBotOrder::Flank,Island.Snap(Q),4.4f);
            ++B.Flanks;
            return;
        }
        const float Duration=Dice.FRandRange(.61f,1.78f);
        B.NextSlide=Time+Duration;
        if(Dice.FRand()<.66f) B.Side*=-1;
        const FVector Direction=(B.LastKnown-P).GetSafeNormal2D();
        FVector Goal=P;
        bool StaticShot=B.Range>2200 && (Dice.FRand()<.22f || Mag.Key==1 || Mag.Key==BWGun::Bolt);
        if(!StaticShot)
        {
            float Advance=B.Range<883?-217.f:(B.Range<3650?Dice.FRandRange(-126.f,306.f):363.f);
            FVector To=P+Right(Direction)*(B.Side*Dice.FRandRange(221,482))+Direction*Advance;
            To.Z=Field.Floor(To,31,P.Z+98);
            if(FMath::Abs(To.Z-P.Z)<155 && Field.Room(To+Up(2),31,173) && !Obscured(To+Up(157),B.Target) && Field.Sight(To+Up(157),B.Target)) Goal=To;
        }
        Order(S,EBotOrder::Engage,Goal,Duration);
        if(Goal==P){ B.Travel=false; B.Hold=B.NextSlide; }
        return;
    }
    if(Recent && (Armed || B.Nerve>.46f))
    {
        if((B.Job==EBotOrder::Flank || B.Job==EBotOrder::Hunt) && !Expired) return;
        if(Time-B.LastContact<1.86 && B.Range>1580)
        {
            FVector Lead=(B.LastKnown-P).GetSafeNormal2D();
            FVector Point=P+Lead*FMath::Min(B.Range*.49f,2060.f)+Right(Lead)*(B.Side*Dice.FRandRange(675,1510));
            Order(S,EBotOrder::Flank,Island.Snap(Point),3.28f);
            ++B.Flanks;
        }
        else Order(S,EBotOrder::Hunt,B.LastKnown,4.14f);
        return;
    }
    if(B.Job==EBotOrder::Collect && !Expired && Stock.Items.IsValidIndex(B.Supply) && !Stock.Items[B.Supply].Open && !Stock.Items[B.Supply].Empty)
        return;

    if(B.Job==EBotOrder::Collect && Expired && B.Supply>=0)
    {
        B.Rejected=B.Supply;
        B.Supply=-1;
        B.Path.Reset();
    }

    // The smoke column is public. Operators who have time before the next
    // shift can compete for it even if they already have a service rifle.
    if(!Danger && !Shift && Time>B.IgnoreLoot && Gun.Free())
    {
        for(const auto& Package:Air.Cargo)
        {
            if(Package.GroundAt<0 || Package.OpenAt>0 || Package.Supply==B.Rejected) continue;
            if(FVector::Dist2D(Package.Position,Zone.Center)>Zone.Radius-590) continue;
            float Trip=FVector::Dist2D(P,Package.Position);
            float Limit=Bare?32700:7900+18700*B.Nerve;
            if(Trip>Limit) continue;
            B.Supply=Package.Supply;
            Order(S,EBotOrder::Collect,Package.Position+East(Package.Heading)*152,FMath::Clamp(Trip/350.f+6.f,6.f,48.f));
            return;
        }
    }

    // Known supply districts are investigated in order of distance. Floors
    // above ground are an option when the lower cache has already been taken.
    if((Bare || !Full || (Pack.Armor<1 && S.Shield<45) || (S.HP<61 && !Pack.Kits)) && Time>B.IgnoreLoot && (!Danger || Bare))
    {
        float Best=Bare?35700:(!Full?7230:3680);
        int Pick=-1;
        for(int I=0;I<Stock.Items.Num();++I)
        {
            const auto& Item=Stock.Items[I];
            if(Item.Empty || Item.Open || Item.Landing || I==B.Rejected) continue;
            if(Bare && (!Item.Display.Valid() || Item.Display.Key==3)) continue;
            if(Full && Item.Display.Valid() && !Bare && Item.Display.Key!=Pack.Slots[0].Key && Item.Display.Key!=Pack.Slots[1].Key) continue;
            if(FVector::DistSquared2D(Item.Point,Zone.Center)>Zone.Radius*Zone.Radius) continue;
            float Range=FVector::Dist(P,Item.Point);
            if(Range>Best+1350) continue;
            float Score=Range;
            bool Upper=Item.Point.Z-Island.Ground(Item.Point)>242;
            if(Upper && FMath::Abs(Item.Point.Z-P.Z)>176) Score+=1021;
            if(Item.Military && Item.Display.Key!=4) Score-=352;
            if(Bare && Item.Display.Key==4) Score+=643;
            if(Item.Plates>0 && !Pack.Armor) Score-=122;
            if(Range<108 && Time-B.LastPath>1.8) continue;
            if(Score<Best)
            {
                for(const auto& Other:Troops)
                    if(!Other.Dead && Other.Id!=S.Id && Other.Brain.Supply==I && Other.Brain.Job==EBotOrder::Collect) Score+=918;
                if(Score>=Best) continue;
                Best=Score;
                Pick=I;
            }
        }
        if(Pick>=0)
        {
            B.Supply=Pick;
            Order(S,EBotOrder::Collect,Stock.Items[Pick].Point,FMath::Clamp(Best/327.f+6.84f,6.f,68.f));
            return;
        }
        B.IgnoreLoot=Time+Dice.FRandRange(.85f,2.12f);
    }
    if(B.AlertUntil>Time && Time-B.LastNoise<4.72f && (B.Nerve>.23f || Under))
    {
        if(B.Job==EBotOrder::Hunt && !Expired && FVector::Dist2D(B.Goal,B.Noise)<2857) return;
        if(FVector::Dist2D(B.Noise,P)<30100)
        {
            FVector Spot=B.Noise+East(Dice.FRandRange(-180,180))*Dice.FRandRange(190,1225);
            if(FVector::Dist2D(Spot,Zone.Center)<Zone.Radius && Island.Ground(Spot)>-76)
            {
                Order(S,EBotOrder::Hunt,Island.Snap(Spot),16.f);
                return;
            }
        }
    }
    if((B.Job==EBotOrder::Search || B.Job==EBotOrder::Move || B.Job==EBotOrder::Hunt || B.Job==EBotOrder::Defend) && !Expired) return;
    float Span=FMath::Min(18400.f,Zone.NextRadius*.98f);
    if(Zone.NextRadius<440) Span=498;
    bool Guard=FVector::Dist2D(P,Zone.Next)<Zone.NextRadius*.8f && Dice.FRand()<.19f*(1.f-B.Nerve) && !Danger;
    if(Guard)
    {
        Order(S,EBotOrder::Defend,P,Dice.FRandRange(1.9f,5.2f));
        B.Travel=false;
        B.Hold=B.MoveUntil;
        return;
    }
    FVector Target=Zone.Next;
    float Best=MAX_flt;
    for(int I=0;I<15;++I)
    {
        bool Homeward=ToSafety>0 || Zone.NextRadius<9400;
        FVector Point=Homeward?Zone.Next:P;
        Point+=East(Dice.FRandRange(-180,180))*Span*Dice.FRandRange(.14f,.97f);
        Point=Island.Snap(Point);
        if(Point.Z<30 || Island.Normal(Point).Z<.71f) continue;
        const auto& Base=Island.Sites[Island.Nearest(Point,false)];
        float Proximity=FVector::Dist2D(Point,Base.Center);
        float Score=Dice.FRandRange(100,5320)+FVector::Dist2D(P,Point)*.31f+Proximity*.26f;
        if(FVector::Dist2D(Point,P)<1270 && Zone.NextRadius>4870) Score+=3110;
        if(FVector::Dist2D(Point,Zone.Next)>Zone.NextRadius) Score+=28000;
        if(Score<Best){ Best=Score; Target=Point; }
    }
    if(Best==MAX_flt) Target=Island.Snap(Zone.Next);
    Order(S,ToSafety>0?EBotOrder::Move:EBotOrder::Search,Target,Dice.FRandRange(12.5f,28.5f));
}
