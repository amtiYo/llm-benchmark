#include "Display.h"
#include "Async/ParallelFor.h"

using namespace Instrument;
using namespace BW;

void FRaid::ChartIsland()
{
    using MapRGB=FVector3f;
    const int D=FIsland::Width;
    const int Edge=FIsland::Cells;
    TArray<FColor> Atlas;
    Atlas.SetNumUninitialized(D*D);
    ParallelFor(D,[&](int Row){
        int I=Edge-Row;
        for(int J=0;J<D;++J)
        {
            const FCell& Cell=Island.At(I,J);
            float Height=Cell.H;
            uint32 Noise=I*1601u+J*22901u;
            Noise=(Noise^(Noise>>15))*2246822519u;
            float Grain=((Noise^(Noise>>11))&127)/127.f-.5f;
            MapRGB Color(0,0,0);
            if(Height<=0)
            {
                float Depth=Sat(1+Height/1585.f);
                Color=FMath::Lerp(MapRGB(14,32,43),MapRGB(44,81,94),Depth*Depth);
                float Lines=FMath::Abs(FMath::Frac(-Height/510.f)-.5f);
                Color+=MapRGB(2,7,9)*Ramp(.08f,.012f,Lines);
                Color+=MapRGB(22,28,21)*Ramp(-162,-28,Height);
                Color+=MapRGB(1.f,1.f,1.f)*(Grain*3.f);
            }
            else
            {
                float relief=(Island.H(I+1,J-1)-Island.H(I-1,J+1))*.0013f;
                float Shade=FMath::Clamp(.92f+relief,.41f,1.66f);
                Color=FMath::Lerp(MapRGB(101,119,99),MapRGB(182,170,137),Ramp(900,13200,Height)*.87f+Cell.Hay*.00040f);
                Color=FMath::Lerp(Color,MapRGB(171,170,160),Cell.Rock*.0036f);
                Color=FMath::Lerp(Color,MapRGB(194,186,153),Ramp(360,32,Height));
                Color=FMath::Lerp(Color,MapRGB(133,128,112),Cell.Urban*.00335f);
                float Contour=FMath::Abs(FMath::Frac(Height/825.f)-.5f);
                float SoftShadow=1-(255-Cell.Shade)*.0034f;
                Color*=Shade*SoftShadow*(.73f+.27f*Cell.Occlusion/255.f);
                Color*=1.f-.26f*Ramp(.071f,.01f,Contour)*(1-Cell.Urban/255.f);
                Color+=MapRGB(1,1,1)*(Grain*12);
                Color=FMath::Lerp(Color,MapRGB(38,40,37),Ramp(508,361,Cell.Road));
                Color=FMath::Lerp(Color,MapRGB(217,208,182),Ramp(352,241,Cell.Road));
                Color+=MapRGB(56,60,55)*Ramp(40,0,Height);
            }
            Atlas[Row*D+J]=FColor(FMath::Clamp(Color.X,0.f,255.f),FMath::Clamp(Color.Y,0.f,255.f),FMath::Clamp(Color.Z,0.f,255.f),255);
        }
    });
    auto Stamp=[&](FVector Origin,FVector Half,float Heading,FColor Face,FColor Outline)
    {
        int II=FIsland::Bin(Origin.X), JJ=FIsland::Bin(Origin.Y);
        float Radius=Half.Size2D()+167;
        int Steps=FMath::CeilToInt(Radius/FIsland::Grid);
        FVector XAxis=East(Heading), YAxis=Right(XAxis);
        for(int I=FMath::Max(0,II-Steps);I<=FMath::Min(Edge,II+Steps);++I)
        for(int J=FMath::Max(0,JJ-Steps);J<=FMath::Min(Edge,JJ+Steps);++J)
        {
            FVector P=FVector(FIsland::Coord(I),FIsland::Coord(J),Origin.Z)-Origin;
            const float DX=FMath::Abs(P|XAxis)-Half.X;
            const float DY=FMath::Abs(P|YAxis)-Half.Y;
            if(FMath::Max(DX,DY)<116.f)
                Atlas[(Edge-I)*D+J]=(FMath::Max(DX,DY)<0.f)?Face:Outline;
        }
    };
    for(const FSite& Area:Island.Sites)
        if(Area.Type==EPort::Airfield)
            Stamp(Area.Center,FVector(14300,970,0),Area.Heading,FColor(73,79,80),FColor(186,187,172));
    const auto& ShipBase=Field.Escort;
    if(ShipBase.Hull>=0)
    {
        Stamp(ShipBase.Berth.GetLocation(),FVector(4440,686,0),ShipBase.Berth.Rotator().Yaw,FColor(165,174,171),FColor(51,60,62));
        Stamp(ShipBase.Berth.GetLocation(),FVector(1895,369,0),ShipBase.Berth.Rotator().Yaw,FColor(198,201,194),FColor(105,119,121));
    }
    if(Island.Strait.Site>=0)
    {
        const auto& Span=Island.Strait;
        FVector Mid=Span.At(.5f*Span.Length());
        Stamp(Mid,FVector(.5f*Span.Length()+490,512,0),Span.Heading,FColor(89,101,103),FColor(40,54,59));
        Stamp(Mid,FVector(.5f*Span.Length()+490,302,0),Span.Heading,FColor(217,208,182),FColor(47,54,52));
        for(int I=0;I<2;++I)
            Stamp(Span.At(Span.Hinge()+2400*I),FVector(113,720,0),Span.Heading,FColor(245,179,93),FColor(43,55,59));
    }
    for(auto& House:Field.Buildings) if(!House.Crossing)
        Stamp(House.Center,House.Half,House.Yaw,FColor(212,197,174),FColor(36,44,43));
    UI.Map=Keep(UTexture2D::CreateTransient(D,D,PF_B8G8R8A8,NAME_None,
        TConstArrayView64<uint8>(reinterpret_cast<uint8*>(Atlas.GetData()),Atlas.Num()*4)));
    UI.Map->SRGB=true;
    UI.Map->NeverStream=true;
    UI.Map->Filter=TF_Bilinear;
    UI.Map->AddressX=UI.Map->AddressY=TA_Clamp;
    UI.Map->UpdateResource();
}

