#include "Raid.h"
#include "District.h"
#include "Kismet/GameplayStatics.h"

void FRaid::SetupRange()
{
    const FPlan P(Island.Sites[6]);
    Ship.Aboard=0;
    for(auto& S:Troops)
    {
        S.Drop=EDescent::Ground;
        S.Grounded=true;
        S.Facing=FRotator(-29,P.Angle,0);
        S.Feet=P.At(-3500,0);
        if(S.Id==1)
        {
            S.Feet=P.At(-1910,15);
            S.Facing=FRotator(-1,P.Angle+180,0);
            S.Bag.Slots[0].Issue(0);
            S.Bag.Current=0;
        }
        else if(S.Id>1) S.Feet=P.At(S.Id*371-420,13954);
    }
    auto& Box=Stock.Items.AddDefaulted_GetRef();
    Box.Point=P.At(-3327,9,1);
    Box.Yaw=P.Angle-90;
    Box.Type=EItem::Crate;
    Box.Display.Issue(0);
    Box.Ammo[1]=80;
    Box.Ammo[3]=3;
    Box.Plates=2;
    Box.Grenades=2;
    Player().Bag.Slots[1].Issue(4);
}
void FRaid::RangeInput(float Dt)
{
    auto& S=Player();
    auto& A=S.Input;
    const auto& T=Island.Sites[6];
    A=FActions();
    int32 FrameId=TestFrame;
    if(Test==TEXT("Support")) { SupportTest(FrameId); return; }
    if(Test==TEXT("Stance"))
    {
        const int K=TestFrame;
        auto& Partner=Troops[1];
        auto& Motion=S.Posture;
        auto& B=Partner.Input;
        B=FActions();
        if(!K)
        {
            S.Bag.Slots[0].Issue(BWGun::Carbine);
            S.Bag.Current=0;
            S.Feet=T.At(-3861,-29);
            Partner.Feet=T.At(-1680,20);
        }
        S.Facing=FRotator(-5.3f,T.Heading,0);
        A.Sprint=K>=53 && K<83;
        A.Crouch=K>=83 && K<139;
        A.Along=K>=53 && K<94;
        B.Prone=K>=96 && K<285;
        B.Along=K>=127 && K<253;
        B.Aim=K>=143 && K<195;
        A.Prone=K>=139 && K<281;
        if(K>=167 && K<202) A.Along=1;
        if(K>=211 && K<237) S.Facing.Pitch=-82;
        if(K>=249 && K<277)
        {
            A.Aim=true;
            S.Facing=(Partner.Center()-S.Eye()).Rotation();
        }
        if(K>=288 && K<326) { A.Sprint=true;A.Along=1; }
        if(K>=326 && K<367)
        {
            A.Along=1;
            A.Crouch=true;
        }
        if(K==383)
        {
            S.Feet=T.At(-3217,0);
            Partner.Feet=T.At(-2120,-130);
            S.Motion=Partner.Motion=FVector::ZeroVector;
            Partner.Facing=FRotator(0,T.Heading+180,0);
        }
        if(K>=389 && K<412)
        {
            B.Along=1;
            B.Sprint=K<403;
            B.Crouch=K>=403;
        }
        if(K>=412 && K<449) B.Crouch=true;
        if(K>=449) B.Prone=true;
        if(K>=424 && K<449) S.Facing=(Partner.Center()-S.Eye()).Rotation();
        if(K>=457 && K<559)
        {
            S.Facing=(Partner.Center()-S.Eye()).Rotation();
            A.Aim=K>=484;
            A.Trigger=K==511;
            A.Fire=K>=511 && K<522;
        }
        if(K==559)
        {
            S.Feet=T.At(-2060,-613);
            S.Facing=FRotator(-7,T.Heading-90,0);
        }
        if(K>=560)
        {
            S.Facing=FRotator(-7,T.Heading-90,0);
            A.Along=1;
            A.Prone=true;
            if(K>=684 && K<748) S.Facing.Yaw+=float(K-684)*5;
        }
        if(K%12==0 || K==83 || K==93 || K==307 || K==513)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Stance %d flat %.2f stride %.2f slide %.3f speed %.0f reach %.1f eye %.1f clear %d dist %.1f target %.2f slide %.2f kills %d"),
            K,Motion.Prone,Motion.Stride,Motion.Slide,S.Motion.Size2D(),Motion.Reach,S.Height(),
            int(Field.Room(S.Eye()-BW::Up(6),6,12) && Island.Ground(S.Eye())<S.Eye().Z),FVector::Dist2D(S.Feet,Partner.Feet),
            Partner.Posture.Prone,Partner.Posture.Slide,S.KillCount);
        return;
    }
    if(Test==TEXT("Tern"))
    {
        const int K=TestFrame;
        if(!K)
        {
            S.Bag.Slots[0].Issue(BWGun::Carbine);
            S.Bag.Slots[0].Parts=BWFit::Light;
            S.Bag.Current=0;
        }
        S.Facing=FRotator(-5.3f,T.Heading+5.1f,0);
        A.NV=K==90 || K==284 || K==393;
        A.Lamp=K==191 || K==236 || K==322 || K==365;
        if((K>=150 && K<=178) || K>=408)
        {
            S.Facing=(Troops[1].Center()-S.Eye()).Rotation();
            A.Aim=true;
        }
        if((K>=192 && K<=236) || (K>=326 && K<=359)) S.Facing.Pitch=-23;
        if(K>=248 && K<=322) S.Facing.Yaw+=88.f;
        A.Trigger=K==428;
        A.Fire=K>=428 && K<=436;
        if(K%30==0 || K==109 || K==308 || K==401 || K==431)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Tern %d raised %.3f NVG %d flash %d exposure %.3f kills %d"),
                K,S.Visor,S.Vision,S.Bag.Hand().Illuminated,View->PostProcessSettings.AutoExposureBias,S.KillCount);
        return;
    }
    if(Test==TEXT("Kits"))
    {
        const int K=TestFrame;
        auto& M=S.Bag.Hand();
        if(!K)
        {
            Stock.Items.Last().Tools=7;
            S.Bag.Slots[1].Issue(BWGun::Sidearm);
            S.Bag.Ammo[0]=38;
        }
        S.Facing=FRotator(K<75?-31:-4.7,T.Heading+5.f,0);
        A.Use=K==73;
        A.Fit=K==99 || K==139 || K==207 || K==267;
        A.Trigger=K==119 || K==352 || K==485;
        A.Fire=K==119 || (K>=352 && K<=362) || K==485;
        if(K>=302 && K<368)
        {
            S.Facing=(Troops[1].Center()-S.Eye()).Rotation();
            A.Aim=true;
        }
        A.Camera=K==321 || K==391;
        A.Lamp=K==373 || K==441 || K==466;
        if(K>=377 && K<=478) S.Facing.Pitch=-23;
        if(K==493) A.Reload=true;
        if(K==595) StartFit(S,-1);
        if(K==660) A.Slot=1;
        if(K==693) A.Fit=true;
        if(K==771) A.Bash=true;
        if(K==843)
        {
            A.Slot=0;
            S.Bag.Slots[0].Flip=0;
            S.Bag.Slots[0].Zoomed=false;
        }
        if(K==872) A.Lamp=true;
        if(K==894) A.Inspect=true;
        if(K%30==0 || K==126 || K==333 || K==548 || K==752)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Kits %d slot %d weapon %d mask %d loose %d spare %d light %d flip %.2f fov %.1f action %d phase %.2f kills %d"),
                K,S.Bag.Current,M.Key,M.Parts,S.Bag.Loose,S.Bag.Spare,M.Illuminated,M.Flip,View->FieldOfView,int(S.Handling.Action),S.Handling.Phase(),S.KillCount);
        return;
    }
    if(Test==TEXT("Monsoon"))
    {
        if(!FrameId)
        {
            S.Bag.Slots[0].Issue(0);
            S.Bag.Current=0;
            S.Feet=T.At(-2761,0);
        }
        S.Facing=FRotator(-5.4,T.Heading+2.f,0);
        if(FrameId>=246 && FrameId<306) S.Facing.Pitch=11;
        if(FrameId>=306 && FrameId<345) S.Facing.Pitch=-34;
        if(FrameId>=345 && FrameId<397)
        {
            S.Facing=(Troops[1].Center()-S.Eye()).Rotation();
            A.Aim=true;
            A.Fire=FrameId>=369 && FrameId<=385;
            A.Trigger=FrameId==369;
        }
        if(FrameId==505)
        {
            S.Feet=Island.Sites[9].At(3000,3440,11);
            S.Facing=FRotator(-1,Island.Sites[9].Heading-90,0);
        }
        if(FrameId>505 && FrameId<561) S.Facing=FRotator(-1,Island.Sites[9].Heading-90,0);
        if(FrameId==561) S.Feet=T.At(-2761,0);
        return;
    }
    if(Test==TEXT("Pins"))
    {
        if(!FrameId)
        {
            S.Bag.Frags=3;
            S.Bag.Slots[0].Issue(0);
            S.Bag.Current=0;
            Troops[1].Feet=T.At(-576,130);
        }
        auto& Op=Troops[1];
        S.Facing=FRotator(-5.4,T.Heading+2.f,0);
        if(FrameId>=177) S.Facing=(Op.Center()-S.Eye()).Rotation();
        A.Toss=FrameId==74 || FrameId==411;
        A.HoldFrag=(FrameId>=74 && FrameId<139) || (FrameId>=411 && FrameId<447);
        A.Alt=(FrameId>=103 && FrameId<115) || FrameId>=420;
        A.Bash=FrameId==445;
        if(FrameId==122)
        {
            const auto Future=FragPath(S.Eye(),FragPhysics::Velocity(S.Facing.Vector(),S.Motion,false));
            Op.Feet=Future+T.Y*91+T.X*15;
            Op.Feet.Z=T.Center.Z;
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Expected landing at %s distance %.0f cm"),*Future.ToCompactString(),FVector::Dist2D(S.Feet,Future));
        }
        if(FrameId==330)
        {
            auto& Other=Troops[2];
            Other.Feet=T.At(-1392,-243);
            Other.Facing=FRotator(-7,T.Heading+173,0);
            Other.Bag.Frags=1;
            Other.Handling.Roll=false;
            Grenade(Other);
        }
        if(FrameId==518)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Final grenades fired %d hits %d kills %d left %d self HP %.0f"),Combat.FragTossed,Combat.FragHits,S.KillCount,S.Bag.Frags,S.HP);
        return;
    }
    if(Test==TEXT("Signals"))
    {
        if(!FrameId)
        {
            S.Bag.Glasses=true;
            S.Bag.Radio=1;
            S.Bag.Slots[0].Issue(0);
            S.Bag.Current=0;
        }
        A.Fire=A.Trigger=FrameId==133;
        A.Glasses=FrameId>=78 && FrameId<177;
        A.Radio=FrameId==231;
        S.Facing=(T.At(2493,-1355,246)-S.Eye()).Rotation();
        if(FrameId%40==0)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Signals %d glass %.2f pin %d radio %d flight %d frame %d"),
                    FrameId,Lens.Glass,HasPin,S.Bag.Radio,Air.Scouts.Num(),HeldModel);
        return;
    }
    if(Test==TEXT("Roost"))
    {
        const FRoost* Goal=nullptr;
        for(auto& Post:FX.ShoreLife) if(!Post.Persistent && Post.Birds.Num()>=3 && Post.Point.Z>248)
        {
            if(Island.Sites[Island.Nearest(Post.Point)].Type!=EPort::Lighthouse) continue;
            Goal=&Post;
            break;
        }
        if(!Goal) return;
        const auto& Site=Island.Sites[Island.Nearest(Goal->Point)];
        const FVector X=Site.X,Y=Site.Y;
        FVector P=Goal->Point;
        if(!FrameId)
        {
            S.Feet=P-X*491-Y*156;
            S.Crouch=1.f;
            S.Feet.Z=Field.Floor(S.Feet,27,P.Z+12);
            S.Bag.Slots[0].Issue(0);
            S.Bag.Current=0;
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Coast roost %d at %s from %s"),Goal->Birds.Num(),*P.ToCompactString(),*S.Feet.ToCompactString());
        }
        A.Crouch=FrameId<145;
        if(FrameId>=133)
        {
            float Tm=BW::Ramp(133,247,FrameId);
            FVector To=P+X*(Tm*2470)+BW::Up(Tm*1112);
            S.Facing=(To-S.Eye()).Rotation();
        }
        else S.Facing=(P+BW::Up(23)-S.Eye()).Rotation();
        A.Along=FrameId>=113 && FrameId<141?.68f:0;
        return;
    }
    if(Test==TEXT("Armory"))
    {
        const auto& Site=Island.Sites[9];
        if(!FrameId)
        {
            S.Feet=Site.At(-8710,230);
            Troops[1].Feet=Site.At(-7820,143);
            Troops[1].Facing=FRotator(-1,Site.Heading+180,0);
            Troops[2].Feet=Site.At(5820,132);
            Troops[2].Facing=FRotator(-1,Site.Heading+180,0);
            S.Bag.Slots[0].Issue(BWGun::Shotgun);
            S.Bag.Slots[1].Issue(BWGun::Bolt,2);
            S.Bag.Ammo[4]=16;
            S.Bag.Ammo[5]=20;
            S.Bag.Current=0;
        }
        A.Fire=A.Trigger=FrameId==99 || FrameId==141 || FrameId==169 || FrameId==451 || FrameId==552;
        A.Aim=(FrameId>66 && FrameId<126) || (FrameId>409 && FrameId<608);
        A.Steady=FrameId>=410 && FrameId<525;
        A.Camera=FrameId==521;
        A.Slot=FrameId==348?1:-1;
        A.Reload=FrameId==190 || FrameId==587;
        A.Inspect=FrameId==812;
        FVector Point=FrameId<133?Troops[1].Feet+BW::Up(121):
          FrameId<404?Site.At(-6117,666,87):FrameId<532?Troops[2].Feet+BW::Up(125):
          Site.At(1010,-940,60);
        S.Facing=(Point-S.Eye()).Rotation();
        if(FrameId%30==0 || FrameId==457 || FrameId==558)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Armory frame %d  key %d ammo %d  hp %.1f %.1f  shots %d hits %d kills %d  cases %d scope %.3f delay %.3f"),
                FrameId,S.Bag.Key(),S.Bag.Hand().Rounds,Troops[1].HP,Troops[2].HP,S.Shots,S.Hits,S.KillCount,FX.Brass.Num(),S.Handling.Shoulder,S.Handling.Delay);
        return;
    }
    if(Test==TEXT("Breach"))
    {
        const auto Axis=T.At(0,-1)-T.At(0,0);
        const auto X=T.At(1,0)-T.At(0,0);
        const FVector Reference=T.At(-3860,-1310,120);
        const FStructure* Selected=nullptr;
        for(auto& House:Field.Buildings)
            if(!Selected || FVector::DistSquared(House.Center,Reference)<FVector::DistSquared(Selected->Center,Reference))
                Selected=&House;
        if(!Selected) return;
        const auto& Home=*Selected;
        auto Base=Home.Center-BW::Up(Home.Half.Z);
        auto Front=Base-Axis*Home.Half.X;
        if(FrameId==0)
        {
            S.Feet=T.At(-4900,286);
            S.Bag.Slots[0].Issue(0);
            S.Bag.Current=0;
            Troops[1].Feet=T.At(-1180,-255);
        }
        FVector Point=Front+BW::Up(256);
        if(FrameId<147)
        {
            Point=Troops[1].Eye()-BW::Up(21);
            A.Aim=FrameId<86;
            A.Fire=FrameId>=67 && FrameId<138;
            A.Trigger=FrameId==67;
        }
        if(FrameId==169 || FrameId==353 || FrameId==397 || FrameId==431)
        {
            FVector P=FrameId==169?Front+BW::Up(97)-X*190:
                     FrameId==353?Base+X*456+BW::Up(66):FrameId==397?Base-X*497+BW::Up(87):Base+Axis*Home.Half.X+BW::Up(37);
            Detonate({P,BW::Up(1),681,488,164,203,0,EDeath::Rocket});
        }
        if(FrameId>631)
        {
            Point=Base+BW::Up(51);
            A.Along=FrameId<798?.65f:0;
        }
        S.Facing=(Point-S.Eye()).Rotation();
        if(FrameId%60==0)
        {
            int HeapCount=0;
            for(int Batch:FX.PileBatch) HeapCount+=Field.Groups[Batch].Instances.Num();
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Breach %d  supports %d/%d  collapsed %d  lumps %d  heaps %d  terrain drop %.1f"),
                FrameId,Home.Lost,Home.Supports,Home.Fallen,FX.Fragments.Num(),HeapCount,Base.Z-Island.Ground(Base));
        }
        return;
    }
    A.Use=FrameId==99;
    if(FrameId>158 && FrameId<264)
    {
        S.Facing=(Troops[1].Center()+FVector(0,0,20)-S.Eye()).Rotation();
        A.Aim=true;
        A.Trigger=FrameId==219;
        A.Fire=FrameId>=219 && FrameId<258;
    }
    A.Reload=FrameId==281;
    if(FrameId>=392)
    {
        FVector Point=T.At(-2181,1074,63);
        if(FrameId>608) Point=T.At(-1760,220,4);
        S.Facing=(Point-S.Eye()).Rotation();
    }
    if(FrameId==417) A.Slot=1;
    A.Toss=FrameId==466;
    if(FrameId>=540 && FrameId<559) A.Trigger=A.Fire=true;
    if(FrameId==641) A.Slot=0;
    if(FrameId==699) A.Apply=true;
    if(FrameId==853)
    {
        int32 Ruined=0;
        for(auto& P:Field.Pieces) if(P.Broken) ++Ruined;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Verification hits=%d ammo=%d kills=%d broken=%d crates=%d shield=%.1f"),S.Hits,S.Bag.Slots[0].Rounds,S.KillCount,Ruined,S.Crates,S.Shield);
    }
}

