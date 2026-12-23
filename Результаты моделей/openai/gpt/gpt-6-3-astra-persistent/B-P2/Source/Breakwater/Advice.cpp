#include "Display.h"
using namespace Instrument;
using namespace BW;

void FOverlay::Insertion()
{
    auto& Ship=R.Ship;
    if(S.Drop==EDescent::Cabin)
    {
        const float Stage=Ramp(.12f,.72f,T)*Ramp(6.31f,5.32f,T);
        if(Stage>0)
        {
            float L=58-38*(1-Stage),V=H-140;
            Grad(0,H-250,607,250,Tone(Coal,.49f*Stage));
            Icon(56,L+18,V-27,39,Tone(Gold,Stage),0,true);
            Text(TEXT("OPERATION"),L+52,V-27,15,Tone(Frost,Stage),Label,0,true,3.8f);
            Text(TEXT("BREAKWATER"),L,V+17,62,Tone(Frost,Stage),Heavy,0,true,2.4f);
            Rect(L+2,V+64,26,3,Tone(Gold,Stage));
            Text(TEXT("TALOS ISLAND     /     ADRIATIC SEA"),L+40,V+64,15,Tone(White,Stage),Label,0,true,.72f);
        }
        float V=H-103;
        float Amount=Ramp(.54f,1.14f,T)*((Ship.ExitTime<0)?1.f:Ramp(0,.35f,Ship.ExitTime+.35f-T));
        float Seconds=Ship.Green?Ship.Limit-T:Ship.Clear-T;
        Ink Hue=Ship.Green?Sea:Gold;
        if(Ship.Green && Seconds<5) Hue=Orange;
        Grad(X-193,V-24,193,51,Tone(Coal,.77f*Amount),true);
        Grad(X,V-24,193,51,Tone(Coal,.77f*Amount));
        if(!Ship.Green)
        {
            Text(TEXT("JUMP WINDOW IN"),X-13,V,20,Tone(Frost,Amount),Heavy,.5f,true,.42f);
            Text(Digits(FMath::CeilToInt(Seconds)),X+69,V-1,26,Tone(Hue,Amount),Heavy,.5f);
        }
        else
        {
            Keycap(TEXT("SPACE"),X-66,V,67,26,Tone(Hue,Amount),true);
            Text(TEXT("JUMP"),X-15,V-1,25,Tone(White,Amount),Heavy,0,true,.74f);
            Text(Clock(Seconds),X+81,V,16,Tone(Hue,Amount),Mono,.5f);
        }
        Rect(X-119,V+20,238,2,Tone(White,.19f*Amount));
        float Remaining=Ship.Green?Sat(Seconds/(Ship.Limit-Ship.Clear)):Sat(T/Ship.Clear);
        Rect(X-119,V+20,238*Remaining,2,Tone(Hue,Amount));
        Keycap(TEXT("M"),X-62,V+54,22,20,Tone(White,Amount));
        Text(TEXT("PLAN YOUR DROP"),X-43,V+54,14,Tone(White,Amount),Label);
        if(R.Options.ShowHints)
        {
            float U=W-40;
            if(S.Bag.Tern)
            {
                Keycap(TEXT("N"),U-112,H-118,21,21,Tone(Sea,Amount));
                Text(TEXT("NIGHT VISION"),U,H-118,15,Tone(Sea,Amount),Label,1);
            }
            Text(TEXT("SOLO   /   LAST SURVIVOR"),U,H-85,17,Tone(Frost,Amount),Heavy,1,true,1.f);
            Text(TEXT("WASD    MOVE         ESC    MENU"),U,H-56,13,Tone(Mist,Amount),Label,1);
        }
        return;
    }
    const bool Falling=S.Drop==EDescent::Free;
    float Alt=FMath::Max(0.f,S.Landing*.01f);
    float Sink=FMath::Max(0.f,float(-S.Motion.Z)*.01f);
    float U=W-71,V=Y;
    float Length=211;
    Rect(U,V-Length*.5f,3,Length,Tone(Coal,.62f));
    Rect(U+.5f,V-Length*.5f,1,Length,Tone(White,.83f));
    for(int I=0;I<=10;++I) Rect(U-(I%5?7:13),V+Length*(.1f*I-.5f),I%5?8:14,1.15f,Tone(Frost,.71f));
    float MeterY=V+Length*(.5f-Sat(Alt/540.f));
    Icon(18,U+11,MeterY,17,Gold,-90,true);
    Text(TEXT("ALT"),U+6,V-Length*.5f-54,13,Frost,Label,1);
    Text(FString::Printf(TEXT("%.0f M"),Alt),U+6,V-Length*.5f-29,26,Alt<90?Gold:White,Heavy,1);
    Text(FString::Printf(TEXT("%.0f M/S"),Sink),U+6,V+Length*.5f+24,22,White,Heavy,1);
    Text(TEXT("DESCENT"),U+6,V+Length*.5f+48,12,Frost,Label,1);
    if(Falling || (Alt>119 && S.Deployment>1.3f))
    {
        V=H-109;
        float Width=Falling?292:220;
        Grad(X-Width*.5f,V-20,Width*.5f,41,Tone(Coal,.76f),true);
        Grad(X,V-20,Width*.5f,41,Tone(Coal,.76f));
        Keycap(Falling?TEXT("SPACE"):TEXT("C"),X-(Falling?68:58),V,Falling?60:22,23,Frost,true);
        Text(Falling?TEXT("OPEN PARACHUTE"):TEXT("CUT CHUTE"),X-(Falling?25:35),V,19,White,Heavy);
    }
    if(R.Options.ShowHints && Alt>18)
        Text(Falling?TEXT("WASD    STEER           SHIFT    DIVE"):TEXT("WASD    STEER           SHIFT    DESCEND FASTER"),X,H-58,14,White,Label,.5f);
}
void FOverlay::Indicator()
{
    for(const auto& Parcel:R.Air.Cargo)
    {
        if(Parcel.Release>T || Parcel.OpenAt>0 || S.Handling.Shoulder>.4f || !R.Options.ShowHints) continue;
        float Range=FVector::Distance(S.Feet,Parcel.Position);
        if(Range<529 || Range>72600) continue;
        V2 Pos;
        if(!Project(Parcel.Position+Up(191+Range*.018f),Pos,41)) continue;
        float Visible=Ramp(529,2000,Range)*Ramp(72600,34000,Range)*.93f;
        Icon(Parcel.GroundAt<0?14:21,Pos.X,Pos.Y,22,Tone(Gold,Visible),0,true);
        Text(Meter(Range),Pos.X,Pos.Y-23,14,Tone(White,Visible),Label,.5f,true);
    }
    if(R.HasPin && FVector::Dist2D(S.Feet,R.Pin)>550)
    {
        V2 Where;
        if(Project(R.Pin+Up(67),Where,35))
        {
            float Fade=(1-Ramp(.15f,.64f,S.Handling.Shoulder))*Ramp(25,92,(Where-V2(X,Y)).Size());
            Icon(4,Where.X,Where.Y-16,26,Tone(Gold,Fade),0,true);
            Text(Meter(FVector::Dist2D(S.Feet,R.Pin)),Where.X,Where.Y-42,14,Tone(White,Fade),Label,.5f);
        }
    }
    if(S.Flying())
    {
        if(!R.Options.ShowHints) return;
        for(auto& Area:R.Island.Sites)
        {
            V2 P;
            if(Area.Name.IsEmpty() || !Project(Area.Center+Up(1800),P,96)) continue;
            float Dist=FVector::Dist2D(R.Eye,Area.Center);
            float Fade=Ramp(50,232,S.Landing*.01f)*Ramp(105000,60600,Dist)*.91f;
            if(Fade<=.03f) continue;
            Text(Area.Name,P.X,P.Y,17,Tone(Frost,Fade),Heavy,.5f,true,1.f);
            Rect(P.X-.5f,P.Y+14,1,18,Tone(White,.57f*Fade));
            Icon(57,P.X,P.Y+34,6,Tone(Gold,Fade));
        }
        return;
    }
    if(S.Vehicle<0 && S.Handling.Shoulder<.48f && !S.Downed && R.Options.ShowHints)
    {
        for(const auto& V:R.Fleet.List)
        {
            if(!V.Vacant() || V.Id==R.Fleet.Focus) continue;
            float Range=FVector::Dist(V.Pos,R.Eye);
            if(Range>4550 || Range<210) continue;
            auto Place=V.Center()+Up(V.Boat()?143:242);
            V2 P;
            if(!Project(Place,P,47) || R.Obscured(R.Eye,Place) || !R.Field.Sight(R.Eye,Place)) continue;
            float Opacity=Ramp(4650,1440,Range)*Ramp(210,480,Range);
            Icon(32+V.Kind(),P.X,P.Y,25,Tone(Frost,Opacity),0,true);
        }
    }
    if(!S.Ready() || S.Handling.Shoulder>.49f || S.Id) return;
    for(int I=0;I<R.Stock.Items.Num();++I)
    {
        const auto& Box=R.Stock.Items[I];
        if(Box.Type==EItem::Pallet) continue;
        if(Box.Empty || Box.Landing || I==R.Stock.Focus) continue;
        float Distance=FVector::DistSquared(Box.Point,R.Eye);
        if(Distance>2440*2440) continue;
        FVector Pos=Box.Point+Up(Box.Type==EItem::Crate?63:36);
        V2 P;
        if(!Project(Pos,P,40)) continue;
        if(R.Obscured(R.Eye,Pos) || !R.Field.Sight(R.Eye,Pos)) continue;
        float Fade=Ramp(2440,1590,FMath::Sqrt(Distance))*(1-Ramp(0,.5f,S.Handling.Shoulder));
        float Size=FMath::Lerp(15.f,8.f,Sat((FMath::Sqrt(Distance)-415.f)/1900.f));
        Ink Hue=Box.Military?Gold:White;
        Icon(57,P.X,P.Y,Size+2,Tone(Coal,Fade*.71f));
        Icon(28,P.X,P.Y,Size,Tone(Hue,.88f*Fade));
    }
}