void FInstruments::Constrain()
{
    float Limit=FIsland::Extent*(1-1.f/Zoom);
    MapCenter.X=FMath::Clamp(MapCenter.X,-double(Limit),double(Limit));
    MapCenter.Y=FMath::Clamp(MapCenter.Y,-double(Limit),double(Limit));
}

void FOverlay::MapBody(bool Small,V2 Center,float Size,V2 Target,float Span)
{
    float Radius=Size*.5f;
    float L=Center.X-Radius, A=Center.Y-Radius;
    float Scale=Size/Span;
    V2 Lo(L,A),Hi(L+Size,A+Size);
    auto On=[&](V2 P,float Margin=0)
    {
        return FMath::Abs(P.X-Center.X)<Radius-Margin && FMath::Abs(P.Y-Center.Y)<Radius-Margin;
    };
    auto Pinch=[&](V2 P,float Margin)
    {
        auto V=P-Center;
        return Center+V*FMath::Min(1.,(Radius-Margin)/FMath::Max3(.0001,FMath::Abs(V.X),FMath::Abs(V.Y)));
    };
    auto UV=[&](FVector Pos){return Center+(V2(Pos.Y,-Pos.X)-Target)*Scale;};
    auto Clip=[&](V2 P,V2 Q,float Thickness,Ink Color)
    {
        V2 Vector=Q-P;
        double Near=0,Far=1;
        for(int Axis=0;Axis<2;++Axis)
        {
            if(FMath::Abs(Vector[Axis])<.001)
            {
                if(P[Axis]<Lo[Axis] || P[Axis]>Hi[Axis]) return;
                continue;
            }
            double Enter=(Lo[Axis]-P[Axis])/Vector[Axis],Exit=(Hi[Axis]-P[Axis])/Vector[Axis];
            if(Enter>Exit) Swap(Enter,Exit);
            Near=FMath::Max(Near,Enter);
            Far=FMath::Min(Far,Exit);
        }
        if(Far<=Near) return;
        Line(P+Vector*Near,P+Vector*Far,Thickness,Color);
    };
    auto Ring=[&](FVector Point,float Range,Ink Color,bool Fill)
    {
        V2 M=UV(Point);
        double Rho=Range*Scale;
        double Delta=(M-Center).Size();
        if(Rho>Delta+Size*.725) return;
        if(Fill)
        {
            if(Rho+Size*.72<Delta) Rect(L,A,Size,Size,Tone(Color,.22f));
            else
            {
                const int N=Small?96:198;
                double Step=Size/N;
                for(int I=0;I<N;++I)
                {
                    float B=A+I*Step;
                    double Z=Rho*Rho-FMath::Square(B+Step*.5-M.Y);
                    if(Z<=0) Rect(L,B,Size,Step,Tone(Color,.22f));
                    else
                    {
                        double DeltaX=FMath::Sqrt(Z);
                        Rect(L,B,FMath::Clamp(M.X-DeltaX-L,0.,double(Size)),Step,Tone(Color,.22f));
                        float RightSide=FMath::Clamp(M.X+DeltaX-L,0.,double(Size));
                        Rect(L+RightSide,B,Size-RightSide,Step,Tone(Color,.22f));
                    }
                }
            }
        }
        if(Rho+Size*.72<Delta || Range<=1) return;
        int N=FMath::Clamp(FMath::CeilToInt(FMath::Sqrt(Rho)*7),32,360);
        V2 Prior=M+Forward(0)*Rho;
        for(int I=1;I<=N;++I)
        {
            V2 U=M+Forward(I*360.f/N)*Rho;
            Clip(Prior,U,Small?1.7f:2.1f,Color);
            Prior=U;
        }
    };
    auto Dashed=[&](V2 P,V2 Q,Ink Color,float Dash,float Thick)
    {
        float Dist=(Q-P).Size();
        V2 Unit=(Q-P).GetSafeNormal();
        for(float I=0;I<Dist;I+=Dash*1.65f)
            Clip(P+Unit*I,P+Unit*FMath::Min(I+Dash,Dist),Thick,Color);
    };
    constexpr float SpanWorld=FIsland::Extent*2;
    Rect(L,A,Size,Size,Tone(Coal,.85f));
    Texture(D.Map,L,A,Size,Size,Small?Tone(Frost,.89f):White,
        V2(.5,.5)+(Target-V2(Span*.5,Span*.5))/SpanWorld,V2(Span/SpanWorld,Span/SpanWorld));

    const int Grid=Small?24:8;
    for(int I=0;I<=Grid;++I)
    {
        const double P=(double(I)/Grid-.5)*SpanWorld;
        V2 Dot=Center+(V2(P,P)-Target)*Scale;
        const double Side=SpanWorld*Scale/Grid;
        Ink Fog=Tone(White,Small?.15f:.17f);
        if(Dot.X>=L && Dot.X<=Hi.X) Rect(Dot.X,A,1,Size,Fog);
        if(Dot.Y>=A && Dot.Y<=Hi.Y) Rect(L,Dot.Y,Size,1,Fog);
        if(Small || I==Grid) continue;
        if(Dot.X+Side*.5>=L && Dot.X+Side*.5<=Hi.X)
            Text(FString::Chr(TCHAR('A'+I)),Dot.X+Side*.5,A-14,13,Mist,Mono,.5f,false);
        if(Dot.Y+Side*.5>=A && Dot.Y+Side*.5<=Hi.Y)
            Text(Digits(I+1),L-15,Dot.Y+Side*.5,13,Mist,Mono,.5f,false);
    }
    const auto& Z=R.Zone;
    const bool Plane=S.Drop==EDescent::Cabin;
    const bool CanJump=T<R.Ship.Limit+6;
    if(!Plane)
    {
        Ring(Z.Center,Z.Radius,Tone(Alert,.86f),true);
        Ring(Z.Next,Z.NextRadius,Tone(White,.89f),false);
        for(const auto& Shot:Z.Incoming)
        {
            V2 P=UV(Shot.End);
            if(!On(P,12) || Shot.Contact-T>2.65f) continue;
            Icon(26,P.X,P.Y,Small?12:15,Tone(Orange,.87f),0,true);
            Arc(P.X,P.Y,10,0,360*Sat((Shot.Contact-T)/2.65f),1.4f,Orange);
        }
        if(FVector::Dist2D(S.Feet,Z.Next)>Z.NextRadius)
        {
            FVector Dest=Z.Next+(S.Feet-Z.Next).GetSafeNormal2D()*Z.NextRadius;
            Dashed(UV(S.Feet),UV(Dest),Tone(Frost,.71f),Small?4.f:9.f,1.35f);
        }
    }
    for(const auto& Parcel:R.Air.Cargo)
    {
        if(!Parcel.Inbound || Parcel.OpenAt>0) continue;
        auto Dot=UV(Parcel.Goal);
        if(!On(Dot,12)) continue;
        bool Land=Parcel.GroundAt>0;
        Icon(0,Dot.X,Dot.Y,Small?17:24,Tone(Coal,.78f));
        Icon(Land?21:14,Dot.X,Dot.Y,Small?13:18,Gold,0,true);
        if(!Land) Arc(Dot.X,Dot.Y,10,0,360*Sat((T-Parcel.Release)/Parcel.Descent),1,Gold);
    }
    if(const auto* Sweep=R.Air.Support(S.Id,T))
    {
        float Age=T-Sweep->Last;
        Ring(Sweep->Center,Sweep->Radius,Tone(Teal,.39f),false);
        if(Age<1.73f)
            Ring(Sweep->Center,Sweep->Radius*Sat(Age/1.73f),Tone(Teal,.58f*(1-Sat(Age/1.73f))),false);
        auto IconPos=UV(Sweep->Position);
        if(On(IconPos,9)) Icon(16,IconPos.X,IconPos.Y,15,Sea,Sweep->Rotation.Yaw,true);
        for(const auto& Ping:Sweep->Returns)
        {
            auto Dot=UV(Ping.Point);
            bool Outside=!On(Dot,8);
            float Fade=Ramp(3.43f,2.4f,Age);
            if(Outside && !Small) continue;
            if(Outside)
            {
                auto V=(Dot-Center);
                Dot=Pinch(Dot,9);
                Icon(18,Dot.X,Dot.Y,11,Tone(Orange,Fade*.94f),FMath::RadiansToDegrees(FMath::Atan2(V.X,-V.Y)),true);
            }
            else
            {
                float Width=Ping.Kind<0?10:17;
                Icon(0,Dot.X,Dot.Y,Width+4,Tone(Coal,Fade*.82f));
                Icon(Ping.Kind>=0?32+Ping.Kind:57,Dot.X,Dot.Y,Width,Tone(Orange,Fade),0,true);
                if(Age<1.15 && On(Dot,19)) Arc(Dot.X,Dot.Y,9+9*Age,0,360,1.5f,Tone(Orange,1-Age));
            }
        }
    }
    if(Small || D.Zoom>1.17f)
    {
        for(const auto& V:R.Fleet.List)
        {
            if(!V.Vacant() || V.Velocity.SizeSquared2D()>250*250) continue;
            V2 P=UV(V.Pos);
            if(!On(P,12)) continue;
            if(!Small && D.Zoom<2.f && !V.Flying() && !V.Armored() && !V.Boat()) continue;
            float Width=Small?17:23;
            Icon(0,P.X,P.Y,Width*1.04f,Tone(Coal,.55f));
            Icon(32+V.Kind(),P.X,P.Y,Width*.91f,Sea,0,true);
        }
    }
    if(!Small)
    {
        for(const auto& Area:R.Island.Sites)
        {
            if(Area.Name.IsEmpty()) continue;
            V2 P=UV(Area.Center);
            float LabelSize=FMath::Lerp(15.f,20.f,Sat((D.Zoom-1)*.52f));
            float Width=WidthOf(Area.Name,LabelSize,Heavy);
            if(!On(P,13) || P.X<L+Width*.5f+6 || P.X>Hi.X-Width*.5f-6) continue;
            Rect(P.X-Width*.5f-6,P.Y-9,Width+12,18,Tone(Coal,.38f));
            Text(Area.Name,P.X,P.Y,LabelSize,White,Heavy,.5f,true,.42f);
        }
    }
    if(CanJump)
    {
        FVector Front=R.Ship.At(R.Ship.Clear),Back=R.Ship.At(R.Ship.Limit);
        V2 Start=UV(Front),End=UV(Back);
        Dashed(Start,End,Tone(Frost,.85f),Small?8.f:10.f,1.6f);
        if(On(Start,6)) Icon(2,Start.X,Start.Y,10,White);
        if(On(End,10)) Icon(18,End.X,End.Y,16,White,R.Ship.Course,true);
        V2 Craft=Pinch(UV(R.Ship.Pose.GetTranslation()),14);
        if(Plane || On(UV(R.Ship.Pose.GetTranslation()),8)) Icon(16,Craft.X,Craft.Y,Small?17:28,Plane?Teal:White,R.Ship.Course,true);
    }
    if(R.HasPin)
    {
        V2 Mark=Pinch(UV(R.Pin),10);
        if(!Small) Dashed(Plane?UV(R.Ship.Pose.GetLocation()):UV(S.Feet),Mark,Tone(Gold,.65f),5,1.55f);
        Icon(4,Mark.X,Mark.Y-(Small?5:10),Small?18:26,Gold,0,true);
        if(!Small) Text(Meter(FVector::Dist2D(S.Feet,R.Pin)),Mark.X,Mark.Y+12,14,Gold,Label,.5f);
    }
    if(!Plane)
    {
        V2 Here=Pinch(UV(S.Feet),10);
        Icon(1,Here.X,Here.Y,Small?54:69,Tone(Teal,.25f));
        Icon(17,Here.X,Here.Y,Small?22:29,Coal,R.Look.Yaw);
        Icon(17,Here.X,Here.Y,Small?17:23,Teal,R.Look.Yaw);
    }
    Frame(L,A,Size,Size,Tone(White,.38f));
}