// Timed drives from the actual spawn bays, using the shipping controls
// and collision model. Remove enemy fire so stalled drivers are measurable.
void FRaid::CheckDrivers()
{
    if(Time>=27.f || Restart) return;
    if(Time==0)
    {
        Time=1;
        StaticRange=true;
        Zone.Radius=Zone.NextRadius=190000;
        Zone.Center=Zone.Next=FVector::ZeroVector;
        int Op=0;
        for(auto& V:Fleet.List)
        {
            if(!V.Wheeled() || !Troops.IsValidIndex(Op)) continue;
            auto& S=Troops[Op++];
            S.Drop=EDescent::Ground;
            S.Feet=V.Pos;
            Board(S,V.Id);
            V.Pilot.Goal=Island.Sites[9].Center;
            float Low=MAX_flt;
            for(int J=0;J<10;++J)
            {
                const auto& Site=Island.Sites[J];
                const float Range=FVector::Dist2D(Site.Center,V.Pos);
                const float Score=Range+FMath::Abs(29600-Range)*1.3f;
                if(J==V.Site || Range<17600 || Score>Low) continue;
                V.Pilot.Goal=Site.Center;
                Low=Score;
            }
            S.Brain.LastGoal=V.Pilot.Goal;
            S.Brain.Perception=S.Brain.MoveUntil=S.Brain.Decision=1000;
            const auto Heading=V.Axis();
            for(float Along:{-1.f,0.f,1.f})
            {
                const auto Center=V.Pos+Heading*(V.Data().Length-V.Data().Width)*Along;
                FVector Probe=Center+BW::Up(29);
                int32 Piece=-1;
                if(Field.Resolve(Probe,V.Data().Width,168,18,nullptr,&Piece) && Piece>=0)
                {
                    const auto& Mark=Field.Pieces[Piece].Stamp;
                    UE_LOG(LogTemp,Display,TEXT("Breakwater | Blocked bay at %s vehicle %d %d by %s delta %.1f"),
                        *Island.Sites[V.Site].Name,V.Id,V.Kind(),Mark.Valid()?*Field.Groups[Mark.Batch].Name:TEXT("hidden"),
                        FVector::Dist2D(Center,Probe));
                }
            }
            S.Brain.LastNoise=-50;
        }
    }
    constexpr float Step=1.f/60.f;
    for(int K=0;K<120 && Time<27.f;++K)
    {
        Time+=Step;
        FleetStep(Step);
    }
    if(Time<27.f) return;
    for(auto& S:Troops)
        if(S.Vehicle>=0) Leave(S);
    for(const auto& V:Fleet.List)
    {
        if(!V.Wheeled()) continue;
        const auto& N=V.Pilot;
        const float Travel=FVector::Dist2D(V.Pos,N.Departure);
        auto Goal=Troops[V.LastDriver].Brain.LastGoal;
        const float Initial=FVector::Dist2D(Goal,N.Departure);
        const float Current=FVector::Dist2D(Goal,V.Pos);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Trial %d car %d id %d site %d blocked %d travel %.2f displacement %.2f progress %.2f idle %.1f road %.1f cond %.2f"),
            Seed,V.Kind(),V.Id,V.Site,N.BlockTries,N.Odometer*.01f,Travel*.01f,(Initial-Current)*.01f,N.IdleSeconds,N.OnRoad,V.Condition());
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Costs %d queries %.1f ms worst %.1f ms"),Trails.Routes,Trails.Total,Trails.Peak);
    ++Trial;
    if(Trial>=Trials) FPlatformMisc::RequestExit(false);
    else {Restart=true; RestartMatch();}
}

