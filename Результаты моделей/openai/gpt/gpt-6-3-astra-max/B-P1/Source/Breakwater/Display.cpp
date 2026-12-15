#include "Match.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Font.h"
#include "Styling/CoreStyle.h"

namespace Display
{
using V2=FVector2D;
using Hue=FLinearColor;
static Hue Color(uint32 Code,float A=1.f){auto H=Hue::FromSRGBColor(C(Code));H.A=A;return H;}
static Hue Fade(Hue C0,double K){C0.A*=Cut(K);return C0;}
static const Hue White=Color(0xf4f7f5),Ink=Color(0x05121b),Mint=Color(0x6dffe4),Gold=Color(0xffad43),Red=Color(0xff6558),Sky=Color(0x71c8ff),Soft=Color(0xc0d5d8);
static FString Num(int A){return FString::FromInt(A);}
static FString Time(double Seconds){int A=FMath::Max(0,FMath::CeilToInt(Seconds));return FString::Printf(TEXT("%02d:%02d"),A/60,A%60);}
static FString Vehicle(int K){return K==0?TEXT("ROVER"):K==1?TEXT("CUTTER"):TEXT("KESTREL");}
static FString Loot(int K){return K<4?Gear[K].Name:K==4?TEXT("ARMOR"):K==5?TEXT("MED KIT"):TEXT("FRAGS");}

struct FDraw
{
    AOverlayHUD* HUD;
    UCanvas* Canvas;
    FMatch& G;
    FUnit& U;
    double W,H,S,CX,CY;
    FDraw(AOverlayHUD* Owner,UCanvas* Surface,FMatch& Game):HUD(Owner),Canvas(Surface),G(Game),U(Game.Me()){
        S=FMath::Min(Canvas->SizeY/810.,Canvas->SizeX/1440.);
        W=Canvas->SizeX/S;H=Canvas->SizeY/S;CX=W*.5;CY=H*.5;
    }
    void Box(double X,double Y,double Width,double Height,Hue Col){
        if(Width>0&&Height>0)HUD->DrawRect(Col,X*S,Y*S,Width*S,Height*S);
    }
    void Line(V2 A,V2 B,Hue Col,double Thickness=1.5){
        Canvas->K2_DrawLine(A*S,B*S,FMath::Max(1.,Thickness*S),Col);
    }
    void Text(const FString& Value,double X,double Y,double Size,Hue Col=White,bool Center=false,bool Heavy=false,bool Shadow=true){
        FSlateFontInfo Font(HUD->Body,FMath::Max(8.,FMath::RoundToDouble(Size*S*.78)),Heavy?FName(TEXT("Bold")):FName(TEXT("Regular")));
        FCanvasTextItem Item(V2(FMath::RoundToDouble(X*S),FMath::RoundToDouble(Y*S)),FText::FromString(Value),Font,Col);
        Item.bCentreX=Center;Item.bCentreY=true;Item.BlendMode=SE_BLEND_TranslucentAlphaOnly;
        if(Shadow)Item.EnableShadow(Color(0x010b14,.83*Col.A),V2(1.,1.4)*S);
        Canvas->DrawItem(Item);
    }
    void Ring(V2 P,double Radius,Hue Tint,double Thickness=1.5,double Arc=1.,int N=72){
        V2 Last=P-V2(0,Radius);
        for(int i=1;i<=N;i++){
            double A=UE_TWO_PI*Arc*i/N;
            V2 Next=P+V2(FMath::Sin(A),-FMath::Cos(A))*Radius;
            Line(Last,Next,Tint,Thickness);Last=Next;
        }
    }
    void Diamond(V2 P,double R,Hue Tint,double Thickness=2.){
        V2 X(R,0),Y(0,R);
        Line(P-X,P-Y,Tint,Thickness);Line(P-Y,P+X,Tint,Thickness);Line(P+X,P+Y,Tint,Thickness);Line(P+Y,P-X,Tint,Thickness);
    }
    void Key(FString K,double X,double Y,double L,Hue BG=White,Hue FG=Ink){
        Box(X,Y-12,L,24,BG);Text(K,X+L*.5,Y,13,FG,true,true,false);
    }
    void Bar(double X,double Y,double L,double D,double Fraction,Hue Tint,int Steps=1){
        Box(X,Y,L,D,Color(0x091923,.74));Box(X,Y,L*Cut(Fraction),D,Tint);
        for(int i=1;i<Steps;i++)Box(X+L*i/Steps-1,Y,2,D,Color(0x091923,.93));
    }
    V2 Projected(FVector P){
        V2 Screen(-210,-210);
        if(!G.PC->ProjectWorldLocationToScreen(P,Screen,true))return V2(-210,-210);
        return Screen/S;
    }
    void Counts(){
        double X=W-224,Y=32;
        Box(X,Y,192,50,Color(0x07141d,.84)); Box(X,Y,3,50,Mint);
        Text(Num(G.Alive),X+30,Y+25,24,White,true,true);
        Text(TEXT("ALIVE"),X+52,Y+26,12,Soft,false,true);
        Box(X+100,Y+11,1,28,Color(0xf5ffff,.24));
        Text(Num(U.Kills),X+124,Y+25,24,Gold,true,true);
        Text(TEXT("KILLS"),X+143,Y+26,12,Soft,false,true);
        if(U.Phase==Cabin)return;
        int j=0;
        for(auto& Event:G.Reports){
            double Top=Y+69+26*j++;
            double A=Cut(Event.Time*2);
            Box(X-25,Top-12,217,24,Fade(Color(0x07141d,.44),A));
            Text(Event.From,X+22,Top,13,Fade(Event.From==TEXT("You")?Mint:White,A),true,true);
            Line({X+75,Top},{X+89,Top},Fade(Gold,A),2.);
            Line({X+84,Top-4},{X+89,Top},Fade(Gold,A),2.);
            Text(Event.To,X+139,Top,13,Fade(Soft,A),true);
        }
    }
    void Ramp(){
        double Seconds=31.-G.Clock;
        double X=32,Y=32;
        Box(X,Y,222,58,Color(0x07141d,.82));Box(X,Y,3,58,Gold);
        Text(TEXT("OPERATION   /   07"),X+16,Y+16,12,Gold,false,true);
        Text(TEXT("BREAKWATER"),X+16,Y+38,22,White,false,true);
        Text(FString::Printf(TEXT("GRID   %05d"),G.Seed),X+155,Y+16,10,Soft,true);
        for(int i=0;i<3;i++)Line({X+183.+8*i,Y+47},{X+189.+8*i,Y+31},i==0?Gold:White,3.);
        double B=H-140;
        Box(CX-144,B,288,59,Color(0x07141d,.9));
        Box(CX-144,B+56,288*Cut(Seconds/31.),3,Gold);
        Key(TEXT("SPACE"),CX-129,B+27,62,Gold);
        Text(TEXT("JUMP"),CX-50,B+27,23,White,false,true);
        Text(Time(Seconds),CX+95,B+27,19,Seconds<8?Red:Gold,true,true);
        Text(TEXT("M    TACTICAL MAP       /       ESC    CONTROLS"),CX,H-54,13,White,true,true);
        Text(TEXT("LAST SURVIVOR WINS"),CX,H-30,11,Soft,true,true);
        V2 Point(CX,CY);
        Line(Point+V2(-7,1),Point+V2(0,7),White,1.7);
        Line(Point+V2(7,1),Point+V2(0,7),White,1.7);
        Counts();
    }
    void Compass(){
        double Yaw=G.Look.Yaw;
        const TCHAR* Headings[]={TEXT("N"),TEXT("NE"),TEXT("E"),TEXT("SE"),TEXT("S"),TEXT("SW"),TEXT("W"),TEXT("NW")};
        for(int i=0;i<360;i+=5){
            double Delta=FMath::UnwindDegrees(double(i)-Yaw);
            if(FMath::Abs(Delta)>61)continue;
            double X=CX+Delta*4.44,Alpha=Cut((61-FMath::Abs(Delta))/19.);
            Hue Tint=i==0?Gold:White;
            if(i%15==0)Text(i%45==0?Headings[i/45]:Num(i),X,36,i%45==0?15:11,Fade(Tint,Alpha),true,true);
            Line({X,52},{X,i%15==0?45.:49.},Fade(Tint,Alpha),1.6);
        }
        Line({CX-5,62},{CX,56},Gold,2.4);Line({CX,56},{CX+5,62},Gold,2.4);
    }
    void Chart(bool Large){
        double Size=Large?FMath::Min(.79*W,.82*H):178.,X=Large?CX-Size*.5:32.,Y=Large?CY-Size*.5:32.;
        V2 Center(X+Size*.5,Y+Size*.5);
        if(Large){
            Box(0,0,W,H,Color(0x03101b,.82));
            Text(TEXT("TACTICAL MAP"),X,Y-31,25,White,false,true);
            Text(TEXT("SECTOR  ")+Num(G.Seed),X+Size-57,Y-30,13,Gold,true,true);
        }
        Box(X-3,Y-3,Size+6,Size+6,Color(0x03111a,.77));
        double Span=Large?Half*2:FMath::Clamp(G.Radius*1.1,16400.,40500.);
        FVector MapCenter=Large?FVector(0,0,0):Flat(U.P);
        for(int j=0;j<2;j++)MapCenter[j]=FMath::Clamp(MapCenter[j],-Half+Span*.5,Half-Span*.5);
        V2 Tex(0.5+(MapCenter.Y-.5*Span)/(2.*Half),.5-(MapCenter.X+.5*Span)/(2.*Half));
        Canvas->K2_DrawTexture(G.Owner->Chart,V2(X,Y)*S,V2(Size,Size)*S,Tex,V2(Span/(2.*Half),Span/(2.*Half)),White,BLEND_Opaque);
        auto Local=[&](FVector P){return Center+V2(P.Y-MapCenter.Y,MapCenter.X-P.X)*(Size/Span);};
        auto Inside=[&](V2 P){return FMath::Abs(P.X-Center.X)<Size*.5-2&&FMath::Abs(P.Y-Center.Y)<Size*.5-2;};
        auto Clamp=[&](V2 P){return Center+V2(FMath::Clamp(P.X-Center.X,-Size*.5+7,Size*.5-7),FMath::Clamp(P.Y-Center.Y,-Size*.5+7,Size*.5-7));};
        auto Circle=[&](FVector P,double R,Hue Tint){
            V2 A=Local(P+Head(0)*R);
            for(int j=1;j<=128;j++){
                V2 B=Local(P+Head(360.*j/128)*R);
                if(Inside(A)&&Inside(B))Line(A,B,Tint,Large?2.3:1.75);
                A=B;
            }
        };
        auto& Next=G.Zones[FMath::Min(G.Stage+1,G.Zones.Num()-1)];
        for(int k=1;k<8;k++){
            double D=Size*k/8.;
            Box(X+D,Y,1,Size,Color(0xf4ffff,.16));
            Box(X,Y+D,Size,1,Color(0xf4ffff,.16));
        }
        Circle(G.Zone,G.Radius,Sky);Circle(Next.P,Next.Size,White);
        for(auto& Vehicle0:G.Rigs)if(Vehicle0.Alive()&&Vehicle0.Driver<0){
            V2 P=Local(Vehicle0.P);
            if(!Inside(P))continue;
            if(Large){
                Box(P.X-8,P.Y-7,16,14,Color(0x05121b,.86));
                Text(Vehicle0.Type==0?TEXT("R"):Vehicle0.Type==1?TEXT("B"):TEXT("H"),P.X,P.Y,10,Mint,true,true,false);
            }else Box(P.X-1.6,P.Y-1.6,3.2,3.2,Mint);
        }
        if(Large)for(auto& Site:G.Places){
            V2 P=Local(Site.P)-V2(0,21.);
            if(Site.Type==10){
                P.Y=FMath::Max(Y+13.,P.Y);
                V2 Port=Local(G.Places[0].P)-V2(0,21.);
                if(FMath::Abs(P.Y-Port.Y)<20.&&FMath::Abs(P.X-Port.X)<91.)
                    P.X=Port.X+(P.X<Port.X?-100.:100.);
            }
            Text(Site.Name,P.X,P.Y,13,White,true,true);
        }
        if(G.SupplyDelay>0&&Inside(Local(G.Supply)))Diamond(Local(G.Supply),7,Red);
        if(G.Mark)Diamond(Clamp(Local(G.Marker)),8,Gold,3.);
        if(U.Phase==Cabin)Line(Clamp(Local(G.Takeoff)),Clamp(Local(G.Takeoff+FVector(-33480,6603,0))),Gold,1.9);
        if(Range(U.P,Next.P)>Next.Size)Line(Clamp(Local(U.P)),Clamp(Local(Next.P)),Color(0xffffff,.53),1.3);
        V2 P0=Clamp(Local(U.P));
        FVector Heading=Head(G.Look.Yaw);V2 F(Heading.Y,-Heading.X),R(-F.Y,F.X);
        Ring(P0,8,Ink,5,1,20); Ring(P0,7,White,2.,1,20);
        Line(P0,P0+F*14,Gold,3.3);Line(P0+F*14,P0+F*7+R*5,Gold,2);Line(P0+F*14,P0+F*7-R*5,Gold,2);
        if(Large){
            Text(TEXT("LMB    SET WAYPOINT       /       RMB    CLEAR       /       M    CLOSE"),CX,Y+Size+32,14,White,true,true);
            Text(TEXT("SURGE   /   ")+Num(G.Stage+1),X+Size+42,Y+30,17,Mint,false,true);
            Text(TEXT("BREAKWATER"),X-280,Y+30,23,White,false,true);
            Text(TEXT("SOLO     /     ")+Num(G.Alive)+TEXT(" STILL IN"),X-280,Y+66,14,Mint,false,true);
            Text(TEXT("NAVIGATION"),X-280,Y+145,15,Gold,false,true);
            Text(TEXT("Select a landing zone."),X-280,Y+184,15);
            Text(TEXT("Release WASD in the air"),X-280,Y+208,15);
            Text(TEXT("to glide toward the marker."),X-280,Y+232,15);
            if(G.Mark){
                Text(TEXT("WAYPOINT   /   ")+Num(int(Range(G.Marker,G.Camera)*.01))+TEXT(" M"),X-280,Y+287,15,Gold,false,true);
            }
            Text(TEXT("1 GRID   /   160 M"),X-280,Y+Size-39,12,Soft,false,true);
            Box(X-280,Y+Size-16,Size/8.,2,White);
            Text(Time(Next.Until-G.Clock),X+Size+40,Y+71,41,White,false,true);
            Text(TEXT("White   Next safe zone"),X+Size+42,Y+124,14,White);
            Text(TEXT("Blue     Storm boundary"),X+Size+42,Y+150,14,Sky);
            Text(TEXT("VEHICLES"),X+Size+42,Y+234,15,Gold,false,true);
            Text(TEXT("R    Rover"),X+Size+42,Y+264,15,Mint);
            Text(TEXT("B    Patrol boat"),X+Size+42,Y+291,15,Mint);
            Text(TEXT("H    Helicopter"),X+Size+42,Y+318,15,Mint);
            Text(TEXT("AIRDROP"),X+Size+42,Y+380,15,Red,false,true);
            Text(G.SupplyDelay>29?TEXT("Inbound"):G.SupplyDelay>0?TEXT("Red smoke active"):G.Stage<4?Time(G.SupplyTime-G.Clock):TEXT("Closed"),X+Size+42,Y+408,16);
        }else{
            Box(X-3,Y+Size+3,Size+6,31,Color(0x06121c,.84));
            Text(TEXT("M"),X+11,Y+Size+18,13,Soft,true,true);
            Text(TEXT("SURGE   ")+Num(G.Stage+1),X+33,Y+Size+18,12,Sky,false,true);
            Text(Time(Next.Until-G.Clock),X+148,Y+Size+18,16,White,true,true);
            if(Range(U.P,G.Zone)>G.Radius)Text(TEXT("OUTSIDE THE EYE"),CX,146,21,Red,true,true);
        }
    }
    void Markers(){
        auto Point=[&](FVector P,Hue Tint,FString Tag){
            V2 A=Projected(P);
            if(A.X<34||A.X>W-34||A.Y<74||A.Y>H-86)return;
            Diamond(A,9,Ink,4.);Diamond(A,9,Tint,2.5);
            Text(Tag,A.X,A.Y-24,13,Tint,true,true);
        };
        if(G.Mark)Point(G.Marker+Zed(166),Gold,Num(int(Range(G.Marker,G.Camera)*.01))+TEXT(" M"));
        if(G.SupplyDelay>0)Point(G.Supply+Zed(690),Red,G.SupplyDelay>29?TEXT("INBOUND"):TEXT("RESUPPLY"));
        if(U.Phase!=Foot&&U.Phase!=Cabin)for(auto& Site:G.Places){
            V2 A=Projected(Site.P+Zed(1460));
            if(A.X<235||A.X>W-240||A.Y<104||A.Y>H-179)continue;
            Box(A.X-55,A.Y-12,110,24,Color(0x071421,.56));
            Text(Site.Name,A.X,A.Y,13,White,true,true);
            Line(A+V2(0,14),A+V2(0,28),Gold,1.5);
        }
    }
    void Skydiving(){
        double X=W-121,Y=CY-132;
        Bar(X+2,Y,4,259,1.,Color(0x081521,.55));
        double T=Cut(1.-G.Altitude/242.);
        for(int i=0;i<13;i++)Box(X-6,Y+21.5*i,i%3==0?16.:8.,1.,White);
        Box(X-9,Y+259.*T,19,3,Gold);
        Text(TEXT("ALT"),X+42,Y+95,11,Gold,true,true);
        Text(Num(FMath::RoundToInt(G.Altitude)),X+42,Y+120,24,White,true,true);
        Text(TEXT("M"),X+42,Y+143,11,White,true,true);
        Text(Num(int(U.V.Size()*.036))+TEXT("  KM/H"),X+9,Y+289,15,White,true,true);
        Box(CX-194,H-95,388,42,Color(0x041320,.77));
        FString Line0=U.Phase==Fall?TEXT("SPACE   OPEN CHUTE"):G.Altitude>81?TEXT("SPACE   CUT CHUTE"):TEXT("CHUTE OPEN");
        Text(Line0+TEXT("     /     SHIFT   DIVE"),CX,H-74,15,White,true,true);
        Text(G.Mark?TEXT("WAYPOINT ASSIST     /     WASD   OVERRIDE"):TEXT("W A S D    STEER"),CX,H-33,13,White,true,true);
    }
    void Reticle(){
        V2 Mid(CX,CY);
        if(U.Ride>=0){
            Ring(Mid,19,Color(0x071522,.75),3); Ring(Mid,19,Mint,1.5);
            Box(CX-2,CY-2,4,4,Gold);
        }else if(G.Ads<.72&&U.Heal<=0&&U.Load<=0){
            double Spread=7.+G.Kick*3.+G.Speed*.009+(U.Slot==2?11.:0.);
            for(int j=0;j<4;j++){
                V2 A(FMath::Cos(j*UE_HALF_PI),FMath::Sin(j*UE_HALF_PI));
                Line(Mid+A*Spread,Mid+A*(Spread+7),Color(0x08171f,.62),3.2);
                Line(Mid+A*Spread,Mid+A*(Spread+7),White,1.55);
            }
            Box(CX-1,CY-1,2,2,White);
        }
        if(G.Hit>0)for(int j=0;j<4;j++){
            V2 A(FMath::Cos((j+.5)*UE_HALF_PI),FMath::Sin((j+.5)*UE_HALF_PI));
            double K=9+G.Hit*13;
            Line(Mid+A*K,Mid+A*(K+9),G.ImpactKind==3?Red:G.ImpactKind==2?Sky:G.ImpactKind==1?Gold:White,2.85);
        }
        if(U.Load>0||U.Heal>0){
            double Fraction=U.Heal>0?1.-U.Heal/2.25:1.-U.Load/Gear[U.Slot].Reload;
            Ring(Mid,23,Color(0x071421,.64),3.);Ring(Mid,23,Mint,3.,Fraction);
            Text(U.Heal>0?TEXT("HEALING"):TEXT("RELOADING"),CX,CY+44,12,White,true,true);
        }
        if(G.Hurt>0){
            double A=FMath::DegreesToRadians(G.HurtDir.Rotation().Yaw-G.Look.Yaw);
            auto End=[&](double D){return Mid+V2(FMath::Sin(A+D),-FMath::Cos(A+D))*128.;};
            for(int i=-12;i<=12;i++)Line(End(i*.039),End((i+1)*.039),Fade(Red,G.Hurt*(1.-FMath::Abs(i)/14.)),7.);
        }
        if(G.Kill>0){
            Text(TEXT("ELIMINATED    ")+G.LastKill.ToUpper(),CX,CY+133,18,Fade(Gold,G.Kill*2),true,true);
        }
    }
    void Status(){
        double X=32,Y=H-114;
        if(U.Ride>=0){
            const auto& V=G.Rigs[U.Ride];
            Box(X,Y,251,82,Color(0x071421,.82));
            Text(Vehicle(V.Type),X+13,Y+21,18,Gold,false,true);
            Text(Num(int(V.V.Size()*.036))+TEXT(" KM/H"),X+186,Y+21,17,White,true,true);
            Bar(X+13,Y+43,223,10,V.Life/(V.Type==0?325.:V.Type==1?280.:245.),Mint,5);
            Text(TEXT("E   EXIT      /      RMB   GUN CAMERA"),X+13,Y+68,12,White,false,true);
            Text(V.Type==2?TEXT("SPACE   CLIMB      /      C   DESCEND      /      WASD   FLY"):TEXT("WASD   STEER     /     LMB   FIRE"),CX,H-56,15,White,true,true);
            Text(V.Type==0?TEXT("AUTOCANNON"):TEXT("ROCKET POD"),W-139,H-72,20,Gold,true,true);
            Bar(W-237,H-49,192,6,1.-U.Cool/(V.Type==0?.12:1.04),Gold);return;
        }
        Box(X,Y,267,82,Color(0x05111a,.76));
        Text(Num(FMath::CeilToInt(U.Hp)),X+17,Y+47,29,White,false,true);
        Text(TEXT("HP"),X+19,Y+18,11,Soft,false,true);
        Bar(X+80,Y+43,171,13,U.Hp/100.,U.Hp<32?Red:White,4);
        Bar(X+80,Y+27,171,9,U.Shield/100.,Sky,4);
        Text(TEXT("ARMOR   ")+Num(int(U.Shield)),X+80,Y+14,11,Sky,false,true);
        Text(TEXT("[Q]   MED  ")+Num(U.Kits)+TEXT("          [G]   FRAG  ")+Num(U.Bombs),X+80,Y+69,11,Mint,false,true);
        X=W-292;
        Box(X,Y,260,82,Color(0x06131e,.8));Box(X+257,Y,3,82,Gold);
        int J=U.Slot;
        Text(Gear[J].Name,X+17,Y+26,20,Gold,false,true);
        Text(Gear[J].Class,X+17,Y+50,12,Soft,false,true);
        Text(FString::Printf(TEXT("%02d"),U.Clips[J]),X+162,Y+32,36,U.Clips[J]<3?Red:White,true,true);
        Text(TEXT("/  ")+Num(U.Ammo[J]),X+221,Y+38,16,Soft,true,true);
        Bar(X+17,Y+66,226,5,double(U.Clips[J])/Gear[J].Clip,Gold,Gear[J].Clip);
        for(int j=0;j<4;j++){
            double L=X+j*66;
            Box(L,Y-30,62,27,j==J?Gold:Color(0x071320,.79));
            Text(Num(j+1),L+11,Y-17,12,j==J?Ink:U.Armed[j]?White:Color(0x72828c),true,true,false);
            if(U.Armed[j]){
                double Len=j==0?17.:j==1?32.:j==2?29.:36.;
                auto Tint=j==J?Ink:White;
                Box(L+21,Y-20,Len,4,Tint);Box(L+23,Y-16,4,6,Tint);
                if(j)Box(L+33,Y-18,5,8,Tint);
                if(j==3)Box(L+28,Y-24,11,3,Tint);
            }
        }
        if(G.CanUse&&!G.Climb){
            Box(CX-110,CY+80,220,42,Color(0x061321,.87));
            Key(TEXT("SPACE"),CX-95,CY+101,62,Gold);
            Text(TEXT("CLIMB ABOARD"),CX-18,CY+101,15,White,false,true);
        }else if((G.Nearby>=0||G.Mount>=0)&&G.Ads<.3){
            bool Ride=G.Mount>=0;
            auto Label=Ride?TEXT("ENTER   ")+Vehicle(G.Rigs[G.Mount].Type):TEXT("TAKE   ")+Loot(G.Items[G.Nearby].Type);
            Box(CX-103,CY+80,206,42,Color(0x061321,.87));
            Key(TEXT("E"),CX-94,CY+101,25,Gold);
            Text(Label,CX-52,CY+101,15,White,false,true);
        }else if(!U.Clips[J]&&U.Load<=0)Text(U.Ammo[J]?TEXT("R   RELOAD"):TEXT("NO AMMO   /   SWITCH WEAPON"),CX,CY+81,14,Gold,true,true);
        if(U.Timer<10&&U.Timer>0)Text(TEXT("SHIFT   RUN      /      C   CROUCH      /      E   INTERACT      /      ESC   CONTROLS"),CX,H-36,12,White,true,true);
    }
    void Debrief(){
        bool Won=U.Alive();
        if(!G.Ended){
            Box(CX-243,H-121,486,89,Color(0x06131e,.86));
            Text(TEXT("#")+Num(G.Place)+TEXT("    ELIMINATED BY   ")+G.Cause.ToUpper(),CX,H-99,18,Gold,true,true);
            Text(TEXT("WATCHING   ")+G.Units[G.Spec].Name.ToUpper(),CX,H-74,14,White,true,true);
            Text(TEXT("SPACE   NEXT      /      ENTER   NEW MATCH"),CX,H-49,12,Mint,true,true);
            Counts();return;
        }
        Box(0,0,W,H,Color(0x07111c,.56));
        Box(CX-313,CY-182,626,364,Color(0x04121c,.84));
        Box(CX-313,CY-182,626,4,Won?Mint:Gold);
        Text(TEXT("B R E A K W A T E R     /     SOLO"),CX,CY-139,14,Mint,true,true);
        Text(Won?TEXT("LAST SURVIVOR"):TEXT("PLACED  #")+Num(G.Place),CX,CY-81,47,White,true,true);
        Text(Won?TEXT("THE ISLAND IS YOURS"):TEXT("WINNER    /    ")+(G.Winner>=0?G.Units[G.Winner].Name.ToUpper():FString(TEXT("SURGE"))),CX,CY-26,15,Gold,true,true);
        for(int j=0;j<4;j++){
            double X=CX-193+j*129;
            Text(j==0?Num(U.Kills):j==1?Num(G.Total):j==2?Num(G.Best)+TEXT(" M"):Time(G.RoundEnd),X,CY+35,24,White,true,true);
            Text(j==0?TEXT("KILLS"):j==1?TEXT("DAMAGE"):j==2?TEXT("LONGEST"):TEXT("MATCH"),X,CY+61,12,Soft,true,true);
        }
        Box(CX-135,CY+105,270,45,Gold);
        Text(TEXT("ENTER    /    NEW MATCH"),CX,CY+127,16,Ink,true,true,false);
    }
    void Paused(){
        Box(0,0,W,H,Color(0x05121b,.74)); Box(CX-410,CY-294,820,588,Color(0x04111b,.92));
        Box(CX-410,CY-294,820,4,Mint);
        Text(TEXT("PAUSED"),CX-364,CY-230,38,White,false,true);
        Text(TEXT("BREAKWATER    /    SOLO"),CX+244,CY-230,15,Gold,true,true);
        auto Row=[&](int Column,int Index,FString Key0,FString Label){
            double X=CX-365+Column*384,Y=CY-160+Index*35;
            Text(Key0,X,Y,14,Mint,false,true); Text(Label,X+146,Y,15,White);
        };
        Row(0,0,TEXT("W A S D"),TEXT("Move or steer")); Row(0,1,TEXT("SPACE"),TEXT("Jump / parachute"));
        Row(0,2,TEXT("SHIFT  /  C"),TEXT("Sprint / crouch"));Row(0,3,TEXT("E"),TEXT("Pick up / enter / exit"));
        Row(0,4,TEXT("LMB  /  RMB"),TEXT("Fire / aim"));Row(0,5,TEXT("1 – 4  /  WHEEL"),TEXT("Switch weapon"));
        Row(0,6,TEXT("R  /  G  /  Q"),TEXT("Reload / frag / heal"));Row(0,7,TEXT("M  /  MMB"),TEXT("Map / waypoint"));
        Row(0,8,TEXT("SPACE  /  C"),TEXT("Fly up / down"));Row(0,9,TEXT("RMB   IN VEHICLE"),TEXT("Gunner view"));
        Row(1,0,TEXT("UP  /  DOWN"),FString::Printf(TEXT("Look speed   %.2f"),G.Sens));
        Row(1,1,TEXT("LEFT  /  RIGHT"),FString::Printf(TEXT("Volume   %.0f%%"),G.Volume*100));
        Row(1,2,TEXT("F"),G.Quality==0?TEXT("Low power"):G.Quality==1?TEXT("Balanced"):TEXT("Full resolution"));
        Row(1,3,TEXT("I"),G.InvertY?TEXT("Invert Y   On"):TEXT("Invert Y   Off"));
        Text(TEXT("FIELD NOTES"),CX+19,CY-14,15,Gold,false,true);
        Text(TEXT("The white ring marks the next safe zone."),CX+19,CY+15,14);
        Text(TEXT("Explosions tear down walls and dig craters."),CX+19,CY+47,14);
        Text(TEXT("Red smoke marks a resupply."),CX+19,CY+79,14);
        Text(TEXT("Bail out high to open a parachute."),CX+19,CY+111,14);
        Text(TEXT("V   Toggle aim     /     F1   Minimal HUD"),CX+19,CY+143,14);
        Box(CX-364,CY+203,728,1,Fade(White,.38));
        Text(TEXT("ESC   RESUME                   R   NEW MATCH                   Q   QUIT"),CX,CY+247,16,White,true,true);
    }
    void Departure(){
        Box(0,0,W,H,Ink);
        Canvas->K2_DrawTexture(G.Owner->Chart,V2(0,0),V2(W,H)*S,V2(.02,.23),V2(.96,.54),Color(0x58808d),BLEND_Opaque);
        Box(0,0,W,H,Color(0x06121d,.68));
        for(int j=0;j<20;j++){
            Box(j*90,0,1,H,Fade(White,.06));Box(0,j*90,W,1,Fade(White,.06));
        }
        V2 P(CX,CY-98);
        Ring(P,37,Gold,2.1);
        for(int d:{-1,1}){
            Line(P+V2(0,-6),P+V2(d*21,10),White,4);
            Line(P+V2(0,11),P+V2(d*8,18),White,4);
        }
        Line(P+V2(0,-22),P+V2(0,16),White,5);
        Text(TEXT("B R E A K W A T E R"),CX,CY,48,White,true,true);
        Text(TEXT("PREPARING ISLAND     /     GRID   ")+Num(G.Seed),CX,CY+57,15,Mint,true,true);
        if(G.Jobs>0)Text(TEXT("SHADERS REMAINING     ")+Num(G.Jobs),CX,CY+94,13,Soft,true,true);
        Text(TEXT("SOLO      /      32 ABOARD"),CX,H-84,14,Gold,true,true);
    }
    void Show(){
        if(G.Loading){Departure();return;}
        if(!U.Alive()||G.Ended)Debrief();
        else if(G.Map)Chart(true);
        else if(U.Phase==Cabin){
            Ramp();
            if(G.Mark)Markers();
        }else{
            if(Range(U.P,G.Zone)>G.Radius)Box(0,0,W,H,Color(0x2070ce,.21+.06*FMath::Cos(G.Clock*6)));
            if(U.Hp<30||G.Hurt>0)Box(0,0,W,H,Color(0xbc0804,.12*G.Hurt+.09*Cut(1.-U.Hp/30.)));
            if(!G.Free){Chart(false);Compass();Counts();Markers();}
            if(U.Phase!=Foot)Skydiving();
            else {Reticle();if(!G.Free)Status();}
            int j=0;
            for(auto& Note:G.Notices){
                Text(Note.Text,32,H-184-25*j++,14,Fade(Note.Focus?Gold:Mint,Note.Time*2),false,true);
            }
        }
        if(G.Pause)Paused();
    }
};
}
void AOverlayHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Islander=Cast<AIslander>(GetOwningPawn());
    if(!Canvas||!Islander||!Islander->Round||Canvas->SizeX<50||Canvas->SizeY<50)return;
    if(!Body)Body=LoadObject<UFont>(nullptr,TEXT("/Engine/EngineFonts/Roboto.Roboto"));
    Display::FDraw(this,Canvas,*Islander->Round).Show();
}