void FOverlay::MiniMap()
{
    const bool Free=S.Flying();
    float Left=33,Size=Free?165:160,Top=H-Size-(Free?52:95);
    V2 Center(Left+Size*.5f,Top+Size*.5f);
    Rect(Left-3,Top-3,Size+6,Size+6,Tone(Coal,.72f));
    float Span=Free?FMath::Clamp(S.Landing*2.7f,31400.f,148000.f):23200.f;
    if(S.Vehicle>=0) Span=R.Fleet[S.Vehicle].Flying()?46400:35900;
    MapBody(true,Center,Size,V2(S.Feet.Y,-S.Feet.X),Span);
    float Status=Top-20;
    auto StatusRow=[&](const FString& Caption,Ink Tint,int Symbol)
    {
        Grad(Left-3,Status-12,216,25,Tone(Coal,.89f));
        Icon(Symbol,Left+9,Status,16,Tint,0,true);
        Text(Caption,Left+24,Status,14,Tint,Label);
        Status-=25;
    };
    for(const auto& Parcel:R.Air.Cargo) if(Parcel.Inbound && T-Parcel.Release<4)
        StatusRow(TEXT("AIRDROP INBOUND"),Gold,14);
    if(const auto* Scan=R.Air.Support(S.Id,T))
    {
        int32 Targets=Scan->Returns.Num();
        FString Reading=Scan->Sweeps>0?Digits(Targets)+(Targets==1?TEXT(" CONTACT"):TEXT(" CONTACTS")):TEXT("INBOUND");
        StatusRow(TEXT("RECON   /   ")+Reading,Teal,11);
        Rect(Left-3,Top-8,(Size+6)*Sat(1-(T-Scan->Started)/Scan->OnAir),2.1,Teal);
    }
    if(T-R.Air.Spotted<2.33f)
        StatusRow(TEXT("SPOTTED  /  FIND COVER"),Orange,22);
    else if(T<R.Air.HostileUntil) StatusRow(TEXT("HOSTILE RECON"),Gold,11);
    Keycap(TEXT("M"),Left+12,Top+11,20,17,Frost);
    Text(TEXT("N"),Left+Size*.5f,Top+10,13,Frost,Label,.5f);
    float Scale=Free?10000:5000;
    Rect(Left+7,Top+Size-8,Scale*Size/Span,1.25f,White);
    Text(Free?TEXT("100m"):TEXT("50m"),Left+7,Top+Size-16,10,White,Label);
    const auto& Z=R.Zone;
    float ClockNow=(Z.Closing?Z.End:Z.HoldUntil)-T;
    float YPos=Top+Size+15;
    Ink Hue=Z.Closing?Orange:Frost;
    Grad(Left-3,YPos-12,Size+22,25,Tone(Coal,.87f));
    Icon(2,Left+11,YPos,13,Hue);
    Text(Clock(ClockNow),Left+24,YPos,15,Hue,Mono);
    Text(Z.Closing?TEXT("CLOSING"):TEXT("UNTIL STRIKE"),Left+80,YPos,12,Hue,Label);
}

