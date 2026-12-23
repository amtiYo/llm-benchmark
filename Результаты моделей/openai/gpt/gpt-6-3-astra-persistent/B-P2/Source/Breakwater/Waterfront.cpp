#include "District.h"
#include "Raid.h"
#include "../../Art/Motor/Frigate.inl"

void FCivilWorks::Bridge(const FPlan& Start,float Run,float Rise)
{
    float Pitch=FMath::RadiansToDegrees(FMath::Atan2(Rise,Run));
    FVector Scale(FMath::Sqrt(Run*Run+Rise*Rise)/1160,1,1);
    FTransform Span(FRotator(Pitch,Start.Angle,0),Start.At(.5*Run,0,.5*Rise),Scale);
    int32 Piece=Set.Piece(Set.Place(Draw(TEXT("PortSpan"),72000),Span),EStuff::Metal,866);
    Set.Box(Piece,Start.At(Run*.5,0,Rise*.5-10),{Run*.5,122,10},Start.Angle,Rise/Run);
    for(int Sign:{1,-1})
        Set.Box(Piece,Start.At(Run*.5,121*Sign,Rise*.5+51),{Run*.5,6,52},Start.Angle,Rise/Run);
}

void FCivilWorks::Harbor(const FSite& S)
{
    const FPlan Q=FPlan(S).Child(S.ExtentX-70,0,9);
    const bool Naval=S.Type==EPort::Arsenal;
    const bool Beacon=S.Type==EPort::Lighthouse;
    const bool Ferry=S.Type==EPort::Ferry;
    const int32 Ends=Ferry?10:Beacon?5:(S.Type==EPort::Marina?11:9);
    for(int K=-Ends;K<=Ends;++K)
    {
        const FPlan P=Q.Child(0,600*K);
        int32 WallId=Part(TEXT("PortBulkhead"),P,EStuff::Concrete,-1);
        Set.Box(WallId,P.At(-257,0,-253),{264,300,253},P.Angle);
        if(Ferry && !K) continue;
        if(K%4==0)
        {
            FPlan F=P.Child(0,0);
            int32 Grip=Part(TEXT("PortSteps"),F,EStuff::Metal,356,-1,false,47500);
            Set.Box(Grip,F.At(28,0,-152),{11,46,213},F.Angle);
            FAscent L;
            L.Start=P.At(94,0,-364);
            L.Top=P.At(94,0);
            L.Exit=P.At(-111,0);
            L.Face=-P.X;
            L.Radius=119;
            L.Reach=57;
            L.Site=Site;
            L.Piece=Grip;
            L.Deck=WallId;
            Set.Ladders.Add(L);
        }
        else if(K%2) Stock(TEXT("Quay"),P.Child(-84,-27));
        if((K+4)%5==0) Stock(TEXT("Lamp"),P.Child(-427,-133,0,180));
    }
    for(int Side:{1,-1})
    {
        const float Y=Ferry?4610:Naval?5200:1429;
        FPlan Pier=Q.Child(0,(Y-355)*Side);
        Bridge(Pier.Child(-17,0),952,64-Q.O.Z);
        FPlan Pontoon=Pier.Child(1258,0,64-Q.O.Z);
        int32 Base=Part(TEXT("PortPier"),Pontoon,EStuff::Plank,538);
        Set.Box(Base,Pontoon.At(0,0,-53),{325,157,53},Pontoon.Angle);
        Set.CastShade(Pier.At(-63,0),196,99);
        const bool Interceptor=(Side==1 && Naval) || (Side==-1 && (Ferry || S.Type==EPort::Marina));
        auto Bay=Q.Child(Interceptor?1497:1270,(Y+(Interceptor?113:0))*Side);
        Bay.O.Z=0;
        Motor(Bay,Interceptor?MotorJet:MotorBoat);
        Stock(TEXT("Bollard"),Pier.Child(-64,-179*Side));
        Stock(TEXT("Bollard"),Pier.Child(-64,181*Side));
        Stock(TEXT("Fish"),Pier.Child(-237,282*Side,0,Range(-6,11)));
        if(Chance()) Stock(TEXT("Quay"),Pier.Child(-126,415*Side));
        Supply(Pier.Child(-264,464*Side,0,19),Naval?1:0,true);
        if(!Naval && !Ferry)
        {
            Stock(TEXT("Quay"),Q.Child(-91,2861*Side));
            Industrial(TEXT("Reel"),Q.Child(-256,2221*Side,0,Range(36,86)));
            Stock(TEXT("Stack"),Q.Child(-368,2512*Side,0,7));
        }
    }
    if(Naval)
    {
        FPlan Ship=Q.Child(2930,0,-Q.O.Z,90);
        Escort(Ship);
        Bridge(Q.Child(-12,-3560),2285,BWFrigate::DeckZ+4-Q.O.Z);
        for(int Sign:{-1,1})
            Stock(TEXT("Bollard"),Q.Child(-69,-3560+184*Sign));
        Stock(TEXT("Stack"),Q.Child(-347,-3890));
        Supply(Q.Child(-298,-4089),1);
    }
    if(S.Type==EPort::Marina)
    {
        Industrial(TEXT("Skiff"),Q.Child(-1132,-5408,0,-14));
        Industrial(TEXT("Van"),Q.Child(-1661,5684,0,27));
        for(int K:{-1,1})
        {
            const FPlan Stall=Q.Child(-819,K*3320,0,-90*K);
            Stock(TEXT("Awning"),Stall.Child(0,0,267));
            Stock(TEXT("Kiosk"),Stall.Child(-112,-96));
            Stock(TEXT("Cafe"),Stall.Child(126,19,0,-7));
            Stock(TEXT("Fish"),Stall.Child(41,-193));
            Stock(TEXT("Fish"),Stall.Child(-41,152));
            Stock(TEXT("Fish"),Stall.Child(-43,160,71,7));
            Stock(TEXT("Pallet"),Stall.Child(163,186));
            Supply(Stall.Child(-182,84),0,true);
        }
    }
}

