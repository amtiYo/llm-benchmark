#include "Display.h"

namespace Tide::Print
{
void FDisplay::Paused()
{
    Box(0,0,W,H,Op(Ink,.49));
    Ramp(0,0,W*.78,H,Op(Ink,.95),Op(Ink,.0),true);
    Blade(-96.,0.,687.,H,Op(Ink,.90),84.);
    Blade(592.,0.,3.2,H,Op(Cool,.44),84.);
    const double L=68.;
    double Top=Y-365.;
    Logo(L,Top+4.,33.,Cool);
    Write(TEXT("PAUSED"),L+62.,Top,39.,Paper,Strong,0.,-.64);
    Write(M.IslandName,L,Top+69.,15.,Gold,Cond,0.,1.66);
    Write(Timer(Sim),L+475.,Top+65.,20.,Paper,Cond,1.,.32);
    FMenuLayout Menu(W,H);
    auto& O=M.Options;
    const TCHAR* Difficulty[]={TEXT("Rookie"),TEXT("Regular"),TEXT("Veteran")};
    const TCHAR* Detail[]={TEXT("Low"),TEXT("Balanced"),TEXT("High")};
    const TCHAR* Labels[]={
        TEXT("Resume"),TEXT("Controls"),TEXT("Look sensitivity"),TEXT("Invert vertical look"),
        TEXT("Field of view"),TEXT("Bot difficulty"),TEXT("Master volume"),TEXT("Music volume"),
        TEXT("Render scale"),TEXT("World detail"),TEXT("Show frame rate"),TEXT("New island"),TEXT("Quit game")
    };
    FString Values[]={
        TEXT(""),TEXT(""),FString::Printf(TEXT("%.1fx"),O.Sensitivity),O.Invert?TEXT("On"):TEXT("Off"),
        Number(O.Fov),Difficulty[O.Difficulty],Number(O.Volume*100.)+TEXT("%"),Number(O.Music*100.)+TEXT("%"),
        Number(O.Scale)+TEXT("%"),Detail[O.Detail],O.ShowFPS?TEXT("On"):TEXT("Off"),TEXT(""),TEXT("")
    };
    for(int I=0;I<13;++I)
    {
        if(I==2||I==6||I==11)
        {
            Box(L,Top+4.,467.,1.1,Op(Mist,.25));Top+=17.;
        }
        Top=Menu.Top(I);
        bool Active=UI.Menu==I;
        if(Active)
        {
            Blade(L-19.,Top-8.,494.,37.,Gold,6.);
            Blade(L-29.,Top-8.,5.,37.,Gold,6.);
        }
        Write(Labels[I],L,Top+2.,15.4,Active?Ink:Paper,Body);
        bool Toggle=!Values[I].IsEmpty();
        if(Toggle)
        {
            double K=L+436.;
            Write(Values[I],K,Top+1.,16.,Active?Ink:Cool,Body,1.);
            if(Active)
            {
                double A=K-Measure(Values[I],16.,Body)-23.;
                Write(TEXT("<"),A,Top+1.,16.,Ink,Cond);
                Write(TEXT(">"),K+14.,Top+1.,16.,Ink,Cond);
            }
        }
        else if(Active)Write(TEXT("ENTER"),L+449.,Top+5.,11.,Ink,Cond,1.,1.);
        Top+=40.;
    }
    double End=Guide(TEXT("W S"),TEXT("Select"),L,Top+24.);
    End=Guide(TEXT("A D"),TEXT("Adjust"),End,Top+24.);
    Guide(TEXT("ESC"),TEXT("Back"),End,Top+24.);
    double A=W-329.;
    Ramp(A-30.,Y-166.,374.,304.,Op(Ink,.21),Op(Ink,.81),true);
    Write(TEXT("CAREER"),A,Y-149.,17.,Paper,Strong,.0,.68,true);
    const TCHAR* Titles[]={TEXT("Matches"),TEXT("Wins"),TEXT("Eliminations"),TEXT("Best in one match")};
    int Results[]={M.CareerMatches,M.CareerWins,M.CareerKills,M.CareerBest};
    for(int I=0;I<4;++I)
    {
        double Y0=Y-102.+I*53.;
        Write(Titles[I],A,Y0,14.4,Mist,Body,0.,0.,true);
        Write(Number(Results[I]),W-Inset,Y0-4.,21.,I==1?Gold:Paper,Cond,1.,.26,true);
        Box(A,Y0+33.,W-Inset-A,1.,Op(Mist,.28));
    }
    bool Camera=UI.Pointing&&Menu.In(UI.Cursor,W-352.,Y+168.,300.,53.);
    Blade(W-350.,Y+168.,287.,53.,Camera?Gold:Shade,11.);
    Key(TEXT("F2"),W-325.,Y+181.,26.,Camera?Paper:Ink,Camera?Ink:Cool);
    Write(TEXT("Photo mode"),W-263.,Y+186.,16.,Camera?Ink:Paper,Body);
    if(UI.Submenu!=0)
    {
        Box(0.,0.,W,H,Op(Ink,.76));
        Blade(X-316.,Y-113.,602.,225.,Deep,30.);
        Blade(X-316.,Y-113.,6.,225.,Gold,30.);
        Write(UI.Submenu==1?TEXT("LEAVE FOR A NEW ISLAND?"):TEXT("QUIT RIPTIDE?"),X,Y-63.,26.,Paper,Strong,.5,-.32);
        Write(TEXT("This ends the current match."),X,Y-6.,16.,Mist,Body,.5);
        if(UI.Pointing)
        {
            int Selection=Menu.Confirm(UI.Cursor);
            if(Selection)Blade(X+(Selection==1?-208.:-1.),Y+31.,193.,52.,Op(Cool,.21));
        }
        Guide(TEXT("ENTER"),TEXT("Confirm"),X-181.,Y+44.);
        Guide(TEXT("BACK"),TEXT("Cancel"),X+26.,Y+44.);
    }
}
void FDisplay::Controls()
{
    Box(0.,0.,W,H,Op(Ink,.91));
    double Top=Y-360.,L=X-639.;
    Logo(L,Top+4.,34.,Cool);
    Write(TEXT("FIELD GUIDE"),L+61.,Top,39.,Paper,Strong,0.,-.5);
    Write(TEXT("SOLO   /   36 PILOTS"),X+636.,Top+13.,16.,Gold,Cond,1.,1.84);
    Write(TEXT("Choose a landing spot, find gear and stay inside the moving eye. The last pilot standing wins."),L,Top+71.,16.,Mist,Body);
    Box(L,Top+117.,1278.,1.,Op(Paper,.27));
    struct FRow {const TCHAR* Key;const TCHAR* Caption;};
    const FRow Groups[3][10]={
        {
            {TEXT("SPACE"),TEXT("Jump from plane")},
            {TEXT("WASD"),TEXT("Move or steer")},
            {TEXT("SHIFT"),TEXT("Dive faster or sprint")},
            {TEXT("SPACE"),TEXT("Deploy or cut canopy")},
            {TEXT("RMB"),TEXT("Float under canopy")},
            {TEXT("C"),TEXT("Sink under canopy")},
            {TEXT("SPACE"),TEXT("Jump, vault or swim up")},
            {TEXT("C / CTRL"),TEXT("Crouch, slide or dive")},
            {TEXT("T / MMB"),TEXT("Mark the view")},
            {TEXT("M / TAB"),TEXT("Toggle or hold map")}
        },
        {
            {TEXT("E / F"),TEXT("Take gear or open case")},
            {TEXT("LMB"),TEXT("Fire")},
            {TEXT("RMB / ALT"),TEXT("Aim")},
            {TEXT("R"),TEXT("Recharge from cells")},
            {TEXT("1 / 2"),TEXT("Select gear slot")},
            {TEXT("X / WHEEL"),TEXT("Switch gear")},
            {TEXT("Q"),TEXT("Pulse blast")},
            {TEXT("H / 4"),TEXT("Apply med patch")},
            {TEXT("I"),TEXT("Inspect gear")},
            {TEXT("LMB / RMB"),TEXT("Mark or clear waypoint")}
        },
        {
            {TEXT("E / F"),TEXT("Board or exit vehicle or tram")},
            {TEXT("WASD"),TEXT("Throttle and steer")},
            {TEXT("SHIFT"),TEXT("Boost")},
            {TEXT("SPACE"),TEXT("Brake, climb or hop in RAY")},
            {TEXT("C"),TEXT("Descend or brake in RAY")},
            {TEXT("LMB"),TEXT("Fire pulse banks")},
            {TEXT("V"),TEXT("Cockpit or chase")},
            {TEXT("F10"),TEXT("Toggle HUD")},
            {TEXT("F11"),TEXT("Toggle fullscreen")},
            {TEXT("ESC / P"),TEXT("Pause and settings")}
        }
    };
    const TCHAR* Headers[]={TEXT("MOVEMENT"),TEXT("GEAR & COMBAT"),TEXT("VEHICLES & VIEW")};
    for(int I=0;I<3;++I)
    {
        double A=L+435.*I,B=Top+157.;
        Write(Headers[I],A,B,22.,Cool,Strong,0.,.2);
        B+=56.;
        for(auto& Row:Groups[I])
        {
            Key(Row.Key,A,B-3.,26.);
            Write(Row.Caption,A+111.,B+1.,14.8,Paper,Body);
            B+=42.;
        }
    }
    Box(L,Top+655.,1278.,1.,Op(Paper,.27));
    Guide(TEXT("F1"),UI.ReturnMenu?TEXT("Back"):TEXT("Resume"),L,Top+684.);
    Guide(TEXT("F2"),TEXT("Photo mode"),L+224.,Top+684.);
    Write(TEXT("Pulse breaks walls and digs craters, even before you find gear."),X+633.,Top+689.,14.,Gold,Body,1.);
}
void FDisplay::Result()
{
    bool First=M.Winner==0,Over=M.Ended;
    if(!Over)
    {
        double Width=499.;
        double L=X-Width*.5;
        Blade(L,82.,Width,62.,Op(Ink,.83),8.);
        Blade(L,82.,4.,62.,Hit,8.);
        Write(TEXT("#")+Number(Player.Rank),L+26.,97.,30.,Gold,Strong);
        Write(TEXT("SPECTATING"),L+113.,93.,12.,Mist,Cond,0.,1.4);
        Write(Watch.Name,L+112.,112.,18.,Paper,Body);
        Key(TEXT("SPACE"),L+340.,101.,23.);
        Write(TEXT("NEXT"),L+412.,107.,12.,Mist,Cond,0.,1.);
        Blade(X-162.,H-103.,319.,39.,Op(Ink,.78),6.);
        Key(TEXT("R"),X-134.,H-96.,25.,Ink,Gold);
        Write(TEXT("NEW MATCH"),X-98.,H-91.,14.,Gold,Cond,0.,.82);
        Write(Number(Player.Kills)+TEXT(" ELIMS"),X+107.,H-91.,14.,Paper,Cond,1.,.81);
        return;
    }
    Box(0.,0.,W,H,Op(Ink,.54));
    Ramp(0,0,W*.89,H,Op(Ink,.98),Zero,true);
    const double L=Inset+51.;
    double Top=Y-296.;
    Logo(L,Top+2.,24.,Cool);
    Write(TEXT("RIPTIDE"),L+43.,Top,26.,Paper,Strong);
    Write(M.IslandName,L+202.,Top+7.,15.,Mist,Cond,0.,1.52);
    Top+=124.;
    const FString Head=First?TEXT("VICTORY"):TEXT("MATCH OVER");
    Write(Head,L-4.,Top,73.,First?Gold:Paper,Strong,0.,-1.6,true);
    FString Caption=First?TEXT("LAST PILOT STANDING"):TEXT("WINNER   /   ")+(M.Agents.IsValidIndex(M.Winner)?M.Agents[M.Winner].Name.ToUpper():FString(TEXT("STORM")));
    Write(Caption,L+3.,Top+108.,20.,Cool,Cond,0.,2.34,true);
    Top+=194.;
    double Survived=First?Sim:Player.Down;
    const TCHAR* Labels[]={TEXT("PLACEMENT"),TEXT("ELIMS"),TEXT("DAMAGE"),TEXT("DISTANCE"),TEXT("SURVIVED")};
    const FString Values[]={TEXT("#")+Number(Player.Rank),Number(Player.Kills),Number(Player.Damage),Distance(Player.Travel),Timer(Survived)};
    Box(L,Top-22.,752.,1.,Op(Mist,.39));
    for(int I=0;I<5;++I)
    {
        double A=L+I*152.;
        Write(Labels[I],A,Top+9.,14.,Mist,Cond,0.,1.32);
        Write(Values[I],A,Top+44.,33.,I==0?Gold:Paper,Cond,0.,.2);
    }
    Box(L,Top+105.,752.,1.,Op(Mist,.39));
    if(!First)
    {
        FString Name=M.Agents.IsValidIndex(Player.LostTo)&&Player.LostTo!=0?M.Agents[Player.LostTo].Name:TEXT("the storm");
        Write(TEXT("Eliminated by ")+Name,L,Top+127.,14.,Mist,Body);
    }
    double B=Y+250.;
    Blade(L-4.,B,266.,49.,Gold,11.);
    Key(TEXT("ENTER"),L+15.,B+11.,26.,Paper,Ink);
    Write(TEXT("PLAY AGAIN"),L+94.,B+15.,19.,Ink,Strong);
    Guide(TEXT("M"),TEXT("Match replay"),L+291.,B+13.,Cool);
    Guide(TEXT("ESC"),TEXT("Menu"),L+514.,B+13.);
    Medal(First);
}
}