void FOverlay::FullMap()
{
    V2 M=D.MapMid();
    float Side=D.MapSpan(),L=M.X-Side*.5f,A=M.Y-Side*.5f;
    Rect(0,0,W,H,Tone(Coal,.94f));
    Grad(0,0,L+85,H,Tone(Coal,.8f));
    MapBody(false,M,Side,D.MapCenter,230400.f/D.Zoom);
    float U=FMath::Max(42.f,L-390);
    float V=A+5;
    Icon(56,U+18,V+5,37,Gold);
    Text(TEXT("BREAKWATER"),U+48,V+4,18,White,Heavy,0,false,2.4f);
    Text(TEXT("TACTICAL MAP"),U,V+66,53,Frost,Heavy,0,false);
    Text(FString::Printf(TEXT("GRID   %08X     /     SOLO"),uint32(R.Seed)),U,V+109,14,Mist,Mono,0,false);
    Rect(U,V+143,302,1,Tone(Mist,.34f));
    const bool Flight=S.Drop==EDescent::Cabin;
    Text(Flight?TEXT("CHOOSE YOUR LANDING"):TEXT("MOVE TO THE SAFE AREA"),U,V+175,21,Gold,Heavy);
    Text(Flight?TEXT("Mark the ground to guide your jump."):TEXT("The white ring marks the next safe area."),U,V+205,17,Frost,Body);
    Text(Flight?TEXT("Flight is paused while planning."):TEXT("Artillery is active outside the red ring."),U,V+229,17,Mist,Body);
    float Row=V+288;
    auto Entry=[&](int Id,Ink Color,const FString& Name)
    {
        Icon(Id,U+11,Row,21,Color);
        Text(Name,U+41,Row,16,Frost,Label);
        Row+=36;
    };
    Entry(Flight?16:17,Teal,Flight?TEXT("Transport aircraft"):TEXT("Your position"));
    Entry(4,Gold,TEXT("Waypoint"));
    if(!Flight) {Entry(2,White,TEXT("Next safe area")); Entry(2,Alert,TEXT("Strike perimeter"));}
    else
    {
        Entry(18,White,TEXT("Last exit"));
        Row+=14;
        Text(FString::Printf(TEXT("%02d ABOARD    /    %.0f MSL"),R.Ship.Aboard,R.Ship.Altitude*.01f),U,Row,15,Mist,Mono);
    }
    Row=A+Side-145;
    Rect(U,Row-27,302,1,Tone(Mist,.34f));
    auto Hint=[&](const TCHAR* Key,const TCHAR* Value)
    {
        Keycap(Key,U+30,Row,60,22,Mist);
        Text(Value,U+78,Row,16,Frost,Body);
        Row+=34;
    };
    Hint(TEXT("LMB"),TEXT("Mark waypoint"));
    Hint(TEXT("RMB"),TEXT("Clear waypoint"));
    Hint(TEXT("SCROLL"),TEXT("Zoom at cursor"));
    Hint(TEXT("WASD"),TEXT("Pan map"));
    Hint(TEXT("M"),Flight?TEXT("Return to transport"):TEXT("Return to action"));
    Text(FString::Printf(TEXT("%.1fx"),D.Zoom),L+Side,A+Side+21,15,Frost,Mono,1);
    float Rule=Side*D.Zoom*25000/230400.f;
    if(Rule>171) Rule*=.2f;
    Rect(L,A+Side+21,Rule,2,White);
    Text(Rule>Side*D.Zoom*.085f?TEXT("250 m"):TEXT("50 m"),L+Rule+12,A+Side+21,13,Mist,Mono);
    V2 Cursor=D.Mouse;
    if(FMath::Abs(Cursor.X-M.X)<Side*.5 && FMath::Abs(Cursor.Y-M.Y)<Side*.5)
    {
        auto Point=D.MapPoint(Cursor);
        Rect(L,Cursor.Y,Side,1,Tone(Frost,.22f));
        Rect(Cursor.X,A,1,Side,Tone(Frost,.22f));
        auto P=FVector(-Point.Y,Point.X,0);
        const auto& Near=R.Island.Sites[R.Island.Nearest(P)];
        FString Read=Near.Name+TEXT("   /   ")+Meter(FVector::Dist2D(S.Feet,P));
        Text(Read,L+Side*.5f,A+Side+21,14,Frost,Mono,.5f);
    }
    Icon(2,Cursor.X,Cursor.Y,24,Gold,0,true);
    Icon(0,Cursor.X,Cursor.Y,4,Gold);
}
