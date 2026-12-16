#include "Display.h"
#include "Misc/FileHelper.h"
#include "Misc/Compression.h"
#include "Misc/Paths.h"
#include "Engine/Canvas.h"

namespace Tide
{
void FMatch::Draw(ATideHUD* HUD)
{
    UCanvas* Canvas=HUD->Surface();
    if(!Canvas||Canvas->SizeX<=0||Canvas->SizeY<=0)return;
    if(!Atlas)
    {
        constexpr int N=Glyphs::Side;
        TArray<uint8> Packed,Raw;
        Raw.SetNumUninitialized(N*N);
        FString Path=FPaths::ProjectContentDir()/TEXT("Raw/hud.tide");
        if(!FFileHelper::LoadFileToArray(Packed,*Path)||!FCompression::UncompressMemory(NAME_Zlib,Raw.GetData(),Raw.Num(),Packed.GetData(),Packed.Num()))
        {
            UE_LOG(LogTemp,Error,TEXT("Could not load UI from %s"),*Path);
            return;
        }
        Atlas=UTexture2D::CreateTransient(N,N,PF_B8G8R8A8);
        auto& Bulk=Atlas->GetPlatformData()->Mips[0].BulkData;
        auto* Pixels=static_cast<FColor*>(Bulk.Lock(LOCK_READ_WRITE));
        for(int I=0;I<N*N;++I) Pixels[I]=FColor(255,255,255,Raw[I]);
        Bulk.Unlock();
        Atlas->SRGB=false;
        Atlas->NeverStream=true;
        Atlas->Filter=TF_Bilinear;
        Atlas->UpdateResource();
        Owner->Resources.Add(Atlas);
    }
    Print::FDisplay Ink(*this,Canvas);
    Ink.Paint();
    Ink.Flush();
}

namespace Print
{
void FDisplay::Paint()
{
    if(M.Photo.Open){Viewfinder();return;}
    if(UI.Paused)
    {
        if(UI.Instructions)Controls();
        else Paused();
    }
    else if(M.Ended&&M.History.Open)Review();
    else if(UI.Map)Chart(true);
    else if(M.Ended)Result();
    else
    {
        Ramp(0,0,W,115.,Op(Ink,Plane?.24:.53),Zero);
        Ramp(0,H-165.,W,165.,Zero,Op(Ink,Plane?.64:.52));
        if(!Plane||!UI.WaitingForInput)Compass();
        WorldMarkers();
        Chart(false);
        if(Plane)InFlight();
        else if(Air){if(M.Time-Watch.Launch>.43)Descent();}
        else if(Ride)Vehicle();
        else
        {
            Status();Gear();
        }
        if(!Air&&!Plane&&!Watch.Mantle.Active())Crosshair();
        if(!Plane)Journal();
        if(Pilot)Reactions();
        else Result();
    }
    if(UI.Pointing&&!UI.Instructions&&!UI.Map&&(UI.Paused||M.Ended))
    {
        auto Arrow=[&](V2 P,double Size,C Tone)
        {
            V2 A=P+V2(.09,1.)*Size,B=P+V2(.4,.69)*Size,D=P+V2(.84,.59)*Size;
            Tri(P,A,B,Tone);Tri(P,B,D,Tone);
            Segment(P+V2(.35,.47)*Size,P+V2(.647,1.04)*Size,Tone,Size*.164);
        };
        Arrow(UI.Cursor,25.,Ink);
        Arrow(UI.Cursor+V2(2.5,4.6),17.6,Paper);
    }
    if(M.Options.ShowFPS)
    {
        FString Value=Number(1./FMath::Max(.0001,M.Smoothed))+TEXT(" FPS");
        Box(5.,5.,69.,22.,Op(Ink,.76));Write(Value,39.,10.,12.,Cool,Cond,.5);
    }
}

void FDisplay::Compass()
{
    static const TCHAR* Headings[]={TEXT("N"),TEXT("NE"),TEXT("E"),TEXT("SE"),TEXT("S"),TEXT("SW"),TEXT("W"),TEXT("NW")};
    const double Az=FMath::Fmod(Eye.Angles.Yaw+720.,360.);
    double Dots=6.5;
    int First=FMath::FloorToInt32((Az-51.)/5.)*5;
    for(int I=First;I<Az+53;I+=5)
    {
        double Screen=X+(I-Az)*Dots;
        double Dist=FMath::Abs(Screen-X);
        double Fade=Step(331.,206.,Dist);
        int Bearing=(I+360)%360;
        bool Cardinal=Bearing%45==0;
        bool Numeric=Bearing%15==0;
        if(Dist<28.)continue;
        double Height0=Cardinal?11.:Numeric?8.:4.;
        Box(Screen-.85,30.,1.7,Height0+1.55,Op(Ink,.56*Fade));
        Box(Screen-.85,30.,1.7,Height0,Op(Paper,.93*Fade));
        if(Numeric)
        {
            FString Label=Cardinal?FString(Headings[Bearing/45]):Number(Bearing);
            Write(Label,Screen,45.,Cardinal?15.:12.,Op(Bearing==0?Gold:Paper,Fade*(Cardinal?1.:.77)),Cond,.5,.5,true);
        }
    }
    Blade(X-30.,26.,56.,29.,Op(Ink,.76),4.);
    Tri({X-5.,20.},{X+5.,20.},{X,25.},Gold);
    Write(FString::Printf(TEXT("%03d"),FMath::RoundToInt32(Az)%360),X,32.,16.,Paper,Cond,.5,.71);
    if(UI.Pinged)
    {
        double Heading=R::NormalizeAxis(AngleTo(UI.Marker-Watch.P)-Az);
        double Pos=X+FMath::Clamp(Heading*Dots,-323.,323.);
        Mark(Glyphs::Marker,Pos,68.,19.,Gold);
    }
    if(!Plane&&M.Radius>1.)
    {
        double D=V::Dist2D(M.Center,Watch.P);
        if(D>M.Radius-9.)
        {
            double Heading=R::NormalizeAxis(AngleTo(M.Center-Watch.P)-Az);
            double Pos=X+FMath::Clamp(Heading*Dots,-316.,316.);
            Mark(Glyphs::Arrow,Pos,76.,20.,Cool,Heading);
            Write(Distance(D-M.Radius+10.),Pos,92.,13.,Cool,Cond,.5,0.,true);
        }
    }
}

void FDisplay::InFlight()
{
    if(UI.Pinged)
    {
        FDropPlan Plan(M,Watch);
        FString Timing=Plan.Wait<=0.?TEXT("JUMP NOW"):UI.WaitingForInput?
            TEXT("JUMP AT  ")+Timer(Plan.Wait):TEXT("JUMP IN  ")+Timer(Plan.Wait);
        const double Cx=W-Inset-99.;
        Box(Cx-103.,288.,207.,56.,Op(Ink,.71));
        Write(Timing,Cx,297.,16.,Gold,Cond,.5,.75,true);
        Write(Plan.Advice(),Cx,322.,12.,Paper,Cond,.5,1.04,true);
    }
    if(UI.WaitingForInput)
    {
        double L=Inset+6.;
        Logo(L,H-173.,43.,Cool);
        Write(TEXT("RIPTIDE"),L+71.,H-181.,56.,Paper,Strong,0.,-1.42,true);
        Write(TEXT("SOLO   /   BATTLE ROYALE"),L+2.,H-105.,15.,Gold,Cond,0.,2.15,true);
        Write(M.IslandName,L+2.,H-73.,19.,Paper,Body,0.,.27,true);
        double A=H-140.;
        constexpr double Width=246.;
        double P=X-Width*.5;
        Blade(P-8,A+5.,Width+2.,53.,Op(Ink,.7),16.);
        Blade(P-7,A,Width,53.,Gold,16.);
        Box(P+19.,A+12.,64.,29.,Ink);
        Write(TEXT("SPACE"),P+51.,A+19.,14.,Paper,Cond,.5,.75);
        Write(TEXT("JUMP"),P+96.,A+14.,25.,Ink,Strong,0.,.08);
        Mark(Glyphs::Drop,P+211.,A+26.+FMath::Sin(Clock*5.)*1.76,26.,Ink);
        Guide(TEXT("W"),TEXT("Start flight"),X-91.,H-66.);
        double L2=W-Inset-153.;
        Guide(TEXT("M"),TEXT("Island map"),L2,H-104.);
        Guide(TEXT("F1"),TEXT("Controls"),L2,H-68.);
    }
    else
    {
        double Remain=FMath::Max(.0,M.JumpDeadline-Sim);
        double L=Inset;
        Mark(Glyphs::Fly,L+25.,H-93.,51.,Paper,0.);
        Write(TEXT("KESTREL 03"),L+65.,H-115.,20.,Paper,Strong,0.,.43,true);
        Write(M.IslandName,L+65.,H-85.,14.,Cool,Cond,0.,1.8,true);
        Meter(L,H-47.,261.,4.,Remain/M.JumpDeadline,Gold);
        Blade(X-144.,H-132.,280.,49.,Shade,9.);
        Key(TEXT("SPACE"),X-118.,H-121.,27.,Ink,Gold);
        Write(TEXT("JUMP"),X-39.,H-118.,21.,Paper,Strong);
        Box(X+37.,H-120.,1.,25.,Op(Paper,.36));
        Write(Timer(Remain),X+81.,H-119.,23.,Remain<6.?Hit:Gold,Cond,.5);
        Guide(TEXT("M"),TEXT("Choose landing"),X-108.,H-69.);
        Guide(TEXT("F1"),TEXT("Controls"),W-Inset-146.,H-70.);
    }
}

void FDisplay::Descent()
{
    const bool Chute=Watch.State==EState::Chute;
    bool Twister=!Chute&&Watch.Join==Watch.GustAt&&M.Time-Watch.GustAt<3.55;
    bool Rising=Twister||(!Chute&&M.Time-Watch.LiftAt<3.36&&Watch.Join==Watch.LiftAt);
    bool InShaft=Rising&&(Twister?M.Time-Watch.GustAt<=1.17:Watch.P.Z-M.SpringPoint.Z<=57.);
    double Altitude=FMath::Max(0.,Watch.P.Z-FMath::Max(0.,M.Floor(Watch.P,Watch.P.Z+.1)));
    double SP=FMath::Abs(Watch.Velocity.Z);
    const double L=W-Inset-259.;
    const double Top=Y-102.;
    Ramp(L-16.,Top-18.,145.,244.,Op(Ink,.46),Zero,true);
    for(int I=0;I<=24;++I)
    {
        double U=I/24.;
        bool Major=(I%6)==0;
        double Size=Major?18.:8.;
        Box(L,Top+U*207.,Size,Major?2.:1.3,Op(Paper,Major?.79:.46));
    }
    double Normal=Sat(Altitude/320.);
    double Height0=207.*(1.-Normal);
    Box(L-5.,Top,2.,207.,Op(Paper,.48));
    Box(L-6.,Top+Height0,4.,207.-Height0,Cool);
    Tri({L-18.,Top+Height0-6.},{L-18.,Top+Height0+6.},{L-7.,Top+Height0},Gold);
    Write(TEXT("ALT"),L+31.,Top+34.,14.,Mist,Cond,0.,1.9,true);
    Write(Number(Altitude),L+30.,Top+57.,31.,Paper,Cond,0.,.15,true);
    Write(TEXT("M"),L+36.+Measure(Number(Altitude),31.),Top+75.,14.,Cool,Cond,0.,0.,true);
    Write(Rising?TEXT("RISING"):TEXT("DESCENT"),L+31.,Top+125.,13.,Mist,Cond,0.,1.63,true);
    Write(Number(SP)+TEXT(" M/S"),L+31.,Top+149.,20.,Paper,Cond,0.,.28,true);
    if(UI.Pinged)
    {
        FDropPlan Plan(M,Watch);
        if(!InShaft&&Plan.Range>42.&&Altitude>16.)
        {
            FString Text=Chute&&Plan.Glide<.59?TEXT("C   SINK"):Chute&&Plan.Glide<2.8?
                TEXT("W   GLIDE"):Chute?TEXT("W + RMB   FLOAT"):Plan.Glide>1.3?
                TEXT("SPACE   OPEN NOW"):TEXT("W   STEER");
            double Len=Measure(Text,14.,Cond,.82);
            Box(Inset,H-164.,Len+30.,32.,Op(Ink,.67));
            Write(Text,Inset+15.,H-155.,14.,Gold,Cond,.0,.82);
        }
    }
    Mark(Chute?Glyphs::Chute:Glyphs::Drop,Inset+24.,H-90.,47.,Cool);
    Write(Twister?TEXT("WATERSPOUT"):Rising?TEXT("UPDRAFT"):Chute?TEXT("CANOPY"):TEXT("FREEFALL"),Inset+60.,H-110.,24.,Paper,Strong,0.,0.,true);
    Write(InShaft?(Twister?TEXT("CATCHING THE WIND"):TEXT("CLEARING THE STACK")):TEXT("WASD    STEER"),Inset+61.,H-72.,14.,Mist,Cond,0.,1.2,true);
    if(InShaft)return;
    if(!Chute||Altitude>88.)
    {
        Blade(X-126.,H-114.,243.,46.,Shade,9.);
        Key(TEXT("SPACE"),X-107.,H-104.,26.,Ink,Gold);
        Write(Chute?TEXT("CUT LINES"):TEXT("DEPLOY"),X-27.,H-101.,19.,Paper,Cond,0.,.88);
    }
    else Write(TEXT("AUTO LANDING"),X,H-108.,17.,Cool,Cond,.5,2.,true);
    if(Chute)
    {
        double Next=Guide(TEXT("C"),TEXT("Sink"),X-136.,H-53.);
        Guide(TEXT("RMB"),TEXT("Float"),Next,H-53.);
    }
    else if(!Rising)Guide(TEXT("SHIFT"),TEXT("Dive faster"),X-95.,H-53.);
}

void FDisplay::Status()
{
    double L=Inset,T0=H-Inset-110.;
    if(Watch.Stamina<.996)
    {
        Meter(L+43.,T0-9.,231.,3.5,Watch.Stamina,Gold);
    }
    double Health=Sat(Watch.HP*.01),Shield=Sat(Watch.Shield*.01);
    C Hue=Health<.31?Hit:Cool;
    Ramp(L-9,T0-8.,362.,81.,Op(Ink,.7),Zero,true);
    Mark(Glyphs::Plate,L+17.,T0+15.,24.,Wave);
    Mark(Glyphs::Heart,L+17.,T0+49.,25.,Hue);
    Meter(L+42.,T0+9.,225.,12.,Shield,Wave,4);
    Meter(L+42.,T0+39.,225.,20.,Health,Hue,4);
    Write(Number(Watch.Shield),L+278.,T0+5.,18.,Paper,Cond,0.,.55,true);
    Write(Number(Watch.HP),L+278.,T0+36.,23.,Paper,Cond,0.,.55,true);
    double B=T0+81.;
    if(Watch.Submerging)return;
    Mark(Glyphs::Med,L+18.,B+12.,27.,Paper);
    Write(Number(Watch.Medkits),L+41.,B+3.,18.,Paper,Cond,0.,.0,true);
    Key(TEXT("H"),L+65.,B,24.);
    Box(L+108.,B+2.,1.5,20.,Op(Paper,.5));
    Mark(Glyphs::Burst,L+142.,B+12.,29.,Watch.Boost>.0?Mist:Gold);
    if(Watch.Boost>0.)Ring({L+142.,B+12.},17.,Gold,2.1,-90.,360.*(1.-Watch.Boost/14.));
    Key(TEXT("Q"),L+168.,B,24.);
    Write(Watch.Boost>0.?Number(FMath::CeilToInt32(Watch.Boost))+TEXT(" S"):TEXT("PULSE"),L+203.,B+5.,14.,Watch.Boost>0.?Mist:Gold,Cond,0.,1.05,true);
    if(Pilot&&Watch.HP<40.&&Watch.Med<=0.&&Watch.Medkits>0)
        Write(TEXT("H   APPLY PATCH"),L,T0-41.,16.,Hit,Cond,0.,1.5,true);
}

void FDisplay::Gear()
{
    auto& Held=Watch.Held();
    double Right=W-Inset;
    if(Watch.Wet&&Watch.Ladder<0)
    {
        const double Depth=FMath::Max(0.,-Watch.Eyes().Z);
        if(Watch.Submerging||Watch.AirSupply<.998)
        {
            const C AirColor=Watch.AirSupply<.25?Gold:Cool;
            double Base=H-Inset;
            Ramp(Right-296.,Base-126.,304.,126.,Zero,Op(Ink,.76),true);
            Write(Watch.Returning?TEXT("RESURFACING"):TEXT("SUIT AIR"),Right-218.,Base-112.,16.,AirColor,Cond,0.,.94,true);
            Write(Number(Watch.AirSupply*100.)+TEXT("%"),Right,Base-116.,20.,Paper,Strong,1.,.04,true);
            Meter(Right-218.,Base-81.,218.,10.,Watch.AirSupply,AirColor,8);
            Write(FString::Printf(TEXT("DEPTH   %.1f M"),Depth),Right,Base-51.,16.,Paper,Cond,1.,1.1,true);
        }
        if(Pilot&&M.Prompt.IsEmpty())
        {
            if(Watch.Submerging)
            {
                double Next=Guide(TEXT("C"),TEXT("Dive"),X-201.,H-59.);
                Next=Guide(TEXT("SPACE"),TEXT("Rise"),Next,H-59.);
                Guide(TEXT("SHIFT"),TEXT("Swim fast"),Next,H-59.);
            }
            else if(M.Height(Watch.P)<-1.42&&Watch.AirSupply>=.096)
            {
                double Next=Guide(TEXT("C"),TEXT("Dive"),X-144.,H-59.);
                Guide(TEXT("SHIFT"),TEXT("Swim fast"),Next,H-59.);
            }
        }
        if(Watch.Submerging)return;
    }
    if(Held.Id==-1)
    {
        if(Watch.Gear[1-Watch.Slot].Id!=-1)Guide(TEXT("X"),TEXT("Equip gear"),Right-206.,H-87.);
        else
        {
            Write(TEXT("SCAVENGE"),Right,H-117.,25.,Paper,Strong,1.,.04,true);
            Write(TEXT("Look for lit supply cases"),Right,H-78.,14.,Paper,Body,1.,0.,true);
        }
        return;
    }
    const auto& K=Kit(Held.Id);
    C Hue=RGB(Rarity(Held.Level));
    double B=H-Inset;
    double L=Right-296.;
    Blade(L-8,B-74.,293.,74.,Op(Ink,.86),15.);
    Blade(L-8,B-74.,6.,74.,Hue,15.);
    Mark(GearIcon(Held.Id),L+72.,B-38.,Held.Id==4?69.:99.,Paper);
    Key(Number(Watch.Slot+1),L+9.,B-67.,20.,Ink,Hue);
    Write(K.Name,L+131.,B-60.,20.,Paper,Strong,0.,.15);
    Write(Tier(Held.Level),L+132.,B-32.,12.,Hue,Cond,0.,1.1);
    Write(Number(Held.Charges),Right-17.,B-64.,30.,Held.Charges<=K.Capacity*.2?Hit:Paper,Cond,1.);
    Write(Number(Watch.Energy),Right-17.,B-27.,14.,Mist,Cond,1.,.43);
    Meter(L+10.,B-5.,274.,4.,double(Held.Charges)/K.Capacity,RGB(K.Color),K.Capacity);
    auto& Other=Watch.Gear[1-Watch.Slot];
    double Width=Other.Id<0?94.:169.;
    Blade(Right-Width-7.,B-123.,Width,41.,Op(Ink,.74),9.);
    Key(Number(2-Watch.Slot),Right-Width+8.,B-114.,22.,Other.Id<0?Silver:Paper);
    if(Other.Id<0)Write(TEXT("--"),Right-25.,B-109.,14.,Silver,Cond,.5);
    else
    {
        Mark(GearIcon(Other.Id),Right-Width+73.,B-103.,Other.Id==4?36.:64.,RGB(Rarity(Other.Level)));
        Write(Number(Other.Charges),Right-19.,B-112.,18.,Paper,Cond,1.);
    }
    if(Held.Id==4&&M.Time-Watch.ReturnAt<.73)
    {
        double Rise=B-157.-Step(.0,.71,M.Time-Watch.ReturnAt)*8.;
        double Fade=Step(.73,.38,M.Time-Watch.ReturnAt);
        Blade(Right-152.,Rise-4.,137.,25.,Op(Ink,.79*Fade),7.);
        Write(TEXT("DISC CAUGHT    +1"),Right-22.,Rise,15.,Op(RGB(0xffacd6),Fade),Cond,1.,1.,true);
    }
    else if(Held.Charges<=0&&Watch.Load<=0.&&Watch.Energy<1)
        Write(TEXT("EMPTY"),Right,B-154.,16.,Hit,Cond,1.,1.,true);
}

void FDisplay::Vehicle()
{
    const auto& U=M.Rides[Watch.Vehicle];
    double L=Inset+5.,B=H-Inset;
    const double R0=W-Inset;
    const bool Instrumented=UI.FirstDrive&&U.Kind!=EVehicle::Bike&&U.Kind!=EVehicle::Ray;
    const double HeadTurn=FMath::Abs(R::NormalizeAxis(Watch.Yaw-U.Yaw));
    const bool Visible=Instrumented&&HeadTurn<19.&&Watch.Pitch<7.5&&M.Look.Fov>87.&&M.Look.Aspect<2.01;
    if(!Visible)
    {
        Ramp(L-14.,B-132.,360.,134.,Op(Ink,.79),Zero,true);
        Mark(UnitIcon(U.Kind),L+27.,B-105.,46.,Cool);
        Write(VehicleName(U.Kind),L+68.,B-118.,24.,Paper,Strong);
        Write(TEXT("HULL"),L,B-75.,14.,Mist,Cond,0.,.96);
        Write(TEXT("BOOST"),L,B-40.,14.,Mist,Cond,0.,.96);
        Meter(L+69.,B-75.,204.,15.,U.Hull/MaxHull(U.Kind),U.Hull<85?Hit:Cool,5);
        Meter(L+69.,B-39.,204.,12.,U.Boost,Gold);
        Write(Number(U.Vel.Size()*3.6),R0-67.,B-109.,56.,Paper,Strong,1.,-.9,true);
        Write(TEXT("KM/H"),R0,B-73.,17.,Cool,Cond,1.,.5,true);
    }
    else if(U.Hull/MaxHull(U.Kind)<.29)
    {
        Mark(UnitIcon(U.Kind),L+19.,B-37.,32.,Hit);
        Write(TEXT("HULL CRITICAL"),L+45.,B-43.,16.,Hit,Cond,0.,.77,true);
    }
    if(U.Kind==EVehicle::Jet)
    {
        double Clearance=U.P.Z-FMath::Max(0.,M.Height(U.P));
        const C Color=Clearance<7.?Hit:Gold;
        Write(TEXT("AGL   ")+Distance(Clearance),R0,B-(Visible?81.:148.),17.,Color,Cond,1.,.94,true);
    }
    double A=Guide(TEXT("V"),UI.FirstDrive?TEXT("Chase"):TEXT("Cockpit"),R0-233.,B-31.);
    Guide(TEXT("E"),TEXT("Exit"),A,B-31.);
    if(U.Kind==EVehicle::Jet)
    {
        double Next=Guide(TEXT("SPACE"),TEXT("Climb"),X-150.,B-27.);
        Guide(TEXT("C"),TEXT("Descend"),Next,B-27.);
    }
    else if(U.Kind==EVehicle::Ray)
    {
        double Next=Guide(TEXT("SPACE"),TEXT("Hop"),X-135.,B-27.);
        Guide(TEXT("C"),TEXT("Brake"),Next,B-27.);
        bool Ready=HopReady(U,M.Time);
        Write(Ready?TEXT("HOP READY"):U.Airborne>.086?TEXT("AIRBORNE"):TEXT("CHARGING"),
            L+273.,B-112.,14.,Ready?Cool:Mist,Cond,1.,.51);
        Box(L+69.+204.*.31-1.,B-41.,2.,16.,Paper);
    }
    else Guide(TEXT("SPACE"),TEXT("Brake"),X-86.,B-27.);
}
}
}
