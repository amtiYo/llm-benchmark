#include "TideWorld.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace Tide
{
void FMatch::CloudColumn()
{
    auto& G=Spout;
    const bool Visible=G.Active&&G.Strength>.001&&Look.P.Z>-.37;
    if(!Visible)
    {
        if(Scene.Column&&Scene.Column->IsVisible())
        {
            Scene.Column->SetVisibility(false);
            Scene.Wall->SetTranslucentSortPriority(0);
        }
        return;
    }
    if(!Scene.Column)
    {
        Scene.Gale=Dynamic(TEXT("M_Spout"));
        Scene.Column=Surface(Scene.Gale);
        Scene.Column->SetTranslucentSortPriority(-1);
        // Inward faces rasterize once from inside as well as outside the
        // funnel. The material integrates only up to the nearest solid depth.
        FMesh Hull;
        int Lower=Hull.Add(Z(-3.),V::UpVector),Upper=Hull.Add(Z(427.),-V::UpVector);
        for(int J=0;J<=36;++J)
        {
            V Out=Dir(J*10.);
            int Id=Hull.Add(Out*45.-Z(3.),-Out);
            Hull.Add(Out*265.+Z(427.),-Out);
            if(!J)continue;
            Hull.Quad(Id-2,Id-1,Id+1,Id);
            Hull.Face(Lower,Id-2,Id);
            Hull.Face(Upper,Id+1,Id-1);
        }
        Hull.Submit(Scene.Column);
        Scene.Column->SetCastShadow(false);
    }
    if(!Scene.Column->IsVisible())Scene.Column->SetVisibility(true);
    const bool InEye=V::DistSquared2D(Center,G.At)<Radius*Radius&&V::DistSquared2D(Center,Look.P)<Radius*Radius;
    int32 Order=InEye?-3:0;
    if(Scene.Wall->TranslucencySortPriority!=Order)Scene.Wall->SetTranslucentSortPriority(Order);
    Scene.Column->SetWorldLocation(G.At*100.);
    auto Set=[&](const TCHAR* Name,V P){Scene.Gale->SetVectorParameterValue(Name,C(P.X,P.Y,P.Z));};
    Set(TEXT("V_Eye"),Look.P);
    Set(TEXT("V_Look"),Look.Angles.Vector());
    Set(TEXT("V_Base"),G.At);
    Set(TEXT("V_Sun"),Scene.SunDirection);
    Set(TEXT("V_Rake"),G.Shear);
    Scene.Gale->SetScalarParameterValue(TEXT("S_Tide"),G.Clock);
    Scene.Gale->SetScalarParameterValue(TEXT("S_Pulse"),FMath::Max(Lightning,G.Flash));
    Scene.Gale->SetScalarParameterValue(TEXT("S_Gale"),G.Strength);
    Scene.Gale->SetScalarParameterValue(TEXT("S_Haze"),Scene.Squall);
    Scene.Gale->SetScalarParameterValue(TEXT("S_Fine"),Options.Detail==2?1.f:Options.Detail==1?.68f:.2f);
}

// A track is chosen from the island seed. It starts over deep water and
// passes a populated quay within the first ring. Weather consumes no random
// draws from the pilots' decision stream.
void FMatch::Forecast()
{
    auto& G=Spout;
    G={};
    int Enable=-1;
    FParse::Value(FCommandLine::Get(),TEXT("TideGale="),Enable);
    const uint32 Salt=uint32(Seed)*118141u+3079u;
    if(Enable==0||(Enable<0&&Hash(Salt)>(Scene.Weather==2?.29:.71)))return;
    double Best=-1.e6;
    for(int I=0;I<Sites.Num();++I)
    {
        const auto& Site=Sites[I];
        if(!Site.Port)continue;
        V F=Site.Axis,D=Side(F);
        for(int Trial=0;Trial<7;++Trial)
        {
            uint32 Id=Salt+I*73849u+Trial*631u;
            double Side0=Mix(-72.,72.,Hash(Id+8u));
            double Reach=Site.Size+Mix(88.,154.,Hash(Id+916u));
            V P=Flat(Site.Pos)+F*Reach+D*Side0;
            if(Height(P)>-2.1||P.SizeSquared2D()>1156.*1156.)continue;
            double Along=Mix(355.,489.,Hash(Id+217u));
            V Forward=(Flat(Site.Pos)+D*Mix(-19.,19.,Hash(Id+9167u))-P).GetSafeNormal();
            double Score=Hash(Id+131u)*49.-V::Dist2D(Target,P+Forward*Along)*.112;
            // Keep the foot of the funnel on a continuous surface.
            double Last=.0;
            for(int J=1;J<=36;++J)
            {
                double H=FMath::Max(.0,Height(P+Forward*(Along*J/36.)));
                Score-=FMath::Square(FMath::Max(.0,FMath::Abs(H-Last)-4.5))*.17;
                Last=H;
            }
            if(Score<=Best)continue;
            Best=Score;G.Scheduled=true;G.Port=I;G.Axis=Forward;G.Origin=P;
            G.Run=Along;
            G.Turn=Mix(-29.,29.,Hash(Salt+407u));
        }
    }
    if(!G.Scheduled)return;
    G.Arrival=39.+Hash(Salt+145u)*21.;
    G.Duration=Mix(58.,77.,Hash(Salt+712u));
    G.At=G.Origin;G.Shear=G.Axis*44.+Side(G.Axis)*12.;
    G.BoltAt=G.Arrival+11.7;
    G.BreakAt=G.Arrival+8.9;
    UE_LOG(LogTemp,Display,TEXT("RIPTIDE gale / %s / %.1f to %.1f / %.0f m"),
        *Sites[G.Port].Name,G.Arrival,G.Arrival+G.Duration,G.Run);
}

void FMatch::AdvanceGale()
{
    auto& G=Spout;
    if(!G.Scheduled)return;
    const double Age=Time-G.Arrival;
    if(Age< -13.)return;
    if(!G.WeatherCall)
    {
        G.WeatherCall=true;
        Tell(TEXT("WATERSPOUT"),Sites[G.Port].Name+TEXT("  /  Track on map"),3.73,RGB(0x9fe5f7));
        Sound(TEXT("mark"),Watch().P,.54,.79,true);
    }
    double End=G.Duration-Age;
    if(End< -17.){G.Active=false;G.Haze=G.Strength=G.Flash=.0;return;}
    G.Active=Age>.0&&End>.0;
    G.Clock=FMath::Max(.0,Age);
    G.Strength=Step(.0,10.7,Age)*Step(.0,14.4,End);
    G.Flash=Damp(G.Flash,.0,7.3,Dt);
    double Progress=Sat(Age/G.Duration);
    V P=G.Point(Progress);
    double H=FMath::Max(0.,Height(P));
    G.At=P+Z(Damp(G.At.Z,H,9.,Dt));
    G.Shear=G.Axis*(38.+9.*FMath::Cos(Age*.14))+Side(G.Axis)*(14.+9.*FMath::Cos(Age*.23));
    G.Haze=Step(-13.,17.,Age)*Step(-17.,7.,End)*.46;
    if(!G.Active||G.Strength<.17)return;
    if(Time>=G.BoltAt&&End>5.)
    {
        const uint32 Bolt=uint32(Seed)+G.FlashId++*397u;
        G.Flash=1.;
        G.BoltAt=Time+Mix(6.6,15.2,Hash(Bolt+432));
        V Arc=G.At+Dir(Hash(Bolt)*360.)*Mix(26.,82.,Hash(Bolt+345));
        Arc.Z=FMath::Max(Height(Arc),0.);
        Sound(TEXT("thunder"),Arc,1.3,.89+.18*Hash(G.FlashId+Seed));
        for(int J=0;J<29;++J)
        {
            V Next=Arc+Z(10.+Hash(Bolt+J*314u)*9.4)+Dir(360.*Hash(Bolt+J*1637u))*Mix(3.,14.,Hash(Bolt+J));
            Trail(Arc,Next,C(.56,.82,1.),.61+.56*Hash(Bolt+J*37u),.23);
            if(J>3&&J%7==3)
            {
                V Fork=Arc+Dir(Hash(Bolt+J*54u)*360.)*11.-Z(8.);
                Trail(Arc,Fork,C(.39,.65,.79),.59,.18);
                Trail(Fork,Fork+Dir(Hash(Bolt+J*185u)*360.)*16.-Z(16.),C(.47,.67,1.),.34,.14);
            }
            Arc=Next;
        }
    }
    if(Time>=G.BreakAt&&G.Strength>.75)
    {
        G.BreakAt=Time+.23;
        GustDamage();
    }
}

V FMatch::CurrentWind(V Point)const
{
    const auto& G=Spout;
    if(!G.Active||G.Strength<.05)return V::ZeroVector;
    const V Core=G.At+G.Shear*Sat((Point.Z-G.At.Z)/426.);
    V Offset=Flat(Point-Core);
    double D=Offset.Size2D();
    if(D>88.)return V::ZeroVector;
    V Out=Offset/FMath::Max(.63,D);
    double Push=Step(91.,11.,D)*G.Strength;
    return (Side(Out)*17.2-Out*7.8+G.Axis*5.4)*Push;
}
bool FMatch::CanRideGale(const FPilot& A)const
{
    const auto& G=Spout;
    return G.Active&&G.Strength>.56&&A.State==EState::Ground&&A.Tram<0&&A.Vehicle<0&&A.Ladder<0&&
        !A.Submerging&&(A.Standing||A.Wet)&&Time-A.GustAt>=12.&&Time-A.LiftAt>=4.&&
        V::DistSquared2D(A.P,G.At)<32.4*32.4&&FMath::Abs(A.P.Z-G.At.Z)<31.&&Overhead(A.P,.64)>A.P.Z+38.;
}
bool FMatch::RideGale(FPilot& A,const FInput& Command,int Who)
{
    if(!CanRideGale(A)||Command.Crouch)return false;
    bool Human=Who==0&&!Automated;
    if(Human)
    {
        if(!Command.Jump&&!(Command.Action&&NextItem<0&&NextRide<0&&NextStop<0))return false;
    }
    else if(A.Enemy>=0||V::DistSquared2D(A.Goal,A.P)<112.*112.)return false;

    A.State=EState::Dive;A.Join=A.GustAt=Time;A.Launch=Time-3.;A.Standing=false;A.Sprinting=false;
    A.Velocity=CurrentWind(A.P)+Z(35.);A.AirTime=A.Slide=A.Load=A.Med=0.;A.Chute=0.;A.Wet=false;
    A.P.Z=FMath::Max(.13,A.P.Z+.075);A.Eye=1.32;
    A.Crossing=A.Stair=A.Boarding=A.WaitStop=A.WantStop=A.Interest=A.SeekVehicle=-1;
    A.OnStair=A.Leaving=A.Vault=false;A.PathAt=.0;A.Route.Reset();
    Sound(TEXT("thermal"),A.P,1.01,1.,Human);
    Burst(A.P+Z(.23),RGB(0xadecf6),5,1.84);
    if(Human)
    {
        Prompt.Reset();SubPrompt.Reset();Look.Land=.66;Look.Shake=.57;
        Look.FloorOffset=.0;Look.Aim=.0;
    }
    return true;
}

bool FMatch::SailGale(FPilot& A,const FInput& Cmd)
{
    const double Age=Time-A.GustAt;
    if(Age>=3.55||A.State!=EState::Dive||A.Join!=A.GustAt)return false;
    if(Cmd.Jump&&Age>1.17)return false;
    const auto& G=Spout;
    V F=Dir(A.Yaw);
    V Steer=(F*Cmd.Forward+Side(F)*Cmd.Right).GetClampedToMaxSize(1.);
    const V Core=G.At+G.Shear*Sat((A.P.Z-G.At.Z)/426.);
    V Radial=Flat(A.P-Core);
    double Distance=Radial.Size2D();
    V Out=Radial.GetSafeNormal2D(1.e-6,Side(G.Axis));
    double Fraction=Step(1.63,3.55,Age);
    V Drift0=G.Axis*(G.Run/FMath::Max(1.,G.Duration))+Side(Out)*21.6+Out*FMath::Clamp((17.-Distance)*1.8,-19.,12.);
    V Goal=FMath::Lerp(Drift0,Steer*26.+Out*6.,Fraction)+Steer*(1.-Fraction)*11.;
    V Slide=FMath::Lerp(Flat(A.Velocity),Goal,1.-FMath::Exp(-Dt*4.9));
    Slide.Z=42.+6.1*FMath::Sin(1.754*Age)-26.*Step(1.8,3.55,Age);
    V At=A.P;
    Sweep(At,Flat(Slide)*Dt,.34,1.54,.35);
    // Keep pilots out of the undersides of cranes and bridges at the edge
    // of the column, including on the horizontal segment of the sweep.
    if(Overhead(At,.39)<At.Z+Slide.Z*Dt+1.93)At=A.P;
    double Headroom=Overhead(At,.365)-At.Z-1.83;
    if(Headroom<Slide.Z*Dt)
    {
        A.GustAt=Time-3.56;
        A.Velocity.Z=.0;
        return false;
    }
    A.Velocity=Slide;A.P=At+Z(Slide.Z*Dt);A.AirTime=Age;
    A.Eye=Damp(A.Eye,.97,6.,Dt);
    return true;
}

void FMatch::GustDamage()
{
    auto& G=Spout;
    if(G.Broken>=62)return;
    TArray<int32> Near;
    Collect(G.At,16.,Near);
    int BestIndex=-1;
    double Best=0.;
    V Where=G.At;
    for(int Id:Near)
    {
        const auto& B=Boxes[Id];
        const auto& Piece=Parts[B.Part];
        if(!Piece.Active||Piece.Kind==EPart::Wreck||Piece.Kind==EPart::Rock||Piece.Kind==EPart::Cache)continue;
        if(FMath::Abs(B.Center.Z-G.At.Z)>22.||B.Ext.Z>18.)continue;
        const double D=V::Dist2D(B.Center,G.At);
        if(D>16.)continue;
        bool Light=Piece.Kind==EPart::Tree;
        bool Roof=Piece.Kind==EPart::Roof;
        double Chance=Light?.75:Roof?.85:.19;
        if(!Light)
        {
            if(!Buildings.IsValidIndex(Piece.Structure))continue;
            const auto& Name=Buildings[Piece.Structure].Name;
            if(Roof)
            {
                if(Name!=TEXT("villa")&&Name!=TEXT("bakery")&&Name!=TEXT("ferry")&&Name!=TEXT("clinic")&&
                   Name!=TEXT("depot")&&Name!=TEXT("citrus")&&Name!=TEXT("fisher")&&Name!=TEXT("cabana")&&
                   Name!=TEXT("casita")&&Name!=TEXT("cantina")&&Name!=TEXT("post"))continue;
            }
            else
            {
                if(Name!=TEXT("lamp")&&Name!=TEXT("pole")&&Name!=TEXT("shade")&&Name!=TEXT("bench")&&
                   Name!=TEXT("stall")&&Name!=TEXT("garden")&&Name!=TEXT("crate")&&Name!=TEXT("pennants"))continue;
                Chance=.66;
            }
        }
        double Grade=Hash(uint32(B.Part)*4389u+uint32(Seed));
        if(Grade>Chance||D>15.-Grade*6.)continue;
        double Score=17.-D+Grade*3.+(Roof?6.:.0);
        if(Score>Best){Best=Score;BestIndex=B.Part;Where=B.Center;}
    }
    if(BestIndex>=0)
    {
        ++G.Broken;
        G.Scouring=true;
        HitPart(BestIndex,1650.,Where-CurrentWind(Where)*.17);
        G.Scouring=false;
    }
}
}
