#include "Display.h"
using namespace Instrument;
using namespace BW;

void FOverlay::Compass()
{
    static const TCHAR* Names[]={TEXT("N"),TEXT("NE"),TEXT("E"),TEXT("SE"),TEXT("S"),TEXT("SW"),TEXT("W"),TEXT("NW")};
    const float Bearing=FRotator::ClampAxis(R.Look.Yaw);
    const int Mid=FMath::RoundToInt(Bearing/5.f);
    float Full=FMath::Lerp(1.f,.65f,Ease(S.Handling.Shoulder));
    if(S.Drop==EDescent::Cabin) Full=Ramp(6.1f,6.6f,T);
    for(int Hdg=Mid-12;Hdg<=Mid+12;++Hdg)
    {
        int Direction=(Hdg*5+360)%360;
        bool Cardinal=(Direction%45)==0;
        bool Big=Direction%15==0;
        float Delta=Hdg*5-Bearing;
        float U=X+Delta*5.13f;
        float Amount=Ramp(58,38,FMath::Abs(Delta))*Full;
        if(Amount<.02f) continue;
        float High=Big?8.f:4.f;
        Rect(U,22.5f,Cardinal?2:1,High,Tone(Coal,.73f*Amount));
        Rect(U,21.5f,Cardinal?2:1,High,Tone(Frost,(Big?.97f:.72f)*Amount));
        if(!Big || FMath::Abs(Delta)<5) continue;
        FString LabelText=Cardinal?FString(Names[Direction/45]):Digits(Direction);
        Text(LabelText,U,42,Cardinal?16:12,Tone(White,Amount),Cardinal?Label:Mono,.5f);
    }
    Rect(X-22,30,44,23,Tone(Coal,.46f*Full));
    Text(FString::Printf(TEXT("%03d"),FMath::RoundToInt(Bearing)%360),X,41,17,Tone(White,Full),Label,.5f);
    Icon(18,X,18,11,Tone(Gold,Full),180,true);
    if(R.HasPin)
    {
        float Dir=(R.Pin-S.Feet).Rotation().Yaw;
        float Offset=Angle(Bearing,Dir);
        float U=X+FMath::Clamp(Offset*5.13f,-285.f,285.f);
        Icon(57,U,16,11,Gold,0,true);
    }
    auto& Area=R.Island.Sites[R.Island.Nearest(S.Feet)];
    bool Close=FVector::Dist2D(S.Feet,Area.Center)<FMath::Max(Area.ExtentX,Area.ExtentY)+4860;
    if(Close && S.Drop!=EDescent::Cabin && S.Handling.Shoulder<.5f)
        Text(Area.Name,X,65,13,Tone(Gold,.947f),Label,.5f,true,1.35f);
}
void FOverlay::Population()
{
    const float U=W-31;
    const bool Plane=S.Drop==EDescent::Cabin;
    const float Alpha=Plane?Ramp(.74f,1.45f,T):1.f;
    float V=40;
    Grad(U-191,V-16,199,32,Tone(Coal,.62f*Alpha),true);
    Icon(Plane?16:13,U-113,V,17,Tone(White,Alpha),0,true);
    Text(Digits(Plane?R.Ship.Aboard:R.Living),U-98,V-1,24,Tone(White,Alpha),Heavy);
    Rect(U-59,V-10,1,20,Tone(White,.36f*Alpha));
    Icon(Plane?13:12,U-38,V,18,Tone(White,Alpha),0,true);
    Text(Digits(Plane?R.Living:S.KillCount),U,V-1,24,Tone(White,Alpha),Heavy,1.f);
    if(Plane) return;
    V+=39;
    const auto& Feed=R.Combat.Feed;
    for(int I=Feed.Num()-1;I>=FMath::Max(0,Feed.Num()-4);--I)
    {
        const auto& Hit=Feed[I];
        float Age=T-Hit.Time;
        if(Age>5.f) break;
        float Fade=Ramp(5,3.8f,Age)*(1.f-.39f*Ease(S.Handling.Shoulder));
        V+=7*Ramp(.21f,0,Age);
        bool Kill=Hit.From==S.Id;
        bool Loss=Hit.Target==S.Id;
        const FString& Name=R.Troops[Hit.Target].Tag;
        float Span=Text(Name,U,V,15,Tone(Loss?Orange:Frost,Fade),Label,1);
        float Pos=U-Span-15;
        if(Hit.Weapon>=0 && Hit.Weapon<BWGun::HandheldCount)
        {
            Profile(Hit.Weapon,Pos-12,V+1,60,Tone(Coal,.82f*Fade));
            Profile(Hit.Weapon,Pos-12,V,60,Tone(Kill?Gold:White,Fade));
            Pos-=55;
        }
        else
        {
            int Symbol=Hit.Cause==EDeath::Grenade?10:Hit.Cause==EDeath::Zone?22:(Hit.Cause==EDeath::Fall?15:26);
            Icon(Symbol,Pos,V,15,Tone(Kill?Gold:White,Fade),0,true);
            Pos-=16;
        }
        if(Hit.From>=0 && Hit.From!=Hit.Target)
            Text(R.Troops[Hit.From].Tag,Pos,V,15,Tone(Kill?Teal:Frost,Fade),Label,1);
        V+=21;
    }
}
void FOverlay::Vital()
{
    const float L=31,V=H-41,Scale=158;
    Ink Hue=S.HP<31?Alert:Frost;
    Grad(L-5,V-19,280,39,Tone(Coal,.71f));
    Icon(8,L+14,V+3,19,Hue,0,true);
    Text(Digits(FMath::CeilToInt(S.HP)),L+30,V+2,24,Hue,Heavy);
    float U=L+72;
    Rect(U,V+1,Scale,7,Tone(White,.18f));
    Rect(U,V+1,Scale*S.HP*.01f,7,Hue);
    for(int I=0;I<2;++I)
    {
        float Length=Scale*.5f-1.5f;
        Rect(U+I*(Length+3),V-8,Length,5,Tone(Mist,.24f));
        Rect(U+I*(Length+3),V-8,Length*Sat((S.Shield-50*I)*.02f),5,Teal);
    }
    if(S.Bag.Revive)
    {
        Icon(0,U+Scale+22,V,19,Sea);
        Icon(8,U+Scale+22,V,13,Coal);
    }
}
void FOverlay::Armament()
{
    if(S.Water || S.Downed || S.Vehicle>=0) return;
    const auto& Pack=S.Bag;
    const auto& Mag=Pack.Hand();
    const int Key=Pack.Key();
    const int Reserve=Pack.Ammo[RoundsFor(Key).Supply];
    const auto& Spec=ArmSpec(Key);
    const float Aim=Ease(S.Handling.Shoulder);
    const float V=H-63,U=W-34;
    float Fade=FMath::Lerp(1.f,.66f,Aim);
    Grad(U-333,V-37,345,82,Tone(Coal,.744f*Fade),true);
    float Remaining=float(Mag.Rounds)/Spec.Capacity;
    Ink Hue=Remaining<=.16f?Orange:White;
    Text(Pair(Mag.Rounds),U-75,V-4,56,Tone(Hue,Fade),Heavy,1);
    Rect(U-64,V-15,1,29,Tone(Mist,Fade*.59f));
    Text(Digits(Reserve),U,V+1,28,Tone(Frost,.9f*Fade),Title,1);
    const FString Name=FString(Spec.Name).ToUpper();
    if(Aim<.9f)
    {
        float Show=Fade*(1-Aim);
        Profile(Key,U-211,V-9,127,Tone(Coal,.83f*Show));
        Profile(Key,U-211,V-10,127,Tone(Frost,Show));
        Text(Name,U-153,V+19,15,Tone(Frost,Show),Label,1,true,.56f);
        Text(Digits(Pack.Current+1),U-272,V+19,13,Tone(Teal,Show),Mono);
    }
    for(int I=0;I<3;++I)
    {
        if(I && Mag.Single) continue;
        Line(V2(U-128+I*5,V+25),V2(U-125+I*5,V+17),2.8f,Tone(Frost,Fade));
    }
    Text(AmmoLabel(RoundsFor(Key).Supply),U,V+25,12,Tone(Frost,Fade),Mono,1);
    int Segments=FMath::Min(30,Spec.Capacity);
    for(int I=0;I<Segments;++I)
    {
        float Each=133.f/Segments;
        Rect(U-133+I*Each,V+38,FMath::Max(1.f,Each-1.1f),2.65f,Tone(Hue,Fade*(float(I)<Remaining*Segments?.96f:.2f)));
    }
    if(Aim>.85f) return;
    float SlotU=U-299;
    for(int Kit:{1,2,4})
    {
        if(!(Mag.Parts&Kit)) continue;
        const bool Active=Kit==1 || (Kit==2?Mag.Zoomed:Mag.Illuminated);
        float Offset=Kit==1?0:Kit==2?21:42;
        Text(FitLabel::Short(Kit),SlotU,V-31+Offset,13,Tone(Active?Teal:Mist,Fade*(1-Aim)),Mono,.5f);
        Rect(SlotU-15,V-35+Offset,2,9,Tone(Active?Teal:Mist,Fade*(1-Aim)));
    }
    float At=U-4;
    float Row=V-69;
    auto Slot=[&](int Id,int Count,const TCHAR* Trigger,bool Required=true)
    {
        if(!Required && !Count) return;
        float Shown=Fade*(Count?.97f:.46f)*(1-Aim);
        Ink Paint=Tone(White,Shown);
        Grad(At-63,Row-15,70,30,Tone(Coal,Shown*.66f),true);
        Text(Digits(Count),At,Row,18,Paint,Label,1);
        Icon(Id,At-24,Row,19,Paint,0,true);
        Keycap(Trigger,At-48,Row,17,17,Paint);
        At-=71;
    };
    Slot(10,Pack.Frags,TEXT("G")); Slot(9,Pack.Armor,TEXT("T")); Slot(8,Pack.Kits,TEXT("H"));
    Slot(60,Pack.Smokes,TEXT("5"),false);
    Slot(61,Pack.Charges,TEXT("6"),false);
    Slot(11,Pack.Radio,TEXT("Q"),false); Slot(19,Pack.Glasses?1:0,TEXT("4"),false);
}