void FOverlay::Prompts()
{
    if(S.Id || S.Vehicle>=0 || R.Lens.Glass>0) return;
    if(S.Climb.Id>=0)
    {
        const auto& Access=R.Field.Ladders[S.Climb.Id];
        const float Height=Access.Height();
        float Pct=Sat(S.Climb.Rise/Height);
        float LeftEdge=X+110;
        Rect(LeftEdge,Y-40,3,80,Tone(Coal,.57f));
        Rect(LeftEdge,Y+40-80*Pct,3,80*Pct,White);
        Text(FString::Printf(TEXT("%.1f M"),(Height-S.Climb.Rise)*.01f),LeftEdge+11,Y+40-80*Pct,15,White,Label);
        Text(TEXT("W / S    CLIMB       SHIFT    FAST       SPACE    DROP"),X,H-42,14,Frost,Label,.5f,true);
        return;
    }
    const bool Available=S.Handling.Free() && S.Handling.Shoulder<.55f;
    if(Available && R.Field.Viaduct.Focus>=0)
    {
        const auto& Span=R.Field.Viaduct;
        float U=X+58,Baseline=Y+81;
        Grad(U,Baseline-33,371,70,Tone(Coal,.9f));
        Rect(U,Baseline-33,3,70,Span.Lost?Alert:Gold);
        if(!Span.Moving && !Span.Lost) Keycap(TEXT("E"),U+28,Baseline,26,25,White,true);
        const TCHAR* Message=Span.Lost?TEXT("SPAN DESTROYED"):Span.Moving?(Span.Rising?TEXT("BRIDGE OPENING"):TEXT("BRIDGE CLOSING")):
            Span.Open<.5?TEXT("RAISE DRAWBRIDGE"):TEXT("LOWER DRAWBRIDGE");
        Text(Message,U+56,Baseline-11,23,Frost,Heavy);
        Text(TEXT("PONTE ALTO    /    CROSSING CONTROL"),U+57,Baseline+15,12,Gold,Label);
        if(Span.Moving)
        {
            const float Progress=(1.f-Span.Traffic)*.2f+Span.Travel*.8f;
            Rect(U+3,Baseline+33,302*(Span.Rising?Progress:1-Progress),2,Gold);
        }
        return;
    }
    if(Available && R.AccessFocus>=0)
    {
        const auto& Access=R.Field.Ladders[R.AccessFocus];
        const bool Top=S.Feet.Z>=Access.Top.Z-52;
        float U=X+58,Baseline=Y+81;
        Grad(U,Baseline-25,291,50,Tone(Coal,.83f));
        Rect(U,Baseline-25,3,50,Gold);
        Keycap(TEXT("E"),U+28,Baseline,26,25,White,true);
        Text(Top?TEXT("CLIMB DOWN"):TEXT("CLIMB LADDER"),U+56,Baseline,22,Frost,Heavy);
        return;
    }
    if(Available && R.Fleet.Valid(R.Fleet.Focus))
    {
        const auto& V=R.Fleet[R.Fleet.Focus];
        float U=X+58,Baseline=Y+81;
        Grad(U,Baseline-33,371,70,Tone(Coal,.9f));
        Rect(U,Baseline-33,3,70,Teal);
        Keycap(TEXT("E"),U+28,Baseline,26,25,White,true);
        Text(FString(TEXT("BOARD  "))+V.Data().Name,U+56,Baseline-11,23,Frost,Heavy);
        Text(V.Data().Role,U+57,Baseline+15,12,Teal,Label);
        return;
    }
    if(!S.Ready()) return;
    const auto& Hdl=S.Handling;
    const auto& Stock=R.Stock;
    float U=X+58,V=Y+81;
    if(Hdl.Action==EManipulation::Fitting)
    {
        FString Name=FString(Hdl.Target>0?TEXT("FITTING   "):TEXT("REMOVING   "))+FString(FitLabel::Name(FMath::Abs(Hdl.Target))).ToUpper();
        Text(Name,X,Y+89,14,Frost,Label,.5f,true,.42f);
        Rect(X-60,Y+105,120,3,Tone(Coal,.78f));
        Rect(X-60,Y+105,120*Hdl.Phase(),3,Teal);
        return;
    }
    if(Available && Stock.Focus>=0)
    {
        const auto& Store=Stock.Items[Stock.Focus];
        bool Military=Store.Military;
        FString Name=Store.Label().ToUpper();
        FString Info=Store.Detail();
        Ink Hue=Military?Gold:Teal;
        float Width=FMath::Max3(208.f,WidthOf(Info,12)+87.f,WidthOf(Name,24,Heavy)+87.f);
        Width=FMath::Min(Width,X-98.f);
        Grad(U,V-33,Width+64,70,Tone(Coal,.9f));
        Rect(U,V-33,3,70,Hue);
        Keycap(TEXT("E"),U+28,V,26,25,White,true);
        Text(Name,U+57,V-11,24,Frost,Heavy);
        Text(Info,U+57,V+15,12,Hue,Label);
        return;
    }
    const auto& Pack=S.Bag;
    if(Stock.Flash>0 && Hdl.Shoulder<.3f)
    {
        float Alpha=Ramp(0,.45f,Stock.Flash);
        Text(Stock.Picked,X,Y+106,17,Tone(Teal,Alpha),Heavy,.5f,true,1.22f);
    }
    if(Hdl.Action==EManipulation::Radio)
    {
        Text(TEXT("CALLING RECON"),X,Y+70,13,Frost,Label,.5f);
        Rect(X-47,Y+86,94,3,Tone(Coal,.62f));
        Rect(X-47,Y+86,94*Hdl.Phase(),3,Teal);
        return;
    }
    if(Hdl.Action==EManipulation::Reload || Hdl.Action==EManipulation::Plate || Hdl.Action==EManipulation::Heal)
    {
        const TCHAR* Word=Hdl.Action==EManipulation::Reload?TEXT("RELOADING"):(Hdl.Action==EManipulation::Plate?TEXT("FITTING PLATE"):TEXT("TREATING WOUND"));
        Text(Word,X,Y+70,13,Frost,Label,.5f);
        Rect(X-47,Y+86,94,3,Tone(Coal,.62f));
        Rect(X-47,Y+86,94*Hdl.Phase(),3,White);
        return;
    }
    if(!Hdl.Free() || Hdl.Shoulder>.38f || S.Run>.42f) return;
    const auto& Mag=Pack.Hand();
    const auto& Spec=ArmSpec(Mag.Key);
    bool Empty=Mag.Rounds<=0;
    bool Low=Mag.Rounds<Spec.Capacity*.23f;
    if(Low)
    {
        bool Supply=Pack.Ammo[RoundsFor(Mag.Key).Supply]>0;
        if(Supply) Keycap(TEXT("R"),X-38,Y+64,19,19,Gold);
        Text(Supply?TEXT("RELOAD"):(Empty?TEXT("OUT OF AMMO"):TEXT("LOW AMMO")),X+(Supply?9:0),Y+64,16,Gold,Heavy,.5f);
    }
    else if(R.Options.ShowHints && S.HP<68 && Pack.Kits>0)
    {
        Keycap(TEXT("H"),X-53,Y+64,20,20,Frost);
        Text(TEXT("USE MED KIT"),X+10,Y+64,14,White,Label,.5f);
    }
    else if(R.Options.ShowHints && S.Shield<1 && Pack.Armor>0)
    {
        Keycap(TEXT("T"),X-53,Y+64,20,20,Frost);
        Text(TEXT("FIT ARMOR"),X+7,Y+64,14,White,Label,.5f);
    }
}