void FRaid::CheckRoutes()
{
    FRandomStream Sample(Seed+471);
    int Coarse=0,Near=0,Upper=0,Above=0,Nodes=0;
    const int N=140;
    TArray<FVector> Out;
    for(int K=0;K<N;++K)
    {
        auto A=Island.Sites[Sample.RandRange(0,Island.Sites.Num()-1)].Center;
        auto B=Island.Sites[Sample.RandRange(0,Island.Sites.Num()-1)].Center;
        if(Trails.Coarse(A,B,Out)) ++Coarse;
        else
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Long miss %s to %s (%d steps, %.0fm short)"),*A.ToCompactString(),*B.ToCompactString(),Out.Num(),FVector::Dist2D(Out.Num()?Out.Last():A,B)*.01);
        Nodes+=Out.Num();
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Paths %d/%d coarse avg %.2fms max %.2fms average nodes %d"),Coarse,N,Trails.Total/N,Trails.Peak,Nodes/N);
    Trails.Total=Trails.Peak=0;
    int Walks=0,Climbs=0;
    for(auto& Store:Stock.Items)
    {
        FVector A=Store.Point;
        float Low=MAX_flt;
        for(auto& Gate:Field.Portals)
        {
            if(!Gate.Exposed) continue;
            float D=FVector::Dist2D(Gate.Position,Store.Point);
            if(D>=Low) continue;
            Low=D;
            A=Gate.Position+BW::East(Gate.Yaw)*148;
        }
        if(Low>1260) continue;
        ++Walks;
        bool Top=Store.Point.Z-A.Z>95;
        if(Top) ++Above;
        bool Reach=Trails.Walk(A,Store.Point,Out,154);
        if(!Reach && Top)
        {
            for(const auto& L:Field.Ladders)
            {
                if(FMath::Abs(Store.Point.Z-L.Exit.Z)>70 || L.Start.Z<0 || FVector::DistSquared2D(Store.Point,L.Exit)>1200.*1200.) continue;
                if(!Field.Sound(L.Piece) || !Field.Sound(L.Deck)) continue;
                if(Trails.Walk(A,L.Start,Out,L.Radius) && Trails.Walk(L.Exit,Store.Point,Out,154))
                {
                    Reach=true;
                    ++Climbs;
                    break;
                }
            }
        }
        if(Reach)
        {
            ++Near;
            if(Top) ++Upper;
        }
        else
        {
            FVector Last=Out.Num()?Out.Last():A;
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Cache gap %s near %s A %s end %s range %.0f"),
                *Store.Point.ToCompactString(),*Island.Sites[Island.Nearest(Store.Point)].Name,*A.ToCompactString(),*Last.ToCompactString(),Low);
            for(auto& Place:Field.Buildings)
            {
                auto Q=FRotator(0,Place.Yaw,0);
                auto Local=Q.UnrotateVector(Store.Point-Place.Center)+BW::Up(Place.Half.Z);
                if(FMath::Abs(Local.X)>Place.Half.X+80 || FMath::Abs(Local.Y)>Place.Half.Y+80) continue;
                FVector End=Q.UnrotateVector(Last-Place.Center)+BW::Up(Place.Half.Z);
                FVector Begin=Q.UnrotateVector(A-Place.Center)+BW::Up(Place.Half.Z);
                UE_LOG(LogTemp,Display,TEXT("Breakwater | Missed cache D%.0f Z%.0f goal %.0f %.0f %.0f from %.0f %.0f end %.0f %.0f %.0f"),Place.Half.X,Place.Half.Z*2,
                    Local.X,Local.Y,Local.Z,Begin.X,Begin.Y,End.X,End.Y,End.Z);
            }
        }
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Used %d ladder links"),Climbs);
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Paths %d/%d foot incl %d/%d elevated, avg %.3fms max %.3fms"),Near,Walks,Upper,Above,Trails.Total/FMath::Max(1,Walks),Trails.Peak);
    Trails.CheckHotel();
}

void FRaid::LeagueReport(bool Last)
{
    int32 Ground=0,Contact=0,Moving=0,Armed=0,Crates=0,Hits=0,Shots=0,Slow=0,MovingLong=0;
    int32 Med=0,Flank=0,ShelterCount=0,Needy=0,Crushed=0,TotalDeaths[11]={};
    float Range=0;
    for(const auto& Op:Troops)
    {
        const auto& B=Op.Brain;
        if(!Op.Dead)
        {
            if(Op.Drop==EDescent::Ground) ++Ground;
            if(B.Sees) ++Contact;
            if(B.Stuck>.34f) ++Slow;
            if(Op.Motion.Size2D()>91) ++Moving;
            if(Op.Bag.Slots[0].Valid()) ++Armed;
            if(Op.HP<50) ++Needy;
            if(B.Travel) ++MovingLong;
        }
        else ++TotalDeaths[int(Op.Cause)];
        Crates+=Op.Crates;
        Hits+=Op.Hits;
        Shots+=Op.Shots;
        Flank+=B.Flanks;
        Med+=B.Med;
        ShelterCount+=B.Escapes;
        Range+=B.Walked;
        if(Last)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Unit %d '%s' place %d, kills %d, shots %d/%d, used %d, walked %.0fm, stalls %d, plans %d, in fire %.1fs, %.1fs alive, landing %.1fs"),
                   Op.Id,*Op.Tag,Op.Place,Op.KillCount,Op.Hits,Op.Shots,B.Used,B.Walked,B.Stalls,B.Plans,B.DangerTime,Op.Dead?Op.Died:Time,B.Arrived);
    }
    UE_LOG(LogTemp,Display,TEXT("Breakwater | Round %.1f s. Living %d ground %d active %d/%d armed %d low %d seeing %d stuck %d crates %d shots %d/%d, flanks %d covers %d med %d total %.1f km"),
        Time,Living,Ground,Moving,MovingLong,Armed,Needy,Contact,Slow,Crates,Hits,Shots,Flank,ShelterCount,Med,Range*.001f);
    if(Last)
    {
        for(auto& Piece:Field.Pieces) if(Piece.Broken) ++Crushed;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Adjudication %d winner %d, %d bullet (%d head), %d frag, %d heavy, %d melee, %d crash, %d fall, %d artillery, %d broken"),
            Seed,Champion,TotalDeaths[0]+TotalDeaths[1],TotalDeaths[1],TotalDeaths[2],TotalDeaths[3]+TotalDeaths[4]+TotalDeaths[5],TotalDeaths[6],
            TotalDeaths[7]+TotalDeaths[10],TotalDeaths[8],TotalDeaths[9],Crushed);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Routing %d journeys %d steps %d partial %d expanded, total %.1f ms worst %.1f ms"),Trails.Routes,Trails.Detours,
            Trails.Partial,Trails.Expanded,Trails.Total,Trails.Peak);
        int32 Fired[FleetKinds]={};
        for(auto& V:Fleet.List) Fired[V.Kind()]+=V.Shots;
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Fleet totals entered %d %d %d %d lost %d %d %d %d fired %d %d %d %d, beaches %d"),
            Fleet.Rides[0],Fleet.Rides[1],Fleet.Rides[2],Fleet.Rides[3],Fleet.Lost[0],Fleet.Lost[1],Fleet.Lost[2],Fleet.Lost[3],
            Fired[0],Fired[1],Fired[2],Fired[3],Trails.Beaches.Num());
        for(int32 I=MotorTank;I<FleetKinds;++I)
            UE_LOG(LogTemp,Display,TEXT("Breakwater | %s entries %d lost %d shots %d"),DriveFor(I).Name,Fleet.Rides[I],Fleet.Lost[I],Fired[I]);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Frag plans %d thrown %d hit %d evasion %d"),
            Combat.FragAttempts,Combat.FragTossed,Combat.FragHits,Combat.FragEvaded);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Salvos %d rounds, %d land impacts"),Zone.Launches,Zone.ShoreHits);
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Air reconnaissance %d sorties %d contacts %d destroyed"),Air.Serial,Air.Reports,Air.Down);
        ++Trial;
        if(Trial>=Trials) FPlatformMisc::RequestExit(false);
        else
        {
            Restart=true;
            RestartMatch();
        }
    }
}

