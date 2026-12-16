#include "Display.h"

namespace Tide::Print
{
void FDisplay::Crosshair()
{
    double Aim=Eye.Aim;
    int Id=Watch.Submerging?-1:Ride?Watch.Vehicle>=0&&(M.Rides[Watch.Vehicle].Kind==EVehicle::Jet||M.Rides[Watch.Vehicle].Kind==EVehicle::Bike||M.Rides[Watch.Vehicle].Kind==EVehicle::Ray)?0:3:Watch.Held().Id;
    bool Has=Id>=0;
    double Scope=Id==2?Step(.78,.96,Aim):0.;
    const V2 P(X,Y);
    const C Hue=Ride?Gold:Has?RGB(Kit(Id).Color):Paper;
    const double Spray=Eye.Kick*(Id==1?16.:9.)+Eye.Travel*7.;
    const double Size=(Id==1?28.:Id==2?13.:Id==3?15.:Id==4?14.:8.)+Spray;
    auto Tick=[&](V2 A,V2 B,C Tone,double Width)
    {
        Segment(A,B,Op(Ink,Tone.A*.9),Width+2.);
        Segment(A,B,Tone,Width);
    };
    double Alpha=(Watch.Med<=0.&&Watch.Load<=0.)?1.:.26;
    if(Has&&(Ride||Aim<.98))
    {
        double Ease=Ride?1.:Step(1.,.11,Aim);
        double Gap=Size*(Ride?1.-.41*Aim:1.-.62*Aim);
        C Color=Op(Paper,Alpha*Ease);
        if(Id==4)
        {
            for(int I=0;I<2;++I)
            {
                double A=180.*I-74.+M.Time*68.;
                Ring(P,Gap,Op(Ink,Alpha*.84*Ease),4.3,A,121.,20);
                Ring(P,Gap,Color,1.9,A,121.,20);
                Ring(P,Gap,Op(Hue,Alpha*Ease),2.6,A+124.,15.,4);
            }
        }
        else if(Id==1||Id==3)
        {
            for(int I=0;I<4;++I)
            {
                double A=90.*I-29.;
                Ring(P,Gap,Op(Ink,Alpha*.84*Ease),4.3,A,58.,11);
                Ring(P,Gap,Color,2.1,A,58.,11);
            }
        }
        else
        {
            for(V2 D:{V2(-1,0),V2(0,1),V2(0,-1),V2(1,0)})
                Tick(P+D*Gap,P+D*(Gap+(Id==2?11.:7.)),Color,1.98);
        }
    }
    if(Scope>.01)
    {
        double Extent=.099*W;
        for(V2 D:{V2(-1,0),V2(0,1),V2(0,-1),V2(1,0)})
        {
            V2 Side0(-D.Y,D.X);
            Segment(P+D*6.,P+D*(Extent*.77),Op(Ink,Scope*.91),1.85);
            Segment(P+D*6.,P+D*16.,Op(Hue,Scope),1.25);
            for(int I=1;I<=3;++I)
            {
                V2 Dot=P+D*(I*.165*Extent);
                Segment(Dot-Side0*3.,Dot+Side0*3.,Op(Ink,Scope*.94),1.4);
            }
        }
        auto Ray=M.Cast(Eye.P,Eye.Angles.Vector(),Kit(2).Distance,M.Focus,true,true);
        Write(Ray.Hit?Distance(Ray.D):TEXT("620+ M"),X,Y+Extent*.51,11.,Op(Paper,Scope),Cond,.5,.5,true);
    }
    double CenterSize=Aim>.6?5.4:Has?4.7:5.1;
    Mark(Glyphs::Pip,X,Y,CenterSize+2.,Op(Ink,Alpha*.91));
    Mark(Glyphs::Pip,X,Y,CenterSize,Op(Aim>.46?Hue:Paper,Alpha));
    if(Watch.Load>0.||Watch.Med>0.)
    {
        bool Healing=Watch.Med>0.;
        double Progress=Healing?Sat(1.-Watch.Med/2.12):Sat(1.-Watch.Load/FMath::Max(.01,Watch.Recharge));
        C Accent=Healing?Cool:Hue;
        Ring(P,30.,Op(Ink,.71),6.);
        Ring(P,30.,Accent,3.8,-90.,Progress*360.);
        Write(Healing?TEXT("PATCHING"):TEXT("RECHARGING"),X,Y+49.,14.,Paper,Cond,.5,1.12,true);
    }
    if(Eye.Hit>.055&&Pilot)
    {
        double Ease=Step(.07,.55,Eye.Hit);
        C Color=Op(Eye.Kill>.16?Hit:Eye.Break>.23?Wave:Eye.Head?Gold:Paper,Ease);
        double D=11.+Eye.Hit*6.;
        for(int I=0;I<4;++I)
        {
            V2 Axis=Tilt({1.,0.},45.+I*90.);
            Tick(P+Axis*D,P+Axis*(D+10.),Color,2.9);
        }
        Write(Number(Eye.HitDmg),X+39.,Y-39.-(1.-Eye.Hit)*25.,Eye.Head?26.:20.,Color,Strong,0.,0.,true);
        if(Eye.Break>.25)
            Write(TEXT("SHIELD DOWN"),X,Y-90.,14.,Op(Wave,FMath::Min(1.,Eye.Break*2.)),Cond,.5,.9,true);
    }
    if(!M.Prompt.IsEmpty()&&Pilot&&Watch.Med<=0.&&Watch.Load<=0.&&!Ride&&Aim<.54)
    {
        bool Two=!M.SubPrompt.IsEmpty();
        double Width=FMath::Max(Measure(M.Prompt,18.,Cond,.73),Measure(M.SubPrompt,12.,Cond,.74))+80.;
        double Top=Y+81.,L=X-Width*.5;
        C Color=M.Items.IsValidIndex(M.NextItem)?ItemColor(M.Items[M.NextItem]):Cool;
        double Height0=Two?66.:47.;
        Blade(L,Top,Width,Height0,Op(Ink,.89),8.);
        Blade(L,Top,4.,Height0,Color,8.);
        Key(TEXT("E"),L+19.,Top+(Height0-29.)*.5,29.,Ink,Color);
        Write(M.Prompt,L+61.,Top+14.,18.,Paper,Cond,0.,.73);
        if(Two)Write(M.SubPrompt,L+61.,Top+40.,12.,Color,Cond,0.,.74);
    }
}
void FDisplay::Reactions()
{
    bool Outside=V::Dist2D(Watch.P,M.Center)>M.Radius&&M.Armed;
    if(Outside)
    {
        Sprite(Glyphs::Shroud,0,0,W,H,RGB(0x4243a8,.41+.089*FMath::Cos(Clock*5.)));
        Blade(X-148.,117.,286.,35.,Op(Ink,.82),9.);
        Mark(Glyphs::Storm,X-119.,134.,25.,Hit);
        Write(TEXT("OUTSIDE THE EYE"),X+7.,126.,17.,Hit,Strong,.5,.1);
    }
    if(Eye.Hurt>.025)
    {
        Sprite(Glyphs::Shroud,0,0,W,H,Op(RGB(0xcd381c),Eye.Hurt*.69));
        if(Sim-Player.LastHit<1.38)
        {
            double A=R::NormalizeAxis(Eye.HurtYaw-Eye.Angles.Yaw)-90.;
            C Danger=Op(RGB(0xff502c),Step(.027,.42,Eye.Hurt));
            for(int I=0;I<16;++I)
            {
                const double Pos=(I-7.5)/8.;
                Ring({X,Y},129.,Op(Danger,1.-Pos*Pos),2.6+7.5*(1.-FMath::Abs(Pos)),A+(I-8.)*3.,3.34,2);
            }
            V2 D=Tilt({0,-1},A+90.);
            Tri(V2(X,Y)+D*143.,V2(X,Y)+Tilt(D,-3.9)*159.,V2(X,Y)+Tilt(D,3.9)*159.,Danger);
        }
    }
    if(Eye.Heal>.035)Sprite(Glyphs::Shroud,0,0,W,H,Op(Cool,Eye.Heal*.39));
    if(M.Lightning>.16&&M.Radius<760.)Box(0,0,W,H,Op(Paper,M.Lightning*.086));
    if(M.Feed.Until>Sim)
    {
        double Fade=Step(.0,.44,M.Feed.Until-Sim);
        double Wid=Measure(M.Feed.Text,16.,Cond,1.)+Measure(M.Feed.Detail,18.,Body)+16.;
        double L=X-Wid*.5;
        double Top=Y+175.-Eye.Kill*12.;
        Write(M.Feed.Text,L,Top+2.,16.,Op(Paper,Fade),Cond,0.,1.,true);
        Write(M.Feed.Detail,X+Wid*.5,Top,18.,Op(Gold,Fade),Body,1.,0.,true);
    }
}
void FDisplay::Journal()
{
    double Top=Inset+8.;
    for(int I=0;I<M.Events.Num()&&I<4;++I)
    {
        const auto& Event=M.Events[I];
        double Age=Sim-Event.At;
        double Opacity=Step(6.7,5.15,Age);
        if(Opacity<.01)continue;
        double L=Inset-7.-Step(.27,0.,Age)*18.;
        double ActorA=Measure(Event.A,13.4,Body);
        double Wid=ActorA+Measure(Event.B,13.4,Body)+79.;
        Ramp(L,Top-7.,Wid+18.,28.,Op(Ink,Opacity*.67),Op(Ink,Opacity*.14),true);
        if(Event.Player)Box(L,Top-7.,3.,28.,Op(Gold,Opacity));
        Write(Event.A,L+10.,Top,13.4,Op(Event.A==TEXT("YOU")?Gold:Paper,Opacity),Body);
        if(Event.Icon>=0)Mark(GearIcon(Event.Icon),L+ActorA+38.,Top+7.,Event.Icon==4?21.:34.,Op(Mist,Opacity));
        else Mark(Glyphs::Storm,L+ActorA+38.,Top+7.,19.,Op(Wave,Opacity));
        Write(Event.B,L+ActorA+66.,Top,13.4,Op(Event.B==TEXT("YOU")?Hit:Mist,Opacity),Body);
        Top+=32.;
    }
    if(Pilot&&M.Toast.Until>Sim)
    {
        auto& Info=M.Toast;
        double Alpha=Step(.0,.47,Info.Until-Sim);
        double Top0=V::Dist2D(Watch.P,M.Center)>M.Radius?177.:99.;
        double Width=FMath::Max(Measure(Info.Text,20.,Strong,.1),Measure(Info.Detail,13.4,Body));
        Sprite(Glyphs::Aura,X-Width-73.,Top0-31.,Width*2.+146.,113.,Op(Ink,Alpha*.76));
        Write(Info.Text,X,Top0,20.,Op(Info.Color,Alpha),Strong,.5,.1,true);
        Write(Info.Detail,X,Top0+31.,13.4,Op(Paper,Alpha),Body,.5,0.,true);
    }
}
void FDisplay::WorldMarkers()
{
    auto Tag=[&](V Location,const Icon& Shape,C Color,double Size,const FString& Title,bool Important)
    {
        double Z0=0.;
        V2 Pos=Project(Location,Z0);
        bool Outside=Z0<.08||Pos.X<92.||Pos.X>W-92.||Pos.Y<99.||Pos.Y>H-168.;
        if(Outside)
        {
            if(!Important)return;
            V Relative=Eye.Angles.UnrotateVector(Location-Eye.P);
            V2 Rel(Relative.Y,-Relative.Z);
            if(Relative.X<0.)Rel.Y=FMath::Abs(Rel.Y)+FMath::Abs(Relative.X)*.26;
            double Edge=FMath::Max(FMath::Abs(Rel.X)/(X-133.),FMath::Abs(Rel.Y)/(Y-191.));
            if(Edge<.0001)return;
            Pos=V2(X,Y)+Rel/Edge;
            Mark(Glyphs::Arrow,Pos.X,Pos.Y,Size,Color,FMath::RadiansToDegrees(FMath::Atan2(Rel.Y,Rel.X))+90.);
        }
        else
        {
            Mark(Shape,Pos.X,Pos.Y,Size+5.,Op(Ink,.89));
            Mark(Shape,Pos.X,Pos.Y,Size,Color);
        }
        Write(Title,Pos.X,Pos.Y+Size*.6,14.,Color,Cond,.5,.64,true);
    };
    if(UI.Pinged)Tag(UI.Marker+Z(2.),Glyphs::Marker,Gold,29.,Distance(V::Dist(Watch.P,UI.Marker)),true);
    if(Plane&&UI.WaitingForInput)return;
    if(Air||Plane)
    {
        for(auto& Site:M.Sites)
        {
            if(V::DistSquared(Site.Pos,Watch.P)>725.*725.)continue;
            double Depth=0.;
            V2 P=Project(Site.Pos+Z(9.),Depth);
            if(Depth<62.||P.X<114.||P.X>W-267.||P.Y<127.||P.Y>H-159.)continue;
            double Alpha=Step(725.,394.,Depth)*Step(62.,123.,Depth);
            if(Alpha<.13)continue;
            const double Width=Measure(Site.Name,14.,Cond,1.35);
            Blade(P.X-Width*.5-10.,P.Y-15.,Width+14.,27.,Op(Ink,.57*Alpha),6.);
            Write(Site.Name,P.X,P.Y-9.,14.,Op(Paper,Alpha),Cond,.5,1.35,true);
            Tri({P.X-4.,P.Y+13.},{P.X+4.,P.Y+13.},{P.X,P.Y+18.},Op(Paper,.78*Alpha));
        }
    }
    else if(!Ride&&Eye.Aim<.3)
    {
        int Shown=0;
        for(int I=0;I<M.Rides.Num()&&Shown<4;++I)
        {
            const auto& U=M.Rides[I];
            double D=V::Dist(Eye.P,U.P);
            if(!U.Active||U.Driver!=-1||D>74.||D<5.)continue;
            V Point=U.P+Z(U.Kind==EVehicle::Jet?3.7:U.Kind==EVehicle::Bike?2.22:2.81);
            if(!M.Clear(Eye.P,Point))continue;
            Tag(Point,UnitIcon(U.Kind),Cool,22.,Distance(D),false);++Shown;
        }
    }
    if(Eye.Aim<.49)
    {
        if(!Plane)for(int Id:M.Moorings)
        {
            const auto& Box=M.Items[Id];
            if(!Box.Active)continue;
            double D=V::Distance(Eye.P,Box.P);
            if(D>(Watch.Wet?73.:48.)||(D<3.7&&Watch.Submerging))continue;
            V At=Watch.Submerging?Box.P+Z(.96):Flat(Box.P)+Z(1.7);
            if(!M.Clear(Eye.P,At))continue;
            Tag(At,Glyphs::Case,Cool,18.,Watch.Wet?TEXT("REEF CACHE  ")+Distance(D):Distance(D),false);
        }
        for(const auto& It:M.Items)
        {
            if(It.Type!=ELoot::Supply||!It.Active||It.Fall<=0.)continue;
            Tag(It.P+Z(9.),Glyphs::Case,Gold,23.,Distance(V::Dist(Watch.P,It.P)),false);
        }
    }
}
}
