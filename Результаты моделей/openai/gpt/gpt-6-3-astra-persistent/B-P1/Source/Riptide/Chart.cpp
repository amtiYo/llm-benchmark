#include "Display.h"

namespace Tide::Print
{
namespace
{
bool Clip(V2& A,V2& B,V2 P,V2 Q)
{
    V2 D=B-A;
    double L=0.,R0=1.;
    auto Keep=[&](double X,double Dx,double MinX,double MaxX)
    {
        if(FMath::Abs(Dx)<.00001)return X>=MinX&&X<=MaxX;
        double Near=(MinX-X)/Dx,Far=(MaxX-X)/Dx;
        if(Near>Far) Swap(Near,Far);
        L=FMath::Max(L,Near);R0=FMath::Min(R0,Far);
        return L<R0;
    };
    if(!Keep(A.X,D.X,P.X,Q.X)||!Keep(A.Y,D.Y,P.Y,Q.Y))return false;
    B=A+D*R0;A+=D*L;
    return true;
}
}
void FDisplay::Chart(bool Full)
{
    if(!M.Chart)return;
    const bool Waiting=Plane&&UI.WaitingForInput;
    const bool Global=Full||Plane;
    double Size=Full?FMath::Min(H-115.,W*.608):Plane?199.:188.;
    double L=Full?X-Size*.5:W-Inset-Size;
    double Top=Full?Y-Size*.5:Inset;
    double R0=L+Size,B=Top+Size;
    double Mid=L+.5*Size;
    V2 Min(L,Top),Max(R0,B),Center=(Min+Max)*.5;
    bool Shrink=Sim>=M.ZoneStart;
    double Countdown=(Shrink?M.ZoneEnd:M.ZoneStart)-Sim;
    bool Outside=V::Dist2D(Watch.P,M.Center)>M.Radius;
    C ZoneColor=Outside?Hit:Shrink?Gold:Cool;
    double Range=Global?SeaExtent:Air?FMath::Clamp(Watch.P.Z*2.35,231.,691.):Ride?289.:191.;
    V Origin=Global?V::ZeroVector:Flat(Watch.P);
    Origin.X=FMath::Clamp(Origin.X,-SeaExtent+Range,SeaExtent-Range);
    Origin.Y=FMath::Clamp(Origin.Y,-SeaExtent+Range,SeaExtent-Range);
    double Unit=Size/(Range*2.);
    auto Px=[&](V A)
    {
        V D=A-Origin;return Center+V2(D.Y,-D.X)*Unit;
    };
    auto Inside=[&](V2 P,double Pad)
    {
        return P.X>L+Pad&&P.X<R0-Pad&&P.Y>Top+Pad&&P.Y<B-Pad;
    };
    auto Clamp=[&](V2 P,double Pad)
    {
        V2 Rel=P-Center;
        double K=FMath::Max(1.,FMath::Max(FMath::Abs(Rel.X),FMath::Abs(Rel.Y))/(Size*.5-Pad));
        return Center+Rel/K;
    };
    auto Crop=[&](V2 A,V2 D,C Hue,double Thickness)
    {
        if(Clip(A,D,Min,Max))Segment(A,D,Hue,Thickness);
    };
    auto Circle=[&](V Pos,double Radius0,C Hue,double Thickness,int Resolution,bool Dashed)
    {
        double AsPixels=Radius0*Unit;
        if(AsPixels<.25)return;
        V2 Last=Px(Pos)+V2(0,-AsPixels);
        for(int I=1;I<=Resolution;++I)
        {
            V2 Next=Px(Pos)+Tilt(V2(0,-AsPixels),360.*I/Resolution);
            if(!Dashed||I%2)Crop(Last,Next,Hue,Thickness);
            Last=Next;
        }
    };
    const C TramColor=RGB(0x9cffb1);
    auto Tram=[&](V2 P,double S)
    {
        Segment(P+V2(-10.,-7.)*S,P+V2(10.,-10.)*S,TramColor,1.9*S);
        Segment(P+V2(0.,-8.)*S,P+V2(0.,-3.)*S,TramColor,2.1*S);
        Box(P.X-8.*S,P.Y-4.*S,16.*S,13.*S,TramColor);
        Box(P.X-6.*S,P.Y-2.*S,4.96*S,6.*S,Ink);
        Box(P.X+1.04*S,P.Y-2.*S,4.96*S,6.*S,Ink);
    };
    FDropPlan Plan(M,Watch);
    if(Full)
    {
        Box(0,0,W,H,Op(Ink,.89));
        Ramp(0,0,W*.35,H,Op(Deep,.9),Zero,true);
        Logo(Inset,Top+2.,25.,Cool);
        Write(TEXT("RIPTIDE"),Inset+47.,Top,29.,Paper,Strong,0.,-.25);
        Box(Inset,Top+59.,L-Inset*2.,1.,Op(Mist,.25));
        Write(TEXT("ISLAND CHART"),Inset,Top+96.,14.,Gold,Cond,0.,2.);
        double Sz=FMath::Min(29.,(L-Inset*2.)/Measure(M.IslandName,1.,Strong));
        Write(M.IslandName,Inset,Top+130.,Sz,Paper,Strong);
        Write(FString::Printf(TEXT("SEED   %08X"),uint32(M.Seed)),Inset,Top+183.,14.,Silver,Cond,0.,1.16);
        double Legend=Top+267.;
        auto Row=[&](const Icon& Symbol,C Tint,const TCHAR* Caption)
        {
            Mark(Symbol,Inset+14.,Legend+9.,26.,Tint);
            Write(Caption,Inset+41.,Legend+1.,15.,Paper,Body);
            Legend+=38.;
        };
        Row(Plane?Glyphs::Fly:Glyphs::Arrow,Paper,Plane?TEXT("Jump plane"):TEXT("Your position"));
        Row(Glyphs::Marker,Gold,TEXT("Waypoint"));
        Row(Glyphs::Car,Cool,TEXT("Rover"));
        Row(Glyphs::Bike,Cool,TEXT("Dirt bike"));
        Row(Glyphs::Boat,Cool,TEXT("Speedboat"));
        Row(Glyphs::Jet,Cool,TEXT("Aircraft"));
        Row(Glyphs::Ray,Cool,TEXT("Hovercraft"));
        Row(Glyphs::Case,Gold,TEXT("Supply drop"));
        Row(Glyphs::Case,Cool,TEXT("Reef cache"));
        if(!M.Cables.IsEmpty())
        {
            Tram({Inset+14.,Legend+9.},1.);
            Write(TEXT("Skyline tram"),Inset+41.,Legend+1.,15.,Paper,Body);
        }
        Write(TEXT("SOLO   /   36 PILOTS"),Inset,B-21.,13.,Mist,Cond,0.,1.24);
        double R1=R0+36.;
        Mark(Glyphs::Storm,R1+17.,Top+15.,36.,ZoneColor);
        Write(Shrink?TEXT("STORM CLOSING"):TEXT("EYE SHIFT"),R1+49.,Top+3.,20.,Paper,Strong);
        Write(Timer(Countdown),R1,Top+57.,43.,ZoneColor,Cond,0.,.61);
        Write(FString::Printf(TEXT("PHASE   %02d / 06"),M.Phase+1),R1,Top+126.,14.,Mist,Cond,0.,1.41);
        Box(R1,Top+164.,W-Inset-R1,1.,Op(Mist,.27));
        Ring({R1+14.,Top+213.},11.,RGB(0x8ad8ff),2.);
        Write(TEXT("Storm edge"),R1+42.,Top+205.,15.,Paper,Body);
        Ring({R1+14.,Top+258.},11.,Paper,1.74);
        Write(TEXT("Next safe area"),R1+42.,Top+250.,15.,Paper,Body);
        if(Pilot)
        {
            C Accent=UI.Pinged?Gold:Cool;
            FString Where=Plan.Site?Plan.Site->Name:Plan.Pin.Z>.5?TEXT("OPEN LAND"):TEXT("OPEN WATER");
            Box(R1,Top+293.,W-Inset-R1,1.,Op(Mist,.27));
            Write(UI.Pinged?TEXT("WAYPOINT"):TEXT("CURSOR"),R1,Top+316.,13.,Accent,Cond,0.,1.93);
            double TitleSize=FMath::Min(24.,(W-Inset-R1)/Measure(Where,1.,Strong));
            Write(Where,R1,Top+345.,TitleSize,Paper,Strong,0.,-.19);
            Mark(Glyphs::Pin,R1+13.,Top+401.,28.,Accent);
            Write(Distance(Plan.Range),R1+38.,Top+391.,19.,Accent,Cond,0.,.54);
            if(Plane||Air)
            {
                if(Plane)
                {
                    FString Timing=Plan.Wait<=0.?TEXT("JUMP NOW"):UI.WaitingForInput?
                        TEXT("JUMP AT  ")+Timer(Plan.Wait):TEXT("JUMP IN  ")+Timer(Plan.Wait);
                    Write(Timing,R1,Top+447.,16.,Paper,Cond,0.,1.38);
                }
                Write(Plan.Advice(),R1,Top+478.,14.,Silver,Cond,0.,1.1);
                if(Plane)Guide(TEXT("SPACE"),TEXT("Jump"),R1,B-180.);
            }
            else if(Plan.Site)Write(Plan.Site->Category,R1,Top+446.,14.,Silver,Cond,0.,1.23);
            if(Plan.Site&&Plan.Site->Type==12)
            {
                const auto& Vessel=M.Helios;
                FString Travel=Sim<Vessel.Start?TEXT("DEPARTS  ")+Timer(Vessel.Start-Sim):
                    Sim>=Vessel.End()?FString(TEXT("MOORED")):
                    FString::Printf(TEXT("UNDER WAY   %.0f KM/H"),3.6*Vessel.Speed);
                Write(Travel,R1,Top+511.,13.,RGB(0xffcc75),Cond,0.,1.17);
            }
        }
        if(Pilot)
        {
            Guide(TEXT("LMB"),TEXT("Mark point"),R1,B-134.);
            Guide(TEXT("RMB"),TEXT("Clear point"),R1,B-88.);
        }
        Guide(TEXT("M"),TEXT("Close map"),R1,B-42.);
        Box(L-7,Top-7.,Size+14.,Size+14.,Op(Deep,.84));
        Border(L-7,Top-7.,Size+14.,Size+14.,Op(Mist,.32));
    }
    else
    {
        Box(L-4.,Top-4.,Size+8.,Size+8.,Op(Ink,.72));
        Border(L-4.,Top-4.,Size+8.,Size+8.,Op(Mist,.45));
    }
    Flush();
    V2 UV=V2(.5+Origin.Y/(2.*SeaExtent),.5-Origin.X/(2.*SeaExtent))-V2(Range/(2.*SeaExtent));
    double Span=Range/SeaExtent;
    C MapColor=Full?C(1.02,1.11,1.05,1.):C(1.1,1.15,1.2,.96);
    Raw(Min,{R0,Top},Max,UV,UV+V2(Span,0),UV+V2(Span),MapColor,MapColor,MapColor);
    Raw(Min,Max,{L,B},UV,UV+V2(Span),UV+V2(0,Span),MapColor,MapColor,MapColor);
    Flush(M.Chart);
    if(!Plane)
    {
        V2 P=Px(M.Center);
        double Radius0=M.Radius*Unit;
        C Storm=RGB(0x3363ce,Full?.44:.49);
        if(Radius0<Size*.72+(P-Center).Size())
        {
            for(int I=0;I<FMath::CeilToInt32(Size);I+=2)
            {
                double TY=Top+I;
                double Y0=TY+1.-P.Y;
                double Width=FMath::Sqrt(FMath::Max(0.,Radius0*Radius0-Y0*Y0));
                double A=FMath::Clamp(P.X-Width,L,R0),D=FMath::Clamp(P.X+Width,L,R0);
                Box(L,TY,A-L,2.,Storm);
                Box(D,TY,R0-D,2.,Storm);
            }
        }
        Circle(M.Center,M.Radius,RGB(0x8ad8ff),Full?2.54:2.1,180,false);
    }
    int Divs=Full?8:4;
    for(int I=1;I<Divs;++I)
    {
        double Span0=I*Size/Divs;
        Box(L+Span0,Top,.91,Size,Op(Mist,.16));
        Box(L,Top+Span0,Size,.91,Op(Mist,.16));
    }
    if(Full)
    {
        for(int I=0;I<Divs;++I)
        {
            double Span0=(I+.5)*Size/Divs;
            Write(FString::Chr('A'+I),L+Span0,Top-28.,12.,Silver,Cond,.5);
            Write(Number(I+1),L-20.,Top+Span0-7.,12.,Silver,Cond,.5);
        }
    }
    if(!Plane||Full)
    {
        if(Watch.ForecastFor==M.Phase+1&&M.Apex.NextRadius>1.)
        {
            Circle(M.Apex.Projected,M.Apex.NextRadius,Op(Ink,.79),4.3,96,true);
            Circle(M.Apex.Projected,M.Apex.NextRadius,Gold,2.1,96,true);
            if(Full)
            {
                V2 Label=Px(M.Apex.Projected)-V2(.0,M.Apex.NextRadius*Unit+13.);
                if(Inside(Label,48.))
                {
                    Box(Label.X-47.,Label.Y-10.,94.,20.,Op(Ink,.81));
                    Write(TEXT("FORECAST"),Label.X,Label.Y-6.,12.,Gold,Cond,.5,1.08);
                }
            }
        }
        Circle(M.Target,M.TargetRadius,Op(Ink,.58),3.7,140,false);
        Circle(M.Target,M.TargetRadius,Paper,Full?1.8:1.55,140,false);
        if(V::Dist2D(Watch.P,M.Target)>M.TargetRadius+.1&&!Plane)
        {
            V Edge=M.Target+(Watch.P-M.Target).GetSafeNormal2D()*M.TargetRadius;
            Crop(Px(Watch.P),Px(Edge),Op(Paper,.77),1.4);
        }
    }
    if(Plane)
    {
        V2 A=Px(M.FlightDir*(-149.)),D=Px(M.FlightDir*(-149.+27.4*M.JumpDeadline));
        V2 Next=Px(M.Plane),FlatDir=(D-Next).GetSafeNormal();
        Segment(A,Next,Op(Paper,.33),1.7);
        double Space=Full?15.:8.;
        for(double Len=0.;Len<V2::Distance(Next,D);Len+=Space)
            Segment(Next+FlatDir*Len,Next+FlatDir*(Len+Space*.56),Gold,Full?2.6:1.7);
        Mark(Glyphs::Pip,D.X,D.Y,Full?11.:6.,Gold);
        if(Full&&UI.Pinged)
        {
            V2 Release=Px(Plan.Release);
            Crop(Release,Px(Plan.Pin),Op(Cool,.89),2.);
            if(Plan.Wait>0.)
            {
                Ring(Release,9.,Ink,5.);
                Ring(Release,9.,Cool,2.);
                Mark(Glyphs::Pip,Release.X,Release.Y,8.,Paper);
            }
        }
    }
    const auto& Ship=M.Helios;
    if(Ship.Valid()&&(!Waiting||Full))
    {
        const C Hull=RGB(0xffcc75);
        const V2 P=Px(Ship.At);
        const V2 Ahead(Ship.Axis.Y,-Ship.Axis.X),Beam(-Ahead.Y,Ahead.X);
        const double MapScale=FMath::Max(Full?.278:Global?.129:.34,Unit);
        const double Remain=Ship.Length-Ship.Distance;
        V2 Last=P;
        double Spacing=FMath::Max(2.,(Full?7.4:5.7)/Unit);
        V Tangent;
        for(int I=1;Remain>0.;++I)
        {
            double Step0=FMath::Min(I*Spacing,Remain);
            V2 To=Px(Ship.Along(Ship.Distance+Step0,Tangent));
            if(I%2)
            {
                Crop(Last,To,Op(Ink,.81),Full?4.:3.);
                Crop(Last,To,Op(Hull,.94),Full?1.8:1.47);
            }
            Last=To;
            if(Step0>=Remain)break;
        }
        if(Remain*Unit>MapScale*61.+11.&&Inside(Last,8.))
        {
            Ring(Last,Full?5.1:4.,Ink,3.);
            Ring(Last,Full?5.1:4.,Hull,1.66);
        }
        if(Inside(P,MapScale*55.+3.))
        {
            auto At=[&](double X0,double Y0){return P+Ahead*(X0*MapScale)+Beam*(Y0*MapScale);};
            auto HullShape=[&](double Pad,C Hue)
            {
                Quad(At(-46.-Pad,-16.-Pad),At(26.,-16.-Pad),At(26.,16.+Pad),At(-46.-Pad,16.+Pad),Hue);
                Tri(At(26.,-16.-Pad),At(53.+Pad,.0),At(26.,16.+Pad),Hue);
            };
            HullShape(Full?6.:3.5,Op(Ink,.93));
            HullShape(.0,Hull);
            if(!Global||Full)
            {
                Quad(At(-12.,-8.5),At(16.,-8.5),At(16.,8.5),At(-12.,8.5),Ink);
                Mark(Glyphs::Pip,At(-31.,.0).X,At(-31.,.0).Y,MapScale*13.,Ink);
            }
        }
    }
    if(!Waiting||Full)
    {
        if(Full||!Global)for(const auto& Line:M.Cables)
        {
            if(!Line.Working)continue;
            V2 Start=Px(Line.Pier[0]),End=Px(Line.Pier[1]);
            Crop(Start,End,Op(Ink,.75),Full?4.6:3.3);
            Crop(Start,End,Op(TramColor,.93),Full?2.:1.3);
            for(V2 Stop:{Start,End})
            {
                if(!Inside(Stop,10.))continue;
                Mark(Glyphs::Pip,Stop.X,Stop.Y,Full?26.:19.,Op(Ink,.94));
                Tram(Stop,Full?.8:.59);
            }
            for(const auto& Car:Line.Car)
            {
                V2 Dot=Px(Car.Body.GetLocation());
                if(!Inside(Dot,5.)||(Dot-Start).Size()<13.||(Dot-End).Size()<13.)continue;
                Mark(Glyphs::Pip,Dot.X,Dot.Y,9.,Ink);
                Mark(Glyphs::Pip,Dot.X,Dot.Y,5.1,TramColor);
            }
        }
        for(const auto& Unit0:M.Rides)
        {
            if(!Unit0.Active||Unit0.Driver!=-1)continue;
            if(Global&&Ship.Valid()&&Unit0.P.Z>3.7&&FHelios::AboveDeck(Ship.OnBoard(Unit0.P)))continue;
            V2 P=Px(Unit0.P);
            if(!Inside(P,12.)||(!Full&&(Global||V::Dist2D(Watch.P,Unit0.P)>160.)))continue;
            Mark(Glyphs::Pip,P.X,P.Y,Full?23.:15.,Op(Ink,.82));
            Mark(UnitIcon(Unit0.Kind),P.X,P.Y,Full?16.5:12.5,Cool,Full?0.:Unit0.Yaw);
        }
        if(Full||Watch.Wet||Ride)for(int Id:M.Moorings)
        {
            const auto& Box0=M.Items[Id];
            if(!Box0.Active)continue;
            V2 P=Px(Box0.P);
            if(!Inside(P,10.))continue;
            Mark(Glyphs::Pip,P.X,P.Y,21.,Op(Ink,.89));
            Mark(Glyphs::Case,P.X,P.Y,16.,Cool);
        }
        if(M.Freight.InRange(Sim)&&M.Freight.Announced&&Sim<M.Freight.Release+7.)
        {
            T Craft=M.Freight.Pose(Sim);
            V2 P=Px(Craft.GetTranslation());
            V2 D=Px(M.Freight.Destination);
            if(Sim<M.Freight.Release)
            {
                Crop(P,D,Op(Gold,.65),1.61);
                if(Inside(D,11.))
                {
                    Mark(Glyphs::Pip,D.X,D.Y,26.,Op(Ink,.77));
                    Mark(Glyphs::Case,D.X,D.Y,20.,Gold);
                    Circle(M.Freight.Destination,23.+FMath::Fmod(Sim,1.)*26.,Op(Gold,.71),1.52,40,false);
                }
            }
            if(Inside(P,12.))
            {
                Mark(Glyphs::Fly,P.X,P.Y,Full?31.:24.,Ink,Craft.Rotator().Yaw);
                Mark(Glyphs::Fly,P.X,P.Y,Full?26.:20.,Gold,Craft.Rotator().Yaw);
            }
        }
        for(const auto& It:M.Items)
        {
            if(!It.Active||It.Type!=ELoot::Supply||!It.Beacon)continue;
            V2 P=Px(It.P);
            if(!Inside(P,10.))continue;
            Mark(Glyphs::Pip,P.X,P.Y,24.,Ink);
            Mark(Glyphs::Case,P.X,P.Y,18.,Gold);
        }
    }
    if(Full||(!Global&&!Air))
    {
        struct FLabel
        {
            V2 P;
            double HalfW,HalfH;
        };
        TArray<FLabel,TInlineAllocator<96>> Labels;
        if(Full)
        {
            Labels.Add({Px(Plane?M.Plane:Watch.P),20.,20.});
            if(UI.Pinged)Labels.Add({Px(UI.Marker),15.,15.});
            for(auto& Line:M.Cables)if(Line.Working)
                for(auto& Stop:Line.Pier)Labels.Add({Px(Stop),11.,11.});
            for(auto& Vehicle:M.Rides)
                if(Vehicle.Active&&Vehicle.Driver<0)Labels.Add({Px(Vehicle.P),10.,10.});
        }
        for(const auto& Site:M.Sites)
        {
            V2 P=Px(Site.Pos);
            double Sz=Full?13.5:10.;
            double Len=Measure(Site.Name,Sz,Cond,.66);
            if(!Inside(P,Full?8.:Len*.5+2.))continue;
            if(!Full&&((P-Center).Size()<32.||Site.Type==12))continue;
            V2 Position=P;
            if(Full)
            {
                double Half=Len*.5+5.;
                double Cost=1.e9;
                // Prefer a short offset below the point. Keep siblings and
                // vehicle symbols legible when multiple islands share a bay.
                const V2 Slots[]={
                    V2(0,32.),V2(0,-32.),V2(0,47.),V2(0,-47.),
                    V2(-Half-17.,0.),V2(Half+17.,0.),
                    V2(-Half-6.,28.),V2(Half+6.,28.),V2(-Half-6.,-28.),V2(Half+6.,-28.),
                    V2(0.,64.),V2(0.,-64.)};
                for(int I=0;I<UE_ARRAY_COUNT(Slots);++I)
                {
                    V2 Q=P+Slots[I];
                    double Weight=I*1.8;
                    Q.X=FMath::Clamp(Q.X,L+Half,R0-Half);
                    Q.Y=FMath::Clamp(Q.Y,Top+13.,B-13.);
                    Weight+=V2::Distance(Q,P+Slots[I]);
                    for(const auto& Other:Labels)
                    {
                        double DX=Half+Other.HalfW+3.-FMath::Abs(Q.X-Other.P.X);
                        double DY=13.+Other.HalfH-FMath::Abs(Q.Y-Other.P.Y);
                        if(DX>0&&DY>0)Weight+=76.+DX*DY;
                    }
                    if(Weight<Cost){Position=Q;Cost=Weight;}
                    if(Cost<.01)break;
                }
                Labels.Add({Position,Half,12.});
                if(V2::Distance(Position,P)>43.)
                {
                    V2 D=(Position-P).GetSafeNormal();
                    Segment(P+D*8.,Position,Op(Paper,.46),1.25);
                }
            }
            double CX=FMath::Clamp(Position.X,L+Len*.5+5.,R0-Len*.5-5.);
            Box(CX-Len*.5-4.,Position.Y-Sz*.5-4.,Len+8.,Sz+8.,Op(Ink,.76));
            Write(Site.Name,CX,Position.Y-Sz*.5,Sz,Paper,Cond,.5,.66);
        }
    }
    const auto& Flow=M.Spout;
    if(Flow.WeatherCall&&Sim<Flow.Arrival+Flow.Duration&&!Plane)
    {
        C Sky=RGB(0x9fe5f7);
        double Progress=Sat((Sim-Flow.Arrival)/Flow.Duration);
        V2 Start=Px(Flow.At);
        V2 Last=Start;
        for(int I=1;I<=22;++I)
        {
            V2 To=Px(Flow.Point(Mix(Progress,1.,I/22.)));
            if(I%2)
            {
                Crop(Last,To,Op(Ink,.87),4.);
                Crop(Last,To,Sky,1.51);
            }
            Last=To;
        }
        Circle(Flow.At,32.4,Op(Sky,.72),1.6,32,false);
        if(Inside(Start,13.))
        {
            Mark(Glyphs::Pip,Start.X,Start.Y,24.,Ink);
            Mark(Glyphs::Storm,Start.X,Start.Y,19.,Sky,-Sim*61.);
        }
        if(Full)
        {
            double Y0=Top+637.;
            Mark(Glyphs::Storm,Inset+14.,Y0+10.,26.,Sky,-Sim*61.);
            Write(TEXT("Waterspout"),Inset+41.,Y0,15.,Sky,Body);
            Write(Sim<Flow.Arrival?TEXT("Forming offshore"):TEXT("Ride with SPACE"),Inset+41.,Y0+24.,13.,Mist,Body);
        }
    }
    if(!Plane&&Sim-M.SignalTime<9.)
    {
        double Age=Sim-M.SignalTime;
        C Amber=RGB(0xff8a59,Step(9.,6.5,Age));
        for(auto& Echo:M.Signals)
        {
            if(Echo.Index==M.Focus||!M.Agents[Echo.Index].Alive())continue;
            V2 P=Px(Echo.CellCenter);
            double Extent=36.*Unit;
            if(Inside(P,-Extent))
            {
                double Left=FMath::Max(L,P.X-Extent),Right=FMath::Min(R0,P.X+Extent);
                double Y0=FMath::Max(Top,P.Y-Extent),Y1=FMath::Min(B,P.Y+Extent);
                Box(Left,Y0,Right-Left,Y1-Y0,Op(Amber,Amber.A*.24));
                Border(Left,Y0,Right-Left,Y1-Y0,Amber,1.58);
                Circle(Echo.CellCenter,6.+FMath::Fmod(Age,1.5)*29.,Op(Amber,Amber.A*.65),1.8,32,false);
            }
            else if(!Full)
            {
                V2 Q=Clamp(P,9.);
                V2 D=(P-Center).GetSafeNormal();
                Tri(Q+D*7.,Q+Tilt(D,139.)*8.,Q+Tilt(D,-139.)*8.,Amber);
            }
        }
        double Banner=Full?Top:B-21.;
        Box(L,Banner,Full?150.:111.,Full?24.:21.,Op(Ink,.89*Amber.A));
        Write(TEXT("EYEWALL SCAN"),L+10.,Banner+6.,Full?13.:11.,Amber,Cond,0.,1.4);
    }
    V2 You=Clamp(Px(Plane?M.Plane:Watch.P),8.);
    double Facing=Plane?M.PlaneYaw:Eye.Angles.Yaw;
    if(!Plane)
    {
        V2 D=Tilt({0,-1},Facing);
        Tri(You,You+Tilt(D,-39.)*(Full?33.:31.),You+Tilt(D,39.)*(Full?33.:31.),Op(Cool,.34));
    }
    auto& Symbol=Plane?Glyphs::Fly:Glyphs::Arrow;
    double MarkSize=Plane?(Full?37.:25.):Full?24.:19.;
    Mark(Symbol,You.X,You.Y,MarkSize+5.,Ink,Facing);
    Mark(Symbol,You.X,You.Y,MarkSize,Paper,Facing);
    if(UI.Pinged)
    {
        V2 Target=Clamp(Px(UI.Marker),8.);
        Mark(Glyphs::Marker,Target.X,Target.Y,Full?32.:22.,Ink);
        Mark(Glyphs::Marker,Target.X,Target.Y,Full?28.:18.,Gold);
    }
    if(Full)
    {
        if(Pilot)
        {
            V2 Mouse=Center+V2(UI.MapX,UI.MapY)*(Size*.5);
            for(V2 Dir0:{V2(-1,0),V2(0,1),V2(0,-1),V2(1,0)})
            {
                Segment(Mouse+Dir0*4.,Mouse+Dir0*14.,Ink,4.);
                Segment(Mouse+Dir0*4.,Mouse+Dir0*14.,Paper,2.);
            }
            Mark(Glyphs::Pip,Mouse.X,Mouse.Y,4.,Gold);
        }
        Box(L,B+21.,Size*250./2304.,2.,Paper);
        Box(L,B+16.,2.,7.,Paper);Box(L+Size*250./2304.,B+16.,2.,7.,Paper);
        Write(TEXT("250 M"),L+Size*250./2304.+13.,B+14.,11.,Mist,Cond,0.,1.);
        Write(TEXT("NORTH UP"),R0,B+14.,11.,Mist,Cond,1.,1.);
    }
    else
    {
        Box(Mid-10.,Top-4.,20.,19.,Op(Ink,.9));
        Write(TEXT("N"),Mid,Top-.64,11.,Gold,Cond,.5);
        for(int I:{0,1})for(int J:{0,1})
        {
            double LX=I==0?L-4.:R0+2.,TY=J==0?Top-4.:B+2.;
            Box(LX,TY,2.,2.,Paper);
        }
        if(!Plane)Key(TEXT("M"),R0-22.,B-22.,22.);
        double Base=B+10.;
        Box(L-4.,Base,Size+8.,32.,Op(Ink,.79));
        if(Plane)
        {
            Mark(Glyphs::Players,L+17.,Base+16.,20.,Paper);
            Write(Number(M.Alive)+TEXT(" PILOTS"),L+35.,Base+9.,14.,Paper,Cond,0.,.87);
            Mark(Glyphs::Fly,R0-61.,Base+16.,21.,Gold);
            Write(Timer(M.JumpDeadline-Sim),R0-8.,Base+8.,15.,Gold,Cond,1.);
        }
        else
        {
            Mark(Glyphs::Storm,L+14.,Base+16.,20.,ZoneColor);
            Write(Timer(Countdown),L+30.,Base+9.,14.,ZoneColor,Cond,0.,.36);
            Mark(Glyphs::Players,Mid-3.,Base+16.,20.,Paper);
            Write(Number(M.Alive),Mid+12.,Base+8.,15.,Paper,Cond);
            Mark(Glyphs::Elim,R0-39.,Base+16.,19.,Gold);
            Write(Number(Watch.Kills),R0-8.,Base+8.,15.,Paper,Cond,1.);
        }
    }
}
}