void FRaid::FireTest(bool Setup)
{
    auto& Guard=Field.Escort;
    auto& P=Player();
    const auto& Site=Island.Sites[9];
    const auto& Berth=Guard.Berth;
    if(Setup)
    {
        Time=135.f;
        StaticRange=true;
        SetupRange();
        for(auto& S:Troops) S.Feet=Site.At(5900+S.Id*271,80);
        P.Feet=Berth.TransformPosition({2125,-437,421});
        P.Bag.Slots[0].Issue(0);
        P.Bag.Current=0;
        Guard.Next=Time+1.41f;
        Guard.Yaw=Guard.Heading=-53;
        Guard.Pitch=Guard.Elevation=29;
        Guard.Trained=true;
        Guard.AimAt=Berth.TransformPosition({3050,0,0})+Berth.TransformVectorNoScale(BW::East(-53)*147000);
        Zone.HoldUntil=Time+25;
        Zone.NextShell=Time+45;
        Zone.Notified=true;
        Zone.Center=Zone.Start=FVector::ZeroVector;
        Zone.Radius=Zone.From=101000;
        return;
    }
    P.Input=FActions();
    if(TestFrame<246)
    {
        P.Facing=(Berth.TransformPosition({3090,-237,750})-P.Eye()).Rotation();
        return;
    }
    if(TestFrame==246)
    {
        P.Feet=Site.At(-1266,-70);
        P.Motion=FVector::ZeroVector;
        Zone.Start=Zone.Center=Zone.Next=Site.At(5430,0);
        Zone.Center.Z=Zone.Start.Z=Zone.Next.Z=0;
        Zone.From=Zone.Radius=10360;
        Zone.NextRadius=4100;
        Zone.HoldUntil=Time+1.4f;
        Zone.End=Zone.HoldUntil+7.13f;
        Zone.Damage=3.67f;
        Zone.NextShell=Time+8.7f;
        Zone.Phase=4;
        Zone.Notified=true;
        Zone.Final=Zone.Next;
        Zone.Closing=false;
        Zone.WarnAt=Time;
        Zone.Last=false;
    }
    if(TestFrame==381 || TestFrame==424 || TestFrame==457)
    {
        int32 Index=TestFrame==381?-1:TestFrame==424?0:1;
        FireMission(Site.At(-115000,54100,1390-Site.Center.Z),Site.At(-7310-Index*715,717*Index),true);
    }
    float Dir=Site.Heading+180;
    if(TestFrame>682) Dir=BW::Turn(Dir,Site.Heading,(TestFrame-682)*2.65f);
    P.Facing=FRotator(-3,Dir,0);
    if(TestFrame>781) P.Input.Along=1;
}

