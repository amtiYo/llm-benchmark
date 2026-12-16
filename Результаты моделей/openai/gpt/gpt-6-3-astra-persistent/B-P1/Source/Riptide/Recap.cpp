#include "Display.h"
#include "GameFramework/PlayerController.h"

namespace Tide
{
void FMatch::RecordCourse(bool FinalSample)
{
    if(SkipDraw||(!FinalSample&&Time<History.Next))return;
    if(History.Frames.Num()>=2500)return;
    FRouteFrame& Sample=History.Frames.AddDefaulted_GetRef();
    Sample.At=Time;Sample.Alive=Alive;Sample.Phase=Phase;
    Sample.Zone=FVector2f(Center.X,Center.Y);Sample.Radius=Radius;
    for(int I=0;I<Pilots;++I)
    {
        const auto& A=Agents[I];
        auto& State=Sample.Track[I];
        State.P=FVector3f(A.P);
        State.Yaw=A.Yaw;State.State=uint8(A.State);
        State.Vehicle=A.Tram>=0?5:Rides.IsValidIndex(A.Vehicle)?1+int(Rides[A.Vehicle].Kind):0;
        State.Health=FMath::Clamp(FMath::CeilToInt32(A.HP),0,100);
        State.Shield=FMath::Clamp(FMath::CeilToInt32(A.Shield),0,100);
        State.Tool=A.Held().Id+1;
        State.Kills=A.Kills;State.Active=Time-A.LastShot<.3;State.Submerged=A.Submerging;
    }
    History.Next+=FHistory::Interval;
    if(FinalSample)
    {
        History.LastFrame=Real;
        for(int I=0;I<Agents.Num();++I)if(!Agents[I].Alive())History.Out.Add(I);
        History.Out.Sort([&](int L,int P){return Agents[L].Rank>Agents[P].Rank;});
    }
}

bool FMatch::ReviewInput(double W,double H,bool Click,bool Esc,bool Enter)
{
    if(!Ended||UI.Paused||History.Frames.Num()<2||!PC)return false;
    auto Press=[&](FKey K){return PC->WasInputKeyJustPressed(K);};
    auto Down=[&](FKey K){return PC->IsInputKeyDown(K);};
    auto Inside=[&](double X,double Y,double Width,double Height0)
    {
        return UI.Pointing&&UI.Cursor.X>=X&&UI.Cursor.X<X+Width&&UI.Cursor.Y>=Y&&UI.Cursor.Y<Y+Height0;
    };
    bool Toggle=Press(EKeys::M)||Press(EKeys::Tab)||Press(EKeys::Gamepad_Special_Left);
    auto Tone=[&](){Sound(TEXT("tick"),Player().P,.42,1.08,true);};
    if(!History.Open)
    {
        if(!Toggle&&!(Click&&Inside(362.,H*.5+243.,211.,62.)))return false;
        History.Open=true;History.Running=true;History.Dragging=false;
        if(History.Cursor>=Finish-.01)History.Cursor=0.;
        UI.Map=UI.NoHUD=false;
        Tone();return true;
    }
    const FReviewLayout L(W,H);
    if(Esc||Toggle||Press(EKeys::RightMouseButton)||(Click&&Inside(L.B+109.,L.Bar+13.,159.,51.)))
    {
        History.Open=History.Dragging=History.Running=false;Tone();return true;
    }
    if(Enter||Press(EKeys::R)||(Click&&Inside(L.B-96.,L.Bar+13.,186.,51.)))
    {Restart=true;return true;}
    if(Press(EKeys::SpaceBar)||Press(EKeys::Gamepad_FaceButton_Right)||(Click&&Inside(L.A,L.Bar-25.,73.,49.)))
    {
        if(History.Cursor>=Finish-.01)History.Cursor=0.;
        History.Running=!History.Running;Tone();
    }
    if(Press(EKeys::F)||Press(EKeys::Gamepad_RightShoulder)||(Click&&Inside(L.A+122.,L.Bar+13.,130.,52.)))
    {
        History.Speed=(History.Speed+1)%5;Tone();
    }
    int Move=(Press(EKeys::S)||Press(EKeys::Down)||Press(EKeys::Gamepad_DPad_Down))-
        (Press(EKeys::W)||Press(EKeys::Up)||Press(EKeys::Gamepad_DPad_Up));
    if(Click&&Inside(L.A,L.T0+167.,266.,51.))Move=UI.Cursor.X<L.A+133.?-1:1;
    if(Move)
    {
        History.Selected=(History.Selected+Move+Pilots)%Pilots;
        Tone();
    }
    if(Press(EKeys::Q)||Press(EKeys::Gamepad_LeftShoulder))
    {
        History.Selected=History.Selected==0?Winner:0;Tone();
    }
    int Jump=(Press(EKeys::Right)||Press(EKeys::D)||Press(EKeys::Gamepad_DPad_Right)||Press(EKeys::MouseScrollUp))-
        (Press(EKeys::Left)||Press(EKeys::A)||Press(EKeys::Gamepad_DPad_Left)||Press(EKeys::MouseScrollDown));
    if(Jump)
    {
        History.Cursor=FMath::Clamp(History.Cursor+Jump*5.,0.,Finish);
        History.Running=false;Tone();
    }
    if(Press(EKeys::Home)){History.Cursor=0.;History.Running=false;}
    if(Press(EKeys::End)){History.Cursor=Finish;History.Running=false;}
    if(Click)
    {
        if(Inside(L.From-9.,L.Bar-24.,L.To-L.From+18.,50.))
        {
            History.Dragging=true;History.Running=false;
        }
        else if(Inside(L.L,L.T0,L.Size,L.Size))
        {
            double Best=22.;
            int FrameId=History.FrameAt(History.Cursor);
            for(int I=0;I<Pilots;++I)
            {
                if(I!=Winner&&Agents[I].Down+2.<History.Cursor)continue;
                double Dist=(L.Point(History.Where(FrameId,I))-UI.Cursor).Size();
                if(Dist<Best){History.Selected=I;Best=Dist;}
            }
            if(Best<22.)Tone();
        }
        else if(Inside(L.B,L.T0+176.,273.,8.*47.))
        {
            int Row=L.FirstEvent(*this)+int((UI.Cursor.Y-L.T0-176.)/47.);
            if(History.Out.IsValidIndex(Row))
            {
                const auto& Out=Agents[History.Out[Row]];
                History.Selected=Out.LostTo>=0?Out.LostTo:History.Out[Row];
                History.Cursor=FMath::Max(0.,Out.Down-4.);
                History.Running=true;Tone();
            }
        }
    }
    if(History.Dragging)
    {
        History.Cursor=L.Seconds(UI.Cursor.X,Finish);
        if(!Down(EKeys::LeftMouseButton))History.Dragging=false;
    }
    if(History.Running)
    {
        History.Cursor=FMath::Min(Finish,History.Cursor+Delta*History.Rate());
        if(History.Cursor>=Finish)History.Running=false;
    }
    return true;
}

namespace Print
{
void FDisplay::Review()
{
    auto& Log=M.History;
    if(Log.Frames.IsEmpty())return;
    const FReviewLayout L(W,H);
    const int Id=Log.Selected;
    const int FrameId=Log.FrameAt(Log.Cursor);
    const auto& Frame=Log.Frames[FrameId];
    const auto& S=Frame.Track[Id];
    const auto& Subject=M.Agents[Id];
    const auto Out=[&](int I){return I!=M.Winner&&M.Agents[I].Down<=Log.Cursor;};
    const auto MarkColor=[&](int I){return I==0?Cool:I==M.Winner?Gold:I==Id?Paper:Silver;};
    const C Tint=MarkColor(Id);
    const double At=Log.Cursor;
    const double Left=L.A,Right=L.B,Y0=L.T0;
    const C Thin=Op(Mist,.18);
    const V2 TL(L.L,L.T0),TR(L.R,L.T0),BL(L.L,L.Bottom),BR(L.R,L.Bottom);
    Box(0.,0.,W,H,Op(Ink,.915));
    Ramp(0.,0.,W,H,Op(Deep,.17),Op(Ink,.63));
    Border(L.L-6.,L.T0-6.,L.Size+12.,L.Size+12.,Thin);
    Flush();
    const C Light(.81,.98,.89,1.);
    Raw(TL,TR,BR,{0,0},{1,0},{1,1},Light,Light,Light);
    Raw(TL,BR,BL,{0,0},{1,1},{0,1},Light,Light,Light);
    Flush(M.Chart);
    auto AtMap=[&](V P){return L.Point(P);};
    auto Inside=[&](V2 P){return P.X>=L.L&&P.X<=L.R&&P.Y>=L.T0&&P.Y<=L.Bottom;};
    V2 Eye0=AtMap(V(Frame.Zone.X,Frame.Zone.Y,0.));
    const double Radius0=Frame.Radius*(L.Size/(SeaExtent*2.));
    C Veil=RGB(0x204aae,.46);
    for(double J=0.;J<L.Size;J+=3.)
    {
        double V0=L.T0+J;
        double Dist=V0+1.5-Eye0.Y;
        double Half=FMath::Sqrt(FMath::Max(0.,Radius0*Radius0-Dist*Dist));
        double From=FMath::Clamp(Eye0.X-Half,L.L,L.R),To=FMath::Clamp(Eye0.X+Half,L.L,L.R);
        Box(L.L,V0,From-L.L,3.,Veil);Box(To,V0,L.R-To,3.,Veil);
    }
    V2 Prev=Eye0+V2(Radius0,0.);
    for(int I=1;I<=160;++I)
    {
        V2 Q=Eye0+Tilt(V2(Radius0,0.),360.*I/160.);
        if(Inside(Prev)&&Inside(Q))Segment(Prev,Q,Op(Paper,.8),1.69);
        Prev=Q;
    }
    for(int J=1;J<8;++J)
    {
        Box(L.L+J*L.Size/8.,L.T0,1.,L.Size,Op(Paper,.079));
        Box(L.L,L.T0+J*L.Size/8.,L.Size,1.,Op(Paper,.079));
    }
    for(const auto& Site:M.Sites)
    {
        V2 P=AtMap(Site.Pos);
        if(P.X<L.L+37.||P.X>L.R-37.||P.Y<L.T0+15.||P.Y>L.Bottom-23.)continue;
        Write(Site.Name,P.X,P.Y+9.,9.2,Op(Paper,.74),Cond,.5,.49,true);
    }
    // A long highlighted route, the last few seconds of opponent movement,
    // short bursts when someone fires and an X where a pilot went out.
    for(int I=0;I<Pilots;++I)
    {
        bool Selected=I==Id;
        if(!Selected&&Out(I))continue;
        int Begin=Selected?0:FMath::Max(0,FrameId-21);
        int End=FrameId;
        if(Out(I))End=FMath::Min(FrameId,Log.FrameAt(M.Agents[I].Down)+1);
        V2 From=AtMap(V(Log.Frames[Begin].Track[I].P));
        for(int J=Begin+1;J<=End;++J)
        {
            const auto& P=Log.Frames[J].Track[I];
            V2 To=AtMap(V(P.P));
            if((To-From).SizeSquared()<(Selected?1.69:4.84)&&J<End)continue;
            if(Selected)Segment(From,To,Op(Ink,.72),4.4);
            C Hue=Selected?Tint:MarkColor(I);
            if(Selected&&P.State<=uint8(EState::Chute))Hue=Paper;
            if(Selected&&P.Vehicle>0)Hue=Gold;
            Segment(From,To,Op(Hue,Selected?.96:.63),Selected?2.16:1.55);
            From=To;
        }
    }
    for(int N=0;N<=Pilots;++N)
    {
        int I=N==Pilots?Id:N;
        if(I==Id&&N<Pilots)continue;
        const auto& P=Frame.Track[I];
        bool Selected=I==Id;
        V2 Dot=AtMap(Log.Where(FrameId,I));
        C Hue=MarkColor(I);
        if(Out(I))
        {
            double Age=At-M.Agents[I].Down;
            if(!Selected&&Age>5.)continue;
            double Size=Selected?7.:5.;
            for(double K:{-1.,1.})
            {
                V2 D=V2(K,1.)*Size;
                Segment(Dot-D,Dot+D,Ink,5.75);
                Segment(Dot-D,Dot+D,Hit,3.);
            }
            if(Selected)Ring(Dot,14.,Paper,1.51);
            continue;
        }
        if(P.Active)Ring(Dot,10.+FMath::Frac(At*2.)*4.,Op(Hit,.89),2.3);
        if(Selected||I==M.Winner||I==0)
        {
            double Scale0=Selected?1.:.77;
            auto Dart=[&](double Size,C Color)
            {
                V2 Tip=Dot+Tilt(V2(0.,-13.)*Size,P.Yaw);
                V2 Back=Dot+Tilt(V2(0.,4.)*Size,P.Yaw);
                for(double Side0:{-1.,1.})
                    Tri(Tip,Back,Dot+Tilt(V2(8.42*Side0,8.)*Size,P.Yaw),Color);
            };
            Dart(1.38*Scale0,Ink);Dart(Scale0,Hue);
            if(Selected)
            {
                Ring(Dot,19.,Op(Hue,.84),1.6);
                double Y1=Dot.Y<L.T0+61.?Dot.Y+24.:Dot.Y-46.;
                double X1=FMath::Clamp(Dot.X,L.L+58.,L.R-58.);
                double TagWidth=Measure(Subject.Name,13.,Cond,1.)+23.;
                Blade(X1-TagWidth*.5,Y1,TagWidth,23.,Op(Ink,.91),4.);
                Write(Subject.Name.ToUpper(),X1,Y1+5.,13.,Hue,Cond,.5,1.);
            }
        }
        else
        {
            Ring(Dot,3.8,Ink,4.2,-90.,360.,11);
            Ring(Dot,1.94,P.Vehicle?Gold:Paper,3.92,-90.,360.,11);
        }
    }
    Border(L.L,L.T0,L.Size,L.Size,Op(Paper,.5),1.15);

    Logo(Left,Y0+1.,24.,Cool);
    Write(TEXT("RIPTIDE"),Left+43.,Y0,26.,Paper,Strong);
    Write(TEXT("MATCH REPLAY"),Left,Y0+55.,29.,Paper,Strong,0.,-.18);
    Write(M.IslandName,Left,Y0+100.,14.,Silver,Cond,0.,1.61);
    Box(Left,Y0+141.,265.,1.,Thin);
    Write(TEXT("TRACKING"),Left,Y0+151.,11.,Silver,Cond,0.,1.75);
    Blade(Left-2.,Y0+174.,263.,39.,Op(Tint,.087),6.);
    Key(TEXT("W"),Left+7.,Y0+181.,24.,Tint,Ink);
    Key(TEXT("S"),Left+227.,Y0+181.,24.,Tint,Ink);
    Write(Subject.Name.ToUpper(),Left+131.,Y0+182.,20.,Tint,Strong,.5,.34);
    const TCHAR* State=Out(Id)?TEXT("ELIMINATED"):S.Vehicle==5?TEXT("SKYLINE"):S.Vehicle?VehicleName(EVehicle(S.Vehicle-1)):
        S.State==uint8(EState::Flight)?TEXT("ABOARD"):S.State==uint8(EState::Chute)?TEXT("GLIDING"):
        S.State==uint8(EState::Dive)?TEXT("FREEFALL"):S.Submerged?TEXT("DIVING"):
        S.P.Z<-.1?TEXT("SWIMMING"):S.Active?TEXT("IN COMBAT"):TEXT("ON FOOT");
    Write(State,Left,Y0+236.,15.,Out(Id)?Hit:Paper,Cond,0.,1.05);
    Write(TEXT("#")+Number(Subject.Rank),Left+264.,Y0+234.,18.,Tint,Strong,1.);
    Mark(Glyphs::Shield,Left+10.,Y0+288.,19.,Wave);
    Mark(Glyphs::Heart,Left+10.,Y0+319.,19.,Cool);
    Meter(Left+31.,Y0+282.,185.,11.,Out(Id)?0.:S.Shield*.01,Wave,5);
    Meter(Left+31.,Y0+313.,185.,11.,Out(Id)?0.:S.Health*.01,Cool,5);
    Write(Number(Out(Id)?0:S.Shield),Left+264.,Y0+280.,15.,Paper,Cond,1.);
    Write(Number(Out(Id)?0:S.Health),Left+264.,Y0+311.,15.,Paper,Cond,1.);
    Box(Left,Y0+350.,265.,1.,Thin);
    Write(TEXT("ELIMS"),Left,Y0+368.,12.,Silver,Cond,0.,1.38);
    Write(TEXT("GEAR"),Left+99.,Y0+368.,12.,Silver,Cond,0.,1.38);
    Write(Number(S.Kills),Left,Y0+395.,25.,Paper,Strong);
    Write(S.Tool?Kit(S.Tool-1).Name:TEXT("NONE"),Left+99.,Y0+395.,22.,Paper,Strong);
    Box(Left,Y0+444.,265.,1.,Thin);
    double Legend=L.Bottom-157.;
    auto KeyLine=[&](C Swatch,const TCHAR* Caption)
    {
        Blade(Left,Legend+1.,14.,12.,Swatch,3.);
        Write(Caption,Left+28.,Legend,13.,Paper,Body);
        Legend+=32.;
    };
    KeyLine(Cool,TEXT("Your route"));KeyLine(Gold,TEXT("Winner or vehicle"));
    KeyLine(Hit,TEXT("Firing or eliminated"));
    Guide(TEXT("Q"),TEXT("You / winner"),Left,L.Bottom-26.);

    Write(TEXT("STORM"),Right,Y0+2.,13.,Silver,Cond,0.,1.27);
    Write(TEXT("ALIVE"),Right+159.,Y0+2.,13.,Silver,Cond,0.,1.27);
    Write(FString::Printf(TEXT("%02d / 06"),Frame.Phase+1),Right,Y0+32.,29.,Cool,Cond);
    Write(Number(Frame.Alive),Right+159.,Y0+32.,29.,Paper,Cond);
    Box(Right,Y0+88.,266.,1.,Thin);
    Write(TEXT("ELIMINATIONS"),Right,Y0+113.,21.,Paper,Strong);
    Write(TEXT("Select a row to replay"),Right,Y0+148.,13.,Silver,Body);
    int First=L.FirstEvent(M);
    for(int K=0;K<8;++K)
    {
        int Row=First+K;
        if(!Log.Out.IsValidIndex(Row))continue;
        int VictimId=Log.Out[Row];
        auto& Victim=M.Agents[VictimId];
        double CellTop=Y0+176.+K*47.;
        bool Hover=UI.Pointing&&UI.Cursor.X>=Right&&UI.Cursor.X<Right+273.&&UI.Cursor.Y>=CellTop&&UI.Cursor.Y<CellTop+47.;
        bool Past=Victim.Down<=At;
        bool Personal=VictimId==Id||Victim.LostTo==Id;
        double Alpha=Past||Hover?1.:.54;
        bool HasSource=M.Agents.IsValidIndex(Victim.LostTo)&&Victim.LostTo!=VictimId;
        int Rival=Victim.LostTo;
        if(Hover||Personal)Box(Right-5.,CellTop,273.,46.,Op(Hover?Paper:Tint,Hover?.14:.076));
        if(Past&&At-Victim.Down<2.)Box(Right-6.,CellTop,3.8,46.,Hit);
        Box(Right,CellTop+46.,265.,1.,Thin);
        Write(Timer(Victim.Down),Right,CellTop+16.,13.,Op(Silver,Alpha),Cond);
        Write(HasSource?M.Agents[Rival].Name:TEXT("Storm"),Right+54.,CellTop+16.,13.,
            Op(HasSource?MarkColor(Rival):Wave,Alpha),Body);
        Mark(Glyphs::Elim,Right+153.,CellTop+23.,17.,Op(Hit,Alpha));
        Write(Victim.Name,Right+265.,CellTop+16.,13.,Op(MarkColor(VictimId),Alpha),Body,1.);
    }
    Write(TEXT("WINNER"),Right,L.Bottom-38.,12.,Silver,Cond,0.,1.47);
    Mark(Glyphs::Trophy,Right+120.,L.Bottom-27.,28.,Gold);
    Write(M.Agents[M.Winner].Name.ToUpper(),Right+264.,L.Bottom-38.,17.,Gold,Strong,1.);

    // Every elimination is a tick on the timeline. The selected pilot's
    // events are taller, so long matches remain legible on a laptop.
    double Bar=L.Bar;
    Blade(Left,Bar-17.,66.,34.,Gold,7.);
    if(Log.Running)
    {
        Box(Left+24.,Bar-8.,6.,16.,Ink);Box(Left+37.,Bar-8.,6.,16.,Ink);
    }
    else Tri({Left+27.,Bar-9.},{Left+43.,Bar},{Left+27.,Bar+9.},Ink);
    double Span=L.To-L.From;
    double Cursor=L.From+Span*Sat(At/FMath::Max(.01,M.Finish));
    Box(L.From,Bar-3.,Span,6.,Op(Silver,.28));
    Box(L.From,Bar-3.,Cursor-L.From,6.,Cool);
    for(int PilotId:Log.Out)
    {
        const auto& P=M.Agents[PilotId];
        double Tick=L.From+Span*(P.Down/M.Finish);
        bool Tracked=PilotId==Id||P.LostTo==Id;
        Box(Tick-1.,Bar-(Tracked?13.:7.),Tracked?2.54:1.55,Tracked?26.:14.,
            Tracked?(PilotId==Id?Hit:Gold):Op(Paper,.46));
    }
    Box(Cursor-2.,Bar-15.,4.,30.,Paper);
    Write(Timer(At)+TEXT(" / ")+Timer(M.Finish),Left,Bar+32.,15.,Cool,Cond,0.,.42);
    Guide(TEXT("F"),Number(Log.Rate())+TEXT("x"),Left+134.,Bar+25.);
    Guide(TEXT("SPACE"),Log.Running?TEXT("Pause"):TEXT("Play"),Left+254.,Bar+25.);
    Guide(TEXT("A D"),TEXT("Seek 5s"),Left+429.,Bar+25.);
    Guide(TEXT("LMB"),TEXT("Follow / scrub"),Left+593.,Bar+25.);
    Guide(TEXT("ENTER"),TEXT("Play again"),Right-92.,Bar+25.,Gold);
    Guide(TEXT("M"),TEXT("Results"),Right+123.,Bar+25.);
}
}
}