void FCivilWorks::Escort(const FPlan& Base)
{
    using namespace BWFrigate;
    auto& F=Set.Escort;
    auto* Skin=Raid.Equipment(TEXT("MotFleet"));
    F.Site=Site;
    F.Berth=Base.Pose();
    F.Close=Set.Place(Set.Batch(TEXT("MotFrigate"),Skin),F.Berth);
    F.Distant=Set.Place(Set.Batch(TEXT("MotFrigateLow"),Skin),F.Berth);
    F.Hull=Set.Piece(F.Close,EStuff::Metal,-1);
    // Slice each tapered station of the bow so a cast from a swimmer meets
    // the local hull. The top plane carries footsteps and loot.
    for(int32 J=1;J<UE_ARRAY_COUNT(Stations);++J)
    {
        const auto& A=Stations[J-1];
        const auto& B=Stations[J];
        int32 Seg=FMath::Max(1,FMath::CeilToInt(FMath::Abs(B[1]-A[1])/32));
        const float HalfX=(B[0]-A[0])/(2*Seg);
        for(int32 K=0;K<Seg;++K)
        {
            double X=A[0]+HalfX*(K*2+1);
            Set.Box(F.Hull,Base.At(X,0,8),{HalfX+.1,HalfWidth(X),412},Base.Angle);
        }
    }
    const auto Rig=Pose(F.Yaw,F.Pitch,0);
    F.Turret=Set.Place(Set.Batch(TEXT("MotFrigateTurret"),Skin),Rig.Turret*F.Berth);
    F.Gun=Set.Place(Set.Batch(TEXT("MotFrigateGun"),Skin),Rig.Gun*F.Berth);
    F.Radar=Set.Place(Set.Batch(TEXT("MotFrigateRadar"),Skin),Rig.Radar*F.Berth);
    for(const auto& Box:Solids)
        if(Box.Center.X!=TurretX)
            Set.Box(F.Hull,F.Berth.TransformPosition(Box.Center),Box.Extent,Base.Angle);
    F.Barrel=Set.Piece(F.Turret,EStuff::Metal,1360);
    Set.Attach(F.Turret,F.Gun);
    Set.Box(F.Barrel,Base.At(TurretX,0,574),{225,201,154},Base.Angle);
    F.Tower=Set.Piece(F.Radar,EStuff::Metal,426);
    Set.Box(F.Tower,Base.At(68,0,2361),{165,165,104},Base.Angle);
    Motor(Base.Child(PadX,0,DeckZ),MotorHeli);
    for(int K:{0,2,4,6,8,10,12})
    {
        const auto P=Loot[K];
        Supply(Base.Child(P.X,P.Y,P.Z,Range(-48,15)),K==4?2:1,K%4!=0);
    }
    for(const FVector TopStep:Ladders)
    {
        FVector Inside=FMath::Abs(TopStep.Y)>1?-Base.Y*FMath::Sign(TopStep.Y):Base.X;
        FAscent L;
        L.Top=F.Berth.TransformPosition(TopStep)-Inside*102;
        L.Start=FVector(L.Top.X,L.Top.Y,-111);
        L.Exit=F.Berth.TransformPosition(TopStep)+Inside*102;
        L.Face=Inside;
        L.Radius=142;
        L.Site=Site; L.Deck=F.Hull;
        L.Rung=30;
        L.Reach=FMath::Abs(TopStep.Y)>1 ? FMath::Abs(TopStep.Y)+79-BWFrigate::HalfWidth(TopStep.X):66;
        Set.Ladders.Add(L);
    }
}
void FNavalBattery::Display(FStageSet& Set,const FVector& Eye,float Time)
{
    if(Hull<0) return;
    bool Far=FVector::DistSquared(Eye,Berth.GetLocation())>FMath::Square(Simple?38600.f:43900.f);
    if(Far!=Simple)
    {
        if(Far){ Set.Remove(Close); Set.Update(Distant,Berth); }
        else { Set.Remove(Distant); Set.Update(Close,Berth); }
        Simple=Far;
    }
    if(Far && int32(Time*10)%6) return;
    auto Motion=BWFrigate::Pose(Yaw,Pitch,Time*119.f,BW::Ramp(.31f,.021f,Time-Fire));
    if(Set.Sound(Barrel))
    {
        Set.Update(Turret,Motion.Turret*Berth);
        Set.Update(Gun,Motion.Gun*Berth);
    }
    if(Set.Sound(Tower)) Set.Update(Radar,Motion.Radar*Berth);
}