void FRaid::TrafficTest()
{
    auto& S=Player();
    S.Input=FActions();
    const int32 Slot=FMath::Clamp((TestFrame-ShotFrame+35)/90,0,11);
    const int Selections[]={3,5,0,2,1,4,4,4,4,4,4,4};
    const int32 Kind=Selections[Slot];
    for(auto& Pair:Field.RoadFleet)
    {
        auto& V=Pair.Value;
        if(V.Kind!=Kind || !V.Model[0].Valid()) continue;
        const auto& T=Field.Pose(V.Model[0]);
        if(Kind==3 && !Field.Groups[V.Model[0].Batch].Name.EndsWith(TEXT("VanB"))) continue;
        if(Kind==4 && FVector::Dist2D(T.GetLocation(),Island.Sites[6].Center)>6900) continue;
        if(!TestFrame || TestFrame==ShotFrame-35+Slot*90)
        {
            FVector ViewPoint=Kind==3?FVector(-956,666,0):Kind==5?FVector(934,381,0):
                Kind==4?FVector(1196,-459,0):FVector(712,-334,0);
            S.Feet=Island.Snap(T.TransformPosition(ViewPoint),2);
            S.Motion=FVector::ZeroVector;
            S.Bag.Slots[0].Issue(0);
            S.Bag.Current=0;
        }
        S.Facing=(T.TransformPosition(FVector(0,0,Kind>=3?148:89))-S.Eye()).Rotation();
        if(TestFrame==ShotFrame+6*90-15 && !V.Burnt)
        {
            DamageStructure(Pair.Key,1.e6,V.Smoke,FVector::UpVector,0,true);
            UE_LOG(LogTemp,Display,TEXT("Breakwater | Fleet test destroyed=%d, cover=%d"),int(V.Burnt),Field.Sound(Pair.Key));
        }
        return;
    }
}