void FOverlay::Readout()
{
    if(R.Outcome==EEnding::Observe)
    {
        Rect(X-185,H-103,370,75,Tone(Coal,.67f));
        Text(TEXT("SPECTATING     /     ")+S.Tag.ToUpper(),X,H-79,21,Teal,Heavy,.5f);
        Text(TEXT("SPACE    NEXT                 ENTER    REDEPLOY"),X,H-49,14,White,Label,.5f);
    }
    else if(S.Downed)
    {
        float Progress=Sat(1-(S.UntilRevive-T)/4.4f);
        Text(TEXT("USING REVIVAL KIT"),X,H*.647f,21,Sea,Heavy,.5f);
        Rect(X-82,H*.647f+24,164,5,Tone(Coal,.73f));
        Rect(X-82,H*.647f+24,164*Progress,5,Sea);
    }
    if(R.Combat.KillTimer>0 && R.Combat.Victim>=0)
    {
        const auto& Event=R.Combat;
        float Alpha=Ramp(0,.39f,Event.KillTimer);
        float V=H*.726f+11*Ramp(2.34f,2.57f,Event.KillTimer);
        const auto& Victim=R.Troops[Event.Victim];
        float Span=Text(Victim.Tag,X+7,V,20,Tone(White,Alpha),Label);
        Text(Event.Vital?TEXT("HEADSHOT"):TEXT("ELIMINATED"),X-6,V,18,Tone(Gold,Alpha),Heavy,1);
        Icon(12,X+Span+25,V,16,Tone(Gold,Alpha),0,true);
        Text(FString::Printf(TEXT("%.0f M   /   %02d %s"),Event.KillDistance,S.KillCount,S.KillCount==1?TEXT("KILL"):TEXT("KILLS")),X,V+24,12,Tone(Mist,Alpha),Mono,.5f);
    }
    if(S.Drop==EDescent::Cabin || S.Flying()) return;
    const auto& Z=R.Zone;
    float Out=FVector::Dist2D(S.Feet,Z.Center)-Z.Radius;
    float Next=FVector::Dist2D(S.Feet,Z.Next)-Z.NextRadius;
    float Countdown=Z.HoldUntil-T;
    float Alpha=0;
    FString Message;
    Ink Hue=Orange;
    bool Escape=false;
    if(Out>0)
    {
        Message=Z.Last?TEXT("FINAL BARRAGE"):TEXT("MOVE TO SAFETY     ")+Meter(Out);
        Alpha=1;
        Escape=!Z.Last;
    }
    else if(Z.Closing && (T-Z.Pulse<3.51f || (Next>0 && Out>-3110)))
    {
        Message=Next>0 ? TEXT("STRIKE CLOSING     ")+Meter(Next) : TEXT("PERIMETER CLOSING");
        Alpha=Next>0 && Out>-3110?1.f:Ramp(3.51f,2.77f,T-Z.Pulse);
        Escape=Next>0;
        Hue=Gold;
    }
    else if(!Z.Closing && Countdown>0 && Countdown<10.8f && Next>0)
    {
        Message=TEXT("STRIKE IN     ")+Clock(Countdown);
        Escape=true;
        Hue=Gold;
        Alpha=Ramp(10.8f,10.36f,Countdown);
    }
    if(Alpha>.01f)
    {
        float V=104;
        float Offset=WidthOf(Message,19,Heavy)*.5f+14;
        Grad(X-200,V-17,200,34,Tone(Coal,.76f*Alpha),true);
        Grad(X,V-17,200,34,Tone(Coal,.76f*Alpha));
        float Ahead=Angle(R.Look.Yaw,((Out>0?Z.Center:Z.Next)-S.Feet).Rotation().Yaw);
        if(Escape)
        {
            Arc(X-Offset,V,12.f,0,360,1,Tone(Hue,.62f*Alpha));
            Icon(18,X-Offset,V,17,Tone(Hue,Alpha),Ahead,true);
        }
        else Icon(22,X-Offset,V,18,Tone(Hue,Alpha));
        Text(Message,X+10,V,19,Tone(Hue,Alpha),Heavy,.5f);
    }
}