void FRaid::AirTest(bool Setup)
{
    auto& P=Player();
    const auto& Site=Island.Sites[9];
    if(Setup)
    {
        StaticRange=true;
        SetupRange();
        for(auto& Op:Troops)
        {
            Op.Feet=Site.At(-3840+Op.Id*2311,0);
            if(Op.Id==2) Op.Feet=Site.At(-6940,-3000,10);
            Op.Facing=FRotator(0,Site.Heading,0);
            Op.Bag.Radio=1;
        }
        P.Bag.Slots[0].Issue(0);
        P.Bag.Current=0;
        P.Bag.Ammo[1]=80;
        return;
    }
    auto& Buttons=P.Input;
    Buttons=FActions();
    Buttons.Radio=TestFrame==53;
    if(TestFrame==189 && Troops.Num()>1) RequestRecon(Troops[1]);
    if(TestFrame%120==0 && !Air.Scouts.IsEmpty())
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Airtest frame %d seen %.2f scout strength %.2f over %d"),TestFrame,Air.Spotted,Air.Scouts.Last().Strength,Air.Down);
    if(TestFrame>179 && !Air.Scouts.IsEmpty())
    {
        const auto& Scout=Air.Scouts.Last();
        P.Facing=(Scout.Position-P.Eye()).Rotation();
        if(TestFrame>284 && TestFrame<441 && Scout.Strength>0)
        {
            P.Facing=(Scout.Path(Time-Scout.Started+.268).GetLocation()-P.Eye()).Rotation();
            Buttons.Aim=TestFrame<385;
            Buttons.Fire=TestFrame>306;
            Buttons.Trigger=TestFrame==307;
        }
        if(TestFrame>578)
        {
            P.Facing=FRotator(-5,Site.Heading,0);
            if(TestFrame>611 && TestFrame<642)
            {
                Panel=EPanel::Map;
                UI.Zoom=3.33f;
                UI.MapCenter=FVector2D(P.Feet.Y,-P.Feet.X);
                UI.Constrain();
            }
            else Panel=EPanel::Play;
        }
    }
}

void FRaid::CargoTest(bool Setup)
{
    auto& S=Player();
    const auto& Site=Island.Sites[9];
    if(Setup)
    {
        StaticRange=true;
        SetupRange();
        S.Feet=Site.At(5470,793);
        S.Bag.Slots[0].Issue(0);
        S.Bag.Current=0;
        Air.NextSupply=0;
        return;
    }
    auto& C=S.Input;
    C=FActions();
    if(Air.Cargo.IsEmpty()) return;
    const auto& Q=Air.Cargo[0];
    float T=Time-Q.Release;
    FVector Point=T<=0?Q.Aircraft(T).GetTranslation():Q.Position+BW::Up(130);
    if(T>1 && T<10)
    {
        Point+=BW::Up(411);
        C.Glasses=true;
        S.Bag.Glasses=true;
    }
    if(T>15) Point=Q.Position+BW::Up(FMath::Lerp(542.f,92.f,BW::Ramp(15,18,T)));
    if(T>17) Point=Q.Position+BW::Up(271-201*BW::Ramp(18.9,22.3,T));
    if(Q.OpenAt>=0) Point=Q.Pose().TransformPosition({150,0,15});
    C.Along=T>15 && FVector::Dist2D(S.Feet,Q.Goal)>(T>20?201:743)?.89f:0;
    S.Facing=(Point-S.Eye()).Rotation();
    if(TestFrame==850 || TestFrame==912) C.Use=true;
    if(TestFrame%40==0)
        UE_LOG(LogTemp,Display,TEXT("Breakwater | Supply frame %d proximity %.1f altitude %.1f tracked %d open %.1f recover %d"),
            TestFrame,FVector::Dist2D(S.Feet,Q.Goal),Q.Position.Z-Q.Goal.Z,Stock.Focus,Q.OpenAt,S.Crates);
}
